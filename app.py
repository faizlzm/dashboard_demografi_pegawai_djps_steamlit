from pathlib import Path
from io import BytesIO
import pandas as pd
import streamlit as st
from pipeline import prepare,counts,matrix,order_values,LABELS,UNKNOWN
from charts import bar,donut
from reference import MASTER

st.set_page_config(page_title='Demografi Pegawai DJPS',layout='wide')
ROOT=Path(__file__).resolve().parent
st.markdown('''<style>
.block-container {max-width: 1600px;padding-top: 1rem;padding-bottom:3rem;}
[data-testid="stMetric"] {background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:9px 14px;}
[data-testid="stSidebar"] {border-right:1px solid #e2e8f0;}
[data-testid="stMetricValue"] {font-weight:700;}
[data-testid="stMetricValue"] > div {font-size:1.8rem;}
h1 {font-size:2.25rem;}
h2 {font-size:1.35rem;}
[data-testid="stSidebar"] .block-container {padding-top:1rem;}
</style>''',unsafe_allow_html=True)

@st.cache_data(show_spinner='Memvalidasi data pegawai…')
def load(payload, master_payload):
    master=pd.read_csv(BytesIO(master_payload),dtype=str,keep_default_na=False)
    return prepare(BytesIO(payload),master)

def fmt(n): return f'{n:,}'.replace(',','.')
def pct(n,total): return f'{100*n/max(total,1):.1f}%'.replace('.',',')
def metric(col,label,n,help_text=None): col.metric(label,fmt(n),help=help_text)

def plot(fig,key): st.plotly_chart(fig,use_container_width=True,key=key,config={'displaylogo':False,'responsive':True})

def table(t,key):
    st.dataframe(t,hide_index=True,use_container_width=True)
    st.download_button('Unduh tabel CSV',t.to_csv(index=False).encode('utf-8-sig'),f'{key}.csv','text/csv',key='dl_'+key)

def filters(d):
    f=d.copy()
    with st.sidebar:
        st.subheader('Filter global')
        if st.button('Reset semua filter',use_container_width=True):
            for k in list(st.session_state):
                if k.startswith('f_'): del st.session_state[k]
            st.rerun()
        # Independent options avoid invalid widget state across reruns.
        for field in ['status','gender','unit','satker','pendidikan','jabatan','golongan','kelompok_usia','status_satker','provinsi_penempatan']:
            opts=order_values(f[field] if field=='satker' else d[field],field)
            key='f_'+field
            if key in st.session_state:
                valid_selection=[v for v in st.session_state[key] if v in opts]
                if valid_selection!=st.session_state[key]: st.session_state[key]=valid_selection
            chosen=st.multiselect(LABELS[field],opts,key='f_'+field,placeholder='Semua')
            if chosen: f=f[f[field].isin(chosen)]
        ages=d.usia.dropna()
        if not ages.empty and ages.min()<ages.max():
            lo,hi=int(ages.min()),int(ages.max())
            interval=st.slider('Rentang usia',lo,hi,(lo,hi),key='f_usia')
            if interval!=(lo,hi): f=f[f.usia.between(*interval)]
        st.caption(f'{fmt(len(f))} dari {fmt(len(d))} pegawai')
    return f

st.sidebar.title('DIREKTORAT JENDERAL PRASARANA STRATEGIS')
page=st.sidebar.radio('Navigasi',['Ringkasan eksekutif','Demografi pegawai','Kepegawaian & golongan','Unit kerja & satuan kerja','Kualitas data','Eksplorasi agregat'])
with st.sidebar.expander('Sumber data',expanded='uploaded' not in st.session_state):
    uploaded=st.file_uploader('Unggah laporan pegawai (.xlsx)',type=['xlsx'],key='uploaded')
    local=sorted((ROOT/'data'/'raw').glob('*.xlsx'))
    path=st.selectbox('File lokal',local,format_func=lambda p:p.name) if local and uploaded is None else None
