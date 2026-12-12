import { loadPyodide } from './runtime/pyodide.mjs';
let runtime;
export async function initialise(indexURL, bundle, expectedHash) {
  const digest = [...new Uint8Array(await crypto.subtle.digest('SHA-256', bundle))].map(x=>x.toString(16).padStart(2,'0')).join('');
  if (digest !== expectedHash) throw new Error('Conversion data failed its integrity check. Reload the page.');
  runtime = await loadPyodide({indexURL, stdout:()=>{}, stderr:()=>{}});
  runtime.unpackArchive(bundle, 'zip', {extractDir:'/converter'});
  runtime.runPython("import sys\nsys.path.insert(0, '/converter')\nfrom web_bridge import convert_upload");
}
export async function convertBytes(data, acknowledged, sourceVersion="unknown") {
  if (!runtime) throw new Error('Converter has not loaded.');
  if (!acknowledged) throw new Error('Acknowledge the experimental conversion notice first.');
  runtime.globals.set('upload_data', data);
  runtime.globals.set('source_version', sourceVersion);
  try {
    runtime.runPython("converted, conversion_report = convert_upload(bytes(upload_data.to_py()), True, source_version)\nfrom pathlib import Path\nPath('/converted.sav').write_bytes(converted)\nPath('/report.json').write_text(conversion_report)\ndel converted, conversion_report");
    const save = runtime.FS.readFile('/converted.sav');
    const report = JSON.parse(runtime.FS.readFile('/report.json',{encoding:'utf8'}));
    return {save, report};
  } catch(e) {
    const message = String(e.message || e);
    const lines = message.split('\n').filter(x=>x.trim());
    throw new Error(lines.at(-1)?.replace(/^(ValueError|OSError|error):\s*/, '') || 'The save could not be converted.');
  } finally {
    runtime.globals.delete('upload_data');
    runtime.globals.delete('source_version');
    for (const f of ['/converted.sav','/report.json']) { try { runtime.FS.unlink(f); } catch {} }
    runtime.runPython('import gc\ngc.collect()');
  }
}
