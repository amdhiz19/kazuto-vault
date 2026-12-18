#!/usr/bin/env python3
import base64,json,os,subprocess,sys
ct=sys.argv[1]
raw=base64.b64decode(ct)
p=subprocess.run(['openssl','pkeyutl','-decrypt','-inkey',os.path.expanduser('~/workspace/kazuto-vault/private.pem'),'-pkeyopt','rsa_padding_mode:oaep','-pkeyopt','rsa_oaep_md:sha256'],input=raw,capture_output=True)
if p.returncode: print('gagal'); sys.exit(1)
d=json.loads(p.stdout)
path=os.path.expanduser('~/workspace/kazuto-vault/kredensial.json')
allc=json.load(open(path)) if os.path.exists(path) else []
allc=[x for x in allc if not(x.get('layanan')==d.get('layanan') and x.get('username')==d.get('username'))]
allc.append(d); json.dump(allc,open(path,'w')); os.chmod(path,0o600)
print(d.get('layanan'),d.get('username'),d.get('tujuan'))
