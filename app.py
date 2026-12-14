from pathlib import Path
import io
import pandas as pd
import streamlit as st
from pipeline import ROOT, MASTER, SAFE, AGE, PNS, PPPK, counts, matrix, prepare
from charts import report_figure
from reporting import build_report
from themes import THEMES, DEFAULT
from lakin import ORDER, ordered
from exporters import make_export
from components.chart_navigation import chart_anchor, ready_id, scroll_request_html
from streamlit.components.v1 import html as component_html
from components.sidebar import css, navigation, PAGES, reset_filters, active_count, LOGO_PNG, section_label

st.set_page_config(page_title='Dashboard Demografi · Ditjen PS',page_icon=str(LOGO_PNG),layout='wide',initial_sidebar_state='expanded')
theme_name=st.session_state.get('theme_name',DEFAULT)
css(THEMES[theme_name])
page=navigation()
scroll_request=st.session_state.pop('chart_scroll_request',None)
with st.sidebar:
    section_label('PREFERENSI')
    with st.expander('Tema warna',icon=':material/palette:',expanded=False):
        st.selectbox('Pilih tema',list(THEMES),key='theme_name',label_visibility='collapsed')
theme=THEMES[st.session_state.theme_name]

@st.cache_data(show_spinner=False)
def cached_prepare(excel_bytes, master_bytes):
    return prepare(excel_bytes,io.BytesIO(master_bytes))

def number(v): return f'{v:,}'.replace(',','.')
def decimal(v): return f'{v:.1f}'.replace('.',',') if pd.notna(v) else '—'
def download(t,label,key,index=False):
    st.download_button(label,t.to_csv(index=index).encode('utf-8-sig'),file_name=key+'.csv',mime='text/csv',key='dl_'+key,icon=':material/download:')

def table(t,key,index=False):
    st.dataframe(t,use_container_width=True,hide_index=not index)
    download(t,'Unduh CSV',key,index)

def chart(f,key):
    return st.plotly_chart(f,use_container_width=True,key=key,config={'displaylogo':False,'responsive':True,'displayModeBar':False},theme=None)

with st.sidebar:
    section_label('PENGATURAN DATA')
    with st.expander('Sumber data',icon=':material/folder_open:',expanded=False):
        files=sorted((ROOT/'data/raw').glob('*.xlsx'))
        files=[f for f in files if not f.name.startswith('~$')]
        choice=st.selectbox('File lokal', [None]+files,format_func=lambda f:f.name if f else 'Pilih file…',index=1 if files else 0)
        upload=st.file_uploader('Atau unggah Excel',type=['xlsx'])
        if upload or choice: st.caption('Sumber aktif: '+(upload.name if upload else choice.name))
        st.caption('Master: data/reference/master_satuan_kerja.csv')
    source=upload.getvalue() if upload else choice.read_bytes() if choice else None

if source is None:
    st.title('Dashboard Demografi Pegawai')
    st.info('Buka Sumber data pada sidebar, lalu unggah Excel atau pilih file dalam data/raw/.')
    st.stop()
try:
    with st.spinner('Memproses data pegawai…'):
        d,q,audit=cached_prepare(source,MASTER.read_bytes())
except Exception as e:
    st.error('Data tidak dapat diproses. Periksa format Excel dan master satuan kerja.'); st.caption(type(e).__name__); st.stop()
if d.empty:
    st.warning('Tidak ada pegawai yang lolos validasi sumber.'); st.stop()

# Widget state is independent from navigation. Clear stale selections before rendering widgets.
def multi(label,col,base=None):
    base=d if base is None else base
    options=ordered(base[col].dropna().unique().tolist(),PNS+PPPK if col=='golongan' else ORDER.get(col))
    key='f_'+col
    if key in st.session_state:
        old=st.session_state[key]; clean=[v for v in old if v in options]
        if old!=clean: st.session_state[key]=clean
    return st.multiselect(label,options,key=key,placeholder='Semua')