st.title(page)
st.caption('DIREKTORAT JENDERAL PRASARANA STRATEGIS · Dashboard demografi pegawai')
if uploaded is None and path is None:
    st.info('Unggah laporan Excel melalui panel Sumber data, atau simpan file di folder data/raw.')
    st.stop()
try: d,q=load(uploaded.getvalue() if uploaded else path.read_bytes(),MASTER.read_bytes())
except Exception as e:
    st.error(f'Gagal memproses sumber data: {type(e).__name__}. Pastikan format dan kolom sesuai README.')
    st.stop()
if q['nip_konflik'] or q['nip_kosong']: st.warning('Sebagian baris dikarantina karena identitas kosong atau konflik. Lihat Kualitas data.')
f=filters(d)
st.caption(f'Konteks filter: {fmt(len(f))} / {fmt(len(d))} pegawai unik · Usia mengikuti snapshot Excel · Internal')
if f.empty and page!='Kualitas data':
    st.warning('Tidak ada pegawai yang sesuai dengan kombinasi filter. Ubah atau reset filter.')
    st.stop()

if page=='Ringkasan eksekutif':
    a,b,c,e=st.columns(4)
    metric(a,'Total pegawai',len(f)); metric(b,'PNS',int(f.status.eq('PNS').sum())); metric(c,'PPPK',int(f.status.eq('PPPK').sum())); metric(e,'Unit / satker (indikatif)',f.satker.nunique(),'Kategori termasuk hasil ekstraksi belum tervalidasi.')
    a,b,c,e=st.columns(4)
    metric(a,'Laki-laki',int(f.gender.eq('Laki-laki').sum())); metric(b,'Perempuan',int(f.gender.eq('Perempuan').sum())); c.metric('Rata-rata usia',f'{f.usia.mean():.1f}'.replace('.',',')+' th' if f.usia.notna().any() else '—'); e.metric('Pendidikan tercatat',pct(int(f.pendidikan.ne(UNKNOWN).sum()),len(f)))
    a,b=st.columns([1.2,1])
    with a:
        with st.container(border=True):
            st.subheader('Status kepegawaian')
            st.caption('Pilih batang untuk memfilter berdasarkan status.')
            event=st.plotly_chart(bar(f,'status','gender'),use_container_width=True,key='status_selection',on_select='rerun',selection_mode='points',config={'displaylogo':False})
            selected=list(dict.fromkeys(p.get('x') for p in event.selection.points if p.get('x') in f.status.unique()))
            if selected:
                def apply_status(): st.session_state['f_status']=selected
                st.button('Terapkan pilihan chart',on_click=apply_status,key='apply_status')
    with b:
        with st.container(border=True):
            st.subheader('Komposisi jenis kelamin');plot(donut(f),'overview_gender')
    a,b=st.columns(2)
    with a:
        with st.container(border=True): st.subheader('Distribusi kelompok usia');plot(bar(f,'kelompok_usia'),'overview_age')
    with b:
        with st.container(border=True): st.subheader('Distribusi pendidikan');plot(bar(f,'pendidikan',horizontal=True),'overview_edu')
    st.subheader('Jenis jabatan');table(matrix(f,'jabatan','gender'),'jabatan_ringkasan')
    st.subheader('Insight eksekutif')
    for field in ['status','kelompok_usia','pendidikan','satker']:
        s=f[field].value_counts(); st.write(f'**{LABELS[field]} terbanyak:** {s.index[0]} — {fmt(int(s.iloc[0]))} pegawai ({pct(s.iloc[0],len(f))}).')
