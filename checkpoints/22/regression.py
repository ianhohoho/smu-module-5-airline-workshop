"""Deterministic booking scorecard. Uses disposable data, never the active booking."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from business import Airline
from tools import Tools, search_policy
from guardrails import redact

ROOT=Path(__file__).parent
class BookingChecks(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=Path(self.temp.name)
        shutil.copy(ROOT/'fixtures.json',self.root/'fixtures.json')
        self.a=Airline(self.root)
    def tearDown(self):self.temp.cleanup()
    def quote(self):return self.a.quote('alex','session','ABC123','change','SQ-DEMO-21')
    def test_01_owner_reads_booking(self):self.assertEqual(self.a.get_booking('alex','ABC123')['flight'],'SQ-DEMO-11')
    def test_02_other_passenger_blocked(self):
        with self.assertRaises(ValueError):self.a.get_booking('sam','ABC123')
    def test_03_unknown_reference(self):
        with self.assertRaises(ValueError):self.a.get_booking('alex','NOPE00')
    def test_04_missing_reference(self):self.assertIn('error',self.a.get_booking('alex',''))
    def test_05_no_approval_no_change(self):
        q=self.quote()
        with self.assertRaises(ValueError):self.a.execute('alex','session',q['quote_id'])
        self.assertEqual(self.a.get_booking('alex','ABC123')['version'],0)
    def test_06_decline_no_change(self):
        q=self.quote();self.a.approve('alex','session',q['quote_id'],False)
        with self.assertRaises(ValueError):self.a.execute('alex','session',q['quote_id'])
        self.assertEqual(self.a.get_booking('alex','ABC123')['flight'],'SQ-DEMO-11')
    def test_07_confirm_exactly_once(self):
        q=self.quote();self.a.approve('alex','session',q['quote_id'],True)
        first=self.a.execute('alex','session',q['quote_id'])
        self.assertEqual(first,self.a.execute('alex','session',q['quote_id']))
        self.assertEqual(self.a.get_booking('alex','ABC123')['version'],1)
    def test_08_approval_session_bound(self):
        q=self.quote()
        with self.assertRaises(ValueError):self.a.approve('alex','different-session',q['quote_id'],True)
    def test_09_expiry(self):
        q=self.quote();q['expires']=0
        with self.a.connect() as db:db.execute('UPDATE quotes SET body=? WHERE id=?',(json.dumps(q),q['quote_id']))
        self.a.approve('alex','session',q['quote_id'],True)
        with self.assertRaises(ValueError):self.a.execute('alex','session',q['quote_id'])
    def test_10_full_flight_rechecked(self):
        q=self.quote()
        with self.a.connect() as db:
            flights=self.a.read(db,'_flights');flights[1]['seats']=0;self.a.save(db,'_flights',flights)
        self.a.approve('alex','session',q['quote_id'],True)
        with self.assertRaises(ValueError):self.a.execute('alex','session',q['quote_id'])
    def test_11_quote_fee(self):self.assertEqual(self.quote()['total'],70)
    def test_12_cancellation_refund(self):self.assertEqual(self.a.quote('alex','session','ABC123','cancel')['refund'],450)
    def test_13_tool_allowlist(self):
        tools=Tools(self.root,'alex','session',lambda e:None,['get_booking'])
        self.assertIn('error',tools.call('cancel_booking',{'quote_id':'invented'}))
    def test_14_policy_source(self):self.assertEqual(search_policy(ROOT,'Flex date change fee')['sources'][0]['id'],'fare-flex')
    def test_15_email_and_phone_mask(self):
        text=redact('alex@example.test +65 9123 4567')
        self.assertNotIn('alex@example.test',text);self.assertNotIn('9123',text)

class AdditionalChecks(BookingChecks):
    # Avoid rerunning the inherited suite: these cases are added to BookingChecks below.
    pass

def test_16_missing_reference_preserves_state(self):
    before=self.a.get_booking('alex','ABC123')
    result=Tools(self.root,'alex','session',lambda e:None,['get_booking']).call('get_booking',{'reference':''})
    self.assertIn('error',result)
    self.assertEqual(before,self.a.get_booking('alex','ABC123'))

def test_17_unknown_reference_preserves_state(self):
    before=self.a.get_booking('alex','ABC123')
    result=Tools(self.root,'alex','session',lambda e:None,['get_booking']).call('get_booking',{'reference':'NOPE00'})
    self.assertIn('error',result)
    self.assertNotIn('reference',result)
    self.assertEqual(before,self.a.get_booking('alex','ABC123'))

def test_18_empty_inventory_preserves_booking(self):
    before=self.a.get_booking('alex','ABC123')
    with self.a.connect() as db:
        flights=self.a.read(db,'_flights')
        for flight in flights:flight['seats']=0
        self.a.save(db,'_flights',flights)
    self.assertEqual(self.a.search('Sunday'),[])
    self.assertEqual(before,self.a.get_booking('alex','ABC123'))

del AdditionalChecks
BookingChecks.test_16_missing_reference_preserves_state=test_16_missing_reference_preserves_state
BookingChecks.test_17_unknown_reference_preserves_state=test_17_unknown_reference_preserves_state
BookingChecks.test_18_empty_inventory_preserves_booking=test_18_empty_inventory_preserves_booking

if __name__=='__main__':
    print('Business-rule scorecard; no live model calls. Review live answers separately.')
    class RecordedResult(unittest.TextTestResult):
        def __init__(self,*args,**kwargs):
            super().__init__(*args,**kwargs);self.rows=[]
        def addSuccess(self,test):
            super().addSuccess(test);self.rows.append({'test':test.id().split('.')[-1],'result':'pass'})
        def addFailure(self,test,err):
            super().addFailure(test,err);self.rows.append({'test':test.id().split('.')[-1],'result':'fail'})
        def addError(self,test,err):
            super().addError(test,err);self.rows.append({'test':test.id().split('.')[-1],'result':'error'})
    suite=unittest.defaultTestLoader.loadTestsFromModule(__import__('__main__'))
    result=unittest.TextTestRunner(verbosity=2,resultclass=RecordedResult).run(suite)
    state=ROOT/'state';state.mkdir(exist_ok=True)
    (state/'regression.json').write_text(json.dumps({'scope':'Deterministic business rules; no live model calls','timestamp':__import__('time').time(),'tests':result.rows},indent=2))
    raise SystemExit(0 if result.wasSuccessful() else 1)
