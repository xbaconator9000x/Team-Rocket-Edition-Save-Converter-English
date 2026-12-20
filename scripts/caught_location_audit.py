"""Caught-area coverage supplement for the checksum-pinned v3 converter.

Ordinary met locations are area IDs, not map IDs. Preserve exact matched-map
identity; when a legacy ID names multiple maps, select a documented area anchor.
Do not infer a specific map from a broad label. See docs/CAUGHT_LOCATION_AUDIT.md.
"""
from pathlib import Path

# source ID: (source map, expected target section, reason)
ANCHORS = {
    0: ((0, 9), 0, "Littleroot Town; other maps reused this broad label"),
    13: ((0, 6), 13, "Mossdeep City; Space Center formerly shared its label"),
    70: ((51, 43), 70, "Hoenn Victory Road; separate Kanto Victory Road ID 132"),
    84: ((3, 21), 352, "Route 35; matched outdoor map"),
    97: ((1, 9), 131, "Indigo Plateau; matched outdoor map"),
    105: ((1, 16), 147, "Route 5; matched outdoor map"),
    110: ((19, 22), 152, "Route 10; Kanto route-table ID; both candidates share label"),
    158: ((3, 32), 364, "Legacy Route 45 map is now Route 47; Aether Village shared old ID"),
    188: ((3, 12), 168, "Route 26; matched outdoor map"),
    189: ((3, 37), 369, "Route 52; matched outdoor map"),
    196: ((3, 35), 384, "Route 50; matched outdoor map"),
    202: ((13, 65), 366, "Dun Tower layout; labelled Route 49 in 3.0.4"),
    225: ((3, 1), 330, "Cherrygrove City; matched outdoor map"),
    233: ((3, 10), 338, "Mt. Silver; both candidates share label"),
    250: ((3, 26), 357, "Route 40; Route 41 formerly shared its label"),
}
# Named entries with no current source map header. Exact source/target label
# equivalence verified in the full v1.0, 3.0.4 and 3.0.6 name tables, except the
# three explicit broad-area aliases (183/184/194). They are not map relocations.
LABEL_ONLY = {
    64: (64, "Meteor Falls (legacy duplicate area label)"),
    71: (71, "Mirage Island"),
    75: (75, "Fiery Path (legacy duplicate area label)"),
    77: (77, "Jagged Pass (legacy duplicate area label)"),
    104: (146, "Route 4 (Kanto route-table ID)"),
    117: (159, "Route 17"),
    141: (185, "Cerulean Cave"),
    174: (376, "Mt. Mortar"),
    183: (126, "Lavender Radio Tower; broad Lavender Town label in 3.0.4"),
    184: (288, "Sevii Chambers; target broad Tanoby Ruins label"),
    185: (241, "Three Isle Path"),
    187: (298, "Birth Island"),
    193: (377, "Lake of Rage"),
    194: (288, "Viapois Chamber; target broad Tanoby Ruins label"),
}
# Native non-geographic met values. Source summary 0x211EA6/0x211EB4/
# 0x21222E; target 3.0.4 summary 0x182DDC/0x182DE0/0x185644.
# 252 and 495 are the source/target unnamed map-section sentinels (75 and
# 101 map headers respectively); do not infer a specific geographic area.
SPECIAL = {
    252: (495, "No recorded named area; preserve unspecified location"),
    253: (0x7FFD, "Special egg encounter marker"),
    254: (0x7FFE, "In-game trade encounter marker"),
    255: (0x7FFF, "Fateful encounter marker"),
}


