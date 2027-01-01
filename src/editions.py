"""Local, data-only editorial contracts. Positions count Unicode code points."""

import datetime as dt
import hashlib
import json
import re
from pathlib import Path
from common import ROOT, confined, identifier, read, read_bytes

SCHEMA = "kujo.publishing-house-factory.brief/v2"
CHANNELS = {"article", "post", "email", "landing", "chapter", "script"}
TOKEN = re.compile(r"\{\{([a-z0-9-]+)\}\}")
ROLES = [
    "commissioning-editor",
    "standards-evidence-editor",
    "features-writer",
    "copy-chief",
    "production-editor",
    "franchise-adaptation-editor",
    "newsletter-editor",
    "social-community-editor",
    "video-audio-producer",
    "case-study-editor",
    "technical-editor-writer",
]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(value):
    return sha(
        json.dumps(
            value,
            sort_keys=True,
            ensure_ascii=False,
            separators=(",", ":"),
            allow_nan=False,
        ).encode()
    )


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fields(obj, required, optional=""):
    keys = set(required.split())
    require(
        isinstance(obj, dict) and keys <= obj.keys() <= keys.union(optional.split()),
        "Expected fields " + required + " with optional " + optional,
    )


def string(value, limit=2000):
    require(
        isinstance(value, str)
        and 0 < len(value) <= limit
        and value.strip()
        and "\x00" not in value,
        "Expected nonempty bounded text",
    )
    return value


def indexed(values, limit):
    require(
        isinstance(values, list) and 1 <= len(values) <= limit,
        f"Expected 1–{limit} entries",
    )
    result = {}
    for row in values:
        key = identifier(row["id"])
        require(
            len(key) <= 50 and key not in result, "Duplicate or long identifier " + key
        )
        result[key] = row
    return result


def policy(brief, root):
    name = brief["pack"]
    pack = read(
        confined(root, name[2:])
        if name.startswith("./")
        else ROOT / "packs" / (identifier(name) + ".json"),
        32000,
    )
    fields(
        pack,
        "schema name audience purpose spelling voice terminology attribution forbidden disclosures limits roles sourcePolicy example",
    )
    require(
        pack["schema"] == "house.pack/v1"
        and pack["sourcePolicy"] == "exact-local"
        and pack["roles"] == ROLES,
        "Unsupported pack policy or roles",
    )
    for key in "name audience purpose spelling voice attribution example".split():
        string(pack[key])
    for key in ("terminology", "forbidden", "disclosures"):
        require(isinstance(pack[key], list), "Expected list")
        for item in pack[key]:
            string(item)
    require(
        set(pack["limits"]) == CHANNELS
        and all(type(n) is int and 1 <= n <= 100000 for n in pack["limits"].values()),
        "Invalid channel limits",
    )
    effective = dict(pack)
    for layer in ("client", "options"):
        overrides = brief.get(layer, {})
        fields(overrides, "", "name audience purpose spelling voice limits")
        for k, v in overrides.items():
            if k == "limits":
                require(
                    isinstance(v, dict)
                    and all(
                        c in CHANNELS and type(n) is int and 0 < n <= effective[k][c]
                        for c, n in v.items()
                    ),
                    "Cannot relax house limits",
                )
                effective[k] = {**effective[k], **v}
            else:
                effective[k] = string(v)
    return {"sha256": identity(pack), "effective": effective}


def check_rights(row, channels):
    require(
        row["rights"] in ("owned", "licensed", "public-domain")
        and row["disclosure"] in ("local", "export", "hosted"),
        "Unresolved rights or disclosure",
    )
    require(
        isinstance(row["uses"], list) and channels <= set(row["uses"]) <= CHANNELS,
        "Missing channel rights",
    )
    today = dt.date.today()
    if row.get("expires"):
        require(dt.date.fromisoformat(row["expires"]) >= today, "Rights expired")
    if row.get("embargo"):
        require(dt.date.fromisoformat(row["embargo"]) <= today, "Embargo still active")


