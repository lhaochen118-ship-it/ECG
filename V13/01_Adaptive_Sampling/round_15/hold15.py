from value15 import *
if __name__=='__main__':
    config=json.loads((D/'config.json').read_text())
    run('hold',config['arms'],'paired.csv.gz')
