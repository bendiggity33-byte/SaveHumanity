import json
import sqlite3
from pathlib import Path

import pytest

try:
    from . import engine__sh78436f11dedde565 as e
    from . import model__sh78436f11dedde565 as m
    from . import render__sh78436f11dedde565 as r
except ImportError:
    import engine__sh78436f11dedde565 as e
    import model__sh78436f11dedde565 as m
    import render__sh78436f11dedde565 as r


TICKER = 'KXNBAGAME-26DEC26PHXDAL-PHX'


def game(start='2099-12-26T20:00:00Z', status=1):
    return {'game_id':'0022600444','date':'2026-12-26','league':'NBA','home':'Dallas Mavericks','away':'Phoenix Suns','home_code':'DAL','away_code':'PHX','start':start,'status':status,'sha256':'official','retrieved_at':m.utcnow()}


def stats():
    return {'Phoenix Suns':{'points_for':112,'points_against':113.6,'off_rating':114.6,'def_rating':115.8,'pace':97.56},'Dallas Mavericks':{'points_for':114.3,'points_against':111.9,'off_rating':115.5,'def_rating':113.1,'pace':98.97}}


def market(**extra):
    return {**m.normalize_market({'ticker':TICKER,'yes_bid_dollars':'0.44','yes_ask_dollars':'0.45','open_interest_fp':'1300.92','yes_bid_size_fp':'10','yes_ask_size_fp':'10'},m.utcnow(),source='kalshi_demo'), 'batch_sha256':'hash', **extra}


def context():
    return {'model':{'blend':.75,'disagreement':.02,'n':10000,'stderr':.004},'market':market(),'league':'NBA','bankroll':1000,'age_hours':{'market':0,'schedule':0,'stats':1,'injuries':1},'official_schedule':True,'official_stats':True,'market_provenance':True,'hca_pinned':True,'injury_known':True,'demo_only':True,'authenticated':True,'reconciled':True,'pregame':True,'duplicate':False,'daily_units':0,'exposure_after':.01}


def final(home=110, away=100, status=3):
    return {'game':{'gameId':'0022600444','gameStatus':status,'gameEt':'2026-12-26T20:00:00-05:00','homeTeam':{'teamCity':'Dallas','teamName':'Mavericks','teamTricode':'DAL','score':home,'periods':[{'period':i,'score':v} for i,v in enumerate([25,25,30,home-80],1)]},'awayTeam':{'teamCity':'Phoenix','teamName':'Suns','teamTricode':'PHX','score':away,'periods':[{'period':i,'score':v} for i,v in enumerate([25,25,25,away-75],1)]}}}


def test_quotes_do_not_invent_boundary_liquidity():
    q=m.quote({'yes_bid_dollars':'0','yes_ask_dollars':'1','yes_bid_size_fp':'0','yes_ask_size_fp':'0'})
    assert q['yes_bid'] is None and q['yes_ask'] is None and q['yes_mid'] is None and not q['two_sided']
    q=m.quote({'yes_bid_dollars':'0.25','yes_ask_dollars':'0.27','yes_bid_size_fp':'10','yes_ask_size_fp':'2'})
    assert q['spread']==.02 and q['two_sided']
    assert m.dollars({'yes_ask_cents':'45'},'yes_ask')==.45


def test_market_kinds_and_category_aliases():
    assert m.market_kind(TICKER)=='full_game'
    assert m.market_kind('KXNBA1QGAME-26DEC26PHXDAL-PHX')=='event'
    assert m.market_kind('KXNBAPTS-26DEC26PHXDAL-PHXDBOOKER15-20')=='player_prop'
    assert m.category('KXNCAAFGAME-26DEC26MINNUCF-UCF','NCAA-FB')=='NCAA Football'
    assert m.category('KXBTC-26DEC2717-T58249.99')=='Crypto'


def test_independent_math_hca_and_tiers():
    p=m.independent(stats()['Dallas Mavericks'],stats()['Phoenix Suns'],'NBA',.60)
    assert p['n']==10000 and 0<p['blend']<1 and p['hca_pinned'] and p['hca_points']>0
    assert m.home_rate([]) is None
    finals=[{'verified':True,'home_score':101,'away_score':99} for _ in range(18)]+[{'verified':True,'home_score':99,'away_score':101} for _ in range(12)]
    assert m.home_rate(finals)==.6
    assert m.units(.02,.06)['units']==1
    assert m.units(.05,.03)['units']==.5
    assert m.units(.10,.01)['units']==.25
    assert m.units(.02,-.01)['units']==0
    assert m.contracts(.25,10,.39)==6


