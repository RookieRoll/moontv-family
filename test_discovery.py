import unittest
from unittest.mock import patch
import refresh as r


class Discovery(unittest.TestCase):
    def test_tvbox(self):
        text = '''{ // comment
        "sites":[{"name":"test","type":1,"api":"http://a.example/api.php/provide/vod/"},
                  {"type":3,"api":"https://b.example/api.php/provide/vod"},
                  {"api":"plugin.js"}, /* skip */
                  {"api":"https://c.example/api.php/provide/vod","isAdult":true},],
        }'''
        self.assertEqual(list(r.extract(r.parse_feed(text))),['https://a.example/api.php/provide/vod'])

    def test_encoded(self):
        link = 'https://a.example/api.php/provide/vod'
        doc = {'apiSites':[dict(apiUrl=link)]}
        self.assertEqual(list(r.extract(r.parse_feed(r.encode58(r.dump(doc).encode())))),[link])

    def test_search(self):
        data = dict(items=[dict(full_name='owner/project',default_branch='main')])
        with patch.object(r,'read_json',return_value=data):
            for keyword in r.QUERIES:
                self.assertTrue(all(x.startswith(r.RAW+'owner/project/main/') for x in r.search_feeds(keyword)))

    def test_counts(self):
        rows = [f'https://a{i}.example/api.php/provide/vod' for i in range(201)]
        def read(link):
            if link.startswith(r.GITEE):
                return rows[200:]+['https://extra.example/api.php/provide/vod']
            return rows
        with patch.object(r,'read_feed',side_effect=read),patch.object(r,'search_feeds',side_effect=ValueError):
            owners,channels,failed = r.discover()
        self.assertEqual(len(owners),202)
        self.assertEqual(len(failed),4)
        self.assertEqual(sum(x['found']-x['duplicates'] for x in channels.values()),202)
        report = r.discovery_report(owners,channels,failed,rows[:1],rows[:2])
        self.assertEqual(report['new_candidates'],201)
        self.assertEqual(report['published_new'],1)
        self.assertEqual(sum(v['added'] for v in channels.values()),1)
