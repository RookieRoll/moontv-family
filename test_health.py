import unittest
from unittest.mock import patch
from datetime import datetime,timedelta
import health as h

class Health(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026,12,25,3,37,tzinfo=h.CST)
        self.sites = {'a':{'api':'https://example.org/test','name':'测试'}}
        self.ok = {'a':dict(api=True,search=True,playback=False)}
        self.doc = '保留\n'+h.START+'旧'+h.END+'\n尾部'

    def test_history(self):
        state = h.update({}, self.sites,self.ok,self.now,'1')
        state = h.update(state,self.sites,self.ok,self.now,'1')
        state = h.update(state,self.sites,{'a':dict(api=False,search=False,playback=None)},self.now+timedelta(days=2),'2')
        text = h.render(self.doc,self.sites,state)
        self.assertIn('⚪⚪⚪⚪🟢⚪🔴',text)
        self.assertIn('1 | 1 | 50.0%',text)
        self.assertEqual(h.render(text,self.sites,state),text)
        self.assertTrue(text.startswith('保留') and text.endswith('尾部'))

    def test_independent(self):
        with patch.object(h.r,'read_json',side_effect=ValueError), patch.object(h.r,'sample',side_effect=lambda *a,**k:iter([('x','1','test')])),patch.object(h.r,'playable',return_value=True):
            self.assertEqual(h.measure('https://example.org'),dict(api=False,search=True,playback=True))

    def test_unmeasured(self):
        with patch.object(h.r,'read_json',return_value={'list':[{'vod_id':1,'vod_name':'x'}]}),patch.object(h.r,'sample',return_value=[]):
            self.assertEqual(h.measure('https://example.org'),dict(api=True,search=False,playback=None))

    def test_address_change(self):
        state = h.update({},self.sites,self.ok,self.now,'1')
        self.sites['a']['api'] += '2'
        state = h.update(state,self.sites,self.ok,self.now,'2')
        self.assertEqual(state['records']['a']['success'],1)

    def test_markers(self):
        with self.assertRaises(ValueError):
            h.render('empty',{}, {})
