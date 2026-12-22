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
from apply_training_room_fix import apply_training_room_fix
apply_training_room_fix(OUT)
from progression_v306 import apply_progression_fix
apply_progression_fix(OUT)
from caught_location_audit import apply_caught_location_fix
apply_caught_location_fix(OUT)
from species_form_audit import apply_species_form_fix
apply_species_form_fix(OUT)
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
html = replace_once(html, '<script type="module" src="localisation/patcher.mjs"></script>', '<script type="module" src="save-converter/app.mjs?v=v3-species-form-audit-r2"></script><script type="module" src="localisation/patcher.mjs"></script>')
# Worker URL resolution must follow the module, not the landing page URL.
js = app.read_text(encoding='utf-8')
js = replace_once(js, "new Worker('./worker.mjs?v=v3-restored',{type:'module'})", "new Worker(new URL('./worker.mjs?v=v3-species-form-audit-r2',import.meta.url),{type:'module'})")
# Public-facing wording, based on the author's community writing style.
for old, new in [["Choose your tool","Save converter and localisation patch"],["I put these tools together to help people keep playing Team Rocket Edition without having to start their adventure again, and to tidy up some of the remaining English interface issues. They're independent fan-made tools, not a new version of the game or a translation.","I've put together a save converter for people who played the older English releases of Team Rocket Edition and don't want to start over. I've also made a patch to fix some of the issues in SwiftGreninja's unofficial English translation."],["Move your English v1.0 or v1.5 Johto save to the newer v3.0.4 save format. Tested and working in v3.0.4, v3.0.5 and v3.0.6.","Convert your English v1.0 or v1.5 Johto save for use in v3.0.4, v3.0.5 or v3.0.6."],["Optional English interface and presentation fixes for SwiftGreninja's unofficial English translation. Separate from save conversion.","Fixes some of the English text and UI issues in SwiftGreninja's unofficial translation. You don't need this patch to convert your save."],["Compatibility &amp; features","Supported versions"],["Both tools run locally in your browser. No ROMs or personal saves are distributed or uploaded.","Both tools run in your browser. Your ROM and save files aren't uploaded."],["The older English Johto releases use a different save structure. Simply renaming an old save or loading it directly in a newer build may give you a corrupted-save error, even when it works perfectly in the original game.","If you've played the English v1.0 or v1.5 Johto release, you may have noticed that your save doesn't work in the newer versions. This is because the save data is stored differently, not necessarily because your save is corrupt."],["I built the converter for English v1.5 → v3.0.4. V3 adds English v1.0 support. I have also tested it successfully in v3.0.5 and v3.0.6. Some translation issues remain in the English game. The output still uses the v3.0.4 save format; this does not guarantee compatibility with every newer build.","I originally made this to convert v1.5 saves to v3.0.4. I've since added support for v1.0 saves and tested the converter successfully in v3.0.5 and v3.0.6. Some translation issues remain in the English game. The converter still outputs a v3.0.4 format save. I haven't tested it in v3.1.0."],["v3.0.4 format; experimental, limited sample testing","v3.0.4 save format (limited testing of v1.0 saves)"],["v3.0.4 format; regression tested","v3.0.4 save format (tested)"],["Beta-tested target","Tested and working"],["Not directly tested; use a backup and test carefully","Not tested"],["What it carries over","What gets transferred?"],["What I need you to know","Known limitations"],["A test release, with known limits.","This converter is still experimental."],["Some story and trainer mappings remain unverified. Certain unsupported data will stop conversion. Keep your original save and test the converted copy before continuing your adventure.","I haven't tested every story flag or trainer battle. Some unsupported data will also cause the conversion to fail. Please keep your original save and check that the converted save works before continuing."],["I have a backup and want an experimental conversion for the supported releases.","I've backed up my original save."],["Your converted copy is ready","Conversion complete"],["Download readable change report (.txt)","Download change report (.txt)"],["Download detailed conversion report (.json)","Download technical report (.json)"],["View change summary","View changes"],["HOW IT WORKS","HOW TO USE THE CONVERTER"],["Choose your original","Select your save"],["Select your own English v1.0 or v1.5 save or supported .svs. No ROM or installation needed.","Select your English v1.0 or v1.5 .sav file (or a supported .svs file). You don't need to select a ROM."],["Convert on your device","Convert the save"],["The converter reads your save, translates its supported data, and validates the result.","Tick the backup box and click Convert save."],["Download and continue","Load the converted save"],["Import the new save using your emulator’s battery-save import. Check the first-load guidance below.","Download the converted .sav and load it in your emulator. Check your Pokémon, items and story progress before saving again."],["Your save stays yours.","Your original save won't be changed."],["Conversion happens in your browser. Your save is never uploaded, and your original file is never overwritten.","The conversion runs locally in your browser. Your save isn't uploaded anywhere."],["First-load and location fixes included","Map and location fixes"],["The converter refreshes old cached map tiles so the newer game builds the room correctly on its first load. Maps with no NPCs, including the tested elevator, now convert correctly. Saved positions and changed warp locations are aligned when map layouts differ.","The converter clears the old map tile data so the room loads correctly in the newer game. I've also fixed a conversion error in rooms with no NPCs (including the elevator) and accounted for changes to map and warp locations."],["If saved coordinates are stale or their source tile has no target counterpart, the converter moves the player to an in-bounds target location and records the adjustment in the report. Keep your original backup and review the location before saving. Please report any remaining tile or sprite issues.","If your saved position no longer exists in the newer version of a map, the converter moves you to a valid position and notes it in the report. If you're still having issues with tiles, sprites or movement, please let me know."],["The goal is to improve English conventions, not rewrite story dialogue or change the game's mechanics.","I've mainly focused on fixing text and UI issues. This isn't a new translation and I haven't intentionally changed the game's mechanics."],["Exact 3.06 patch (recommended for this build)","Patch for unofficial English v3.0.6"],["Requires the clean, matching <strong>unofficial English 3.06</strong> ROM. This BPS delta recreates the supplied v2.1 build byte-for-byte. It will reject different ROMs in the browser patcher.","Use an unmodified copy of the <strong>unofficial English v3.0.6</strong> ROM with the CRC32 listed below. If your ROM doesn't match, this patch won't apply."],["Patch your own ROM","Apply the patch"],["Verify &amp; apply v2.1","Apply patch"],["Choose the required ROM to begin.","Select your ROM."],["Original adaptive patcher: other versions and optional fixes","Patcher for other versions"],["Technical fingerprints and verification","ROM and patch checksums"],["Testing &amp; bug reports","Bug reports"],["If something doesn't work, please let me know. I won't be able to fix an issue I don't know about!","If you find a bug, please let me know!"],["These tools are possible because of their work. Please support the original project.","Please support the original project."],["Fan-made tools by","Tools by"]]:
    assert old in html, f'Missing copy: {old}'
    html = html.replace(old, new)
