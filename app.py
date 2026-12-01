import streamlit as st,json,io,random
from pathlib import Path
from PIL import Image,ImageDraw
from engine import predict
st.set_page_config(page_title='Fußball-KI V8 PRO',page_icon='⚽',layout='centered')
st.title('⚽ Fußball-KI V8 PRO')
def demo():
    r=random.Random(42); m=[]
    for _ in range(100):
        h,a=r.sample(['Team A','Team B','Team C','Team D'],2); m.append((h,a,r.randrange(4),r.randrange(3)))
    return {'demo':True,'games':[dict(league='Testliga',home=h,away=a,tips=predict(m,h,a)[:5]) for h,a in [('Team A','Team B'),('Team C','Team D')]]}
d=json.loads(Path('predictions.json').read_text()) if Path('predictions.json').exists() else demo()
if d['demo']: st.info('DEMO – künstliche Testdaten, keine echten Spielprognosen.')
else: st.caption('Datenstand: '+d['updated'])
def ticket(games):
    im=Image.new('RGB',(480,100+len(games)*140),'#161616'); dr=ImageDraw.Draw(im); dr.rectangle((0,0,480,55),fill='#e60032'); dr.text((20,20),'FUSSBALL-KI | '+('DEMO' if d['demo'] else 'PROGNOSE'),fill='white')
    for i,g in enumerate(games):
        y=65+i*140; dr.rounded_rectangle((12,y,468,y+125),radius=10,fill='#292929'); dr.text((24,y+12),g['league'],fill='#ff6070'); dr.text((24,y+38),g['home']+' - '+g['away'],fill='white'); a,b,p=g['tips'][0]; dr.text((24,y+80),f'{a}:{b}   |   {p:.1%}',fill='white')
    buf=io.BytesIO(); im.save(buf,format='PNG'); return buf.getvalue()
a,b=st.tabs(['Einzelspiele','2er-Kombis']); games=d['games']
with a:
    for i,g in enumerate(games):
        with st.container(border=True):
            st.caption(g['league']); st.subheader(g['home']+' – '+g['away']); x,y,p=g['tips'][0]; st.metric('Wahrscheinlichstes Ergebnis',f'{x}:{y}',f'{p:.1%}',delta_color='off')
            for x,y,p in g['tips']: st.progress(p,text=f'{x}:{y}  ·  {p:.1%}')
            st.download_button('Tippschein speichern',ticket([g]),f'tipp-{i}.png',key=f'd{i}')
with b:
    if len(games)>=2:
        pair=sorted(games,key=lambda g:-g['tips'][0][2])[:2]; st.image(ticket(pair)); st.download_button('Kombischein speichern',ticket(pair),'kombischein.png'); st.caption('Zwei unterschiedliche Spiele; keine garantierte Trefferquote.')
    else: st.info('Zu wenige Spiele.')
