"""Checksum-pinned species/form mappings derived from the native ROM tables.

This supplements the v3 name matcher; never resolve an unknown species by
copying its numeric ID or automatically replacing a removed form with its parent.
"""
import hashlib
import json
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parent
REVISION = 'v3-species-form-audit-r2'
VERSION = '2026-12-21-v3-species-form-audit-r2'
NOTE = (
    'Species/form audit: Aerodactyl-P (1304 → 1657), 262 additional previously '
    'unmapped species/form IDs and 10 corrected mappings. Original/target native '
    'form lists, types, stats, names, and palette comparisons were used. '
    '16 unresolved IDs still stop conversion rather than substitute a different form. '
    'The final Unown (1124 → 1050) is an exact icon match; duplicate Kabutops-P (1307 → 141) adopts ordinary Kabutops gender rules. '
    'Check the conversion report for ability or mechanical changes in the newer game.'
)
def sha(data):
    return hashlib.sha256(data).hexdigest()

def audit_candidates(er, sr, candidates):
    data = json.loads((ROOT/'species_form_mappings.json').read_text())
    old = er[0x598560:0x598560+1395*11] + er[0x5ad228:0x5ad228+1395*36] + er[0x5aa0cc:0x5aa0cc+1394*2]
    new = sr[0x96cc18:0x96cc18+1698*168]
    if sha(old) != data['source_sha256'] or sha(new) != data['target_sha256']:
        raise ValueError('Species/form audit reference tables do not match; refusing to guess.')
    for old, rule in data['mappings'].items():
        candidates[int(old)] = [rule['to']]
    return candidates

def describe_unmapped(species):
    data = json.loads((ROOT/'species_form_mappings.json').read_text())
    label = data['remaining'].get(str(species))
    if not label:
        return f'Unmapped species {species}.'
    return f'Unmapped species {species} ({label}). No verified matching target form; please report this ID. Your original save is unchanged.'

def annotate_species(report, er, sr):
    """Explain explicit species/form overrides and recover newly split Dex bits.

    A source Dex bit can cover multiple forms. Preserve that original bit via
    the existing Dex migration. Where the target gives a non-egg owned form
    its own Dex entry, carry over only the corresponding source seen/caught bits.
    """
    from ability_state import text_name
    data = json.loads((ROOT/'species_form_mappings.json').read_text())
    for row in report['pokemon_migrations']:
        rule = data['mappings'].get(str(row['source_species']))
        if rule:
            row['species_form_resolution'] = rule['method']
            if rule.get('warning'):
                row['species_form_warning'] = rule['warning']
        row['target_species_name'] = text_name(
            sr[0x96cc18+row['target_species']*168+44:0x96cc18+row['target_species']*168+57])

def migrate_split_dex(report, er, sr, source, target):
    from pokedex_state import SOURCE_SEEN, SOURCE_CAUGHT, TARGET_SEEN, TARGET_CAUGHT
    dex = report['pokedex']
    mapping = {row['source_national']:row['target_national'] for row in dex['entries']}
    added = []
    for row in report['pokemon_migrations']:
        old, new = row['source_species'], row['target_species']
        if row.get('is_egg'):
            continue
        old_nat = struct.unpack_from('<H',er,0x5aa0cc+2*(old-1))[0]
        new_nat = struct.unpack_from('<H',sr,0x96cc18+new*168+60)[0]
        if not (1 <= old_nat <= 955 and 1 <= new_nat <= 1062):
            continue
        if new_nat == mapping.get(old_nat):
            continue
        old_bit = 1 << ((old_nat-1)%8); old_byte = (old_nat-1)//8
        new_bit = 1 << ((new_nat-1)%8); new_byte = (new_nat-1)//8
        changes = {}
        for name, src, dst in [('seen', SOURCE_SEEN, TARGET_SEEN), ('caught', SOURCE_CAUGHT, TARGET_CAUGHT)]:
            if source[src+old_byte]&old_bit and not target[dst+new_byte]&new_bit:
                target[dst+new_byte] |= new_bit
                dex[name] += 1
                changes[name] = True
        if changes:
            added.append({'source_species':old,'target_species':new,'source_national':old_nat,
                          'target_national':new_nat,**changes})
    dex['owned_split_form_entries'] = added


def replace_once(text, old, new):
    assert text.count(old) == 1, f'Unexpected species build marker: {old}'
    return text.replace(old, new, 1)


