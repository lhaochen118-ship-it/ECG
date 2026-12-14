import sys, openml, re
openml.config.set_root_cache_directory('/home/user/rv1_data/openml_cache')
did=int(sys.argv[1]); pat=re.compile(sys.argv[2], re.I)
d=openml.datasets.get_dataset(did, download_data=False, download_qualities=False, download_features_meta_data=False)
desc=(d.description or '')
for m in pat.finditer(desc):
    s=max(0,m.start()-80); print(f'[{did}]', desc[s:m.end()+120].replace('\n',' '))
    break
print(f'[{did}] lic={d.licence!r} cite={ (d.citation or "")[:80]!r} url={d.original_data_url}')
