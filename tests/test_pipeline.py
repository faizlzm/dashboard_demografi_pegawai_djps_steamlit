from io import BytesIO
from pathlib import Path
import sys
import pandas as pd
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pipeline import prepare, matrix, counts, order_values, SAFE
from charts import bar,donut

def source():
    a={'NIP':'001','STATUS PEGAWAI':'PNS','JENIS KELAMIN':'Laki-laki','USIA':25,'GOLONGAN':'III/a','TINGKAT PENDIDIKAN':'S1/D4','JENIS JABATAN':'JABATAN FUNGSIONAL','UNIT KERJA':'Sekretariat','JABATAN LENGKAP':'Staf, Pelaksanaan Prasarana Strategis Bali, Sekretariat'}
    b={**a,'NIP':'002','STATUS PEGAWAI':'PPPK','GOLONGAN':'IX','TINGKAT PENDIDIKAN':None,'USIA':29,'JENIS KELAMIN':'Perempuan'}
    c={**a,'NIP':'003'}
    rows=[a,a,b,c,{**c,'USIA':30},{**a,'NIP':None}]
    bio=BytesIO();pd.DataFrame(rows).to_excel(bio,index=False,startrow=3);bio.seek(0);return bio

def test_dedup_and_conflict():
    d,q=prepare(source());assert len(d)==2;assert q['nip_konflik']==1;assert q['duplikat_tambahan']==2;assert q['nip_kosong']==1;assert q['header_baris']==4;assert list(d)==SAFE
    assert d.pendidikan.eq('Tidak diketahui').sum()==1;assert d.kelompok_usia.eq('25–29').all();assert d.satker.str.endswith('Bali').all()

def test_aggregation():
    d,_=prepare(source());assert matrix(d,'status','gender').iloc[-1]['Total']==len(d);assert counts(d,'pendidikan').Jumlah.sum()==len(d);assert order_values(['XI','I','IX'],'golongan')==['I','IX','XI'];assert matrix(d.iloc[:0],'status','gender').empty

def test_visuals():
    d,_=prepare(source());assert len(bar(d,'status','gender').data)==2;assert len(bar(d,'kelompok_usia','pendidikan',percent=True).data)==2;assert donut(d).data

def test_reference_validation():
    from reference import COLS
    d,q=prepare(source(),pd.DataFrame(columns=COLS))
    assert len(d)==2 and q['lokasi_terverifikasi']==0
    assert d.provinsi_penempatan.eq('Tidak diketahui').all()
    row=dict(unit_induk='Sekretariat',nama_satker='Satuan Kerja Pelaksanaan Prasarana Strategis Bali',kode_satker='',provinsi_penempatan='Bali',status_validasi='Terverifikasi',sumber_validasi='',indikasi_wilayah='Bali')
    m=pd.DataFrame([row]);d,q=prepare(source(),m);assert q['lokasi_terverifikasi']==0
    m.loc[0,'sumber_validasi']='Dokumen uji sintetis';d,q=prepare(source(),m);assert q['lokasi_terverifikasi']==2
    assert d.provinsi_penempatan.eq('Bali').all()
    with pytest.raises(ValueError): prepare(source(),pd.concat([m,m]))
