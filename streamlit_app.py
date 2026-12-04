new = r'''# ─── THEME: DEEPSLATE / LIGHT MODE ────────────────────────────────
# The switch lives in the sidebar and persists for the current session.
if "light_mode" not in st.session_state:
    st.session_state.light_mode = False

light_mode = st.sidebar.toggle(
    "☀️ Light mode" if st.session_state.light_mode else "🌙 Dark mode",
    key="light_mode",
)

if light_mode:
    THEME_PALETTE = """
    --s0:#f4f6f8; --s1:#ffffff; --s2:#e8edf2; --s3:#cbd5df; --edge:#9aa8b6;
    --stone:#202a35; --muted:#647487;
    --lantern:#d99116; --lantern-ink:#241700;
    --diamond:#087f83; --glint:#7950b5; --ok:#16834f; --bad:#c83f3a;
    --input-text:#202a35; --button-hover:#263746;
    """
else:
    THEME_PALETTE = """
    --s0:#171b1f; --s1:#1f252a; --s2:#29313a; --s3:#36414c; --edge:#0d1013;
    --stone:#dde3e8; --muted:#93a0ac;
    --lantern:#f0b142; --lantern-ink:#2a1d05;
    --diamond:#6fe6e4; --glint:#b794ff; --ok:#5ed39a; --bad:#ef6b63;
    --input-text:#dde3e8; --button-hover:#ffffff;
    """

THEME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700&family=Pixelify+Sans:wght@500;600;700&display=swap');
:root{__PALETTE__}
html, body, .stApp, [class*="css"]{font-family:'Figtree',system-ui,sans-serif;}
.stApp{background:var(--s0); color:var(--stone);}
[data-testid="stAppViewContainer"], [data-testid="stHeader"]{background:var(--s0);}
header[data-testid="stHeader"]{background:transparent;}
.block-container{padding-top:2rem; max-width:1180px;}
h1,h2,h3,h4{font-family:'Pixelify Sans','Figtree',sans-serif !important; letter-spacing:.01em; color:var(--stone);}
p, label, .stMarkdown, .stCaption, [data-testid="stWidgetLabel"]{color:var(--stone);}
h2{font-size:1.9rem !important;}
h3{font-size:1.4rem !important;}
.hero{border-left:8px solid var(--lantern); padding:.2rem 0 .2rem 1rem; margin-bottom:1.2rem;}
.hero-title{font-family:'Pixelify Sans',sans-serif; font-weight:700; font-size:2.5rem; line-height:1.1; text-shadow:3px 3px 0 var(--edge);}
.hero-sub{color:var(--muted); font-size:1.02rem; margin-top:.35rem; max-width:60ch;}
section[data-testid="stSidebar"]{background:var(--s1); border-right:2px solid var(--edge);}
.stTabs [data-baseweb="tab-list"]{gap:.25rem; border-bottom:2px solid var(--s3);}
.stTabs [data-baseweb="tab"]{font-family:'Pixelify Sans',sans-serif; font-size:1.08rem; padding:.55rem 1rem; color:var(--muted);}
.stTabs [aria-selected="true"]{color:var(--lantern) !important;}
.stTabs [data-baseweb="tab-highlight"]{background:var(--lantern); height:3px;}
.stButton > button, .stDownloadButton > button{
  font-weight:600; border-radius:2px; border:2px solid var(--edge);
  background:var(--s3); color:var(--stone);
  box-shadow: inset -3px -3px 0 rgba(0,0,0,.18), inset 3px 3px 0 rgba(255,255,255,.10);
  transition: filter .12s ease;
}
.stButton > button:hover{filter:brightness(1.08); border-color:var(--edge); color:var(--button-hover);}
.stButton > button:active{box-shadow: inset 3px 3px 0 rgba(0,0,0,.2), inset -3px -3px 0 rgba(255,255,255,.08);}
.stButton > button:focus-visible{outline:3px solid var(--diamond); outline-offset:2px;}
.stButton > button[kind="primary"], .stButton > button[data-testid="stBaseButton-primary"]{
  background:var(--lantern); color:var(--lantern-ink);
}
[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="select"] > div, textarea{
  border-radius:2px !important; background:var(--s0) !important; color:var(--input-text) !important;
}
[data-baseweb="input"] input, [data-baseweb="base-input"] input, textarea{color:var(--input-text) !important;}
[data-baseweb="input"], [data-baseweb="select"] > div{border:2px solid var(--s3) !important;}
[data-baseweb="input"]:focus-within, [data-baseweb="select"] > div:focus-within{border-color:var(--lantern) !important;}
[data-testid="stExpander"]{border:2px solid var(--s3) !important; border-radius:2px !important; background:var(--s1);}
[data-testid="stExpander"] summary{font-weight:600;}
[class*="st-key-card_"]{
  background:var(--s1); border:2px solid var(--edge) !important; border-radius:2px !important;
  box-shadow: inset 0 0 0 2px var(--s2); padding:.4rem .35rem;
}
[data-testid="stMetric"]{background:var(--s1); border:2px solid var(--s3); padding:.8rem 1rem; border-radius:2px;}
[data-testid="stMetricValue"]{font-family:'Pixelify Sans',sans-serif; color:var(--diamond);}
[data-testid="stProgress"] > div > div > div{background:var(--s3) !important; border-radius:2px;}
[data-testid="stProgress"] > div > div > div > div{background:var(--lantern) !important; border-radius:2px;}
hr{border-color:var(--s3) !important;}
.item-name{font-family:'Pixelify Sans',sans-serif; font-weight:600; font-size:1.4rem; line-height:1.2;}
.item-name .qty{color:var(--muted); font-size:1.05rem; margin-left:.25rem;}
.meta{color:var(--muted); font-size:.92rem; margin:.15rem 0 .45rem 0;}
.meta b{color:var(--stone);}
.px-price{font-family:'Pixelify Sans',sans-serif; font-weight:600; font-size:1.55rem; color:var(--diamond);}
.px-price.strike{color:var(--muted); text-decoration:line-through; font-size:1.15rem;}
.price-row{display:flex; gap:1.6rem; flex-wrap:wrap; align-items:flex-end; margin:.3rem 0 .2rem 0;}
.price-cell small{display:block; color:var(--muted); font-size:.78rem; margin-bottom:-.15rem;}
.chip{display:inline-block; margin:0 .4rem .4rem 0; padding:.12rem .55rem; border-radius:2px; font-size:.84rem; font-weight:500;
  color:var(--glint); background:var(--s2); border:1px solid var(--glint);
  background-image:linear-gradient(110deg,transparent 35%,rgba(255,255,255,.22) 50%,transparent 65%); background-size:250% 100%; background-position:120% 0;}
.chip:hover{background-position:-20% 0; transition:background-position .7s ease;}
.pill{display:inline-block; padding:.1rem .55rem; margin-left:.6rem; border-radius:2px; font-size:.78rem; font-weight:700; border:2px solid; vertical-align:middle; font-family:'Figtree',sans-serif;}
.pill-open{color:var(--diamond); border-color:var(--diamond);}
.pill-quoted{color:var(--lantern); border-color:var(--lantern);}
.pill-progress{color:var(--glint); border-color:var(--glint);}
.pill-done{color:var(--ok); border-color:var(--ok);}
.note{border-left:3px solid var(--s3); padding-left:.7rem; color:var(--muted); font-style:italic; margin:.3rem 0;}
@media (prefers-reduced-motion: reduce){ .chip:hover{transition:none;} .stButton > button{transition:none;} }
</style>
"""
THEME_CSS = THEME_CSS.replace("__PALETTE__", THEME_PALETTE)
st.markdown(THEME_CSS, unsafe_allow_html=True)

'''
s2=s[:start]+new+s[end:]
out='/mnt/data/Minecraft_Server_Portal_light_mode.py'
open(out,'w',encoding='utf-8').write(s2)
print(out, len(s2), len(s2.splitlines()))
