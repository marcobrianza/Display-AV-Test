"""Rebuild the 24-second BrightSign diagnostic from scratch. Run with Python 3."""
import math
import os
import subprocess
import tempfile
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[1]
FPS, RATE = 60, 48000
YELLOW = '#FFFF00'
@lru_cache(None)
def font(size):
    for name in (os.getenv('AV_FONT'), '/System/Library/Fonts/Menlo.ttc',
                 'DejaVuSansMono-Bold.ttf', 'C:/Windows/Fonts/consolab.ttf'):
        if name:
            try:
                return ImageFont.truetype(name, size, index=int(name.endswith('Menlo.ttc')))
            except OSError:
                pass
    raise RuntimeError('Set AV_FONT to a bold monospaced TTF file.')

import sys
import argparse
FORMATS = ['800x600','1024x768','1280x800','1440x900','1680x1050','1920x1200',
           '2560x1600','3024x1964','1920x1080','3840x2160']
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('size', choices=FORMATS+['all'], nargs='?', default='2560x1600')
parser.add_argument('--still',action='store_true',help='Render frame 615 only')
args=parser.parse_args()
if args.size=='all':
    for size in FORMATS:
        subprocess.run([sys.executable,__file__,size]+(['--still'] if args.still else []),check=True)
    sys.exit()
W,H=map(int,args.size.split('x'))
g=math.gcd(W,H)
aspect='16:10' if W*10==H*16 else f'{W//g}:{H//g}'
NAME=f'BrightSign_AV_Test_24s_{W}x{H}_60p_HQ.mp4'
(OUT/'videos').mkdir(exist_ok=True)
(OUT/'references').mkdir(exist_ok=True)
sx,sy=W/2560,H/1600
scale=min(sx,sy)
def X(x):return round(sx*x)
def Y(y):return round(sy*y)
def S(v):return max(1,round(scale*v))
bg='#202126';fg='#f5f6fa';grey='#a5b1bf';ac='#ffe928'
im=Image.new('RGB',(W,H),bg)
d=ImageDraw.Draw(im)
def text(x,y,s,size,col=fg,a='mm'):
    d.text((x,y),s,font=font(max(8,S(size))),fill=col,anchor=a)

# The pixel scales measure actual output samples, not scaled design coordinates.
for left in [True,False]:
    for top in [True,False]:
        def u(i):return i if left else W-1-i
        def v(i):return i if top else H-1-i
        def line(x,y,r,b,c=fg,w=1):
            d.line((u(x),v(y),u(r),v(b)),fill=c,width=w)
        a,b=X(350),Y(280)
        line(0,0,a,0,fg,S(2));line(0,0,0,b,fg,S(2))
        line(a,0,a,b,fg,S(2));line(0,b,a,b,fg,S(2))
        line(a,Y(235),a,b,ac,S(6));line(X(305),b,a,b,ac,S(6))
        label=('TOP' if top else 'BOTTOM')+' '+('LEFT' if left else 'RIGHT')
        text(u(X(331)),v(Y(249)),label,30,fg,'rm' if left else 'lm')
        major=50 if W<3000 else 100
        for i in range(0,max(a,b)+1,5):
            c=ac if i%major==0 else fg if i%10==0 else grey
            h=30 if i%major==0 else 17 if i%10==0 else 8
            thick=S(2) if i%10==0 else 1
            if i<=a:
                line(i,Y(298),i,Y(298+h),c,thick)
                if i and i%major==0:text(u(i),v(Y(351)),str(i),22,ac)
            if i<=Y(270):
                line(X(363),i,X(363+h),i,c,thick)
                if i and i%major==0:text(u(X(420)),v(i),str(i),22,ac)
        for i in range(major,min(a,Y(210))+1,major):
            line(i,i,i+S(28),i,grey,S(2));line(i,i,i,i+S(17),grey,S(2))

for sign in [1,-1]:
    def u(n):return n if sign==1 else W-1-n
    def v(n):return n if sign==1 else H-1-n
    def rect(x,y,r,b,c):d.rectangle((min(x,r),min(y,b),max(x,r),max(y,b)),fill=c)
    for j,p in enumerate([1,2,3,5,7.5,10]):
        dx,dy=round(W*p/100),round(H*p/100)
        col=ac if j in [2,5] else fg
        x,y=X(905+j*150),Y(525+j*110)
        rect(x-X(49),v(dy),x+X(49),v(Y(169)),'#343a44')
        rect(x-X(49),v(dy),x+X(49),v(dy+S(5)-1),col)
        rect(u(dx),y-Y(31),u(X(270)),y+Y(31),'#343a44')
        rect(u(dx),y-Y(31),u(dx+S(5)-1),y+Y(31),col)
        text(x,v(Y(192)),str(p)+'%',29,col)
        text(u(X(331)),y,str(p)+'%',30,col)

