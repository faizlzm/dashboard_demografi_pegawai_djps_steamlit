"""Report exports, generated locally without browser, Kaleido, or network access.
All tables and charts derive from reporting.Section. PNG is a vertical report,
not a browser screenshot. PDF is paginated with chart and matching table.
"""
from io import BytesIO
from textwrap import wrap
import math
import pandas as pd
from themes import colors_for
from lakin import short_org


def _wrap(s,width):
    return '\n'.join(wrap(str(s),width=width,break_long_words=False,break_on_hyphens=False))


def _report_pages(sections,theme,source,context,n):
    from matplotlib.figure import Figure
    from matplotlib.ticker import MaxNLocator
    navy=theme['navy']; primary=theme['primary']
    def base(title,subtitle=''):
        fig=Figure(figsize=(11.7,8.3),facecolor='white'); fig.text(.055,.958,'DITJEN PRASARANA STRATEGIS  /  PEOPLE ANALYTICS',color=primary,fontsize=10,weight='bold'); fig.text(.055,.91,title,fontsize=19,color=navy,weight='bold'); fig.text(.055,.865,subtitle,fontsize=9,color='#475569'); fig.text(.055,.025,'Sumber: Excel pegawai  |  Urutan: LAKIN 2025 (Tabel 1.3–1.10)  |  Internal',fontsize=9,color='#64748B');return fig
    lines=wrap('Filter: '+context,width=115,break_long_words=True) or ['Filter: Semua pegawai']
    for i in range(0,len(lines),22):
        fig=base('Laporan Demografi Pegawai',f'{n:,} pegawai unik'.replace(',','.'))
        fig.text(.055,.79,_wrap('File sumber: '+source,110),fontsize=12,color=navy)
        fig.text(.055,.70,'\n'.join(lines[i:i+22]),fontsize=10,va='top',linespacing=1.5,color='#334155')
        fig.text(.055,.10,'Angka berasal dari Excel, bukan angka historis LAKIN.\nTabel dan grafik memakai urutan yang sama. Tidak memuat identitas pegawai.',fontsize=11,color=navy)
        yield fig
    for sec in sections:
        rows=sec.rows
        chunk_size=10 if sec.kind=='horizontal' else 12
        chunks=max(1,math.ceil(len(rows)/chunk_size))
        for k in range(chunks):
            t=rows.iloc[k*chunk_size:(k+1)*chunk_size]; cols=[c for c in t if c!='Total']; labels=t.index.tolist()
            suffix=f' | bagian {k+1}/{chunks}' if chunks>1 else ''
            fig=base(sec.title,f'{sec.group}  |  Total dimensi: {sec.total:,} pegawai{suffix}'.replace(',','.'))
            horizontal=sec.kind=='horizontal'
            ax=fig.add_axes([.39 if horizontal else .10,.48,.55 if horizontal else .84,.29 if horizontal else .30]); ax.set_facecolor('white')
            if t.empty or not sec.total:
                ax.axis('off'); ax.text(.5,.5,'Tidak ada data',ha='center',va='center',transform=ax.transAxes,color=navy)
            elif sec.kind=='donut':
                cmap=colors_for(labels,theme,sec.row); ax.pie(t.Total,labels=labels,colors=[cmap[v] for v in labels],startangle=90,counterclock=False,autopct='%1.1f%%',wedgeprops={'width':.35},textprops={'fontsize':9,'color':navy}); ax.text(0,0,str(sec.total),ha='center',va='center',fontsize=16,weight='bold',color=navy)
            else:
                import numpy as np
                x=np.arange(len(t)); cumulative=np.zeros(len(t)); cmap=colors_for(cols,theme,sec.series)
                if sec.kind in ('stack','horizontal','group') and cols:
                    for i,c in enumerate(cols):
                        vals=t[c].to_numpy()
                        if horizontal: ax.barh(x,vals,left=cumulative,color=cmap[c],label=c,height=.65)
                        elif sec.kind=='group': ax.bar(x+(i-(len(cols)-1)/2)*.8/len(cols),vals,width=.8/len(cols),color=cmap[c],label=c)
                        else: ax.bar(x,vals,bottom=cumulative,color=cmap[c],label=c,width=.65)
                        cumulative+=vals
                    ax.legend(loc='lower left',bbox_to_anchor=(0,1.02),ncol=min(len(cols),7),frameon=False,fontsize=8)
                else: ax.bar(x,t.Total,color=primary,width=.62)
                if horizontal:
                    ax.set_yticks(x,[_wrap(short_org(v),44) for v in labels],fontsize=7.2); ax.invert_yaxis();ax.set_xlim(0,max(1,t.Total.max()*1.20));ax.xaxis.set_major_locator(MaxNLocator(integer=True));ax.grid(axis='x',color='#E2E8F0');ax.set_xlabel('Pegawai',fontsize=8)
                    for y,v in enumerate(t.Total): ax.text(v,y,' '+str(v),va='center',fontsize=8,color=navy)
                else:
                    ax.set_xticks(x,[_wrap(v,20) for v in labels],fontsize=8);ax.set_ylim(0,max(1,t.Total.max()*1.18));ax.yaxis.set_major_locator(MaxNLocator(integer=True));ax.grid(axis='y',color='#E2E8F0');ax.set_ylabel('Pegawai',fontsize=8)
                    if sec.kind!='group':
                        for j,v in enumerate(t.Total): ax.text(j,v,str(v),ha='center',va='bottom',fontsize=8,color=navy)
                ax.set_axisbelow(True);ax.tick_params(axis='both',length=0,labelcolor='#334155',labelsize=8)
                for spine in ax.spines.values(): spine.set_visible(False)
            # Table uses exactly chart row order. Final row is chunk subtotal if paginated.
            table=t.copy(); table.loc['Total' if chunks==1 else 'Subtotal bagian']=t.sum(axis=0)
            tabax=fig.add_axes([.055,.085,.89,.31]); tabax.axis('off')
            cellrows=[[_wrap(idx,72 if horizontal else 26)]+[str(int(v)) for v in r] for idx,r in table.iterrows()]
            headers=[_wrap(sec.table.index.name or 'Kategori',35)]+[_wrap(c,15) for c in table.columns]
            first=.60 if horizontal else (.24 if len(headers)>6 else .40); widths=[first]+[(1-first)/(len(headers)-1)]*(len(headers)-1)
            table_artist=tabax.table(cellText=cellrows,colLabels=headers,colWidths=widths,cellLoc='right',bbox=[0,0,1,1]);table_artist.auto_set_font_size(False);table_artist.set_fontsize(7.8 if horizontal or len(headers)>6 else 9)
            for (r,c),cell in table_artist.get_celld().items():
                cell.set_edgecolor('#E2E8F0');cell.set_linewidth(.5);cell.set_text_props(color='#334155');cell.PAD=.035
                if r==0: cell.set_facecolor(navy);cell.set_text_props(color='white',weight='bold')
                elif r==len(cellrows): cell.set_facecolor('#E2E8F0');cell.set_text_props(weight='bold',color=navy)
                else: cell.set_facecolor('#F8FAFC' if r%2==0 else 'white')
                if c==0: cell.get_text().set_ha('left')
            if sec.note: fig.text(.055,.425,_wrap(sec.note,140),fontsize=8,color='#64748B',va='top')
            yield fig


