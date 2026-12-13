<h1 align="center">Pokémon Team Rocket Edition</h1>
<p align="center"><strong>Save Converter & English Localisation Fixes</strong></p>
<p align="center"><a href="https://xbaconator9000x.github.io/Team-Rocket-Edition-Save-Converter-English/"><strong>Visit the Team Rocket website</strong></a> &nbsp;|&nbsp; <a href="https://xbaconator9000x.github.io/Team-Rocket-Edition-Save-Converter-English/#convert-save">Save converter</a> &nbsp;|&nbsp; <a href="https://xbaconator9000x.github.io/Team-Rocket-Edition-Save-Converter-English/#localisation">Localisation fixes</a> &nbsp;|&nbsp; <a href="https://github.com/xbaconator9000x/Team-Rocket-Edition-Save-Converter-English/issues">Bug reports</a></p>

---

I've put together a save converter for people who played the older English releases of Dragonsden's Team Rocket Edition and don't want to start over. I've also made a patch to fix some of the issues in SwiftGreninja's unofficial English translation.

## Downloads and patchers

| Tool | Compatible input | Output | Launch |
| --- | --- | --- | --- |
| **Save converter v3** | English v1.0 or v1.5 Johto battery save or supported `.svs` | v3.0.4-format `.sav`; tested in v3.0.4, v3.0.5 and v3.0.6 | [Browser converter](https://xbaconator9000x.github.io/Team-Rocket-Edition-Save-Converter-English/#convert-save) |
| **Localisation fixes v2.1** | Exact clean SwiftGreninja unofficial English 3.06, CRC32 `9897DD8C` | Patched ROM, CRC32 `5900CAD8` | [Browser patcher](https://xbaconator9000x.github.io/Team-Rocket-Edition-Save-Converter-English/#localisation) / [BPS download](site/downloads/TRE_3.06_Convention_Fixes_v2.1.bps) |
| **Original adaptive localisation patcher v2.1** | Checked 3.0.4 / 3.0.5 layouts and guarded 3.06-compatible fixes | Applicable selected fixes, technical report, BPS and undo BPS | [Original HTML](https://xbaconator9000x.github.io/Team-Rocket-Edition-Save-Converter-English/localisation/TRE_Convention_Fixes_Patcher_v2.1.html) |

You don't need to apply the localisation patch to use the save converter. Both tools run locally in your browser. Your ROM and save files aren't uploaded.

## Save converter v3

I originally made this to convert v1.5 saves to v3.0.4. I've since added support for v1.0 saves and tested the converter successfully in v3.0.5 and v3.0.6. Some translation issues remain in the English game. I've also had reports of it working with the unofficial English v3.0.4 translation. I haven't tested it in v3.1.0. Please keep a backup of your original save.

If you've tried loading your old English save in one of the newer versions, you may have been told your save is corrupt. This is because the save data is stored differently, not necessarily because there's anything wrong with your original save.

### What gets transferred?

- Party and original 14 PC boxes, Pokémon species and forms, nicknames, original trainer names/IDs, personality, experience, moves, IVs, EVs, friendship, PP boosts, Pokérus, nature mints, markings, caught level and supported origin details. Box names, wallpapers and selected box are preserved.
- Keeps existing abilities when available, even if the slot changes. Replacements are reported; Nidoking X's unavailable Adaptability becomes Sharpness. Party stats and levels are recalculated, damage adjusted for new HP, and fainted Pokémon stay fainted.
- Bag, held, registered and PC item IDs and quantities, pouches, money and coins; rebuilds the encryption. Known item effect differences are reported. All 254 checked TM/HM move assignments match.
- Mapped badges, seen/caught Pokédex entries, story/NPC/trainer flags, variables, progress counters, play time and 52 original statistics. Unknown/ambiguous flags may be skipped and reported; shared regional bits are not assumed to prove additional awards.
- Current and remembered locations, warps, last healing and escape points, on-foot sprite and initialized clock. Matches map coordinates where possible, clears old tile cache and stale NPC data and handles empty rooms such as elevators. Any fallback relocation is reported.
- Rebuilds the save section layout, save counter, expanded storage, checksums and encryption. Validates trainer identity, Pokémon checksums/counts, OT details, money/coins and supported records. Original file is never overwritten.
- Readable text and detailed JSON reports identify what was kept, changed, skipped or needs further testing.

### Known limitations

Select your original 128 KiB `.sav` file (the extra 16 bytes used by mGBA for RTC data are fine). If you're using a supported gzip-compressed VBA-family v10 `.svs` file, the converter will only recover the last valid in-game save, not the point you saved at using the emulator. Other save state formats, ROMs and saves that have already been converted aren't supported. The converter can't reliably tell v1.0 and v1.5 saves apart, so select the original version if you know it.

I haven't tested a full playthrough with a converted save or every trainer flag, move and unusual movement state. PC mail and some expanded structures aren't migrated; attached mail and certain unsupported Pokémon fields stop conversion. Daycare is excluded. Unknown species, items, caught locations or active Pokédex entries can stop conversion rather than silently discarding them. Two specific seen-only boss entries are an exception and explicitly reported. Target fields without an older equivalent use fresh-save defaults. Temporary local map changes may reset on first load.

If you get an error relating to an unmapped caught location, it's likely that the converter doesn't know what that location ID corresponds to in the newer game. It doesn't necessarily mean your save is corrupt. If you're using the latest converter and still getting the error, please let me know.

[Full patch notes and ability table changes](site/downloads/TRE_Save_Converter_v3_Patch_Notes.txt) · [Offline converter ZIP](https://xbaconator9000x.github.io/Team-Rocket-Edition-Save-Converter-English/downloads/Rocket_Save_Patcher.zip) · [Standalone HTML](https://xbaconator9000x.github.io/Team-Rocket-Edition-Save-Converter-English/downloads/TRE_Save_Converter_v3.html).

## English localisation fixes v2.1

These fixes are intended for **SwiftGreninja's unofficial English translation**. All credit for the translation goes to SwiftGreninja. I didn't develop or distribute that translation and won't provide a download or instructions to obtain it. As far as I'm aware, that particular unofficial translation isn't officially hosted elsewhere. It may be discussed through unofficial community channels on the game's official Discord; please respect the server's rules and the original team's work.

I've mainly focused on fixing text and UI issues. This isn't a patch to translate the Spanish ROM into English, and I haven't intentionally changed the game's mechanics.

### Patch for unofficial English v3.0.6

- Ability summary renderer, ability-name placement, description panel, line spacing and wrapping. The renderer checks 320 descriptions; 11 were reflowed without changing their words.
- Continue screen badge display corrected by updating four moved flag references, including the relevant Sevii badge count. Does not award badges or change Rocket History.
- Applicable earlier 3.06 graphical and interface localisation fixes, including interface labels, species categories, trainer class names and Rocket History/chronicle labels.
- The full battle formatter was not ported to 3.06. The experimental 3.0.5 Hall of Fame hotfix is not included in this exact 3.06 BPS.

| Fingerprint | Clean 3.06 input | 3.06 + v2.1 output |
| --- | --- | --- |
| Size | 32 MiB | 32 MiB |
| CRC32 | `9897DD8C` | `5900CAD8` |
| SHA-256 | `5a02069e9e1166290eb84ea98835158c54a91987ff81d26c210832b238a077ca` | `b9ec0004b9a58c5be26245fb49a35aff35c2eac19ce9dcc7e4f38ccbe1786d73` |

The BPS changes 30,728 bytes and reproduces the supplied patched build byte-for-byte. The browser patcher verifies both ROM hashes and the BPS checksum before offering a download. This is an integrity check, not a full playthrough or proof of every gameplay path. Keep backups of your ROM and save.

### Original adaptive HTML patcher

I've also kept the original v2.1 patcher available. It checks whether each fix is compatible before applying it. It uses Spanish v3.0.4 and v3.0.5 and unofficial English v3.0.4 references, with specific guarded 3.06 ports. Its selectable modules include ability layout; English opening screen, status icons, Lv and HP lettering, MONEY label and item-menu layout; battle text and name/team formatting; remaining interface labels/descriptions; Continue badge count on verified v3.0.4/3.06; and an optional experimental v3.0.5 Hall of Fame bounds-check hotfix. The reported Hall of Fame crash wasn't reproduced, so the fix is still experimental.

Some of the fixes won't work in newer versions if the relevant code or data has moved. Check the report to see which fixes were actually applied. If you're using the matching v3.0.6 ROM, I'd recommend using the BPS patch above.

## Changelog

- **Save converter v3:** English v1.0 Johto support, supported `.svs` extraction, extra caught-area and fossil Dex mappings, explicit seen-only boss omissions and the restored branded background-worker interface.
- **Save converter v2 / RC2:** Offline loader fix, readable and JSON change reports, ability mapping and Nidoking X correction, first-load tile/elevator fixes, map and warp alignment.
- **Localisation v2.1:** Guarded 3.06 ability renderer and badge-count ports, alongside applicable earlier 3.06 fixes. Exact 3.06 BPS and browser patcher are now provided separately.

## Testing and bug reports

If you find a bug, please let me know! Include your source and target game versions, emulator, exact error, location and reproduction steps. For the converter, include the downloaded report; if you're comfortable sharing the original save privately it can help reproduce a problem. For localisation, screenshots and the technical change report are useful. Please don't post ROMs, personal save files or personal information in public GitHub issues.

[Report a bug](https://github.com/xbaconator9000x/Team-Rocket-Edition-Save-Converter-English/issues).

## Credits

Full credit for the original game, story, world, maps, scripts, artwork, music, mechanics and original releases goes to **Dragonsden and the original Team Rocket Edition development team**. Please support the original project.

- [Original project's PokéCommunity thread](https://www.pokecommunity.com/threads/pok%C3%A9mon-team-rocket-edition-dragonsden-version-kanto-sevii-johto-next-release-dlc-season-4.527368/)
- [Official community Discord](https://discord.com/servers/pokemon-team-rocket-edition-953346204601815140)
- [DragonsdenRomHacking on YouTube](https://www.youtube.com/channel/UCd67s4ZEA535H1jU1FmToRw)

**SwiftGreninja** -- credit for the unofficial English translation that the localisation fixes are designed for. The translation itself isn't distributed here.

**Original English translation contributors** -- credit for the earlier English releases used as save-conversion references.

**[@xbaconator9000x](https://github.com/xbaconator9000x)** -- save converter, localisation/convention fixes, browser tools, documentation and testing. Thanks to the players who have reported bugs and helped test.

Pokémon and related trademarks belong to their respective owners, including Nintendo, Game Freak and Creatures. Independent fan project, not endorsed by the original developers or Pokémon rights holders. Pyodide and CPython runtime notices are retained in the converter.

**AI Usage Disclosure:** I developed these tools with human-directed assistance from AI tools, including implementation, ROM data comparison, changelog preparation and testing.

## Repository maintenance

The converter is integrated directly into the main website using the same underlying conversion engine. The original standalone offline download remains available. The legacy browser converter URL redirects to the integrated controls. Large runtime and standalone assets are stored in verified archive parts and assembled for GitHub Pages. See [build and release verification](docs/BUILD.md). No complete GBA ROM or personal save is committed. The converter's engine package contains sparse reference metadata and a fresh target save template, not complete playable reference ROMs or player saves.
