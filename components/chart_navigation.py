"""In-page chart index; tested against the canonical report order."""
import json

CHART_GROUPS = (
    ('Komposisi dan Organisasi', (
        ('status', 'Status Kepegawaian'),
        ('gender', 'Komposisi Jenis Kelamin'),
        ('unit', 'Distribusi menurut Unit Kerja Induk'),
        ('satker', 'Distribusi Unit Kerja / Satuan Kerja'),
    )),
    ('Golongan dan Kelompok Jabatan', (
        ('pns', 'Golongan PNS dan CPNS'),
        ('jabatan', 'Kelompok Jabatan'),
        ('pppk', 'Golongan PPPK'),
    )),
    ('Pendidikan dan Usia', (
        ('usia_pendidikan', 'Pendidikan menurut Kelompok Usia'),
        ('pendidikan', 'Jenjang Pendidikan menurut Jenis Kelamin'),
        ('usia', 'Kelompok Usia menurut Jenis Kelamin'),
        ('usia_status', 'Status Kepegawaian menurut Kelompok Usia'),
    )),
)


def chart_anchor(key):
    return 'grafik-' + key.replace('_', '-')


TOP = 'demografi-pegawai'


def chart_targets():
    return {TOP: 'Awal Halaman & Unduhan', **{
        chart_anchor(key): label for _, items in CHART_GROUPS for key, label in items
    }}


def select_chart(state, anchor):
    """One click sets page and a one-shot scroll request; filter keys untouched."""
    if anchor not in chart_targets():
        raise ValueError('Tujuan grafik tidak dikenal')
    seq = int(state.get('chart_nav_seq', 0)) + 1
    state['chart_nav_seq'] = seq
    state['page'] = 'demografi'
    state['demografi_menu_open'] = True
    state['chart_scroll_request'] = (anchor, seq)


def toggle_demografi(state):
    """Open the submenu and navigate to the report in a single click."""
    if state.get('page') == 'demografi' and state.get('demografi_menu_open', True):
        state['demografi_menu_open'] = False
        state.pop('chart_scroll_request', None)
    else:
        select_chart(state, TOP)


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
