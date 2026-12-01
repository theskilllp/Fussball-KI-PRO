import os,json,datetime,requests
from pathlib import Path
from engine import predict
LEAGUES={78:'Bundesliga',79:'2. Bundesliga',39:'Premier League',140:'La Liga',135:'Serie A',61:'Ligue 1',203:'Süper Lig',81:'DFB-Pokal',2:'Champions League',3:'Europa League',848:'Conference League'}
def run():
    key=os.environ.get('API_FOOTBALL_KEY'); assert key,'API-Schlüssel fehlt'
    now=datetime.datetime.now(datetime.timezone.utc); season=now.year-(now.month<7)
    def get(**params):
        r=requests.get('https://v3.football.api-sports.io/fixtures',headers={'x-apisports-key':key},params=params,timeout=60); r.raise_for_status(); d=r.json()
        if d.get('errors'): raise RuntimeError(str(d['errors']))
        return d['response']
    hist={}; upcoming=[]
    for league,name in LEAGUES.items():
        for year in range(season-2,season+1):
            rows=get(league=league,season=year)
            if not rows: raise RuntimeError(f'Keine Daten: {name} {year}')
            for f in rows:
                t=f['teams']; h=t['home']['id']; a=t['away']['id']; status=f['fixture']['status']['short']; date=f['fixture']['date']; fid=f['fixture']['id']; score=f['score']['fulltime']; x=score['home']; y=score['away']
                if status in ('FT','AET','PEN') and isinstance(x,int) and isinstance(y,int): hist[fid]=(date,h,a,x,y)
                elif status=='NS' and year==season and now<=datetime.datetime.fromisoformat(date)<=now+datetime.timedelta(days=7): upcoming.append((name,date,t,h,a))
    matches=[r[1:] for r in sorted(hist.values())]; out=[]
    for name,date,t,h,a in upcoming:
        p=predict(matches,h,a)
        if p: out.append(dict(league=name,date=date,home=t['home']['name'],away=t['away']['name'],logos=[t['home']['logo'],t['away']['logo']],tips=p[:5]))
    if not out: raise RuntimeError('Keine Prognosen verfügbar; alte Datei bleibt erhalten')
    tmp=Path('predictions.tmp'); tmp.write_text(json.dumps({'demo':False,'updated':now.isoformat(),'games':out})); tmp.replace('predictions.json')
if __name__=='__main__': run()
