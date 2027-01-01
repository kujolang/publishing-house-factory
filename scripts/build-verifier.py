"""Build a separate offline verifier from trusted code. Never load code from an export."""

import hashlib
from pathlib import Path
import sys
from zipfile import ZipFile, ZipInfo

root = Path(__file__).resolve().parents[1]
target = Path(sys.argv[1])
with ZipFile(target, "x") as app:
    for name in ("common.py", "editions.py", "bundles.py"):
        app.writestr(ZipInfo(name), (root / "src" / name).read_bytes())
    app.writestr(
        ZipInfo("__main__.py"),
        """import sys,json
from bundles import verify_bundle
if len(sys.argv)!=3:raise SystemExit("Provide bundle directory and trusted SHA-256")
print(json.dumps(verify_bundle(*sys.argv[1:])))
""",
    )
print(hashlib.sha256(target.read_bytes()).hexdigest())
