<h1 align="center">Pokémon Team Rocket Edition</h1>
<p align="center"><strong>Save Converter & English Localisation Fixes</strong></p>
<p align="center"><a href="https://xbaconator9000x.github.io/Team-Rocket-Edition-Save-Converter-English/"><strong>Visit the Team Rocket website</strong></a> &nbsp;|&nbsp; <a href="https://xbaconator9000x.github.io/Team-Rocket-Edition-Save-Converter-English/#convert-save">Save converter</a> &nbsp;|&nbsp; <a href="https://xbaconator9000x.github.io/Team-Rocket-Edition-Save-Converter-English/#localisation">Localisation fixes</a> &nbsp;|&nbsp; <a href="https://tally.so/r/X5e1qg">Bug reports</a></p>

---

I made this save converter for people who have been playing the official English release of Dragonsden's Team Rocket Edition and want to catch up with the newer Unofficial TRE releases without starting over. I've also made some localisation fixes for Unofficial TRE, the English translation by SwiftGreninja.

## Downloads

| Tool | Compatible input | Output | Launch |
| --- | --- | --- | --- |
| **Save converter v3** | English v1.0 or v1.5 Johto battery save or supported `.svs` | v3.0.4-format `.sav`; tested in v3.0.4, v3.0.5 and v3.0.6 | [Browser converter](https://xbaconator9000x.github.io/Team-Rocket-Edition-Save-Converter-English/#convert-save) |
| **Localisation fixes v2.1** | Exact clean Unofficial TRE v3.0.6 (SwiftGreninja), CRC32 `9897DD8C` | Patched ROM, CRC32 `5900CAD8` | [Browser patcher](https://xbaconator9000x.github.io/Team-Rocket-Edition-Save-Converter-English/#localisation) / [BPS download](site/downloads/TRE_3.06_Convention_Fixes_v2.1.bps) |
| **Original adaptive localisation patcher v2.1** | v3.0.4 / v3.0.5 and compatible v3.0.6 fixes | Patched ROM, change report, BPS and undo BPS | [Website patcher](https://xbaconator9000x.github.io/Team-Rocket-Edition-Save-Converter-English/#localisation-patcher) / [Standalone HTML](https://xbaconator9000x.github.io/Team-Rocket-Edition-Save-Converter-English/localisation/TRE_Convention_Fixes_Patcher_v2.1.html) |

Both tools run locally in your browser. You don't need the localisation patch to convert a save.

## Save converter v3

I originally made this for v1.5 saves and have since added v1.0 support. It's been tested and works in v3.0.4, v3.0.5 and v3.0.6. I've also had reports from players using Unofficial TRE v3.0.4. Some translation issues remain in the English game. I haven't tested it in v3.1.0.

Saves from the official English v1.0 and v1.5 Johto releases aren't normally compatible with v3.0 onwards. The converter updates your old save to the newer format so you can keep your Pokémon, items and progress.

### What gets transferred?

- Pokémon in your party and PC (including supported custom forms)
- Items, money, badges and Pokédex entries
- Story progress and location (where I've been able to match the old and new game data)

<details>
<summary>Full list of transferred data</summary>

- Party and original 14 PC boxes, Pokémon species and forms, nicknames, original trainer names/IDs, personality, experience, moves, IVs, EVs, friendship, PP boosts, Pokérus, nature mints, markings, caught level and supported origin details. Box names, wallpapers and selected box are preserved.
- Keeps existing abilities when available, even if the slot changes. Replacements are reported; Nidoking X's unavailable Adaptability becomes Sharpness. Party stats and levels are recalculated, damage adjusted for new HP, and fainted Pokémon stay fainted.
- Bag, held, registered and PC item IDs and quantities, pouches, money and coins; rebuilds the encryption. Known item effect differences are reported. All 254 checked TM/HM move assignments match.
- Mapped badges, seen/caught Pokédex entries, story/NPC/trainer flags, variables, progress counters, play time and 52 original statistics. Unknown/ambiguous flags may be skipped and reported; shared regional bits are not assumed to prove additional awards.
- Current and remembered locations, warps, last healing and escape points, on-foot sprite and initialized clock. Matches map coordinates where possible, clears old tile cache and stale NPC data and handles empty rooms such as elevators. Any fallback relocation is reported.
- Rebuilds the save section layout, save counter, expanded storage, checksums and encryption. Validates trainer identity, Pokémon checksums/counts, OT details, money/coins and supported records. Original file is never overwritten.
- Readable text and detailed JSON reports identify what was kept, changed, skipped or needs further testing.

</details>

### Known limitations

Select your original 128 KiB `.sav` (mGBA's optional 16-byte RTC data is supported) or a gzip-compressed VBA-family v10 `.svs`. The latter only recovers your last in-game save. Select the original game version if you know it. Other save state formats, ROMs and already-converted saves aren't supported.

I haven't tested a full playthrough with a converted save, so please keep a backup and check your progress in-game. Daycare and PC mail aren't transferred. Some other save data isn't supported yet. If a Pokémon is holding mail, or the converter comes across an unknown species, item, caught location or active Pokédex entry, it may stop rather than lose that data. Two old seen-only boss entries are skipped and listed in the report. New save fields use the game's default values, and some temporary map changes may reset when you first load the save.

I've checked the caught-location IDs and species forms across the older and newer releases. The converter now supports 255 caught-location values and 1,378 of the 1,394 old species IDs. There are still 16 forms I couldn't find an equivalent for. Rather than replace them with the wrong Pokémon, the converter stops and reports the ID. An unmapped error doesn't necessarily mean your save is corrupt. Please report it rather than release the Pokémon.

If the old game used one caught-location name for several maps, the converter uses a checked match and notes it in the report. See the [caught-location audit](docs/CAUGHT_LOCATION_AUDIT.md) and [species/form audit](docs/SPECIES_FORM_AUDIT.md) for the full lists and testing.

[Full patch notes and ability table changes](site/downloads/TRE_Save_Converter_v3_Patch_Notes.txt) · [Offline converter ZIP](https://xbaconator9000x.github.io/Team-Rocket-Edition-Save-Converter-English/downloads/Rocket_Save_Patcher.zip) · [Standalone HTML](https://xbaconator9000x.github.io/Team-Rocket-Edition-Save-Converter-English/downloads/TRE_Save_Converter_v3.html).

## English localisation fixes v2.1

This patch is for **Unofficial TRE (SwiftGreninja's English translation)**. All credit for the translation goes to SwiftGreninja. I won't be distributing it or providing instructions on how to obtain it. As far as I'm aware, it isn't officially hosted elsewhere. You may be able to find out more through unofficial channels on the game's official Discord.

I've focused on text and UI fixes, rather than changing the game's mechanics. This isn't a translation patch for the Spanish ROM.

### Patch for Unofficial TRE v3.0.6

- Ability summary renderer, ability-name placement, description panel, line spacing and wrapping. The renderer checks 320 descriptions; 11 were reflowed without changing their words.
- Continue screen badge display corrected by updating four moved flag references, including the relevant Sevii badge count. Does not award badges or change Rocket History.
- Applicable earlier 3.06 graphical and interface localisation fixes, including interface labels, species categories, trainer class names and Rocket History/chronicle labels.
- The full battle formatter wasn't ported to v3.0.6. The v3.0.5 Hall of Fame fix isn't included in the v3.0.6 BPS.

<details>
<summary>ROM and patch checksums</summary>

| Fingerprint | Clean 3.06 input | 3.06 + v2.1 output |
| --- | --- | --- |
| Size | 32 MiB | 32 MiB |
| CRC32 | `9897DD8C` | `5900CAD8` |
| SHA-256 | `5a02069e9e1166290eb84ea98835158c54a91987ff81d26c210832b238a077ca` | `b9ec0004b9a58c5be26245fb49a35aff35c2eac19ce9dcc7e4f38ccbe1786d73` |

The BPS changes 30,728 bytes and matches the patched build byte-for-byte. The browser patcher verifies the ROM and patch checksums. This doesn't mean I've tested every part of the game. Keep backups of your ROM and save.

</details>

### Original adaptive HTML patcher

You can select individual fixes or click All in the website patcher. It checks each fix before applying it. The standalone HTML patcher is also available. It uses Spanish v3.0.4 and v3.0.5 and Unofficial TRE v3.0.4 references, with specific guarded 3.06 ports. Its selectable modules include ability layout; English opening screen, status icons, Lv and HP lettering, MONEY label and item-menu layout; battle text and name/team formatting; remaining interface labels/descriptions; Continue badge count on verified v3.0.4/3.06; and the v3.0.5 Hall of Fame crash fix.

If the code or data has moved, some fixes may be skipped. Check the report to see what was applied. I'd recommend the BPS patch above for the matching v3.0.6 ROM.

## Changelog

### Save converter v3 (latest fixes)

- Added support for Aerodactyl-P and 262 other previously unmapped species IDs, and corrected 10 existing species mappings.
- Added the missing Unown form. The old non-skeletal Kabutops-P now converts to regular Kabutops (same artwork, stats and abilities, but the new game's normal gender ratio applies).
- Added 33 caught-location mappings, including special eggs, trades and fateful encounters. All 255 supported caught-location values and all 1,378 supported species passed automated conversion tests. Section 179 is unused/invalid. I haven't independently rechecked every v1.5 and v3.0.5 location label.
- Fixed an issue where people who had already unlocked the Rocket Base training room lost access to it after converting their save.
- Added mappings for the completed Unown encounters, spectral Pokémon egg and eighth Johto badge when converting English v1.0 to Unofficial TRE v3.0.6. These particular mappings haven't been verified for the other versions.
- Earlier Kanto story states, the two newly mapped forms in-game and a full converted-save playthrough still need testing.

### Save converter v3

- Added support for English v1.0 Johto saves.
- Added support for recovering your last in-game save from compatible .svs files.
- Added more caught-location and fossil Pokédex mappings, with skipped seen-only boss entries listed in the report.
- Restored the original converter interface and background worker.

### Save converter v2 / RC2

- Fixed the offline converter getting stuck on loading.
- Added readable and JSON conversion reports.
- Fixed ability changes (including Nidoking X).
- Fixed incorrect map tiles on first load and a conversion error in empty rooms (including the elevator).
- Accounted for changes to map and warp locations.

### Localisation v2.1

- Fixed ability description layout and the Continue screen badge count in v3.0.6.
- Included earlier text and UI fixes where compatible.
- Added a separate BPS patch for Unofficial TRE v3.0.6. The original patcher is still available if you want to choose individual fixes.

## Testing and bug reports

If you find a bug, please let me know! Include the game versions, emulator and what happened. Screenshots, videos and the converter or patcher report are helpful. No personal information is required. Please don't upload ROMs, patches or save files.

**[Submit a bug report](https://tally.so/r/X5e1qg)** · [GitHub issues](https://github.com/xbaconator9000x/Team-Rocket-Edition-Save-Converter-English/issues)

## Credits

Full credit for the original game, story, world, maps, scripts, artwork, music, mechanics and original releases goes to **Dragonsden and the original Team Rocket Edition development team**. Please support the original project.

- [Original project's PokéCommunity thread](https://www.pokecommunity.com/threads/pok%C3%A9mon-team-rocket-edition-dragonsden-version-kanto-sevii-johto-next-release-dlc-season-4.527368/)
- [Official community Discord](https://discord.com/servers/pokemon-team-rocket-edition-953346204601815140)
- [DragonsdenRomHacking on YouTube](https://www.youtube.com/channel/UCd67s4ZEA535H1jU1FmToRw)

**SwiftGreninja** -- credit for Unofficial TRE, the English translation these fixes are designed for. The translation itself isn't distributed here.

**Original English translation contributors** -- credit for the earlier English releases used as save-conversion references.

**[@xbaconator9000x](https://github.com/xbaconator9000x)** -- save converter, localisation/convention fixes, browser tools, documentation and testing. Thanks to the players who have reported bugs and helped test.

Pokémon and related trademarks belong to their respective owners, including Nintendo, Game Freak and Creatures. Independent fan project, not endorsed by the original developers or Pokémon rights holders. Pyodide and CPython runtime notices are retained in the converter.

**AI Usage Disclosure:** I've used AI tools to assist with the development of the save converter, localisation patch and website. This included implementation, ROM data comparison, changelogs and testing.

<details>
<summary>Repository maintenance</summary>

The converter is now on the main website. The offline version uses the same conversion engine, and the old converter link redirects to the new page. Large runtime and standalone assets are stored in verified archive parts and assembled for GitHub Pages. See [build and release verification](docs/BUILD.md). No complete GBA ROM or personal save is committed. The converter's engine package contains sparse reference metadata and a fresh target save template, not complete playable reference ROMs or player saves.

</details>
