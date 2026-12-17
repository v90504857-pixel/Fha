import numpy as np, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
S=2; W0,H0=360,640; W,H=W0*S,H0*S
FNT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def font(sz): return ImageFont.truetype(FNT,int(sz*S))
BLK=(14,12,18,255)
def sp(pts): return [(x*S,y*S) for x,y in pts]
def C(c,a=255): return (int(c[0]),int(c[1]),int(c[2]),a)

class Sc:
    def __init__(s,top,bot):
        t=np.array(top,float); b=np.array(bot,float); g=np.linspace(0,1,H)[:,None,None]
        s.im=Image.fromarray((t*(1-g)+b*g).astype('uint8')*np.ones((H,W,3),'uint8')).convert('RGBA')
    def D(s): return ImageDraw.Draw(s.im)
    def comp(s,L): s.im=Image.alpha_composite(s.im,L)
    def glow(s,x,y,r,col,a=.7):
        x0,y0,x1,y1=[int(v*S) for v in (max(0,x-r),max(0,y-r),min(W0,x+r),min(H0,y+r))]
        if x1<=x0 or y1<=y0: return
        yy,xx=np.mgrid[y0:y1,x0:x1]
        d=np.sqrt((xx-x*S)**2+(yy-y*S)**2)/(r*S)
        al=np.clip(1-d,0,1)**2*a
        L=np.zeros((H,W,4),np.uint8); L[y0:y1,x0:x1,:3]=col; L[y0:y1,x0:x1,3]=(al*255).astype('uint8')
        s.comp(Image.fromarray(L,'RGBA'))
    def shade(s,pts,col,a):  # translucent polygon (light shafts)
        L=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(L).polygon(sp(pts),fill=C(col,int(a*255)))
        s.comp(L.filter(ImageFilter.GaussianBlur(3*S)))
    def veil(s,col,a):
        s.comp(Image.new('RGBA',(W,H),C(col,int(a*255))))
    def vignette(s,a=.55):
        yy,xx=np.mgrid[0:H,0:W]; d=np.sqrt(((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2)
        al=np.clip((d-.55)/.85,0,1)**1.5*a; L=np.zeros((H,W,4),np.uint8); L[...,3]=(al*255).astype('uint8'); L[...,:3]=(5,5,12)
        s.comp(Image.fromarray(L,'RGBA'))
    def rect(s,b,fill,ow=2,r=0):
        s.D().rounded_rectangle([min(b[0],b[2])*S,min(b[1],b[3])*S,max(b[0],b[2])*S,max(b[1],b[3])*S],radius=r*S,fill=C(fill),outline=BLK if ow else None,width=int(ow*S))
    def ell(s,b,fill,ow=2):
        s.D().ellipse([min(b[0],b[2])*S,min(b[1],b[3])*S,max(b[0],b[2])*S,max(b[1],b[3])*S],fill=C(fill),outline=BLK if ow else None,width=int(ow*S))
    def poly(s,pts,fill,ow=2):
        d=s.D(); d.polygon(sp(pts),fill=C(fill))
        if ow: d.line(sp(pts+[pts[0]]),fill=BLK,width=int(ow*S),joint='curve')
    def line(s,pts,w=2,col=BLK):
        s.D().line(sp(pts),fill=C(col) if len(col)==3 else col,width=int(w*S),joint='curve')
    def text(s,x,y,t,sz=14,fill=(255,255,255),stroke=(10,10,10),anchor='mm'):
        s.D().text((x*S,y*S),t,font=font(sz),fill=C(fill),anchor=anchor,stroke_width=int(2*S),stroke_fill=C(stroke))
    def stars(s,n=40,ymax=250,seed=3):
        r=random.Random(seed); d=s.D()
        for _ in range(n):
            x,y=r.uniform(0,360),r.uniform(0,ymax); q=r.choice([.8,1,1.4]); d.ellipse([(x-q)*S,(y-q)*S,(x+q)*S,(y+q)*S],fill=(230,235,255,200))
    def moon(s,x,y,r):
        s.glow(x,y,r*3.2,(140,160,255),.55); s.ell((x-r,y-r,x+r,y+r),(236,240,255),0)
    def hills(s,col,base,amp,seed=1,ph=0):
        pts=[(0,640)]+[(x,base-amp*(math.sin(x/55+seed+ph)*.6+math.sin(x/23+seed*2)*.4)) for x in range(0,361,6)]+[(360,640)]
        s.poly(pts,col,0)
    def tomb(s,x,y,w,h,col=(112,118,136),cross=True):
        s.rect((x-w/2,y-h,x+w/2,y),col,2,w/2.3)
        if cross: s.line([(x,y-h*.78),(x,y-h*.4)],2.5,(60,64,80)); s.line([(x-w*.2,y-h*.62),(x+w*.2,y-h*.62)],2.5,(60,64,80))
    def bell(s,x,y,sz,ang=0,glow=True):
        pts=[(-.62,0),(-.52,-.35),(-.36,-.82),(0,-1.02),(.36,-.82),(.52,-.35),(.62,0)]
        a=math.radians(ang); P=[(x+(px*math.cos(a)-(py+1)*math.sin(a))*sz, y+(px*math.sin(a)+(py+1)*math.cos(a))*sz-sz) for px,py in pts]
        if glow: s.glow(x,y,sz*2.2,(255,200,90),.5)
        s.poly(P,(236,184,60),2); cx=sum(p[0] for p in P)/7; cy=max(p[1] for p in P)
        s.ell((cx-sz*.14,cy-sz*.05,cx+sz*.14,cy+sz*.23),(190,140,40),1.5)
    def post(s,x,y,hgt):
        s.line([(x,y),(x,y-hgt)],3,(40,40,50)); s.line([(x,y-hgt),(x+16,y-hgt+4)],3,(40,40,50))
    def soil(s,y0,y1,dark=False):
        s.rect((-4,y0,364,y1),(96,64,42) if not dark else (60,42,34),0)
        r=random.Random(5)
        for i in range(70):
            x,yv=r.uniform(0,360),r.uniform(y0+6,y1); q=r.uniform(1.5,4)
            s.ell((x-q,yv-q*.7,x+q,yv+q*.7),r.choice([(130,92,62),(78,52,36),(140,130,120)]),0)
        s.line([(0,y0),(360,y0)],3,(24,60,40))
    def coffin(s,x,y,w,h,open_=False):
        pts=[(x-w/2,y-h*.5),(x-w/2+h*.35,y-h/2-6),(x+w/2-h*.35,y-h/2-6),(x+w/2,y-h*.5),(x+w/2-h*.3,y+h/2),(x-w/2+h*.3,y+h/2)]
        s.poly(pts,(118,76,44),2.5)
        s.poly([(x-w/2+10,y-h*.42),(x+w/2-10,y-h*.42),(x+w/2-h*.3-4,y+h*.38),(x-w/2+h*.3+4,y+h*.38)],(52,34,30),0)
    def house(s,x,y,w,h,wall,roof,lit=0.5,seed=1,porch=True):
        r=random.Random(seed)
        s.rect((x,y-h,x+w,y),wall,2.5); s.poly([(x-8,y-h),(x+w/2,y-h-w*.42),(x+w+8,y-h)],roof,2.5)
        for i in range(2):
            for j in range(2):
                wx=x+w*.12+i*w*.44; wy=y-h+h*.12+j*h*.4; on=r.random()<lit
                if on: s.glow(wx+w*.12,wy+h*.1,w*.34,(255,190,90),.45)
                s.rect((wx,wy,wx+w*.28,wy+h*.28),(255,204,110) if on else (34,44,86),2)
                s.line([(wx+w*.14,wy),(wx+w*.14,wy+h*.28)],1.5); s.line([(wx,wy+h*.14),(wx+w*.28,wy+h*.14)],1.5)
        if porch:
            s.rect((x+w*.34,y-h*.42,x+w*.66,y),(70,44,34),2)
            s.rect((x-4,y-3,x+w+4,y+4),(120,98,80),2)
    def lantern(s,x,y,sz=1):
        s.glow(x,y,38*sz,(255,170,70),.75); s.rect((x-3*sz,y-5*sz,x+3*sz,y+5*sz),(255,206,110),1.5); s.line([(x,y-5*sz),(x,y-9*sz)],1.5)
    def clock(s,x,y,r,hh=2,mm=0,col=(240,232,205)):
        s.ell((x-r,y-r,x+r,y+r),col,2.5)
        for k in range(12):
            a=math.radians(k*30); s.line([(x+math.sin(a)*r*.82,y-math.cos(a)*r*.82),(x+math.sin(a)*r*.95,y-math.cos(a)*r*.95)],1.5)
        a=math.radians(hh*30+mm/2); s.line([(x,y),(x+math.sin(a)*r*.5,y-math.cos(a)*r*.5)],2.5)
        a=math.radians(mm*6); s.line([(x,y),(x+math.sin(a)*r*.8,y-math.cos(a)*r*.8)],2)
    def paper(s,x,y,w,h,rot=0,txt='IOU',tc=(120,40,40)):
        L=Image.new('RGBA',(W,H),(0,0,0,0)); t=Sc.__new__(Sc); t.im=L
        t.rect((x-w/2,y-h/2,x+w/2,y+h/2),(244,236,214),2)
        for k in range(3): t.line([(x-w*.35,y-h*.1+k*h*.2),(x+w*.35,y-h*.1+k*h*.2)],1.3,(150,140,120))
        t.text(x,y-h*.32,txt,max(6,h*.22),tc,(244,236,214))
        s.comp(L.rotate(rot,center=(x*S,y*S),resample=Image.BICUBIC))
    def finish(s,vig=.5):
        s.vignette(vig); return s.im.convert('RGB').resize((W0*2//1,H0*2//1)) if False else s.im.convert('RGB')

HANDS={'down':((-19,-36),(19,-36)),'up':((-24,-86),(24,-86)),'hold':((-9,-34),(9,-34)),'pointr':((-17,-38),(40,-66)),
 'pointl':((-40,-66),(17,-38)),'shrug':((-27,-54),(27,-54)),'chest':((-8,-52),(8,-52)),'dig':((-22,-30),(14,-20)),'head':((-17,-38),(14,-86)),
 'drag':((-30,-58),(30,-58)),'writ':((-8,-34),(22,-44)),'wave':((-17,-38),(34,-78))}
KINDS={'husband':dict(body=(72,76,104),hat=None),'wife':dict(body=(128,74,150),hat='bun'),'doctor':dict(body=(58,58,70),hat='top'),
 'neighbor':dict(body=(232,222,196),hat='cap'),'f1':dict(body=(170,98,70),hat='bowler'),'f2':dict(body=(70,120,98),hat='flat'),
 'f3':dict(body=(190,160,90),hat='bald'),'f4':dict(body=(100,100,150),hat='cap2'),'banker':dict(body=(40,60,48),hat='top')}

def char(s,x,y,h,kind,expr='calm',pose='down',mul=(1,1,1),rim=None,rot=0,flip=False,prop=None,body=None,talk=False):
    u=h/100; dx=-1 if flip else 1; k=KINDS[kind]; bc=body or k['body']
    L=Image.new('RGBA',(W,H),(0,0,0,0)); t=Sc.__new__(Sc); t.im=L
    X=lambda v:x+v*u*dx; Y=lambda v:y+v*u
    lw=max(1.6,2.2*u)
    for sx in (-5,5): t.line([(X(sx),Y(-30)),(X(sx*1.3),Y(-2))],lw*1.1); t.ell((X(sx*1.3-3.4),Y(-3),X(sx*1.3+3.4),Y(2)),(30,28,34),1)
    t.ell((X(-13),Y(-62),X(13),Y(-28)),bc,max(1.6,2.2*u))
    if kind=='doctor': t.poly([(X(-3),Y(-60)),(X(3),Y(-60)),(X(0),Y(-48))],(236,236,240),1)
    if kind=='husband': t.poly([(X(-5),Y(-61)),(X(5),Y(-61)),(X(0),Y(-50))],(236,236,240),1)
    if kind=='wife': t.ell((X(-14),Y(-50),X(14),Y(-30)),(92,50,112),0); 
    hd=Y(-72); hr=17*u
    ha,hb=HANDS[pose]
    for sx,hp in ((-1,ha),(1,hb)):
        sh=(X(sx*9),Y(-56)); hn=(X(hp[0]),Y(hp[1])); el=((sh[0]+hn[0])/2,(sh[1]+hn[1])/2+5*u)
        t.line([sh,el,hn],lw); t.ell((hn[0]-2.2*u,hn[1]-2.2*u,hn[0]+2.2*u,hn[1]+2.2*u),(246,240,230),1.3)
    t.ell((X(-17),hd-hr,X(17),hd+hr),(250,248,244),max(1.8,2.6*u))
    hat=k['hat']
    if hat=='top': t.rect((X(-11),Y(-107),X(11),Y(-86)),(24,24,30),1.8); t.rect((X(-18),Y(-89),X(18),Y(-85)),(24,24,30),1.5)
    if hat=='bowler': t.ell((X(-13),Y(-97),X(13),Y(-80)),(44,40,48),1.8); t.rect((X(-18),Y(-85),X(18),Y(-81)),(44,40,48),1.5)
    if hat=='flat': t.rect((X(-15),Y(-95),X(15),Y(-84)),(90,70,50),1.8)
    if hat=='cap' or hat=='cap2':
        c=(190,48,50) if kind=='neighbor' else (60,80,150)
        t.poly([(X(-15),Y(-86)),(X(15),Y(-86)),(X(22),Y(-100)),(X(8),Y(-106))],c,1.8); t.ell((X(18),Y(-106),X(26),Y(-98)),(245,245,245),1.3)
    if hat=='bun': t.ell((X(-6),Y(-98),X(8),Y(-86)),(34,26,34),1.8); t.arc=None
    if kind=='husband': t.poly([(X(-4),Y(-86)),(X(0),Y(-100)),(X(5),Y(-86))],(120,78,46),1.6)
    if kind=='wife':
        t.poly([(X(-17),hd-2*u),(X(-14),hd-hr-3*u),(X(14),hd-hr-3*u),(X(17),hd-2*u),(X(10),hd-9*u),(X(-10),hd-9*u)],(34,26,34),0)
    ey=hd+0*u; ex=6.5*u
    def eye(sx,kind_='dot'):
        cx=X(sx*6.5); 
        if kind_=='dot': t.ell((cx-1.8*u,ey-1.8*u,cx+1.8*u,ey+2.2*u),BLK[:3],0)
        if kind_=='big': t.ell((cx-3.8*u,ey-4.2*u,cx+3.8*u,ey+4.2*u),(255,255,255),1.4); t.ell((cx-1.3*u,ey-1.3*u,cx+1.3*u,ey+1.3*u),BLK[:3],0)
        if kind_=='lid': t.ell((cx-2.2*u,ey-.5*u,cx+2.2*u,ey+2.4*u),BLK[:3],0); t.line([(cx-3.6*u,ey-.8*u),(cx+3.6*u,ey-.8*u)],lw)
        if kind_=='shut': t.line([(cx-3.4*u,ey),(cx,ey+2.2*u),(cx+3.4*u,ey)],lw*.9)
    def brow(sx,a1,a2,hh=-5): t.line([(X(sx*6.5-4*u*sx*-1*0-4*u),ey+hh*u+a1*u),(X(sx*6.5+4*u),ey+hh*u+a2*u)],lw)
    mo=hd+9*u
    if expr=='calm': eye(-1);eye(1); t.line([(X(-5),mo),(X(5),mo)],lw*.8)
    if expr=='scared':
        eye(-1,'big');eye(1,'big'); t.line([(X(-10),ey-8*u),(X(-3),ey-11*u)],lw);t.line([(X(10),ey-8*u),(X(3),ey-11*u)],lw)
        t.ell((X(-3),mo-1*u,X(3),mo+5*u),(60,30,40),1.5); t.poly([(X(14),ey-14*u),(X(11.5),ey-9*u),(X(16.5),ey-9*u)],(120,190,255),1.2)
    if expr=='smirk' or expr=='smug':
        eye(-1,'lid');eye(1,'lid'); t.line([(X(-10),ey-6*u),(X(-3),ey-6*u)],lw); t.line([(X(3),ey-9*u),(X(10),ey-6.5*u)],lw)
        t.line([(X(-4),mo),(X(3),mo+1*u),(X(7),mo-2*u)],lw*.8)
    if expr=='angry':
        eye(-1);eye(1); t.line([(X(-10),ey-8*u),(X(-3),ey-4*u)],lw*1.2);t.line([(X(10),ey-8*u),(X(3),ey-4*u)],lw*1.2)
        t.rect((X(-5),mo-2*u,X(5),mo+3*u),(255,255,255),1.2) if not flip else t.rect((X(5),mo-2*u,X(-5),mo+3*u),(255,255,255),1.2)
    if expr=='sleepy': eye(-1,'shut');eye(1,'shut'); t.line([(X(-4),mo),(X(4),mo)],lw*.8)
    if expr=='grin':
        eye(-1);eye(1); t.line([(X(-10),ey-7*u),(X(-3),ey-6*u)],lw); t.line([(X(3),ey-6*u),(X(10),ey-7*u)],lw)
        t.poly([(X(-6),mo-1*u),(X(6),mo-1*u),(X(3),mo+5*u),(X(-3),mo+5*u)],(255,255,255),1.3)
    if expr=='worry':
        eye(-1,'big');eye(1,'big'); t.line([(X(-10),ey-8*u),(X(-3),ey-10*u)],lw); t.line([(X(10),ey-8*u),(X(3),ey-10*u)],lw); t.line([(X(-4),mo+2*u),(X(0),mo),(X(4),mo+2*u)],lw*.8)
    if talk: t.ell((X(-5),mo-1*u,X(5),mo+7*u),(70,26,36),max(1.6,2.2*u)); t.ell((X(-3),mo+3*u,X(3),mo+6.5*u),(220,110,120),0)
    if kind in('doctor',): t.line([(X(-8),mo-3*u),(X(0),mo-5*u),(X(8),mo-3*u)],lw*1.4)
    if kind=='husband': t.line([(X(-6),mo-3*u),(X(6),mo-3*u)],lw*.9)
    if prop=='bag': t.rect((X(ha[0]*0+hb[0]-6*u),Y(hb[1]+2),X(hb[0]+8*u),Y(hb[1]+16)),(110,70,40),1.8)
    if prop=='shovel': 
        t.line([(X(hb[0]),Y(hb[1])),(X(hb[0]+10*u),Y(hb[1]+60))],lw*1.2,(120,90,60)); t.poly([(X(hb[0]+6*u),Y(hb[1]+58)),(X(hb[0]+18*u),Y(hb[1]+58)),(X(hb[0]+16*u),Y(hb[1]+76)),(X(hb[0]+8*u),Y(hb[1]+76))],(150,156,170),1.6)
    if prop=='lantern': s_=s; 
    if rot: L=L.rotate(rot,center=(x*S,(y-45*u)*S),resample=Image.BICUBIC)
    a=np.array(L).astype(float); a[...,:3]=np.clip(a[...,:3]*np.array(mul),0,255); L=Image.fromarray(a.astype('uint8'),'RGBA')
    if rim:
        m=L.split()[3].filter(ImageFilter.MaxFilter(7*S+1)).filter(ImageFilter.GaussianBlur(5*S)); g=Image.new('RGBA',(W,H),C(rim,0)); g.putalpha(m.point(lambda v:int(v*.8))); s.comp(g)
    s.comp(L)