def ledger(claims, sources):
    entries = {}
    for key, c in indexed(claims, 100).items():
        fields(c, "id kind text qualification evidence", "calculation")
        require(
            c["kind"] in ("quotation", "paraphrase", "inference", "calculation"),
            "Unresolved assertion " + key,
        )
        string(c["text"])
        string(c["qualification"])
        require(
            isinstance(c["evidence"], list) and 1 <= len(c["evidence"]) <= 8,
            "Missing evidence " + key,
        )
        links = []
        for e in c["evidence"]:
            fields(e, "source quote", "start relation")
            require(
                e.get("relation", "supports") == "supports",
                "Conflicting evidence requires resolution for " + key,
            )
            require(e["source"] in sources, "Unknown source " + key)
            source = sources[e["source"]]
            quote = string(e["quote"], 8000)
            raw = source["text"]
            start = e.get("start", raw.find(quote))
            require(
                type(start) is int and start >= 0 and raw.startswith(quote, start),
                "Excerpt mismatch " + key,
            )
            require(
                "start" in e or raw.find(quote, start + 1) < 0,
                "Ambiguous excerpt " + key,
            )
            end = start + len(quote)
            links.append(
                {
                    **e,
                    "start": start,
                    "end": end,
                    "before": raw[max(0, start - 24) : start],
                    "after": raw[end : end + 24],
                    "sha256": source["sha256"],
                }
            )
        if c["kind"] == "quotation":
            require(
                any(c["text"] in link["quote"] for link in links),
                "Quotation differs from source",
            )
            require(
                any(
                    c["text"] + " " + c["qualification"] in link["quote"]
                    for link in links
                ),
                "Qualification must remain verbatim alongside a quotation. Use paraphrase for editorial wording.",
            )
        if c["kind"] == "calculation":
            calc = c["calculation"]
            fields(calc, "operation operands units period")
            a, b = calc["operands"]
            require(
                all(
                    type(x) is int
                    and 0 <= x <= 10**9
                    and any(
                        re.search(r"(?<!\d)" + str(x) + r"(?!\d)", q["quote"])
                        for q in links
                    )
                    for x in (a, b)
                ),
                "Unsupported operands",
            )
            op = calc["operation"]
            require(
                op in ("sum", "difference", "percent") and (op != "percent" or b),
                "Invalid operation",
            )
            result = {
                "sum": lambda: a + b,
                "difference": lambda: a - b,
                "percent": lambda: round(100 * a / b, 2),
            }[op]()
            require(
                c["text"] == f"{result} {string(calc['units'])}"
                and string(calc["period"]) in c["qualification"],
                "Calculation or period mismatch",
            )
        entries[key] = {**c, "evidence": links}
    return entries


def expand(template, claims):
    parts = []
    spans = []
    offset = 0
    require(template.count("{{") <= 64, "Too many claim references in one passage")
    for match in TOKEN.finditer(template):
        key = match[1]
        require(key in claims, "Unknown claim " + key)
        claim = claims[key]
        parts.append(template[offset : match.start()])
        pos = sum(map(len, parts))
        text = claim["text"] + " " + claim["qualification"]
        require(pos + len(text) <= 64000, "Expanded block too long")
        parts.append(text)
        spans.append(
            {
                "claim": key,
                "start": pos,
                "end": pos + len(text),
                "dependency": identity(claim),
            }
        )
        offset = match.end()
    parts.append(template[offset:])
    value = "".join(parts)
    require("{{" not in value and "}}" not in value, "Malformed claim placeholder")
    return value, spans


def compile_copy(raw, blocks, claims, pack):
    """Preserve source bytes separately. Bind sidecar IDs to paragraphs in order."""
    source = raw.decode("utf-8")
    sections = re.split(r"\r?\n\r?\n", source.rstrip("\r\n"))
    require(
        len(sections) == len(blocks),
        "Sidecar must describe every blank-line-separated block",
    )
    output = []
    reuses = {key: [] for key in claims}
    flags = []
    for line, (key, b) in zip(sections, indexed(blocks, 400).items()):
        fields(b, "id channel piece kind", "field")
        channel = b["channel"]
        require(
            channel in CHANNELS
            and b["kind"]
            in ("fact", "opinion", "instruction", "heading", "code", "note"),
            "Unknown channel or kind for " + key,
        )
        identifier(b["piece"])
        field = b.get("field", "body")
        require(
            field in ("body", "subject", "preheader", "title", "caption", "alt", "cta"),
            "Unknown field",
        )
        rendered, spans = expand(string(line, 32000), claims)
        require(b["kind"] != "fact" or spans, "Unsupported fact " + key)
        for span in spans:
            reuses[span["claim"]].append(key)
        if re.search(r"\d", TOKEN.sub("", line)) and b["kind"] != "code":
            flags.append(
                {"block": key, "reason": "Check number outside declared evidence"}
            )
        require(
            not any(x.casefold() in rendered.casefold() for x in pack["forbidden"]),
            "Forbidden promise in " + key,
        )
        entry = {**b, "field": field, "text": rendered, "spans": spans}
        output.append({**entry, "digest": identity(entry)})
    return output, reuses, flags


