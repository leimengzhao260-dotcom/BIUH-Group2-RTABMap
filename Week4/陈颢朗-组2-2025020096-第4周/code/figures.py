"""按设计尺寸绘制房间，从实际判断表生成选帧对照图。"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'imgs'
INK, BLUE, GREEN, GRAY, RED = '#16324a', '#1856b4', '#007360', '#51657a', '#bd461e'


def start(height):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="{height}" '
            f'viewBox="0 0 1100 {height}"><rect width="100%" height="100%" fill="white"/>',
            '<g font-family="Microsoft YaHei, PingFang SC, sans-serif">']


def label(x,y,s,size=18,color=INK,anchor='start',weight=400):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'text-anchor="{anchor}" font-weight="{weight}">{s}</text>')


def line(x,y,u,v,color=INK,w=2):
    return f'<path d="M{x} {y} L{u} {v}" stroke="{color}" stroke-width="{w}"/>'


def dot(x,y,r,color):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>'


def save(name, parts):
    OUT.mkdir(exist_ok=True)
    (OUT / (name+'.svg')).write_text('\n'.join(parts + ['</g></svg>']), encoding='utf-8')


def room():
    g = start(548)
    g.append(label(38,40,'01   房间与扫描路线',26,INK,weight=700))
    g.append(label(370,70,'6.00 m',19,GRAY,'middle'))
    for i in range(7):
        x = 82 + 96*i
        g.extend([line(x,88,x,472,'#dce5ed',1),label(x,499,str(i),16,GRAY,'middle')])
    for i in range(1,5):
        y = 472 - 96*i
        g.extend([line(82,y,658,y,'#dce5ed',1),label(62,y+6,str(i),16,GRAY,'middle')])
    g.extend(['<rect x="82" y="88" width="576" height="384" fill="none" stroke="#16324a" stroke-width="3"/>',
              '<path fill="#16324a" d="M82 61 l-7 17 h14 Z M688 472 l-17 -7 v14 Z"/>',
              line(82,88,82,74),line(658,472,678,472),label(95,76,'+y'),label(674,500,'+x'),
              label(40,524,'O (0, 0)',16),label(640,114,'4.00 m',18,GRAY,'end')])
    x0,xc,y0,ye = 82+96*1.1,82+96*2.1,472-96,472-96*2.3
    g.extend([line(x0,y0,xc,y0,BLUE,5),line(xc,y0,xc,ye,GREEN,5),
              '<path d="M244 376 l-14 -8 v16 Z" fill="#1856b4"/>',
              '<path d="M283.6 307 l-8 14 h16 Z" fill="#007360"/>',
              dot(x0,y0,7,BLUE),dot(xc,y0,8,RED),dot(xc,ye,7,GREEN),
              label(176,361,'S01',18,BLUE,'end',700),label(105,406,'(1.10, 1.00)',16),
              label(301,373,'S09 → S10',18,RED,weight=700),label(301,398,'(2.10, 1.00)  原地左转 90°',17),
              label(301,251,'S18',18,GREEN,weight=700),label(301,275,'(2.10, 2.30)',17),
              label(108,153,'每格 1 m，车头从 +x 转向 +y',17,GRAY)])
    g.extend([line(717,66,717,491,'#dce5ed'),label(746,82,'同一位置，三束测距如何变化？',21,INK,weight=700),
              label(746,113,'箭头指向车头，读数单位为米',16,GRAY)])
    for y,tag,angle,dist in [(211,'S09',0,['3.00','3.90','1.00']),(401,'S10',90,['2.10','3.00','3.90'])]:
        g.append(label(746,y-8,tag,20,INK,weight=700))
        g.append(label(746,y+20,str(angle)+'°',18,GRAY))
        g.append(f'<g transform="translate(940 {y}) rotate({-angle})"><path d="M0 -46 V46 M0 0 H46" stroke="#51657a" stroke-width="2" fill="none"/><path d="M-10 -9 L18 0 L-10 9 Z" fill="#bd461e"/></g>')
        coords = [(940,y-54),(1027,y+6),(940,y+69)] if not angle else [(854,y+6),(940,y-54),(1027,y+6)]
        for (x,v),side,value in zip(coords,'左前右',dist):
            g.append(label(x,v,side+' '+value,17,INK,'middle'))
    g.append(line(747,303,1062,303,'#dce5ed'))
    save('room',g)


def selection():
    def read(name):
        with (HERE/'results'/name).open(encoding='utf-8') as f:
            return {r['scan_id']:r for r in csv.DictReader(f)}
    audit = read('pair_log.csv')
    g = start(350)
    g.append(label(34,40,'02   同一张配对表，两次独立选帧',25,INK,weight=700))
    g.append(label(1060,40,'横向按扫描顺序排列，间隔不代表时间',16,GRAY,'end'))
    for a,b,txt in [(0,8,'向东平移'),(9,9,'左转'),(10,17,'向北平移')]:
        g.append(label(180+25*(a+b),85,txt,17,GRAY,'middle'))
        g.append(line(160+50*a,97,200+50*b,97,'#b9cbd9'))
    for i,s in enumerate(audit):
        g.append(label(180+50*i,128,s,16,RED if s=='S07' else INK,'middle'))
    for y,tag,color in [(176,'050',BLUE),(247,'030',GREEN)]:
        log = read('decisions_'+tag+'.csv')
        count = sum(r['decision']=='keep' for r in log.values())
        g.extend([label(26,y+7,f'0.{tag[1:]} m',20,color,weight=700),label(133,y+6,f'{count} 帧',15,color,'middle'),
                  line(180,y,1030,y,'#dce5ed')])
        for i,s in enumerate(audit):
            x = 180+50*i
            if s not in log:
                g.extend([line(x-7,y-7,x+7,y+7,RED,3),line(x-7,y+7,x+7,y-7,RED,3)])
            elif log[s]['decision']=='keep':
                g.append(dot(x,y,11,color))
            else:
                g.extend([dot(x,y,7,GRAY),dot(x,y,5,'white')])
    g.extend([dot(43,309,9,BLUE),dot(65,309,9,GREEN),label(85,315,'保留',17),
              dot(182,309,7,GRAY),dot(182,309,5,'white'),label(200,315,'已配对，位移不足',17),
              label(402,316,'×',25,RED,'middle'),label(422,315,'时差超限',17),
              label(1060,315,'S05、S13 仅在 0.50 m 档保留',17,INK,'end',700)])
    save('selection',g)


if __name__ == '__main__':
    room()
    selection()
