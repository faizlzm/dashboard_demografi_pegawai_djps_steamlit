from pathlib import Path
import io, json, re
import pandas as pd
from reference import ROOT, MASTER, UNKNOWN, load_master, enrich

REQUIRED=['NIP','JENIS KELAMIN','STATUS PEGAWAI','USIA','GOLONGAN','TINGKAT PENDIDIKAN','JENIS JABATAN','UNIT KERJA','JABATAN LENGKAP','PROPINSI']
from lakin import EDU, AGE, PNS, PPPK, ORDER, ordered
SAFE={'status':'Status kepegawaian','gender':'Jenis kelamin','usia_kelompok':'Kelompok usia','pendidikan':'Pendidikan','golongan':'Golongan','jenis_jabatan':'Kelompok jabatan','unit_induk':'Unit kerja induk','satker':'Unit Kerja / Satuan Kerja','provinsi_penempatan':'Wilayah penempatan','kelompok_penempatan':'Kelompok penempatan','status_validasi':'Validasi satuan kerja'}

def read_raw(source):
    if isinstance(source,bytes): source=io.BytesIO(source)
    with pd.ExcelFile(source,engine='openpyxl') as f:
        preview=pd.read_excel(f,header=None,nrows=30,dtype=str)
        header=next((i for i,row in preview.iterrows() if set(REQUIRED).issubset({str(v).strip().upper() for v in row})),None)
        if header is None: raise ValueError('Header dengan atribut wajib tidak ditemukan pada 30 baris pertama.')
        d=pd.read_excel(f,header=header,dtype=str)
    d.columns=d.columns.str.strip().str.upper()
    d=d.dropna(how='all').reset_index(drop=True)
    return d,int(header)+1

def clean_text(s):
    return s.astype('string').str.replace(r'\s+',' ',regex=True).str.strip().replace('',pd.NA)

def prepare(source, master=MASTER):
    raw,header=read_raw(source)
    r=raw.copy()
    for c in r.columns: r[c]=clean_text(r[c])
    nip=r.NIP
    valid=nip.str.fullmatch(r'\d{18}').fillna(False)
    candidate=r.loc[valid].copy()
    groups=candidate.groupby('NIP',sort=False)
    repeated=groups.size().loc[lambda s:s>1].index
    variation=groups.nunique(dropna=False)
    conflict_cols=[c for c in REQUIRED if c!='NIP']
    conflicts=variation.index[variation[conflict_cols].gt(1).any(axis=1)]
    unique=candidate.loc[~candidate.NIP.isin(conflicts)].drop_duplicates('NIP').reset_index(drop=True)
    d=pd.DataFrame({'status':unique['STATUS PEGAWAI'].str.upper(),'gender':unique['JENIS KELAMIN'].str.capitalize(),'usia':pd.to_numeric(unique.USIA,errors='coerce'),'golongan':unique.GOLONGAN,'pendidikan_asli':unique['TINGKAT PENDIDIKAN'],'jenis_jabatan':unique['JENIS JABATAN'].str.title(),'unit_induk':unique['UNIT KERJA'],'jabatan_lengkap':unique['JABATAN LENGKAP'],'provinsi_sumber':unique.PROPINSI})
    d.gender=d.gender.replace({'Laki-Laki':'Laki-laki'})
    d.usia=d.usia.where(d.usia.between(15,84))
    d['usia_kelompok']=d.usia.map(lambda v: ('15–20' if v <= 20 else f'{(int(v)-1)//5*5+1}–{(int(v)-1)//5*5+5}') if pd.notna(v) else UNKNOWN)
    d['pendidikan']=d.pendidikan_asli.str.upper().replace({'SD':'Di bawah D3','SLTP':'Di bawah D3','SLTA':'Di bawah D3'})
    for c in d.columns:
        if c!='usia': d[c]=d[c].fillna(UNKNOWN)
    m=load_master(master)
    d=enrich(d,m).drop(columns=['jabatan_lengkap'])
    q={'baris_mentah':len(raw),'kolom':len(raw.columns),'header_baris':header,'nip_kosong':int(nip.isna().sum()),'nip_invalid':int((~valid & nip.notna()).sum()),'nip_unik':int(candidate.NIP.nunique()),'duplikat_tambahan':int(len(candidate)-candidate.NIP.nunique()),'nip_berulang':len(repeated),'nip_konflik':len(conflicts),'baris_konflik':int(candidate.NIP.isin(conflicts).sum()),'pegawai_analisis':len(d),'pendidikan_kosong_unik':int(d.pendidikan_asli.eq(UNKNOWN).sum()),'riwayat_tersedia_pendidikan_kosong':int((unique['TINGKAT PENDIDIKAN'].isna() & unique.get('RIWAYAT PENDIDIKAN',pd.Series(pd.NA,index=unique.index)).notna()).sum()),'satker_terverifikasi':int(d.status_validasi.eq('Terverifikasi').sum()),'lokasi_terverifikasi':int(d.lokasi_valid.sum())}
    completeness=pd.DataFrame({'Atribut':raw.columns,'Kosong':r.isna().sum().values,'Kelengkapan (%)':(100*r.notna().mean()).round(2).values}).sort_values('Kelengkapan (%)')
    dup=pd.DataFrame({'Atribut':variation.columns,'NIP berulang dengan nilai berbeda':variation.loc[repeated].gt(1).sum().values}).sort_values('NIP berulang dengan nilai berbeda',ascending=False)
    satker=d.groupby(['unit_induk','satker','status_validasi','provinsi_penempatan','indikasi_wilayah'],dropna=False).size().reset_index(name='Jumlah')
    audit={'kelengkapan':completeness,'duplikat_per_atribut':dup,'audit_satker':satker,'provinsi_sumber':counts(d,'provinsi_sumber')}
    validate(d,q)
    return d,q,audit