def extend_sections(er, sr, map_ids, sections, ambiguous, profile=None):
    from location_state import map_info
    # Fail closed if the base engine or reference pair changed.
    assert len(sections) == 222 and sections.get(213) == 318 and sections.get(229) == 334, "Unexpected base caught-area table"
    notes = {}
    for section, (source, target, reason) in ANCHORS.items():
        old = map_info(er, *source)
        new = map_info(sr, *map_ids[str(source)], spanish=True)
        if section in sections or old['section_id'] != section or old['layout_id'] != new['layout_id'] or new['section_id'] != target or target not in ambiguous.get(section, []):
            raise ValueError(f'Caught-area anchor {section} failed verification.')
        sections[section] = target
        notes[section] = {'method': 'matched_map_anchor', 'reason': reason}
    for section, (target, reason) in LABEL_ONLY.items():
        assert section not in sections
        sections[section] = target
        notes[section] = {'method': 'legacy_label_alias' if section in (183, 184, 194) else 'legacy_label_table', 'reason': reason}
    for section, (target, reason) in SPECIAL.items():
        assert section not in sections
        sections[section] = target
        notes[section] = {'method': 'native_special_value', 'reason': reason}
    if profile == '1.0-to-3.0.6':
        # These physical maps received the new explicit labels in 3.0.6.
        for section, target, reason in ((183, 214, 'Lavender Radio Tower; dedicated label in 3.0.6'),
                                         (202, 389, 'Dun Tower; matched tower maps have dedicated label in 3.0.6')):
            sections[section] = target
            notes[section] = {'method': 'verified_3.0.6_label', 'reason': reason}
    assert set(sections) == set(range(256)) - {179}
    # 179 has a NULL name pointer and no source map header in full 1.0;
    # refuse instead of fabricating a location. Source 1.5 label-only entries
    # have not been checked in a full ROM, but its named map headers agree.
    return notes


def test_engine(engine_zip):
    """Check every supported byte value and all 24 encrypted substructure orders."""
    import json, subprocess, sys, tempfile, zipfile
    with tempfile.TemporaryDirectory(prefix='tre-location-test-') as tmp:
        with zipfile.ZipFile(engine_zip) as z:
            z.extractall(tmp)
        code = r'''
from pathlib import Path
import json, struct
from pokemon_metadata import section_mapping, migrate_metadata
from caught_location_audit import extend_sections
from rocket_save_preflight import ORDER
er=Path('english.reference').read_bytes(); sr=Path('spanish.reference').read_bytes()
ids=json.loads(Path('map_id_candidates.json').read_text())
for profile in (None, '1.0-to-3.0.6'):
    base, amb=section_mapping(er,sr,ids)
    prior=base.copy()
    notes=extend_sections(er,sr,ids,base,amb,profile)
    assert all(base[k]==v for k,v in prior.items())
    assert base[213]==318 and base[229]==334
    assert [base[k] for k in range(252,256)]==[495,0x7ffd,0x7ffe,0x7fff]
    assert base[202]==(389 if profile else 366)
    assert base[183]==(214 if profile else 126)
    for pid,order in enumerate(ORDER):
        g,a,e,m=(order.index(x)*12 for x in 'GAEM')
        for src in range(256):
            record=bytearray(80); plain=bytearray(48)
            plain[m+1]=src
            try:
                row=migrate_metadata(record,plain,pid,base,amb)
            except ValueError as err:
                assert src==179 and 'Unmapped caught-location section 179' in str(err)
            else:
                assert src!=179 and row['source_met_section']==src
                assert row['target_met_section']==base[src] == struct.unpack_from('<H',plain,m)[0]
print('PASS: 255 met IDs x 24 record permutations x 2 target profiles; invalid 179 still rejected')
'''
        subprocess.run([sys.executable, '-c', code], cwd=tmp, check=True)


