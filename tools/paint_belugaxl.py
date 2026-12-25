"""Generate a side-projected BelugaXL paint atlas from original vector primitives.
Livery reference F-GXLH, ship 2. No photograph or downloaded texture embedded.
Coordinate pair = station aft of nose and height in metres. Port and starboard
lettering are laid out independently, reading left to right on either side.
"""
from pathlib import Path
import math
from PIL import Image,ImageDraw,ImageFont

OUT=Path(__file__).resolve().parents[1]/'models'/'textures'/'belugaxl.png'
S=64
def artwork():
    image=Image.new('RGB',(64*S,40*S),'white')
    ink='#081528'
    navy='#082454'
    light='#609cd3'
    for port in (True,False):
        layer=Image.new('RGB',(64*S,20*S),'white')
        draw=ImageDraw.Draw(layer)
        def xy(x,z):return round(x*S),round((20-z)*S)
        def poly(col,points):draw.polygon([xy(x,z) for x,z in points],fill=col)
        def arc(a,b,c,d):
            return [tuple(sum(w*p[j] for w,p in zip(((1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3),(a,b,c,d))) for j in range(2)) for t in (i/80 for i in range(81))]
        def ellipse(x,z,w,h,col):
            draw.ellipse((*xy(x-w,z+h),*xy(x+w,z-h)),fill=col)
        def text(word,s,z,w,h,color):
            font=ImageFont.truetype('arialbd.ttf',340)
            l,t,r,b=font.getbbox(word)
            mask=Image.new('L',(r-l,b-t))
            ImageDraw.Draw(mask).text((-l,-t),word,font=font,fill=255)
            mask=mask.resize((round(w*S),round(h*S)),Image.Resampling.LANCZOS)
            if not port:mask=mask.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            layer.paste(color,xy(s,z+h),mask)
        # Pale oversize XL behind the titles.
        poly('#bec9d4',[(30,13.5),(33.4,13.5),(36,10.49),(38.6,13.5),(41.9,13.5),
                         (37.58,8.45),(42,3.7),(38.4,3.7),(36,6.53),(33.5,3.7),(30,3.7),(34.4,8.45)])
        poly('#b5c2d0',[(42,13.5),(45,13.5),(45,6.2),(50,6.2),(50,3.7),(42,3.7)])
        text('AIRBUS',17.2,6.95,10.6,2.32,light)
        text('BELUGA',28.15,6.95,10.0,1.78,navy)
        text('F-GXLH',44.8,4.36,2.0,.33,ink)
        # F-GXLH: stylized XL and ship number on each stabilizer endplate.
        text('XL',1.43,14.41,3.67,2.31,'#a2b3c8')
        text('2',2.57,14.77,1.39,1.80,navy)
        # A sweeping blue band flows onto the vertical fin.
        boundary=arc((41.0,0),(48.6,3.2),(51.25,8.6),(60.4,20))
        poly('#09256b',boundary+[(64,20),(64,0)])
        poly('#103c91',arc((46,0),(49,5),(55,9),(61,20))+[(64,20),(64,0)])
        for j,col in enumerate(['#2662b3','#83b7e6','#3677c9','#93c1e8','#225db3']):
            s=48.25+j*1.4
            poly(col,arc((s,19.6),(s+3.6,12.2),(56.3+j*.37,10.7+j*1.25),(63,10.3+j*1.45))+
                     arc((63,11.56+j*1.45),(56.6+j*.37,11.07+j*1.25),(s+4.5,13.1),(s+1.2,19.6)))
        # The grin passes through the flight deck windows, below the cargo door.
        poly(ink,arc((.55,3.8),(3.1,5.19),(6.24,3.78),(10.54,4.52))+
             arc((10.54,4.52),(11.3,4.72),(12.25,4.3),(12.12,4.12))+
             arc((12.12,4.12),(12.01,3.95),(11.22,4.34),(10.75,4.25))+
             arc((10.75,4.25),(7.55,3.82),(4.31,3.23),(.55,3.8)))
        x,z=14.38,6.05
        for r,h,color in [(1.03,.78,ink),(.85,.66,'#334457'),(.76,.54,'#8aafc8')]:
            ellipse(x,z,r,h,color)
        ellipse(x-.08,z+.08,.635,.53,'#040c1b')
        ellipse(x-.235,z+.26,.29,.256,'#fafcff')
        ellipse(x+.36,z-.145,.104,.077,'#99d8ff')
        poly(ink,arc((x-1.22,z+.15),(x-.12,z+1.28),(x+.67,z+.8),(x+1.19,z-.21))+
                 arc((x+1.19,z-.21),(x+.65,z+.31),(x-.43,z+.81),(x-1.22,z+.15)))
        # Door markings, inspection panels and fuselage seams.
        for s in [5.78,8.15,12.8,16.14,21.6,37.26,42.28,46.3,49.35]:
            draw.line([xy(s,2.3),xy(s,12.9)],fill='#d5dde4',width=1)
        for s,z in [(5.3,3.3),(8.9,2.82),(14.3,4.47),(18.05,3.61),(40.14,4.34),(47.04,6.32)]:
            draw.rounded_rectangle((*xy(s,z+.25),*xy(s+.36,z)),radius=3,outline='#9ab1c7',width=2)
        if not port:layer=layer.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        image.paste(layer,(0,0 if port else 20*S))
    OUT.parent.mkdir(exist_ok=True,parents=True)
    image.save(OUT,optimize=True)

if __name__=='__main__':artwork()
