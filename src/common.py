"""Trusted local I/O and canonical tool boundaries."""
from contextlib import closing, contextmanager
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / '.runtime'
DEPS = RUNTIME / 'deps'
RUNS = RUNTIME / 'runs'
KUJO = DEPS / 'kujo/target/release/kujo'


MAX_ARTIFACT = 64 * 1024 * 1024
MAX_JSON = 8 * 1024 * 1024
MAX_PACKAGE_FILES = 4096
MAX_PACKAGE_BYTES = 256 * 1024 * 1024
PACKAGE_ROOTS = ('input', 'output', 'phases', 'proposals', 'requests')
PACKAGE_EXCLUSIONS = {'output/package.json', 'phases/format-production.json'}
DIRECTORY_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW


@contextmanager
def open_directory(path, *, parent_fd=None):
    descriptor = os.open(path,DIRECTORY_FLAGS,dir_fd=parent_fd)
    try:
        yield descriptor
    finally:
        os.close(descriptor)


@contextmanager
def open_regular(path, limit=MAX_ARTIFACT, *, parent_fd=None):
    path = Path(path)
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent_fd)
    with os.fdopen(descriptor, 'rb') as handle:
        initial = os.fstat(descriptor)
        if not stat.S_ISREG(initial.st_mode) or initial.st_size > limit:
            raise ValueError('Expected a bounded regular file')
        yield handle, initial.st_size
        def stamp(info):
            return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)
        if (stamp(initial) != stamp(os.fstat(descriptor)) or
                stamp(initial) != stamp(os.stat(path, dir_fd=parent_fd, follow_symlinks=False))):
            raise ValueError('File changed while reading')


def read_bytes(path, limit, *, parent_fd=None):
    with open_regular(path, limit, parent_fd=parent_fd) as (handle, size):
        value = handle.read(size + 1)
        if len(value) != size:
            raise ValueError('File size changed while reading')
    return value


def read(path, limit=MAX_JSON, *, parent_fd=None):
    return json.loads(read_bytes(path, limit, parent_fd=parent_fd).decode('utf-8'))


def fingerprint(path, limit=MAX_ARTIFACT, *, parent_fd=None):
    checksum = hashlib.sha256()
    with open_regular(path, limit, parent_fd=parent_fd) as (handle, size):
        remaining = size
        while remaining:
            chunk = handle.read(min(remaining, 1024*1024))
            if not chunk:
                raise ValueError('File was truncated while reading')
            remaining -= len(chunk)
            checksum.update(chunk)
        if handle.read(1):
            raise ValueError('File grew while reading')
    return checksum.hexdigest(), size


def digest(path):
    return fingerprint(path)[0]


def write(p, value):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=p.parent, prefix='.write-')
    try:
        if isinstance(value, (bytes, str)):
            with os.fdopen(fd, 'wb') as f:
                f.write(value.encode('utf-8') if isinstance(value, str) else value)
        else:
            with os.fdopen(fd, 'w', encoding='utf-8', newline='\n') as f:
                json.dump(value, f, indent=2, ensure_ascii=False)
                f.write('\n')
        os.replace(tmp, p)
    finally:
        if Path(tmp).exists():
            Path(tmp).unlink()
    return p


def identifier(s):
    if not isinstance(s, str) or not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,79}', s):
        raise ValueError('Invalid identifier')
    return s


def confined(base, relative):
    base = Path(base)
    if base.is_symlink() or not isinstance(relative, str) or not relative or '\\' in relative or '\x00' in relative:
        raise ValueError('Invalid artifact path')
    base = base.resolve()
    p = Path(relative)
    if p.is_absolute() or '..' in p.parts:
        raise ValueError('Path must stay inside its root')
    current = base
    for part in p.parts:
        current = current / part
        if current.is_symlink():
            raise ValueError('Symlinks are not accepted')
    p = (base / p).resolve()
    if not p.is_relative_to(base) or p == base:
        raise ValueError('Path must stay inside its root')
    return p


