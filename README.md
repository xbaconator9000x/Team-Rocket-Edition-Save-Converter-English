<h1 align="center">Pokémon Team Rocket Edition</h1>
<p align="center"><strong>Save Converter & English Localisation Fixes</strong></p>
<p align="center"><a href="https://xbaconator9000x.github.io/Team-Rocket-Edition-Save-Converter-English/"><strong>Visit the Team Rocket website</strong></a> &nbsp;|&nbsp; <a href="https://xbaconator9000x.github.io/Team-Rocket-Edition-Save-Converter-English/#convert-save">Save converter</a> &nbsp;|&nbsp; <a href="https://xbaconator9000x.github.io/Team-Rocket-Edition-Save-Converter-English/#localisation">Localisation fixes</a> &nbsp;|&nbsp; <a href="https://github.com/xbaconator9000x/Team-Rocket-Edition-Save-Converter-English/issues">Bug reports</a></p>

---

I put these tools together to help people keep playing Dragonsden's Team Rocket Edition without having to start their adventure again, and to tidy up some of the remaining English interface issues. These are independent fan-made tools. I haven't made a new translation or a new version of the game.

## Choose your tool

| Tool | Compatible input | Output | Launch |
| --- | --- | --- | --- |
| **Save converter v3** | English v1.0 or v1.5 Johto battery save or supported `.svs` | v3.0.4-format `.sav`; tested in v3.0.4, v3.0.5 and v3.0.6 | [Browser converter](https://xbaconator9000x.github.io/Team-Rocket-Edition-Save-Converter-English/#convert-save) |
| **Localisation fixes v2.1** | Exact clean Swift Greninja unofficial English 3.06, CRC32 `9897DD8C` | Patched ROM, CRC32 `5900CAD8` | [Browser patcher](https://xbaconator9000x.github.io/Team-Rocket-Edition-Save-Converter-English/#localisation) / [BPS download](site/downloads/TRE_3.06_Convention_Fixes_v2.1.bps) |
| **Original adaptive localisation patcher v2.1** | Checked 3.0.4 / 3.0.5 layouts and guarded 3.06-compatible fixes | Applicable selected fixes, technical report, BPS and undo BPS | [Original HTML](https://xbaconator9000x.github.io/Team-Rocket-Edition-Save-Converter-English/localisation/TRE_Convention_Fixes_Patcher_v2.1.html) |

You don't need to use the localisation patch to convert a save. The two tools are completely separate. Both run locally on your device. No ROMs or personal saves are distributed or uploaded.

## Save converter v3

Built for English v1.5 saves going to v3.0.4. V3 adds English v1.0 Johto support. I've tested the converter successfully in v3.0.4, v3.0.5 and v3.0.6. Some translation issues remain in the English game. Players have also reported successful conversions with the unofficial English v3.0.4 translation. The v3.1.0 ROM and other newer target builds haven't been directly tested. Keep a backup and check your save before you carry on.

The older English releases use a different save structure. Loading one directly in the newer game can result in a corrupted-save error, even if it works in the original game.

### What it carries over

- Party and original 14 PC boxes, Pokémon species and forms, nicknames, original trainer names/IDs, personality, experience, moves, IVs, EVs, friendship, PP boosts, Pokérus, nature mints, markings, caught level and supported origin details. Box names, wallpapers and selected box are preserved.
- Keeps existing abilities when available, even if the slot changes. Replacements are reported; Nidoking X's unavailable Adaptability becomes Sharpness. Party stats and levels are recalculated, damage adjusted for new HP, and fainted Pokémon stay fainted.
- Bag, held, registered and PC item IDs and quantities, pouches, money and coins; rebuilds the encryption. Known item effect differences are reported. All 254 checked TM/HM move assignments match.
- Mapped badges, seen/caught Pokédex entries, story/NPC/trainer flags, variables, progress counters, play time and 52 original statistics. Unknown/ambiguous flags may be skipped and reported; shared regional bits are not assumed to prove additional awards.
- Current and remembered locations, warps, last healing and escape points, on-foot sprite and initialized clock. Matches map coordinates where possible, clears old tile cache and stale NPC data and handles empty rooms such as elevators. Any fallback relocation is reported.
- Rebuilds the save section layout, save counter, expanded storage, checksums and encryption. Validates trainer identity, Pokémon checksums/counts, OT details, money/coins and supported records. Original file is never overwritten.
- Readable text and detailed JSON reports identify what was kept, changed, skipped or needs further testing.

### Compatibility and limitations

Use a normal 128 KiB `.sav` battery save; the optional 16-byte mGBA RTC trailer is accepted. Supported gzip-compressed VBA-family v10 `.svs` files recover only the last valid in-game save, not unsaved gameplay. Other save-state formats, ROMs and already-converted saves are not valid inputs. A save alone cannot reliably identify v1.0 versus v1.5.

Full campaign progression, every trainer flag, every move and unusual movement states aren't exhaustively tested. PC mail and some expanded structures aren't migrated; attached mail and certain unsupported Pokémon fields stop conversion. Daycare is excluded. Unknown species, items, caught locations or active Pokédex entries can stop conversion rather than silently discarding them. Two specific seen-only boss entries are an exception and explicitly reported. Target fields without an older equivalent use fresh-save defaults. Temporary local map changes may reset on first load.

If you get an unmapped caught-location error, this doesn't necessarily mean your original save is corrupt. It means a caught-location ID could not be safely mapped by the converter. Use the latest version and report the exact error if it persists.

[Full patch notes and ability table changes](site/downloads/TRE_Save_Converter_v3_Patch_Notes.txt) · [Offline converter ZIP](https://xbaconator9000x.github.io/Team-Rocket-Edition-Save-Converter-English/downloads/Rocket_Save_Patcher.zip) · [Standalone HTML](https://xbaconator9000x.github.io/Team-Rocket-Edition-Save-Converter-English/downloads/TRE_Save_Converter_v3.html).

## English localisation fixes v2.1

These fixes are intended for **Swift Greninja's unofficial English translation**. All credit for the translation goes to Swift Greninja. I didn't develop or distribute that translation and won't provide a download or instructions to obtain it. As far as I'm aware, that particular unofficial translation isn't officially hosted elsewhere. It may be discussed through unofficial community channels on the game's official Discord; please respect the server's rules and the original team's work.

The aim is to improve English conventions, not rewrite the story or change gameplay mechanics. This isn't a patch that translates the Spanish game into English.

### Exact 3.06 BPS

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

The original v2.1 patcher remains available for individually guarded fixes. It uses Spanish v3.0.4 and v3.0.5 and unofficial English v3.0.4 references, with specific guarded 3.06 ports. Its selectable modules include ability layout; English opening screen, status icons, Lv and HP lettering, MONEY label and item-menu layout; battle text and name/team formatting; remaining interface labels/descriptions; Continue badge count on verified v3.0.4/3.06; and an optional experimental v3.0.5 Hall of Fame bounds-check hotfix. The reported Hall of Fame crash wasn't reproduced, so the fix is still experimental.

Some fixes may not match newer layouts. The patcher reports what it applied or retained. Not every module works on every release. The fixed BPS above is the recommended route if your input matches the exact 3.06 fingerprint.

## Changelog

- **Save converter v3:** English v1.0 Johto support, supported `.svs` extraction, extra caught-area and fossil Dex mappings, explicit seen-only boss omissions and the restored branded background-worker interface.
- **Save converter v2 / RC2:** Offline loader fix, readable and JSON change reports, ability mapping and Nidoking X correction, first-load tile/elevator fixes, map and warp alignment.
- **Localisation v2.1:** Guarded 3.06 ability renderer and badge-count ports, alongside applicable earlier 3.06 fixes. Exact 3.06 BPS and browser patcher are now provided separately.

## Testing and bug reports

If something doesn't work, please let me know. Include your source and target game versions, emulator, exact error, location and reproduction steps. For the converter, include the downloaded report; if you're comfortable sharing the original save privately it can help reproduce a problem. For localisation, screenshots and the technical change report are useful. Please don't post ROMs, personal save files or personal information in public GitHub issues.

[Report a bug](https://github.com/xbaconator9000x/Team-Rocket-Edition-Save-Converter-English/issues).

## Credits

Full credit for the original game, story, world, maps, scripts, artwork, music, mechanics and original releases goes to **Dragonsden and the original Team Rocket Edition development team**. These tools wouldn't exist without their work. Please support the original project.

- [Original project's PokéCommunity thread](https://www.pokecommunity.com/threads/pok%C3%A9mon-team-rocket-edition-dragonsden-version-kanto-sevii-johto-next-release-dlc-season-4.527368/)
- [Official community Discord](https://discord.com/servers/pokemon-team-rocket-edition-953346204601815140)
- [DragonsdenRomHacking on YouTube](https://www.youtube.com/channel/UCd67s4ZEA535H1jU1FmToRw)

**Swift Greninja** -- credit for the unofficial English translation that the localisation fixes are designed for. The translation itself isn't distributed here.

**Original English translation contributors** -- credit for the earlier English releases used as save-conversion references.

**[@xbaconator9000x](https://github.com/xbaconator9000x)** -- save converter, localisation/convention fixes, browser tools, documentation and testing. Thanks to the players who have reported bugs and helped test.

Pokémon and related trademarks belong to their respective owners, including Nintendo, Game Freak and Creatures. Independent fan project, not endorsed by the original developers or Pokémon rights holders. Pyodide and CPython runtime notices are retained in the converter.

**AI Usage Disclosure:** I developed these tools with human-directed assistance from AI tools, including implementation, ROM data comparison, changelog preparation and testing.

## Repository maintenance

The converter is integrated directly into the main website using the same underlying conversion engine. The original standalone offline download remains available. The legacy browser converter URL redirects to the integrated controls. Large runtime and standalone assets are stored in verified archive parts and assembled for GitHub Pages. See [build and release verification](docs/BUILD.md). No complete GBA ROM or personal save is committed. The converter's engine package contains sparse reference metadata and a fresh target save template, not complete playable reference ROMs or player saves.
