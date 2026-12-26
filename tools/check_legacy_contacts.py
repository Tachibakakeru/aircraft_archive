"""Reconcile legacy scans with the first 1112 findings. Run after check_legacy452.py.
The CSV retains the baseline when the local *.before files aren't present.
"""
import csv
import json
from pathlib import Path
import re
from collections import Counter
from check_legacy_exports import LENGTH

ROOT = Path(__file__).resolve().parents[1]
QA = ROOT/'models_src/qa452'
REPORT = ROOT/'models/blender/legacy453-contacts.csv'

def key(line):
    return tuple(re.split(r' [\w+]+ -?\d+\.\d+–',line,maxsplit=1)[0].split(' | '))

def reason(k,contact):
    a,x,b,y=contact
    if x=='Moving flap track fairing tail' and y=='Flap carriage rail' and b.startswith('rail_'):
        return '滑軌伸入後罩端面，另驗端面與側壁'
    if x=='Flap carriage rail' and y=='Fixed flap track fairing':
        return '滑軌插入固定導套，另驗端面與側壁'
    if x.startswith('Slat guide '):
        if y.startswith('Wing torsion box'):return '前緣導軌固定端進入翼盒'
        if y.startswith('slat_'):return '前緣導軌外端接縫翼'
    if x.startswith(('Door skin','Door seal')) and y.startswith(('Door crank','Door hinge arm')):
        return '艙門鉸臂接門板或邊框'
    if x.startswith(('Horizontal stabilizer','Stabilizer root sleeve','Stabilizer inboard','Tailplane')) and y.startswith(('Pressure shell','Tail ribbon','Vertical fin','Tailplane pivot','Fin')):
        return '水平安定面根部與機體、塗帶或支座相接，另量展向範圍'
    if x=='rudder' and y=='Fin foot':return '方向舵根部鉸接'
    if x=='Arc guide' and y=='Arc guide socket':return '輪艙弧板滑柱套合'
    if x in ('Torque link','Upper oleo nose','Brake line') and y=='Piston nose':
        return '鼻輪避震筒、扭力連桿與油管固定端'
    if x=='Brake stack' and y.startswith('Wheel rim'):return '輪圈內煞車組安裝面'
    if x=='Sliding leg' and y in ('Body torque collar','Body upper barrel'):return '中央輪柱的伸縮筒與止環'
    if x.startswith(('Body axle','Body beam','Body knuckle','Bogie beam','Truck beam','Truck trunnion','Axle ')) and y.startswith(('Piston','Body piston','Body axle','Body beam','Sliding leg')):
        return '輪架橫樑、耳軸、轉向節或活塞接點'
    if k=='atr42':
        if a in ('lprop','rprop') and x==y=='wing':
            return '槳轂接機匣' if b=='hull' else '槳葉變距根部接槳轂'
        if a=='tail-prop' and y=='cylinder':return '尾撐伸縮段與外筒'
        if b.endswith(('.wheels','.steer')):return '輪軸或轉向樞紐接輪柱'
    if k=='ask21':
        if x=='Blade' and y=='Pin':return '減速板銷軸'
        if x=='Hood tang' and y.startswith('Hood '):return '座艙罩鉸鏈及軸承'
        if x=='Rudder link' and y=='Rudder hinge':return '方向舵鉸鏈連桿'
        if x in ('Wheel axle','Fastener') and y in ('Axle end','Fork'):return '輪軸端或緊固件接輪叉'
    if k=='pa28':
        if y=='Oleo':return '前輪轉向套與叉臂固定端'
        if x=='Bearing cap' and y=='Stub axle':return '輪軸軸承蓋'
        if x=='Prop shaft' and y in ('Front plate','Powerplant flange'):return '槳軸接引擎前板與法蘭'
    if k=='citation' and (x,y) in [('Trunnion','Wheel well clevis'),('Trunnion','Shock body'),('Shock body','Wheel well clevis'),('Axle','Hub')]:
        return '耳軸、減震器支座或輪軸輪轂連接'
    raise ValueError((k,contact))

def resolution(k,x,y):
    if x.startswith('Door hinge arm'):return '門臂外移行程避開收窄尾段'
    if x.startswith('Wheel rim outer'):return '環形輪艙口徑向分縫'
    if x=='Piston nose':return '前輪轉向柱兩側避開雙胎與輪圈'
    if x=='rudder':return '調整舵根與機身間隙'
    if k=='a380':
        if x=='Door seal':return '縮短散裝貨艙門最末行程'
        if x.startswith('Horizontal'):return '尾翼根部讓位'
        if x.startswith('main_door'):return '主輪內門避開腹部整流罩'
        return '前輪支撐與輪艙隔框讓位'
    if k in ('a343','a346'):return '重新安排中央輪柱、套筒和輪架接點'
    if k=='atr42':return '修整艙門邊界、轉軸與龍骨接縫'
    if k=='citation':
        if x=='Boarding step':return '調整登機踏板凹槽'
        if x.startswith('Moving canoe'):return '滑軌銷與活動罩讓位'
        return '修整輪艙側壁讓位'
    if k=='pa28':return '輪軸、輪叉、煞車與輪圈重新分層'
    if k=='ask21':return '修正輪軸端與叉臂接口'
    if y=='Wheel bay shoulder return':return '重新定位門鉸鏈與艙口側壁'
    raise ValueError((k,x,y))

def reconcile():
    baseline={k:[] for k in LENGTH}
    if REPORT.exists():
        with REPORT.open(encoding='utf-8-sig') as f:
            for k,src,line,*_ in list(csv.reader(f))[1:]:
                if src=='初掃':baseline[k].append(line)
    records=[]
    for k in LENGTH:
        before=QA/'review'/(k+'.before')
        original=before.read_text('utf8').splitlines() if before.exists() else baseline[k]
        scanned=(QA/(k+'.qa')).read_text('utf8').splitlines()
        current={key(line):line for line in scanned}
        assert len(current)==len(scanned) and original and scanned
        for line in original:
            pair=key(line)
            _,x,_,y=pair
            if pair in current:
                records.append([k,'初掃',line,'結構接合',reason(k,pair),current.pop(pair)])
            elif y=='Flap carriage rail':
                assert any(t[:2]==pair[:2] and t[3]==y for t in current)
                records.append([k,'初掃',line,'改為獨立滑軌','舊掃描按襟翼合併，現按每支軌道、每端分列',''])
            else:
                records.append([k,'初掃',line,'複掃未再相交',resolution(k,x,y),''])
        for pair,line in current.items():
            records.append([k,'複掃新增','','結構接合',reason(k,pair),line])
    assert sum(r[1]=='初掃' for r in records)==1112
    return records

if __name__=='__main__':
    records=reconcile()
    print(Counter((r[1],r[3]) for r in records))
    with REPORT.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['機型','批次','原始接觸與區間','判讀','接點或修改','複掃接觸與區間'])
        w.writerows(records)
