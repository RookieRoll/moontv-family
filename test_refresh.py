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

    def test_reject(self):
        for key, value in [('type_name',''),('vod_name','未收录'),('vod_year','2025'),
                           ('vod_remarks','R18'),('vod_play_url','1$http://example.org/a.m3u8')]:
            self.assertIsNone(r.family.clean({**item,key:value}))

    def test_direct_id(self):
        data = lambda _: {'list':[item,dict(item,vod_id=6,vod_remarks='18+')]}
        self.assertEqual(r.family.query(api,{'ids':'6'},data), [])
        self.assertEqual(len(r.family.query(api,{'wd':'哪吒'},data)),1)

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
        with patch.object(r,'discover',return_value=([],0)), patch.object(r,'probe',return_value=('搜索',None)), patch.object(r,'build') as build:
            with self.assertRaises(SystemExit):
                r.main()
            build.assert_not_called()
        self.assertFalse(r.eligible([1,2,3],[1]))
        self.assertTrue(r.eligible([1,2,3],[1,2]))
