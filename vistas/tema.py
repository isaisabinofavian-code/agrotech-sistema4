import streamlit as st
from html import escape
import re
def notify_user(message):
    try: st.toast(str(message))
    except Exception: pass
def render_visual_system():
    accent=st.session_state.get('visual_color','#41d6af')
    if not re.fullmatch(r'#[0-9A-Fa-f]{6}',str(accent)): accent='#41d6af'
    rgb=[int(accent[i:i+2],16)/255 for i in (1,3,5)]
    ink='#041e20' if sum(c*w for c,w in zip(rgb,[.2126,.7152,.0722]))>.5 else '#ffffff'
    st.html('<style>:root{--nova-accent:'+accent+';--nova-button-ink:'+ink+'}</style>')
    st.html('''<style>
    .stApp{background:radial-gradient(ellipse at 90% 5%,#14535c88,transparent 40%),radial-gradient(ellipse at 4% 55%,#17463966,transparent 32%),#071923;color:#e7f4f0}
    .block-container{max-width:1480px;padding-top:5rem;padding-bottom:3rem}
    h1,h2,h3{letter-spacing:-.02em;line-height:1.25}
    .nova-banner h1,.agro-hero h1,.nova-typing,.nova-empty h3{font-family:Georgia,'Times New Roman',serif;font-weight:500}
    .nova-banner,.agro-hero{position:relative;isolation:isolate;overflow:hidden;background-size:cover;background-position:center;border:1px solid #438b7b66;border-radius:24px;padding:34px;min-height:240px;display:flex;flex-direction:column;justify-content:center;box-shadow:0 18px 60px #0004;margin:8px 0 22px;animation:nova-rise .55s ease-out}
    .nova-banner:after,.agro-hero:after{content:'';position:absolute;right:-38px;top:-80px;width:260px;height:260px;border:1px solid #b4f7cf30;border-radius:50%;box-shadow:0 0 0 45px #b4f7cf09,0 0 0 90px #b4f7cf06;z-index:-1;pointer-events:none;animation:nova-orbit 2.6s ease-out}
    .nova-banner:before,.agro-hero:before{content:'';position:absolute;left:30px;bottom:0;height:3px;width:100px;background:linear-gradient(90deg,var(--nova-accent),#d7f6a1);border-radius:3px;animation:nova-line .8s ease-out}
    .nova-banner h1,.agro-hero h1{color:#f4fff9!important;font-size:clamp(1.7rem,3vw,2.9rem);max-width:920px;margin:14px 0}
    .nova-banner p,.agro-hero p{color:#d2e9e4!important;font-size:1.04rem;max-width:800px;line-height:1.6}
    .nova-eyebrow,.agro-overline{display:block;letter-spacing:.17em;font-size:.72rem;color:#a3f1ce;font-weight:700}
    .agro-badge{color:#ceefe2;background:#0b2b32b8;border:1px solid #64b19477;padding:8px 14px;border-radius:30px;align-self:flex-start;font-size:.8rem;margin-top:12px}
    .nova-typing{display:block;clip-path:inset(0 100% 0 0);animation:nova-write 1.8s steps(24,end) forwards}
    .nova-subtitle{color:#a9c8c6;line-height:1.7}
    .st-key-login_form{border:1px solid #477a76;background:linear-gradient(145deg,#133840,#0c2531);padding:26px;border-radius:24px;box-shadow:0 20px 70px #0005}
    [class*="st-key-module_card_"]{background:linear-gradient(145deg,#143740,#102c36);border-radius:20px;overflow:hidden;transition:transform .18s,box-shadow .18s}
    [class*="st-key-module_card_"]:hover{transform:translateY(-4px);box-shadow:0 14px 35px #0005}
    [class*="st-key-module_card_"] img{height:140px;object-fit:cover;border-radius:12px}
    [class*="st-key-module_card_"]{animation:nova-rise .45s ease-out;border:1px solid #39766d55}
    [class*="st-key-module_card_"]:focus-within{outline:2px solid var(--nova-accent);outline-offset:3px}
    [class*="st-key-module_card_"] img{transition:filter .25s,transform .35s}
    [class*="st-key-module_card_"]:hover img{filter:saturate(1.15);transform:scale(1.025)}
    [class*="st-key-guia_visual_"] img,[class*="st-key-acceso_tarjeta_"] img{height:180px;object-fit:cover;border-radius:12px}
    [class*="st-key-acceso_tarjeta_"]{background:linear-gradient(145deg,#143740aa,#0d2833);transition:transform .2s,border-color .2s;animation:nova-rise .6s ease-out}
    [class*="st-key-acceso_tarjeta_"]:hover{transform:translateY(-3px);border-color:#72c2a8}
    [class*="st-key-nav_"] button{transition:transform .2s,box-shadow .2s}
    [class*="st-key-nav_"] button:hover{transform:translateX(3px);box-shadow:0 4px 18px #0003}
    .stButton button,.stDownloadButton button{border-radius:12px;min-height:43px;transition:transform .15s,box-shadow .15s}
    .stButton button:active{transform:scale(.98)}
    .stButton button:focus-visible,.stDownloadButton button:focus-visible{outline:3px solid #b6eab6;outline-offset:3px}
    button[kind="primary"]{background:var(--nova-accent)!important;border-color:var(--nova-accent)!important;color:var(--nova-button-ink)!important}
    button[kind="primary"] p{color:var(--nova-button-ink)!important}
    .nova-empty{border:1px dashed #438b7b;border-radius:20px;padding:25px;background:#12363e}
    @keyframes nova-rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
    @keyframes nova-write{to{clip-path:inset(0 0 0 0)}}
    @keyframes nova-orbit{from{transform:scale(.8) rotate(-20deg)}to{transform:scale(1) rotate(0)}}
    @keyframes nova-line{from{transform:scaleX(0);transform-origin:left}to{transform:scaleX(1);transform-origin:left}}
    @media(hover:none){[class*="st-key-module_card_"]:hover,[class*="st-key-acceso_tarjeta_"]:hover{transform:none}}
    @media(max-width:700px){.nova-banner,.agro-hero{padding:23px;min-height:195px}}
    @media(prefers-reduced-motion:reduce){*,*:before,*:after{animation:none!important;transition:none!important}.nova-typing{clip-path:none!important}}
    </style>''')
    if not st.session_state.get('visual_effects',True):
        st.html('<style>*,*:before,*:after{animation:none!important;transition:none!important}.nova-typing{clip-path:none!important}</style>')
    aplicar_estilo_extra()

