import streamlit as st
import pandas as pd
import numpy as np
import requests
import plotly.graph_objects as go
from datetime import datetime, timedelta

st.set_page_config(page_title="Delhi Air", page_icon="😮‍💨", layout="wide")

# ── HARDCODED TOKEN — replace with your real WAQI token before deploying ──────
WAQI_TOKEN = st.secrets["WAQI_TOKEN"]  # Get free token: https://aqicn.org/api/

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=IBM+Plex+Mono:wght@300;400;600&family=DM+Sans:wght@300;400;500;600&display=swap');

html,body{background:#f5f4f0!important;}
[data-testid="stApp"],[data-testid="stAppViewContainer"]{background:#f5f4f0!important;color:#1a1a1a!important;}
[data-testid="stHeader"]{background:transparent!important;border:none!important;}
.main .block-container{padding:2rem 2.5rem!important;max-width:1400px!important;}
#MainMenu,footer,.stDeployButton{display:none!important;}
[data-testid="stSidebar"]{display:none!important;}
*{-webkit-font-smoothing:antialiased;}

input,textarea{background:#fff!important;border:1px solid #ddddd8!important;color:#1a1a1a!important;font-family:'IBM Plex Mono',monospace!important;font-size:.78rem!important;border-radius:5px!important;}
input::placeholder{color:#b0b0b0!important;}
input:focus{border-color:#f59e0b80!important;outline:none!important;box-shadow:0 0 0 2px #f59e0b20!important;}

[data-testid="stWidgetLabel"] p,[data-testid="stWidgetLabel"] label,label{
    font-family:'IBM Plex Mono',monospace!important;font-size:.6rem!important;
    letter-spacing:.16em!important;text-transform:uppercase!important;color:#8a8a8a!important;}

[data-testid="stSelectbox"] > div > div{background:#fff!important;border:1px solid #ddddd8!important;border-radius:5px!important;}
[data-testid="stSelectbox"] > div > div > div{color:#3a3a3a!important;font-family:'IBM Plex Mono',monospace!important;font-size:.72rem!important;}
[data-testid="stSelectbox"] svg{fill:#9ca3af!important;}

[data-testid="stSlider"] div[data-baseweb="slider"] div{background:#e0e0dc!important;}
[data-testid="stSlider"] div[role="slider"]{background:#f59e0b!important;border:2px solid #f5f4f0!important;box-shadow:0 0 0 3px #f59e0b30!important;}
[data-testid="stSlider"] p{color:#f59e0b!important;font-family:'IBM Plex Mono',monospace!important;font-size:.7rem!important;font-weight:600!important;}

[data-testid="stExpander"]{background:#fff!important;border:1px solid #e5e5e0!important;border-radius:8px!important;}
[data-testid="stExpander"] summary{color:#6b7280!important;font-family:'IBM Plex Mono',monospace!important;font-size:.65rem!important;letter-spacing:.15em!important;text-transform:uppercase!important;}
[data-testid="stExpander"] summary:hover{color:#1a1a1a!important;}
[data-testid="stExpander"] summary svg{fill:#9ca3af!important;}
[data-testid="stExpander"] .stMarkdown p{color:#4b5563!important;font-size:.8rem!important;line-height:1.7!important;}

[data-testid="stTabs"] [data-baseweb="tab-list"]{background:transparent!important;border-bottom:1px solid #ddddd8!important;gap:.5rem!important;}
button[data-baseweb="tab"]{background:transparent!important;color:#9ca3af!important;font-family:'IBM Plex Mono',monospace!important;font-size:.63rem!important;letter-spacing:.18em!important;text-transform:uppercase!important;border:none!important;border-bottom:2px solid transparent!important;padding:.6rem 1rem!important;transition:color .15s!important;}
button[data-baseweb="tab"]:hover{color:#4b5563!important;}
button[data-baseweb="tab"][aria-selected="true"]{color:#d97706!important;border-bottom:2px solid #d97706!important;}

[data-testid="stMetric"]{background:#fff!important;border:1px solid #e5e5e0!important;border-radius:10px!important;padding:1.1rem!important;box-shadow:0 1px 4px rgba(0,0,0,.04)!important;}
[data-testid="stMetricValue"]{font-family:'Bebas Neue',sans-serif!important;font-size:2rem!important;color:#d97706!important;line-height:1!important;}
[data-testid="stMetricLabel"] p{font-family:'IBM Plex Mono',monospace!important;font-size:.58rem!important;letter-spacing:.18em!important;text-transform:uppercase!important;color:#9ca3af!important;}

h1,h2,h3,h4{font-family:'Bebas Neue',sans-serif!important;letter-spacing:.07em!important;color:#1a1a1a!important;}
p,li{font-family:'DM Sans',sans-serif!important;color:#4b5563!important;}
[data-testid="stCaptionContainer"] p{font-family:'IBM Plex Mono',monospace!important;font-size:.6rem!important;color:#9ca3af!important;}

::-webkit-scrollbar{width:3px;height:3px;}
::-webkit-scrollbar-track{background:#eeede9;}
::-webkit-scrollbar-thumb{background:#d0cfc9;border-radius:2px;}

.bnum{font-family:'Bebas Neue',sans-serif;font-size:9rem;line-height:.8;letter-spacing:-.01em;}
.blbl{font-family:'IBM Plex Mono',monospace;font-size:.58rem;letter-spacing:.38em;color:#b0afa8;text-transform:uppercase;margin-top:.5rem;}
.card{background:#fff;border:1px solid #e5e5e0;border-radius:10px;padding:1.3rem;box-shadow:0 1px 4px rgba(0,0,0,.04);}
.cnum{font-family:'Bebas Neue',sans-serif;font-size:2.6rem;line-height:1;}
.clbl{font-family:'IBM Plex Mono',monospace;font-size:.56rem;letter-spacing:.28em;color:#a8a8a0;text-transform:uppercase;margin-bottom:.2rem;}
.cdesc{font-size:.76rem;color:#6b7280;margin-top:.3rem;line-height:1.5;font-family:'DM Sans',sans-serif;}
.pill{display:inline-block;padding:.12rem .65rem;border-radius:3px;font-family:'IBM Plex Mono',monospace;font-size:.56rem;font-weight:600;letter-spacing:.08em;}
.divider{border:none!important;border-top:1px solid #e5e5e0!important;margin:2rem 0!important;}
.sh{font-family:'Bebas Neue',sans-serif;font-size:1.5rem;letter-spacing:.1em;color:#1a1a1a;border-bottom:2px solid #f0efe9;padding-bottom:.35rem;margin-bottom:1.2rem;}
.alert{border-left:3px solid;border-radius:0 8px 8px 0;padding:.8rem 1.1rem;margin:.8rem 0;font-size:.8rem;line-height:1.6;font-family:'DM Sans',sans-serif;}
.ar{border-color:#ef4444;background:rgba(239,68,68,.07);color:#991b1b;}
.ay{border-color:#f59e0b;background:rgba(245,158,11,.07);color:#78350f;}
.ag{border-color:#22c55e;background:rgba(34,197,94,.07);color:#14532d;}
</style>""", unsafe_allow_html=True)

# ── CONSTANTS ─────────────────────────────────────────────────────────────────
MONTHLY_PM25 = {1:180,2:160,3:100,4:80,5:90,6:95,7:45,8:40,9:55,10:130,11:200,12:190}
HOURLY = {
    'winter': [185,190,188,180,165,150,160,195,210,200,190,185,180,175,170,165,165,175,195,220,235,230,215,200],
    'spring': [75,72,70,68,65,60,65,85,95,90,85,82,80,78,75,73,73,78,90,100,105,100,90,82],
    'summer': [88,85,82,80,78,75,80,100,110,105,100,98,95,95,95,92,92,98,110,120,125,120,108,96],
    'monsoon':[38,36,35,34,33,32,34,42,48,46,44,43,42,42,42,41,41,43,50,55,58,55,48,42],
    'postmon':[125,128,130,128,120,112,115,145,160,155,148,142,138,135,132,130,130,138,155,175,185,180,165,145],
}

def month_season(m):
    if m in [11,12,1,2]: return 'winter'
    if m in [3,4]: return 'spring'
    if m in [5,6]: return 'summer'
    if m in [7,8,9]: return 'monsoon'
    return 'postmon'

AREAS=["Anand Vihar","Dwarka","ITO","Jahangirpuri","Lodhi Road","Mandir Marg","Punjabi Bagh","RK Puram","Rohini","Vasant Kunj"]
AREA_STATION_KW={a:a for a in AREAS}

_mv=[MONTHLY_PM25[m] for m in range(1,13)]
_bs=min(range(12),key=lambda i:(_mv[i]+_mv[(i+1)%12]+_mv[(i+2)%12])/3)
_mn=['JAN','FEB','MAR','APR','MAY','JUN','JUL','AUG','SEP','OCT','NOV','DEC']
BEST_SEASON_STR=f"{_mn[_bs]} – {_mn[(_bs+2)%12]}"

# ── HELPERS ───────────────────────────────────────────────────────────────────
def aqi_to_pm25(aqi):
    for lo,hi,clo,chi in [(0,50,0,12),(51,100,12.1,35.4),(101,150,35.5,55.4),
                           (151,200,55.5,150.4),(201,300,150.5,250.4),(301,500,250.5,500)]:
        if lo<=aqi<=hi: return round(((chi-clo)/(hi-lo))*(aqi-lo)+clo,1)
    return 500.0

def pm25_col(v):
    if v<=12: return '#16a34a'
    if v<=35: return '#ca8a04'
    if v<=55: return '#ea580c'
    if v<=150: return '#dc2626'
    if v<=250: return '#9333ea'
    return '#881337'

def aqi_col(a):
    if a<=50: return '#16a34a'
    if a<=100: return '#ca8a04'
    if a<=150: return '#ea580c'
    if a<=200: return '#dc2626'
    if a<=300: return '#9333ea'
    return '#881337'

def aqi_lbl(a):
    if a<=50: return 'GOOD'
    if a<=100: return 'MODERATE'
    if a<=150: return 'SENSITIVE'
    if a<=200: return 'UNHEALTHY'
    if a<=300: return 'VERY UNHEALTHY'
    return 'HAZARDOUS'

def pl(**kw):
    ax=dict(gridcolor='#f0efe9',linecolor='#e5e5e0',tickcolor='#d5d4cf',tickfont=dict(size=9,color='#9ca3af'))
    base=dict(paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',
              font=dict(family='IBM Plex Mono',color='#9ca3af',size=10),
              margin=dict(l=10,r=10,t=40,b=10),xaxis=dict(**ax),yaxis=dict(**ax))
    base.update(kw); return base

def station_pm25_for(neighbourhood,stations):
    kw=AREA_STATION_KW.get(neighbourhood,"")
    for s in stations:
        if kw.lower() in s.get('station',{}).get('name','').lower():
            try:
                a=float(s['aqi'])
                if a>0: return aqi_to_pm25(int(a))
            except: pass
    return None

# ── API ───────────────────────────────────────────────────────────────────────
@st.cache_data(ttl=1800)
def city_aqi(tok):
    try:
        r=requests.get(f"https://api.waqi.info/feed/delhi/?token={tok}",timeout=8)
        d=r.json(); return d['data'] if d['status']=='ok' else None
    except: return None

@st.cache_data(ttl=1800)
def all_stations(tok):
    try:
        r=requests.get(f"https://api.waqi.info/map/bounds/?token={tok}&latlng=28.40,76.83,28.88,77.37",timeout=10)
        d=r.json(); return d['data'] if d['status']=='ok' else []
    except: return []

@st.cache_data(ttl=86400,show_spinner="Fetching historical data…")
def openaq_hist():
    dto=datetime.utcnow(); dfr=dto-timedelta(days=75)
    try:
        lr=requests.get("https://api.openaq.org/v2/locations",
            params={"city":"Delhi","country":"IN","parameter":"pm25","limit":3},timeout=15)
        locs=lr.json().get('results',[])
        if not locs: return pd.DataFrame()
        lid=locs[0]['id']
        r=requests.get("https://api.openaq.org/v2/measurements",
            params={"location_id":lid,"parameter":"pm25",
                    "date_from":dfr.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "date_to":dto.strftime("%Y-%m-%dT%H:%M:%SZ"),"limit":10000},timeout=30)
        res=r.json().get('results',[])
        if not res: return pd.DataFrame()
        return pd.DataFrame([{'dt':pd.to_datetime(x['date']['utc']),'pm25':x['value']}
                              for x in res if x.get('value') and x['value']>0])
    except: return pd.DataFrame()

def synth_hist():
    dates=pd.date_range(end=datetime.now(),periods=75,freq='D')
    vals=[max(5,MONTHLY_PM25.get(d.month,90)+np.random.normal(0,MONTHLY_PM25.get(d.month,90)*0.18)) for d in dates]
    return pd.DataFrame({'dt':dates,'pm25':vals})

# ── FETCH ─────────────────────────────────────────────────────────────────────
with st.spinner(""):
    cd=city_aqi(WAQI_TOKEN)
    stations=all_stations(WAQI_TOKEN)

if not cd:
    st.error("Could not fetch Delhi AQI data. Replace WAQI_TOKEN in source code with a real token from aqicn.org/api/")
    st.stop()

cur_aqi=int(cd.get('aqi',0))
cur_pm25=aqi_to_pm25(cur_aqi)
cigs_today=round(cur_pm25/22,2)
updated=cd.get('time',{}).get('s','–')
ac=aqi_col(cur_aqi)

# ── TOP NAV ───────────────────────────────────────────────────────────────────
st.markdown("""<div style='display:flex;align-items:center;justify-content:space-between;margin-bottom:1.5rem;padding-bottom:1rem;border-bottom:1px solid #e5e5e0;'>
  <div style='font-family:Bebas Neue,sans-serif;font-size:1.6rem;letter-spacing:.12em;color:#1a1a1a;'>
    😮‍💨 DELHI AIR
  </div>
  <div style='font-family:IBM Plex Mono,monospace;font-size:.52rem;color:#b0afa8;letter-spacing:.1em;text-transform:uppercase;'>
    What It's Actually Costing You &nbsp;·&nbsp; WAQI · OpenAQ · CPCB · WHO
  </div>
</div>""",unsafe_allow_html=True)

# ── HERO SECTION ─────────────────────────────────────────────────────────────
st.markdown(f"""
<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:0;margin-bottom:2rem;border:1px solid #e5e5e0;border-radius:12px;overflow:hidden;background:#fff;box-shadow:0 1px 4px rgba(0,0,0,.04);">
  <div style="padding:1.6rem 1.8rem;border-right:1px solid #f0efe9;">
    <div style="font-family:'IBM Plex Mono',monospace;font-size:.52rem;letter-spacing:.3em;color:#b0afa8;text-transform:uppercase;margin-bottom:.6rem;">What is this?</div>
    <div style="font-family:'Bebas Neue',sans-serif;font-size:1.55rem;letter-spacing:.06em;color:#1a1a1a;line-height:1.15;margin-bottom:.5rem;">Delhi's air,<br>translated into<br>something real.</div>
    <div style="font-family:'DM Sans',sans-serif;font-size:.78rem;color:#6b7280;line-height:1.6;">AQI numbers mean nothing. Cigarettes do. Enter your area and lifestyle — we'll show you what Delhi air is actually costing you.</div>
  </div>
  <div style="padding:1.6rem 1.8rem;border-right:1px solid #f0efe9;">
    <div style="font-family:'IBM Plex Mono',monospace;font-size:.52rem;letter-spacing:.3em;color:#b0afa8;text-transform:uppercase;margin-bottom:.6rem;">How it works</div>
    <div style="display:flex;flex-direction:column;gap:.65rem;margin-top:.2rem;">
      <div style="display:flex;align-items:flex-start;gap:.7rem;">
        <span style="font-family:'Bebas Neue',sans-serif;font-size:1.1rem;color:{ac};line-height:1;flex-shrink:0;">01</span>
        <span style="font-family:'DM Sans',sans-serif;font-size:.76rem;color:#6b7280;line-height:1.5;">Live AQI pulled from WAQI stations across Delhi — updated every 30 min.</span>
      </div>
      <div style="display:flex;align-items:flex-start;gap:.7rem;">
        <span style="font-family:'Bebas Neue',sans-serif;font-size:1.1rem;color:{ac};line-height:1;flex-shrink:0;">02</span>
        <span style="font-family:'DM Sans',sans-serif;font-size:.76rem;color:#6b7280;line-height:1.5;">PM2.5 converted to cigarette equivalents using Berkeley Earth's formula.</span>
      </div>
      <div style="display:flex;align-items:flex-start;gap:.7rem;">
        <span style="font-family:'Bebas Neue',sans-serif;font-size:1.1rem;color:{ac};line-height:1;flex-shrink:0;">03</span>
        <span style="font-family:'DM Sans',sans-serif;font-size:.76rem;color:#6b7280;line-height:1.5;">Your personal exposure calculated from area data, time outdoors, and years lived here.</span>
      </div>
    </div>
  </div>
  <div style="padding:1.6rem 1.8rem;background:#fafaf8;">
    <div style="font-family:'IBM Plex Mono',monospace;font-size:.52rem;letter-spacing:.3em;color:#b0afa8;text-transform:uppercase;margin-bottom:.6rem;">The uncomfortable truth</div>
    <div style="font-family:'DM Sans',sans-serif;font-size:.76rem;color:#6b7280;line-height:1.65;">India calls AQI 0–100 <span style="color:#ca8a04;font-weight:600;">"Good to Moderate"</span>.<br>WHO calls anything above 15 µg/m³ PM2.5 <span style="color:#dc2626;font-weight:600;">unsafe</span>.<br><br>Delhi has never met WHO standards in winter. Not once. This tool shows you what that gap means for your body — not just a number on a scale.</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── INLINE PROFILE INPUTS ─────────────────────────────────────────────────────
pc1,pc2,pc3=st.columns([2,1,1])
with pc1:
    neighbourhood=st.selectbox("Your Area in Delhi",AREAS)
with pc2:
    years=st.slider("Years in Delhi",1,30,5)
with pc3:
    hours_out=st.slider("Hours outdoors / day",0,12,2)

st.markdown('<hr class="divider" style="margin-top:.5rem;">',unsafe_allow_html=True)

# ── COMPUTED STATS ────────────────────────────────────────────────────────────
outdoor_f=min(hours_out/24,1.); indoor_f=1-outdoor_f
ann_avg=np.mean(list(MONTHLY_PM25.values()))
nbhd_pm25=station_pm25_for(neighbourhood,stations)
area_pm25=nbhd_pm25 if nbhd_pm25 is not None else ann_avg
pers_pm25=(outdoor_f+indoor_f*0.5)*area_pm25
area_label=neighbourhood if nbhd_pm25 is not None else f"{neighbourhood} (city avg)"
lifetime_cigs=int((pers_pm25-5)*365*years/22)
who_safe=cur_pm25<=15; ind_safe=cur_pm25<=60
wc='#16a34a' if who_safe else '#dc2626'
ic='#16a34a' if ind_safe else '#dc2626'
safe_h=sum(1 for v in HOURLY[month_season(datetime.now().month)] if v<=50)
life_mo=round(years*2.5,1)
excess_d=max(0,pers_pm25-5)
cigs_d=round(excess_d/22,2)
cigs_y=int(excess_d*365/22)
cigs_l=int(excess_d*365*years/22)

# ── HERO ──────────────────────────────────────────────────────────────────────
h1,h2=st.columns([1,1.4],gap="large")
with h1:
    st.markdown(f"""
    <div class="blbl">DELHI · NOW</div>
    <div class="bnum" style="color:{ac}">{cur_aqi}</div>
    <div class="blbl">AIR QUALITY INDEX</div>
    <div style="margin-top:1.1rem;display:flex;align-items:center;gap:.8rem;">
      <span class="pill" style="background:{ac}18;color:{ac};border:1px solid {ac}40;">{aqi_lbl(cur_aqi)}</span>
      <span style="font-family:IBM Plex Mono,monospace;font-size:.56rem;color:#b0afa8;">{updated}</span>
    </div>""",unsafe_allow_html=True)

with h2:
    a,b=st.columns(2); c,d=st.columns(2)
    a.markdown(f"""<div class="card">
        <div class="clbl">Cigarettes — Today</div>
        <div class="cnum" style="color:#dc2626">{cigs_today}</div>
        <div class="cdesc">Passive smoking equiv from breathing today's Delhi air.</div></div>""",unsafe_allow_html=True)
    b.markdown(f"""<div class="card">
        <div class="clbl">PM2.5 Now</div>
        <div class="cnum" style="color:#d97706">{cur_pm25}<span style="font-size:.85rem;color:#c0bfb8"> µg/m³</span></div>
        <div style="margin-top:.5rem;display:flex;gap:.4rem;">
          <span class="pill" style="background:{ic}15;color:{ic};border:1px solid {ic}35;font-size:.5rem;">IND {'OK' if ind_safe else 'OVER'}</span>
          <span class="pill" style="background:{wc}15;color:{wc};border:1px solid {wc}35;font-size:.5rem;">WHO {'OK' if who_safe else 'OVER'}</span>
        </div></div>""",unsafe_allow_html=True)
    c.markdown(f"""<div class="card">
        <div class="clbl">Lifetime ({years}y in {neighbourhood})</div>
        <div class="cnum" style="color:#9333ea">{lifetime_cigs:,}</div>
        <div class="cdesc">Passive cigs vs growing up in clean air (5 µg/m³).</div></div>""",unsafe_allow_html=True)
    d.markdown(f"""<div class="card">
        <div class="clbl">WHO-Safe Hrs Today</div>
        <div class="cnum" style="color:#16a34a">{safe_h}</div>
        <div class="cdesc">Est. hours with AQI ≤ 50 this month.</div></div>""",unsafe_allow_html=True)

st.markdown('<hr class="divider">',unsafe_allow_html=True)

# ── TODAY'S RECOMMENDATION ────────────────────────────────────────────────────
def _rec(aqi):
    if aqi<=50:  return('#16a34a','ag','AIR IS GOOD — GO OUTSIDE','Exercise freely outdoors.','No mask needed.','Open windows freely.')
    if aqi<=100: return('#ca8a04','ay','MODERATE — SENSITIVE GROUPS TAKE CARE','Light outdoor activity fine for most.','Optional for sensitive groups.','Fine to open windows.')
    if aqi<=150: return('#ea580c','ay','SENSITIVE — LIMIT LONG OUTDOOR STAYS','Keep outdoor workouts under 30 min.','N95 recommended for sensitive groups.','Limit open windows.')
    if aqi<=200: return('#dc2626','ar','UNHEALTHY — STAY INDOORS IF POSSIBLE','Skip outdoor exercise today.','N95 mask if going outside.','Keep windows closed.')
    if aqi<=300: return('#9333ea','ar','VERY UNHEALTHY — AVOID OUTDOORS','No outdoor exercise.','N95 mandatory outside.','Seal gaps. Air purifier on max.')
    return('#881337','ar','HAZARDOUS — EMERGENCY AIR QUALITY','Stay indoors. Health emergency.','N95 essential even briefly outside.','Do not open windows.')

_bc,_cls,_hl,_ex,_mk,_wn=_rec(cur_aqi)
st.markdown(f"""<div class="card" style="border-color:{_bc}35;border-left:4px solid {_bc};margin-bottom:1rem;">
  <div style="font-family:'Bebas Neue',sans-serif;font-size:1.4rem;letter-spacing:.08em;color:{_bc};margin-bottom:.7rem;">{_hl}</div>
  <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:.6rem;">
    <div class="alert {_cls}" style="margin:0;font-size:.74rem;"><strong style="font-family:'IBM Plex Mono',monospace;font-size:.52rem;letter-spacing:.15em;display:block;margin-bottom:.25rem;opacity:.7;">EXERCISE</strong>{_ex}</div>
    <div class="alert {_cls}" style="margin:0;font-size:.74rem;"><strong style="font-family:'IBM Plex Mono',monospace;font-size:.52rem;letter-spacing:.15em;display:block;margin-bottom:.25rem;opacity:.7;">MASK</strong>{_mk}</div>
    <div class="alert {_cls}" style="margin:0;font-size:.74rem;"><strong style="font-family:'IBM Plex Mono',monospace;font-size:.52rem;letter-spacing:.15em;display:block;margin-bottom:.25rem;opacity:.7;">WINDOWS</strong>{_wn}</div>
  </div>
</div>""",unsafe_allow_html=True)

# ── SHARE CARD ────────────────────────────────────────────────────────────────
share_text=(
    f"I've passively smoked ~{lifetime_cigs:,} cigarettes living {years} years in {neighbourhood}, Delhi. "
    f"Today's AQI is {cur_aqi} ({aqi_lbl(cur_aqi).title()}) — that's {cigs_today} cigs just from today's air. "
    f"Check your own Delhi air cost → delhi-air.streamlit.app"
)
# escape for JS string
share_js=share_text.replace("'","\\'")
st.markdown(f"""<div style="background:#1a1a1a;border-radius:10px;padding:1.2rem 1.5rem;margin-top:.5rem;">
  <div style="display:flex;align-items:flex-start;justify-content:space-between;gap:1.5rem;">
    <div style="flex:1;">
      <div style="font-family:'IBM Plex Mono',monospace;font-size:.52rem;letter-spacing:.28em;color:#555;text-transform:uppercase;margin-bottom:.5rem;">📤 Share Your Stats</div>
      <div id="share-text-dair" style="font-family:'DM Sans',sans-serif;font-size:.82rem;color:#aaa;line-height:1.6;">{share_text}</div>
    </div>
    <div style="flex-shrink:0;margin-top:.2rem;">
      <button onclick="navigator.clipboard.writeText('{share_js}').then(()=>{{this.textContent='COPIED ✓';this.style.background='#16a34a';setTimeout(()=>{{this.textContent='COPY';this.style.background='#333'}},2000)}})"
        style="background:#333;color:#e0e0e0;border:none;border-radius:5px;padding:.45rem 1.1rem;font-family:'IBM Plex Mono',monospace;font-size:.6rem;letter-spacing:.16em;text-transform:uppercase;cursor:pointer;">
        COPY
      </button>
    </div>
  </div>
</div>""",unsafe_allow_html=True)

st.markdown('<hr class="divider">',unsafe_allow_html=True)

# ── TABS ──────────────────────────────────────────────────────────────────────
t1,t2,t3,t4,t5=st.tabs(["📅  CALENDAR","🏙  STATION WARS","👤  YOUR COST","⏰  GO OUTSIDE?","📊  REALITY CHECK"])

# ── TAB 1: CALENDAR HEATMAP ──────────────────────────────────────────────────
with t1:
    st.markdown('<div class="sh">75-DAY AQI CALENDAR</div>',unsafe_allow_html=True)
    raw=openaq_hist()
    if raw.empty:
        raw=synth_hist()
        st.caption("⚠ OpenAQ unavailable — showing realistic synthetic Delhi PM2.5 pattern.")

    raw['date']=pd.to_datetime(raw['dt']).dt.normalize()
    daily=raw.groupby('date')['pm25'].mean().reset_index()
    daily['date']=pd.to_datetime(daily['date'])
    daily['wi']=(daily['date']-daily['date'].min()).dt.days//7
    daily['dow']=daily['date'].dt.weekday
    daily['tip']=daily.apply(lambda r:f"{r['date'].strftime('%b %d')}<br>PM2.5: {r['pm25']:.0f} µg/m³",axis=1)

    pv=daily.pivot(index='dow',columns='wi',values='pm25').fillna(-1)
    pt=daily.pivot(index='dow',columns='wi',values='tip').fillna('')

    fig=go.Figure(go.Heatmap(
        z=pv.values,zmin=0,zmax=220,text=pt.values,
        hovertemplate='%{text}<extra></extra>',
        colorscale=[[0,'#f0efe9'],[0.001,'#f0efe9'],[0.05,'#dcfce7'],
                    [0.12,'#16a34a'],[0.28,'#ca8a04'],[0.48,'#ea580c'],
                    [0.68,'#dc2626'],[0.88,'#9333ea'],[1,'#881337']],
        showscale=True,
        colorbar=dict(title=dict(text='PM2.5',font=dict(family='IBM Plex Mono',size=8,color='#9ca3af')),
                     tickfont=dict(family='IBM Plex Mono',size=8,color='#9ca3af'),thickness=5,len=0.85),
        xgap=3,ygap=3,
    ))
    fig.update_layout(**pl(
        height=205,
        title=dict(text='Daily PM2.5 heatmap',font=dict(family='IBM Plex Mono',size=9,color='#9ca3af'),x=0),
        xaxis=dict(showticklabels=False,gridcolor='#f0efe9',linecolor='#e5e5e0'),
        yaxis=dict(tickvals=[0,1,2,3,4,5,6],ticktext=['Mon','Tue','Wed','Thu','Fri','Sat','Sun'],
                   gridcolor='#f0efe9',linecolor='#e5e5e0',tickcolor='#d5d4cf',tickfont=dict(size=9,color='#9ca3af')),
    ))
    st.plotly_chart(fig,use_container_width=True)

    v=daily[daily['pm25']>0]
    if not v.empty:
        m1,m2,m3,m4=st.columns(4)
        m1.metric("Avg PM2.5",f"{v['pm25'].mean():.0f} µg/m³")
        m2.metric("Worst Day",v.loc[v['pm25'].idxmax(),'date'].strftime('%b %d'))
        m3.metric("WHO-Safe Days",f"{(v['pm25']<=15).sum()}/{len(v)}")
        m4.metric("India-Safe Days",f"{(v['pm25']<=60).sum()}/{len(v)}")

# ── TAB 2: STATION WARS ───────────────────────────────────────────────────────
with t2:
    st.markdown('<div class="sh">STATION WARS — LIVE</div>',unsafe_allow_html=True)
    if stations:
        rows=[]
        for s in stations:
            try:
                a=float(s['aqi'])
                if a>0: rows.append({'name':s.get('station',{}).get('name','?').split(',')[0].strip(),'aqi':a})
            except: pass
        sdf=pd.DataFrame(rows).sort_values('aqi').drop_duplicates('name') if rows else pd.DataFrame()

        if not sdf.empty:
            sdf['highlight']=sdf['name'].apply(lambda n: neighbourhood.lower() in n.lower())
            sdf['color']=sdf['aqi'].apply(aqi_col)
            sdf['opacity']=sdf['highlight'].apply(lambda x:1.0 if x else 0.6)
            fig2=go.Figure(go.Bar(
                x=sdf['aqi'],y=sdf['name'],orientation='h',
                marker=dict(color=sdf['color'],opacity=sdf['opacity'].tolist(),line=dict(width=0)),
                text=sdf['aqi'].astype(int),textposition='outside',
                textfont=dict(family='IBM Plex Mono',size=9,color='#9ca3af'),
                hovertemplate='<b>%{y}</b>: AQI %{x}<extra></extra>',
            ))
            fig2.add_vline(x=50,line_dash='dot',line_color='#16a34a',
                           annotation_text='Good',annotation_font_size=8,annotation_font_color='#16a34a')
            fig2.add_vline(x=200,line_dash='dot',line_color='#dc2626',
                           annotation_text='Unhealthy',annotation_font_size=8,annotation_font_color='#dc2626')
            fig2.update_layout(**pl(
                height=max(300,len(sdf)*26),
                title=dict(text='Real-time AQI — all Delhi stations · your area highlighted',font=dict(family='IBM Plex Mono',size=9,color='#9ca3af'),x=0),
                xaxis=dict(title='AQI',gridcolor='#f0efe9',linecolor='#e5e5e0',tickcolor='#d5d4cf',tickfont=dict(size=9,color='#9ca3af')),
                yaxis=dict(gridcolor='#f0efe9',linecolor='#e5e5e0',tickcolor='#d5d4cf',tickfont=dict(size=9,color='#4b5563')),
            ))
            st.plotly_chart(fig2,use_container_width=True)
            best=sdf.iloc[0]; worst=sdf.iloc[-1]
            ca,cb=st.columns(2)
            ca.markdown(f"""<div class="card" style="border-left:4px solid #16a34a;">
                <div class="clbl">Cleanest Right Now</div>
                <div style="font-family:Bebas Neue,sans-serif;font-size:2rem;color:#16a34a;line-height:1.1;">{best['name']}</div>
                <div class="cdesc">AQI {int(best['aqi'])} · {aqi_lbl(int(best['aqi']))}</div></div>""",unsafe_allow_html=True)
            cb.markdown(f"""<div class="card" style="border-left:4px solid #dc2626;">
                <div class="clbl">Most Toxic Right Now</div>
                <div style="font-family:Bebas Neue,sans-serif;font-size:2rem;color:#dc2626;line-height:1.1;">{worst['name']}</div>
                <div class="cdesc">AQI {int(worst['aqi'])} · {aqi_lbl(int(worst['aqi']))}</div></div>""",unsafe_allow_html=True)
    else:
        st.warning("Station data unavailable.")

# ── TAB 3: PERSONAL COST ──────────────────────────────────────────────────────
with t3:
    st.markdown('<div class="sh">YOUR PERSONAL EXPOSURE COST</div>',unsafe_allow_html=True)
    ca,cb,cc=st.columns(3)
    ca.markdown(f"""<div class="card" style="border-top:3px solid #dc2626;text-align:center;">
        <div class="clbl">Per Day</div>
        <div style="font-family:Bebas Neue,sans-serif;font-size:4.5rem;color:#dc2626;line-height:1;">{cigs_d}</div>
        <div class="cdesc">cigarette equivalent</div></div>""",unsafe_allow_html=True)
    cb.markdown(f"""<div class="card" style="border-top:3px solid #d97706;text-align:center;">
        <div class="clbl">Per Year</div>
        <div style="font-family:Bebas Neue,sans-serif;font-size:4.5rem;color:#d97706;line-height:1;">{cigs_y:,}</div>
        <div class="cdesc">cigarettes passively inhaled</div></div>""",unsafe_allow_html=True)
    cc.markdown(f"""<div class="card" style="border-top:3px solid #9333ea;text-align:center;">
        <div class="clbl">{years}-Year Total</div>
        <div style="font-family:Bebas Neue,sans-serif;font-size:4.5rem;color:#9333ea;line-height:1;">{cigs_l:,}</div>
        <div class="cdesc">vs clean-air city (5 µg/m³ baseline)</div></div>""",unsafe_allow_html=True)

    st.markdown(f"""<div class="alert ar" style="margin-top:1.2rem;">
        <strong>Estimated:</strong> {years} years in Delhi ≈ <strong>{life_mo} months</strong> of reduced life expectancy 
        vs clean air — WHO epidemiological estimates. Individual results vary significantly.
    </div>""",unsafe_allow_html=True)

    comps={f'You ({neighbourhood})':round(pers_pm25,0),'Indian NAAQS annual limit':40,'WHO annual limit':5,
           'Mumbai avg':65,'Beijing avg':55,'Wellington NZ (clean)':8}
    cdf=pd.DataFrame(list(comps.items()),columns=['Place','PM2.5']).sort_values('PM2.5')
    cdf['color']=[pm25_col(v) for v in cdf['PM2.5']]
    cdf['you']=cdf['Place'].str.startswith('You')
    fig3=go.Figure(go.Bar(
        x=cdf['PM2.5'],y=cdf['Place'],orientation='h',
        marker=dict(color=cdf['color'],opacity=cdf['you'].apply(lambda x:.9 if x else .55),line=dict(width=0)),
        text=cdf['PM2.5'].astype(int),textposition='outside',
        textfont=dict(family='IBM Plex Mono',size=9,color='#9ca3af'),
        hovertemplate='%{y}: %{x} µg/m³<extra></extra>',
    ))
    fig3.update_layout(**pl(
        height=260,
        title=dict(text='Your annual exposure vs global benchmarks',font=dict(family='IBM Plex Mono',size=9,color='#9ca3af'),x=0),
        xaxis=dict(title='Annual avg PM2.5 (µg/m³)',gridcolor='#f0efe9',linecolor='#e5e5e0',tickcolor='#d5d4cf',tickfont=dict(size=9,color='#9ca3af')),
        yaxis=dict(gridcolor='#f0efe9',linecolor='#e5e5e0',tickcolor='#d5d4cf',tickfont=dict(size=9,color='#4b5563')),
    ))
    st.plotly_chart(fig3,use_container_width=True)

# ── TAB 4: GO OUTSIDE? ────────────────────────────────────────────────────────
with t4:
    st.markdown('<div class="sh">BEST TIME TO GO OUTSIDE</div>',unsafe_allow_html=True)
    season=month_season(datetime.now().month)
    hourly=HOURLY[season]
    hlbls=[f"{h:02d}:00" for h in range(24)]
    mname=datetime.now().strftime('%B')

    _avoid=[h for h,v in enumerate(hourly) if v>150]
    if not _avoid: _avoid=sorted(range(24),key=lambda h:hourly[h],reverse=True)[:3]
    def _hrs_to_ranges(hrs):
        hrs=sorted(hrs); out=[]; s=p=hrs[0]
        for h in hrs[1:]:
            if h==p+1: p=h
            else: out.append(f"{s:02d}–{p+1:02d}"); s=p=h
        out.append(f"{s:02d}–{p+1:02d}")
        return " · ".join(out)+" HRS"
    avoid_str=_hrs_to_ranges(_avoid)

    fig4=go.Figure()
    fig4.add_trace(go.Bar(x=hlbls,y=hourly,
        marker=dict(color=[aqi_col(v) for v in hourly],opacity=.18,line=dict(width=0)),
        showlegend=False,hoverinfo='skip'))
    fig4.add_trace(go.Scatter(x=hlbls,y=hourly,mode='lines',
        line=dict(color='#d97706',width=2.5),fill='tozeroy',fillcolor='rgba(217,119,6,.06)',
        hovertemplate='%{x}: AQI ~%{y}<extra></extra>',showlegend=False))
    fig4.add_hline(y=59,line_dash='dot',line_color='#16a34a',
                   annotation_text='WHO safe',annotation_font_size=8,annotation_font_color='#16a34a')
    bh=int(np.argmin(hourly)); wh=int(np.argmax(hourly))
    fig4.add_trace(go.Scatter(x=[hlbls[bh]],y=[hourly[bh]],mode='markers+text',
        marker=dict(color='#16a34a',size=10,symbol='circle'),
        text=['BEST'],textfont=dict(family='IBM Plex Mono',size=8,color='#16a34a'),
        textposition='top center',showlegend=False,hoverinfo='skip'))
    fig4.add_trace(go.Scatter(x=[hlbls[wh]],y=[hourly[wh]],mode='markers+text',
        marker=dict(color='#dc2626',size=10,symbol='x'),
        text=['WORST'],textfont=dict(family='IBM Plex Mono',size=8,color='#dc2626'),
        textposition='top center',showlegend=False,hoverinfo='skip'))
    fig4.update_layout(**pl(
        height=300,barmode='overlay',
        title=dict(text=f'Hourly AQI pattern — {mname} · {season.upper()}',font=dict(family='IBM Plex Mono',size=9,color='#9ca3af'),x=0),
        xaxis=dict(tickvals=hlbls[::2],ticktext=hlbls[::2],gridcolor='#f0efe9',linecolor='#e5e5e0',tickcolor='#d5d4cf',tickfont=dict(size=9,color='#9ca3af')),
        yaxis=dict(title='AQI',gridcolor='#f0efe9',linecolor='#e5e5e0',tickcolor='#d5d4cf',tickfont=dict(size=9,color='#9ca3af')),
        showlegend=False))
    st.plotly_chart(fig4,use_container_width=True)

    best_start=min(range(21),key=lambda h:sum(hourly[h:h+4]))
    bwin=f"{best_start:02d}:00–{best_start+4:02d}:00"
    xa,xb,xc=st.columns(3)
    xa.markdown(f"""<div class="card" style="border-top:3px solid #16a34a;">
        <div class="clbl">Best Window</div>
        <div style="font-family:Bebas Neue,sans-serif;font-size:1.9rem;color:#16a34a;">{bwin}</div>
        <div class="cdesc">Lowest pollution. Go for runs, walks, outdoor work.</div></div>""",unsafe_allow_html=True)
    xb.markdown(f"""<div class="card" style="border-top:3px solid #dc2626;">
        <div class="clbl">Avoid</div>
        <div style="font-family:Bebas Neue,sans-serif;font-size:1.9rem;color:#dc2626;">{avoid_str}</div>
        <div class="cdesc">Peak pollution hours this {season.title()} — CPCB data.</div></div>""",unsafe_allow_html=True)
    xc.markdown(f"""<div class="card" style="border-top:3px solid #d97706;">
        <div class="clbl">Best Season</div>
        <div style="font-family:Bebas Neue,sans-serif;font-size:1.9rem;color:#d97706;">{BEST_SEASON_STR}</div>
        <div class="cdesc">Lowest 3-month PM2.5 window. Monsoon clears Delhi's air.</div></div>""",unsafe_allow_html=True)
    st.markdown("""<div class="alert ay">Based on CPCB published hourly PM2.5 data for Delhi 2021–2023.</div>""",unsafe_allow_html=True)

# ── TAB 5: REALITY CHECK ──────────────────────────────────────────────────────
with t5:
    st.markdown('<div class="sh">INDIA vs WHO: THE STANDARDS GAP</div>',unsafe_allow_html=True)
    mnths=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
    mvals=list(MONTHLY_PM25.values())

    fig5=go.Figure()
    fig5.add_trace(go.Bar(x=mnths,y=mvals,
        marker=dict(color=[pm25_col(v) for v in mvals],opacity=.8,line=dict(width=0)),
        hovertemplate='%{x}: %{y} µg/m³<extra></extra>'))
    for val,col,name,pos in [
        (5,'#16a34a','WHO Annual 5','top right'),
        (15,'#4ade80','WHO 24-hr 15','bottom right'),
        (40,'#d97706','India Annual 40','top right'),
        (60,'#f59e0b','India 24-hr 60','bottom right'),
    ]:
        fig5.add_hline(y=val,line_dash='dot',line_color=col,
                       annotation_text=name,annotation_font_size=8,
                       annotation_font_color=col,annotation_position=pos)
    for mi,label in {11:"Diwali + stubble",7:"Monsoon relief"}.items():
        fig5.add_annotation(x=mnths[mi-1],y=mvals[mi-1]+12,text=label,
            font=dict(family='IBM Plex Mono',size=7,color='#6b7280'),
            showarrow=True,arrowcolor='#d5d4cf',arrowsize=.6,ax=0,ay=-25)
    fig5.update_layout(**pl(
        height=360,bargap=.28,
        title=dict(text='Delhi monthly PM2.5 vs standards',font=dict(family='IBM Plex Mono',size=9,color='#9ca3af'),x=0),
        xaxis=dict(gridcolor='#f0efe9',linecolor='#e5e5e0',tickcolor='#d5d4cf',tickfont=dict(size=9,color='#6b7280')),
        yaxis=dict(title='PM2.5 (µg/m³)',gridcolor='#f0efe9',linecolor='#e5e5e0',tickcolor='#d5d4cf',tickfont=dict(size=9,color='#9ca3af')),
        showlegend=False))
    st.plotly_chart(fig5,use_container_width=True)

    india_s=sum(1 for v in mvals if v<=60)
    who_s=sum(1 for v in mvals if v<=15)
    gap_x=round(max(mvals)/5,1)
    ya,yb,yc=st.columns(3)
    ya.markdown(f"""<div class="card" style="text-align:center;border-top:3px solid #d97706;">
        <div class="clbl">"Safe" by India (months/yr)</div>
        <div style="font-family:Bebas Neue,sans-serif;font-size:4rem;color:#d97706;line-height:1;">{india_s}<span style="font-size:1.4rem;color:#c0bfb8;">/12</span></div></div>""",unsafe_allow_html=True)
    yb.markdown(f"""<div class="card" style="text-align:center;border-top:3px solid #dc2626;">
        <div class="clbl">"Safe" by WHO (months/yr)</div>
        <div style="font-family:Bebas Neue,sans-serif;font-size:4rem;color:#dc2626;line-height:1;">{who_s}<span style="font-size:1.4rem;color:#c0bfb8;">/12</span></div></div>""",unsafe_allow_html=True)
    yc.markdown(f"""<div class="card" style="text-align:center;border-top:3px solid #9333ea;">
        <div class="clbl">Peak month vs WHO annual</div>
        <div style="font-family:Bebas Neue,sans-serif;font-size:4rem;color:#9333ea;line-height:1;">{gap_x}×</div></div>""",unsafe_allow_html=True)
    st.markdown("""<div class="alert ar" style="margin-top:1.2rem;">
        <strong>The hidden lie:</strong> India's "Good" AQI (0–50) allows PM2.5 up to 30 µg/m³.
        WHO considers anything above 15 µg/m³ unsafe for 24 hours. Delhi meets WHO-safe air
        only during peak monsoon — never in winter.
    </div>""",unsafe_allow_html=True)

# ── ABOUT ─────────────────────────────────────────────────────────────────────
st.markdown('<hr class="divider">',unsafe_allow_html=True)
with st.expander("ABOUT THE NUMBERS — methodology & sources"):
    st.markdown("""
**Cigarette equivalence** — 1 cigarette ≈ 22 µg/m³ PM2.5 / day. Source: Berkeley Earth (R. Muller & E. Muller, 2019).

**Life expectancy loss** — ~2.5 months per year of Delhi-level exposure above clean-air baseline. Source: Air Quality Life Index (AQLI), University of Chicago EPIC Center.

**Monthly PM2.5 values** — CPCB Delhi monitoring network 2019–2023 averages, cross-referenced with IQAir World Air Quality Report 2023.

**Hourly AQI patterns** — CPCB published hourly PM2.5 data for Delhi 2021–2023. Grouped by season.

**WHO standards** — Annual mean: 5 µg/m³ · 24-hr mean: 15 µg/m³ (WHO Global Air Quality Guidelines, 2021).

**India NAAQS** — Annual mean: 40 µg/m³ · 24-hr mean: 60 µg/m³ (CPCB / MoEFCC).

**Live data** — AQI from [WAQI](https://waqi.info) (30-min cache). Historical PM2.5 from [OpenAQ](https://openaq.org) (24-hr cache).
    """)