import {buildChangeLog,summaryLog,fullLog} from './report.mjs?v=v3-restored';
const $=id=>document.getElementById(id);
const downloadIds=['download','changes-download','report-download'];
let selected=null,busy=false,worker=null,urls=[],timeout=null;
function message(text,error=false){$('status').textContent=text;$('status').classList.toggle('error',error);}
function clearResult(){for(const u of urls)URL.revokeObjectURL(u);urls=[];$('result').hidden=true;for(const id of downloadIds){$(id).removeAttribute('href');$(id).removeAttribute('download');}$('change-summary').textContent='';}
function controls(){
 $('convert').disabled=busy||!selected||!$('ack').checked;
 $('save-file').disabled=busy;$('source-version').disabled=busy;$('ack').disabled=busy;
 $('convert').firstElementChild.textContent=busy?'Converting…':'Convert save';
}
function choose(file){
 if(busy)return;
 clearResult();selected=null;
 if(!file){$('file-name').textContent='Choose a save file';$('file-detail').textContent='or drop it here · .sav or supported .svs';message('Choose a file to begin.');controls();return;}
 $('file-name').textContent=file.name;$('file-detail').textContent=`${(file.size/1024).toFixed(1)} KiB · selected on your device`;
 if(!/\.(sav|svs)$/i.test(file.name))message('Choose an exported .sav battery save or supported .svs save state, not a ROM.',true);
 else if(/\.sav$/i.test(file.name)&&![131072,131088].includes(file.size))message('Unsupported file size. Export a 128 KiB battery save from your emulator.',true);
 else if(/\.svs$/i.test(file.name)&&(file.size<18||file.size>8*1024*1024))message('Unsupported .svs size. Export an in-game .sav instead.',true);
 else{selected=file;message(/\.svs$/i.test(file.name)?'Save state selected. Only its last in-game battery save will be converted. Confirm the notice, then convert.':'File selected. Confirm the notice, then convert.');}
 controls();
}
$('save-file').addEventListener('change',e=>choose(e.target.files[0]));
$('ack').addEventListener('change',controls);
$('source-version').addEventListener('change',()=>{if(!busy&&selected){clearResult();message('Source version selected. Confirm the notice, then convert.');controls();}});
for(const type of ['dragenter','dragover'])$('drop').addEventListener(type,e=>{e.preventDefault();if(!busy)$('drop').classList.add('drag');});
for(const type of ['dragleave','drop'])$('drop').addEventListener(type,e=>{e.preventDefault();$('drop').classList.remove('drag');});
$('drop').addEventListener('drop',e=>{
 if(busy)return;
 $('save-file').value='';
 if(e.dataTransfer.files.length!==1){choose(null);message('Choose one save at a time.',true);return;}
 choose(e.dataTransfer.files[0]);
});
function link(id,blob,name){const url=URL.createObjectURL(blob);urls.push(url);$(id).href=url;$(id).download=name;}
function showResult({save,report},name){
 const stem=name.replace(/\.(sav|svs)$/i,'');
 const log=buildChangeLog(report);
 link('download',new Blob([save],{type:'application/octet-stream'}),`${stem}_converted.sav`);
 link('changes-download',new Blob([fullLog(report,log)],{type:'text/plain;charset=utf-8'}),`${stem}_changes.txt`);
 link('report-download',new Blob([JSON.stringify(report,null,2)],{type:'application/json'}),`${stem}_conversion-report.json`);
 $('summary').textContent=`${report.identity_preservation?.verified ? 'Trainer identity and Pokémon OT details verified against your save. ' : ''}${report.pokemon_transferred} Pokémon converted · ${report.inventory_slots} occupied item slots transferred. Your original is unchanged.`;
 const warnings=[];
 if(report.input?.kind==='svs')warnings.push('Recovered the last checksummed in-game battery save from your .svs. Unsaved gameplay was not migrated.');
 const fallbacks=report.ability_policy_fallbacks||[];
 if(fallbacks.length)warnings.push(`${fallbacks.length} Nidoking X ability fallback${fallbacks.length===1?'':'s'}: Adaptability → Sharpness.`);
 if(report.ability_changes_require_review)warnings.push(`${report.ability_changes_require_review} other unavailable abilities changed with the target game. Review the report.`);
 const dex=report.pokedex?.omitted_seen_only||[];
 if(dex.length)warnings.push(`${dex.length} old seen-only boss form${dex.length===1?' has':'s have'} no target Pokédex entry and could not be carried over. See the report.`);
 const omitted=Object.keys(report.accepted_omitted_flags||{}).length;
 if(omitted)warnings.push(`${omitted} source flags with unknown purpose were omitted; their original values are in the report.`);
 const unknown=(report.unmapped_set_flags?.length||0)+Object.keys(report.unmapped_nonzero_variables||{}).length;
 if(unknown)warnings.push(`${unknown} active story flags or variables could not be mapped. Review the report before using this copy.`);
 const inferred=Object.keys(report.inferred_set_flags||{}).length;
 if(inferred)warnings.push(`${inferred} active story flags use inferred mappings.`);
 const location=report.location||{};
 if(location.player_position_adjustment)warnings.push('Your current tile was moved to a valid target-map entrance. Check your location before continuing.');
 const positionAdjustments=location.destination_position_adjustments||[];
 if(positionAdjustments.some(x=>x.slot!=='current'))warnings.push('One or more remembered locations were adjusted for the target maps. Review the conversion report.');
 const warpFallbacks=location.warp_fallbacks||[];
 if(warpFallbacks.length)warnings.push(`${warpFallbacks.length} saved warp${warpFallbacks.length===1?'':'s'} used translated coordinates because no unique target warp was found. Review the report.`);
 warnings.push('The saved map display was refreshed for this version. Temporary local tile changes may reset as on map re-entry. Please report any remaining display issues.');
 warnings.push('Story/trainer mappings and PC mail remain unverified. A successful conversion is not a full campaign compatibility guarantee.');
 warnings.push('The exact v3.1.0 ROM has not been directly tested.');
 $('warnings').replaceChildren();const title=document.createElement('strong');title.textContent='Review before you play';$('warnings').append(title);const ul=document.createElement('ul');for(const w of warnings){const li=document.createElement('li');li.textContent=w;ul.append(li);}$('warnings').append(ul);
 $('change-summary').textContent=summaryLog(report,log);
 $('result').hidden=false;message('Conversion finished. Download your new save and keep the reports.');$('download').focus();
}
function stopTimer(){if(timeout!==null)clearTimeout(timeout);timeout=null;}
function fail(error){
 stopTimer();busy=false;worker?.terminate();worker=null;clearResult();controls();
 let text=String(error?.message||error);
 if(text.includes('No complete checksum-valid save generation'))text='This file does not contain a complete, valid save. Try exporting a fresh .sav from your emulator.';
 if(text.includes('Attached mail'))text='A Pokémon is holding mail. Remove the mail in your original game, then export the save again.';
 message(text||'The save could not be converted. No output save was made.',true);
}
$('convert').addEventListener('click',async()=>{
 if(busy||!selected||!$('ack').checked)return;
 const input=selected,sourceVersion=$('source-version').value;busy=true;clearResult();controls();message('Preparing your save…');
 try{
  const bytes=await input.arrayBuffer(),data=new Uint8Array(bytes);
  const state=/\.svs$/i.test(input.name),gzip=data[0]===0x1f&&data[1]===0x8b;
  if(state&&!gzip)throw Error('This .svs format is unsupported. Export an in-game .sav instead.');
  if(!state&&gzip)throw Error('This looks like a save state. Use the .svs extension or export an in-game .sav.');
  if(!worker)worker=new Worker('./worker.mjs?v=v3-restored',{type:'module'});
  timeout=setTimeout(()=>fail('The converter did not finish. Please retry in a current browser.'),120000);
  worker.onmessage=({data})=>{
   if(data.type==='status'){message(data.message);return;}
   if(data.type==='error'){fail(data.message);return;}
   if(data.type==='done'){stopTimer();try{showResult(data,input.name);busy=false;controls();}catch(error){fail(error);}return;}
   fail('Unexpected converter response. Please retry.');
  };
  worker.onerror=()=>fail('The converter could not start. Reload and try a current Chrome, Firefox or Safari browser.');
  worker.onmessageerror=()=>fail('The converter could not return its results. Please retry.');
  worker.postMessage({bytes,acknowledged:true,sourceVersion},[bytes]);
 }catch(e){fail(e);}
});
window.addEventListener('beforeunload',()=>{stopTimer();worker?.terminate();for(const u of urls)URL.revokeObjectURL(u);});
