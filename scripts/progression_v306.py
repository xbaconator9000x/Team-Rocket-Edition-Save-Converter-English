"""Verified official English 1.0 → Unofficial TRE 3.0.6 completion mappings."""
import struct

PROFILE = '1.0-to-3.0.6'
FLAG_RULES = ((0x085E, 0x0F55, 'Spectral Pokémon egg received'),
              (0x0897, 0x0687, 'Eighth Johto badge earned'))


def migrate_v306(source, target, report):
    """Only restore proven completion states. Do not infer intermediate stages."""
    results = []
    old = struct.unpack_from('<H', source, 0x1F6C + 2 * 0xEC)[0]
    pos = 0x217E + 2 * 0xEC
    before = struct.unpack_from('<H', target, pos)[0]
    if old == 2:
        if before not in (0, 2):
            raise ValueError('Conflicting Unown progression; refusing to overwrite story state.')
        struct.pack_into('<H', target, pos, 2)
        report['unmapped_nonzero_variables'].pop('0x40ec', None)
        report['verified_nonzero_variables']['0x40ec'] = {'source_value': 2, 'target': '0x40ec', 'reason': 'Unown encounter completion (verified v1.0 → v3.0.6)'}
        report['story_variable_migrations'].append({'source': '0x40ec', 'target': '0x40ec', 'value': 2, 'reason': 'Unown encounter completion (verified v1.0 → v3.0.6)'})
        results.append({'state': 'Unown encounters', 'target': '0x40ec', 'before': before, 'after': 2})
    for old_id, new_id, reason in FLAG_RULES:
        if not source[0x1CA8 + old_id // 8] & (1 << (old_id % 8)):
            continue
        pos = 0x1DB0 + new_id // 8
        mask = 1 << (new_id % 8)
        before = bool(target[pos] & mask)
        target[pos] |= mask
        old_key, new_key = hex(old_id), hex(new_id)
        report['unmapped_set_flags'] = [f for f in report['unmapped_set_flags'] if f != old_key]
        report['state_mapping_notes'].pop(old_key, None)
        record = {'targets': [new_key], 'reason': reason + ' (verified v1.0 → v3.0.6)'}
        report['verified_set_flags'][old_key] = record
        report['story_flag_migrations'].append({'source': old_key, 'method': 'verified', **record})
        results.append({'state': reason, 'target': new_key, 'before': before, 'after': True})
    report['v306_progression_migrations'] = results


def test_v306():
    def report():
        return {'unmapped_nonzero_variables': {'0x40ec': 2}, 'unmapped_set_flags': ['0x85e', '0x897', '0x123'], 'state_mapping_notes': {}, 'verified_nonzero_variables': {}, 'verified_set_flags': {}, 'story_variable_migrations': [], 'story_flag_migrations': []}
    for bits in range(8):
        source, target = bytearray(0x3000), bytearray(0x3000)
        struct.pack_into('<H', source, 0x1F6C + 2 * 0xEC, 2 if bits & 1 else 1)
        for i, (old, new, _) in enumerate(FLAG_RULES, 1):
            if bits & (1 << i): source[0x1CA8 + old // 8] |= 1 << (old % 8)
        target[0x1DB0 + 0x687 // 8] = 0x01  # preserve adjacent badge bit
        expected = bytearray(target)
        if bits & 1: struct.pack_into('<H', expected, 0x217E + 2 * 0xEC, 2)
        for i, (_, new, _) in enumerate(FLAG_RULES, 1):
            if bits & (1 << i): expected[0x1DB0 + new // 8] |= 1 << (new % 8)
        r = report()
        migrate_v306(source, target, r)
        assert target == expected
        assert len(r['v306_progression_migrations']) == bits.bit_count()
        assert '0x123' in r['unmapped_set_flags']
        assert ('0x40ec' not in r['unmapped_nonzero_variables']) == bool(bits & 1)
        migrate_v306(source, target, report())
        assert target == expected
    source, target = bytearray(0x3000), bytearray(0x3000)
    struct.pack_into('<H', source, 0x1F6C + 2 * 0xEC, 2)
    struct.pack_into('<H', target, 0x217E + 2 * 0xEC, 1)
    try:
        migrate_v306(source, target, report())
    except ValueError:
        pass
    else:
        raise AssertionError('Conflicting Unown state was overwritten')
    assert struct.unpack_from('<H', target, 0x217E + 2 * 0xEC)[0] == 1


def apply_progression_fix(out):
    """Build identical version-scoped engines for the website and offline HTML."""
    import base64, gzip, hashlib, io, json, re, zipfile
    from pathlib import Path
    test_v306()
    out = Path(out)
    engine = out / 'save-converter/engine.zip'
    old = engine.read_bytes()
    old_hash = hashlib.sha256(old).hexdigest()
    buf = io.BytesIO()
    def replace(text, a, b):
        assert text.count(a) == 1, f'Unexpected progression build marker: {a}'
        return text.replace(a, b, 1)
    with zipfile.ZipFile(io.BytesIO(old)) as zin, zipfile.ZipFile(buf, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zout:
        assert 'progression_v306.py' not in zin.namelist()
        for info in zin.infolist():
            data = zin.read(info)
            if info.filename == 'rocket_save_convert.py':
                text = data.decode('utf-8')
                marker = '  migrate_training_room(e1,s1,report)'
                text = replace(text, marker, marker + "\n  from progression_v306 import PROFILE, migrate_v306\n  if getattr(args,'conversion_profile',None)==PROFILE:\n   migrate_v306(e1,s1,report)")
                compile(text, info.filename, 'exec'); data = text.encode('utf-8')
            elif info.filename == 'web_bridge.py':
                text = data.decode('utf-8')
                text = replace(text, "    if source_version not in ('1.0','1.5','unknown'):", "    from progression_v306 import PROFILE\n    conversion_profile=source_version\n    if source_version==PROFILE: source_version='1.0'\n    if source_version not in ('1.0','1.5','unknown'):")
                text = replace(text, "mode='campaign',experimental=True,", "mode='campaign',experimental=True,conversion_profile=conversion_profile,")
                text = replace(text, "report['source_version']=source_version", "report['source_version']=source_version\n        report['conversion_profile']=conversion_profile\n        if conversion_profile==PROFILE:\n            report['target_profile']='3.0.4 container format with verified v1.0 to Unofficial TRE v3.0.6 completion mappings.'\n        else:\n            report['limitations'].append('Additional v3.0.6-specific progression mappings not applied; choose the verified v1.0 to v3.0.6 profile when appropriate.')")
                base = "        report['target_profile']='3.0.4 reference format; previously beta-tested in 3.0.5. 3.1.0 has not been directly validated.'\n"
                text = replace(text, base, '')
                text = replace(text, "        report['conversion_profile']=conversion_profile", base + "        report['conversion_profile']=conversion_profile")
                text = replace(text, 'v3-training-room-fix', 'v3-progression-fix')
                compile(text, info.filename, 'exec'); data = text.encode('utf-8')
            zout.writestr(info, data)
        info = zipfile.ZipInfo('progression_v306.py', (2026, 12, 16, 0, 0, 0)); info.compress_type = zipfile.ZIP_DEFLATED
        zout.writestr(info, Path(__file__).read_bytes())
    new = buf.getvalue(); new_hash = hashlib.sha256(new).hexdigest()
    engine.write_bytes(new)
    manifest_path = out / 'save-converter/manifest.json'; manifest = json.loads(manifest_path.read_text())
    assert manifest['engine_sha256'] == old_hash
    manifest.update(engine_sha256=new_hash, engine_revision='v3-progression-fix'); manifest_path.write_text(json.dumps(manifest, indent=2)+'\n')
    option = '<option value="1.0-to-3.0.6">English v1.0 → Unofficial TRE v3.0.6 (progression fixes)</option>'
    note = 'Select the v1.0 → Unofficial TRE v3.0.6 profile for the three additional verified progression mappings (Unown, spectral Pokémon egg and eighth Johto badge). Other profiles retain the previous mappings; the additional fixes have not been verified for v1.5 or v3.0.4/3.0.5.'
    def update_selector(page):
        page = replace(page, 'Original game version', 'Conversion profile')
        return replace(page, '<option value="1.0">', option+'<option value="1.0">')
    legacy = out / 'save-converter/index.html'
    if legacy.exists():
        page = update_selector(legacy.read_text(encoding='utf-8'))
        legacy.write_text(page, encoding='utf-8')
    offline = out / 'downloads/TRE_Save_Converter_v3.html'
    page = update_selector(offline.read_text(encoding='utf-8'))
    match = re.search(r'"engine":"([A-Za-z0-9+/=]+)"', page)
    assert match and gzip.decompress(base64.b64decode(match[1])) == old
    page = page[:match.start(1)] + base64.b64encode(gzip.compress(new, compresslevel=9, mtime=0)).decode('ascii') + page[match.end(1):]
    page = replace(page, old_hash, new_hash)
    match = re.search(r'const NOTE_TEXT=("(?:\\.|[^"\\])*");', page); assert match
    page = page[:match.start(1)] + json.dumps(json.loads(match[1])+'\n\n'+note+'\n') + page[match.end(1):]
    offline.write_text(page, encoding='utf-8')
    notes = out / 'downloads/TRE_Save_Converter_v3_Patch_Notes.txt'
    notes.write_text(notes.read_text(encoding='utf-8')+'\n\n'+note+'\n', encoding='utf-8')
    assert gzip.decompress(base64.b64decode(re.search(r'"engine":"([A-Za-z0-9+/=]+)"', page)[1])) == engine.read_bytes()
    print('PASS: additional version-scoped progression rules, conflict guards and offline/online bundle parity')


if __name__ == '__main__':
    import sys
    apply_progression_fix(sys.argv[1])
