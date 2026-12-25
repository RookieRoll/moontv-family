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
API = re.compile(r'https://([a-z0-9-]+\.)+[a-z]{2,}/api\.php/provide/vod')
RISK = re.compile(r'xxx|nsfw|18\+|sex|avzy|情色|黑料|黄片|色情|中字无码|两性|深夜|麻豆|杏吧|番号|女优|情色|🔞', re.I)


def fetch(link, method='GET'):
    # Connect to the validated address while retaining TLS host verification.
    for _ in range(4):
        parsed = url.urlsplit(link)
        host = parsed.hostname
        if (parsed.scheme != 'https' or not host or parsed.username is not None
                or parsed.port not in (None, 443) or '.' not in host):
            raise ValueError('URL')
        ip = socket.gethostbyname(host)
        if not ipaddress.ip_address(ip).is_global:
            raise ValueError('network')
        conn = http.client.HTTPSConnection(host, timeout=7)
        conn._create_connection = lambda addr, timeout, *args: socket.create_connection((ip, 443), timeout)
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
        for title, key, _ in hits[:2]:
            try:
                stage = '详情'
                name, _, playback = next(sample(api, ids=key))
                if name != title:
                    continue
                stage = '播放清单'
                link = re.search(r'https://[^#\s$]+?\.m3u8(?:\?[^#\s$]*)?',playback).group()
                for _ in range(3):
                    text, base = fetch(link)
                    if not text.lstrip().startswith('#EXTM3U'):
                        break
                    link = url.urljoin(base, next(x.strip() for x in text.splitlines()
                                                 if x.strip() and not x.startswith('#')))
                    if '#EXTINF:' in text:
                        stage = '分片响应'
                        fetch(link, 'HEAD')
                        return '通过', (title, key)
            except Exception:
                continue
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


def config(sources):
    sites = {}
    for key, api in sources.items():
        if not API.fullmatch(api) or RISK.search(api) or BAD.search(api):
            raise ValueError('invalid source')
        sites[key] = dict(name=url.urlsplit(api).hostname, api=api)
    return dict(cache_time=3600, api_site=sites, custom_category=[])


def build(target, sources, report):
    data = dump(config(sources)).encode()
    report['sha256'] = hashlib.sha256(data).hexdigest()
    target.mkdir(exist_ok=True)
    (target/'moontv.json').write_bytes(data)
    (target/'validation.json').write_bytes(dump(report).encode())


def main():
    old = DIST/'moontv.json'
    previous = {k:v['api'] for k,v in load(old)['api_site'].items()} if old.exists() else {}
    pool = dict(previous)
    for k, api in load('sources.json').items():
        if api not in pool.values():
            pool[k] = api
    collect = os.getenv('DISCOVER')=='yes' or not old.exists()
    feeds = 0
    if collect:
        found, feeds = discover()
        for api in found:
            if api not in pool.values():
                pool['src'+hashlib.sha256(api.encode()).hexdigest()[:12]] = api
    with futures.ThreadPoolExecutor(6) as workers:
        selected, counts = choose(pool, workers.map(probe, pool.values()))
    report = dict(utc=datetime.now(timezone.utc).isoformat(), commit=os.getenv('GITHUB_SHA'),
                  discovery=collect, feeds=feeds, candidates=len(pool), results=counts,
                  sources=len(selected))
    print(dump(report))
    if (collect and not feeds) or not eligible(previous, selected):
        raise SystemExit('验证结果不足，保留上次发布')
    build(DIST, selected, report)


if __name__ == '__main__':
    main()
