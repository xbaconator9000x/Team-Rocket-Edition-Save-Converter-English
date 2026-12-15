"""Migrate the verified late-Kanto training-room milestones, not unrelated early stages."""
import struct

OLD_MAIN_OFFSET = 0x1F6C + 2 * (0x40F7 - 0x4000)
NEW_KANTO_OFFSET = 0x217E + 2 * (0x4102 - 0x4000)


def migrate_training_room(source, target, report):
    old = struct.unpack_from('<H', source, OLD_MAIN_OFFSET)[0]
    before = struct.unpack_from('<H', target, NEW_KANTO_OFFSET)[0]
    # The old invitation sets 92 (ROM 0x3F922C). The old training-room
    # Giovanni scene runs at 92 (0x393F14) and sets 93 (0x39405C).
    # In Unofficial TRE 3.0.6, 22 triggers that scene (0x2DE660),
    # which sets 23 (0x2DE869). Do not guess the earlier split stages.
    value = 23 if old >= 93 else 22 if old == 92 else None
    if value is None:
        report['training_room_migration'] = {'source_main_story': old, 'target_kanto_story': before, 'status': 'unchanged; earlier Kanto stages not reconstructed'}
        return
    if before not in (0, value):
        raise ValueError('Conflicting target Kanto progression; refusing to overwrite story state.')
    struct.pack_into('<H', target, NEW_KANTO_OFFSET, value)
    reason = 'Giovanni training-room scene completed' if value == 23 else 'Giovanni training-room invitation received; scene pending'
    report['training_room_migration'] = {'source_main_story': old, 'target_kanto_story': value, 'previous_target_value': before, 'status': reason}
    report['story_variable_migrations'].append({'source': '0x40f7', 'target': '0x4102', 'source_value': old, 'value': value, 'reason': reason})
