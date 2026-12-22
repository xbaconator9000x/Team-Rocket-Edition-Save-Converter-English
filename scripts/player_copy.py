"""Keep player-facing copy consistent across the published tools.

Use plain Australian English, short instructions and factual changelogs.
Do not change conversion mappings, patch data or diagnostic identifiers here.
"""
import base64
import gzip
import json
import re
import subprocess
import zipfile

HTML_COPY = [
    [
        "I made this save converter for people who have been playing the official English release of Team Rocket Edition and want to catch up with the newer Unofficial TRE releases without starting over. I've also made some localisation fixes for Unofficial TRE, the English translation by SwiftGreninja.",
        "I made this save converter for people playing the older English releases of Team Rocket Edition who want to update without starting over. I've also made a few localisation fixes for Unofficial TRE (SwiftGreninja's English translation)."
    ],
    [
        "Full campaign progression hasn't been exhaustively tested.",
        "I haven't tested an entire playthrough with a converted save."
    ],
    [
        "Some story flags and counters are inferred or skipped, daycare and PC mail aren't migrated, and unsupported data (including attached mail, unknown items or unknown caught locations) may stop conversion.",
        "Some story flags and counters still need testing. Daycare and PC mail aren't transferred, and unsupported data (including held mail, unknown items or caught locations) may stop the conversion."
    ],
    [
        "Extra target fields and settings use fresh-save defaults. Some temporary map changes can reset when the cache is refreshed.",
        "New save fields and settings use the game's defaults. Some temporary map changes may reset when you first load the save."
    ],
    [
        "What I need you to know",
        "Known limitations"
    ],
    [
        "Full technical notes",
        "Full patch notes"
    ],
    [
        "Original adaptive patcher",
        "Patcher for other versions"
    ],
    [
        "Open original adaptive patcher",
        "Download standalone patcher"
    ],
    [
        "The prebuilt v3.0.6 BPS requires an unmodified Unofficial TRE v3.0.6 ROM (CRC32 9897DD8C). To choose individual fixes or patch other supported versions, use the patcher below.",
        "If you're using an unmodified copy of Unofficial TRE v3.0.6 (CRC32 9897DD8C), you can use the BPS patch. Otherwise, select your ROM below and choose the fixes you want."
    ],
    [
        "Select your ROM and the fixes you want to apply. The patcher checks which fixes are compatible with your ROM.",
        "Select your ROM and tick the fixes you want (or click All). The patcher will check which ones it can apply."
    ],
    [
        "32 MiB input and output; 30,728 changed bytes; BPS applied and compared byte-for-byte against the supplied v2.1 ROM. This is a static integrity check, not an end-to-end gameplay test.",
        "The ROM is 32 MiB before and after patching. The BPS changes 30,728 bytes and matches the v2.1 ROM byte-for-byte. I haven't tested every part of the game."
    ],
    [
        "Hall of Fame crash fix for v3.0.5 only.",
        "Hall of Fame crash fix (v3.0.5 only). I couldn't reproduce the original crash, but I've added a check to the difficulty-name lookup that may have caused it."
    ],
    [
        "I developed these tools with human-directed assistance from AI tools, including implementation, ROM data comparison, changelog preparation and testing.",
        "I've used AI tools to assist with the development of the save converter, localisation patch and website. This included implementation, ROM data comparison, changelogs and testing."
    ],
    [
        "Include your game versions, emulator and what happened. Screenshots, videos and the converter or patcher report are helpful. You don't need to provide any personal information. Please don't upload ROMs, patches or save files.",
        "Let me know which game versions and emulator you're using, and what you were doing when the bug occurred. If you have a screenshot, video or conversion report, please include it. You don't need to provide any personal information or upload ROMs, patches or save files."
    ],
    [
        "NEW VERSION. SAME ADVENTURE.",
        "SAVE CONVERTER"
    ],
    [
        "Bring your<br>save with you<span>.</span>",
        "Convert your save<span>.</span>"
    ],
    [
        "Your team. Your items. Your progress.<br>Bring your v1.0 or v1.5 Johto save forward to v3.0.4 or v3.0.5.",
        "Convert English v1.0 or v1.5 Johto saves for v3.0.4, v3.0.5 or v3.0.6."
    ],
    [
        "Your next adventure",
        "Newer game version"
    ],
    [
        "Same adventure, updated save.",
        "What gets transferred?"
    ],
    [
        "Your save stays yours.",
        "Your original save won't be changed."
    ],
    [
        "I have a backup and want an experimental conversion for the supported releases.",
        "I've backed up my original save."
    ],
    [
        "A test release, with known limits.",
        "This converter is still experimental."
    ],
    [
        "For Unofficial TRE v3.0.4, v3.0.5 and compatible v3.0.6 layouts. Newer layouts use guarded, per-fix validation and may retain unsupported fixes.",
        "For Unofficial TRE v3.0.4, v3.0.5 and compatible v3.0.6 builds. The patcher checks each selected fix and skips any that don't match your ROM."
    ],
    [
        "Works offline. Your ROM stays on your device. Story dialogue and gameplay mechanics are left alone. This does not turn a Spanish ROM into a complete English translation.",
        "This patcher works offline. It fixes text and UI issues rather than changing the story or gameplay. It isn't a translation patch for the Spanish ROM."
    ],
    [
        "Fixes an unchecked difficulty-name lookup in the Hall of Fame code.",
        "I couldn't reproduce the original crash, but I've added a check to the difficulty-name lookup in the Hall of Fame code that may have caused it."
    ],
    [
        "Technical change log (expand)",
        "View patch report"
    ],
    [
        "Signature-verified against the supplied 3.06 build; the ability renderer and badge-count correction now have guarded 3.06 ports.",
        "I've also checked the v3.0.6 build and updated the ability description and badge-count fixes for it."
    ],
    [
        "The HTML patcher and localisation patch were developed with human-directed assistance from AI tools. This included implementation, ROM data comparison, changelog preparation and testing.",
        "I've used AI tools to assist with the development of the HTML patcher and localisation patch. This included implementation, ROM data comparison, changelogs and testing."
    ]
]
JS_COPY = [
    [
        "Choose an exported .sav battery save or supported .svs save state, not a ROM.",
        "Select your .sav or supported .svs file, not a ROM."
    ],
    [
        "Unsupported file size. Export a 128 KiB battery save from your emulator.",
        "This file is the wrong size. Export a 128 KiB .sav from your emulator."
    ],
    [
        "Recovered the last checksummed in-game battery save from your .svs. Unsaved gameplay was not migrated.",
        "Only your last in-game save was recovered from the .svs. Any unsaved progress is not included."
    ],
    [
        "The saved map display was refreshed for this version. Temporary local tile changes may reset as on map re-entry. Please report any remaining display issues.",
        "The old map tile data was cleared. Some temporary map changes may reset, as they would if you left and re-entered the room. Please report any display issues."
    ],
    [
        "The converter did not finish. Please retry in a current browser.",
        "The converter did not finish. Try again in an up-to-date browser."
    ],
    [
        "The converter could not return its results. Please retry.",
        "The converter could not return the converted save. Please try again."
    ],
    [
        "Checking ROM…",
        "Checking ROM..."
    ],
    [
        "Choose at least one group of fixes.",
        "Select at least one fix."
    ],
    [
        "Other unmatched changes were retained; see the technical change log.",
        "Some fixes were skipped. Check the report."
    ],
    [
        "Newer layouts use guarded, per-fix validation and may retain unsupported fixes.",
        "The patcher checks each fix and skips ones that do not match your ROM."
    ]
]
REPORT_COPY = [
    [
        "The exact v3.1.0 ROM has not been directly tested.",
        "The converter has not been tested in v3.1.0."
    ],
    [
        "The exact v3.1.0 ROM has not been directly tested. Check the converted save in your game before continuing.",
        "The converter has not been tested in v3.1.0. Check your save in-game before continuing."
    ],
    [
        "Some story paths, trainer flags, movement states, mail and expanded save fields still need testing.",
        "Some story paths, trainer flags, movement states, mail and new save fields still need testing."
    ],
    [
        "Move IDs are kept. Every move\\'s behaviour has not been checked.",
        "Move IDs are kept, but not every move has been checked in-game."
    ],
    [
        "The downloadable change report lists every change and every value kept.",
        "Download the change report for the full list."
    ],
    [
        "TRE Save Converter — change report",
        "TRE Save Converter - change report"
    ],
    [
        "1.0 / 1.5 to 3.0.4/3.0.5",
        "1.0 / 1.5 to 3.0.4/3.0.5/3.0.6"
    ],
    [
        "Format: English ",
        "Original save: English "
    ],
    [
        " — ",
        " - "
    ]
]
NOTES_INTRO = "TRE Save Converter v3\nEnglish v1.0 / v1.5 to v3.0.4, v3.0.5 or v3.0.6\n\nI originally made this for English v1.5 saves and have since added v1.0 support. The converter still writes a v3.0.4-format save. It's been tested in v3.0.4, v3.0.5 and v3.0.6, but I haven't tested it in v3.1.0 or completed an entire playthrough with a converted save.\n\nLATEST FIXES\n- Added support for Aerodactyl-P and 262 other previously unmapped species IDs, and corrected 10 existing mappings. 1,378 of 1,394 old species IDs now pass automated conversion tests.\n- Added the final Unown form. The old non-skeletal Kabutops-P converts to ordinary Kabutops (same artwork, stats and abilities, but the new game's normal gender ratio applies).\n- Added 33 caught-location mappings. All 255 supported caught-location values passed conversion tests; section 179 is unused/invalid. Not every v1.5 and v3.0.5 label was independently rechecked.\n- Fixed training room access for players who had unlocked it before converting.\n- Added mappings for completed Unown encounters, the spectral Pokémon egg and the eighth Johto badge (English v1.0 to Unofficial TRE v3.0.6 only).\n- There are still 16 species IDs without a confirmed match. If you get an unmapped error, please report it rather than release the Pokémon.\n\n"
CHANGELOG = "<h3>Save converter v3 (latest fixes)</h3><ul><li>Added support for Aerodactyl-P and 262 other previously unmapped species IDs, and corrected 10 existing mappings.</li><li>Added the final Unown form. The old non-skeletal Kabutops-P converts to regular Kabutops (same artwork, stats and abilities, but the new game's normal gender ratio applies).</li><li>Added 33 caught-location mappings. All 255 supported caught-location values and 1,378 species passed automated conversion tests.</li><li>Fixed an issue where people who had already unlocked the Rocket Base training room lost access after converting.</li><li>Added mappings for the completed Unown encounters, spectral Pokémon egg and eighth Johto badge (English v1.0 to Unofficial TRE v3.0.6 only).</li></ul><p>There are still 16 old species IDs I couldn't find an equivalent for. If you get an unmapped error, please report it rather than release your Pokémon. Earlier Kanto progress and a full converted-save playthrough still need testing.</p><h3>Save converter v3</h3><ul><li>Added English v1.0 Johto support and recovery of the last in-game save from supported .svs files.</li><li>Added extra caught-location and fossil Pokédex mappings.</li><li>Restored the original converter interface and background worker.</li></ul><h3>Save converter v2 / RC2</h3><ul><li>Fixed the offline loading issue and added conversion reports.</li><li>Fixed ability changes (including Nidoking X), first-load map tiles and empty rooms such as elevators.</li><li>Accounted for changes to map and warp locations.</li></ul><h3>Localisation v2.1</h3><ul><li>Fixed ability description layout and Continue screen badge count in v3.0.6.</li><li>Includes earlier UI fixes where compatible. The full battle formatter wasn't ported to v3.0.6; the Hall of Fame fix is for v3.0.5 only.</li></ul>"

