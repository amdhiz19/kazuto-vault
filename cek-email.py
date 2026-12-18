#!/usr/bin/env python3
"""Cek email baru dari kredensial Kazuto Vault. Argumen: bot_telegram|pribadi"""
import imaplib,email,json,os,sys
from email.header import decode_header
tujuan=sys.argv[1]
base=os.path.expanduser('~/workspace/kazuto-vault')
creds=json.load(open(f'{base}/kredensial.json'))
seen_path=f'{base}/seen-{tujuan}.json'
seen=set(json.load(open(seen_path))) if os.path.exists(seen_path) else set()
def dec(v):
    return ''.join(p.decode(c or 'utf-8','ignore') if isinstance(p,bytes) else p for p,c in decode_header(v or ''))
out=[]
for d in creds:
    if 'IMAP' not in d.get('layanan','') or d.get('tujuan')!=tujuan: continue
    M=imaplib.IMAP4_SSL(d.get('url') or 'mail.baritoutarakab.go.id',993)
    M.login(d['username'],d['password']); M.select('INBOX',readonly=True)
    typ,data=M.search(None,'ALL'); ids=data[0].split()[-30:]
    for i in ids:
        typ,dd=M.fetch(i,'(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT DATE MESSAGE-ID)])')
        m=email.message_from_bytes(dd[0][1]); key=m.get('Message-ID') or f"{m.get('From')}|{m.get('Subject')}|{m.get('Date')}"
        if key in seen: continue
        seen.add(key); out.append({'akun':d['username'],'dari':dec(m.get('From')),'subjek':dec(m.get('Subject')),'tanggal':m.get('Date','')})
    M.logout()
json.dump(sorted(seen),open(seen_path,'w'))
print(json.dumps(out[-5:],ensure_ascii=False))
