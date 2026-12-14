from pathlib import Path
import re
import pandas as pd

ROOT = Path(__file__).resolve().parent
MASTER = ROOT / 'data/reference/master_satuan_kerja.csv'
UNKNOWN = 'Tidak diketahui'

def norm(value):
    return re.sub(r'\s+', ' ', str(value)).strip().casefold()

def load_master(source=MASTER):
    m = pd.read_csv(source, dtype=str, keep_default_na=False, encoding='utf-8-sig')
    cols = ['unit_induk','nama_satker','kode_satker','provinsi_penempatan','status_validasi','sumber_validasi','indikasi_wilayah']
    if not set(cols).issubset(m.columns):
        raise ValueError('Kolom master satuan kerja tidak lengkap.')
    m = m[cols].apply(lambda s: s.str.strip())
    keys = list(zip(m.unit_induk.map(norm),m.nama_satker.map(norm)))
    if len(keys) != len(set(keys)) or any(not a or not b for a,b in keys):
        raise ValueError('Master satuan kerja memiliki kunci kosong atau berulang.')
    return m

def enrich(d, m):
    lookup = {(norm(r.unit_induk), norm(r.nama_satker)):r for r in m.itertuples(index=False)}
    aliases = {}
    for r in m.itertuples(index=False):
        name = r.nama_satker
        if name.startswith('Satuan Kerja Pelaksanaan Prasarana Strategis '):
            aliases[(norm(r.unit_induk),norm(name.removeprefix('Satuan Kerja ')))] = name
    result=[]
    for unit, job in zip(d.unit_induk,d.jabatan_lengkap):
        parts = [norm(s) for s in str(job).split(',')]
        matches = {aliases[(norm(unit),p)] for p in parts if (norm(unit),p) in aliases}
        if len(matches)==1:
            satker=next(iter(matches)); basis='Ekstraksi jabatan + master'
        elif len(matches)>1 or any('pelaksanaan prasarana strategis' in p for p in parts):
            satker='Belum terpetakan'; basis='Perlu pemeriksaan jabatan'
        else:
            satker=unit; basis='Unit kerja sumber'
        row=lookup.get((norm(unit),norm(satker)))
        confirmed=bool(row and norm(row.status_validasi)=='terverifikasi' and row.sumber_validasi)
        loc=bool(confirmed and row.provinsi_penempatan)
        result.append({'satker':satker,'basis_satker':basis,'status_validasi':'Terverifikasi' if confirmed else 'Belum diverifikasi','provinsi_penempatan':row.provinsi_penempatan if loc else 'Belum diverifikasi','indikasi_wilayah':row.indikasi_wilayah if row else UNKNOWN,'lokasi_valid':loc,'kelompok_penempatan':'Pusat' if row and row.provinsi_penempatan=='Pusat (Jakarta)' and loc else 'Daerah (indikatif)' if satker.startswith('Satuan Kerja Pelaksanaan') else 'Belum diketahui'})
    return pd.concat([d.reset_index(drop=True),pd.DataFrame(result,index=range(len(d)),columns=['satker','basis_satker','status_validasi','provinsi_penempatan','indikasi_wilayah','lokasi_valid','kelompok_penempatan'])],axis=1)
