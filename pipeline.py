"""Shared data preparation for notebook and Streamlit. No personal IDs in output."""
from __future__ import annotations
import re
import pandas as pd
from reference import enrich

UNKNOWN = 'Tidak diketahui'
FIELDS = {'NIP':'id','STATUS PEGAWAI':'status','JENIS KELAMIN':'gender','USIA':'usia','GOLONGAN':'golongan','TINGKAT PENDIDIKAN':'pendidikan_asli','JENIS JABATAN':'jabatan','UNIT KERJA':'unit','JABATAN LENGKAP':'jabatan_lengkap'}
DIMENSIONS = ['status','gender','usia','golongan','pendidikan_asli','jabatan','unit','jabatan_lengkap']
EDU = ['Di bawah SM/D-3','SM/D-3','S1/D4','S2','S3',UNKNOWN]
GENDER = ['Laki-laki','Perempuan',UNKNOWN]
STATUS = ['PNS','PPPK',UNKNOWN]
LABELS = {'status':'Status kepegawaian','gender':'Jenis kelamin','usia':'Usia','kelompok_usia':'Kelompok usia','golongan':'Golongan','pendidikan':'Pendidikan','pendidikan_asli':'Pendidikan asli','jabatan':'Jenis jabatan','unit':'Unit kerja induk','satker':'Unit / satuan kerja'}
LABELS.update({'provinsi_administratif':'Provinsi tercatat pada sumber','provinsi_penempatan':'Provinsi penempatan terverifikasi','status_satker':'Status validasi satker','status_lokasi':'Status validasi lokasi','indikasi_wilayah':'Indikasi wilayah (belum tentu lokasi fisik)'})
SAFE = ['status','gender','usia','kelompok_usia','golongan','pendidikan','pendidikan_asli','jabatan','unit','satker','provinsi_administratif','provinsi_penempatan','status_satker','status_lokasi','indikasi_wilayah']

def clean_text(s):
    return s.astype('string').str.replace(r'\s+', ' ', regex=True).str.strip().replace('',pd.NA)

def read_source(source):
    probe = pd.read_excel(source, header=None, nrows=20, dtype=str)
    header = next((i for i,row in probe.iterrows() if {'NIP','STATUS PEGAWAI','USIA'}.issubset({str(v).strip().upper() for v in row})),None)
    if header is None: raise ValueError('Header NIP, STATUS PEGAWAI dan USIA tidak ditemukan pada 20 baris pertama.')
    if hasattr(source,'seek'): source.seek(0)
    raw = pd.read_excel(source,header=header,dtype=str)
    raw.columns = [str(c).strip().upper() for c in raw.columns]
    return raw.dropna(how='all'), header+1