def counts(d,col,order=None):
    t=d[col].value_counts(dropna=False).rename_axis(col).reset_index(name='Jumlah')
    seq=ordered(t[col].tolist(),order if order is not None else ORDER.get(col))
    return t.set_index(col).reindex(seq).reset_index()

def matrix(d,row,col,row_order=None,col_order=None):
    if row==col: raise ValueError('Pilih dua dimensi berbeda.')
    t=pd.crosstab(d[row],d[col]); t=t.reindex(index=ordered(t.index.tolist(),row_order if row_order is not None else ORDER.get(row)),columns=ordered(t.columns.tolist(),col_order if col_order is not None else ORDER.get(col)),fill_value=0)
    t['Total']=t.sum(axis=1); t.loc['Total']=t.sum(axis=0)
    return t

def validate(d,q):
    assert len(d)==q['pegawai_analisis']
    assert len(d)==q['nip_unik']-q['nip_konflik']
    for c in SAFE: assert counts(d,c).Jumlah.sum()==len(d),c
    assert matrix(d,'status','gender').loc['Total','Total']==len(d)
    assert q['lokasi_terverifikasi']==int(d.lokasi_valid.sum())

def export(d,q,audit,root=ROOT):
    for folder in ['processed','audit']: (root/'data'/folder).mkdir(parents=True,exist_ok=True)
    for name,c in [('status','status'),('gender','gender'),('kelompok_usia','usia_kelompok'),('pendidikan','pendidikan'),('jabatan','jenis_jabatan'),('satker','satker')]:
        counts(d,c).to_csv(root/'data/processed'/f'agregat_{name}.csv',index=False,encoding='utf-8-sig')
    for name,t in audit.items(): t.to_csv(root/'data/audit'/f'{name}.csv',index=False,encoding='utf-8-sig')
    (root/'data/audit/validation_report.json').write_text(json.dumps(q,indent=2,ensure_ascii=False),encoding='utf-8')
