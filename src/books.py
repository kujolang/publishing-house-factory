"""Trusted markup for local web, mail and reflowable EPUB editions."""

from html import escape
from io import BytesIO
from urllib.parse import urlsplit
import re
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED, ZIP_STORED
from editions import require

STYLE = """body{max-width:42em;margin:5% auto;padding:0 5%;line-height:1.55;color:#193830;background:#fffdf8;font-family:Georgia,serif;overflow-wrap:anywhere}h1,h2,h3{line-height:1.2}pre{white-space:pre-wrap}img{display:block;width:100%;max-width:100%;height:auto}figure{margin:2em 0}a{color:#005949}small,figcaption{font-family:sans-serif}"""


def booking_link(block):
    """Render the authored label and trailing HTTPS destination without rewriting copy."""
    cta = block.get("field") == "cta"
    post = block.get("channel") == "post" and block.get("field") == "body"
    if not (cta or post):
        return None
    label, separator, url = block["text"].rpartition(" — ")
    if not separator or not label.strip() or any(
        c.isspace() or ord(c) < 32 or c in '<>"\\' for c in url
    ):
        return None
    try:
        parts = urlsplit(url)
        if (parts.scheme != "https" or not parts.hostname or parts.username is not None
                or parts.port == 0):
            return None
    except ValueError:
        return None
    # Post bodies contain the entire message. Keep the prose outside the link.
    prefix = escape(label + separator) if post else ""
    text = escape(url if post else block["text"])
    return prefix + f'<a href="{escape(url)}">{text}</a>'


def markup(block):
    raw = block["text"]
    anchor = ' id="' + block["id"] + '"'
    if block["kind"] == "code":
        lines = raw.splitlines()
        require(
            len(lines) >= 3 and lines[0].startswith("```") and lines[-1] == "```",
            "Use a fenced code block at " + block["id"],
        )
        return (
            "<pre"
            + anchor
            + "><code>"
            + escape("\n".join(lines[1:-1]))
            + "</code></pre>"
        )
    link = booking_link(block)
    if link is not None:
        return "<p" + anchor + ">" + link + "</p>"
    text = escape(raw)
    text = re.sub(
        r"\[([^\]\n]+)\]\((https://[^\s()]+|#[a-z0-9-]+)\)",
        r'<a href="\2">\1</a>',
        text,
    )
    text = re.sub(r"`([^`\n]+)`", r"<code>\1</code>", text)
    if text.startswith("- "):
        return (
            "<ul"
            + anchor
            + ">"
            + "".join("<li>" + x[2:] + "</li>" for x in text.splitlines())
            + "</ul>"
        )
    if text.startswith("&gt; "):
        return "<blockquote" + anchor + "><p>" + text[5:] + "</p></blockquote>"
    head = re.match(r"^(#{1,3}) ", text)
    if head:
        tag = "h" + str(len(head[1]))
        text = text[head.end() :]
    else:
        tag = "aside" if block["kind"] == "note" else "p"
    return "<" + tag + anchor + ">" + text.replace("\n", "<br/>") + "</" + tag + ">"


def body(blocks, images):
    parts = []
    for b in blocks:
        parts.append(markup(b))
        if b["id"] in images:
            img = images[b["id"]]
            parts.append(
                f'<figure><img src="{img["id"]}.png" alt="{escape(img["alt"])}"/><figcaption>{escape(img["caption"])} · {escape(img["credit"])}</figcaption></figure>'
            )
    return "".join(parts)


def page(data, title, contents):
    lang = data["locale"]
    return f'<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="{lang}" lang="{lang}"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width, initial-scale=1"/><title>{escape(title)}</title><style>{STYLE}</style></head><body>{contents}</body></html>'


def book(data, assets):
    chapters = [k for k, v in data["pieces"].items() if v["channel"] == "chapter"]
    if not chapters:
        return {}
    images = {a["block"]: a for a in data["assets"]}
    entries = {}
    nav = []
    manifest = []
    order = []
    for index, key in enumerate(chapters, 1):
        blocks = [x for x in data["blocks"] if x["piece"] == key]
        title = blocks[0]["text"].lstrip("# ")
        contents = body(blocks, images)
        filename = f"chapter-{index}.xhtml"
        nav.append(f'<li><a href="{filename}">{escape(title)}</a></li>')
        manifest.append(
            f'<item id="ch{index}" href="{filename}" media-type="application/xhtml+xml"/>'
        )
        order.append(f'<itemref idref="ch{index}"/>')
        refs = sorted({s["claim"] for b in blocks for s in b["spans"]})
        if refs:
            contents += "<h2>Source notes</h2><ul>"
            for key in refs:
                claim = data["claims"][key]
                for source in claim["evidence"]:
                    credit = data["credits"][source["source"]]
                    contents += (
                        "<li>" + escape(credit + " • " + source["quote"]) + "</li>"
                    )
            contents += "</ul>"
        for b in blocks:
            if b["id"] in images:
                iid = images[b["id"]]["id"]
                filename_png = iid + ".png"
                entries[filename_png] = assets[filename_png]
                manifest.append(
                    f'<item id="img-{iid}" href="{filename_png}" media-type="image/png"/>'
                )
        entries[filename] = page(data, title, contents)
    links = "".join(nav)
    title = escape(data["title"])
    entries["nav.xhtml"] = page(
        data,
        data["title"],
        f'<nav xmlns:epub="http://www.idpf.org/2007/ops" epub:type="toc"><h1>{title}</h1><ol>{links}</ol></nav>',
    )
    entries[
        "package.opf"
    ] = f"""<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="edition">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="edition">urn:sha256:{data["id"]}</dc:identifier><dc:title>{title}</dc:title><dc:language>{data["locale"]}</dc:language><dc:publisher>{escape(data["house"]["effective"]["name"])}</dc:publisher><meta property="dcterms:modified">{data["modified"]}</meta></metadata>
<manifest><item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>{"".join(manifest)}</manifest>
<spine><itemref idref="nav"/>{"".join(order)}</spine></package>"""
    stream = BytesIO()
    with ZipFile(stream, "w") as archive:
        archive.writestr(
            ZipInfo("mimetype"), b"application/epub+zip", compress_type=ZIP_STORED
        )
        archive.writestr(
            ZipInfo("META-INF/container.xml"),
            '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="EPUB/package.opf" media-type="application/oebps-package+xml"/></rootfiles></container>',
        )
        for name, value in entries.items():
            archive.writestr(ZipInfo("EPUB/" + name), value, compress_type=ZIP_DEFLATED)
    return {
        "edition.epub": stream.getvalue(),
        "contents.html": page(data, data["title"], f"<h1>{title}</h1><ol>{links}</ol>"),
        **{k: v for k, v in entries.items() if k.startswith("chapter-")},
    }
