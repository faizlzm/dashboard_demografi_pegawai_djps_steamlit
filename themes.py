"""Palet ringan, digunakan bersama dashboard dan laporan."""
THEMES={
 'Biru Institusional':{'primary':'#2563EB','navy':'#17365D','accent':'#0D9488','bg':'#F5F7FA','palette':['#2563EB','#0D9488','#D97706','#7C3AED','#64748B','#BE185D','#334155']},
 'Navy & Emas':{'primary':'#17477E','navy':'#112B4B','accent':'#B77914','bg':'#F8F7F3','palette':['#17477E','#B77914','#16837A','#7C3AED','#64748B','#BE185D','#334155']},
 'Hijau Teal':{'primary':'#087F75','navy':'#124A45','accent':'#4F46A5','bg':'#F2F8F6','palette':['#087F75','#4F46A5','#B45309','#B83280','#64748B','#0369A1','#334155']},
 'Monokrom Slate':{'primary':'#475569','navy':'#1E293B','accent':'#64748B','bg':'#F5F6F8','palette':['#334155','#758399','#A5B4C6','#1D4ED8','#CBD5E1','#6D28D9','#475569']},
}
DEFAULT=next(iter(THEMES))

def colors_for(values, theme, dimension=None):
    from lakin import ORDER
    known=ORDER.get(dimension,[]) if dimension else []
    palette=theme['palette']; extras=[v for v in values if v not in known]
    seq=known+extras
    return {v:('#94A3B8' if v in ['Tidak diketahui','Belum diketahui'] else palette[seq.index(v)%len(palette)]) for v in values}
