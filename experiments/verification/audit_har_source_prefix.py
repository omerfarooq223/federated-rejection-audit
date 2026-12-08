"""Compare complete payloads in a truncated OFFICIAL ZIP with the complete mirror.

Never treats a truncated archive as a complete dataset. Deflate EOF and data
CRC/length are required separately for every recoverable member.
"""
import argparse,hashlib,io,json,struct,zipfile,zlib
import numpy as np
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();assert not a.out.exists()
source=Path('data/uci_har/source_retry_v4.zip.partial');raw=source.read_bytes();mirror=zipfile.ZipFile('data/uci_har/course_mirror.zip')
# Outer official ZIP: names6304 bytes, then a stored inner ZIP. Derive offsets.
offset=0;inner=None
while offset+30<=len(raw):
    fields=struct.unpack('<IHHHHHIIIHH',raw[offset:offset+30]);sig,ver,flags,method,tm,dt,crc,cs,us,nl,el=fields;assert sig==0x04034b50
    name=raw[offset+30:offset+30+nl].decode();start=offset+30+nl+el
    if name=='UCI HAR Dataset.zip':assert method==0;inner=raw[start:];break
    offset=start+cs
assert inner is not None;offset=0;rows=[];differences=[];incomplete=None;recovered=bytearray()
while offset+30<=len(inner):
    fields=struct.unpack('<IHHHHHIIIHH',inner[offset:offset+30]);sig,ver,flags,method,tm,dt,crc,cs,us,nl,el=fields
    if sig!=0x04034b50:break
    name=inner[offset+30:offset+30+nl].decode();start=offset+30+nl+el;digest=hashlib.sha256();actual_crc=0;length=0;recovered=bytearray()
    if method==0:
        if flags&8:raise ValueError('Unknown-length stored member')
        if start+cs>len(inner):incomplete=name;break
        data=inner[start:start+cs];digest.update(data);recovered.extend(data);actual_crc=zlib.crc32(data);length=len(data);end=start+cs
    elif method==8:
        inflater=zlib.decompressobj(-15);pos=start
        while pos<len(inner) and not inflater.eof:
            block=inner[pos:pos+65536];data=inflater.decompress(block);pos+=len(block)-len(inflater.unused_data)
            digest.update(data);recovered.extend(data);actual_crc=zlib.crc32(data,actual_crc);length+=len(data)
        if not inflater.eof:incomplete=name;break
        end=pos
    else:raise ValueError(method)
    if flags&8:
        if inner[end:end+4]==b'PK\x07\x08':end+=4
        if end+12>len(inner):incomplete=name;break
        crc,cs,us=struct.unpack('<III',inner[end:end+12]);end+=12
    assert actual_crc==crc and length==us
    if name in mirror.namelist():
        theirs=mirror.read(name);exact=digest.hexdigest()==hashlib.sha256(theirs).hexdigest();numeric=None
        is_numeric=('Inertial Signals/' in name and name.endswith('.txt')) or '/subject_' in name or '/y_' in name
        if not exact and is_numeric:
            numeric=bool(np.array_equal(np.loadtxt(io.BytesIO(recovered)),np.loadtxt(io.BytesIO(theirs))))
        if not exact:differences.append(dict(name=name,official_sha256=digest.hexdigest(),mirror_sha256=hashlib.sha256(theirs).hexdigest(),numeric_arrays_exact=numeric))
        if name.endswith('README.txt'):
            dest=Path('data/uci_har/README.official_prefix.txt');assert not dest.exists();dest.write_bytes(recovered)
        rows.append(dict(name=name,sha256=digest.hexdigest(),bytes=length,official_crc_valid=True,mirror_bytes_exact=exact,numeric_arrays_exact=numeric))
    offset=end
required=[n for n in mirror.namelist() if ('Inertial Signals/' in n and n.endswith('.txt')) or '/subject_' in n or '/y_' in n]
matched={r['name'] for r in rows if r['mirror_bytes_exact'] or r['numeric_arrays_exact'] is True};missing=sorted(set(required)-matched)
r=dict(status='all_training_payloads_primary_verified' if not missing else 'partial_primary_payload_verification',official_archive_complete=False,official_prefix_sha256=hashlib.sha256(raw).hexdigest(),mirror_sha256=hashlib.sha256(Path('data/uci_har/course_mirror.zip').read_bytes()).hexdigest(),complete_members_checked=rows,payload_differences=differences,incomplete_member=incomplete,required_payloads=len(required),unverified_required_payloads=missing,scope='Only recovered complete members are checked. No completed official ZIP or full-container identity claimed.')
a.out.write_text(json.dumps(r,indent=2));print(json.dumps({k:v for k,v in r.items() if k!='complete_members_checked'},indent=2))
