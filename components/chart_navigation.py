"""In-page chart index; tested against the canonical report order."""
import json

CHART_GROUPS = (
    ('Komposisi dan organisasi', (
        ('status', 'Status kepegawaian'),
        ('gender', 'Komposisi jenis kelamin'),
        ('unit', 'Distribusi menurut unit kerja induk'),
        ('satker', 'Distribusi Unit Kerja / Satuan Kerja'),
    )),
    ('Golongan dan kelompok jabatan', (
        ('pns', 'Golongan PNS dan CPNS'),
        ('jabatan', 'Kelompok jabatan'),
        ('pppk', 'Golongan PPPK'),
    )),
    ('Pendidikan dan usia', (
        ('usia_pendidikan', 'Pendidikan menurut kelompok usia'),
        ('pendidikan', 'Jenjang pendidikan menurut jenis kelamin'),
        ('usia', 'Kelompok usia menurut jenis kelamin'),
        ('usia_status', 'Status kepegawaian menurut kelompok usia'),
    )),
)


def chart_anchor(key):
    return 'grafik-' + key.replace('_', '-')


TOP = 'demografi-pegawai'


def chart_targets():
    return {TOP: 'Awal halaman & unduhan', **{
        chart_anchor(key): label for _, items in CHART_GROUPS for key, label in items
    }}


def select_chart(state, anchor):
    """One click sets page and a one-shot scroll request; filter keys untouched."""
    if anchor not in chart_targets():
        raise ValueError('Tujuan grafik tidak dikenal')
    seq = int(state.get('chart_nav_seq', 0)) + 1
    state['chart_nav_seq'] = seq
    state['page'] = 'demografi'
    state['chart_scroll_request'] = (anchor, seq)


def ready_id(seq):
    return f'djps-report-ready-{int(seq)}'


def scroll_request_html(anchor, seq):
    """Local component bridge: wait for the requested report to finish rendering.

    This runs in Streamlit's components.html same-origin iframe. Only known
    anchors are allowed; no employee data or filter values are sent to JS.
    """
    if anchor not in chart_targets():
        raise ValueError('Tujuan grafik tidak dikenal')
    a, marker = json.dumps(anchor), json.dumps(ready_id(seq))
    return f'''<script>
(() => {{
  const anchor = {a}, ready = {marker};
  let doc;
  try {{ doc = window.parent.document; }} catch (_) {{ return; }}
  const start = performance.now();
  let last = null, stableSince = 0;
  const wait = () => {{
    if (performance.now() - start > 20000) return;
    const el = doc.getElementById(anchor);
    const done = doc.getElementById(ready);
    if (el && done && el.getClientRects().length) {{
      const rect = el.getBoundingClientRect();
      const pos = [rect.top, rect.left, rect.width, rect.height];
      const same = last && pos.every((x, i) => Math.abs(x-last[i]) < 1);
      if (!same) {{ last = pos; stableSince = performance.now(); }}
      if (same && performance.now()-stableSince >= 250) {{
        el.scrollIntoView({{block:'start', inline:'nearest', behavior:'auto'}});
        return;
      }}
    }}
    window.setTimeout(wait, 75);
  }};
  wait();
}})();
</script>'''
