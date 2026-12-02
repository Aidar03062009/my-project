import subprocess
subprocess.run(['curl','--fail','--location','--retry','3','https://codeload.github.com/kuzia15/SAMP-Mobile/zip/c67c8bdfbc95840ec2d016c456a1a978bdef8fbf','-o','upstream.zip'],check=True)
import pathlib, zipfile
with zipfile.ZipFile('upstream.zip') as z:
    for item in z.infolist():
        if item.is_dir(): continue
        name = item.filename.split('/',1)[1]
        p = pathlib.Path('client') / name
        assert p.resolve().is_relative_to(pathlib.Path('client').resolve())
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(z.read(item))
import base64, hashlib, io, json, pathlib, zipfile
root = pathlib.Path.cwd()
client = root / 'client'
def tree_hash(folder):
    files = sorted((p.relative_to(folder).as_posix(), p) for p in folder.rglob('*') if p.is_file())
    return hashlib.sha256(''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {name}\n' for name,p in files).encode()).hexdigest(), len(files)
assert tree_hash(client) == ('24d6cacd083d8d8e6b6a49c0380925845a82fa48df5ddc1cfd52976781d67c05', 1484), 'Upstream archive differs from supplied SAMP.zip'
parts = ['00','01','02','03','04','05','06a','06b','07']
payload = ''.join(''.join((root / 'ci' / f'patch-{part}.b64').read_text().split()) for part in parts)
assert len(payload) == 45960, 'Incomplete payload'
with zipfile.ZipFile(io.BytesIO(base64.b64decode(payload, validate=True))) as z:
    for name in json.loads(z.read('delete.json')):
        (client / name).unlink()
    for name in z.namelist():
        if name == 'delete.json': continue
        target = root / name
        assert target.resolve().is_relative_to(root.resolve())
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(z.read(name))
assert tree_hash(client) == ('e24c9eb1d0567d511d434dba3973cb75d3c113522944b3d32b4b0abe08b76721', 1466), 'Patched client differs from Minimal 0.5'
print('Verified all 1466 client files: e24c9eb1d0567d511d434dba3973cb75d3c113522944b3d32b4b0abe08b76721')