def test_75_percent_minimum_hard_gates_and_pregame():
    gates, result=m.decision(context()); assert result['allowed'] and result['passed']==10
    ctx=context(); ctx['age_hours']['injuries']=13; ctx['injury_known']=False
    assert m.decision(ctx)[1]['passed']==9 and m.decision(ctx)[1]['allowed']
    ctx['market']['open_interest']=1
    assert m.decision(ctx)[1]['passed']==8 and m.decision(ctx)[1]['allowed']
    ctx['market']['yes_ask']=.74
    assert m.decision(ctx)[1]['allowed'] is False
    for key in ('authenticated','reconciled','pregame','official_schedule','hca_pinned'):
        ctx=context(); ctx[key]=False
        assert not m.decision(ctx)[1]['allowed']
    ctx=context(); ctx['duplicate']=True
    assert not m.decision(ctx)[1]['allowed']


def test_prop_screen_inclusive_and_parlay():
    assert m.prop_form([20,19,20,21,22,18,20,20,20,20],20)['hits']==8
    assert m.prop_form([{'value':20} for _ in range(9)]+[19],20)['qualified']
    assert m.prop_form([20 for _ in range(9)]+[19],20,False)['hits']==0
    assert m.prop_form([20]*9,20) is None
    assert m.parlay([.8,.7])=={'naive':pytest.approx(.56),'rho':None,'joint':None,'status':'rho_not_measured'}


def test_nba_html_parsers_and_game_links():
    html='''<table><tr><th>Match Up</th><th>PTS</th><th>REB</th><th>AST</th><th>3PM</th></tr><tr><td><a href="https://www.nba.com/game/0022600434/">Dec 23, 2026 - PHX vs. IND</a></td><td>26</td><td>2</td><td>1</td><td>2</td></tr><tr><td><a href="/game/phx-vs-min-0022600415/box-score">Dec 21, 2026 - PHX @ MIN</a></td><td>40</td><td>4</td><td>7</td><td>3</td></tr></table>'''
    logs=m.nba_player_logs(html)
    assert logs[0]['game_id']=='0022600434' and logs[0]['value']==26 and logs[0]['rebounds']==2
    assert logs[1]['game_id']=='0022600415' and logs[1]['value']==40
    career='''<table><tr><th>By Year</th><th>TEAM</th><th>GP</th><th>PTS</th><th>REB</th><th>AST</th></tr><tr><td>2026-27</td><td>PHX</td><td>30</td><td>26.5</td><td>3.0</td><td>5.0</td></tr></table>'''
    assert m.nba_player_career(career)[0]['ppg']==26.5
    team='''<table><tr><th>TEAM</th><th>GP</th><th>PTS</th></tr><tr><td>Dallas Mavericks</td><td>29</td><td>114.3</td></tr></table>'''
    assert m.nba_html(team,'traditional')['Dallas Mavericks']['points_for']==114.3


def test_nba_official_finals_schedule_and_aliases():
    parsed=m.nba_finals(final())[0]
    assert parsed['verified'] and parsed['home_score']==110 and sum(parsed['home_quarters'])==110
    mismatch=final(); mismatch['game']['homeTeam']['score']=111
    assert m.nba_finals(mismatch)==[]
    assert m.nba_finals(final(status=2))==[]
    assert m.match_nba('KXNBAGAME-26DEC26PHXDAL',[game()])['home_code']=='DAL'
    assert m.match_nba('KXNBAGAME-26DEC26PHODAL',[game()])['home_code']=='DAL'
    assert m.match_nba('KXNBAGAME-26DEC26PHXDAL',[game(),game()]) is None
    assert m.match_nba('KXNBAGAME-26DEC26PHXDAL',[game(),{**game(),'game_id':'other','league':'NFL'}])['league']=='NBA'
    assert m.injury_revision('Injury-Report_2026-12-26_04_00PM.pdf')=='2026-12-26T21:00:00Z'
    assert m.nba_season('2026-12-26')=='2026-27' and m.nba_season('2027-06-01')=='2026-27' and m.nba_season('2027-07-01')=='2027-28'


def test_exit_rules_and_jump_boundaries():
    assert m.exit_decision(.50,.25)['rule']=='HARD_STOP'
    assert m.exit_decision(.50,.40)['rule']=='STOP_LOSS'
    assert m.exit_decision(.50,.80)['rule']=='TAKE_PROFIT'
    assert m.exit_decision(.50,.55,.40)['rule']=='THESIS_INVALIDATED'
    assert m.exit_decision(.50,None)['action']=='HOLD' and m.exit_decision(.50,0)['action']=='HOLD'
    assert m.detect_jump({'ticker':'x','yes_mid':0,'two_sided':False},{'ticker':'x','yes_mid':.5,'two_sided':True}) is None
    assert m.detect_jump({'ticker':'x','yes_mid':.4,'two_sided':True},{'ticker':'x','yes_mid':.51,'two_sided':True})['delta']==.11