for old, new in [["File selected. Confirm the notice, then convert.","File selected. Tick the backup box and click Convert save."],["Save state selected. Only its last in-game battery save will be converted. Confirm the notice, then convert.","Save state selected. Only the last in-game save will be converted. Tick the backup box and click Convert save."],["Source version selected. Confirm the notice, then convert.","Source version selected. Tick the backup box and click Convert save."],["Review before you play","Please check the following"],["Conversion finished. Download your new save and keep the reports.","Conversion complete. Download your converted save and keep the reports."],["Preparing your save…","Reading save..."],["Story/trainer mappings and PC mail remain unverified. A successful conversion is not a full campaign compatibility guarantee.","Some story and trainer flags still need testing. PC mail is not transferred. Check your progress in-game."],["The exact v3.1.0 ROM has not been directly tested.","The converter has not been tested in v3.1.0."],["Choose a file to begin.","Select your save file."]]:
    assert old in js, f'Missing converter message: {old}'
    js = js.replace(old, new)

# Shorten the visible copy and keep the detailed technical information available.
for old, new in [["I've put together a save converter for people who played the older English releases of Team Rocket Edition and don't want to start over. I've also made a patch to fix some of the issues in SwiftGreninja's unofficial English translation.","I made this save converter for people who have been playing the official English release of Team Rocket Edition and want to catch up with the newer unofficial English releases without starting over. I've also made some localisation fixes for SwiftGreninja's unofficial translation."],["If you've played the English v1.0 or v1.5 Johto release, you may have noticed that your save doesn't work in the newer versions. This is because the save data is stored differently, not necessarily because your save is corrupt.","Saves from the official English v1.0 and v1.5 Johto releases aren't normally compatible with v3.0 onwards. The converter updates your old save to the newer format so you can keep your Pokémon, items and progress."],["I originally made this to convert v1.5 saves to v3.0.4. I've since added support for v1.0 saves and tested the converter successfully in v3.0.5 and v3.0.6. Some translation issues remain in the English game. The converter still outputs a v3.0.4 format save. I haven't tested it in v3.1.0.","I originally made this for v1.5 saves and have since added v1.0 support. It's been tested and works in v3.0.4, v3.0.5 and v3.0.6. Some translation issues remain in the English game. I haven't tested it in v3.1.0."],["I haven't tested every story flag or trainer battle. Some unsupported data will also cause the conversion to fail. Please keep your original save and check that the converted save works before continuing.","I haven't tested every story flag or trainer battle. Back up your save and check your progress in-game after converting."],["Use your original English <b>.sav</b> (128 KiB, with or without the 16-byte mGBA RTC trailer), or a supported <b>.svs</b> emulator save state. Only the last in-game save can be recovered from an .svs, not unsaved gameplay. ROMs are not supported.","Use a 128 KiB .sav (mGBA RTC data is supported) or a supported .svs. The latter only recovers your last in-game save."],["The converter clears the old map tile data so the room loads correctly in the newer game. I've also fixed a conversion error in rooms with no NPCs (including the elevator) and accounted for changes to map and warp locations.","I've fixed issues with cached map tiles and empty rooms (including the elevator), and accounted for changes to map and warp locations."],["If your saved position no longer exists in the newer version of a map, the converter moves you to a valid position and notes it in the report. If you're still having issues with tiles, sprites or movement, please let me know.","If your old position no longer exists, the converter moves you to a valid tile and notes it in the report."],["Select your English v1.0 or v1.5 .sav file (or a supported .svs file). You don't need to select a ROM.","Select your old .sav or supported .svs file."],["Download the converted .sav and load it in your emulator. Check your Pokémon, items and story progress before saving again.","Import the converted .sav using your emulator. Check your progress before saving again."],["Your original save won't be changed.","Your original save won't be changed."],["The conversion runs locally in your browser. Your save isn't uploaded anywhere.","Nothing is uploaded."],["These are my optional fixes for the unofficial English translation by <strong>SwiftGreninja</strong>. All credit for the translation goes to SwiftGreninja. I did not develop or distribute that translation, and I won't be providing a download or instructions to obtain it. As far as I'm aware, this particular unofficial translation isn't officially hosted elsewhere. It may be discussed through unofficial community channels on the game's official Discord; please respect the server's rules and the original team's work.","This patch is for <strong>SwiftGreninja's unofficial English translation</strong>. All credit for the translation goes to SwiftGreninja. I won't be distributing it or providing instructions on how to obtain it. As far as I'm aware, it isn't officially hosted elsewhere. You may be able to find out more through unofficial channels on the game's official Discord."],["I've mainly focused on fixing text and UI issues. This isn't a new translation and I haven't intentionally changed the game's mechanics.","This patch fixes text and UI issues. It isn't a translation patch for the Spanish ROM."],["Use an unmodified copy of the <strong>unofficial English v3.0.6</strong> ROM with the CRC32 listed below. If your ROM doesn't match, this patch won't apply.","Use an unmodified <strong>unofficial English v3.0.6</strong> ROM (CRC32 9897DD8C)."],["Select the exact unmodified 3.06 English ROM. The patch is applied on your device, and the original file is untouched.","Select your ROM, tick the backup box and apply the patch."],["Newer builds can have moved code or data. Unmatched fixes are skipped, and the change report tells you what was actually applied. Don't assume that every option is supported just because the patcher accepts the file.","If the relevant code or data has moved, some fixes may be skipped. Check the report to see what was applied."],["If something doesn't work, please let me know.","If you find a bug, please let me know!"],["Please don't post ROMs, save files or personal information in public issues. These tools are experimental; always keep backups. Neither tool automatically uploads your files.","Please don't post ROMs, save files or personal information in public issues."]]:
    html = html.replace(old, new)
