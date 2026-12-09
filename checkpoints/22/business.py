"""Supplied mock airline. SQLite transactions make approved actions repeat-safe.
All names, fares, flights and payments are fictional. No airline API is contacted.
"""
import json
import sqlite3
import time
import uuid
from pathlib import Path

class Airline:
    def __init__(self, root):
        self.root = Path(root)
        self.path = self.root / 'state' / 'airline.sqlite'
        self.path.parent.mkdir(exist_ok=True)
        with self.connect() as db:
            db.execute('CREATE TABLE IF NOT EXISTS records (id TEXT PRIMARY KEY, body TEXT NOT NULL)')
            db.execute('CREATE TABLE IF NOT EXISTS quotes (id TEXT PRIMARY KEY, session TEXT, customer TEXT, body TEXT, approved INTEGER DEFAULT 0, result TEXT)')
            if not db.execute('SELECT 1 FROM records LIMIT 1').fetchone():
                fixtures = json.loads((self.root/'fixtures.json').read_text())
                for key, body in fixtures['bookings'].items():
                    self.save(db, key, body)
                self.save(db, '_flights', fixtures['flights'])
    def connect(self):
        return sqlite3.connect(self.path, timeout=10)
    def save(self, db, key, body):
        db.execute('INSERT OR REPLACE INTO records VALUES (?,?)', (key, json.dumps(body)))
    def read(self, db, key):
        row = db.execute('SELECT body FROM records WHERE id=?', (key,)).fetchone()
        return json.loads(row[0]) if row else None
    def owned(self, db, customer, reference):
        booking = self.read(db, reference.upper())
        if not booking or booking['customer'] != customer:
            raise ValueError('Booking not found for this demo passenger. Check the reference.')
        return booking
    def get_booking(self, customer, reference):
        if not reference.strip():
            return {'error': 'Please provide a booking reference.'}
        with self.connect() as db:
            return {'reference': reference.upper(), **self.owned(db, customer, reference)}
    def get_customer(self, customer):
        data=json.loads((self.root/'fixtures.json').read_text())
        return {'id': customer, **data['customers'][customer]}
    def flights(self):
        with self.connect() as db:
            return self.read(db, '_flights')
    def status(self, flight):
        return next((f for f in self.flights() if f['id']==flight), {'error':'Unknown flight'})
    def search(self, day='Sunday'):
        if (self.root/'state'/'timeout.flag').exists():
            raise TimeoutError('Simulated flight-search timeout')
        return [f for f in self.flights() if f['day'].lower()==day.lower() and f['seats']>0]
    def quote(self, customer, session, reference, kind, target=''):
        with self.connect() as db:
            booking=self.owned(db, customer, reference)
            if booking['status']!='confirmed':
                raise ValueError('Booking is not active.')
            if kind=='change':
                if booking['fare']!='Flex': raise ValueError('This fare cannot be changed. Escalate.')
                flight=next((f for f in self.read(db,'_flights') if f['id']==target and f['seats']>0),None)
                if not flight or flight['id']==booking['flight']: raise ValueError('Choose another available flight.')
                detail={'flight':flight, 'fee':20, 'fare_difference':max(0,flight['price']-booking['paid'])}
                detail['total']=detail['fee']+detail['fare_difference']
            elif kind=='meal':
                if reference.upper()!='ABC123':raise ValueError('Meal eligibility is not supplied for this booking.')
                if target not in ['vegetarian','child meal']:raise ValueError('Choose vegetarian or child meal.')
                detail={'meal':target,'total':0,'eligibility':'Fictional ABC123 fixture is more than 24 hours from departure.'}
            elif kind=='cancel':
                detail={'refund':max(0,booking['paid']-50) if booking['fare']=='Flex' else 0, 'fee':50 if booking['fare']=='Flex' else booking['paid']}
            elif kind=='update':
                if target not in ['18A','18B','22A','22C']: raise ValueError('Choose a supported demo seat: 18A, 18B, 22A, 22C.')
                detail={'seat':target, 'total':0}
            else: raise ValueError('Unknown action')
            q={'quote_id':uuid.uuid4().hex[:12], 'reference':reference.upper(),'kind':kind,'version':booking['version'],'expires':time.time()+300,'currency':'SGD',**detail}
            db.execute('INSERT INTO quotes(id,session,customer,body) VALUES (?,?,?,?)',(q['quote_id'],session,customer,json.dumps(q)))
            return {**q,'approval_required':True}
    def approve(self, customer, session, quote_id, accept):
        """Called ONLY by the explicit confirmation endpoint, never a model tool."""
        with self.connect() as db:
            row=db.execute('SELECT session,customer FROM quotes WHERE id=?',(quote_id,)).fetchone()
            if not row or row!=(session,customer): raise ValueError('Quote not found for this session.')
            db.execute('UPDATE quotes SET approved=? WHERE id=?', (1 if accept else -1,quote_id))
        return {'approved':accept,'quote_id':quote_id}
    def execute(self, customer, session, quote_id):
        with self.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            row=db.execute('SELECT session,customer,body,approved,result FROM quotes WHERE id=?',(quote_id,)).fetchone()
            if not row or row[:2]!=(session,customer): raise ValueError('Quote not found for this session.')
            if row[4]: return json.loads(row[4])  # Idempotent repeat: return saved result.
            q=json.loads(row[2])
            if row[3]!=1: raise ValueError('Explicit approval is required. Use the confirmation button.')
            if time.time()>q['expires']: raise ValueError('Quote expired. Request a fresh quote.')
            booking=self.owned(db,customer,q['reference'])
            if booking['version']!=q['version']: raise ValueError('Booking changed since quote. Request another quote.')
            if q['kind']=='change':
                flights=self.read(db,'_flights')
                flight=next(f for f in flights if f['id']==q['flight']['id'])
                if flight['seats']<1: raise ValueError('Flight is now full. Request another option.')
                if flight['price']!=q['flight']['price']: raise ValueError('Fare changed. Request a fresh quote.')
                flight['seats']-=1
                for old in flights:
                    if old['id']==booking['flight']: old['seats']+=1
                booking.update(flight=flight['id'],day=flight['day'],paid=flight['price'])
                self.save(db,'_flights',flights)
            elif q['kind']=='meal':
                result={'request_id':'MEAL-'+quote_id,'reference':q['reference'],'meal':q['meal'],
                        'status':'request saved','booking':booking}
                self.save(db,'_meal:'+quote_id,result)
                db.execute('UPDATE quotes SET result=? WHERE id=?',(json.dumps(result),quote_id))
                return result
            elif q['kind']=='cancel':
                booking['status']='cancelled'
                flights=self.read(db,'_flights')
                for old in flights:
                    if old['id']==booking['flight']:old['seats']+=1
                self.save(db,'_flights',flights)
            else: booking['seat']=q['seat']
            booking['version']+=1
            self.save(db,q['reference'],booking)
            result={'change_reference':'CHANGE-'+quote_id, 'booking':booking, 'reference':q['reference']}
            db.execute('UPDATE quotes SET result=? WHERE id=?',(json.dumps(result),quote_id))
            return result