elif page=='Demografi pegawai':
    a,b,c,e=st.columns(4)
    for col,label,val in zip([a,b,c,e],['Rata-rata usia','Median usia','Usia minimum','Usia maksimum'],[f.usia.mean(),f.usia.median(),f.usia.min(),f.usia.max()]): col.metric(label,'—' if pd.isna(val) else f'{val:.1f}'.replace('.',',')+' th')
    a,b=st.columns(2)
    with a: st.subheader('Usia');plot(bar(f,'kelompok_usia'),'demo_age')
    with b: st.subheader('Jenis kelamin');plot(donut(f),'demo_gender')
    st.subheader('Pendidikan menurut kelompok usia')
    mode=st.radio('Satuan',['Jumlah','Persentase dalam kelompok'],horizontal=True,key='edu_mode')
    plot(bar(f,'kelompok_usia','pendidikan',percent=mode!='Jumlah',height=420),'edu_age')
    a,b=st.columns(2)
    with a: st.subheader('Usia menurut status');plot(bar(f,'kelompok_usia','status'),'age_status')
    with b: st.subheader('Pendidikan menurut status');plot(bar(f,'pendidikan','status',horizontal=True),'edu_status')
    st.subheader('Pendidikan × usia');table(matrix(f,'kelompok_usia','pendidikan'),'usia_pendidikan')
elif page=='Kepegawaian & golongan':
    st.subheader('Status kepegawaian × jenis kelamin');plot(bar(f,'status','gender'),'job_status')
    order=st.radio('Urutan golongan',['Hierarki','Jumlah terbesar'],horizontal=True)
    for status in ['PNS','PPPK']:
        sub=f[f.status.eq(status)]
        st.subheader(f'Golongan {status} · {fmt(len(sub))} pegawai')
        if sub.empty: st.info('Tidak ada pegawai pada kategori ini.');continue
        a,b=st.columns([1.3,1])
        with a: plot(bar(sub,'golongan','gender',ranked=order!='Hierarki'),'rank_'+status)
        with b: table(matrix(sub,'golongan','gender'),'matrix_'+status)
    st.subheader('Jenis jabatan');table(matrix(f,'jabatan','gender'),'job_matrix')
elif page=='Unit kerja & satuan kerja':
    st.caption('Satuan kerja wilayah diturunkan dari JABATAN LENGKAP; status validasi mengikuti master referensi.')
    st.write(f"**Satker terverifikasi:** {fmt(int(f.status_satker.eq('Terverifikasi').sum()))} dari {fmt(len(f))} pegawai. **Lokasi terverifikasi:** {fmt(int(f.status_lokasi.eq('Terverifikasi').sum()))}.")
    top=st.selectbox('Jumlah unit pada grafik',[5,10,20,'Semua'],index=1)
    search=st.text_input('Cari unit / satuan kerja')
    u=f[f.satker.str.contains(search,case=False,regex=False)] if search else f
    if u.empty: st.info('Unit tidak ditemukan.');st.stop()
    names=u.satker.value_counts().head(top if isinstance(top,int) else len(u)).index
    plot(bar(u[u.satker.isin(names)],'satker','status',horizontal=True,ranked=True,height=max(350,40*len(names)+80)),'units')
    st.subheader('Matriks seluruh unit hasil pencarian');table(matrix(u,'satker','status'),'unit_matrix')
    unit=st.selectbox('Drill-down profil unit',order_values(u.satker,'satker'))
    sub=u[u.satker.eq(unit)]
    st.metric('Total pegawai unit',fmt(len(sub)))
    a,b=st.columns(2)
    with a: plot(bar(sub,'kelompok_usia','status'),'unit_age')
    with b: plot(bar(sub,'pendidikan',horizontal=True),'unit_edu')
    table(matrix(sub,'jabatan','gender'),'unit_job')