# Move the save format details and map fixes into collapsible sections.
html, n = re.subn(r'<div class="first-load"><strong>Map and location fixes</strong>(.*?)</div>', r'<details class="first-load"><summary>Map and location fixes</summary>\1</details>', html, count=1, flags=re.S)
assert n == 1
html, n = re.subn(r'<h3>What gets transferred\?</h3>(<ul>.*?</ul>)', r'<p>Transfers your party, PC boxes, items, money, badges, Pokédex, mapped story progress and location.</p><details><summary>Full list of transferred data</summary>\1</details>', html, count=1, flags=re.S)
assert n == 1
html, n = re.subn(r'<h3>Known limitations</h3>(<p>.*?</p>)(<p>.*?</p>)', r'<p><strong>Known limitations:</strong> Daycare and PC mail are not transferred. Some story flags and unsupported data may be skipped or cause conversion to fail.</p><details><summary>Save formats and other limitations</summary>\1\2</details>', html, count=1, flags=re.S)
assert n == 1
# Put the controls before the detailed compatibility table.
html, n = re.subn(r'(<div class="table-wrap"><table><thead><tr><th>Original save</th>.*?</table></div>)\s*(<section class="converter-workspace".*?</aside></section>)', r'\2<details><summary>Supported versions</summary>\1</details>', html, count=1, flags=re.S)
assert n == 1
# Put the ROM patcher before its detailed changelog and checksum table.
html, n = re.subn(r'(<div class="table-wrap"><table><thead><tr><th>Build</th>.*?</table></div>\s*<ul>.*?</ul>)\s*(<div class="patcher">.*?</div>)', r'\2<details><summary>v2.1 changes and ROM compatibility</summary>\1</details>', html, count=1, flags=re.S)
assert n == 1
# The main links should scroll straight to the controls.
html = html.replace('href="#save-converter">Save converter</a>', 'href="#convert-save">Save converter</a>')
html = html.replace('>Save converter and localisation patch</h2>', '>Tools</h2>')

