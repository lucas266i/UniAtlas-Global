#!/usr/bin/env python3
"""Conservative Hipo refresh and rotating HTTP link audit, designed for GitHub Pages.
Uses Python standard library. Does not remove, reinterpret or invent institutions.
Run --skip-links for test/import. Run --limit 0 to skip audit.
"""
from pathlib import Path
import argparse,concurrent.futures,datetime,hashlib,ipaddress,json,os,re,socket,unicodedata,urllib.parse,urllib.request,urllib.error
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'dist' if (ROOT/'dist/universities.json').exists() else ROOT
SOURCE='https://raw.githubusercontent.com/Hipo/university-domains-list/master/world_universities_and_domains.json'
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,obj):
 tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')),encoding='utf-8');tmp.replace(p)
def norm(s):return ' '.join(re.findall(r'[a-z0-9]+',''.join(c for c in unicodedata.normalize('NFKD',(s or '').lower()) if not unicodedata.combining(c))))
def hostname(s):
 try:return urllib.parse.urlsplit(s).hostname.lower().removeprefix('www.')
 except:return ''
def valid(s):
 try:
  p=urllib.parse.urlsplit(s)
  return p.scheme in ('http','https') and bool(p.hostname) and '.' in p.hostname and not p.username and not p.password and p.port in (None,80,443)
 except ValueError:return False
def public_url(s):
 if not valid(s):raise ValueError('URL no válida')
 p=urllib.parse.urlsplit(s)
 for info in socket.getaddrinfo(p.hostname,p.port or (443 if p.scheme=='https' else 80),type=socket.SOCK_STREAM):
  if not ipaddress.ip_address(info[4][0]).is_global:raise ValueError('dirección no pública')
 return s
class Redirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):
  return super().redirect_request(req,fp,code,msg,headers,public_url(newurl))
def audit(u):
 try:
  w=public_url(u['u'])
  op=urllib.request.build_opener(Redirect)
  with op.open(urllib.request.Request(w,method='HEAD',headers={'User-Agent':'UniAtlas/2.0 link checker; educational directory'}),timeout=7) as r:status='HTTP '+str(r.status)
 except urllib.error.HTTPError as e: status='HTTP '+str(e.code)+' (no confirma baja)'
 except (Exception,) as e:status='No comprobado / error de conexión'
 return u['id'],{'status':status,'date':datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--fixture');ap.add_argument('--skip-links',action='store_true');ap.add_argument('--limit',type=int,default=120);ap.add_argument('--dry-run',action='store_true');a=ap.parse_args()
 data=load(DATA/'universities.json');countries=load(DATA/'countries.json');status=load(DATA/'update-status.json')
 if a.fixture:remote=load(Path(a.fixture))
 else:
  req=urllib.request.Request(SOURCE,headers={'User-Agent':'UniAtlas/2.0 directory refresh'})
  with urllib.request.urlopen(req,timeout=35) as r:remote=json.load(r)
 if not isinstance(remote,list) or len(remote)<100 and not a.fixture:raise ValueError('Respuesta incompleta de fuente')
 hostkeys={(u['c'],hostname(u['u'])) for u in data};namekeys={(u['c'],norm(n)) for u in data for n in [u['n'],u.get('a',u['n'])]}; existing={};
 for u in data:
  for n in {u['n'],u.get('a',u['n'])}:existing.setdefault((u['c'],norm(n)),[]).append(u)
 ids={u['id'] for u in data};new=0;changed=[]
 for h in remote:
  cc=h.get('alpha_two_code','').upper();n=h.get('name','').strip();url=next((w for w in h.get('web_pages',[]) if valid(w)),None)
  if cc not in countries or not n or not url:continue
  key=(cc,norm(n)); old=existing.get(key,[])
  # update only a unique Hipo-only record with the exact same normalized name.
  if len(old)==1 and old[0].get('s','').startswith('Hipo') and hostname(old[0]['u'])!=hostname(url) and (cc,hostname(url)) not in hostkeys:
   oldurl=old[0]['u'];old[0]['u']=url;changed.append({'id':old[0]['id'],'old':oldurl,'new':url});hostkeys.add((cc,hostname(url)));continue
  if (cc,hostname(url)) in hostkeys or key in namekeys:continue
  uid='HNEW'+hashlib.sha256((cc+'|'+norm(n)+'|'+hostname(url)).encode()).hexdigest()[:14]
  if uid in ids:continue
  u={'id':uid,'n':n,'c':cc,'u':url,'s':'Hipo · actualización'};loc=h.get('state-province')
  if loc:u['loc']=loc
  data.append(u);ids.add(uid);hostkeys.add((cc,hostname(url)));namekeys.add((cc,norm(n)));new+=1
 if not a.skip_links and a.limit>0:
  cursor=int(status.get('cursor',0))%len(data);sample=[data[(cursor+i)%len(data)] for i in range(min(a.limit,len(data)))];links=status.get('links',{})
  with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
   for uid,result in pool.map(audit,sample):links[uid]=result
  status['links']=links;status['cursor']=(cursor+len(sample))%len(data)
 status.update(lastRun=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),newInstitutions=new,changedLinks=len(changed),lastChanges=changed,status='Completado',source='Hipo + auditoría HTTP')
 print('Instituciones:',len(data),'nuevas:',new,'enlaces actualizados:',len(changed),'enlaces auditados:',len(status.get('links',{})))
 if not a.dry_run:
  save(DATA/'universities.json',data);save(DATA/'update-status.json',status)
if __name__=='__main__':main()
