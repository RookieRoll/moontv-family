"""Collect public catalog metadata, verify filtered samples, build a snapshot."""
import concurrent.futures as futures
import hashlib
import http.client
import ipaddress
import json
import os
import re
import socket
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
        doc = doc.get('api_site', doc.get('sources', []))
    if isinstance(doc, dict):
        doc = doc.values()
    for row in doc:
        if not isinstance(row, dict):
            continue
        api = str(row.get('api') or row.get('url') or '').rstrip('/')
        label = str(row.get('name', '')) + api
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


def discover():
    feeds = list(FEEDS)
    try:
        result = read_json('https://api.github.com/search/repositories?q=libretv-sources+in:name&sort=updated&per_page=5')
        for repo in result['items']:
            name, branch = repo['full_name'], repo['default_branch']
            if re.fullmatch(r'[\w.-]+/[\w.-]+/[\w.-]+', name+'/'+branch):
                feeds.append(f'{name}/{branch}/libretv-sources.json')
    except Exception:
        print('仓库搜索未完成，继续核验固定清单')
    found, count = set(), 0
    for path in dict.fromkeys(feeds):
        try:
            entries = set(extract(read_json('https://raw.githubusercontent.com/'+path)))
            if entries:
                found.update(sorted(entries)[:80])
                count += 1
        except Exception:
            continue
    return sorted(found)[:150], count


class SegmentError(Exception):
    pass


def playable(playback):
    link = re.search(r'https://[^#\s$]+?\.m3u8(?:\?[^#\s$]*)?',playback).group()
    for _ in range(3):
        text, base = fetch(link)
        if not text.lstrip().startswith('#EXTM3U'):
            break
        link = url.urljoin(base, next(x.strip() for x in text.splitlines()
                                     if x.strip() and not x.startswith('#')))
        if '#EXTINF:' in text:
            try:
                fetch(link, 'HEAD')
            except Exception as exc:
                raise SegmentError from exc
            return True
    return False


def probe(api):
    if not API.fullmatch(api) or RISK.search(api) or BAD.search(api):
        return '来源排除', None
    stage = '分类'
    try:
        categories = read_json(api+'?ac=list')['class']
        normal = {str(x['type_name']) for x in categories if NORMAL.search(str(x['type_name']))
                  and not BAD.search(str(x['type_name']))}
        if len(normal) < 2 or len(normal)*3 < len(categories):
            return stage, None
        stage = '搜索'
        hits = []
        for word in SAMPLES:
            hits = list(sample(api,wd=word))
            if hits:
                break
        best = stage
        for title, key, _ in hits[:2]:
            try:
                stage = '详情'
                name, _, playback = next(sample(api, ids=key))
                if name != title:
                    continue
                if not playback:
                    continue
                stage = '播放清单'
                best = stage
                if playable(playback):
                    return '通过', (title,key)
            except SegmentError:
                stage = best = '分片响应'
            except Exception:
                continue
        stage = best if best != "搜索" else stage
    except Exception:
        pass
    return stage, None


def choose(pool, results):
    seen, selected, counts = set(), {}, Counter()
    for (key, api), (stage, signature) in zip(pool.items(), results):
        if signature and signature in seen:
            stage = '同名同编号去重'
        elif signature:
            selected[key] = api
            seen.add(signature)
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
    seen = set(labels) | {v['api'].rstrip('/') for v in sites.values()}
    for key, row in config(full, labels)['api_site'].items():
        if row['api'] in seen:
            continue
        while key in sites:
            key = 'extra_'+key
        sites[key] = row
        seen.add(row['api'])
    return {**base, 'api_site':sites}


def build(target, sources, full, labels, report, base):
    target.mkdir(exist_ok=True)
    merged = merged_config(base,full,labels)
    previous_sites = load(target/'moontv.json')['api_site']
    current = merged['api_site']
    for key, row in previous_sites.items():
        if key not in current and row['api'] not in {v['api'] for v in current.values()}:
            current[key] = row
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
    for k, api in load('sources.json').items():
        if api not in pool.values():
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
    found, feeds = discover() if collect else ([],0)
    for api in list(labels)+found:
        if api not in pool.values():
            pool['src'+hashlib.sha256(api.encode()).hexdigest()[:12]] = api
    with futures.ThreadPoolExecutor(8) as workers:
        results = list(workers.map(probe, pool.values()))
    selected, full, counts = groups(pool,results)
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
    build(DIST, selected, full, labels, report, base)


if __name__ == '__main__':
    main()
