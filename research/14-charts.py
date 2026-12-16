"""Rebuild the three exposure figures from the four-decimal public diagnostic tables."""
import csv
from pathlib import Path
from html import escape

root = Path(__file__).resolve().parent
charts = root.parent / 'Charts'
charts.mkdir(exist_ok=True)
def read(name):
    with (root / ('14-' + name + '.csv')).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))

def label(x,y,value,anchor='start',size=14,weight=400,color='#17334b'):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
            f'font-weight="{weight}" fill="{color}">{escape(str(value))}</text>')

def rect(x,y,w,h,color):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{color}"/>'

def write(name,title,subtitle,items,height):
    data = [f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="{height}" viewBox="0 0 960 {height}">',
            f'<title>{escape(title)}</title>',rect(0,0,960,height,'white'),
            '<g font-family="Arial, sans-serif">',label(26,38,title,size=23,weight=700),
            label(26,64,subtitle,color='#486075'),*items,'</g></svg>']
    (charts / name).write_text('\n'.join(data)+'\n',encoding='utf-8')

def bars(name,title,subtitle,records,key,value,limit):
    items=[]
    for i,row in enumerate(records):
        v=float(row[value])
        y=90+32*i
        width=640*v/limit
        items.extend([label(180,y+15,row[key],'end'),rect(194,y,width,20,'#08766e'),
                      label(204+width,y+15,f'{v:.2f}%')])
    write(name,title,subtitle,items,454)

bars('64-capital-annual-exposure.svg','Annual intended exposure',
     'Mean target weight across 119 strategies and all trading sessions in each year',
     read('annual-exposure'),'Year','Mean Exposure %',60)
bars('65-capital-exposure-distribution.svg','Distribution of intended exposure',
     'Share of 329,154 strategy-session observations. Each interval includes its upper endpoint.',
     read('exposure-distribution'),'Bucket','Percentage',30)
rows=read('attainment')
cols=[k for k in rows[0] if k!='Strategy']
items=[label(279+98*i,101,k.split('_')[1]+'%','middle',15,700) for i,k in enumerate(cols)]
for i,row in enumerate(rows):
    y=114+38*i
    items.append(label(215,y+21,row['Strategy'].replace('SINGLE_','').replace('_',' ').title(),'end'))
    for j,key in enumerate(cols):
        v=float(row[key])
        bg='#07554e' if v>=99.99 else '#08766e' if v>0 else '#e8eef2'
        items.extend([rect(233+98*j,y,92,32,bg),
                      label(279+98*j,y+21,f'{v:.1f}%','middle',14,700,'white' if v else '#17334b')])
write('66-capital-target-attainment.svg','How often did the target weights reach the requested minimum?',
      'Each cell shows the share of 132 scheduled rebalances before execution. Columns show requested minimum exposure.',
      items,398)
