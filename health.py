"""Measure the published endpoints independently of the admission checks."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys
from urllib.parse import urlsplit

import refresh as r

START = '<!-- health:start -->'
END = '<!-- health:end -->'
STATE = Path('dist/health.json')
CST = timezone(timedelta(hours=8))


def measure(api):
    result = dict(api=False, search=False, playback=None)
    try:
        doc = r.read_json(api+'?ac=list')
        result['api'] = any(isinstance(x,dict) and x.get('vod_name') and x.get('vod_id')
                            for x in doc['list'])
    except Exception:
        pass
    for word in r.SAMPLES:
        try:
            hits = list(r.sample(api,wd=word))
        except Exception:
            continue
        if not hits:
            continue
        result['search'] = True
        result['playback'] = False
        for title,key,_ in hits[:2]:
            try:
                name, _, links = next(r.sample(api,ids=key))
                if name == title and r.playable(links):
                    result['playback'] = True
                    break
            except Exception:
                continue
        break
    return result


def dates(now):
    return [(now.date()-timedelta(days=i)).isoformat() for i in reversed(range(7))]


def update(previous, sites, results, now, run):
    records = previous.get('records',{})
    days = dates(now)
    for key,site in sites.items():
        addr = hashlib.sha256(site['api'].encode()).hexdigest()
        record = records.get(key,{})
        if record.get('address') != addr:
            record = dict(address=addr, success=0, failure=0, daily={})
        if record.get('run') == run:
            continue
        result = results[key]
        record['success' if result['api'] else 'failure'] += 1
        record['daily'][days[-1]] = result['api']
        record['daily'] = {d:record['daily'][d] for d in days if d in record['daily']}
        record.update(run=run, latest=result)
        records[key] = record
    return dict(updated=now.isoformat(), records=records)


def mark(value):
    return {True:'🟢',False:'🔴',None:'⚪'}[value]


def render(doc,sites,state):
    if doc.count(START)!=1 or doc.count(END)!=1 or doc.index(START)>doc.index(END):
        raise ValueError('README markers')
    now = datetime.fromisoformat(state['updated'])
    days = dates(now)
    rows, rates = [], []
    good = search = play = tested = 0
    for key,site in sites.items():
        record = state['records'][key]
        last = record['latest']
        success, failure = record['success'],record['failure']
        rate = success/(success+failure)
        rates.append(rate)
        good += last['api']
        search += last['search']
        play += last['playback'] is True
        tested += last['playback'] is not None
        trend = ''.join(mark(record['daily'].get(day)) for day in days)
        name = re.sub(r'[^\w .一-龥-]','',site['name']).strip(' -')
        host = urlsplit(site['api']).hostname
        if not re.fullmatch(r'[a-z0-9.-]+',host):
            raise ValueError('host')
        rows.append(f"| {mark(last['api'])} | {name} | {host} | {mark(last['search'])} | {mark(last['playback'])} | {success} | {failure} | {rate:.1%} | {trend} |")
    total = len(rows)
    report = [
        '## 影视源健康报告','',
        f'北京时间 {now:%Y-%m-%d %H:%M} 更新 · [检测数据](dist/health.json)','',
        '| 全部接口 | 🟢 列表正常 | 🔴 列表异常 | 搜索通过 | 播放抽测通过 / 已测 | 平均可用率 |',
        '|---:|---:|---:|---:|---:|---:|',
        f'| {total} | {good} | {total-good} | {search} | {play} / {tested} | {sum(rates)/total:.1%} |','',
        '🟢 通过　🔴 未通过　⚪ 未检测或无记录。近 7 天从左到右，最右为今天。','',
        '| 接口 | 资源名称 | 地址 | 搜索 | 播放抽测 | 成功 | 失败 | 可用率 | 近 7 天 |',
        '|:---:|---|---|:---:|:---:|---:|---:|---:|:---:|',
        *rows,'',
        '接口以返回有效影片列表为准。成功、失败和可用率按历次列表检测统计，平均值按接口等权计算。每日趋势取当天最后一次列表检测。','',
        '搜索独立检测。播放抽测检查详情、HLS 清单和首个分片响应，不解码影片。结果反映 GitHub 运行环境，受网络和地区限制影响。'
    ]
    return doc.split(START)[0]+START+'\n'+'\n'.join(report)+'\n'+END+doc.split(END)[1]


def main():
    import os
    sites = (json.loads(subprocess.check_output(['git','show','HEAD:dist/moontv.json']))
             if '--previous' in sys.argv else r.load('dist/moontv.json'))['api_site']
    with ThreadPoolExecutor(8) as pool:
        results = dict(zip(sites,pool.map(measure,[x['api'] for x in sites.values()])))
    now = datetime.now(CST)
    state = update(r.load(STATE) if STATE.exists() else {},sites,results,now,
                   os.getenv('GITHUB_RUN_ID') or now.isoformat())
    path = Path('README.md')
    output = render(path.read_text(encoding='utf8'),sites,state)
    STATE.write_bytes(r.dump(state).encode())
    path.write_bytes(output.encode())
    print('已检测接口',len(results))


if __name__ == '__main__':
    main()