elif page=='Kualitas data':
    st.info('Audit berikut berlaku pada seluruh sumber Excel sebelum filter demografi.')
    a,b,c,e=st.columns(4)
    metric(a,'Baris sumber',q['baris_mentah']);metric(b,'Duplikat tambahan',q['duplikat_tambahan']);metric(c,'NIP konflik',q['nip_konflik']);metric(e,'Pegawai analisis',q['pegawai_analisis'])
    st.write(f"Header: baris {q['header_baris']} · {q['kolom']} kolom · {q['nip_kosong']} NIP kosong · {q['usia_tidak_valid_atau_kosong']} usia kosong/tidak valid · {q['golongan_tidak_sesuai']} golongan tidak sesuai pola · {q['satker_ekstraksi']} penempatan diekstraksi.")
    st.subheader('Kelengkapan atribut analisis');table(q['kelengkapan'],'kelengkapan')
    st.caption('Kelengkapan dihitung pada baris mentah setelah standardisasi dasar. Bukan skor kesiapan komposit.')
    st.subheader('Lima temuan dan tindak lanjut')
    issues=pd.DataFrame([
        ['Header Excel',f"Baris {q['header_baris']}",'Otomatis','Deteksi header setiap unggahan'],
        ['Duplikasi NIP',fmt(q['duplikat_tambahan']),'Ditangani analitis','Validasi riwayat pada sistem sumber'],
        ['Pendidikan kosong',fmt(q['pendidikan_kosong_unik']),'Perlu verifikasi' if q['pendidikan_kosong_unik'] else 'Lengkap','Periksa riwayat dan ijazah'],
        ['Satuan kerja',f"{fmt(q['satker_terverifikasi'])}/{fmt(len(d))}",'Perlu verifikasi' if q['satker_terverifikasi']<len(d) else 'Terverifikasi','Lengkapi master satuan kerja'],
        ['Lokasi penempatan',f"{fmt(q['lokasi_terverifikasi'])}/{fmt(len(d))}",'Perlu verifikasi' if q['lokasi_terverifikasi']<len(d) else 'Terverifikasi','Validasi penempatan melalui master'],
    ],columns=['Temuan','Kondisi','Status','Tindak lanjut'])
    table(issues,'tindak_lanjut')
    st.subheader('Audit duplikasi per atribut');table(q['duplikat_per_atribut'],'audit_duplikasi')
    st.caption('Hanya jumlah NIP berulang; tidak ada NIP, alamat, atau nilai atribut pribadi.')
    st.write(f"Pendidikan kosong dengan riwayat pendidikan pada baris terpilih: {q['pendidikan_kosong_dengan_riwayat']}. Riwayat tidak dipakai untuk imputasi otomatis.")
    st.subheader('Master satuan kerja dan validasi lokasi');table(q['audit_satker'],'audit_satker')
    st.download_button('Unduh master referensi untuk diverifikasi',MASTER.read_bytes(),'master_satuan_kerja.csv','text/csv')
    st.subheader('Provinsi yang tercatat pada sumber');table(q['provinsi_sumber'],'provinsi_sumber')
    st.caption('Provinsi pada sumber tidak dianggap sebagai lokasi penempatan. Indikasi wilayah dari nama satker bukan bukti lokasi fisik.')
    st.subheader('Aturan validasi');st.markdown('NIP identik dan atribut analitis konsisten dihitung sekali. NIP kosong dan konflik dikarantina. Usia di luar 15–80 atau bukan bilangan bulat ditandai tidak valid. Pendidikan tidak diketahui dipertahankan. Data mentah tidak diubah.')

else:
    st.subheader('Eksplorasi tabulasi silang')
    st.caption('Hanya tabel agregat; tidak ada NIP, nama, alamat atau tanggal lahir. Gunakan di lingkungan internal berizin.')
    dims=['status','gender','kelompok_usia','golongan','pendidikan','jabatan','unit','satker']
    a,b=st.columns(2)
    row=a.selectbox('Dimensi baris',dims,format_func=lambda v:LABELS[v])
    col=b.selectbox('Dimensi kolom',[v for v in dims if v!=row],format_func=lambda v:LABELS[v])
    table(matrix(f,row,col),'explorer')
