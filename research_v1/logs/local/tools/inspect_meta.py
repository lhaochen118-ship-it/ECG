import sys, openml, re, textwrap
openml.config.set_root_cache_directory('/home/user/rv1_data/openml_cache')
for did in [int(x) for x in sys.argv[1].split(',')]:
    try:
        d = openml.datasets.get_dataset(did, download_data=False, download_qualities=False, download_features_meta_data=True)
    except Exception as e:
        print(did, 'ERR', e); continue
    feats = [f.name + ('*' if f.data_type=='nominal' else '') for f in d.features.values()]
    desc = (d.description or '').replace('\n',' ')
    print(f"== {did} {d.name} v{d.version} lic={d.licence!r} tgt={d.default_target_attribute} ignore={d.ignore_attribute} rowid={d.row_id_attribute} fmt={d.format}")
    print('  feats(%d):'%len(feats), ' '.join(feats[:int(sys.argv[2]) if len(sys.argv)>2 else 30]))
    print('  desc:', desc[:int(sys.argv[3]) if len(sys.argv)>3 else 300])