with st.sidebar:
    section_label('FILTER GLOBAL')
    st.button('Reset semua filter',icon=':material/restart_alt:',key='reset_filter',on_click=reset_filters,use_container_width=True)
    with st.expander('Profil demografi',icon=':material/tune:',expanded=False):
        status=multi('Status kepegawaian','status'); gender=multi('Jenis kelamin','gender'); agegroup=multi('Kelompok usia','usia_kelompok'); edu=multi('Pendidikan','pendidikan')
        valid_age=d.usia.dropna(); age_range=None
        if not valid_age.empty and valid_age.min()!=valid_age.max():
            age_default=(int(valid_age.min()),int(valid_age.max())); st.session_state.age_default=age_default
            if 'f_usia' in st.session_state and not all(age_default[0]<=x<=age_default[1] for x in st.session_state.f_usia): st.session_state.pop('f_usia')
            age_range=st.slider('Rentang usia',*age_default,value=age_default,key='f_usia')
    with st.expander('Kepegawaian',icon=':material/badge:',expanded=False):
        # Keep PNS and PPPK rank choices visible so impossible combinations produce an explicit empty state.
        grade=multi('Golongan','golongan'); job=multi('Jenis jabatan','jenis_jabatan')
    with st.expander('Organisasi & wilayah',icon=':material/account_tree:',expanded=False):
        group=multi('Kelompok penempatan','kelompok_penempatan')
        base=d[d.kelompok_penempatan.isin(group)] if group else d
        satker=multi('Unit Kerja / Satuan Kerja','satker',base)

f=d.copy()
for col in ['status','gender','usia_kelompok','pendidikan','golongan','jenis_jabatan','satker','kelompok_penempatan']:
    v=st.session_state.get('f_'+col,[])
    if v: f=f[f[col].isin(v)]
if age_range is not None and tuple(age_range)!=tuple(st.session_state.age_default): f=f[f.usia.between(*age_range)]
with st.sidebar:
    with st.container(border=True,key='filter_summary'):
        st.markdown(f'**{number(len(f))} / {number(len(d))} pegawai**')
        st.caption(f'{active_count()} filter aktif')
label,_,groupname=PAGES[page]
st.title(label, anchor="demografi-pegawai" if page=="demografi" else None)
st.caption('Direktorat Jenderal Prasarana Strategis · '+('Audit seluruh sumber' if page=='quality' else f'{number(len(f))} dari {number(len(d))} pegawai unik · {active_count()} filter aktif'))
if page!='quality' and f.empty:
    st.warning('Tidak ada pegawai yang cocok dengan kombinasi filter. Gunakan Reset semua filter.'); st.stop()

def metrics(items,n=4):
    for start in range(0,len(items),n):
        batch=items[start:start+n]
        cols=st.columns(len(batch))
        for c,(name,value) in zip(cols,batch): c.metric(name,value,border=True)

if page=='overview':
    items=[('Total pegawai',number(len(f))),('PNS',number(int(f.status.eq('PNS').sum()))),('PPPK',number(int(f.status.eq('PPPK').sum()))),('Unit Kerja / Satuan Kerja',number(f.satker.nunique())),('Laki-laki',number(int(f.gender.eq('Laki-laki').sum()))),('Perempuan',number(int(f.gender.eq('Perempuan').sum()))),('Rata-rata usia',decimal(f.usia.mean())+' th')]
    if f.status.eq('CPNS').any(): items.insert(3,('CPNS',number(int(f.status.eq('CPNS').sum()))))
    with st.container(border=True):
        metrics(items)
        st.subheader('Insight Eksekutif')
        insights=[]
        for col in ['status','gender','usia_kelompok','pendidikan','jenis_jabatan','satker']:
            t=counts(f,col); top=t[t.Jumlah.eq(t.Jumlah.max())]; names=', '.join(top[col].astype(str)); n=int(top.Jumlah.iloc[0])
            share=decimal(100*n/len(f))
            sentence=(f'Kategori terbanyak: {names} sebanyak {number(n)} pegawai ({share}%).' if len(top)==1 else f'Kategori dengan jumlah terbanyak yang sama: {names} — masing-masing {number(n)} pegawai ({share}%).')
            insights.append((SAFE[col],sentence))
        for start in range(0,len(insights),2):
            cols=st.columns(2,gap='medium')
            for c,(title,text) in zip(cols,insights[start:start+2]):
                with c.container(border=True):
                    st.markdown(f'**{title}**')
                    st.write(text)
        st.caption('Buka Demografi Pegawai untuk grafik, tabel, dan laporan unduhan.')
