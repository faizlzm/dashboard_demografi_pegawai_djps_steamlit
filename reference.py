"""Reference enrichment: never promote inferred locations to verified ones."""
from pathlib import Path
import pandas as pd
UNKNOWN='Tidak diketahui'
MASTER=Path(__file__).resolve().parent/'data/reference/master_satuan_kerja.csv'
COLS=['unit_induk','nama_satker','kode_satker','provinsi_penempatan','status_validasi','sumber_validasi','indikasi_wilayah']

def enrich(d, master=None):
    if master is None:
        master=pd.read_csv(MASTER,dtype=str,keep_default_na=False) if MASTER.exists() else pd.DataFrame(columns=COLS)
    missing=set(COLS)-set(master.columns)
    if missing: raise ValueError('Kolom master tidak lengkap: '+', '.join(sorted(missing)))
    m=master[COLS].fillna('').astype(str).apply(lambda s:s.str.strip())
    if m.duplicated(['unit_induk','nama_satker']).any(): raise ValueError('Kunci unit induk dan nama satker pada master harus unik.')
    m=m.rename(columns={'unit_induk':'unit','nama_satker':'satker'})
    z=d.merge(m,on=['unit','satker'],how='left',validate='many_to_one',indicator=True)
    verified=z['_merge'].eq('both') & z.status_validasi.eq('Terverifikasi') & z.sumber_validasi.fillna('').str.strip().ne('')
    z['status_satker']='Belum diverifikasi';z.loc[z['_merge'].eq('left_only'),'status_satker']='Belum dipetakan';z.loc[verified,'status_satker']='Terverifikasi'
    loc=verified & z.provinsi_penempatan.fillna('').str.strip().ne('')
    z['provinsi_penempatan']=z.provinsi_penempatan.where(loc,UNKNOWN)
    z['status_lokasi']=loc.map({True:'Terverifikasi',False:'Belum terverifikasi'})
    z['indikasi_wilayah']=z.indikasi_wilayah.fillna('')
    audit=z.groupby(['unit','satker','status_satker','indikasi_wilayah'],dropna=False).size().rename('Jumlah').reset_index()
    return z.drop(columns=['_merge','status_validasi','sumber_validasi','kode_satker']),audit