def test_order_v2_signing_and_no_post_retry():
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    key=Ed25519PrivateKey.generate(); pem=key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption()).decode(); calls=[]
    def transport(url,method,headers,body,timeout):
        calls.append((url,method,headers,json.loads(body) if body else None))
        if method=='POST': raise e.ApiError('uncertain',503)
        return 200,b'{"balance_dollars":"1000.00"}',{}
    client=e.Demo('key',pem,transport=transport)
    assert client.auth()['balance_usd']==1000
    assert 'KALSHI-ACCESS-SIGNATURE' in calls[-1][2]
    assert 'KALSHI-ACCESS-SIGNATURE' not in client.headers('GET','/markets',signed=False)
    with pytest.raises(e.ApiError): client.order(TICKER,'yes',2,.45,'client')
    assert len([c for c in calls if c[1]=='POST'])==1
    assert calls[-1][0].endswith('/portfolio/events/orders') and calls[-1][3]['side']=='bid' and calls[-1][3]['price']=='0.4500'
    assert 'external-api.demo.kalshi.co' in calls[-1][0]


def test_ledger_and_reconciliation_distinguish_fills(tmp_path):
    conn=e.connect(tmp_path/'state.sqlite3'); e.append(conn,'first',{'a':1}); e.append(conn,'second',{'b':2})
    assert e.chain(conn)['ok'] and e.chain(conn)['count']==2
    conn.execute("UPDATE ledger SET payload='tampered' WHERE seq=1"); conn.commit(); assert not e.chain(conn)['ok']
    conn=e.connect(tmp_path/'orders.sqlite3'); coid=m.order_id(m.STRATEGY,TICKER,'yes','2026-12-26')
    conn.execute('INSERT INTO orders VALUES(?,?,?,?,?,?)',(coid,TICKER,'resting',e.json_text({'client_order_id':coid,'ticker':TICKER}),m.utcnow(),m.utcnow())); conn.commit()
    class Client:
        def request(self,method,path,signed=False):
            if path.startswith('/portfolio/orders'): return {'orders':[{'client_order_id':coid,'ticker':TICKER,'order_id':'remote','status':'resting'}]}
            return {'fills':[{'order_id':'remote','count_fp':'2.00'}]}
    result=e.reconcile(conn,Client()); assert result['status']=='ok' and result['session_verified_fills']==1
    assert json.loads(conn.execute('SELECT payload FROM orders').fetchone()[0])['exchange_verified']


def test_reconciliation_truncation_fails_closed(tmp_path):
    conn=e.connect(tmp_path/'state.sqlite3')
    class Client:
        def request(self,method,path,signed=False):
            cursor='page'+str(path.count('cursor')+1)
            return {'orders':[],'fills':[],'cursor':cursor if 'cursor=' not in path else ('second' if 'page1' in path else ('third' if 'second' in path else None))}
    assert e.reconcile(conn,Client())['status']=='incomplete'


def test_evaluate_provenance_and_reconciliation(tmp_path):
    conn=e.connect(tmp_path/'state.sqlite3'); e.save_schedule(conn,[game()],{'url':'https://www.nba.com','sha256':'hash','retrieved_at':m.utcnow()})
    e.save_finals(conn,final(),{'url':'https://www.nba.com','sha256':'hash','retrieved_at':m.utcnow()})
    feeds={'injury':{'sha256':'hash','text_extracted':True,'revision_time':m.utcnow()}}
    result=list(e.evaluate(conn,[market()],stats(),feeds,{'authenticated':True,'balance_usd':1000},'2026-12-26',stats_provenance={'traditional':{'retrieved_at':m.utcnow()},'opponent':{'retrieved_at':m.utcnow()},'advanced':{'retrieved_at':m.utcnow()}},reconciled=True))[0]
    assert not result['allowed'] and result['hca_sample']==1 and 'fewer than 30' in result['reason']
    assert next(g for g in result['gates'] if g['name']=='PROVENANCE')['passed'] is False


def test_snapshot_is_read_only_and_renderer(tmp_path):
    snapshot=e.build_snapshot(date='2026-12-26'); assert snapshot['summary']['canonical_trade_records']>=10
    data=r.render(snapshot,tmp_path)
    assert data['summary']['session_orders']==0 and data['displayed_market_count']>0
    assert (tmp_path/'index.html').exists() and (tmp_path/'daily_slate__sh78436f11dedde565.json').exists() and (tmp_path/'trade_analysis__sh78436f11dedde565.md').exists()
    html=(tmp_path/'index.html').read_text(); assert 'Projections are separate from bets' in html and 'Canonical trades (not session orders)' in html
    assert 'KXNBAGAME-26DEC26PHXDAL-PHX' in html
    assert json.loads((tmp_path/'daily_slate__sh78436f11dedde565.json').read_text())['summary']['session_verified_fills']==0
    assert data['projections'][0]['executable'] is False and data['projections'][0]['model']['hca_pinned'] is False