def _xlsx(sections,theme,source,context,n):
    import xlsxwriter
    out=BytesIO(); wb=xlsxwriter.Workbook(out,{'strings_to_formulas':False,'strings_to_urls':False,'in_memory':True}); navy=theme['navy']
    title=wb.add_format({'bold':True,'font_size':16,'font_color':navy}); head=wb.add_format({'bg_color':navy,'font_color':'#FFFFFF','bold':True,'text_wrap':True,'valign':'vcenter'}); text=wb.add_format({'text_wrap':True,'valign':'vcenter'}); val=wb.add_format({'num_format':'#,##0','valign':'vcenter'}); total=wb.add_format({'bold':True,'bg_color':'#E2E8F0','num_format':'#,##0'}); meta=wb.add_worksheet('Informasi');meta.set_column('A:A',23);meta.set_column('B:B',100);meta.write('A1','Demografi Pegawai',title)
    for i,(k,v) in enumerate([('File sumber',source),('Pegawai unik',n),('Filter aktif',context),('Urutan','LAKIN 2025 Tabel 1.3–1.10; angka dari Excel'),('Kerahasiaan','Data agregat, penggunaan internal')],3): meta.write(i,0,k,head);meta.write(i,1,v,text);meta.set_row(i,min(300,max(28,15*math.ceil(len(str(v))/95))))
    for sec in sections:
        ws=wb.add_worksheet(sec.key[:31]);t=sec.table;ws.hide_gridlines(2);ws.set_column(0,0,70 if sec.kind=='horizontal' else 30);ws.set_column(1,len(t.columns),16);ws.write(0,0,sec.title,title);ws.merge_range(1,0,1,len(t.columns),sec.note,text);ws.set_row(1,30);ws.write_row(3,0,[t.index.name]+t.columns.tolist(),head);ws.set_row(3,32);ws.freeze_panes(4,1)
        for i,(k,r) in enumerate(t.iterrows(),4):
            is_total=k=='Total'; ws.write(i,0,str(k),total if is_total else text);ws.set_row(i,30 if sec.kind=='horizontal' else 21)
            for j,v in enumerate(r,1): ws.write_number(i,j,int(v),total if is_total else val)
        if len(sec.rows)>0 and sec.total>0:
            chart_type='doughnut' if sec.kind=='donut' else 'bar' if sec.kind=='horizontal' else 'column'; opts={'type':chart_type}
            if sec.kind in ('stack','horizontal'): opts['subtype']='stacked'
            ch=wb.add_chart(opts); cols=[c for c in t if c!='Total']; use=cols if cols and sec.kind in ('stack','horizontal','group') else ['Total']; cmap=colors_for(use,theme,sec.series)
            for c in use:
                j=t.columns.get_loc(c)+1; spec={'name':[ws.name,3,j],'categories':[ws.name,4,0,3+len(sec.rows),0],'values':[ws.name,4,j,3+len(sec.rows),j]}
                if chart_type=='doughnut': spec['points']=[{'fill':{'color':v}} for v in colors_for(sec.rows.index.tolist(),theme,sec.row).values()]
                else: spec['fill']={'color':cmap[c] if len(use)>1 else theme['primary']};spec['border']={'none':True}
                ch.add_series(spec)
            ch.set_title({'name':sec.title});ch.set_legend({'position':'bottom'} if len(use)>1 or chart_type=='doughnut' else {'none':True})
            if chart_type=='bar': ch.set_y_axis({'reverse':True});ch.set_x_axis({'major_gridlines':{'visible':True},'min':0})
            ch.set_size({'width':900,'height':max(360,32*len(sec.rows)) if chart_type=='bar' else 360});ws.insert_chart(3,len(t.columns)+2,ch)
    wb.close();return out.getvalue()