def page_header(title,description,icon='◈',eyebrow='AGROTECH / OPERACIONES'):
    from vistas.imagenes import encabezado
    temas={'Agenda':'equipo','Mapa':'campo_realista','Calculadora':'agua','perfil':'equipo','Personalizar':'gestion','reporte':'trazabilidad','etiqueta':'trazabilidad','Diagnóstico':'nutricion'}
    imagen=next((v for k,v in temas.items() if k.casefold() in title.casefold()),'gestion')
    encabezado(title,description,eyebrow=eyebrow,portada=imagen)
def empty_panel(title,description):
    st.html('<section class="nova-empty"><h3>'+escape(title)+'</h3><p>'+escape(description)+'</p></section>')

def aplicar_estilo_extra():
    from controladores.diseno import DEFAULTS,validar
    try: d=validar({k:st.session_state[k] for k in DEFAULTS if k in st.session_state})
    except ValueError: d=DEFAULTS
    fuentes={'Elegante':"Georgia, 'Times New Roman', serif",'Moderna':"'Segoe UI', Arial, sans-serif",'Clásica':"Cambria, Georgia, serif"}
    fondos={'Bosque':'#071f22','Océano':'#071d30','Medianoche':'#101525'}
    radio=d['visual_radius'];alto=d['visual_photo_height'];size=d['visual_size']
    sombra='0 15px 45px #0004' if d['visual_shadow'] else 'none'
    duracion='.5s' if d['visual_speed']=='Suave' else '.22s'
    compacto=d['visual_density']=='Compacta'
    css=f"""<style>
    html{{font-size:{size}px}}
    .stApp{{background:radial-gradient(ellipse at 85% 5%,#24647644,transparent 48%),radial-gradient(ellipse at 10% 65%,#266a4140,transparent 48%),{fondos[d['visual_background']]}}}
    h1,h2,h3,.nova-banner h1,.agro-hero h1,.nova-typing{{font-family:{fuentes[d['visual_font']]}!important}}
    .nova-banner,.agro-hero{{border-radius:{radio}px;box-shadow:{sombra};animation-duration:{duracion}}}
    [class*='st-key-module_card_'],[class*='st-key-guia_visual_'],.nova-empty{{border-radius:{radio}px;box-shadow:{sombra}}}
    [class*='st-key-module_card_'] img{{height:{alto}px}}
    [class*='st-key-module_card_']{{animation-duration:{duracion}}}
    .stButton button,.stDownloadButton button{{min-height:{36 if compacto else 44}px;border-radius:{min(radio,18)}px}}
    [role='tab']{{border-radius:10px;padding:8px 14px;transition:background .2s,box-shadow .2s}}
    [role='tab'][aria-selected='true']{{background:#236c6540;box-shadow:inset 0 -2px var(--nova-accent)}}
    .estudio-chip{{display:inline-flex;align-items:center;gap:8px;border:1px solid #5b968477;border-radius:30px;padding:7px 12px;background:#11343d;font-size:.8rem;color:#c4e9db}}
    .estudio-chip:before{{content:'';width:7px;height:7px;border-radius:50%;background:var(--nova-accent)}}
    [class*='st-key-paso_']{{background:linear-gradient(135deg,#133c43,#102832);border-radius:{radio}px;animation:nova-rise {duracion} ease-out}}
    </style>"""
    st.html(css)
    if not d['visual_hover']:
        st.html("<style>.stButton button:hover,[class*='st-key-module_card_']:hover,[class*='st-key-module_card_']:hover img,[class*='st-key-nav_'] button:hover{transform:none!important;filter:none!important;box-shadow:none!important}</style>")
    if not d['visual_shadow']:
        st.html("<style>.nova-banner,.agro-hero,[class*='st-key-module_card_'],[class*='st-key-module_card_']:hover,[class*='st-key-guia_visual_']{box-shadow:none!important}</style>")
    if not st.session_state.get('visual_effects',True):
        st.html('<style>*,*:before,*:after{animation:none!important;transition:none!important}.nova-typing{clip-path:none!important}</style>')
