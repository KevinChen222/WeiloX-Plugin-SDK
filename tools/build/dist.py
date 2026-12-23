"""Make a cross-platform, deterministic archive from Git-tracked sources + locked JVM runtime."""
import hashlib
import json
from pathlib import Path
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[2]


def build():
    sdk = json.loads((ROOT / 'sdk-manifest.json').read_bytes())
    runtime = ROOT / 'tools/runtime'
    lock = json.loads((runtime / 'runtime.json').read_bytes())
    for field in ('sdkVersion', 'upstreamCommit'):
        if lock[field] != sdk[field]:
            raise SystemExit('Rebuild the matching runtime')
    files = subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0')[:-1]
    for name, digest in lock['sha256'].items():
        if hashlib.sha256((runtime / name).read_bytes()).hexdigest() != digest:
            raise SystemExit('Mismatch: ' + name)
        files.append('tools/runtime/' + name)
    files.append('tools/runtime/runtime.json')
    prefix = 'WeiloX-Plugin-SDK-' + sdk['sdkVersion']
    output = ROOT / 'dist' / (prefix + '.zip')
    output.parent.mkdir(exist_ok=True)
    with ZipFile(output, 'w') as z:
        for name in sorted(files):
            f = ROOT / name
            if f.is_symlink() or set(f.relative_to(ROOT).parts) & {'.weilox', 'node_modules', '__pycache__'}:
                raise SystemExit('Unexpected file ' + name)
            if name.startswith('.github/'):
                continue
            info = ZipInfo(prefix + '/' + name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, f.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9)
    line = hashlib.sha256(output.read_bytes()).hexdigest() + '  ' + output.name
    (output.parent / 'SHA256SUMS').write_bytes((line + '\n').encode())
    print(line)


if __name__ == '__main__':
    build()