def patch_engine(old):
    import io, zipfile
    out = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(old)) as zi, zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as zo:
        assert 'species_form_audit.py' not in zi.namelist()
        for entry in zi.infolist():
            data = zi.read(entry)
            if entry.filename == 'species_state.py':
                text = replace_once(data.decode(), '    return result\n', '    from species_form_audit import audit_candidates\n    return audit_candidates(er,sr,result)\n')
                compile(text,entry.filename,'exec');data=text.encode()
            elif entry.filename == 'rocket_save_convert.py':
                text = data.decode()
                text = replace_once(text, " if old not in mapping:raise ValueError(f'Unmapped species {old}.')", " if old not in mapping:\n  from species_form_audit import describe_unmapped\n  raise ValueError(describe_unmapped(old))")
                text = replace_once(text, " ivword=w(plain,mi+4)", " ivword=w(plain,mi+4)\n report['pokemon_migrations'][-1]['is_egg']=bool(ivword&(1<<30))")
                marker="  report['pokedex']=migrate_pokedex(er,sr,e1,s1)"
                text=replace_once(text,marker,marker+"\n  from species_form_audit import migrate_split_dex\n  migrate_split_dex(report,er,sr,e1,s1)")
                marker=" report['abilities_preserved']=sum(x['preserved']for x in report['ability_migrations'])"
                text=replace_once(text,marker," from species_form_audit import annotate_species\n annotate_species(report,er,sr)\n"+marker)
                compile(text,entry.filename,'exec');data=text.encode()
            elif entry.filename == 'web_bridge.py':
                text=replace_once(data.decode(),'v3-caught-location-audit',REVISION)
                compile(text,entry.filename,'exec');data=text.encode()
            zo.writestr(entry,data)
        for name in ('species_form_audit.py','species_form_mappings.json'):
            entry=zipfile.ZipInfo(name,(2026,12,21,0,0,0));entry.compress_type=zipfile.ZIP_DEFLATED
            zo.writestr(entry,(ROOT/name).read_bytes())
    return out.getvalue()


def test_engine(engine_zip):
    import subprocess, sys, tempfile, zipfile
    with tempfile.TemporaryDirectory(prefix='tre-species-test-') as tmp:
        with zipfile.ZipFile(engine_zip) as z:
            z.extractall(tmp)
        code = r'''
from pathlib import Path
import json,struct
from species_state import species_mapping
from species_form_audit import migrate_split_dex
from rocket_save_convert import convert_mon
from rocket_save_preflight import ORDER,pokemon
from ability_state import encrypt,decrypt
from pokedex_state import SOURCE_SEEN,SOURCE_CAUGHT,TARGET_SEEN,TARGET_CAUGHT
er=Path('english.reference').read_bytes();sr=Path('spanish.reference').read_bytes()
mapping=species_mapping(er,sr);data=json.loads(Path('species_form_mappings.json').read_text())
assert len(mapping)==1379 and set(range(1,1395))-set(mapping)=={int(i) for i in data['remaining']}
assert mapping[1304]==1657 and mapping[911]==1561 and mapping[950]==1600
assert mapping[1306]==1660 and mapping[913]==1563 and mapping[919]==1569
assert mapping[1124]==1050 and mapping[1307]==141 and 1083 not in mapping
for old in data['remaining']:
    old=int(old); record=bytearray(80); plain=bytearray(48)
    struct.pack_into('<H',plain,0,old)
    try:
        convert_mon(encrypt(record,plain),mapping,{},er,sr)
    except ValueError as exc:
        assert f'Unmapped species {old}' in str(exc)
    else:raise AssertionError(f'Unknown form {old} was silently substituted')
for pid,order in enumerate(ORDER):
    g,a,e,m=(order.index(x)*12 for x in 'GAEM')
    for old,new in mapping.items():
        if not old:continue
        record=bytearray(80);struct.pack_into('<II',record,0,pid,0x12345678)
        plain=bytearray(48);struct.pack_into('<H',plain,g,old)
        plain[g+4:g+7]=(125000).to_bytes(3,'little')
        plain[g+8]=70;plain[m+1]=213;plain[m+2]=50
        struct.pack_into('<I',plain,m+4,0x12345678)
        struct.pack_into('<I',plain,m+8,(pid%3)<<24)
        report={'pokemon_migrations':[],'ability_migrations':[],'pokemon_metadata_migrations':[],'_met_sections':{213:318},'_met_ambiguous':{},'caught_location_audit':{},'pokemon_transferred':0,'species_remaps':{}}
        dest=convert_mon(encrypt(record,plain),mapping,report,er,sr)
        info=pokemon(dest);assert info['species_id']==new and info['checksum_valid']
        assert decrypt(dest)[g+4:g+7]==plain[g+4:g+7]
        assert decrypt(dest)[m+4:m+8]==plain[m+4:m+8]
        assert report['pokemon_transferred']==1
        if old==1304:assert report['ability_migrations'][0]['preserved']
# Target 1033 is the permanent Aerodactyl-P entry, separate from 142.
src=bytearray(0x4000);dst=bytearray(0x4000)
for off in [SOURCE_SEEN,SOURCE_CAUGHT]:src[off+141//8]|=1<<(141%8)
row={'source_species':1304,'target_species':1657,'is_egg':False}
r={'pokemon_migrations':[row,row], 'pokedex':{'seen':1,'caught':1,'entries':[{'source_national':142,'target_national':142}]}}
migrate_split_dex(r,er,sr,src,dst)
for off in [TARGET_SEEN,TARGET_CAUGHT]:assert dst[off+1032//8] & (1<<(1032%8))
assert len(r['pokedex']['owned_split_form_entries'])==1
assert r['pokedex']['seen']==r['pokedex']['caught']==2
print('PASS: 1378 species x 24 encrypted record orders; Aerodactyl-P ability and split Dex entry; unresolved IDs rejected')
'''
        subprocess.run([sys.executable,'-c',code],cwd=tmp,check=True)


