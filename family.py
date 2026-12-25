import json,re,urllib.parse as p,urllib.request as u
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
root=Path(__file__).resolve().parent
def load(name):
 return json.loads((root/name).read_bytes())
titles=load('titles.json')
deny=re.compile(r'伦理|倫理|理论片|成人|三级|三級|写真|福利|里番|情色|色情|肉番|无码|性欲|性爱|性侵|淫|裸露|18禁|18岁以上|限制级|R18|18[+]|AV女优|adult|porn|hentai|🔞',re.I)
genre=re.compile('动画|动漫|国创|儿童|卡通|喜剧|剧情|科幻|家庭|奇幻|动作|冒险|纪录|国产剧|大陆剧|香港剧|港剧|台剧|日剧|韩剧|欧美剧|美剧|连续剧|综艺|电影|电视剧|悬疑|古装|武侠|爱情|历史|战争|励志|教育|音乐|传记|运动|日漫|美漫')
def clean(x):
 name=x.get('vod_name','')
 year=str(x.get('vod_year','')).strip()
 cat=x.get('type_name','')
 if name not in titles or year not in titles[name] or not genre.search(cat):return
 if deny.search(re.sub(r'[\W_]+','',str(x))) or deny.search(str(x)):return
 if not str(x.get('vod_id','')).isdigit() or not str(x.get('type_id','')).isdigit():return
 for group in x.get('vod_play_url','').split('$$$'):
  episodes=[]
  for ep in group.split('#'):
   label,_,link=ep.partition('$')
   if re.fullmatch(r'https://[a-zA-Z0-9.-]+/[^#\s$]*\.m3u8(?:\?[^#\s$]*)?',link):
    episodes.append(str(len(episodes)+1)+'$'+link)
  if episodes:
   return dict(vod_id=x['vod_id'],vod_name=name,vod_year=year,type_name=genre.search(cat).group(),type_id=x.get('type_id',0),vod_pic='',vod_content='',vod_remarks='',vod_play_from='m3u8',vod_play_url='#'.join(episodes))

def query(url,q,loader=None):
 ids=q.get('ids','')
 wd=q.get('wd','').strip()
 if ids:
  if not re.fullmatch(r'\d{1,12}(,\d{1,12}){0,19}',ids):return []
  args=dict(ac='detail',ids=ids)
 else:
  if not wd or not any(wd.lower() in n.lower() for n in titles):return []
  args=dict(ac='detail',wd=wd)
  if int(q.get('pg','1'))>1:args['pg']=min(100,int(q['pg']))
 link=url+'?'+p.urlencode(args)
 if loader:
  data=loader(link)
 else:
  with u.urlopen(link,timeout=8) as r:
   data=json.loads(r.read(4000000))
 rows=[]
 for x in data['list']:
  item=clean(x)
  if item and (str(item['vod_id']) in ids.split(',') if ids else wd.lower() in item['vod_name'].lower()):rows.append(item)
 return rows
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*args):pass
 def do_GET(self):
  uri=p.urlsplit(self.path)
  key=uri.path.strip('/')
  if key not in sources:
   self.send_error(404)
   return
  q=dict(p.parse_qsl(uri.query))
  try:
   items=query(sources[key],q)
   body=json.dumps({'code':1,'page':1,'pagecount':1,'limit':len(items),'total':len(items),'class':[],'list':items},ensure_ascii=False).encode()
  except Exception:
   self.send_error(502)
   return
  self.send_response(200)
  self.send_header('Content-Type','application/json; charset=utf-8')
  self.send_header('Content-Length',str(len(body)))
  self.end_headers()
  self.wfile.write(body)
if __name__=='__main__':
 sources=load('sources.json')
 with ThreadingHTTPServer(('127.0.0.1',18765),Handler) as server:
  print('MoonTV 127.0.0.1:18765   Ctrl+C 停止')
  try:server.serve_forever()
  except KeyboardInterrupt:pass
