import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pipeline import counts, ORDER, SAFE

BLUE='#2563EB'; TEAL='#0D9488'; NAVY='#17365D'; GRAY='#94A3B8'
COLORS={'Laki-laki':BLUE,'Perempuan':TEAL,'PNS':BLUE,'PPPK':TEAL,'Tidak diketahui':GRAY,'Di bawah SM/D-3':'#A5B4FC','SM/D-3':'#64748B','S1/D4':BLUE,'S2':TEAL,'S3':'#7C3AED'}

def style(fig,height=320):
    fig.update_layout(height=height,margin=dict(l=88,r=36,t=45,b=65),font=dict(family='Arial',size=12,color='#334155'),paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',legend=dict(orientation='h',y=-0.2,x=0),hoverlabel=dict(bgcolor='white'),separators=',.')
    fig.update_yaxes(gridcolor='#E2E8F0',rangemode='tozero',zeroline=False,automargin=True,title_standoff=14)
    fig.update_xaxes(automargin=True,title_standoff=12)
    return fig

def bar(d,col,order=None,horizontal=False):
    t=counts(d,col,order)
    fig=px.bar(t,x='Jumlah' if horizontal else col,y=col if horizontal else 'Jumlah',orientation='h' if horizontal else 'v',text='Jumlah',color_discrete_sequence=[BLUE],labels={col:SAFE.get(col,col),'Jumlah':'Pegawai'})
    fig.update_traces(textposition='outside',cliponaxis=False,hovertemplate='%{y}: %{x}<extra></extra>' if horizontal else '%{x}: %{y}<extra></extra>')
    if horizontal: fig.update_yaxes(autorange='reversed'); fig.update_xaxes(rangemode='tozero')
    else: fig.update_xaxes(type='category',categoryorder='array',categoryarray=t[col].tolist())
    return style(fig,max(300,34*len(t)+60) if horizontal else 310)

def stacked(d,col,by,percent=False,order=None,horizontal=False):
    t=d.groupby([col,by],dropna=False,observed=True).size().reset_index(name='Jumlah')
    t['Persentase']=t.Jumlah/t.groupby(col).Jumlah.transform('sum')*100
    order=order or ORDER.get(col) or counts(d,col)[col].tolist()
    field='Persentase' if percent else 'Jumlah'
    f=px.bar(t,x=field if horizontal else col,y=col if horizontal else field,color=by,orientation='h' if horizontal else 'v',barmode='stack',color_discrete_map=COLORS,category_orders={col:order,by:ORDER.get(by,[])},custom_data=['Jumlah','Persentase'],labels={col:SAFE.get(col,col),by:SAFE.get(by,by),field:'Persentase (%)' if percent else 'Pegawai'})
    f.update_traces(hovertemplate='%{fullData.name}<br>Jumlah: %{customdata[0]}<br>Proporsi: %{customdata[1]:.1f}%<extra></extra>')
    if not percent and not horizontal:
        totals=t.groupby(col).Jumlah.sum()
        for x in order:
            if x in totals: f.add_annotation(x=x,y=int(totals[x]),text=str(totals[x]),showarrow=False,yshift=9,font=dict(size=11,color=NAVY))
        if len(totals): f.update_yaxes(range=[0,max(totals)*1.15])
    if horizontal: f.update_yaxes(autorange='reversed'); f.update_xaxes(rangemode='tozero')
    if percent: (f.update_xaxes(range=[0,100]) if horizontal else f.update_yaxes(range=[0,100]))
    return style(f,max(330,33*len(order)+85) if horizontal else 340)

def donut(d,col):
    t=counts(d,col)
    f=px.pie(t,names=col,values='Jumlah',hole=.66,color=col,color_discrete_map=COLORS)
    f.update_traces(sort=False,textinfo='percent',hovertemplate='%{label}<br>%{value} pegawai (%{percent})<extra></extra>')
    f.add_annotation(text=f'<b>{len(d):,}</b>'.replace(',','.')+'<br>Pegawai',x=.5,y=.5,showarrow=False,font=dict(size=17,color=NAVY))
    return style(f,320)

from themes import colors_for
from lakin import short_org

def report_figure(section,theme):
    """Render exactly the rows/series in the matching table (without Total row)."""
    t=section.rows; labels=t.index.tolist(); cols=[c for c in t if c!='Total']; f=go.Figure()
    if t.empty or section.total==0:
        f.add_annotation(text='Tidak ada pegawai pada kategori ini',x=.5,y=.5,xref='paper',yref='paper',showarrow=False); f.update_xaxes(visible=False); f.update_yaxes(visible=False)
        return style(f,230)
    if section.kind=='donut':
        cmap=colors_for(labels,theme,section.row)
        f.add_trace(go.Pie(labels=labels,values=t.Total.tolist(),hole=.65,sort=False,marker_colors=[cmap[x] for x in labels],textinfo='percent',hovertemplate='%{label}: %{value} pegawai (%{percent})<extra></extra>'))
        f.add_annotation(text=f'<b>{section.total:,}</b>'.replace(',','.')+'<br>Pegawai',x=.5,y=.5,showarrow=False,font=dict(size=18,color=theme['navy']))
    elif section.kind in ('stack','horizontal','group') and cols:
        cmap=colors_for(cols,theme,section.series); horizontal=section.kind=='horizontal'
        # Wrap long category names without changing the ordering or the source table.
        import textwrap
        display_labels=['<br>'.join(textwrap.wrap(short_org(str(x)),width=26)) for x in labels] if horizontal else labels
        for c in cols:
            vals=t[c].tolist(); f.add_trace(go.Bar(name=c,x=vals if horizontal else display_labels,y=display_labels if horizontal else vals,orientation='h' if horizontal else 'v',marker_color=cmap[c],customdata=labels,hovertemplate='%{customdata}<br>%{fullData.name}: %{x}<extra></extra>' if horizontal else '%{customdata}<br>%{fullData.name}: %{y}<extra></extra>',text=[str(x) if x and x >= max(t.Total)*.065 else '' for x in vals] if section.kind!='horizontal' else None,textposition='inside',insidetextanchor='middle',textangle=0))
        f.update_layout(barmode='group' if section.kind=='group' else 'stack')
        if horizontal:
            f.update_yaxes(type='category',categoryorder='array',categoryarray=display_labels,autorange='reversed',automargin=True,gridcolor='rgba(0,0,0,0)'); f.update_xaxes(range=[0,max(t.Total)*1.28],title='Jumlah pegawai',gridcolor='#E2E8F0',tickformat=',d',nticks=5)
            for x,v in zip(display_labels,t.Total): f.add_annotation(x=int(v),y=x,text=str(v),showarrow=False,xanchor='left',xshift=5,font=dict(size=11,color=theme['navy']))
        else:
            f.update_xaxes(type='category',categoryorder='array',categoryarray=labels,automargin=True); f.update_yaxes(title='Jumlah pegawai')
            if section.kind=='stack':
                for x,v in zip(labels,t.Total): f.add_annotation(x=x,y=int(v),text=str(v),showarrow=False,yshift=10,font=dict(size=11,color=theme['navy']))
                f.update_yaxes(range=[0,max(t.Total)*1.17])
    else:
        f.add_trace(go.Bar(x=labels,y=t.Total.tolist(),marker_color=theme['primary'],text=t.Total.tolist(),textposition='outside',cliponaxis=False,hovertemplate='%{x}: %{y} pegawai<extra></extra>'))
        f.update_xaxes(type='category',categoryorder='array',categoryarray=labels,automargin=True,tickangle=-15 if max(map(len,labels))>15 else 0); f.update_yaxes(range=[0,max(t.Total)*1.22],title='Jumlah pegawai')
    # Keep actual space for axis titles, tick labels and legend.
    horizontal=section.kind=='horizontal'
    pie=section.kind=='donut'
    height=max(380,46*len(labels)+120) if horizontal else (390 if pie else 410)
    f=style(f,height)
    f.update_layout(
        autosize=True, font_color=theme['navy'],
        margin=dict(l=172 if horizontal else (32 if pie else 88),r=48 if horizontal else 34,t=76 if len(f.data)>1 or pie else 32,b=62 if horizontal or pie else 75,pad=3,autoexpand=True),
        legend=dict(orientation='h',y=1.02,yanchor='bottom',x=0,xanchor='left',traceorder='normal',font=dict(size=12)),
        bargap=.35,bargroupgap=.12,
        uniformtext=dict(minsize=10,mode='hide'),
    )
    if not pie:
        f.update_xaxes(automargin=True,title_standoff=12,tickfont=dict(size=11))
        f.update_yaxes(automargin=True,title_standoff=14,tickfont=dict(size=11))
        if horizontal:
            f.update_yaxes(gridcolor='rgba(0,0,0,0)',showgrid=False)
        else:
            f.update_xaxes(showgrid=False)
            f.update_yaxes(tickformat=',d',nticks=6)
    return f