def apply_species_form_fix(out):
    import base64,gzip,re
    out=Path(out);ep=out/'save-converter/engine.zip'
    old=ep.read_bytes();new=patch_engine(old)
    ep.write_bytes(new);test_engine(ep)
    old_hash,new_hash=sha(old),sha(new)
    manifest=out/'save-converter/manifest.json';data=json.loads(manifest.read_text())
    assert data['engine_sha256']==old_hash
    data.update(engine_sha256=new_hash,engine_revision=REVISION,version=VERSION)
    manifest.write_text(json.dumps(data,indent=2)+'\n')
    worker=out/'save-converter/worker.mjs'
    worker.write_text(replace_once(worker.read_text(),'2026-12-21-v3-caught-location-audit',VERSION))
    app=out/'save-converter/app.mjs'
    app.write_text(replace_once(app.read_text(),'report.mjs?v=v3-caught-location-audit','report.mjs?v='+REVISION))
    old_line=" (r.pokedex?.omitted_seen_only||[]).forEach(entry=>skip('Pokédex','Old seen-only entry '+entry.source_national+' — '+entry.reason));"
    new_line=" (r.pokedex?.owned_split_form_entries||[]).forEach(entry=>change('Pokédex','Owned form '+entry.target_species+' — transferred the old Pokédex status to its new separate entry '+entry.target_national+'.'));\n"+old_line
    report=out/'save-converter/report.mjs'
    species_marker="  const nick=readableName(mon.nickname),label=mon.location+': '+(nick&&nick!==species?nick+' ('+species+')':species);"
    species_review=species_marker+"\n  if(mon.species_form_warning)review.push(label+' — '+mon.species_form_warning);"
    report.write_text(replace_once(replace_once(report.read_text(),old_line,new_line),species_marker,species_review))
    offline=out/'downloads/TRE_Save_Converter_v3.html';page=offline.read_text()
    page=replace_once(replace_once(page,old_line,new_line),species_marker,species_review)
    match=re.search(r'"engine":"([A-Za-z0-9+/=]+)"',page)
    assert match and gzip.decompress(base64.b64decode(match[1]))==old
    page=page[:match.start(1)]+base64.b64encode(gzip.compress(new,compresslevel=9,mtime=0)).decode()+page[match.end(1):]
    page=replace_once(page,old_hash,new_hash)
    match=re.search(r'const NOTE_TEXT=("(?:\\.|[^"\\])*");',page);assert match
    page=page[:match.start(1)]+json.dumps(json.loads(match[1])+'\n\n'+NOTE+'\n')+page[match.end(1):]
    offline.write_text(page)
    notes=out/'downloads/TRE_Save_Converter_v3_Patch_Notes.txt'
    notes.write_text(notes.read_text()+'\n\n'+NOTE+'\n')
    assert gzip.decompress(base64.b64decode(re.search(r'"engine":"([A-Za-z0-9+/=]+)"',page)[1]))==ep.read_bytes()
    print('PASS: species audit and offline/online engine parity')