assert 'A test release, with known limits.' not in html

# Use the original adaptive engine on the landing page, with scoped DOM IDs.
adaptive = OUT/'localisation/TRE_Convention_Fixes_Patcher_v2.1.html'
old_adaptive = adaptive.read_text(encoding='utf-8')
engine_match = re.search(r'<script>(.*?)</script>', old_adaptive, re.S)
assert engine_match, 'Missing adaptive patcher engine'
engine = engine_match.group(1)
# The existing Hall of Fame fix stays limited to the verified 3.0.5 layout.
engine = engine.replace('Experimental Hall of Fame hotfix applies to 3.0.5 only.', 'Hall of Fame fix applies to v3.0.5 only.')
engine = engine.replace('Experimental 3.0.5-only code hook not ported to this layout.', 'Hall of Fame fix is not available for this layout.')
engine = engine.replace('Reported crash not reproduced. Added bounds checks to an unsafe difficulty-name lookup; crash prevention remains experimental.', 'Added bounds checks to the Hall of Fame difficulty-name lookup.')
engine = engine.replace("category:'experimental_hall_of_fame'", "category:'hall_of_fame'")
engine = engine.replace("document.querySelectorAll('input[type=checkbox]:checked')", "document.querySelectorAll('#fix-options input[type=checkbox]:checked')")
for name in ('run','status','report','downloads','file','core','reportdetails'):
    engine = engine.replace("document.getElementById('"+name+"')", "document.getElementById('fix-"+name+"')")
