#!/bin/sh
# Compare old and new verifiers on one real-tool campaign with synthetic proposals.
set -eu
cd "$(dirname "$0")/.."
root=$PWD
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
git archive e1588f51825b12a9249d014e898785fae4ef0b97 | tar -x -C "$tmp"
(
 cd "$tmp"
 npm ci --ignore-scripts
 npm run setup
 npm run doctor
 PYTHONPATH=tests python3 - <<'PY'
from pathlib import Path
import shutil
import test_integration as old
from unittest.mock import patch
target=Path('retained')
def retain(state):
    digest=original(state)
    if not target.exists():
        shutil.copytree(state,target)
        Path('digest').write_text(digest)
    return digest
original=old.verify_package
case=old.Integration('test_real_tools_complete_local_package_and_detect_drift')
with patch.object(old,'verify_package',retain):
    case.debug()
PY
)
for checkout in "$tmp" "$root" "$tmp"; do
 PYTHONPATH="$checkout/src" python3 - "$tmp" <<'PY'
import sys
from pathlib import Path
from common import verify_package
root=Path(sys.argv[1])
checksum=verify_package(root/'retained')
if checksum!=(root/'digest').read_text():raise SystemExit('Prior campaign changed')
print('Verified retained synthetic campaign',checksum)
PY
done
