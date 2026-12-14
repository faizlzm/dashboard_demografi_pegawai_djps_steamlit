import io
from pathlib import Path
import pandas as pd
import pytest
from pipeline import ROOT, MASTER, SAFE, prepare, counts, matrix
from charts import bar, stacked, donut

@pytest.fixture
def source():
    def make(conflict=False):
        rows=[]
        for nip,status,gender,job,unit,edu in [('1'*18,'PNS','Laki-laki','Jabatan A','Sekretariat Direktorat Jenderal Prasarana Strategis','S1/D4'),('2'*18,'PPPK','Perempuan','Jabatan B, Pelaksanaan Prasarana Strategis Aceh','Sekretariat Direktorat Jenderal Prasarana Strategis',None)]:
            rows.append({'NIP':nip,'JENIS KELAMIN':gender,'STATUS PEGAWAI':status,'USIA':'30','GOLONGAN':'III/a' if status=='PNS' else 'IX','TINGKAT PENDIDIKAN':edu,'JENIS JABATAN':'JABATAN FUNGSIONAL','UNIT KERJA':unit,'JABATAN LENGKAP':job,'PROPINSI':'DKI JAKARTA','ALAMAT RUMAH':'A','RIWAYAT PENDIDIKAN':'S1/D4'})
        rows.append(dict(rows[0],**{'ALAMAT RUMAH':'B','USIA':'31' if conflict else '30'}))
        buf=io.BytesIO(); pd.DataFrame(rows).to_excel(buf,index=False,startrow=3,engine='openpyxl'); return buf.getvalue()
    return make

def test_dedup_and_conflict(source):
    d,q,a=prepare(source()); assert q['header_baris']==4 and q['baris_mentah']==3 and q['duplikat_tambahan']==1 and len(d)==2
    assert q['nip_konflik']==0 and q['pendidikan_kosong_unik']==1
    d,q,a=prepare(source(True)); assert len(d)==1 and q['nip_konflik']==1 and q['baris_konflik']==2

def test_aggregation(source):
    d,q,a=prepare(source())
    for c in SAFE: assert counts(d,c).Jumlah.sum()==2
    for c in SAFE:
        for c2 in SAFE:
            if c!=c2: assert matrix(d,c,c2).loc['Total','Total']==2
    assert matrix(d.iloc[:0],'status','gender').loc['Total','Total']==0
    assert not {'NIP','NAMA LENGKAP','ALAMAT RUMAH'}.intersection(d.columns)

def test_visuals(source):
    d,q,a=prepare(source())
    for col in ['usia_kelompok','pendidikan','golongan','jenis_jabatan','satker']:
        assert len(bar(d,col).data)>0
        assert len(bar(d,col,horizontal=True).data)>0
    for col,by in [('status','gender'),('usia_kelompok','pendidikan'),('satker','status')]:
        assert len(stacked(d,col,by).data)>0
        assert len(stacked(d,col,by,percent=True).data)>0
    assert len(donut(d,'gender').data)==1

def test_reference_validation(source):
    d,q,a=prepare(source()); assert q['lokasi_terverifikasi']==1
    assert d.loc[d.satker.str.contains('Aceh'),'provinsi_penempatan'].iloc[0]=='Belum diverifikasi'
    assert d.loc[d.kelompok_penempatan.eq('Pusat'),'provinsi_penempatan'].iloc[0]=='Pusat (Jakarta)'
    m=pd.read_csv(MASTER,dtype=str,keep_default_na=False); m.loc[m.nama_satker.str.contains('Aceh'),['status_validasi','provinsi_penempatan']]=['Terverifikasi','Aceh']
    d,q,a=prepare(source(),io.BytesIO(m.to_csv(index=False).encode())); assert q['lokasi_terverifikasi']==1

def test_actual_snapshot():
    files=list((ROOT/'data/raw').glob('laporan-pegawai-1795404093676.xlsx'))
    if not files: pytest.skip('Salin snapshot asli untuk pengujian benchmark.')
    d,q,a=prepare(files[0]); assert len(d)==1304 and q['baris_mentah']==1318 and q['duplikat_tambahan']==14
    assert d.satker.nunique()==39 and int(d.status.eq('PNS').sum())==869 and q['lokasi_terverifikasi']==239

from reporting import build_report
from charts import report_figure
from themes import THEMES, DEFAULT
from lakin import ORDER, SATKERS, EDU_DESC, short_org
from exporters import make_export