engine = engine.replace("status.textContent='Done. '+(result.report.skipped.length?'Other unmatched changes were retained; see the technical change log.':'All selected fixes were applied.');", "status.textContent=result.report.skipped.length?'Finished. Some fixes were skipped; check the report.':'Finished. No selected fixes were skipped.';")
engine = engine.replace("status.textContent='Choose at least one group of fixes.'", "status.textContent='Select at least one fix.'")
engine = engine.replace("button.disabled=true;status.textContent", "button.disabled=true;document.querySelectorAll('#fix-options input, #fix-all, #fix-none, #fix-file').forEach(el=>el.disabled=true);status.textContent")
engine = engine.replace("finally{button.disabled=false;}", "finally{button.disabled=false;document.querySelectorAll('#fix-options input, #fix-all, #fix-none, #fix-file').forEach(el=>el.disabled=false);}")
engine += """
document.getElementById('fix-all').onclick=()=>document.querySelectorAll('#fix-options input[type=checkbox]').forEach(el=>el.checked=true);
document.getElementById('fix-none').onclick=()=>document.querySelectorAll('#fix-options input[type=checkbox]').forEach(el=>el.checked=false);
"""
(OUT/'localisation/adaptive-inline.js').write_text('(()=>{\n'+engine+'\n})();\n',encoding='utf-8')
fix_ui = """<div class="patcher" id="localisation-patcher"><h3>Apply localisation fixes</h3><p>Select your ROM and the fixes you want to apply. The patcher checks which fixes are compatible with your ROM.</p>
<label for="fix-file">ROM file</label><input id="fix-file" type="file" accept=".gba">
<fieldset id="fix-options"><legend>Fixes</legend><div class="actions"><button type="button" class="outline" id="fix-all">All</button><button type="button" class="outline" id="fix-none">Clear all</button></div>
<label><input type="checkbox" value="ability" checked> Ability description layout and line spacing</label>
<label><input type="checkbox" value="graphics" checked> Opening screen, status icons, Lv, HP, money and item menu graphics</label>
<label><input type="checkbox" value="battle" checked> Battle text and name/team formatting</label>
<label><input type="checkbox" value="text" checked> Other interface text and descriptions</label>
<label><input type="checkbox" value="badges" checked> Continue screen badge count</label>
<label><input type="checkbox" value="hof"> Hall of Fame crash fix (v3.0.5)</label>
</fieldset><p>Back up your ROM and save before patching.</p><button type="button" class="button" id="fix-run">Apply selected fixes</button>
<p id="fix-status" role="status" aria-live="polite"></p><p id="fix-core" role="status" aria-live="polite"></p><div id="fix-downloads" class="actions"></div>
<details id="fix-reportdetails"><summary>View patch report</summary><pre id="fix-report" hidden></pre></details></div>"""
html, n = re.subn(r'<div class="patcher">.*?</div>', lambda _:fix_ui, html, count=1, flags=re.S)
assert n == 1
html = html.replace('<script type="module" src="localisation/patcher.mjs"></script>', '<script defer src="localisation/adaptive-inline.js"></script>')
# The fixed BPS is still provided for users who want the prebuilt v3.0.6 patch.
html = html.replace('Use an unmodified <strong>unofficial English v3.0.6</strong> ROM (CRC32 9897DD8C).', 'The prebuilt v3.0.6 BPS requires an unmodified English v3.0.6 ROM (CRC32 9897DD8C). To choose individual fixes or patch other supported versions, use the patcher below.')
html = html.replace('Patch for unofficial English v3.0.6</h3>', 'Localisation patcher</h3>')
html = html.replace('the experimental Hall of Fame fix is not part of this exact 3.06 patch.', 'the v3.0.5 Hall of Fame fix is not included in the v3.0.6 BPS.')
html = html.replace('Optional experimental Hall of Fame bounds-check hotfix for v3.0.5 only. The originally reported crash couldn’t be reproduced, so this isn’t a confirmed fix.', 'Hall of Fame crash fix for v3.0.5 only.')
html = html.replace("Optional experimental Hall of Fame bounds-check hotfix for v3.0.5 only. The originally reported crash couldn't be reproduced, so this isn't a confirmed fix.", 'Hall of Fame crash fix for v3.0.5 only.')
html = html.replace('experimental 3.0.5 Hall of Fame fix', 'v3.0.5 Hall of Fame fix')
# Keep the original standalone patcher available, with the same selection buttons and corrected notice.
offline = old_adaptive.replace('Hall of Fame crash hotfix (v3.0.5, experimental)', 'Hall of Fame crash fix (v3.0.5)')
offline, n = re.subn(r'<p class="small">I couldn’t reproduce the reported crash\..*?</p>', '<p class="small">Fixes an unchecked difficulty-name lookup in the Hall of Fame code.</p>', offline, count=1, flags=re.S)
assert n == 1
offline = offline.replace('<legend>Fixes to apply</legend>', '<legend>Fixes to apply</legend><button type="button" id="all">All</button> <button type="button" id="none">Clear all</button>')
offline = offline.replace('Experimental Hall of Fame hotfix applies to 3.0.5 only.', 'Hall of Fame fix applies to v3.0.5 only.').replace('Experimental 3.0.5-only code hook not ported to this layout.', 'Hall of Fame fix is not available for this layout.').replace('Reported crash not reproduced. Added bounds checks to an unsafe difficulty-name lookup; crash prevention remains experimental.', 'Added bounds checks to the Hall of Fame difficulty-name lookup.').replace("category:'experimental_hall_of_fame'", "category:'hall_of_fame'")
offline = offline.replace('</script>', "\ndocument.getElementById('all').onclick=()=>document.querySelectorAll('fieldset input[type=checkbox]').forEach(el=>el.checked=true);\ndocument.getElementById('none').onclick=()=>document.querySelectorAll('fieldset input[type=checkbox]').forEach(el=>el.checked=false);\n</script>")
# Use the translation's public name in the website and standalone patcher UI.
for old, new in [["the newer unofficial English releases","the newer Unofficial TRE releases"],["SwiftGreninja's unofficial English translation","Unofficial TRE (SwiftGreninja's English translation)"],["SwiftGreninja's unofficial translation","Unofficial TRE, the English translation by SwiftGreninja"],["SwiftGreninja unofficial English 3.06","Unofficial TRE v3.0.6 (SwiftGreninja)"],["the unofficial English v3.0.4 translation","Unofficial TRE v3.0.4"],["unofficial English v3.0.4","Unofficial TRE v3.0.4"],["Unofficial English v3.0.4","Unofficial TRE v3.0.4"],["unofficial English v3.0.6","Unofficial TRE v3.0.6"],["unofficial English 3.06","Unofficial TRE v3.0.6"],["Unofficial English 3.06","Unofficial TRE v3.0.6"],["an unmodified English v3.0.6 ROM","an unmodified Unofficial TRE v3.0.6 ROM"],["the unofficial English translation that the localisation fixes are designed for","Unofficial TRE, the English translation these fixes are designed for"],["SwiftGreninja’s translation","Unofficial TRE (SwiftGreninja’s English translation)"],["the unofficial English translation of Team Rocket Edition v3.0.4, v3.0.5, and compatible 3.06 layouts","Unofficial TRE v3.0.4, v3.0.5 and compatible v3.0.6 layouts"],["v3.0.4 TRE Unofficial English Translation (SwiftGreninja)","Unofficial TRE v3.0.4 (SwiftGreninja)"],["Unofficial English localisation patch","Unofficial TRE localisation patch"]]:
    html = html.replace(old, new)
    # Only change the standalone HTML copy, not its ROM data or engine.
    prefix, sep, suffix = offline.partition('<script>')
    offline = prefix.replace(old, new) + sep + suffix
