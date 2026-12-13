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
# Public-facing wording, based on the author's community writing style.
for old, new in [["Choose your tool","Save converter and localisation patch"],["I put these tools together to help people keep playing Team Rocket Edition without having to start their adventure again, and to tidy up some of the remaining English interface issues. They're independent fan-made tools, not a new version of the game or a translation.","I've put together a save converter for people who played the older English releases of Team Rocket Edition and don't want to start over. I've also made a patch to fix some of the issues in SwiftGreninja's unofficial English translation."],["Move your English v1.0 or v1.5 Johto save to the newer v3.0.4 save format. Tested and working in v3.0.4, v3.0.5 and v3.0.6.","Convert your English v1.0 or v1.5 Johto save for use in v3.0.4, v3.0.5 or v3.0.6."],["Optional English interface and presentation fixes for SwiftGreninja's unofficial English translation. Separate from save conversion.","Fixes some of the English text and UI issues in SwiftGreninja's unofficial translation. You don't need this patch to convert your save."],["Compatibility &amp; features","Supported versions"],["Both tools run locally in your browser. No ROMs or personal saves are distributed or uploaded.","Both tools run in your browser. Your ROM and save files aren't uploaded."],["The older English Johto releases use a different save structure. Simply renaming an old save or loading it directly in a newer build may give you a corrupted-save error, even when it works perfectly in the original game.","If you've played the English v1.0 or v1.5 Johto release, you may have noticed that your save doesn't work in the newer versions. This is because the save data is stored differently, not necessarily because your save is corrupt."],["I built the converter for English v1.5 → v3.0.4. V3 adds English v1.0 support. I have also tested it successfully in v3.0.5 and v3.0.6. Some translation issues remain in the English game. The output still uses the v3.0.4 save format; this does not guarantee compatibility with every newer build.","I originally made this to convert v1.5 saves to v3.0.4. I've since added support for v1.0 saves and tested the converter successfully in v3.0.5 and v3.0.6. Some translation issues remain in the English game. The converter still outputs a v3.0.4 format save. I haven't tested it in v3.1.0."],["v3.0.4 format; experimental, limited sample testing","v3.0.4 save format (limited testing of v1.0 saves)"],["v3.0.4 format; regression tested","v3.0.4 save format (tested)"],["Beta-tested target","Tested and working"],["Not directly tested; use a backup and test carefully","Not tested"],["What it carries over","What gets transferred?"],["What I need you to know","Known limitations"],["A test release, with known limits.","This converter is still experimental."],["Some story and trainer mappings remain unverified. Certain unsupported data will stop conversion. Keep your original save and test the converted copy before continuing your adventure.","I haven't tested every story flag or trainer battle. Some unsupported data will also cause the conversion to fail. Please keep your original save and check that the converted save works before continuing."],["I have a backup and want an experimental conversion for the supported releases.","I've backed up my original save."],["Your converted copy is ready","Conversion complete"],["Download readable change report (.txt)","Download change report (.txt)"],["Download detailed conversion report (.json)","Download technical report (.json)"],["View change summary","View changes"],["HOW IT WORKS","HOW TO USE THE CONVERTER"],["Choose your original","Select your save"],["Select your own English v1.0 or v1.5 save or supported .svs. No ROM or installation needed.","Select your English v1.0 or v1.5 .sav file (or a supported .svs file). You don't need to select a ROM."],["Convert on your device","Convert the save"],["The converter reads your save, translates its supported data, and validates the result.","Tick the backup box and click Convert save."],["Download and continue","Load the converted save"],["Import the new save using your emulator’s battery-save import. Check the first-load guidance below.","Download the converted .sav and load it in your emulator. Check your Pokémon, items and story progress before saving again."],["Your save stays yours.","Your original save won't be changed."],["Conversion happens in your browser. Your save is never uploaded, and your original file is never overwritten.","The conversion runs locally in your browser. Your save isn't uploaded anywhere."],["First-load and location fixes included","Map and location fixes"],["The converter refreshes old cached map tiles so the newer game builds the room correctly on its first load. Maps with no NPCs, including the tested elevator, now convert correctly. Saved positions and changed warp locations are aligned when map layouts differ.","The converter clears the old map tile data so the room loads correctly in the newer game. I've also fixed a conversion error in rooms with no NPCs (including the elevator) and accounted for changes to map and warp locations."],["If saved coordinates are stale or their source tile has no target counterpart, the converter moves the player to an in-bounds target location and records the adjustment in the report. Keep your original backup and review the location before saving. Please report any remaining tile or sprite issues.","If your saved position no longer exists in the newer version of a map, the converter moves you to a valid position and notes it in the report. If you're still having issues with tiles, sprites or movement, please let me know."],["The goal is to improve English conventions, not rewrite story dialogue or change the game's mechanics.","I've mainly focused on fixing text and UI issues. This isn't a new translation and I haven't intentionally changed the game's mechanics."],["Exact 3.06 patch (recommended for this build)","Patch for unofficial English v3.0.6"],["Requires the clean, matching <strong>unofficial English 3.06</strong> ROM. This BPS delta recreates the supplied v2.1 build byte-for-byte. It will reject different ROMs in the browser patcher.","Use an unmodified copy of the <strong>unofficial English v3.0.6</strong> ROM with the CRC32 listed below. If your ROM doesn't match, this patch won't apply."],["Patch your own ROM","Apply the patch"],["Verify &amp; apply v2.1","Apply patch"],["Choose the required ROM to begin.","Select your ROM."],["Original adaptive patcher: other versions and optional fixes","Patcher for other versions"],["Technical fingerprints and verification","ROM and patch checksums"],["Testing &amp; bug reports","Bug reports"],["If something doesn't work, please let me know. I won't be able to fix an issue I don't know about!","If you find a bug, please let me know!"],["These tools are possible because of their work. Please support the original project.","Please support the original project."],["Fan-made tools by","Tools by"]]:
    assert old in html, f'Missing copy: {old}'
    html = html.replace(old, new)
for old, new in [["File selected. Confirm the notice, then convert.","File selected. Tick the backup box and click Convert save."],["Save state selected. Only its last in-game battery save will be converted. Confirm the notice, then convert.","Save state selected. Only the last in-game save will be converted. Tick the backup box and click Convert save."],["Source version selected. Confirm the notice, then convert.","Source version selected. Tick the backup box and click Convert save."],["Review before you play","Please check the following"],["Conversion finished. Download your new save and keep the reports.","Conversion complete. Download your converted save and keep the reports."],["Preparing your save…","Reading save..."],["Story/trainer mappings and PC mail remain unverified. A successful conversion is not a full campaign compatibility guarantee.","I haven't tested every story or trainer flag. PC mail isn't migrated. Please check your progress in-game."],["The exact v3.1.0 ROM has not been directly tested.","I haven't tested the converter in v3.1.0."],["Choose a file to begin.","Select your save file."]]:
    assert old in js, f'Missing converter message: {old}'
    js = js.replace(old, new)
assert 'A test release, with known limits.' not in html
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

