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

# The original, checksum-pinned converter is the source of the working UI.
# Embed its controls in the landing page rather than maintaining a second UI.
from html.parser import HTMLParser
import re

def replace_once(text, old, new):
    assert text.count(old) == 1, f'Expected exactly one occurrence: {old}'
    return text.replace(old, new, 1)

landing = OUT/'index.html'
legacy = OUT/'save-converter/index.html'
app = OUT/'save-converter/app.mjs'
html = landing.read_text(encoding='utf-8').replace('Swift Greninja', 'SwiftGreninja')
original = legacy.read_text(encoding='utf-8')
workspace = re.search(r'<section class="workspace" aria-label="Save converter">.*?</aside></section>', original, re.S)
assert workspace, 'Original converter controls not found'
controls = workspace.group(0).replace('<h2>Select your save</h2>', '<h3>Select your save</h3>')
controls = controls.replace('class="workspace"', 'class="converter-workspace" id="convert-save"')
html = replace_once(html, '<a class="button" href="save-converter/">Open save converter <span>→</span></a>', '<a class="button" href="#convert-save">Convert a save <span>→</span></a>')
html = replace_once(html, 'Beta tested in v3.0.5.', 'Tested and working in v3.0.4, v3.0.5 and v3.0.6.')
html = replace_once(html, 'I built the converter for English v1.5 → v3.0.4, with beta testing in v3.0.5. V3 adds English v1.0 support. The output is the v3.0.4 save format; it isn\'t a guarantee of compatibility with every newer build.', 'I built the converter for English v1.5 → v3.0.4. V3 adds English v1.0 support. I have also tested it successfully in v3.0.5 and v3.0.6. Some translation issues remain in the English game. The output still uses the v3.0.4 save format; this does not guarantee compatibility with every newer build.')
html = replace_once(html, '<tr><td>v3.0.6 / v3.1.0 and other builds</td><td>Not independently verified; use a backup and test carefully</td></tr>', '<tr><td>v3.0.6</td><td>Tested and working; some English translation issues remain</td></tr><tr><td>v3.1.0 and other builds</td><td>Not directly tested; use a backup and test carefully</td></tr>')
html = replace_once(html, '<h3>What it carries over</h3>', controls + '\n<h3>What it carries over</h3>')
html = replace_once(html, '<a class="button" href="save-converter/">Launch save converter →</a>', '<a class="button" href="#convert-save">Convert a save ↑</a>')
html = replace_once(html, '<script type="module" src="localisation/patcher.mjs"></script>', '<script type="module" src="save-converter/app.mjs?v=inline-v3"></script><script type="module" src="localisation/patcher.mjs"></script>')
# Worker URL resolution must follow the module, not the landing page URL.
js = app.read_text(encoding='utf-8')
js = replace_once(js, "new Worker('./worker.mjs?v=v3-restored',{type:'module'})", "new Worker(new URL('./worker.mjs?v=v3-restored',import.meta.url),{type:'module'})")
app.write_text(js, encoding='utf-8')
landing.write_text(html, encoding='utf-8')
# Keep bookmarks to the old converter working without a second interface.
legacy.write_text('<!doctype html><html lang="en-AU"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="refresh" content="0;url=../#convert-save"><title>Team Rocket Edition Save Converter</title><link rel="canonical" href="../"></head><body><p>The converter is now part of the main website. <a href="../#convert-save">Open the save converter</a>.</p></body></html>\n', encoding='utf-8')
# Ensure the two tools' DOM contracts can coexist without duplicate IDs.
class IDs(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
    def handle_starttag(self, tag, attrs):
        self.ids.extend(v for k, v in attrs if k == 'id')
parser = IDs()
parser.feed(html)
assert len(parser.ids) == len(set(parser.ids)), 'Duplicate IDs on integrated page'
required = set(re.findall(r"\$\('([^']+)'\)", js)) | {'download','changes-download','report-download','rom','rom-drop','backup','apply','patch-status','patched','convert-save'}
assert required <= set(parser.ids), f'Missing UI controls: {required - set(parser.ids)}'
assert 'href="save-converter/"' not in html and '<iframe' not in html
assert 'new Worker(new URL(' in js
assert 'v3.0.6' in html and 'translation issues remain' in html
print('PASS: integrated converter controls, same-page navigation, module-relative worker and compatibility copy')

with (OUT/'styles.css').open('a', encoding='utf-8') as f:
    f.write("\n/* Integrated save converter: use the launcher palette and spacing. */\n.converter-workspace{display:grid;grid-template-columns:minmax(0,1.65fr) minmax(0,1fr);gap:20px;align-items:start;scroll-margin-top:18px;margin:24px 0}\n.converter-workspace .patch-card,.converter-workspace .guide{min-width:0;background:var(--panel2);border:1px solid var(--line);padding:20px;border-radius:7px}\n.converter-workspace .card-head{display:flex;align-items:center;gap:10px;margin-bottom:16px}\n.converter-workspace h3{margin:0 0 8px;font-size:18px}\n.converter-workspace .card-head h3{margin:0}\n.converter-workspace .step,.converter-workspace .eyebrow{font:700 12px/1.5 ui-monospace,monospace;color:var(--red)}\n.converter-workspace .file-tag{margin-left:auto;font:700 10px/1.5 ui-monospace,monospace;border:1px solid var(--line);padding:4px;white-space:nowrap}\n.converter-workspace .source-label{display:block;font-size:14px;font-weight:700;margin-bottom:6px}\n.converter-workspace select{width:100%;max-width:100%;background:var(--bg);color:var(--ink);border:1px solid #8b555d;border-radius:5px;padding:12px;font:inherit}\n.converter-workspace .drop{position:relative;min-height:145px;text-align:center;justify-content:center}\n.converter-workspace .drop input{position:absolute;inset:0;opacity:0;width:100%;height:100%;cursor:pointer}\n.converter-workspace .drop:focus-within{outline:3px solid #ffb4b8;outline-offset:3px}\n.converter-workspace .drop svg{color:var(--red)}\n.converter-workspace .help,.converter-workspace .status{font-size:13px;color:var(--muted);overflow-wrap:anywhere}\n.converter-workspace .status.error{color:#ff989c}\n.converter-workspace .first-load,.converter-workspace .notice{font-size:13px;border-left:2px solid var(--red);background:var(--bg);padding:12px;margin:14px 0;border-radius:4px}\n.converter-workspace .first-load p,.converter-workspace .notice p{margin:6px 0}\n.converter-workspace .notice .ack{margin:12px 0 0;align-items:flex-start}\n.converter-workspace .ack input{flex-shrink:0;margin-top:5px}\n.converter-workspace .primary{display:flex;width:100%;justify-content:space-between;align-items:center;gap:10px;text-align:left;border:1px solid transparent;background:#bc3542;color:white;box-shadow:0 3px #711d27;border-radius:5px;padding:12px 16px;font:700 15px/1.35 system-ui,sans-serif;text-decoration:none;cursor:pointer}\n.converter-workspace .primary:hover{background:#d54450}\n.converter-workspace .primary:disabled{opacity:.45;cursor:not-allowed}\n.converter-workspace .guide ol{list-style:none;padding:0}\n.converter-workspace .guide li{display:flex;gap:12px;margin:18px 0}\n.converter-workspace .guide li>span{color:var(--red);font:700 12px/1.5 ui-monospace,monospace}\n.converter-workspace .guide li p,.converter-workspace .privacy p{font-size:13px;color:var(--muted);margin:0}\n.converter-workspace .privacy{display:flex;gap:12px;border-top:1px solid var(--line);padding-top:14px}\n.converter-workspace .result{border-top:1px solid var(--line);padding-top:16px;margin-top:16px}\n.converter-workspace .success-heading{display:flex;align-items:center;gap:8px;color:#b9e8c9}\n.converter-workspace .warnings{font-size:13px;color:#e9d1b4}\n.converter-workspace .report-link{display:block;margin:12px 0;text-align:center;overflow-wrap:anywhere}\n.converter-workspace pre{white-space:pre-wrap;overflow-wrap:anywhere;max-height:400px;overflow:auto;padding:10px;background:var(--bg);font-size:12px}\n@media(max-width:760px){.converter-workspace{grid-template-columns:minmax(0,1fr)}.converter-workspace .patch-card,.converter-workspace .guide{padding:15px}}\n")