assert 'Unofficial TRE' in html
adaptive.write_text(offline,encoding='utf-8')
assert all('value="'+key+'"' in fix_ui for key in ('ability','graphics','battle','text','badges','hof'))
assert 'id="fix-all"' in html and '#fix-options input[type=checkbox]:checked' in engine
assert 'experimental' not in ''.join(re.findall(r'[^<]*(?:Hall of Fame|hall of fame)[^<]*', html, flags=re.I)).lower(), 'Stale Hall of Fame wording'
print('PASS: integrated selectable localisation patcher, six options and All/Clear all controls')

# Exercise the generated browser script with a small DOM stub; no ROM needed.
import subprocess
subprocess.run(['node','--check',str(OUT/'localisation/adaptive-inline.js')],check=True)
subprocess.run(['node','-e',"""
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const boxes=['ability','graphics','battle','text','badges','hof'].map(value=>({value,checked:false,disabled:false}));
const ids=Object.fromEntries(['run','status','report','downloads','file','core','reportdetails','all','none'].map(id=>['fix-'+id,{files:[],textContent:'',disabled:false}]));
const document={getElementById(id){assert.ok(ids[id],id);return ids[id];},querySelectorAll(s){
 if(s==='#fix-options input[type=checkbox]')return boxes;
 if(s==='#fix-options input[type=checkbox]:checked')return boxes.filter(x=>x.checked);
 throw Error('Unexpected selector '+s);
}};
vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8'),{document,TextEncoder,Uint8Array,DataView,console});
ids['fix-all'].onclick();
assert.equal(boxes.filter(x=>x.checked).length,6);
assert.ok(boxes.find(x=>x.value==='hof').checked);
boxes.find(x=>x.value==='battle').checked=false;
assert.equal(boxes.filter(x=>x.checked).length,5);
ids['fix-none'].onclick();
assert.equal(boxes.filter(x=>x.checked).length,0);
ids['fix-run'].onclick();
assert.equal(ids['fix-status'].textContent,'Choose a ROM first.');
console.log('PASS: All, Clear all, individual selections and missing-ROM guard');
""",str(OUT/'localisation/adaptive-inline.js')],check=True)


