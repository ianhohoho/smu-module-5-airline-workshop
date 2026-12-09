"""Deterministic checks for the integrated demo parts. No live model calls."""
from pathlib import Path
import tempfile,shutil,json
from business import Airline
from tools import Tools, get_airport_services, search_policy
from guardrails import redact

def main():
    root=Path(__file__).parent
    n=json.loads((root/'config.json').read_text())['checkpoint']
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp);shutil.copy(root/'fixtures.json',work/'fixtures.json')
        a=Airline(work)
        if n>=3:
            t=Tools(work,'alex','session',lambda e:None,['get_baggage_allowance'])
            assert t.call('get_baggage_allowance',{'booking_reference':'ABC123'})['checked_kg']==30
            assert 'error' in t.call('get_baggage_allowance',{'booking_reference':'NOPE00'})
            assert 'error' in Tools(work,'sam','session',lambda e:None,['get_baggage_allowance']).call('get_baggage_allowance',{'booking_reference':'ABC123'})
            print('PASS: baggage allowance, unknown reference and ownership')
        if n>=6:
            assert any(s['id']=='special-meals' for s in search_policy(root,'vegetarian special meal deadline')['sources'])
            assert search_policy(root,'Flex date change fee')['sources'][0]['id']=='fare-flex'
            print('PASS: meal and fare policy retrieval')
        if n>=8:
            assert get_airport_services('sin')['lounge']=='East Lounge'
            assert 'error' in get_airport_services('ZZZ')
            print('PASS: airport services and unavailable airport')
        if n>=12:
            before=a.get_booking('alex','ABC123')
            q=a.quote('alex','session','ABC123','meal','vegetarian')
            try:a.execute('alex','session',q['quote_id']);raise AssertionError('Unapproved save')
            except ValueError:pass
            a.approve('alex','session',q['quote_id'],False)
            try:a.execute('alex','session',q['quote_id']);raise AssertionError('Declined save')
            except ValueError:pass
            q=a.quote('alex','session','ABC123','meal','vegetarian')
            try:a.approve('alex','other-session',q['quote_id'],True);raise AssertionError('Cross-session approval')
            except ValueError:pass
            a.approve('alex','session',q['quote_id'],True)
            result=a.execute('alex','session',q['quote_id'])
            assert result==a.execute('alex','session',q['quote_id'])
            assert before==a.get_booking('alex','ABC123')
            with a.connect() as db:assert db.execute("SELECT count(*) FROM records WHERE id LIKE '_meal:%'").fetchone()[0]==1
            print('PASS: meal decline, approval, duplicate protection and unchanged booking')
        if n>=17:
            from context_benchmark import cases
            rows=cases(root);assert len(rows)==3
            for row in rows:
                assert len(row['full'])>len(row['selected'])
                assert row['full'][1]==row['selected'][1]
            print('PASS: benchmark variants preserve the same verified record')
        if n>=19:
            for value in ['+65 9123 4567','91234567','9123 4567']:assert redact(value)=='[PHONE]'
            assert redact({'nested':['alex@example.test','ABC123','SQ-DEMO-21']})=={'nested':['[EMAIL]','ABC123','SQ-DEMO-21']}
            print('PASS: phone/email masking and identifier preservation')

if __name__=='__main__':main()
