"""Draw original, illustrative flight-deck textures for the Blender build (Pillow)."""
from pathlib import Path
import sys
import math
import random

from PIL import Image, ImageDraw, ImageFont

OUT = Path(sys.argv[1])
W, H = 640, 400
WHITE, GREEN, CYAN, GOLD = "#d8e6e8", "#63eaa3", "#58cfdf", "#ffc862"


def font(size):
    return ImageFont.load_default(size=size)


def draw_face(kind):
    image = Image.new("RGB", (W, H), "#05090d")
    d = ImageDraw.Draw(image)

    def label(x, y, value, color=WHITE, size=14):
        d.text((x, y), value, font=font(size), fill=color)

    def line(points, color=WHITE, width=2):
        d.line(points, fill=color, width=width)

    def nav(cx):
        for radius in (60, 115, 173):
            d.arc((cx-radius, 298-radius, cx+radius, 298+radius), 211, 329, WHITE, 2)
        line([(cx-72,158),(cx-48,196),(cx,255),(cx,294)], GREEN, 3)
        for x, y, name in [(cx-72,158,"TPE"),(cx-48,196,"DCT")]:
            d.polygon([(x,y-5),(x+4,y),(x,y+5),(x-4,y)],outline=CYAN)
            label(x+9,y-11,name,CYAN)
        line([(cx-13,301),(cx,295),(cx,283),(cx,295),(cx+13,301)],GOLD)
        for i in range(-6,7):
            theta=math.radians(i*10)
            x,y=cx+173*math.sin(theta),298-173*math.cos(theta)
            line([(x,y),(x-7*math.sin(theta),y+7*math.cos(theta))],WHITE,2)
            if i%2==0:
                label(x-12,y-17,str((270+i*10)%360),size=11)
        for dx,dy,ident in [(55,135,"DRAKE"),(-77,239,"MARCH"),(42,202,"TONNY")]:
            x=cx+dx
            d.polygon([(x,dy-4),(x-4,dy+4),(x+4,dy+4)],outline="#957cb0")
            label(x+6,dy-5,ident,"#957cb0",10)

    label(15,8,{"flight":"MACH     ALT CRZ      NAV", "system":"ENG     /     CRUISE",
                "flightplan":"FMS 1    ACTIVE / F-PLN","chart":"OIS    /    AIRPORT CHART",
                "performance":"OIS    /    FLIGHT OPERATIONS"}[kind],GREEN,19)
    line([(12,39),(628,39)],"#516166")
    if kind == "flight":
        d.rectangle((48,90,251,192),fill="#377bb3")
        d.rectangle((48,192,251,282),fill="#956142")
        line([(48,192),(251,192)])
        for deg in range(-3,4):
            half = 17 if deg % 2 else 30
            line([(150-half,192+deg*15),(150+half,192+deg*15)])
        line([(99,195),(128,195),(128,201),(142,201)],GOLD,4)
        line([(158,201),(173,201),(173,195),(201,195)],GOLD,4)
        for i in range(7):
            label(9,85+i*30,str(310-i*10),size=12)
            label(258,85+i*30,str(360-i*2),size=12)
        for x,num in [(4,"280"),(251,"35000")]:
            d.rectangle((x,181,x+54,204),fill="#070d11",outline=GOLD)
            label(x+3,183,num,GREEN,15)
        for k in range(21):
            y=83+10*k
            line([(39,y),(44 if k%3 else 48,y)],WHITE,1)
            line([(252,y),(258 if k%3 else 263,y)],WHITE,1)
        line([(315,44),(315,362)],"#536369")
        nav(480)
        d.rectangle((336,307,617,350),outline="#788487")
        line([(341,343),(379,340),(408,332),(450,336),(498,321),(538,332),(610,338)],GREEN,2)
        line([(342,319),(610,319)],CYAN,1)
        label(24,321,"M .820",GREEN,19)
        label(208,321,"STD",CYAN,19)
    elif kind == "chart":
        d.rectangle((20,62,470,350),fill="#202929",outline="#829291")
        for offset in (0,95):
            line([(52,297-offset),(390,140-offset//2)],"#e2e4db",9)
            line([(72,307-offset),(405,150-offset//2)],"#86a7a9",3)
        for i in range(8):
            x,y=90+i*33,275-i*15
            line([(x,y),(x+20,y+25),(x+48,y+18)],"#b6a17b",2)
        for i, t in enumerate(("AIRPORT","CHARTS","TAXI","INFO","NOTES")):
            d.rectangle((494,68+i*54,618,103+i*54),outline="#65767c")
            label(504,75+i*54,t,CYAN)
    elif kind == "performance":
        label(22,57,"PERFORMANCE",WHITE,24)
        for i,t in enumerate(("FLIGHT","AIRPORT","RUNWAY","WEIGHT","WIND","TEMPERATURE")):
            col,row=i%2,i//2
            x,y=22+col*304,114+row*76
            label(x,y,t,"#a3b8ba",12)
            d.rounded_rectangle((x,y+18,x+274,y+52),4,fill="#26343d",outline="#788c93")
            label(x+10,y+24,("REFERENCE","RCTP","23R","---- KG","--- / --","-- 簞C")[i],CYAN)
    elif kind == "system":
        for i, text in enumerate(("N1 %","EGT","N2 %","FF")):
            y=83+72*i
            label(122,y,text)
            for x in (66,227):
                d.arc((x-35,y-11,x+35,y+53),178,355,WHITE,3)
                line([(x,y+19),(x+20,y-2)],GREEN,3)
                label(x-13,y+25,("82.4","612","90.8","2.20")[i],GREEN)
        line([(324,46),(324,352)],"#516166",1)
        label(351,62,"CAB PRESS",WHITE,18)
        for i,t in enumerate(("CAB ALT     5200 FT","DELTA P      7.6 PSI","CAB V/S        0 FT/MIN")):
            label(351,103+i*31,t,GREEN)
        line([(340,218),(616,218)],"#516166")
        label(351,232,"FUEL ON BOARD",WHITE,18)
        label(351,269,"TOTAL   38 400 KG",GREEN,19)
        label(351,307,"TAT  -21 C      SAT  -49 C",CYAN)
    else:
        d.rectangle((10,50,306,352),outline="#627077")
        d.rectangle((318,50,630,352),outline="#627077")
        label(24,57,"WAYPOINT         UTC    FL",WHITE)
        label(333,57,"ACTIVE  /  PROGRESS",WHITE)
        for i,(t,utc,fl) in enumerate((("RCTP","1020","---"),("TPE","1026","075"),
                                       ("DCT","1054","350"),("RJTT","1315","---"))):
            y=95+i*57
            label(23,y,t,GREEN,20)
            label(151,y,utc,GREEN,16)
            label(246,y,fl,CYAN,16)
            line([(23,y+29),(297,y+29)],"#36474e",1)
        for i,(t,v) in enumerate((("CRZ FL","350"),("CI","35"),("DEST","RJTT"),
                                   ("UTC","1315"),("EFOB","16.8 T"))):
            label(339,98+i*46,t,WHITE)
            label(514,98+i*46,v,CYAN,18)
    line([(12,364),(628,364)],"#48565d")
    label(18,374,"DISPLAY    /    A350",CYAN)
    image.save(OUT / (kind + ".png"))
    if kind == "flight":
        right = image.copy()
        right.paste(image.crop((320,42,640,362)), (0,42))
        right.paste(image.crop((0,42,320,362)), (320,42))
        right.save(OUT/"flight_right.png")


for face in ("flight","chart","system","flightplan","performance"):
    draw_face(face)
def radio_face():
    image=Image.new("RGB",(320,448),"#425363")
    d=ImageDraw.Draw(image)
    d.rounded_rectangle((19,20,303,157),7,fill="#11191b",outline="#0a1014",width=5)
    for i,(a,b) in enumerate((("121.900","118.700"),("124.850","121.500"),("128.300","120.500"))):
        y=29+i*40
        d.text((32,y),a,font=font(20),fill=GREEN)
        d.text((181,y),b,font=font(19),fill=CYAN)
        d.line((27,y+27,295,y+27),fill="#657075")
    for i,t in enumerate(("VHF","HF","NAV","TEL","SQWK","MENU","1","2","3","4","5","6","7","8","9","CLR","0","ENT")):
        x,y=18+(i%6)*49,180+(i//6)*47
        d.rounded_rectangle((x,y,x+41,y+34),4,fill="#182125",outline="#7f8b99",width=2)
        d.text((x+4,y+9),t,font=font(13),fill=WHITE)
    for i,t in enumerate(("VHF 1","VHF 2","VHF 3","INT")):
        d.text((19+i*74,354),t,font=font(14),fill=WHITE)
    image.save(OUT/"radios.png")


def fabric_tile():
    rng=random.Random(359)
    size=256
    image=Image.new("RGB",(size,size))
    pixels=image.load()
    for y in range(size):
        for x in range(size):
            grain=rng.randrange(-9,10) + (5 if (x+y)%4==0 else 0)
            pixels[x,y]=(49+grain,72+grain,95+grain)
    d=ImageDraw.Draw(image)
    for x,y in [(63,58),(181,181)]:
        for i in range(4):
            t=i*math.pi/4
            dx,dy=10*math.cos(t),10*math.sin(t)
            d.line((x-dx,y-dy,x+dx,y+dy),fill="#63798c")
    image.save(OUT/"seatcloth.png")


radio_face()
fabric_tile()
grille=Image.new("RGB",(256,128),"#516377")
draw=ImageDraw.Draw(grille)
for row in range(18):
    for col in range(36):
        x,y=6+col*7+3*(row%2),5+row*7
        if ((x-128)/121)**2+((y-64)/61)**2<1:
            draw.ellipse((x-1,y-1,x+2,y+2),fill="#162634")
grille.save(OUT/"speaker.png")
flight_image=Image.open(OUT/"flight.png")
flight_image.crop((32,74,256,292)).save(OUT/"standby.png")
