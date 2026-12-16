"""Offline integrity and shape check. Does not score, tune or display outcomes."""
import collections,csv,gzip,hashlib,json
from pathlib import Path

def check(root):
    root=Path(root)
    files=json.loads((root/'manifest.json').read_text(encoding='utf-8'))['files']
    for r in files:
        f=root/r['location'];b=f.read_bytes();data=gzip.decompress(b)
        sha=hashlib.sha256
        blob=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
        if (sha(b).hexdigest(),sha(data).hexdigest(),blob)!=(r['gzip_sha256'],r['uncompressed_sha256'],r['upstream_git_blob']):
            raise ValueError('Unexpected data identity in '+str(f))
        s=[line for line in data.decode('utf-8-sig').splitlines() if line.strip() and not line.startswith('#')]
        name=r['family']
        if name in ('sml2010','ccpp','yacht','auto_mpg'):
            widths=collections.Counter(len(v.split()[:8]) if name=='auto_mpg' else len(v.split()) for v in s)
        else:
            d={'facebook_metrics':';','gapminder':'\t'}.get(name,',')
            widths=collections.Counter(len(v) for v in list(csv.reader(s,delimiter=d))[1:])
        if widths!={r['fields']:r['rows']}:raise ValueError('Shape mismatch '+str(f))
        print('PASS',r['location'],r['rows'],r['fields'])
    if len(files)!=14 or len({r['family'] for r in files})!=13:raise ValueError('Invalid manifest')
    print('13 families, 14 source files,',sum(f['rows'] for f in files),'records. Eligibility review pending.')
if __name__=='__main__':check(Path(__file__).resolve().parent)
