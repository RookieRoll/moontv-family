import json
import unittest
from unittest.mock import patch
import refresh as r

api = 'https://example.org/api.php/provide/vod'
item = dict(vod_id=5, type_id=2, type_name='动画', vod_name='哪吒闹海',
            vod_year='1979', vod_play_url='1$https://example.org/a.m3u8')


class Family(unittest.TestCase):
    def test_feed(self):
        rows = [{'api':api+'/'}, {'url':api,'adult':True}, {'api':api,'name':'R18'},
                {'api':'http://localhost'}, {'api':api+'?token=1'}]
        self.assertEqual(list(r.extract(rows)), [api])
        self.assertEqual(list(r.extract({'api_site':{'a':rows[0]}})), [api])

    def test_direct(self):
        data = r.config({'a':api})
        self.assertEqual(data['api_site']['a']['api'],api)
        with self.assertRaises(ValueError):
            r.config({'a':'http://127.0.0.1:18765/test'})

    def test_no_title_list(self):
        row = dict(item,vod_name='西游记测试样本')
        with patch.object(r,'read_json',return_value={'list':[row]}):
            self.assertEqual(len(list(r.sample(api,wd='西游记'))),1)
            self.assertFalse(list(r.sample(api,ids='6')))

    def test_reject_specialist(self):
        with patch.object(r,'read_json',return_value={'class':[{'type_name':'R18'}]}):
            self.assertEqual(r.probe(api),('分类',None))

    def test_private(self):
        with patch.object(r.socket,'gethostbyname',return_value='127.0.0.1'):
            with self.assertRaises(ValueError):
                r.fetch(api)

    def test_probe(self):
        def fixture(link,method='GET'):
            if method=='HEAD':
                return '',link
            if link.endswith('.m3u8'):
                return '#EXTM3U\n#EXTINF:5,\nseg.ts',link
            return json.dumps({'class':[{'type_name':'电影'},{'type_name':'动漫'}],'list':[item]}),link
        with patch.object(r,'fetch',side_effect=fixture):
            self.assertEqual(r.probe(api), ('通过',('哪吒闹海','5')))

    def test_duplicates(self):
        s = ('通过',('A','1'))
        chosen,_ = r.choose({'a':api,'b':api+'/'},[s,s])
        self.assertEqual(chosen,{'a':api})

    def test_no_overwrite(self):
        with patch.object(r,'fetch',return_value=(r.encode58(json.dumps({'api_site':{'a':{'api':api}}}).encode()), '')), patch.object(r,'reference',return_value={api:'样例'}), patch.object(r,'discover',return_value=({},{},[])), patch.object(r,'probe',return_value=('搜索',None)), patch.object(r,'build') as build:
            with self.assertRaises(SystemExit):
                r.main()
            build.assert_not_called()
        self.assertFalse(r.eligible([1,2,3],[1]))
        self.assertTrue(r.eligible([1,2,3],[1,2]))

    def test_reference(self):
        doc = {'api_site':{'a':{'api':'https://pz.v88.qzz.io/?url=http://example.org/api.php/provide/vod','name':'🎬样例'},
                           'b':{'api':api,'adult':True}}}
        encoded = r.encode58(json.dumps(doc).encode())
        self.assertEqual(r.decode58(encoded),doc)
        self.assertEqual(r.reference(encoded),{api:'样例'})
        self.assertEqual(r.encode58(b'hello world'),'StV1DL6CwTryKyV')

    def test_paths(self):
        for path in ['xinlangapi.php/provide/vod','provide/vod/from/jinyingyun/at/json']:
            self.assertTrue(r.API.fullmatch('https://example.org/'+path))

    def test_groups(self):
        pool = {str(i):str(i) for i in range(5)}
        a,b,_ = r.groups(pool,[('通过',('x','4')),('搜索',None),('播放清单',None),
                               ('分片响应',None),('详情',None)])
        self.assertEqual(set(a),{'0'})
        self.assertEqual(set(b),{'0','2','3'})

    def test_merge_reference(self):
        other = 'https://another.example.org/api.php/provide/vod'
        raw = {'name':'样例','api':api,'detail':'https://example.org'}
        base = {'api_site':{'a':raw},'cache_time':7200}
        a = r.merged_config(base,{'a':other,'b':api},{api:'样例'})
        self.assertEqual(a['cache_time'],7200)
        self.assertEqual(a['api_site']['a'],raw)
        self.assertEqual(a['api_site']['extra_a']['api'],other)
        self.assertEqual(len(a['api_site']),2)
        self.assertEqual(r.merged_config(base,{},{}),base)
        self.assertEqual(len(r.retain(base,{'api_site':{'old':raw}})['api_site']),2)
        with self.assertRaises(ValueError):
            r.retain({'api_site':{}},base)
