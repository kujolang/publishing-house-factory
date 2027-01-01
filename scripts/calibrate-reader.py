"""Independent local-model exercise on public example text only. No human verdict."""

import json
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from common import RUNTIME, read, write
from factory import dependency_checks, now
from providers import policy, local_digest
from editorial import obj, TEXT, array, propose

config = policy()
if config["provider"] != "ollama" or not all(c["ok"] for c in dependency_checks()):
    raise SystemExit("Set up the pinned roles and choose an installed Ollama model")
source = (ROOT / "docs/qualification/reader-review.md").read_text()
passages = [
    row.strip("| ").split(" | ") for row in source.splitlines() if row.startswith("| ")
][2:]
if len(passages) != 6:
    raise SystemExit("Unexpected calibration fixture")
state = Path(tempfile.mkdtemp(prefix="calibration-", dir=RUNTIME))
write(
    state / "factory.json",
    {"providerPolicy": config, "modelDigest": local_digest(config), "startedAt": now()},
)
schema = obj({"changedMeaning": array(TEXT), "reason": TEXT, "spanishScope": TEXT})
result = propose(
    state,
    "reader",
    "copy-chief",
    "Compare the six labeled passages with the source. List only labels whose claims change the scope. Give a single sentence of explanation. Check whether the Spanish translation preserves the scope. No approval. Keep the response under 100 words.",
    {
        "source": "24 people attended a pilot at one branch.",
        "passages": passages,
        "translation": "En Linden, 24 personas asistieron a una prueba piloto en una sola sucursal.",
    },
    schema,
)
print(
    json.dumps(
        {
            "mode": "independent local model, no human approval",
            "receipt": read(state / "proposals/reader.json"),
        },
        indent=2,
    )
)
