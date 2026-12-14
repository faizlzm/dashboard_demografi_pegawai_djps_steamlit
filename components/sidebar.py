from pathlib import Path
from base64 import b64encode
from components.chart_navigation import CHART_GROUPS, TOP, chart_anchor, select_chart, toggle_demografi
import streamlit as st

ASSETS = Path(__file__).resolve().parents[1] / "assets"
LOGO_PNG = ASSETS / "logo_kementerian_pu.png"

PAGES={
 'overview':('Overview',':material/dashboard:','Ringkasan'),
 'demografi':('Demografi Pegawai',':material/groups:','Analisis SDM'),
 'quality':('Kualitas Data',':material/fact_check:','Data & Eksplorasi'),
 'explorer':('Eksplorasi Agregat',':material/table_chart:','Data & Eksplorasi'),
}
GROUPS=[('Data & Eksplorasi',':material/database:',['quality','explorer'])]
FILTER_KEYS=['status','gender','usia_kelompok','usia','pendidikan','golongan','jenis_jabatan','satker','kelompok_penempatan']

def css(theme):
    markup = (ASSETS / 'dashboard.css').read_text(encoding='utf-8')
    for old, new in [('__PRIMARY__',theme['primary']),('__NAVY__',theme['navy']),('__BACKGROUND__',theme['bg'])]:
        markup = markup.replace(old,new)
    # Style-only HTML is sent to Streamlit's event container, not a layout row.
    st.html('<style>'+markup+'</style>')


def section_label(title):
    """Native caption: occupies measured space above the next widget."""
    st.caption(title)


def brand():
    # One normal-flow card with local, original logo and compact text.
    image=b64encode(LOGO_PNG.read_bytes()).decode('ascii')
    st.html(f'''<div class="djps-brand">
        <img src="data:image/png;base64,{image}" alt="Logo Kementerian PU" />
        <div class="djps-brand-copy">
            <div class="djps-brand-title">Dashboard Demografi</div>
            <div class="djps-brand-subtitle">Direktorat Jenderal<br>Prasarana Strategis</div>
        </div>
    </div>''')


def go(page):
    st.session_state.page=page
    st.session_state.demografi_menu_open = page == 'demografi'
    st.session_state.pop('chart_scroll_request',None)


def go_chart(anchor):
    select_chart(st.session_state, anchor)


def toggle_chart_menu():
    toggle_demografi(st.session_state)


def chart_nav_button(anchor, label):
    st.button(label, key='chart_nav_'+anchor, use_container_width=True,
              on_click=go_chart, args=(anchor,))

def nav_button(page):
    label,icon,_=PAGES[page]
    st.button(label,icon=icon,key=f'nav_{page}',type='primary' if st.session_state.page==page else 'secondary',use_container_width=True,on_click=go,args=(page,))

def navigation():
    st.session_state.setdefault('page','overview')
    if st.session_state.page not in PAGES: st.session_state.page='demografi'
    with st.sidebar:
        brand()
        with st.container(key='nav_menu'):
            section_label('NAVIGASI')
            nav_button('overview')
            # Native button callback changes page and menu state in the same rerun.
            is_active = st.session_state.page == 'demografi'
            opened = st.session_state.get('demografi_menu_open', is_active)
            st.button('Demografi Pegawai  ' + ('▾' if opened else '▸'),
                      icon=':material/groups:', key='nav_demografi',
                      type='primary' if is_active else 'secondary',
                      use_container_width=True, on_click=toggle_chart_menu)
            if opened:
                with st.container(key='chart_nav_menu'):
                    chart_nav_button(TOP, 'Awal Halaman & Unduhan')
                    for i,(group,items) in enumerate(CHART_GROUPS,1):
                        st.caption(f'{i:02d} · {group}')
                        for key,label in items:
                            chart_nav_button(chart_anchor(key),label)
            for title,icon,pages in GROUPS:
                with st.expander(title,icon=icon,expanded=st.session_state.page in pages):
                    for page in pages: nav_button(page)
    return st.session_state.page

def reset_filters():
    for key in FILTER_KEYS:
        if key != 'usia': st.session_state['f_'+key]=[]
    st.session_state.pop('f_unit_induk', None)
    if 'age_default' in st.session_state: st.session_state['f_usia']=st.session_state.age_default
    else: st.session_state.pop('f_usia',None)
    st.session_state.chart_version=st.session_state.get('chart_version',0)+1

def active_count():
    return sum(bool(st.session_state.get('f_'+k)) for k in FILTER_KEYS if k!='usia')+int('f_usia' in st.session_state and st.session_state.get('f_usia')!=st.session_state.get('age_default'))
