# Species and form coverage audit

## Aerodactyl-P
A player reported `Unmapped species 1304` for Aerodactyl-P. The old
11-byte species name is truncated; the newer game spells it out. The
source species 1304 has base stats 80/145/105/140/60/85, Rock/Dragon
and ability 26 (Levitate). Target species **1657** is Aerodactyl-P with
the same stats/type and ability 26 in slot 0. Species 911 is a different,
skeletal form and maps to target 1561. Neither maps to ordinary Aerodactyl.

## Coverage
The converter previously matched 1,115 of the 1,394 old species IDs.
I've added 263 mappings and corrected 10 existing ones, bringing that to
1,378 (273 explicit overrides in total). These are species records in the
ROM. I haven't established whether every one of them can be caught in-game. The exact
audited mappings and decision method are in
[`species_form_mappings.json`](../scripts/species_form_mappings.json).
Source and destination reference table hashes are checked before use.

The inspection covered the full original English v1.0 Johto ROM, the
v1.5-derived sparse reference, unofficial English 3.04, Spanish 3.05 and
unofficial English 3.06 Convention Fixes 2.1. Source names (1,393/1,395
including zero) and all 1,395 source species data records matched the
sparse reference at relocated offsets. Two source Paradox names are
translated differently. All 1,698 target National Dex slots match between
3.04, 3.05 and 3.06 (including empty slots); data, stats, abilities and
translation can differ by release. Aerodactyl-P's ID, stats and three
ability IDs match in all three full target ROMs.

- Source native form-list sequences at 0x6105FC through the end of the
  list near 0x610A90 and target native lists near 0x9EEB00–0x9EF600 were
  compared by base identity and ordinal. Several expanded target lists
  keep their old form sequence as a prefix. The table records ordinal
  decisions and does not claim independent visual approval of every
  cosmetic variant.
- Distinct named custom forms were checked against the target records
  in their corresponding custom-species sequences, including names,
  base stats, types, abilities and available palette comparisons.
- Additional truncated/Spanish aliases and regional forms were matched
  by explicit identities rather than copying source IDs.
- Some species and ability data change between game releases; the
  converter still uses the pinned 3.04 data for its calculations.
- The source shared Dex flag is preserved, and an owned non-egg form
  that has a separate target Dex entry receives that old seen/caught
  status. This explicitly handles Aerodactyl-P 1304 → 1657, Dex 1033.
  The old shared flag cannot distinguish which form originally set it.

## Follow-up audit of the 18 previously unresolved records

Compared both frames (1,024 bytes) of every old menu icon using the source
pointer table at 0xC72408 and target SpeciesInfo+104. The same two matches
were verified in 3.04, 3.05 and 3.06:

- **1124 → 1050 (Unown):** unique full icon match among 1,697 target IDs,
  same National Dex entry 201. The target species record is populated
  even though the target native Unown array omits this form. The old and
  new stats/abilities differ under the target game's balance rules.
- **1307 → 141 (Kabutops):** legacy non-skeletal Kabutops-P is a duplicate
  of the old ordinary Kabutops art. The old 1307/141 compressed picture
  tables at 0x54898C decompress to identical 2,048-byte pictures, their
  0x54D264 palettes are identical and the first frame from 0x561518
  is identical. Both old records have the same six stats, types, growth
  rate, National Dex and three ability IDs; the target ordinary Kabutops
  also matches those stats, types and abilities, and the full menu icon.
  The old duplicate has a genderless ratio and different base EXP yield;
  ordinary Kabutops uses the normal target gender ratio. The separate P
  species label cannot be retained. The report flags this explicitly.
  This is an audited alias, not the skeletal form 950 → 1600.

The other 16 have no full or silhouette-exact menu icon match to a target
form of the same species. The fourteen old Pikachu IDs have distinct
costume assets but no matching target costume records (the old slots are
empty). The 1096 icon matches an unrelated placeholder boss record, not
a valid Pikachu target. The Dialga-P/Palkia-P stats, abilities and icons
do not match the normal or Origin forms; their distinct records were not
found. The target species array ends at 1698 (empty terminator) in all
three inspected versions. No evidence establishes the 16 as obtainable
in normal play; absence of a match is not proof that they were unused.

## Still unsupported
16 source IDs intentionally stop conversion and report the ID, without
discarding any Pokémon or replacing a form with its base form:

| IDs | Notes |
|---|---|
| 1043, 1044 | Dialga-P / Palkia-P; no independently verified corresponding target custom forms. |
| 1083–1096 | Old Pikachu costumes; corresponding target form slots are empty and the target native form list is different. |

If you get an unmapped species error, please report it rather than release
the Pokémon. The converter stops when it can't find a matching form.

## Validation
The build tests all 1,378 mapped nonzero species across 24 encrypted record
orders. It checks the destination species ID and Pokémon checksum, IV and
experience preservation, refusal of all 16 unresolved IDs, and Aerodactyl-P
ability and split Dex behavior. Existing caught-location and progression
tests still run. Both browser and offline HTML use the same engine bytes.

A private full-save test used synthetic rosters in four batches covering
all 1,378 mapped IDs, plus six custom party Pokémon, for each of the four
browser conversion profiles. All 16 conversions passed, preserving
the exact expected party and PC IDs and validating all occupied Pokémon
checksums and all 28 output sections. The source save and ROM files are
not published. An actual emulator playthrough and every in-game encounter
and cosmetic rendering have not been tested.
