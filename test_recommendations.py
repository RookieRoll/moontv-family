import unittest
from unittest.mock import patch
import health
import refresh as r

A = 'https://a.example.org/api.php/provide/vod'
B = A.replace('a.example','b.example')


class Recommendations(unittest.TestCase):
    def test_identity(self):
        status = ('通过',('sample','1'))
        aliases = {'a':A,'b':B,'alias':A.replace('a.example.org','A.example.org:443')+'/'}
        chosen,counts = r.choose(aliases,[status]*3)
        self.assertEqual(chosen,{'a':A,'b':B})
        self.assertEqual(counts['接口地址去重'],1)
        self.assertNotEqual(r.identity(A),r.identity(A.replace('api.php','xinlangapi.php')))

    def test_routes(self):
        calls = []
        def fetch(link,method='GET'):
            calls.append((link,method))
            if link.endswith('bad.ts'):
                raise ValueError
            if method == 'HEAD':
                return '',link
            if link.endswith('next.m3u8'):
                return '#EXTM3U\n#EXT-X-STREAM-INF:BANDWIDTH=1\nok.m3u8',link
            return '#EXTM3U\n#EXTINF:1,\n'+link.split('/')[-1].replace('.m3u8','.ts'),link
        with patch.object(r,'fetch',side_effect=fetch):
            self.assertTrue(r.playable('1$https://x.org/bad.m3u8#2$https://x.org/two.m3u8$$$1$https://x.org/next.m3u8'))
        self.assertEqual(calls[-1],('https://x.org/ok.ts','HEAD'))
        self.assertEqual(len(calls),5)

    def test_limits(self):
        with patch.object(r,'fetch',side_effect=ValueError) as f:
            self.assertFalse(r.playable('#'.join('https://x.org/%d.m3u8'%i for i in range(6))))
            self.assertEqual(f.call_count,3)

    def test_other_title(self):
        def samples(api,**opts):
            k = opts.get('ids') or str(r.SAMPLES.index(opts['wd']))
            return iter([('sample',k,k)])
        with patch.object(r,'sample',side_effect=samples),patch.object(r,'playable',side_effect=lambda k:k=='1'):
            m = {}
            self.assertEqual(r.check_titles(A,m)[0],'通过')
            self.assertEqual(m['attempts'],2)
            with patch.object(r,'read_json',return_value={}):
                self.assertTrue(health.measure(A)['playback'])

    def test_quality(self):
        sites = {'b':B,'a':A}
        m = {'a':dict(list_ms=300),'b':dict(list_ms=10)}
        self.assertEqual(list(r.ranked(sites,m,{})[0]),['b','a'])
        h = {'old':dict(address=r.hashlib.sha256(A.encode()).hexdigest(),success=10,
                        play_success=7,play_tests=7)}
        chosen,scores = r.ranked(sites,m,h)
        self.assertEqual(list(chosen),['a','b'])
        self.assertEqual(list(scores),list(chosen))
        m['b']['list_ms'] = 300
        self.assertEqual(list(r.ranked(sites,m,{})[0]),['a','b'])

    def test_unknown_playback(self):
        now = health.datetime.now(health.CST)
        state = {}
        for i,value in enumerate([None,True,False]):
            state = health.update(state,{'a':{'api':A}}, {'a':dict(api=True,playback=value)},now,str(i))
        row = state['records']['a']
        self.assertEqual((row['play_tests'],row['play_success']),(2,1))