def replace_copy(text, pairs):
    for old, new in pairs:
        text = text.replace(old, new)
    return text

def notes_copy(text):
    # Keep the full technical notes, including the generated audits and ability tables.
    start = text.find("Keep your original save.")
    if start >= 0 and text.startswith("TRE Save Converter v3"):
        text = NOTES_INTRO + text[start:]
    return text

def apply_player_copy(out):
    landing = out / 'index.html'
    page = replace_copy(landing.read_text(encoding='utf-8'), HTML_COPY)
    page, n = re.subn(r'(<section class="window" id="changelog"><h2>Changelogs</h2><div class="body">).*?(<a href="downloads/TRE_Save_Converter_v3_Patch_Notes.txt" download>)', lambda m: m[1] + CHANGELOG + m[2], page, count=1, flags=re.S)
    assert n == 1, 'Missing changelog'
    # Refresh cached scripts after wording changes.
    page = page.replace('app.mjs?v=v3-species-form-audit-r2','app.mjs?v=v3-player-copy')
    page = page.replace('adaptive-inline.js"', 'adaptive-inline.js?v=v3-player-copy"')
    landing.write_text(page, encoding='utf-8')

    app = out/'save-converter/app.mjs'
    app.write_text(replace_copy(app.read_text(encoding='utf-8'), JS_COPY).replace('report.mjs?v=v3-species-form-audit-r2','report.mjs?v=v3-player-copy'), encoding='utf-8')
    report = out/'save-converter/report.mjs'
    report.write_text(replace_copy(report.read_text(encoding='utf-8'), REPORT_COPY), encoding='utf-8')
    patcher = out/'localisation/adaptive-inline.js'
    patcher.write_text(replace_copy(patcher.read_text(encoding='utf-8'), JS_COPY), encoding='utf-8')
    adaptive = out/'localisation/TRE_Convention_Fixes_Patcher_v2.1.html'
    prefix, sep, suffix = adaptive.read_text(encoding='utf-8').partition('<script>')
    assert sep
    adaptive.write_text(replace_copy(prefix, HTML_COPY) + sep + replace_copy(suffix, JS_COPY), encoding='utf-8')
    # The standalone converter contains the same report code, plus its own UI and notes.
    offline = out/'downloads/TRE_Save_Converter_v3.html'
    standalone = offline.read_text(encoding='utf-8')
    before = re.search(r'"engine":"([A-Za-z0-9+/=]+)"', standalone)[1]
    # Restrict HTML edits to the markup before the first script; JS edits are exact message matches.
    prefix, sep, suffix = standalone.partition('<script')
    assert sep
    standalone = replace_copy(prefix, HTML_COPY) + sep + replace_copy(suffix, JS_COPY + REPORT_COPY)
    embedded = re.search(r'const NOTE_TEXT=("(?:\\.|[^"\\])*");', standalone)
    assert embedded
    standalone = standalone[:embedded.start(1)] + json.dumps(notes_copy(json.loads(embedded[1])), ensure_ascii=True) + standalone[embedded.end(1):]
    after = re.search(r'"engine":"([A-Za-z0-9+/=]+)"', standalone)[1]
    assert before == after
    assert gzip.decompress(base64.b64decode(after)) == (out/'save-converter/engine.zip').read_bytes()
    offline.write_text(standalone, encoding='utf-8')
    notes = out/'downloads/TRE_Save_Converter_v3_Patch_Notes.txt'
    notes.write_text(notes_copy(notes.read_text(encoding='utf-8')), encoding='utf-8')
    # The ZIP must include the revised offline files, not an earlier copy.
    with zipfile.ZipFile(out/'downloads/Rocket_Save_Patcher.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for file in (offline, notes):
            z.write(file, file.name)
    with zipfile.ZipFile(out/'downloads/Rocket_Save_Patcher.zip') as z:
        for file in (offline, notes):
            assert z.read(file.name) == file.read_bytes()
    for file in (app, report, patcher):
        subprocess.run(['node','--check',str(file)], check=True)
    assert '1,378 species' in page and 'https://tally.so/r/X5e1qg' in page
    assert 'LATEST FIXES' in notes.read_text(encoding='utf-8')
    print('PASS: player-facing copy, JavaScript syntax, matching offline engine and updated download ZIP')