elif page=='demografi':
    sections=build_report(f)
    if scroll_request:
        component_html(scroll_request_html(*scroll_request), height=0, width=0, scrolling=False)
    metrics([('Total pegawai',number(len(f))),('Unit Kerja / Satuan Kerja',number(f.satker.nunique())),('Rata-rata usia',decimal(f.usia.mean())+' th'),('Median usia',decimal(f.usia.median())+' th')])
    with st.container(border=True):
        st.subheader('Unduh laporan Demografi Pegawai')
        st.caption('Mencakup seluruh grafik dan tabel dari hasil filter saat ini. PDF berpaginasi; PNG berupa satu gambar laporan panjang; XLSX berisi tabulasi per sheet.')
        fmt=st.selectbox('Format',['PDF','PNG','XLSX'],key='export_format')
        filters=[]
        for col in ['status','gender','usia_kelompok','pendidikan','golongan','jenis_jabatan','satker','kelompok_penempatan']:
            vals=st.session_state.get('f_'+col,[])
            if vals: filters.append(SAFE[col]+': '+', '.join(map(str,vals)))
        if age_range is not None and tuple(age_range)!=tuple(st.session_state.age_default): filters.append('Rentang usia: '+str(age_range[0])+'–'+str(age_range[1]))
        from hashlib import sha256
        source_name=upload.name if upload else choice.name
        context='; '.join(filters) or 'Semua pegawai'
        signature=(sha256(source+MASTER.read_bytes()).hexdigest(),source_name,tuple(filters),theme_name,fmt)
        if st.button('Siapkan unduhan',icon=':material/download:',key='prepare_report',type='primary'):
            try:
                with st.spinner('Membuat laporan…'):
                    payload=make_export(sections,fmt,theme,source_name,context,len(f))
                st.session_state.report_payload=(signature,payload)
            except Exception as e: st.error('Laporan tidak dapat dibuat: '+str(e))
        cached=st.session_state.get('report_payload')
        if cached and cached[0]==signature:
            mime={'PDF':'application/pdf','PNG':'image/png','XLSX':'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'}[fmt]
            st.download_button('Unduh '+fmt,cached[1],file_name='demografi_pegawai.'+fmt.lower(),mime=mime,icon=':material/download:')
    group=None
    for sec in sections:
        if group!=sec.group:
            group=sec.group; st.header(group)
        with st.container(border=True):
            st.subheader(sec.title, anchor=chart_anchor(sec.key))
            if sec.note: st.caption(sec.note)
            chart(report_figure(sec,theme),'report_'+sec.key)
            st.dataframe(sec.table.reset_index(),use_container_width=True,hide_index=True,height=min(550,40+35*len(sec.table)))
            st.caption('Total: '+number(sec.total)+' pegawai')
    if scroll_request:
        st.html(f'<span id="{ready_id(scroll_request[1])}" hidden></span>')
elif page=='quality':
    st.info('Audit memakai seluruh sumber, tidak dipengaruhi filter global.')
    metrics([('Baris sumber',number(q['baris_mentah'])),('Duplikat tambahan',number(q['duplikat_tambahan'])),('NIP konflik',number(q['nip_konflik'])),('Pegawai analisis',number(q['pegawai_analisis'])),('Pendidikan kosong',number(q['pendidikan_kosong_unik'])),('NIP kosong / invalid',number(q['nip_kosong']+q['nip_invalid'])),('Satuan kerja terkonfirmasi',number(q['satker_terverifikasi'])),('Lokasi terkonfirmasi',number(q['lokasi_terverifikasi']))])
    st.subheader('Indikator kesiapan data')
    for title,value in [('Kelengkapan NIP',100*(1-q['nip_kosong']/q['baris_mentah'])),('Keunikan NIP pada sumber',100*q['nip_unik']/q['baris_mentah']),('Kelengkapan pendidikan',100*(1-q['pendidikan_kosong_unik']/len(d))),('Cakupan validasi satker',100*q['satker_terverifikasi']/len(d)),('Cakupan validasi wilayah',100*q['lokasi_terverifikasi']/len(d))]:
        st.progress(min(1.,max(0.,value/100)),text=f'{title} sebanyak {decimal(value)}%')
    st.caption('Belum diverifikasi bukan berarti salah. Pendidikan kosong perlu verifikasi riwayat pendidikan; tidak diimputasi.')
    for k,title in [('kelengkapan','Kelengkapan atribut sumber'),('duplikat_per_atribut','Audit perbedaan atribut pada NIP berulang'),('audit_satker','Master & status validasi satker'),('provinsi_sumber','Provinsi dari sistem sumber (bukan lokasi penempatan)')]:
        with st.expander(title,expanded=k=='audit_satker'): table(audit[k],'audit_'+k)
    st.download_button('Unduh master satuan kerja',MASTER.read_bytes(),'master_satuan_kerja.csv','text/csv',icon=':material/download:')
elif page=='explorer':
    st.subheader('Tabulasi silang dinamis'); c1,c2=st.columns(2)
    row=c1.selectbox('Dimensi baris',list(SAFE),format_func=lambda x:SAFE[x]); col=c2.selectbox('Dimensi kolom',[x for x in SAFE if x!=row],format_func=lambda x:SAFE[x])
    table(matrix(f,row,col),'eksplorasi_agregat',True)
    st.caption('Hanya data agregat. NIP, nama, alamat, serta data pribadi tidak ditampilkan atau diekspor.')