def make_export(sections,fmt,theme,source,context,n):
    if fmt=='XLSX': return _xlsx(sections,theme,source,context,n)
    if fmt=='PDF':
        from matplotlib.backends.backend_pdf import PdfPages
        out=BytesIO()
        with PdfPages(out) as pdf:
            for page,fig in enumerate(_report_pages(sections,theme,source,context,n),1):
                fig.text(.945,.025,str(page),ha='right',fontsize=9,color='#64748B');pdf.savefig(fig);fig.clear()
        return out.getvalue()
    if fmt=='PNG':
        from PIL import Image
        imgs=[]
        for page,fig in enumerate(_report_pages(sections,theme,source,context,n),1):
            fig.text(.945,.025,str(page),ha='right',fontsize=9,color='#64748B'); b=BytesIO();fig.savefig(b,format='png',dpi=115);b.seek(0);imgs.append(Image.open(b).convert('RGB'));fig.clear()
        canvas=Image.new('RGB',(max(x.width for x in imgs),sum(x.height for x in imgs)+10*(len(imgs)-1)), '#E2E8F0');y=0
        for im in imgs: canvas.paste(im,(0,y));y+=im.height+10;im.close()
        out=BytesIO();canvas.save(out,format='PNG');return out.getvalue()
    raise ValueError('Format tidak didukung.')