def apply_caught_location_fix(out):
    """Build the same audited engine into online and offline converters."""
    import base64, gzip, hashlib, io, json, re, zipfile
    out=Path(out); ep=out/'save-converter/engine.zip'
    old=ep.read_bytes(); old_hash=hashlib.sha256(old).hexdigest()
    buf=io.BytesIO()
    def replace(text,a,b):
        assert text.count(a)==1, f'Unexpected caught-location build marker: {a}'
        return text.replace(a,b,1)
    with zipfile.ZipFile(io.BytesIO(old)) as zi, zipfile.ZipFile(buf,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as zo:
        assert 'caught_location_audit.py' not in zi.namelist()
        for info in zi.infolist():
            data=zi.read(info)
            if info.filename=='rocket_save_convert.py':
                text=data.decode('utf-8')
                marker=" report['_met_sections'],report['_met_ambiguous']=section_mapping(er,sr,json.loads((ROOT/'map_id_candidates.json').read_text()))"
                text=replace(text,marker,marker+"""
 from caught_location_audit import extend_sections
 report['caught_location_audit']=extend_sections(er,sr,json.loads((ROOT/'map_id_candidates.json').read_text()),report['_met_sections'],report['_met_ambiguous'],getattr(args,'conversion_profile',None))""")
                marker=" metadata['personality']=hex(pid);metadata['trainer_id']=hex(ot)"
                text=replace(text,marker,marker+"""
 if metadata['source_met_section'] in report['caught_location_audit']:
  metadata['caught_location_resolution']=report['caught_location_audit'][metadata['source_met_section']]""")
                compile(text,info.filename,'exec');data=text.encode('utf-8')
            elif info.filename=='web_bridge.py':
                text=replace(data.decode('utf-8'),'v3-progression-fix','v3-caught-location-audit')
                compile(text,info.filename,'exec');data=text.encode('utf-8')
            zo.writestr(info,data)
        info=zipfile.ZipInfo('caught_location_audit.py',(2026,12,21,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
        zo.writestr(info,Path(__file__).read_bytes())
    data=buf.getvalue(); new_hash=hashlib.sha256(data).hexdigest()
    ep.write_bytes(data)
    test_engine(ep)
    manifest_path=out/'save-converter/manifest.json'; manifest=json.loads(manifest_path.read_text())
    assert manifest['engine_sha256']==old_hash
    manifest.update(engine_sha256=new_hash,engine_revision='v3-caught-location-audit',version='2026-12-21-v3-caught-location-audit')
    manifest_path.write_text(json.dumps(manifest,indent=2)+'\n')
    # Cache-bust both UI modules and enforce the new manifest revision. An old
    # worker will request a refresh rather than silently use a mismatched engine.
    worker=out/'save-converter/worker.mjs'
    worker.write_text(replace(worker.read_text(encoding='utf-8'), '2026-11-29-v3-restored', '2026-12-21-v3-caught-location-audit'), encoding='utf-8')
    app=out/'save-converter/app.mjs'
    app.write_text(replace(app.read_text(encoding='utf-8'), 'report.mjs?v=v3-restored', 'report.mjs?v=v3-caught-location-audit'), encoding='utf-8')
    report_file=out/'save-converter/report.mjs'
    old_review="if(m.source_section_split_in_target?.length)review.push(label+' — the old caught-area label has more than one new match. See the detailed report.');"
    new_review="if(m.caught_location_resolution)review.push(label+' — '+m.caught_location_resolution.reason+'.');\n   "+old_review
    report_file.write_text(replace(report_file.read_text(encoding='utf-8'),old_review,new_review), encoding='utf-8')
    offline=out/'downloads/TRE_Save_Converter_v3.html'
    page=offline.read_text(encoding='utf-8')
    match=re.search(r'"engine":"([A-Za-z0-9+/=]+)"',page)
    assert match and gzip.decompress(base64.b64decode(match[1]))==old
    page=page[:match.start(1)]+base64.b64encode(gzip.compress(data,compresslevel=9,mtime=0)).decode('ascii')+page[match.end(1):]
    page=replace(page,old_hash,new_hash)
    page=replace(page,old_review,new_review)
    note="Caught-location audit: 255 of 256 legacy byte values supported, including every named active map section, unnamed areas, special eggs, in-game trades and fateful encounters. Invalid/unused section 179 remains rejected. Shared labels use a documented representative area; full v1.5 label-only entries and v3.0.5 runtime were not independently rechecked."
    match=re.search(r'const NOTE_TEXT=("(?:\\.|[^"\\])*");',page);assert match
    page=page[:match.start(1)]+json.dumps(json.loads(match[1])+'\n\n'+note+'\n')+page[match.end(1):]
    offline.write_text(page,encoding='utf-8')
    notes=out/'downloads/TRE_Save_Converter_v3_Patch_Notes.txt'
    notes.write_text(notes.read_text(encoding='utf-8')+'\n\n'+note+'\n',encoding='utf-8')
    assert gzip.decompress(base64.b64decode(re.search(r'"engine":"([A-Za-z0-9+/=]+)"',page)[1]))==ep.read_bytes()
    print('PASS: caught-location audit and offline/online bundle parity')

if __name__=='__main__':
    import sys
    apply_caught_location_fix(sys.argv[1])