d.rectangle((0,0,W-1,H-1),outline=fg,width=1)
text(W//2,Y(244),f'{W} × {H}  /  60 fps  /  {aspect}',45)
text(W//2,Y(298),'HEVC  •  24 s loop  •  AAC stereo  •  48 kHz',24,grey)
text(X(410),Y(347),'GRAYSCALE RAMP',23,fg,'lm')
ramp=np.rint(np.linspace(0,255,X(2150)-X(410))).astype('uint8')
im.paste(Image.fromarray(np.tile(ramp,(Y(82),1))).convert('RGB'),(X(410),Y(372)))
for i,c in enumerate(('white','yellow','cyan','lime','magenta','red','blue','black')):
    d.rectangle((X(410+i*217.5),Y(474),X(410+(i+1)*217.5)-1,Y(556)-1),fill=c)
for i,s in enumerate((1,2,4,8)):
    x,y=X(410+(i%2)*252),Y(632+(i//2)*276)
    a,b=np.indices((S(180),S(180)))
    im.paste(Image.fromarray((((a//s+b//s)%2)*255).astype('uint8')).convert('RGB'),(x,y))
    text(x,y+S(180)+Y(24),f'{s} px',24,fg,'lm')
def circle(cx,cy,r,color):
    m=r+3
    y,x=np.ogrid[-m:m+1,-m:m+1]
    coverage=np.clip(1.5-np.abs(np.hypot(x,y)-r),0,1)
    mask=Image.fromarray(np.rint(coverage*255).astype('uint8'))
    im.paste(color,(cx-m,cy-m,cx+m+1,cy+m+1),mask)

cx,cy,r=W//2,Y(914),S(270)
d.line((cx-S(300),cy,cx+S(300),cy),fill='#424650')
d.line((cx,cy-S(300),cx,cy+S(300)),fill='#424650')
circle(cx,cy,r,'#b3b8c2')
text(cx,cy,'4 s / orbit',30)
half=S(75)
d.rectangle((X(1815)-half,Y(706)-half,X(1815)+half,Y(706)+half),outline=fg,width=S(2))
circle(X(2024),Y(706),half,fg)
text(X(1740),Y(818),'Geometry',24,fg,'lm')
for j,levels in enumerate((range(0,64,8),[200,208,216,224,232,240,248,255])):
    for i,c in enumerate(levels):
        x,y=X(1736+53*i),Y(900+103*j)
        d.rectangle((x,y,x+S(48)-1,y+S(48)-1),fill=(c,c,c),outline='#545661')
        text(x+S(24),y+S(48)+Y(21),str(c),20)
for i in range(1,24):
    x=X(740+i*45)
    d.line((x,Y(1194 if i%4==0 else 1200),x,Y(1205)),fill=grey,width=S(2))
text(X(2140),Y(1220),'24s 00f',29,fg,'rm')
base=im.copy()

def second(i):
    global im,d
    im=base.copy()
    d=ImageDraw.Draw(im)
    for side,x in enumerate((454,1730)):
        on=i%4 in (side,2)
        d.rounded_rectangle((X(x),Y(1245),X(x+376),Y(1359)),S(12),fill=YELLOW if on else '#373942')
        text(X(x+188),Y(1301),('LEFT','RIGHT')[side],65,'#16171c' if on else '#a6aab5')
    text(cx,Y(1286),str(200<<(i//4))+' Hz',72)
    for h in range(6):
        x=1060+h*75
        d.rectangle((X(x),Y(1344),X(x+64),Y(1352)),fill=YELLOW if h==i//4 else '#646875')
    return im

def frames():
    global im,d
    for i in ([10] if args.still else range(24)):
        layer=second(i)
        for f in ([15] if args.still else range(FPS)):
            n=i*FPS+f
            im=layer.copy()
            d=ImageDraw.Draw(im)
            theta=2*math.pi*n/(4*FPS)
            x=round(cx+r*math.cos(theta))
            y=round(cy+r*math.sin(theta))
            m=S(26)
            d.rectangle((x-m,y-m,x+m-1,y+m-1),fill=YELLOW)
            text(X(420),Y(1220),f'{i:02d}s {f:02d}f',29,fg,'lm')
            a,b=X(740),X(1820)
            d.rectangle((a,Y(1216),b-1,Y(1226)-1),fill='#555865')
            d.rectangle((a,Y(1216),a-1+math.ceil((b-a)*(n+1)/(24*FPS)),Y(1226)-1),fill=YELLOW)
            if n==615:
                im.save(OUT/'references'/f'{W}x{H}.png')
                if W==2560:im.resize((1280,800),Image.Resampling.LANCZOS).save(OUT/'references'/'preview.png')
            yield im

def audio(path):
    t=np.arange(RATE)/RATE
    env=np.sin(np.clip(np.minimum(t-.045,.955-t)/.018,0,1)*np.pi/2)**2
    with open(path,'wb') as stream:
        for i in range(24):
            tone=.08*env*np.sin(2*np.pi*(200<<(i//4))*t)
            gains=((1,0),(0,1),(1,1),(0,0))[i%4]
            (tone[:,None]*gains).astype('<f4').tofile(stream)

def render():
    with tempfile.TemporaryDirectory() as tmp:
        pcm=Path(tmp)/'stereo.f32'
        audio(pcm)
        args=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24',
              '-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-f','f32le',
              '-ar',str(RATE),'-ac','2','-i',str(pcm),
              '-vf','setsar=1,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
              '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
              '-c:v','libx265','-preset','veryfast','-x265-params',
              'qp=2:ipratio=1.0:pbratio=1.0:keyint=240:scenecut=0:pools=5:log-level=error',
              '-tag:v','hvc1','-c:a','aac','-aac_ms','0','-b:a','256k',
              '-movflags','+faststart',str(OUT/'videos'/NAME)]
        with subprocess.Popen(args,stdin=subprocess.PIPE) as proc:
            for frame in frames():
                proc.stdin.write(frame.tobytes())
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError('Encoding failed')

if __name__=='__main__':
    if args.still: next(frames())
    else: render()