def test_lakin_order_and_age(source):
    d,q,a=prepare(source()); assert set(d.usia_kelompok)=={'26–30'}
    assert ORDER['status']==['PNS','PPPK','CPNS']
    assert SATKERS.index('Satuan Kerja Pelaksanaan Prasarana Strategis Bengkulu')<SATKERS.index('Satuan Kerja Pelaksanaan Prasarana Strategis Jambi')
    assert EDU_DESC[:3]==['S3','S2','S1/D4']
    # Orders must be applied to both axes, not to the displayed quantities.
    t=matrix(d,'status','gender'); assert list(t.index)==['PNS','PPPK','Total'] and list(t.columns)==['Laki-laki','Perempuan','Total']


def test_report_order_and_themes(source):
    d,_,_=prepare(source()); sections=build_report(d)
    assert len(sections)==11
    for sec in sections:
        assert sec.total==(1 if sec.key in ['pns','pppk'] else 2)
        for theme in THEMES.values():
            fig=report_figure(sec,theme)
            if sec.kind=='donut': assert list(fig.data[0].labels)==sec.rows.index.tolist()
            elif sec.kind=='horizontal': assert list(fig.data[0].customdata)==sec.rows.index.tolist()
            else: assert list(fig.data[0].x)==sec.rows.index.tolist()
    # PPPK-only must still render PNS/CPNS section as an empty state.
    sec=next(x for x in build_report(d[d.status.eq('PPPK')]) if x.key=='pns'); assert sec.total==0; assert len(report_figure(sec,THEMES[DEFAULT]).data)==0


def test_exports(source):
    import zipfile
    from PIL import Image
    d,_,_=prepare(source()); sections=build_report(d); theme=THEMES[DEFAULT]
    pdf=make_export(sections,'PDF',theme,'snapshot.xlsx','Semua',len(d)); assert pdf.startswith(b'%PDF')
    png=make_export(sections,'PNG',theme,'snapshot.xlsx','Semua',len(d)); assert Image.open(io.BytesIO(png)).format=='PNG'
    xlsx=make_export(sections,'XLSX',theme,'snapshot.xlsx','Semua',len(d)); z=zipfile.ZipFile(io.BytesIO(xlsx)); assert z.testzip() is None
    assert len([x for x in z.namelist() if x.startswith('xl/worksheets/sheet') and x.endswith('.xml')])==12


def test_chart_navigation(source):
    from components.chart_navigation import CHART_GROUPS, TOP, chart_anchor, chart_targets, select_chart, ready_id, scroll_request_html
    d,_,_=prepare(source())
    sections=build_report(d)
    items=[(key,label) for _,group in CHART_GROUPS for key,label in group]
    assert items==[(sec.key,sec.title) for sec in sections]
    anchors=[chart_anchor(key) for key,_ in items]
    assert len(set(anchors))==11
    assert list(chart_targets())==[TOP]+anchors
    for page in ['overview','demografi','quality','explorer']:
        state={'page':page,'f_status':['PNS'],'f_satker':['Aceh'],'theme_name':'Biru Institusional'}
        for i,anchor in enumerate([TOP]+anchors,1):
            select_chart(state,anchor)
            assert state['page']=='demografi' and state['chart_scroll_request']==(anchor,i)
            assert state['f_status']==['PNS'] and state['f_satker']==['Aceh']
            assert state['theme_name']=='Biru Institusional'
            html=scroll_request_html(anchor,i)
            assert anchor in html and ready_id(i) in html and 'scrollIntoView' in html
        with pytest.raises(ValueError): select_chart(state,'not-a-chart')


def test_demografi_menu_toggle():
    from components.chart_navigation import TOP, toggle_demografi, select_chart, chart_anchor
    for page in ['overview', 'quality', 'explorer']:
        state = {'page': page, 'f_status': ['PNS'], 'f_kelompok_penempatan': ['Pusat'], 'theme_name': 'Biru Institusional'}
        toggle_demografi(state)
        assert state['page'] == 'demografi' and state['demografi_menu_open'] is True
        assert state['chart_scroll_request'] == (TOP, 1)
        toggle_demografi(state)
        assert state['page'] == 'demografi' and state['demografi_menu_open'] is False
        assert 'chart_scroll_request' not in state
        toggle_demografi(state)
        assert state['demografi_menu_open'] is True and state['chart_scroll_request'] == (TOP, 2)
        select_chart(state, chart_anchor('pns'))
        assert state['chart_scroll_request'] == (chart_anchor('pns'), 3)
        assert state['f_status'] == ['PNS'] and state['f_kelompok_penempatan'] == ['Pusat']
        assert state['theme_name'] == 'Biru Institusional'
