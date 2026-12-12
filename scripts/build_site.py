from pathlib import Path
import hashlib, json, shutil, struct, zipfile, zlib, io
ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'site'
OUT = ROOT / '_site'
M = json.loads((ROOT/'vendor/assets.json').read_text())
def verify(data, h, name):
    assert hashlib.sha256(data).hexdigest() == h, f'Hash mismatch: {name}'
    return data
if OUT.exists(): shutil.rmtree(OUT)
shutil.copytree(SITE, OUT)
archive = b''.join(verify((ROOT / 'vendor' / p['name']).read_bytes(), p['sha256'], p['name']) for p in M['parts'])
verify(archive, M['archive_sha256'], 'asset archive')
with zipfile.ZipFile(io.BytesIO(archive)) as z:
    assert set(z.namelist()) == set(M['archive_files']), 'Unexpected asset archive paths'
    for name in M['archive_files']:
        path = OUT / name
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(z.read(name))
for name, h in M['published_files'].items(): verify((OUT/name).read_bytes(), h, name)
with zipfile.ZipFile(OUT/'downloads/Rocket_Save_Patcher.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for name in ('TRE_Save_Converter_v3.html','TRE_Save_Converter_v3_Patch_Notes.txt'):
        z.write(OUT/'downloads'/name, name)
with zipfile.ZipFile(OUT/'downloads/Rocket_Save_Patcher.zip') as z:
    for name in z.namelist(): assert z.read(name)==(OUT/'downloads'/name).read_bytes()
p=(OUT/'downloads/TRE_3.06_Convention_Fixes_v2.1.bps').read_bytes()
assert p[:4]==b'BPS1'
assert struct.unpack('<III',p[-12:])==(0x9897DD8C,0x5900CAD8,zlib.crc32(p[:-4]))
verify(p,'89538f40f432e2c701d6b95ef344e556952a4c337662febd13d7c904b49fea58','3.06 BPS')
assert not [p for p in OUT.rglob('*') if p.suffix.lower() in {'.gba','.sav','.svs'}], 'ROM or personal save present'
for name in ('index.html','styles.css','localisation/patcher.mjs','localisation/TRE_Convention_Fixes_Patcher_v2.1.html','save-converter/index.html','save-converter/worker.mjs','save-converter/engine.zip'):
    assert (OUT/name).is_file(), f'Missing site file: {name}'
(OUT/'.nojekyll').touch()
print('PASS: verified complete v3 save converter, v2.1 BPS, static launcher and offline bundle')