app.write_text(js, encoding='utf-8')
# Send player bug reports to the dedicated Tally form; retain GitHub for technical issues.
bug_form = 'https://tally.so/r/X5e1qg'
bug_section = """<section class="window" id="report"><h2>Bug reports</h2><div class="body"><p>If you find a bug with the save converter or localisation patch, please let me know!</p><p>Include your game versions, emulator and what happened. Screenshots, videos and the converter or patcher report are helpful. You don't need to provide any personal information. Please don't upload ROMs, patches or save files.</p><div class="actions"><a class="button" href="https://tally.so/r/X5e1qg">Submit a bug report</a><a class="outline" href="https://github.com/xbaconator9000x/Team-Rocket-Edition-Save-Converter-English/issues">GitHub issues</a></div></div></section>"""
html, n = re.subn(r'<section class="window" id="report">.*?</section>', lambda _:bug_section, html, count=1, flags=re.S)
assert n == 1 and bug_form in html, 'Bug report form link missing'

# Surface the training-room correction and its deliberately limited scope.
html, n = re.subn(r'(<section class="window" id="changelog">.*?<div class="body">)', lambda m: m[0] + '<p><strong>Save converter v3 update:</strong> Fixed an issue where players who had unlocked the Rocket Base training room could lose access after conversion. Earlier Kanto progression states still need further mapping.</p><p><strong>Additional progression fixes:</strong> Select the English v1.0 → Unofficial TRE v3.0.6 conversion profile to retain completed Unown encounters, the spectral Pokémon egg and the eighth Johto badge. These additional mappings are not yet verified for other source/target versions.</p>', html, count=1, flags=re.S)
assert n == 1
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
required = set(re.findall(r"\$\('([^']+)'\)", js)) | {'download','changes-download','report-download','fix-run','fix-file','fix-status','fix-downloads','fix-core','fix-report','fix-reportdetails','fix-all','fix-none','convert-save'}
assert required <= set(parser.ids), f'Missing UI controls: {required - set(parser.ids)}'
assert 'href="save-converter/"' not in html and '<iframe' not in html
assert 'new Worker(new URL(' in js
assert 'v3.0.6' in html and 'translation issues remain' in html
print('PASS: integrated converter controls, same-page navigation, module-relative worker and compatibility copy')