def load_operator():
    spec = importlib.util.spec_from_file_location('canonical_operator', DEPS / 'kujo-workflows/publishing-house-operator/operator.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def tool(state, name, command, payload=None, record_id=None, artifact=None, actor='publishing-factory'):
    """Replay immutable operations only when the exact prior input is unchanged."""
    state = Path(state)
    args = [str(KUJO), 'run', str(DEPS / name / f'{name}.kujo'), '--', *command.split(), '--state', str(state / name), '--json']
    cache = None
    if payload is not None:
        identifier(record_id)
        payload = {'schema_version':'1.0.0', **payload}
        signature = hashlib.sha256(json.dumps({'payload':payload,'command':command,'artifact':str(artifact),'sha256':digest(artifact) if artifact else None,'actor':actor}, sort_keys=True).encode()).hexdigest()
        cache = state / 'tool-receipts' / name / f'{record_id}.json'
        if cache.exists():
            prior = read(cache)
            if prior['input_sha256'] != signature:
                raise ValueError(f'Immutable tool input changed: {name}/{record_id}')
            # Revalidate the real tool record, not only the cache.
            check = subprocess.run(args[:3] + ['--','verify' if name == 'dossier' else 'validate','--state',str(state/name),'--id',record_id,'--json'], capture_output=True, text=True, timeout=60, cwd=DEPS/name)
            if check.returncode:
                raise ValueError('Prior tool record failed validation')
            return prior['response']
        # A durable intent distinguishes a lost receipt from an unrelated occupied ID.
        intent = confined(state, f'tool-intents/{name}/{record_id}.json')
        canonical = confined(state, f'{name}/records/{record_id}.json')
        phase = read(confined(state, 'items/campaign.json'))['phase_index']
        expected = {'phase':phase,'input_sha256':signature,'name':name,'record':record_id}
        input_path = confined(state, f'tool-inputs/{name}/{record_id}.json')
        if intent.exists() and read(intent) != expected:
            raise ValueError('Conflicting tool intent. Preserve this run and inspect the record.')
        if canonical.exists():
            if not intent.exists() or read(input_path) != payload:
                raise ValueError('Cannot reconcile an unbound canonical record')
            record = read(canonical)
            actual = record.get('artifact')
            expected_artifact = None
            if artifact:
                expected_artifact = {'path':str(artifact),'sha256':digest(artifact),'bytes':artifact.stat().st_size}
            if (record.get('id') != record_id or record.get('actor') != actor or
                    record.get('command') != command or record.get('payload') != payload or
                    actual != expected_artifact):
                raise ValueError('Ambiguous canonical record. Reconciliation refused.')
            check = subprocess.run(args[:3]+['--','verify' if name=='dossier' else 'validate',
                '--state',str(state/name),'--id',record_id,'--json'], capture_output=True,
                text=True, timeout=60, cwd=DEPS/name)
            if check.returncode or not json.loads(check.stdout).get('ok') or read(canonical)!=record:
                raise ValueError('Canonical reconciliation check failed')
            response = {'ok':True,'data':{'record':record},'reconciled':True}
            write(cache, {'input_sha256':signature,'response':response})
            return response
        write(input_path, payload)
        write(intent, expected)
        args += ['--input',str(input_path),'--id',record_id,'--actor',actor]
        if artifact:
            args += ['--path',str(artifact)]
    p = subprocess.run(args, capture_output=True, text=True, timeout=90, cwd=DEPS/name)
    try:
        response = json.loads(p.stdout)
    except ValueError:
        raise ValueError(f'{name} did not return JSON') from None
    if p.returncode or not response.get('ok'):
        raise ValueError(f'{name}: {response.get("error_code")}: {response.get("error")}')
    if cache:
        write(cache, {'input_sha256':signature,'response':response})
    return response


def iter_package_files(state, expected_paths=None):
    state = Path(state)
    if state.is_symlink():
        raise ValueError('Expected a plain campaign directory')
    state = state.resolve()
    file_count = 0
    total = 0
    entries = 0

    def scan(directory, prefix, depth):
        nonlocal entries, file_count, total
        if depth > 32:
            raise ValueError('Package exceeds directory depth limit')
        with os.scandir(directory) as scan_entries:
            for entry in scan_entries:
                entries += 1
                if entries > MAX_PACKAGE_FILES * 2:
                    raise ValueError('Package exceeds entry limit')
                relative = prefix + entry.name
                if entry.is_symlink():
                    raise ValueError('Package contains a symlink')
                if entry.is_dir(follow_symlinks=False):
                    with open_directory(entry.name,parent_fd=directory) as child:
                        yield from scan(child,relative+'/',depth+1)
                elif not entry.is_file(follow_symlinks=False):
                    raise ValueError('Package contains a special file')
                elif relative not in PACKAGE_EXCLUSIONS:
                    if file_count >= MAX_PACKAGE_FILES:
                        raise ValueError('Package exceeds file count')
                    if expected_paths is not None and relative not in expected_paths:
                        raise ValueError('Package drift: unexpected retained files')
                    checksum, size = fingerprint(entry.name,min(MAX_ARTIFACT,MAX_PACKAGE_BYTES-total),parent_fd=directory)
                    total += size
                    file_count += 1
                    yield {'path':relative,'sha256':checksum,'bytes':size}

    with open_directory(state) as root:
        for folder in PACKAGE_ROOTS:
            try:
                os.stat(folder,dir_fd=root,follow_symlinks=False)
            except FileNotFoundError:
                continue
            with open_directory(folder,parent_fd=root) as directory:
                yield from scan(directory,folder+'/',0)


def package_files(state):
    return sorted(iter_package_files(state), key=lambda entry: Path(entry['path']))


def verify_package(state):
    state = Path(state)
    raw = read_bytes(confined(state, 'output/package.json'), MAX_JSON)
    m = json.loads(raw.decode('utf-8'))
    if (not isinstance(m, dict) or m.get('schema') not in ('kujo.publishing-house-factory.package/v1','kujo.publishing-house-factory.package/v2') or
            m.get('externalEffect', False) is not False or
            m.get('status', 'AWAITING_HUMAN_REVIEW') != 'AWAITING_HUMAN_REVIEW' or
            not isinstance(m.get('files'), list) or not 1 <= len(m['files']) <= MAX_PACKAGE_FILES):
        raise ValueError('Invalid package manifest')
    if m['schema'].endswith('/v2'):
        index = read(confined(state,'output/index.json'))
        edition = read(confined(state,'input/edition.json'))
        if (m.get('review')!='unverified' or m.get('externalEffect') is not False or
                m.get('status')!='AWAITING_HUMAN_REVIEW' or m.get('edition')!=edition['id'] or
                index['edition']!=edition['id'] or m.get('parent')!=edition['parent']):
            raise ValueError('Invalid edition review boundary')
        pieces = index['files']
        if not isinstance(pieces,dict) or not pieces or any(Path(name).name!=name for name in pieces):
            raise ValueError('Invalid piece inventory')
        if index.get('blocks')!=edition.get('blocks'):
            raise ValueError('Piece mapping drift')
    pending = {}
    for expected in m['files']:
        if not isinstance(expected, dict) or not isinstance(expected.get('path'), str):
            raise ValueError('Invalid package entry')
        relative = expected['path']
        if relative in pending:
            raise ValueError(f'Package drift: {relative}')
        pending[relative] = expected
    if m['schema'].endswith('/v2'):
        # Compare the two inventories, then hash each retained file once.
        actual = {path[len('output/pieces/'):]:row.get('sha256')
                  for path,row in pending.items() if path.startswith('output/pieces/')}
        if actual != pieces:
            raise ValueError('Piece inventory changed')
    with closing(iter_package_files(state, pending.keys())) as entries:
        for entry in entries:
            relative = entry['path']
            expected = pending.pop(relative)
            if (entry['sha256'] != expected.get('sha256') or
                    ('bytes' in expected and (type(expected['bytes']) is not int or entry['bytes'] != expected['bytes']))):
                raise ValueError(f'Package drift: {relative}')
    if pending:
        raise ValueError(f'Package drift: {next(iter(pending))}')
    return hashlib.sha256(raw).hexdigest()