def test_place_dedupes_and_rejects_wrong_strategy(tmp_path):
    conn=e.connect(tmp_path/'state.sqlite3'); calls=[]
    class Client:
        def order(self,*args,**kwargs):
            calls.append((args,kwargs)); return {'order':{'order_id':'remote','status':'resting'}}
    signal={'allowed':True,'strategy':m.STRATEGY,'ticker':TICKER,'event_date':'2026-12-26','schedule':game(),'units':.25,'unit_usd':10,'price':.45}
    assert e.place(conn,Client(),{**signal,'strategy':'other'}) is None
    assert e.place(conn,Client(),{**signal,'schedule':game(status=2)}) is None
    assert e.place(conn,Client(),signal)['exchange_verified'] is True
    assert e.place(conn,Client(),signal) is None and len(calls)==1


def test_settlement_requires_official_final_and_tracks_conflict(tmp_path):
    conn=e.connect(tmp_path/'state.sqlite3'); coid=m.order_id(m.STRATEGY,TICKER,'yes','2026-12-26')
    conn.execute('INSERT INTO orders VALUES(?,?,?,?,?,?)',(coid,TICKER,'resting',e.json_text({'client_order_id':coid,'ticker':TICKER}),m.utcnow(),m.utcnow())); conn.commit()
    e.save_finals(conn,final(),{'url':'https://www.nba.com','sha256':'hash','retrieved_at':m.utcnow()})
    e.settle(conn,[market(result='yes')])
    row=json.loads(conn.execute('SELECT payload FROM orders').fetchone()[0]); assert row['outcome']=='no' and row['market_result_conflict'] and row['settlement_verified']
    e.settle(conn,[market(result='yes')]); assert conn.execute("SELECT COUNT(*) FROM ledger WHERE kind='settlement'").fetchone()[0]==1


def test_injury_revision_diff(monkeypatch,tmp_path):
    conn=e.connect(tmp_path/'state.sqlite3'); root=tmp_path/'raw'; root.mkdir(); path=root/'injury.pdf'; path.write_bytes(b'%PDF mock')
    url='https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-12-26_04_00PM.pdf'
    def fake_public(request,conn=None,kind='public',timeout=8):
        if kind=='injury_index': return f'<a href="{url}">report</a>',{'url':request,'status':'ok','retrieved_at':m.utcnow()}
        return {'format':'pdf'},{'url':request,'status':'ok','retrieved_at':m.utcnow(),'sha256':'new-hash','path':str(path)}
    monkeypatch.setattr(e,'public',fake_public); monkeypatch.setattr(e,'pdf_text',lambda path:'new text')
    conn.execute('INSERT INTO injuries VALUES(?,?,?,?,?,?,?)',('old','2026-12-26T20:45:00Z',m.utcnow(),'old-hash','https://example.com',None,e.json_text({'text':'old text'}))); conn.commit()
    result=e.injury_history(conn,'2026-12-26'); assert result['revision_time']=='2026-12-26T21:00:00Z' and result['text_extracted'] and result['diff_id']
    assert conn.execute('SELECT COUNT(*) FROM injury_diffs').fetchone()[0]==1


def test_exit_sells_only_verified_partial_fill(tmp_path):
    conn=e.connect(tmp_path/'state.sqlite3'); coid=m.order_id(m.STRATEGY,TICKER,'yes','2026-12-26')
    obj={'client_order_id':coid,'ticker':TICKER,'count':10,'price':.50,'fill_verified':True,'fills':[{'count_fp':'2.00'}],'exchange_order_id':'remote','signal':{'event_date':'2026-12-26'}}
    conn.execute('INSERT INTO orders VALUES(?,?,?,?,?,?)',(coid,TICKER,'resting',e.json_text(obj),m.utcnow(),m.utcnow())); conn.commit(); calls=[]
    class Client:
        def order(self,ticker,side,count,price,coid,action='buy'):
            calls.append((ticker,side,count,price,action)); return {'order':{'order_id':'exit','status':'resting'}}
    out=e.manage_exits(conn,Client(),[market(yes_bid=.25,yes_ask=.26,spread=.01,two_sided=True)],[{'ticker':TICKER,'model':{'blend':.75}}])
    assert out[0]['rule']=='HARD_STOP' and calls==[(TICKER,'yes',2,.25,'sell')]
