import { initialise, convertBytes } from './engine.mjs?v=v3-restored';
let ready;
self.onmessage=async ({data})=>{
  try {
    if (!ready) ready=(async()=>{
      postMessage({type:'status',message:'Loading converter… First use may take a moment.'});
      const [m,b]=await Promise.all([fetch('./manifest.json',{cache:'no-store'}),fetch('./engine.zip',{cache:'no-store'})]);
      if(!m.ok||!b.ok)throw new Error('Could not load converter files. Check your connection and retry.');
      const manifest=await m.json();
      if(manifest.version!=='2026-11-29-v3-restored')throw new Error('The converter update is incomplete. Reload the page.');
      await initialise(new URL('./runtime/',import.meta.url).href,await b.arrayBuffer(),manifest.engine_sha256);
    })();
    await ready;
    postMessage({type:'status',message:'Checking and converting your save…'});
    const result=await convertBytes(new Uint8Array(data.bytes),data.acknowledged,data.sourceVersion);
    postMessage({type:'done',...result},[result.save.buffer]);
  } catch(error) {
    postMessage({type:'error',message:String(error.message||error)});
  }
};
