"""Consistent Plotly visualizations."""
import plotly.express as px
from pipeline import counts, order_values, LABELS
COLORS={'Laki-laki':'#2563EB','Perempuan':'#0D9488','PNS':'#183B65','PPPK':'#0EA5E9','Di bawah SM/D-3':'#94A3B8','SM/D-3':'#8B5CF6','S1/D4':'#2563EB','S2':'#0D9488','S3':'#D97706','Tidak diketahui':'#64748B'}

def style(fig,height=300):
    fig.update_layout(height=height,margin=dict(l=12,r=16,t=30,b=35),paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',font=dict(family='Arial',size=12),legend=dict(orientation='h',y=1.13,x=0,title_text=''),hoverlabel=dict(namelength=-1),separators=',.')
    fig.update_yaxes(gridcolor='#E2E8F0',zeroline=False)
    return fig

def bar(d, field, split=None, horizontal=False, percent=False, ranked=False, height=300):
    a=counts(d,field,split)
    y='Jumlah'
    if percent:
        a['Porsi (%)']=a['Jumlah']/a.groupby(field)['Jumlah'].transform('sum')*100 if split else a['Persentase']
        y='Porsi (%)'
    order=order_values(d[field],field)
    if ranked: order=a.groupby(field)['Jumlah'].sum().sort_values(ascending=False).index.tolist()
    orders={field:order}
    if split: orders[split]=order_values(d[split],split)
    fig=px.bar(a,x=y if horizontal else field,y=field if horizontal else y,color=split,text=y,orientation='h' if horizontal else 'v',barmode='stack',category_orders=orders,color_discrete_map=COLORS,color_discrete_sequence=['#2563EB','#0D9488','#8B5CF6','#D97706'],labels=LABELS,hover_data={'Persentase':':.1f','Jumlah':True} if percent else {'Persentase':':.1f'})
    fig.update_traces(texttemplate='%{text:.1f}%' if percent else '%{text:,.0f}',textposition='auto',cliponaxis=False)
    fig.update_layout(uniformtext_minsize=10,uniformtext_mode='hide')
    if horizontal: fig.update_yaxes(autorange='reversed',title=None)
    else: fig.update_xaxes(title=None)
    return style(fig,height)

def donut(d):
    a=counts(d,'gender')
    fig=px.pie(a,names='gender',values='Jumlah',hole=.65,color='gender',color_discrete_map=COLORS)
    fig.update_traces(textinfo='percent',hovertemplate='%{label}: %{value:,.0f} (%{percent})<extra></extra>')
    fig.add_annotation(text=f'<b>{len(d):,}</b>'.replace(',','.'),x=.5,y=.5,showarrow=False,font_size=26,font_color="#0F2747")
    return style(fig,350)
