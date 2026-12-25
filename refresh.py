"""Collect public catalog metadata, verify filtered samples, build a snapshot."""
import concurrent.futures as futures
import hashlib
import http.client
import ipaddress
import json
import os
import re
import socket
import time
import urllib.parse as url

from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

BAD = re.compile(r'成人|倫理|伦理|18禁|三级片|福利|写真|里番|R18|adult|porn|hentai|情色|限制级|无码|性欲|性爱|裸露|淫', re.I)
NORMAL = re.compile('国产剧|电视剧|动漫|动画|综艺|喜剧|科幻|纪录|儿童|卡通|家庭|冒险|奇幻|武侠|历史|电影|动作片|战争片|剧情片')
SAMPLES = ('哪吒','西游记','流浪地球')


def load(path):
    return json.loads(Path(path).read_bytes())


def sample(api, **params):
    rows = read_json(api+'?'+url.urlencode(dict(ac='detail', **params)))['list']
    for row in rows:
        title = str(row.get('vod_name',''))
        key = str(row.get('vod_id',''))
        if not key.isdecimal() or not title or BAD.search(str(row)) or RISK.search(title):
            continue
        if 'wd' in params and params['wd'] not in title:
            continue
        if 'ids' in params and key != params['ids']:
            continue
        yield (title,key,str(row.get('vod_play_url','')))

FEEDS = [
    'Yesbaiwan/OuonnkiTV-Source/main/tv_source/OuonnkiTV/full-noadult.json',
    'shijianus/moontv-source/main/config-films.json',
    'shijianus/moontv-source/main/config-anime.json',
    'rss1126/libretv-sources/main/libretv-sources.json',
    'haojun19980728-prog/libretv-source-list/main/libretv-sources.json',
]
DIST = Path('dist')
API = re.compile(r'https://([a-z0-9-]+\.)+[a-z]{2,}/(?:(?:xinlang)?api\.php/provide/vod|provide/vod/from/jinyingyun/at/json)')
RISK = re.compile(r'xxx|nsfw|18\+|sex|avzy|情色|黑料|黄片|色情|中字无码|两性|深夜|麻豆|杏吧|番号|女优|情色|🔞', re.I)


def fetch(link, method='GET'):
    # Connect to the validated address while retaining TLS host verification.
    for _ in range(4):
        parsed = url.urlsplit(link)
        host = parsed.hostname
        plain = parsed.scheme == 'http' and host == 'caiji.dyttzyapi.com' and parsed.path == '/api.php/provide/vod'
        if ((parsed.scheme != 'https' and not plain) or not host or parsed.username is not None
                or parsed.port not in (None, 443) or '.' not in host):
            raise ValueError('URL')
        ip = socket.gethostbyname(host)
        if not ipaddress.ip_address(ip).is_global:
            raise ValueError('network')
        port = 80 if plain else 443
        conn = (http.client.HTTPConnection if plain else http.client.HTTPSConnection)(host, port, timeout=7)
        conn._create_connection = lambda addr, timeout, *args: socket.create_connection((ip, port), timeout)
        try:
            path = url.urlunsplit(('', '', parsed.path or '/', parsed.query, ''))
            conn.request(method, path, headers={'User-Agent': 'MoonTV-Family/1.0'})
            r = conn.getresponse()
            if r.status in (301, 302, 303, 307, 308):
                link = url.urljoin(link, r.getheader('Location'))
                continue
            if r.status not in (200, 206):
                raise ValueError('HTTP')
            if method == 'HEAD':
                if not r.getheader('Content-Type', '').lower().startswith(('video/', 'application/octet-stream')):
                    raise ValueError('media')
                return '', link
            data = r.read(4000001)
            if len(data) > 4000000:
                raise ValueError('size')
            return data.decode('utf-8-sig'), link
        finally:
            conn.close()
    raise ValueError('redirect')


def read_json(link):
    return json.loads(fetch(link)[0])


