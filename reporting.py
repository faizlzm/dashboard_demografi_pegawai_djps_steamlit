"""Canonical report tables shared by dashboard, notebook and exporters."""
from dataclasses import dataclass
import pandas as pd
from pipeline import matrix, counts, SAFE
from lakin import PNS, PPPK, EDU_DESC

@dataclass
class Section:
    key: str
    group: str
    title: str
    row: str
    series: str|None
    table: pd.DataFrame
    kind: str='bar'
    note: str=''
    @property
    def rows(self): return self.table.iloc[:-1]
    @property
    def total(self): return int(self.table.iloc[-1]['Total'])


def build_report(d):
    sections=[]
    def add(key,group,title,row,series=None,sub=None,order=None,series_order=None,kind='bar',note=''):
        sub=d if sub is None else sub
        if series:
            t=matrix(sub,row,series,row_order=order,col_order=series_order)
        else:
            t=counts(sub,row,order).set_index(row).rename(columns={'Jumlah':'Total'});t.loc['Total']=t.sum(axis=0)
        t.index.name=SAFE[row]; sections.append(Section(key,group,title,row,series,t,kind,note))
    a='01 · Komposisi dan organisasi';b='02 · Golongan dan kelompok jabatan';c='03 · Pendidikan dan usia'
    add('status',a,'Status kepegawaian','status','gender',kind='stack')
    add('gender',a,'Komposisi jenis kelamin','gender',kind='donut')
    add('unit',a,'Distribusi menurut unit kerja induk','unit_induk','status',kind='horizontal',note='Unit induk mencakup satuan kerja di bawahnya; bukan lokasi fisik. Nama grafik disingkat; tabel memuat nama lengkap.')
    add('satker',a,'Distribusi Unit Kerja / Satuan Kerja','satker','status',kind='horizontal',note='Urutan Tabel 1.4 LAKIN, bukan ranking jumlah. Nama grafik disingkat; tabel memuat nama lengkap.')
    add('pns',b,'Golongan PNS dan CPNS','golongan','gender',sub=d[d.status.isin(['PNS','CPNS'])],order=PNS,kind='bar')
    add('jabatan',b,'Kelompok jabatan','jenis_jabatan','gender',kind='bar',note='Kategori tambahan dari sumber dipertahankan.')
    add('pppk',b,'Golongan PPPK','golongan','gender',sub=d[d.status.eq('PPPK')],order=PPPK,kind='bar')
    add('usia_pendidikan',c,'Pendidikan menurut kelompok usia','usia_kelompok','pendidikan',series_order=EDU_DESC,kind='group',note='Urutan pendidikan tertinggi ke terendah mengikuti Tabel 1.8; S3 tambahan. SM/D-3 merupakan label sumber.')
    add('pendidikan',c,'Jenjang pendidikan menurut jenis kelamin','pendidikan','gender',kind='bar',note='SM/D-3 dipertahankan sebagai kategori sumber pada posisi D3. Dua label tidak dianggap identik tanpa verifikasi.')
    add('usia',c,'Kelompok usia menurut jenis kelamin','usia_kelompok','gender',kind='bar',note='Kelompok usia inklusif 21–25, 26–30, dan seterusnya; kategori tambahan dipertahankan.')
    add('usia_status',c,'Status kepegawaian menurut kelompok usia','usia_kelompok','status',kind='stack',note='Analisis tambahan di luar urutan tabel LAKIN.')
    return sections
