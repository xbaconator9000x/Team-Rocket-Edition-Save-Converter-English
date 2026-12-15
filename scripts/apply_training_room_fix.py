"""Apply the audited training room fix after original vendor assets are verified."""
import base64
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
import struct
import zipfile

from kanto_training import migrate_training_room, OLD_MAIN_OFFSET, NEW_KANTO_OFFSET

NOTE = (
    "Training room fix: migrate late-Kanto progression from the old story counter "
    "to the new one, distinguishing Giovanni's pending and completed scenes. "
    "Earlier split Kanto stages have not been reconstructed."
)
REVISION = "v3-training-room-fix"


def test_migration():
    for old, expected in [(0,0),(21,0),(90,0),(91,0),(92,22),(93,23),(94,23),(179,23),(182,23)]:
        source = bytearray(0x3000)
        target = bytearray(0x3000)
        struct.pack_into('<H', source, OLD_MAIN_OFFSET, old)
        report = {'story_variable_migrations': []}
        migrate_training_room(source, target, report)
        assert struct.unpack_from('<H', target, NEW_KANTO_OFFSET)[0] == expected
        assert sum(x != 0 for x in target) == int(expected != 0)
        assert report['training_room_migration']['target_kanto_story'] == expected
    source = bytearray(0x3000)
    target = bytearray(0x3000)
    struct.pack_into('<H', source, OLD_MAIN_OFFSET, 93)
    struct.pack_into('<H', target, NEW_KANTO_OFFSET, 22)
    try:
        migrate_training_room(source, target, {'story_variable_migrations': []})
    except ValueError:
        pass
    else:
        raise AssertionError('Conflicting Kanto state should not be overwritten')
    assert struct.unpack_from('<H', target, NEW_KANTO_OFFSET)[0] == 22


def apply_training_room_fix(out):
    test_migration()
    out = Path(out)
    engine = out / 'save-converter/engine.zip'
    old = engine.read_bytes()
    old_hash = hashlib.sha256(old).hexdigest()
    buf = io.BytesIO()
    module = Path(__file__).with_name('kanto_training.py').read_bytes()
    marker = '  # Clock state and its initialized flag must move together.'
    with zipfile.ZipFile(io.BytesIO(old)) as zin, zipfile.ZipFile(buf, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zout:
        assert 'kanto_training.py' not in zin.namelist()
        assert {'rocket_save_convert.py','web_bridge.py'} <= set(zin.namelist())
        for info in zin.infolist():
            data = zin.read(info)
            if info.filename == 'rocket_save_convert.py':
                text = data.decode('utf-8')
                assert text.count(marker) == 1
                text = text.replace(marker, '  from kanto_training import migrate_training_room\n  migrate_training_room(e1,s1,report)\n' + marker)
                compile(text, info.filename, 'exec')
                data = text.encode('utf-8')
            elif info.filename == 'web_bridge.py':
                text = data.decode('utf-8')
                assert text.count('2026-11-28-html-v3') == 1
                text = text.replace('2026-11-28-html-v3', REVISION)
                compile(text, info.filename, 'exec')
                data = text.encode('utf-8')
            zout.writestr(info, data)
        compile(module, 'kanto_training.py', 'exec')
        info = zipfile.ZipInfo('kanto_training.py', (2026, 12, 16, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        zout.writestr(info, module)
    new = buf.getvalue()
    new_hash = hashlib.sha256(new).hexdigest()
    engine.write_bytes(new)
    manifest_path = out / 'save-converter/manifest.json'
    manifest = json.loads(manifest_path.read_text())
    assert manifest['engine_sha256'] == old_hash
    manifest['engine_sha256'] = new_hash
    manifest['engine_revision'] = REVISION
    manifest_path.write_text(json.dumps(manifest, indent=2) + '\n')
    offline = out / 'downloads/TRE_Save_Converter_v3.html'
    page = offline.read_text(encoding='utf-8')
    match = re.search(r'"engine":"([A-Za-z0-9+/=]+)"', page)
    assert match and gzip.decompress(base64.b64decode(match[1])) == old
    packed = base64.b64encode(gzip.compress(new, compresslevel=9, mtime=0)).decode('ascii')
    page = page[:match.start(1)] + packed + page[match.end(1):]
    assert old_hash in page
    page = page.replace(old_hash, new_hash)
    # The standalone page embeds a copy of the patch notes as a JS string.
    note_match = re.search(r'const NOTE_TEXT=("(?:\\.|[^"\\])*");', page)
    assert note_match
    note = json.loads(note_match[1])
    page = page[:note_match.start(1)] + json.dumps(note + '\n\n' + NOTE + '\n') + page[note_match.end(1):]
    offline.write_text(page, encoding='utf-8')
    notes = out / 'downloads/TRE_Save_Converter_v3_Patch_Notes.txt'
    notes.write_text(notes.read_text(encoding='utf-8') + '\n\n' + NOTE + '\n', encoding='utf-8')
    assert gzip.decompress(base64.b64decode(re.search(r'"engine":"([A-Za-z0-9+/=]+)"', page)[1])) == engine.read_bytes()
    assert new_hash in page
    print('PASS: training-room migration boundaries, conflict guard, online and offline engine integrity')


if __name__ == '__main__':
    import sys
    apply_training_room_fix(sys.argv[1])