def extract(doc):
    if isinstance(doc, dict):
        doc = doc.get('api_site', doc.get('sources', doc.get('sites', doc.get('apiSites', []))))
    if isinstance(doc, dict):
        doc = doc.values()
    for row in doc:
        if not isinstance(row, dict):
            continue
        if str(row.get('type','')) in ('3','4') or row.get('jar'):
            continue
        api = str(row.get('api') or row.get('url') or row.get('apiUrl') or '').strip().rstrip('/')
        api = re.sub('^http://','https://',api)
        if not api.startswith('https://'):
            continue
        label = str(row.get('name', '')) + str(row.get('key','')) + api
        if (API.fullmatch(api) and not BAD.search(label) and not RISK.search(label)
                and not any(row.get(k) for k in ('adult', 'is_adult', 'isAdult', 'nsfw', 'isNSFW', 'is_nsfw'))):
            yield api


REFERENCE = 'https://raw.githubusercontent.com/hafrey1/LunaTV-config/refs/heads/main/jin18.txt'
ALPHABET = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'


def encode58(data):
    n = int.from_bytes(data, 'big')
    digits = []
    while n:
        n, digit = divmod(n,58)
        digits.append(ALPHABET[digit])
    return ''.join(reversed(digits))


def decode58(text):
    text = text.strip()
    if not 0 < len(text) <= 100000:
        raise ValueError('size')
    n = 0
    for char in text:
        n = n*58 + ALPHABET.index(char)
    return json.loads(n.to_bytes((n.bit_length()+7)//8,'big'))


def reference(text):
    rows = decode58(text)['api_site']
    result = {}
    for row in rows.values():
        api = row.get('api','')
        parts = url.urlsplit(api)
        if parts.hostname == 'pz.v88.qzz.io':
            api = url.parse_qs(parts.query).get('url',[''])[0]
        api = re.sub('^http://','https://',api).rstrip('/')
        if list(extract([dict(row,api=api)])):
            label = re.sub(r'[^\w一-龥 ]','',row.get('name','')).strip()[:32]
            result[api] = label or url.urlsplit(api).hostname
    return result


RAW = 'https://raw.githubusercontent.com/'
GITEE = 'https://gitee.com/'
EXTRA = {
    'GitHub MoonTV': [
        '666zmy/moontv-v0/main/config.json',
        'hailowell/MoonTvConfig/main/LunaTv-config.json',
        'shijianus/moontv-source/main/config-tv.json',
        'shijianus/moontv-source/main/config-movie.json',
        'shijianus/moontv-source/main/config-variety.json',
    ],
    'GitHub LunaTV': [
        'tel9980/LunaTV-config/main/jin18.txt',
        'qianqikun/LunaTV-config/main/jin18.txt',
        'AndreFamiglietti/LunaTV-config/main/jin18.txt',
    ],
    'GitHub TVBox': [
        'hebijunge/tvbox-config/main/tvbox.json',
        'zhangxiansheng070422/tvbox-config/main/config.json',
        'jiusanzhou/tvbox/main/tvbox.json', 'kyp126/TVBox/main/vip.json',
        'jinenge/tvbox/main/tvbox.json', 'qist/tvbox/master/0821.json',
        'kjxhb/tvbox/main/tvbox.json', 'qist/tvbox/master/jsm.json',
    ],
    'Gitee 影视源': ['javaren/iptv_list/raw/master/output/vod_sources.json'],
    'Gitee TVBox': [
        'Lfhgit4/tvbox/raw/master/TV.json',
        'wangxiangru111/live-streaming-source/raw/master/tvbox.json',
        'andyszou/tvbox/raw/master/catbox.json',
        'edimax/maotv/raw/master/tvbox.json',
        'H_MF/tv/raw/main/tvbox.json',
    ],
}
QUERIES = {
    'libretv-sources': ('libretv-sources.json','sources.json'),
    'moontv-source': ('config.json','config-movie.json'),
    'lunatv-config': ('jin18.txt','config.json'),
    'tvbox-config': ('tvbox.json','config.json'),
}


def parse_feed(text):
    text = text.lstrip('\ufeff').strip()
    if not text.startswith(('[','{')):
        return decode58(text)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # Ignore JSONC comments and trailing commas, never evaluate JavaScript.
        tokens = r'"(?:\\.|[^"\\])*"|//[^\n]*|/\*.*?\*/|,(?=\s*[\]}])'
        for _ in range(2):
            text = re.sub(tokens,lambda m:m[0] if m[0].startswith('"') else ' ',text,flags=re.S)
        return json.loads(text)


def search_feeds(keyword):
    links = []
    params = url.urlencode(dict(q=keyword+' in:name',sort='updated',per_page=12))
    data = read_json('https://api.github.com/search/repositories?'+params)
    for repo in data['items']:
        path = repo['full_name']+'/'+repo['default_branch']
        if not re.fullmatch(r'[\w.-]+/[\w.-]+/[\w.-]+',path) or RISK.search(path) or BAD.search(path):
            continue
        links.extend(RAW+path+'/'+filename for filename in QUERIES[keyword])
    return links


def read_feed(link):
    try:
        return list(extract(parse_feed(fetch(link)[0])))
    except Exception:
        return None


def discover():
    links = {}
    for path in FEEDS:
        channel = 'GitHub LibreTV' if 'libretv' in path.lower() else 'GitHub MoonTV'
        links[RAW+path] = channel
    for channel, paths in EXTRA.items():
        for path in paths:
            links[(GITEE if channel.startswith('Gitee') else RAW)+path] = channel
    failed = []
    for keyword in QUERIES:
        try:
            for link in search_feeds(keyword):
                links.setdefault(link,'GitHub 搜索 '+keyword)
        except Exception:
            failed.append(keyword)
    owners, channels = {}, {}
    with futures.ThreadPoolExecutor(8) as workers:
        for channel, rows in zip(links.values(), workers.map(read_feed,links)):
            stats = channels.setdefault(channel,Counter(attempts=0,readable=0,feeds=0,
                                                        found=0,unique=0,duplicates=0,added=0))
            stats['attempts'] += 1
            if rows is None:
                continue
            stats['readable'] += 1
            stats['feeds'] += bool(rows)
            stats['found'] += len(rows)
            for api in rows:
                if api in owners:
                    stats['duplicates'] += 1
                else:
                    owners[api] = channel
                    stats['unique'] += 1
    return owners, channels, failed


def discovery_report(owners, channels, failed, prior, current):
    new = set(current)-set(prior)
    for api in new.intersection(owners):
        channels[owners[api]]['added'] += 1
    return dict(channels=channels, failed_searches=failed, discovered=len(owners),
                new_candidates=len(set(owners)-set(prior)), published_new=len(new),
                other_additions=len(new-set(owners)))


class SegmentError(Exception):
    pass


def check_line(link):
    for _ in range(3):
        text, base = fetch(link)
        lines = [x.strip() for x in text.splitlines() if x.strip()]
        if not lines or lines[0] != '#EXTM3U':
            return False
        if any(x.startswith('#EXTINF:') for x in lines):
            marker = '#EXTINF:'
        else:
            marker = '#EXT-X-STREAM-INF:'
        start = next(i for i,x in enumerate(lines) if x.startswith(marker))
        part = next(x for x in lines[start+1:] if not x.startswith('#'))
        link = url.urljoin(base,part)
        if marker == '#EXTINF:':
            try:
                fetch(link,'HEAD')
            except Exception as exc:
                raise SegmentError from exc
            return True
    return False


def playable(playback):
    # Prefer distinct providers over consecutive episodes from one provider.
    pattern = r'https://[^#\s$]+?\.m3u8(?:\?[^#\s$]*)?(?=$|[#\s$])'
    lines = [list(dict.fromkeys(re.findall(pattern,x,re.I)))[:3] for x in playback.split('$$$')]
    links = dict.fromkeys(row[i] for i in range(3) for row in lines if len(row)>i)
    segment_failed = False
    for link in list(links)[:3]:
        try:
            if check_line(link):
                return True
        except SegmentError:
            segment_failed = True
        except Exception:
            continue
    if segment_failed:
        raise SegmentError
    return False


def check_titles(api, metrics):
    seen = set()
    best = '搜索'
    for word in SAMPLES:
        try:
            hits = list(sample(api,wd=word))
        except Exception:
            continue
        for title,key,_ in hits[:2]:
            if key in seen:
                continue
            if len(seen) >= 3:
                return best,None
            seen.add(key)
            if best == '搜索':
                best = '详情'
            try:
                name,_,links = next(sample(api,ids=key))
                if name != title or not links:
                    continue
                if best != '分片响应':
                    best = '播放清单'
                metrics['attempts'] = metrics.get('attempts',0)+1
                if playable(links):
                    return '通过',(title,key)
            except SegmentError:
                best = '分片响应'
            except Exception:
                continue
    return best,None


def probe(api, metrics=None):
    if not API.fullmatch(api) or RISK.search(api) or BAD.search(api):
        return '来源排除',None
    if metrics is None:
        metrics = {}
    try:
        start = time.monotonic()
        categories = read_json(api+'?ac=list')['class']
        metrics['list_ms'] = round(1000*(time.monotonic()-start))
        normal = {str(x['type_name']) for x in categories if NORMAL.search(str(x['type_name']))
                  and not BAD.search(str(x['type_name']))}
        if len(normal) < 2 or len(normal)*3 < len(categories):
            return '分类',None
    except Exception:
        return '分类',None
    return check_titles(api,metrics)


def identity(api):
    parts = url.urlsplit(api.strip())
    if parts.scheme in ('http','https') and parts.hostname and parts.port in (None,443 if parts.scheme=='https' else 80) and not parts.query and not parts.fragment and parts.username is None:
        return 'https://'+parts.hostname+parts.path.rstrip('/')
    return api.rstrip('/')


def ranked(selected, metrics, records):
    history = {v['address']:v for v in records.values()}
    scores = {}
    for key,api in selected.items():
        h = history.get(hashlib.sha256(api.encode()).hexdigest(),{})
        good = h.get('success',0)
        stable = (good+1)/(good+h.get('failure',0)+2)
        plays = h.get('play_success',0)
        reliable = (plays+1)/(h.get('play_tests',0)+2)
        m = metrics[key]
        ms = m.get('list_ms',1000)
        score = 40*reliable + 30*stable + 15/m.get('attempts',1) + 15/(1+ms/1000)
        scores[key] = dict(score=round(score,3),list_ms=ms,attempts=m.get('attempts',1),
                           play_rate=round(reliable,4),list_rate=round(stable,4))
    order = sorted(selected,key=lambda k:(-scores[k]['score'],scores[k]['list_ms'],selected[k]))
    return {k:selected[k] for k in order},{k:scores[k] for k in order}


def choose(pool, results):
    seen, selected, counts = set(), {}, Counter()
    for (key, api), (stage, signature) in zip(pool.items(), results):
        if signature and identity(api) in seen:
            stage = '接口地址去重'
        elif signature:
            selected[key] = api
            seen.add(identity(api))
        counts[stage] += 1
    return selected, dict(counts)


def eligible(previous, selected):
    return bool(selected) and 2*len(selected) >= len(previous)


def dump(data):
    return json.dumps(data, ensure_ascii=False, indent=2)+'\n'


def config(sources, labels=None):
    sites = {}
    for key, api in sources.items():
        if not API.fullmatch(api) or RISK.search(api) or BAD.search(api):
            raise ValueError('invalid source')
        sites[key] = dict(name=(labels or {}).get(api,url.urlsplit(api).hostname), api=api)
    return dict(cache_time=3600, api_site=sites, custom_category=[])


def retain(upstream, old):
    sites = upstream['api_site']
    if not sites or not all(isinstance(v.get('api'),str) and v['api'].startswith(('https://','http://'))
                            and not BAD.search(str(v)) and not RISK.search(str(v))
                            and not any(v.get(k) for k in ('adult','is_adult','isAdult','nsfw','isNSFW','is_nsfw'))
                            for v in sites.values()):
        raise ValueError('参考清单异常，保留上次发布')
    return {**old, **upstream, 'api_site':{**sites, **{k:v for k,v in old.get('api_site',{}).items() if k not in sites}}}


def merged_config(base, full, labels):
    sites = dict(base['api_site'])
    seen = {identity(a) for a in labels} | {identity(v['api']) for v in sites.values()}
    for key, row in config(full, labels)['api_site'].items():
        if identity(row['api']) in seen:
            continue
        while key in sites:
            key = 'extra_'+key
        sites[key] = row
        seen.add(identity(row['api']))
    return {**base, 'api_site':sites}


def build(target, sources, full, labels, report, base):
    target.mkdir(exist_ok=True)
    previous_sites = load(target/'moontv.json')['api_site']
    current = dict(base['api_site'])
    for key,row in previous_sites.items():
        if key in current and current[key]['api'] == row['api']:
            continue
        while key in current and current[key] != row:
            key = 'extra_'+key
        current[key] = row
    merged = merged_config({**base,'api_site':current},full,labels)
    report.update(retained=len(base['api_site']), merged=len(merged['api_site']),
                  added=len(merged['api_site'])-len(base['api_site']))
    for name, cfg in [('moontv',merged),('full',merged),('merged',merged),
                      ('recommended',config(sources,labels))]:
        data = dump(cfg).encode()
        encoded = encode58(data)
        if decode58(encoded) != cfg:
            raise ValueError('Base58')
        report['sha256' if name=='moontv' else name+'_sha256'] = hashlib.sha256(data).hexdigest()
        (target/(name+'.json')).write_bytes(data)
        (target/(name+'.txt')).write_bytes(encoded.encode())
    (target/'checked.json').write_bytes(dump(config(full,labels)).encode())
    (target/'retained.json').write_bytes(dump(base).encode())
    history = target/'history.json'
    previous = load(history) if history.exists() else []
    history.write_bytes(dump(([report]+previous)[:100]).encode())
    (target/'validation.json').write_bytes(dump(report).encode())


def existing(name):
    path = DIST/name
    return {k:v['api'] for k,v in load(path)['api_site'].items()} if path.exists() else {}


def groups(pool, results):
    selected, counts = choose(pool,results)
    full = dict(selected)
    for (k,api),(stage,_) in zip(pool.items(),results):
        if stage in ('播放清单','分片响应'):
            full[k] = api
    return selected, full, counts


def main():
    previous = existing('recommended.json')
    prior_full = existing('checked.json')
    pool = {**previous, **prior_full}
    for k, api in list(existing('moontv.json').items())+list(load('sources.json').items()):
        api = identity(api)
        if API.fullmatch(api) and api not in pool.values():
            while k in pool:
                k = 'extra_'+k
            pool[k] = api
    try:
        upstream = decode58(fetch(REFERENCE)[0])
        base = retain(upstream, load(DIST/'retained.json'))
        labels = reference(encode58(dump(base).encode()))
    except Exception:
        labels = {}
    if not labels:
        raise SystemExit('参考清单不可用，保留上次发布')
    collect = os.getenv('DISCOVER')=='yes' or not previous
    owners, channels, failed = discover() if collect else ({},{},[])
    feeds = sum(v['feeds'] for v in channels.values())
    found = sorted(owners)
    for api in list(labels)+found:
        if api not in pool.values():
            pool['src'+hashlib.sha256(api.encode()).hexdigest()[:12]] = api
    metrics = {k:{} for k in pool}
    with futures.ThreadPoolExecutor(12) as workers:
        results = list(workers.map(probe, pool.values(),metrics.values()))
    selected, full, counts = groups(pool,results)
    path = DIST/'health.json'
    records = load(path)['records'] if path.exists() else {}
    selected, ranking = ranked(selected,metrics,records)
    status = {k:('推荐' if k in selected else '备用' if k in full else
                 '重复' if stage=='通过' else stage+'未通过')
              for k,(stage,_) in zip(pool,results)}
    report = dict(utc=datetime.now(timezone.utc).isoformat(), commit=os.getenv('GITHUB_SHA'),
                  discovery=collect, feeds=feeds, candidates=len(pool), results=counts,
                  recommended=len(selected), checked=len(full), reference=len(upstream['api_site']),
                  reference_full=len(set(labels)&set(full.values())),
                  reference_recommended=len(set(labels)&set(selected.values())),
                  health={k:dict(name=labels.get(api,url.urlsplit(api).hostname),status=status[k])
                          for k,api in pool.items() if k in full or api in labels})
    print(dump({k:v for k,v in report.items() if k!='health'}))
    if (collect and not feeds) or not eligible(previous, selected) or not eligible(prior_full,full):
        raise SystemExit('验证结果不足，保留上次发布')
    report['ranking'] = ranking
    if collect:
        prior = set(existing('moontv.json').values())
        current = {x['api'] for x in merged_config(base,full,labels)['api_site'].values()}
        report['discovery_stats'] = discovery_report(owners,channels,failed,prior,current)
    build(DIST, selected, full, labels, report, base)


if __name__ == '__main__':
    main()