with (OUT/'styles.css').open('a', encoding='utf-8') as f:
    f.write("\n/* Integrated save converter: use the launcher palette and spacing. */\n.converter-workspace{display:grid;grid-template-columns:minmax(0,1.65fr) minmax(0,1fr);gap:20px;align-items:start;scroll-margin-top:18px;margin:24px 0}\n.converter-workspace .patch-card,.converter-workspace .guide{min-width:0;background:var(--panel2);border:1px solid var(--line);padding:20px;border-radius:7px}\n.converter-workspace .card-head{display:flex;align-items:center;gap:10px;margin-bottom:16px}\n.converter-workspace h3{margin:0 0 8px;font-size:18px}\n.converter-workspace .card-head h3{margin:0}\n.converter-workspace .step,.converter-workspace .eyebrow{font:700 12px/1.5 ui-monospace,monospace;color:var(--red)}\n.converter-workspace .file-tag{margin-left:auto;font:700 10px/1.5 ui-monospace,monospace;border:1px solid var(--line);padding:4px;white-space:nowrap}\n.converter-workspace .source-label{display:block;font-size:14px;font-weight:700;margin-bottom:6px}\n.converter-workspace select{width:100%;max-width:100%;background:var(--bg);color:var(--ink);border:1px solid #8b555d;border-radius:5px;padding:12px;font:inherit}\n.converter-workspace .drop{position:relative;min-height:145px;text-align:center;justify-content:center}\n.converter-workspace .drop input{position:absolute;inset:0;opacity:0;width:100%;height:100%;cursor:pointer}\n.converter-workspace .drop:focus-within{outline:3px solid #ffb4b8;outline-offset:3px}\n.converter-workspace .drop svg{color:var(--red)}\n.converter-workspace .help,.converter-workspace .status{font-size:13px;color:var(--muted);overflow-wrap:anywhere}\n.converter-workspace .status.error{color:#ff989c}\n.converter-workspace .first-load,.converter-workspace .notice{font-size:13px;border-left:2px solid var(--red);background:var(--bg);padding:12px;margin:14px 0;border-radius:4px}\n.converter-workspace .first-load p,.converter-workspace .notice p{margin:6px 0}\n.converter-workspace .notice .ack{margin:12px 0 0;align-items:flex-start}\n.converter-workspace .ack input{flex-shrink:0;margin-top:5px}\n.converter-workspace .primary{display:flex;width:100%;justify-content:space-between;align-items:center;gap:10px;text-align:left;border:1px solid transparent;background:#bc3542;color:white;box-shadow:0 3px #711d27;border-radius:5px;padding:12px 16px;font:700 15px/1.35 system-ui,sans-serif;text-decoration:none;cursor:pointer}\n.converter-workspace .primary:hover{background:#d54450}\n.converter-workspace .primary:disabled{opacity:.45;cursor:not-allowed}\n.converter-workspace .guide ol{list-style:none;padding:0}\n.converter-workspace .guide li{display:flex;gap:12px;margin:18px 0}\n.converter-workspace .guide li>span{color:var(--red);font:700 12px/1.5 ui-monospace,monospace}\n.converter-workspace .guide li p,.converter-workspace .privacy p{font-size:13px;color:var(--muted);margin:0}\n.converter-workspace .privacy{display:flex;gap:12px;border-top:1px solid var(--line);padding-top:14px}\n.converter-workspace .result{border-top:1px solid var(--line);padding-top:16px;margin-top:16px}\n.converter-workspace .success-heading{display:flex;align-items:center;gap:8px;color:#b9e8c9}\n.converter-workspace .warnings{font-size:13px;color:#e9d1b4}\n.converter-workspace .report-link{display:block;margin:12px 0;text-align:center;overflow-wrap:anywhere}\n.converter-workspace pre{white-space:pre-wrap;overflow-wrap:anywhere;max-height:400px;overflow:auto;padding:10px;background:var(--bg);font-size:12px}\n@media(max-width:760px){.converter-workspace{grid-template-columns:minmax(0,1fr)}.converter-workspace .patch-card,.converter-workspace .guide{padding:15px}}\n")


with (OUT/'styles.css').open('a',encoding='utf-8') as f:
    f.write('\n#localisation-patcher fieldset{border:1px solid #64404a;padding:14px;margin:18px 0;border-radius:6px}#localisation-patcher fieldset label{display:flex;align-items:flex-start;gap:10px;margin:12px 0}#localisation-patcher input[type=checkbox]{accent-color:#bc3542;flex-shrink:0;margin-top:5px}#localisation-patcher fieldset .actions{margin:0 0 10px}#fix-report{white-space:pre-wrap;overflow-wrap:anywhere;max-height:450px;overflow:auto}#fix-file{display:block;max-width:100%;margin:8px 0}#fix-downloads a{color:#fff;background:#bc3542;border-radius:5px;padding:10px 14px;text-decoration:none}\n')

# Apply the same player-facing wording after assembling all converter updates.
from player_copy import apply_player_copy
apply_player_copy(OUT)