def prepare(source, master=None):
    raw, header = read_source(source)
    missing = set(FIELDS)-set(raw.columns)
    if missing: raise ValueError('Kolom wajib tidak tersedia: '+', '.join(sorted(missing)))
    x = raw[list(FIELDS)].rename(columns=FIELDS).copy()
    x['provinsi_administratif']=raw['PROPINSI'] if 'PROPINSI' in raw else pd.NA
    for c in x: x[c]=clean_text(x[c])
    x['id']=x['id'].str.replace(r'\s+','',regex=True)
    x['status']=x['status'].str.upper()
    x['gender']=x['gender'].str.lower().map({'laki-laki':'Laki-laki','perempuan':'Perempuan'})
    x['pendidikan_asli']=x['pendidikan_asli'].str.upper()
    x['jabatan']=x['jabatan'].str.upper()
    x['usia']=pd.to_numeric(x['usia'],errors='coerce')
    bad_age=x['usia'].notna() & ~x['usia'].between(15,80)
    x.loc[bad_age,'usia']=float('nan')
    x['usia']=x['usia'].where(x['usia'].mod(1).eq(0))
    invalid_age=int(x['usia'].isna().sum())
    invalid_id=x['id'].isna()
    valid=x.loc[~invalid_id].copy()
    # A conflicting duplicate is quarantined rather than arbitrarily choosing a row.
    conflicts=valid.groupby('id')[DIMENSIONS+['provinsi_administratif']].nunique(dropna=False).gt(1).any(axis=1)
    conflict_ids=conflicts[conflicts].index
    eligible=valid.loc[~valid['id'].isin(conflict_ids)]
    d=eligible.drop_duplicates('id').copy()
    quality={'baris_mentah':len(raw),'kolom':len(raw.columns),'header_baris':header,'nip_kosong':int(invalid_id.sum()),'nip_unik':int(valid['id'].nunique()),'duplikat_tambahan':int(valid['id'].duplicated().sum()),'nip_konflik':len(conflict_ids),'baris_konflik':int(valid['id'].isin(conflict_ids).sum()),'usia_tidak_valid_atau_kosong':invalid_age,'pegawai_analisis':len(d)}
    quality['kelengkapan']=pd.DataFrame({'Atribut':list(LABELS.get(c,c) for c in DIMENSIONS),'Kosong / tidak valid':[int(x[c].isna().sum()) for c in DIMENSIONS]})
    quality['kelengkapan']['Lengkap (%)']=(1-quality['kelengkapan']['Kosong / tidak valid']/max(len(raw),1))*100
    for c in ['status','gender','golongan','pendidikan_asli','jabatan','unit']: d[c]=d[c].fillna(UNKNOWN)
    def edu(v):
        if v in ['SD','SLTP','SLTA','SMP','SMA','SMK','D1','D2','D-1','D-2']: return EDU[0]
        if v in ['D3','D-3','SM/D-3']: return EDU[1]
        if v in ['S1','D4','D-4','S1/D4']: return 'S1/D4'
        if v in ['S2','S3']: return v
        return UNKNOWN if v==UNKNOWN else 'Lainnya: '+v
    d['pendidikan']=d['pendidikan_asli'].map(edu)
    # Explicit bins are left-inclusive: 20–24, 25–29, etc.
    d['kelompok_usia']=d['usia'].map(lambda a: f'{int(a)//5*5}–{int(a)//5*5+4}' if pd.notna(a) else UNKNOWN)
    sat=d['jabatan_lengkap'].str.extract(r'(?:^|,\s*)((?:Satuan Kerja )?Pelaksanaan Prasarana Strategis [^,]+)',expand=False).str.strip()
    sat=sat.str.replace(r'^Pelaksanaan Prasarana Strategis ', 'Satuan Kerja Pelaksanaan Prasarana Strategis ',regex=True)
    d['satker']=sat.fillna(d['unit'])
    quality['satker_ekstraksi']=int(sat.notna().sum())
    quality['golongan_tidak_sesuai']=int((~d.apply(lambda r: bool(re.fullmatch(r'(?:I|II|III|IV)/[a-e]',r.golongan)) if r.status=='PNS' else bool(re.fullmatch(r'[IVX]+',r.golongan)) if r.status=='PPPK' else False,axis=1)).sum()) if len(d) else 0
    # Count non-identical source fields among repeated identities; never export IDs.
    repeated=valid.loc[valid['id'].duplicated(keep=False),'id']
    aux=raw.loc[raw.index.isin(valid.index)].copy()
    aux['_id_audit']=valid['id']
    aux=aux[aux['_id_audit'].isin(repeated)]
    quality['duplikat_per_atribut']=pd.DataFrame([{'Atribut':c,'NIP berulang dengan nilai berbeda':int(aux.groupby('_id_audit')[c].nunique(dropna=False).gt(1).sum())} for c in raw.columns if c not in ['NIP']])
    quality['duplikat_per_atribut']=quality['duplikat_per_atribut'].query('`NIP berulang dengan nilai berbeda` > 0').reset_index(drop=True)
    quality['pendidikan_kosong_unik']=int(d.pendidikan.eq(UNKNOWN).sum())
    quality['pendidikan_kosong_dengan_riwayat']=int(raw.loc[d.index[d.pendidikan.eq(UNKNOWN)],'RIWAYAT PENDIDIKAN'].fillna('').str.strip().ne('').sum()) if 'RIWAYAT PENDIDIKAN' in raw else 0
    d['provinsi_administratif']=d['provinsi_administratif'].fillna(UNKNOWN)
    quality['provinsi_sumber']=d['provinsi_administratif'].value_counts().rename_axis('Provinsi tercatat').reset_index(name='Jumlah')
    assert d['id'].is_unique
    assert len(d)==quality['nip_unik']-quality['nip_konflik']
    d,quality['audit_satker']=enrich(d,master)
    quality['satker_terverifikasi']=int(d.status_satker.eq('Terverifikasi').sum())
    quality['lokasi_terverifikasi']=int(d.status_lokasi.eq('Terverifikasi').sum())
    return d[SAFE].reset_index(drop=True),quality

def order_values(values, field):
    vals=list(dict.fromkeys(str(v) for v in values if pd.notna(v)))
    preferred={'status':STATUS,'gender':GENDER,'pendidikan':EDU}.get(field,[])
    roman={'I':1,'II':2,'III':3,'IV':4,'V':5,'VI':6,'VII':7,'VIII':8,'IX':9,'X':10,'XI':11,'XII':12,'XIII':13,'XIV':14,'XV':15,'XVI':16,'XVII':17}
    if field=='golongan': return sorted(vals,key=lambda v:(roman.get(v.split('/')[0],999),v))
    if field=='kelompok_usia': return sorted(vals,key=lambda v:int(v.split('–')[0]) if v.split('–')[0].isdigit() else 999)
    return [v for v in preferred if v in vals]+sorted(set(vals)-set(preferred))

def counts(d, field, split=None):
    keys=[field]+([split] if split else [])
    a=d.groupby(keys,dropna=False).size().rename('Jumlah').reset_index()
    a['Persentase']=a['Jumlah']/max(len(d),1)*100
    return a

def matrix(d, row, col):
    if d.empty: return pd.DataFrame(columns=[row,'Total'])
    m=pd.crosstab(d[row],d[col]).reindex(index=order_values(d[row],row),columns=order_values(d[col],col),fill_value=0)
    m['Total']=m.sum(axis=1)
    m.loc['Total keseluruhan']=m.sum(axis=0)
    return m.reset_index().rename_axis(None,axis=1)
