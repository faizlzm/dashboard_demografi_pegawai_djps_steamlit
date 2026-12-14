"""Urutan pelaporan LAKIN DJPS 2025, Tabel 1.3–1.10 (hal. 13–20)."""
UNKNOWN='Tidak diketahui'
UNITS=['Sekretariat Direktorat Jenderal Prasarana Strategis','Direktorat Sistem dan Strategi Penyelenggaraan Prasarana Strategis','Direktorat Infrastruktur Dukungan Pendidikan','Direktorat Infrastruktur Dukungan Perekonomian, Peribadatan, Kesehatan, Olahraga dan Sosial Budaya','Direktorat Kepatuhan Intern']
REGIONS=['Aceh','Sumatera Utara','Sumatera Barat','Riau','Kepulauan Riau','Bengkulu','Jambi','Kepulauan Bangka Belitung','Sumatera Selatan','Lampung','Banten','Jakarta Metropolitan','Jawa Barat','Jawa Tengah','D.I. Yogyakarta','Jawa Timur','Kalimantan Barat','Kalimantan Tengah','Kalimantan Selatan','Kalimantan Utara','Kalimantan Timur','Bali','Nusa Tenggara Barat','Nusa Tenggara Timur','Sulawesi Selatan','Sulawesi Tenggara','Sulawesi Tengah','Sulawesi Barat','Sulawesi Utara','Gorontalo','Maluku','Maluku Utara','Papua','Papua Barat']
SATKERS=['Direktorat Jenderal Prasarana Strategis']+UNITS+['Satuan Kerja Pelaksanaan Prasarana Strategis '+x for x in REGIONS]
STATUS=['PNS','PPPK','CPNS']; GENDER=['Laki-laki','Perempuan']
JOB=['Jabatan Struktural','Jabatan Fungsional','Jabatan Pelaksana','Jabatan Lainnya']
PNS=[f'{r}/{a}' for r in ['I','II','III','IV'] for a in ('abcde' if r=='IV' else 'abcd')]
PPPK=['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV','XV','XVI','XVII']
AGE=['15–20']+[f'{i}–{i+4}' for i in range(21,82,5)]+[UNKNOWN]
EDU=['Di bawah D3','SM/D-3','S1/D4','S2','S3',UNKNOWN]
EDU_DESC=['S3','S2','S1/D4','SM/D-3','Di bawah D3',UNKNOWN]
ORDER={'status':STATUS,'gender':GENDER,'usia_kelompok':AGE,'pendidikan':EDU,'jenis_jabatan':JOB,'unit_induk':UNITS,'satker':SATKERS,'kelompok_penempatan':['Pusat','Daerah (indikatif)','Belum diketahui']}

def ordered(values, order=None):
    vals=list(dict.fromkeys(values)); order=order or []
    return [v for v in order if v in vals]+sorted([v for v in vals if v not in order],key=lambda v:(v==UNKNOWN,str(v)))

def short_org(name):
    if name.startswith('Satuan Kerja Pelaksanaan Prasarana Strategis '): return 'Satker PPS '+name.removeprefix('Satuan Kerja Pelaksanaan Prasarana Strategis ')
    names={UNITS[0]:'Sekretariat Ditjen PS',UNITS[1]:'Dit. Sistem dan Strategi PPS',UNITS[2]:'Dit. Infrastruktur Pendidikan',UNITS[3]:'Dit. Infrastruktur Perekonomian dkk.',UNITS[4]:'Dit. Kepatuhan Intern'}
    return names.get(name,name)
