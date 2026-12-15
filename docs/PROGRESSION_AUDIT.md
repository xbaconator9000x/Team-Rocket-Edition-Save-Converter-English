# Progression audit: official English Johto to Unofficial TRE v3.0.6

## Scope

Static ROM-script comparison and local save/container regression testing. No private player saves or full ROMs are included. The complete ROM pair inspected was official English Johto v1.0 (SHA-256 `560c746d5b9b123dae25879979a120a1985cbb032e329b336ddfac4e83b6a6b1`) and Unofficial TRE v3.0.6 (SHA-256 `5a02069e9e1166290eb84ea98835158c54a91987ff81d26c210832b238a077ca`). The full v3.0.4 target and v1.5 source ROMs were not available for this audit; sparse converter reference data does not retain all of these scripts.

## Additional confirmed v1.0 → v3.0.6 mappings

| Old state | New state | Evidence (ROM file offsets) |
| --- | --- | --- |
| Variable 40EC | Variable 40EC | Unown encounter initialization (old 43C33B/43C6FA; new 393D39/3940FD), completion write of 2 (old 43C8E4; new 394326), six identical coordinate-event position/trigger-value pairs, old BDE2C4–BDE54C and new 10C1B24–10C1DAC. |
| Flag 085E | Flag 0F55 | Matching spectral Pokémon egg gift script, checks and sets the same flag before/after the gift, old 470EEB/470F0A and new 3D41DF/3D41FE (check start including lock/face at 3D41DD). Dialogue and gift control flow match. |
| Flag 0897 | Flag 0687 | Matching Dragon Master scene ending at main story value 174, with corresponding TM99 reward and flag write, old 42ED0B; new flag set immediately before the main variable write at 38466C. Target flag is the eighth Johto badge bit, following 0680–0686. Preserve only when the old corresponding flag was already set. |

The three old states were omitted from an actual local converter report. A repair on the corresponding current v3.0.6 save changed only three payload bytes and two checksum bytes. All 28 selected sections were checksum-valid. No runtime playthrough has been performed.

These are verified mappings for the inspected pair only. Do not add them unconditionally to the shared v3.0.4-format conversion pipeline until the original v1.5 and v3.0.4 reference semantics are checked, or a version-specific target path is implemented.

## Outstanding items

- Old flag 03A8 has competing candidates 0954 and 0412 in the existing script map. The Three Island Gym script in v3.0.6 sets 0954 (3F2C9E); this is already populated through old 01BB in the tested conversion. Old 03A8 is also cleared in a Devon-related script (29B94B), so the other context must be resolved independently. Do not indiscriminately set 0412.
- Old variable 4049 is consulted by the region-map script (2DDF3B onward); a reliable target mapping has not been established. Do not simply copy it into an unrelated variable.
- The general converter still restricts regular variable mappings to IDs below 4100. New regional counters including 4101 require a separate semantic audit; their initial or later values cannot be assumed from the main counter.
- 4102 training room milestones: 92 → 22 (pending), >=93 → 23 (completed) as implemented by the existing fix. Earlier split Kanto milestones remain unresolved. The new Giovanni scene writes main counter 89, unlike the old scene which writes 93, so early-stage compatibility requires in-game testing rather than a blanket unlock.
- Other inferred mappings, shared regional badge bits and full playthrough behavior remain unverified.

## Regression requirements

Use the original source and current target saves, preserve later gameplay on current-save repairs, validate complete section sets and checksums, and verify the affected events in the target emulator. Never commit player save data.
