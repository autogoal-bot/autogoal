"""Todos los partidos de Primera desde 1993/94, en una lista facil de consultar."""
import csv,glob,re,datetime as dt,collections
import os
H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'hist','')      # los baja baja_datos.py
def _n(x):
    try: return int(float(x))
    except Exception: return None
def _f(x):
    for p in('%Y-%m-%d','%d/%m/%Y','%d/%m/%y'):
        try: return dt.datetime.strptime(x,p).date()
        except Exception: pass
P=[]
for r in glob.glob(H+'fd_[0-9][0-9][0-9][0-9].csv'):
    a=int(re.search(r'fd_(\d\d)',r).group(1)); a+=1900 if a>80 else 2000
    for x in csv.DictReader(open(r,encoding='utf-8-sig')):
        if x.get('FTHG') in('',None): continue
        g={k:_n(x.get(k)) for k in('FTHG','FTAG','HTHG','HTAG','HS','AS','HST','AST','HF','AF','HC','AC','HY','AY','HR','AR')}
        P.append({'t':a,'f':_f(x['Date']),'h':x['HomeTeam'],'a':x['AwayTeam'],'hora':x.get('Time'),**g})
P.sort(key=lambda p:(p['f'],p['h']))
TEMPS=sorted({p['t'] for p in P})
def lado(p,e):
    """(goles a favor, en contra, en casa, descanso a favor, descanso en contra)"""
    return (p['FTHG'],p['FTAG'],True,p['HTHG'],p['HTAG']) if p['h']==e else (p['FTAG'],p['FTHG'],False,p['HTAG'],p['HTHG'])
def de(e,filtro=lambda p:True): return [p for p in P if e in(p['h'],p['a']) and filtro(p)]
def vs(e,r,filtro=lambda p:True): return [p for p in de(e,filtro) if r in(p['h'],p['a'])]
def ved(ps,e):
    v=x=d=gf=gc=0
    for p in ps:
        a,b=lado(p,e)[:2]; gf+=a; gc+=b; v+=a>b; x+=a==b; d+=a<b
    return v,x,d,gf,gc
def victoria(t): return 2 if t<1995 else 3      # hasta 1994/95 la victoria valia dos puntos
def tabla(ps,tres=False):
    pts=collections.Counter();pj=collections.Counter();dg=collections.Counter();gf=collections.Counter()
    for p in ps:
        for e,a,b in((p['h'],p['FTHG'],p['FTAG']),(p['a'],p['FTAG'],p['FTHG'])):
            pts[e]+=(3 if tres else victoria(p['t']))*(a>b)+(a==b);pj[e]+=1;dg[e]+=a-b;gf[e]+=a
    return sorted(pts,key=lambda e:(-pts[e],-dg[e],-gf[e])),pts,pj