def prepare(path, parent=None):
    path = Path(path).absolute()
    root = path.parent
    b = read(confined(root, path.name), 256000)
    fields(
        b,
        "schema title locale pack manuscript sources claims blocks",
        "client options assets caseStudy consent intent select",
    )
    require(b["schema"] == SCHEMA, "Unsupported edition")
    string(b["title"], 180)
    require(
        re.fullmatch("[a-z]{2,3}(-[A-Za-z0-9]{2,8})*", b["locale"]),
        "Invalid language tag",
    )
    require(
        not b.get("caseStudy") or b.get("consent") is True, "Case study needs consent"
    )
    house = policy(b, root)
    pack = house["effective"]
    indexed(b["blocks"], 400)
    requested = b.get("select", list(dict.fromkeys(x["piece"] for x in b["blocks"])))
    require(
        isinstance(requested, list)
        and 1 <= len(requested) <= 50
        and len(set(requested)) == len(requested)
        and set(requested) <= {x["piece"] for x in b["blocks"]},
        "Unknown or repeated piece selection",
    )
    intent = b.get("intent", "commission")
    require(
        intent
        in (
            "commission",
            "import",
            "update",
            "correction",
            "rewrite",
            "abridgment",
            "adaptation",
            "translation",
            "issue",
        ),
        "Unsupported editorial intent",
    )
    channels = {x["channel"] for x in b["blocks"] if x["piece"] in requested}
    sources = {}
    for key, s in indexed(b["sources"], 10).items():
        fields(
            s,
            "id path origin captured edition credit rights uses disclosure",
            "expires embargo",
        )
        check_rights(s, channels)
        for k in ("origin", "credit", "edition"):
            string(s[k])
        dt.date.fromisoformat(s["captured"])
        raw = read_bytes(confined(root, s["path"]), 100000)
        text = string(raw.decode("utf-8"), 100000)
        sources[key] = {
            **s,
            "text": text,
            "sha256": sha(raw),
            "url": s["origin"],
            "preservedPath": f"input/sources/{key}.txt",
        }
    claims = ledger(b["claims"], sources)
    manuscript = read_bytes(confined(root, b["manuscript"]), 500000)
    blocks, reuses, flags = compile_copy(manuscript, b["blocks"], claims, pack)
    require(
        len(json.dumps(blocks).encode()) <= 2000000, "Expanded manuscript too large"
    )
    blocks = [x for key in requested for x in blocks if x["piece"] == key]
    active = {x["id"] for x in blocks}
    flags = [x for x in flags if x["block"] in active]
    reuses = {k: [v for v in values if v in active] for k, values in reuses.items()}
    pieces = {}
    for block in blocks:
        piece = pieces.setdefault(
            block["piece"], {"channel": block["channel"], "blocks": []}
        )
        require(piece["channel"] == block["channel"], "Mixed channels in piece")
        piece["blocks"].append(block["id"])
    require(len(pieces) <= 50, "At most 50 pieces")
    for key, piece in pieces.items():
        text = "\n\n".join(x["text"] for x in blocks if x["piece"] == key)
        require(
            len(text) <= pack["limits"][piece["channel"]],
            "Rendered channel limit exceeded for " + key,
        )
        require(
            all(d in text for d in pack["disclosures"]),
            "Missing mandatory disclosure in " + key,
        )
    assets = []
    extras = {}
    for key, a in indexed(b["assets"], 10).items() if b.get("assets") else []:
        fields(
            a,
            "id path block credit alt caption rights uses disclosure",
            "expires embargo decorative",
        )
        require(a["block"] in {x["id"] for x in b["blocks"]}, "Unknown image location")
        if a["block"] not in active:
            continue
        block = next((x for x in blocks if x["id"] == a["block"]), None)
        require(
            block and not any(x["block"] == a["block"] for x in assets),
            "Unknown or duplicate image location",
        )
        check_rights(a, {block["channel"]})
        string(a["credit"])
        require(
            a["alt"] == "" if a.get("decorative") is True else bool(string(a["alt"])),
            "Decorative images have empty alt",
        )
        string(a["caption"])
        raw = read_bytes(confined(root, a["path"]), 2000000)
        require(
            raw[:8] == bytes.fromhex("89504e470d0a1a0a")
            and raw[12:16] == b"IHDR"
            and all(
                0 < int.from_bytes(raw[i : i + 4], "big") <= 4096 for i in (16, 20)
            ),
            "Use a bounded PNG image",
        )
        extras["assets/" + key + ".png"] = raw
        image = {**a, "sha256": sha(raw)}
        for name in ("caption", "alt"):
            image[name], image[name + "Spans"] = expand(a[name], claims)
            require(
                not any(
                    term.casefold() in image[name].casefold()
                    for term in pack["forbidden"]
                ),
                "Forbidden promise in image " + key,
            )
            if re.search(r"\d", TOKEN.sub("", a[name])):
                flags.append(
                    {
                        "block": a["block"],
                        "reason": "Check undeclared number in " + name,
                    }
                )
            for span in image[name + "Spans"]:
                reuses[span["claim"]].append(a["block"])
        assets.append(image)
        block["image"] = identity(image)
        block["digest"] = identity({k: v for k, v in block.items() if k != "digest"})
    claims = {k: v for k, v in claims.items() if reuses[k]}
    reuses = {k: list(dict.fromkeys(v)) for k, v in reuses.items() if v}
    for key, piece in pieces.items():
        selected = [x for x in blocks if x["piece"] == key]
        attached = [img for img in assets if img["block"] in piece["blocks"]]
        size = len("\n\n".join(x["text"] for x in selected)) + sum(
            len(img["caption"]) + len(img["alt"]) + len(img["credit"]) + 3
            for img in attached
        )
        require(
            size <= pack["limits"][piece["channel"]],
            "Channel limit including figure exceeded for " + key,
        )
        if piece["channel"] == "email":
            for field in ("subject", "preheader"):
                require(
                    sum(x["field"] == field for x in selected) == 1,
                    "Email requires exactly one " + field,
                )
        if piece["channel"] == "chapter":
            require(
                selected[0]["text"].startswith("# "),
                "Start chapter with a heading: " + key,
            )
        for block in selected:
            t = block["text"]
            if block["kind"] == "code":
                continue
            unsupported = re.search(
                r"(?m)^(?:#{4}|[0-9]+[.] |[*+] |[|]|```)|!\[|<[/a-zA-Z]|\*\*|~~", t
            )
            require(
                not unsupported,
                "Unsupported Markdown in "
                + block["id"]
                + " — use plain text or fenced code",
            )
            if t.startswith("- "):
                require(
                    all(x.startswith("- ") for x in t.splitlines()),
                    "Mixed list in " + block["id"],
                )
            for target in re.findall(r"\]\(([^)]*)\)", t):
                require(
                    re.fullmatch(r"https://[^\s()]+", target)
                    or target in ["#" + x["id"] for x in selected],
                    "Invalid link in " + block["id"],
                )
    require(not {"edition", "contents"}.intersection(pieces), "Reserved piece name")
    roles = {
        "article": "case-study-editor"
        if b.get("caseStudy")
        else "technical-editor-writer"
        if b["pack"] == "technical"
        else "features-writer",
        "chapter": "features-writer",
        "post": "social-community-editor",
        "script": "video-audio-producer",
        "email": "newsletter-editor",
        "landing": "franchise-adaptation-editor",
    }
    for piece in pieces.values():
        piece["role"] = roles[piece["channel"]]
    program = {
        "intent": intent,
        "languageReview": "pending" if intent == "translation" else "unspecified",
        "assets": assets,
        "credits": {k: v["credit"] for k, v in sources.items()},
        "modified": max(v["captured"] for v in sources.values()) + "T00:00:00Z",
        "schema": "house.edition/v2",
        "title": b["title"],
        "locale": b["locale"],
        "parent": parent,
        "house": house,
        "claims": claims,
        "blocks": blocks,
        "pieces": pieces,
        "reuses": reuses,
        "flags": flags,
        "manuscriptSha256": sha(manuscript),
        "commissionSha256": identity(b),
        "sources": {k: v["sha256"] for k, v in sources.items()},
        "compiler": identity(
            {
                f: sha((ROOT / "src" / f).read_bytes())
                for f in ("editions.py", "desk.py", "books.py")
            }
        ),
        "review": "pending",
        "externalEffect": False,
    }
    # A child has its own identity even when the editorial content is unchanged.
    program["contentId"] = identity(
        {
            k: v
            for k, v in program.items()
            if k not in ("parent", "commissionSha256", "intent")
        }
    )
    program["id"] = identity(program)
    brief = {
        "schema": SCHEMA,
        "title": b["title"],
        "audience": pack["audience"],
        "objective": pack["purpose"],
        "voice": pack["voice"],
        "sources": [{k: s[k] for k in ("id", "path", "url")} for s in sources.values()],
        "edition": program["id"],
    }
    return (
        brief,
        list(sources.values()),
        {
            **extras,
            "edition.json": program,
            "commission.json": b,
            "manuscript.md": manuscript,
        },
    )
