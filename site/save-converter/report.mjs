const sourcePockets={1:'Items',2:'Medicine',3:'Poké Balls',4:'Held items',5:'Berries',6:'Key items',7:'TMs/HMs',8:'Battle items'};
const targetPockets={0:'Items',1:'Medicine',2:'TMs/HMs',3:'Battle items',4:'Poké Balls',5:'Held items',6:'Berries',7:'Key items'};
function readableName(name){return String(name||'').replace(/\[b5\]/gi,'').trim()}
export function buildChangeLog(r){
 const changed=[],kept=[],skipped=[],review=[];
 const add=(list,category,text)=>list.push({category,text});
 const change=(category,text)=>add(changed,category,text),keep=(category,text)=>add(kept,category,text),skip=(category,text)=>add(skipped,category,text);
 change('Save format','Rebuilt the save sections, encryption and checksums for the 3.0.4 reference format.');
 if(r.input?.kind==='svs')change('Save state','Recovered the last in-game battery save (generation '+r.input.save_generation+'). Unsaved emulator state was not migrated.');
 review.push('The exact v3.1.0 ROM has not been directly tested. Check the converted save in your game before continuing.');
 change('Pokémon format','Moved the Pokémon header, ability, obedience and caught-data fields to the new format.');
 keep('Trainer','Kept your name, trainer ID, secret ID and play time.');
 keep('Money','Kept your money and coins.');
 keep('Boxes','Kept the original box names, wallpapers and selected box. Extra boxes start empty.');
 keep('New fields','Kept the fresh-save settings and new fields that have no 1.5 equivalent.');
 const mons=r.pokemon_migrations||[];
 mons.forEach((mon,i)=>{
  const species=readableName(mon.species_name)||('Species '+mon.source_species);
  const nick=readableName(mon.nickname),label=mon.location+': '+(nick&&nick!==species?nick+' ('+species+')':species);
  if(mon.source_species!==mon.target_species)change('Species',label+' — species ID '+mon.source_species+' → '+mon.target_species+'.');
  else keep('Species',label+' — species unchanged.');
  keep('Pokémon identity',label+' — kept nickname, personality, markings, OT name and full OT ID.');
  keep('Experience and training',label+' — kept experience '+mon.experience+', IVs '+mon.ivs.join('/')+' and EVs '+mon.evs.join('/')+'.');
  keep('Moves',label+' — kept moves and their IDs'+(mon.moves?.length?' ('+mon.moves.join(', ')+')':'')+'.');
  if(mon.source_held_item!==mon.target_held_item)change('Held items',label+' — '+mon.held_item_name+', item ID '+mon.source_held_item+' → '+mon.target_held_item+'.');
  else keep('Held items',label+' — '+(mon.source_held_item?'held item kept':'no held item')+'.');
  const a=r.ability_migrations?.[i];
  if(a){
   const target=a.target_ability_id===292?'Sharpness':a.preserved?a.source_ability:a.target_ability;
   if(a.preserved&&a.source_slot===a.target_slot)keep('Abilities',label+' — kept '+a.source_ability+'.');
   else if(a.preserved)change('Ability slots',label+' — kept '+a.source_ability+' and moved it from slot '+(a.source_slot+1)+' to '+(a.target_slot+1)+'.');
   else change('Abilities',label+' — '+a.source_ability+' → '+target+'.'+(a.fallback_policy?'':' This needs checking in game.'));
  }
  const m=r.pokemon_metadata_migrations?.[i];
  if(m){
   if(m.source_met_section!==m.target_met_section)change('Caught locations',label+' — caught-area ID '+m.source_met_section+' → '+m.target_met_section+'.');
   else keep('Caught locations',label+' — caught-area ID kept.');
   keep('Pokémon details',label+' — kept caught level '+m.source_met_level+', Poké Ball '+m.ball_id+', friendship '+m.friendship+', PP boosts '+m.pp_bonuses+', Pokérus '+m.pokerus+' and origin details.');
   if(m.mint_nature!==null&&m.mint_nature!==undefined)keep('Mints',label+' — kept the mint change (nature '+m.mint_nature+').');
   if(m.source_section_split_in_target?.length)review.push(label+' — the old caught-area label has more than one new match. See the detailed report.');
  }
 });
 (r.party_stat_migrations||[]).forEach((s,i)=>{
  const text='Party slot '+(i+1)+' — level '+s.old_level+' → '+s.target_level+'; HP '+s.old_hp+' → '+s.target_hp+'; stats '+s.old_stats.join('/')+' → '+s.target_stats.join('/')+' (HP/Atk/Def/Speed/Sp. Atk/Sp. Def).';
  if(s.old_level===s.target_level&&s.old_hp===s.target_hp&&s.old_stats.every((v,j)=>v===s.target_stats[j]))keep('Party stats',text);
  else change('Party stats',text);
 });
 (r.inventory?.items||[]).forEach(item=>{
  const label=readableName(item.name)||('Item '+item.source_item);
  if(item.source_item!==item.target_item)change('Item IDs',label+' ×'+item.quantity+' — item ID '+item.source_item+' → '+item.target_item+'.');
  else keep('Item IDs',label+' ×'+item.quantity+' — item ID kept.');
  if(item.pocket_changed)change('Bag pouches',label+' ×'+item.quantity+' — '+sourcePockets[item.source_pocket]+' → '+targetPockets[item.target_pocket]+'.');
  else keep('Bag pouches',label+' ×'+item.quantity+' — kept in '+targetPockets[item.target_pocket]+'.');
 });
 (r.inventory?.changed_item_behavior||[]).forEach(item=>review.push('Item '+item.source_item+' → '+item.target_item+' has a different effect in the new game. '+item.note));
 (r.pc_item_migrations||[]).forEach(item=>{
  const text='PC slot '+item.slot+' — '+item.name+' ×'+item.quantity+', item ID '+item.source_item+' → '+item.target_item+'.';
  if(item.source_item===item.target_item)keep('PC items',text);else change('PC items',text);
 });
 if(r.registered_item_migration){
  const item=r.registered_item_migration,text=item.source_item?'Registered item '+item.source_item+' → '+item.target_item+'.':'No item was registered.';
  if(item.source_item===item.target_item)keep('Registered item',text);else change('Registered item',text);
 }
 (r.pokedex?.entries||[]).forEach(entry=>{
  const text='Pokédex '+entry.source_national+' → '+entry.target_national+' — '+[entry.seen?'seen':'',entry.caught?'caught':''].filter(Boolean).join(' and ')+'.';
  if(entry.source_national===entry.target_national)keep('Pokédex',text);else change('Pokédex',text);
 });
 (r.pokedex?.omitted_seen_only||[]).forEach(entry=>skip('Pokédex','Old seen-only entry '+entry.source_national+' — '+entry.reason));
 if(r.pokedex?.seen_entries_merged||r.pokedex?.caught_entries_merged)change('Pokédex','Merged overlapping National Dex entries for forms: '+r.pokedex.seen_entries_merged+' seen, '+r.pokedex.caught_entries_merged+' caught.');
 if(r.game_statistics){
  change('Game records','Moved all '+r.game_statistics.translated_count+' original statistics to the new save format.');
  for(const [id,value] of Object.entries(r.game_statistics.nonzero||{}))keep('Game records','Statistic '+id+' — kept value '+value+'.');
 }
 (r.story_flag_migrations||[]).forEach(row=>{
  const category=row.targets.some(x=>{const n=parseInt(x,16);return n>=0x678&&n<=0x6a1})?'Badges':row.method==='trainer'?'Trainer battles':'Story flags';
  const text='Flag '+row.source+' → '+row.targets.join(', ')+(row.method==='inferred'?' (inferred match; needs playtesting)':'')+'.';
  if(row.targets.length===1&&row.targets[0]===row.source)keep(category,text);else change(category,text);
 });
 (r.story_variable_migrations||[]).forEach(row=>{
  const text='Counter '+row.source+' → '+row.target+'; value '+row.value+'.';
  if(row.source===row.target)keep('Progress counters',text);else change('Progress counters',text);
 });
 if(r.clock_state)change('Clock','Moved the saved clock data and its initialized flag.');
 (r.location?.saved_destinations||[]).forEach(row=>{
  const labels={current:'Current map',continue:'Continue location',dynamic:'Return location',last_heal:'Last healing point',escape:'Escape location'};
  change('Maps',(labels[row.slot]||row.slot)+' — '+row.source_name+' ('+row.source_map.join('/')+') → '+row.target_name+' ('+row.target_map.join('/')+'), coordinates '+row.coordinates.join('/')+'.');
 });
 if(r.location?.player)change('Player sprite','On-foot sprite '+r.location.player.source_graphics_id+' → '+r.location.player.target_graphics_id+'.');
 if(r.location?.map_view)change('Map display','Cleared '+r.location.map_view.cleared_bytes+' bytes of old tile-cache data so the map and NPCs can reload.');
 if(r.location?.overworld_state)change('Map objects','Rebuilt the saved player position and cleared old NPC records for the new map.');
 (r.location?.destination_position_adjustments||[]).forEach(row=>review.push('The '+row.slot+' location had to be adjusted to fit the new map. See the detailed report.'));
 if(r.location?.player_position_adjustment)review.push('Your current position was adjusted to a valid tile in the new map. Check it in game.');
 (r.location?.warp_fallbacks||[]).forEach(row=>review.push('The '+row.slot+' warp could not be matched. The converted map coordinates are used instead.'));
 (r.unmapped_set_flags||[]).forEach(flag=>skip('Story flags','Flag '+flag+' — '+(r.state_mapping_notes?.[flag]||'no safe match found in the new version.')));
 Object.entries(r.unmapped_nonzero_variables||{}).forEach(([id,value])=>skip('Progress counters','Counter '+id+' (value '+value+') — '+(r.state_mapping_notes?.[id]||'no safe match found in the new version.')));
 Object.entries(r.retired_set_flags||{}).forEach(([id])=>skip('Retired flags','Flag '+id+' — its checked old use no longer has a matching use in the new game.'));
 Object.entries(r.retired_nonzero_variables||{}).forEach(([id,row])=>skip('Retired counters','Counter '+id+' (value '+row.source_value+') — no matching new counter.'));
 Object.entries(r.accepted_omitted_flags||{}).forEach(([id])=>skip('Omitted flags','Flag '+id+' — left out because its purpose could not be established.'));
 if(Object.keys(r.partially_mapped_flags||{}).length)review.push('Kanto badge bits were carried over, but they do not prove separate Hoenn badge ownership.');
 if(Object.keys(r.partially_mapped_variables||{}).length)review.push('Some progress counters were shared across regions in the old releases. Only the checked matching use was carried over.');
 if(Object.keys(r.inferred_set_flags||{}).length)review.push(Object.keys(r.inferred_set_flags).length+' active story flags use inferred matches and still need playtesting.');
 review.push('Some story paths, trainer flags, movement states, mail and expanded save fields still need testing.');
 review.push('Move IDs are kept. Every move\'s behaviour has not been checked.');
 r.changes=changed;r.already_correct=kept;r.skipped=skipped;
 r.change_log_counts={changed:changed.length,kept:kept.length,skipped:skipped.length};
 return {changed,kept,skipped,review:[...new Set(review)]};
}
export function summaryLog(r,log){
 const counts={};for(const row of log.changed)counts[row.category]=(counts[row.category]||0)+1;
 const lines=['Format: English '+(r.source_version==='unknown'?'1.0 / 1.5 (unspecified)':r.source_version)+' → 3.0.4 reference format','Changes: '+log.changed.length,'Kept as-is: '+log.kept.length,'Skipped: '+log.skipped.length,'','Pokémon carried over: '+r.pokemon_transferred,'Bag item stacks: '+r.inventory_slots,'Trainer and Pokémon OT details: '+(r.identity_preservation?.verified?'checked':'see detailed report'),''];
 for(const [category,n] of Object.entries(counts))lines.push(category+': '+n);
 if(log.skipped.length)lines.push('','Skipped changes:',...log.skipped.map(row=>row.text));
 lines.push('','Things to check:',...log.review.map(text=>'- '+text));
 lines.push('','The downloadable change report lists every change and every value kept.');
 return lines.join('\n');
}
export function fullLog(r,log){
 const lines=['TRE Save Converter — change report','1.0 / 1.5 to 3.0.4/3.0.5',summaryLog(r,log),''];
 for(const [title,rows] of [['CHANGED',log.changed],['KEPT AS-IS',log.kept],['SKIPPED',log.skipped]]){
  lines.push(title);if(!rows.length)lines.push('- None.');
  const groups={};for(const row of rows)(groups[row.category]??=[]).push(row.text);
  for(const [category,texts] of Object.entries(groups))lines.push('',category,...texts.map(text=>'- '+text));
  lines.push('');
 }
 lines.push('Save checks','- Source SHA-256: '+r.source_save_sha256,'- Converted SHA-256: '+r.output_sha256);
 return lines.join('\n');
}
