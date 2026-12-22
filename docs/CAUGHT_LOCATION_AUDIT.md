# Caught-location audit (December 2026)

I've added 33 caught-location mappings. The converter now handles **255 of the 256 possible old caught-location values**, including all 238 section IDs found in the v1.0 map headers and the unnamed-area value. Section 179 has no map header or valid name in the v1.0 ROM, so the converter still stops if it encounters it rather than guessing. No player save or ROM is included here.

## Reference evidence and method

Full official English v1.0: SHA-256 `560c746d5b9b123dae25879979a120a1985cbb032e329b336ddfac4e83b6a6b1`.
Full Unofficial TRE v3.0.4: `19295614cd3fde9a8741800bf9d3e573f686d35bd7dc5fca4d920b74dd722e56`.
Full Unofficial TRE v3.0.6: `5a02069e9e1166290eb84ea98835158c54a91987ff81d26c210832b238a077ca`.

| ROM | Map group pointer table | Area label table |
| --- | --- | --- |
| English v1.0 | 0xA336F8 | 0xCB0DA8 |
| Earlier English sparse reference | 0xA335D8 | 0xCB0C68 |
| Unofficial TRE v3.0.4 | 0x13F0D10 | 0xE66694 |
| Unofficial TRE v3.0.6 | 0x13F1A44 | 0xE67A7C |

Enumerated all 1,404 source map headers and 1,778 target map headers in each full newer ROM. All 1,329 readable map headers in the sparse source reference agree with the full v1.0 map IDs, layout IDs and section IDs; the other 75 full-ROM maps use the unnamed-area sentinel 252. The converter's original mapping was reconstructed independently: 222 supported IDs and 15 unresolved split labels among the named active sections. The remaining source IDs are legacy table entries without active map headers or non-geographic sentinels.

### Newly supported split labels

The old game stores a broad ID, not a specific map. The anchor is a representative matched map, checked against both ROM references and the existing map-ID correspondence. Other candidate area IDs remain in the conversion report. Where the map's displayed route number changed, the geographic layout match is preferred to a similarly named unrelated route. Existing 222 mappings are unchanged.

| Source | Map anchor (group, number) | Target | Meaning |
| ---: | --- | ---: | --- |
| 0 | 0, 9 | 0 | Littleroot Town |
| 13 | 0, 6 | 13 | Mossdeep City |
| 70 | 51, 43 | 70 | Hoenn Victory Road |
| 84 | 3, 21 | 352 | Route 35 |
| 97 | 1, 9 | 131 | Indigo Plateau |
| 105 | 1, 16 | 147 | Route 5 |
| 110 | 19, 22 | 152 | Route 10 |
| 158 | 3, 32 | 364 | Old Route 45 layout, now Route 47 |
| 188 | 3, 12 | 168 | Route 26 |
| 189 | 3, 37 | 369 | Route 52 |
| 196 | 3, 35 | 384 | Route 50 |
| 202 | 13, 65 | 366 / 389 | Dun Tower; 3.0.4's matched map is labelled Route 49, dedicated section 389 in 3.0.6 |
| 225 | 3, 1 | 330 | Cherrygrove City |
| 233 | 3, 10 | 338 | Mt. Silver |
| 250 | 3, 26 | 357 | Route 40 |

Ruins of Alph 213 → 318 and Goldenrod 229 → 334 were already supported and are covered by the new exhaustive regression test.

### Legacy labels not used in the 1.0 map headers

Verified target label equivalence in both full newer English ROMs. The three broad aliases have no exact label in 3.0.4 and are explicitly reported as approximations; these cannot be resolved to individual maps from a legacy caught-area byte.

| Source | Target | Meaning |
| ---: | ---: | --- |
| 64 | 64 | Meteor Falls |
| 71 | 71 | Mirage Island |
| 75 | 75 | Fiery Path |
| 77 | 77 | Jagged Pass |
| 104 | 146 | Route 4 |
| 117 | 159 | Route 17 |
| 141 | 185 | Cerulean Cave |
| 174 | 376 | Mt. Mortar |
| 183 | 126 / 214 | Lavender Radio Tower → Lavender Town in 3.0.4, dedicated tower label 214 in 3.0.6 |
| 184 | 288 | Sevii Chambers → broad Tanoby Ruins |
| 185 | 241 | Three Isle Path |
| 187 | 298 | Birth Island |
| 193 | 377 | Lake of Rage |
| 194 | 288 | Viapois Chamber → broad Tanoby Ruins |

The 3.0.6-specific 183 and 202 values are selected only by the existing explicit English v1.0 → Unofficial TRE v3.0.6 profile. All other profiles use the 3.0.4 reference semantics.

### Special native markers

The source name lookup accepts 0–251. Source map headers use 252 for unnamed locations; the newer games use 495. Native source summary comparisons at 0x211EA6, 0x211EB4 and 0x21222E identify fateful, trade and special-egg markers. Target 3.0.4 summary comparisons use the constants at 0x182DDC, 0x182DE0 and 0x185644; the equivalent constants in 3.0.6 are at 0x182FC0, 0x182FC4 and 0x1855A8. This prevents the widened target fields from interpreting these old bytes as ordinary area IDs.

| Source | Target | Meaning |
| ---: | ---: | --- |
| 252 | 495 | Unnamed area / no recorded named location |
| 253 | 32765 (0x7FFD) | Special egg |
| 254 | 32766 (0x7FFE) | In-game trade |
| 255 | 32767 (0x7FFF) | Fateful encounter |

## Tests and limitations

- Automated staging test exercises all 256 input values across 24 Pokémon substructure permutations and both target mapping variants: 255 map correctly, 179 rejects deliberately.
- Private synthetic regression derived from a checksum-valid 102-Pokémon input: three batches for each of the four UI profiles (1.0, 1.5, unspecified and explicit 1.0 → 3.0.6), covering all 255 accepted IDs. Verified each converted Pokémon's actual decrypted met field, occupied count and Pokémon checksum, and all 28 active save-section checksums. No private input/output is committed.
- Offline and online engine bundles are byte-identical after staging; worker and UI URLs are versioned to avoid older cached converter components.
- This is an audit of metadata, not a full in-game playthrough. The complete v1.5 ROM and v3.0.5 ROM were not available for a separate full label-table check. The 14 historical (no active map) entries are based on the verified v1.0 label table; three are explicitly broader aliases. Shared IDs cannot recover which original map the Pokémon was actually caught on. No changes to story flags, variables, Pokémon ownership or other conversion logic.
