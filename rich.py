import math, random, functools
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import fart
fart.W,fart.H=1080,1920
K=2; INK=(38,24,38)
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
@functools.lru_cache(maxsize=64)
def F(s): return ImageFont.truetype(FONT,int(s))
def mix(a,b,u): return tuple(int(x+(y-x)*u) for x,y in zip(a,b))
def dk(c,u=.22): return mix(c,(30,10,50),u)
def lt_(c,u=.3): return mix(c,(255,255,255),u)

class P:
    def __init__(s,im,ox=0,oy=0,z=1): s.d=ImageDraw.Draw(im); s.ox,s.oy,s.z=ox,oy,z
    def p(s,x,y): return ((s.ox+x*s.z)*K,(s.oy+y*s.z)*K)
    def box(s,x0,y0,x1,y1): return (*s.p(x0,y0),*s.p(x1,y1))
    def w(s,w): return max(1,int(w*s.z*K))
    def el(s,x,y,rx,ry,fill,w=4,out=INK): s.d.ellipse(s.box(x-rx,y-ry,x+rx,y+ry),fill=fill,outline=out if w else None,width=s.w(w) if w else 0)
    def rr(s,x0,y0,x1,y1,r,fill,w=4,out=INK): s.d.rounded_rectangle(s.box(x0,y0,x1,y1),r*s.z*K,fill=fill,outline=out if w else None,width=s.w(w) if w else 0)
    def poly(s,pts,fill,w=4):
        q=[s.p(*a) for a in pts]; s.d.polygon(q,fill=fill)
        if w: s.d.line(q+[q[0],q[1]],fill=INK,width=s.w(w),joint='curve')
    def line(s,pts,w,fill=INK):
        q=[s.p(*a) for a in pts]; s.d.line(q,fill=fill,width=s.w(w),joint='curve')
        for x,y in (q[0],q[-1]):
            r=s.w(w)/2; s.d.ellipse((x-r,y-r,x+r,y+r),fill=fill)
    def text(s,x,y,t,size,fill,sw=0): s.d.text(s.p(x,y),t,font=F(size*s.z*K),anchor='mm',fill=fill,stroke_width=s.w(sw) if sw else 0,stroke_fill=INK)
    def arc(s,x0,y0,x1,y1,a,b,fill,w): s.d.arc(s.box(x0,y0,x1,y1),a,b,fill=fill,width=s.w(w))

LOOK={'hero':dict(skin=(236,172,122),shirt=(48,112,222),hair=(42,28,36),style=0),
      'bunty':dict(skin=(214,146,100),shirt=(250,160,38),hair=(28,20,24),style=1)}
def limb(g,pts,col,w):
    g.line(pts,w+8); g.line(pts,w,col)
def hand(g,x,y,skin,s=1):
    for i,(dx,h) in enumerate(((-18,30),(-6,38),(6,36),(17,28))): limb(g,[(x+dx*s,y),(x+dx*s,y-h*s)],skin,9*s)
    g.el(x,y+4*s,27*s,23*s,skin); limb(g,[(x-22*s,y+8*s),(x-36*s,y-10*s)],skin,10*s)

def head(g,L,mood='ok',talk=0,t=0,nose=1.0,mole=False):
    sk,hr=L['skin'],L['hair']
    for s in (-1,1): g.el(s*112,12,24,32,sk); g.arc(s*112-13,-6,s*112+13,30,80 if s>0 else 280,260 if s>0 else 100,dk(sk),5)
    g.el(0,0,115,122,sk,5)
    g.el(0,62,86,54,lt_(sk,.07),0)
    for s in (-1,1): g.el(s*68,38,26,15,mix(sk,(240,80,90),.35),0)
    if L['style']==0:
        g.poly([(-122,-8),(-128,-78),(-92,-130),(-30,-156),(34,-158),(96,-132),(128,-78),(120,-6),(100,-54),(72,-78),(40,-52),(26,-84),(-20,-56),(-38,-86),(-78,-52),(-100,-60)],hr)
        g.arc(-80,-140,60,-60,200,300,lt_(hr,.28),8)
    else:
        for i in range(11):
            a=math.pi+i*math.pi/10; g.el(104*math.cos(a),-34+104*math.sin(a),34,34,hr,0)
        g.poly([(-112,-30),(-108,-96),(-50,-128),(50,-128),(108,-96),(112,-30),(80,-76),(0,-84),(-80,-76)],hr,0)
        for i in range(5): g.arc(-90+i*40,-140,-50+i*40,-104,190,340,lt_(hr,.25),5)
    blink=(t%3.1)<.11
    for s in (-1,1):
        x=s*44
        if blink or mood=='laugh': g.arc(x-26,-14,x+26,30,200,340,INK,8)
        else:
            ry=35 if mood=='shock' else 28
            g.el(x,0,29,ry,(255,255,255),4)
            px=x+(0 if mood=='shock' else math.sin(t*1.7)*5)
            g.el(px,3,15,17,(92,52,34),0); g.el(px,3,8,10,(20,10,18),0); g.el(px-5,-4,5,5,(255,255,255),0)
        raise_={'shock':-18,'confused':-20 if s>0 else 4,'sad':0,'laugh':-10}.get(mood,0)
        tilt={'shock':-s*4,'sad':-s*9,'confused':s*5}.get(mood,0)
        g.line([(x-27,-47+raise_-tilt*(1 if s>0 else -1)),(x,-55+raise_),(x+27,-47+raise_+tilt*(1 if s>0 else -1))],11,hr)
    g.el(0,32,16*nose,21*nose,mix(sk,(200,90,80),.22),3); g.el(-5*nose,25,5*nose,6*nose,lt_(sk,.35),0)
    my=74
    if mood=='laugh' or talk>.12:
        o=max(talk,.55 if mood=='laugh' else .12)
        g.el(0,my,30+o*12,8+o*30,(108,24,44),4)
        g.el(0,my+o*20,18+o*6,4+o*10,(236,100,116),0)
        g.rr(-21,my-7-o*26,21,my-o*26+6,4,(255,255,255),0)
    elif mood in ('sad','confused'): g.arc(-28,my,28,my+34,210,330,INK,7)
    else: g.arc(-32,my-32,32,my+12,30,150,INK,7)
    if mole: g.el(66,58,7,7,(92,48,34),0)

def person(im,x,y,z,who,mood='ok',talk=0,t=0,arm='down',nose=1.0,shadow=True):
    L=LOOK[who]; g=P(im,x,y,z); sh=L['shirt']; sk=L['skin']
    bob=math.sin(t*3.2+(0 if who=='hero' else 1.7))*3+talk*5
    if shadow: g.el(0,455,150,24,(70,40,50),0)
    for s in (-1,1):
        limb(g,[(s*42,300),(s*48,425)],(46,54,92),48)
        g.rr(s*48-44,418,s*48+44,456,19,(236,236,244)); g.rr(s*48-44,440,s*48+44,456,8,sh,3)
    g=P(im,x,y+bob*z,z)
    g.rr(-32,95,32,140,14,dk(sk),4)
    g.poly([(-96,135),(-55,116),(0,142),(55,116),(96,135),(112,312),(-112,312)],sh,5)
    g.poly([(48,140),(94,142),(108,305),(62,305)],dk(sh,.14),0)
    g.arc(-52,88,52,160,10,170,dk(sh),14)
    for s in (-1,1): g.line([(s*18,150),(s*22,205)],6,(250,250,250)); g.el(s*22,212,6,9,(250,250,250),2)
    g.rr(-62,238,62,292,18,dk(sh,.1),4)
    for s in (-1,1):
        a=arm
        if a=='up': pts=[(s*92,160),(s*168,152),(s*186,62)]
        elif a=='point' and s==1: pts=[(92,160),(158,206),(228,150)]
        elif a=='phone' and s==1: pts=[(92,160),(178,188),(172,96)]
        else: pts=[(s*92,160),(s*128,226),(s*124,296+math.sin(t*4+s)*5)]
        limb(g,pts,sh,42); hx,hy=pts[-1]
        hand(g,hx,hy+(18 if a=='down' or (s<0 and a!='up') else -12),sk,1)
        if a=='phone' and s==1:
            g.rr(132,-2,214,128,14,(30,30,44)); g.el(150,16,8,8,(90,100,140),2); g.el(172,16,8,8,(90,100,140),2)
    head(P(im,x,y+(bob*1.4)*z,z),L,mood,talk,t,nose)

def grad(c0,c1):
    s=Image.new('RGB',(1,64))
    for i in range(64): s.putpixel((0,i),mix(c0,c1,i/63))
    return s.resize((720*K,1280*K),Image.BILINEAR)
def glow(im,x,y,r,col,a=120):
    l=Image.new('L',(180,320),0); ImageDraw.Draw(l).ellipse(((x-r)/4,(y-r)/4,(x+r)/4,(y+r)/4),fill=a)
    l=l.filter(ImageFilter.GaussianBlur(r/9)).resize(im.size,Image.BILINEAR); im.paste(Image.new('RGB',im.size,col),(0,0),l)

@functools.lru_cache(maxsize=8)
def bg(kind):
    r=random.Random(5)
    if kind=='room':
        im=grad((74,64,140),(146,104,170)); g=P(im)
        for x in range(20,720,70):
            for y in range(40,900,90): g.el(x+(y//90%2)*35,y,5,5,(160,130,196),0)
        g.rr(50,360,280,640,14,(245,236,220),6); g.rr(68,378,262,622,6,(24,36,92),4)
        for i in range(30): g.el(r.randint(75,255),r.randint(385,600),2,2,(255,255,220),0)
        g.el(215,430,30,30,(255,240,180),0); g.el(228,420,26,26,(24,36,92),0)
        for x in range(72,260,22): g.rr(x,570-r.randint(0,60),x+20,622,0,(14,20,52),0)
        g.line([(165,378),(165,622)],8,(245,236,220)); g.line([(68,500),(262,500)],8,(245,236,220))
        for s,x in ((1,30),(-1,300)): g.poly([(x-22,340),(x+22,340),(x+s*34,520),(x+s*8,660),(x-22,660)],(222,82,110))
        g.line([(10,338),(325,338)],12,(90,60,60))
        g.rr(430,520,690,542,6,(150,96,66))
        x=445
        for c in ((230,80,80),(80,180,120),(240,200,70),(90,140,230),(190,100,200),(240,130,60)):
            h=r.randint(62,100); g.rr(x,520-h,x+24,520,4,c,3); g.line([(x+5,520-h+14),(x+19,520-h+14)],4,lt_(c,.6)); x+=27
        g.el(656,500,22,20,(90,170,220))
        g.rr(455,330,575,465,8,(250,200,80),6); g.poly([(470,445),(505,385),(530,420),(545,400),(562,445)],(90,120,200),3); g.el(545,360,14,14,(255,255,255),0)
        g.rr(0,900,720,1280,0,(172,110,76),0)
        for i,y in enumerate(range(900,1280,48)):
            g.line([(0,y),(720,y)],3,(130,78,56))
            for x in range((i%3)*90,720,270): g.line([(x,y),(x,y+48)],3,(130,78,56))
        g.rr(0,880,720,906,0,(236,224,210),4)
        g.rr(470,790,760,900,26,(226,84,96),5); g.rr(585,745,730,806,26,(250,250,250),4); g.rr(470,860,760,935,14,(120,74,60),5)
        g.el(360,1085,330,95,(92,170,180),5); g.el(360,1085,250,68,(240,224,190),0); g.el(360,1085,170,44,(92,170,180),0)
        g.rr(22,800,108,900,16,(230,130,70),5)
        for a in range(-70,75,28):
            x=65+math.sin(math.radians(a))*78; y=800-math.cos(math.radians(a))*105
            g.line([(65,802),(x,y)],6,(60,130,80)); g.el(x,y,22,36,(84,178,100),3)
        g.line([(360,0),(360,70)],7); g.poly([(315,70),(405,70),(432,122),(288,122)],(250,206,90))
        glow(im,360,150,220,(255,226,160),90)
    elif kind=='bath':
        im=grad((168,218,228),(120,180,206)); g=P(im)
        for y in range(0,940,80):
            for x in range(-40*(y//80%2),720,120): g.rr(x+4,y+4,x+116,y+76,10,(196,232,238),2,(130,180,200))
        g.rr(130,300,590,900,200,(196,140,70),8); g.rr(154,326,566,876,178,(206,238,250),5)
        g.poly([(200,520),(300,380),(330,390),(214,570)],(236,250,255),0); g.poly([(470,790),(530,690),(548,704),(494,800)],(236,250,255),0)
        g.rr(0,1040,720,1280,0,(150,104,86),5); g.rr(0,1010,720,1055,14,(244,244,250),5)
        for x in (180,540): g.rr(x-130,1085,x+130,1250,16,(172,122,100),4); g.el(x,1160,10,10,(240,200,90),3)
        g.rr(630,930,690,1012,12,(240,110,130),4); g.line([(648,930),(636,870)],9,(80,160,230)); g.line([(672,930),(690,875)],9,(100,200,120))
        g.rr(30,940,90,1012,16,(120,200,160),4); g.rr(48,912,72,942,6,(250,250,250),3)
        g.rr(622,420,704,640,20,(250,190,90),5); g.line([(610,420),(716,420)],10,(120,120,140))
        g.el(360,250,70,26,(255,240,190),4); glow(im,360,270,190,(255,240,200),100)
    elif kind=='lab':
        im=grad((26,96,108),(20,60,86)); g=P(im)
        g.rr(60,300,660,760,20,(150,96,66),6); g.rr(82,322,638,738,8,(238,244,238),4)
        g.rr(0,930,720,1280,0,(92,62,84),5)
        for x in (100,620):
            g.rr(x-55,800,x+55,930,8,(180,130,90),4)
            for i in range(3): g.rr(x-40+i*28,760,x-18+i*28,800,4,((230,80,90),(90,180,230),(240,200,80))[i],3)
    else:
        im=grad((52,36,96),(150,70,140)); g=P(im)
        for k in range(16):
            a=k*math.pi/8; g.d.polygon([g.p(360,660),g.p(360+1200*math.cos(a),660+1200*math.sin(a)),g.p(360+1200*math.cos(a+.19),660+1200*math.sin(a+.19))],fill=(108,58,128))
        glow(im,360,660,330,(255,190,210),110)
    return im
def vignette():
    l=Image.new('L',(180,320),0); ImageDraw.Draw(l).ellipse((-55,-40,235,360),fill=255)
    return l.filter(ImageFilter.GaussianBlur(28)).resize((1080,1920),Image.BILINEAR)
VIG=vignette()
def finish(im,cx,cy,z):
    w,h=im.width/z,im.height/z
    x=min(max(cx*K-w/2,0),im.width-w); y=min(max(cy*K-h/2,0),im.height-h)
    out=im.resize((1080,1920),Image.LANCZOS if z==1 else Image.BICUBIC,box=(x,y,x+w,y+h))
    return Image.composite(out,Image.blend(out,Image.new('RGB',out.size,(14,6,30)),.45),VIG)
def caption(out,chunks,lt,dur,accent=(255,224,48)):
    lens=[len(c) for c in chunks]; u=min(.999,lt/dur)*sum(lens); k=0
    while u>=lens[k]: u-=lens[k]; k+=1
    d=ImageDraw.Draw(out); words=chunks[k].split(); size=74+int(max(0,.14-min(lt,u/sum(lens)*dur))*90)
    rows=[[]]
    for w in words:
        if rows[-1] and d.textlength(' '.join(rows[-1]+[w]),font=F(size))>960: rows.append([])
        rows[-1].append(w)
    hi=min(len(words)-1,int(u/lens[k]*len(words))); n=0
    for r,row in enumerate(rows):
        x=540-d.textlength(' '.join(row),font=F(size))/2
        for w in row:
            d.text((x,250+r*(size+22)),w,font=F(size),anchor='lm',fill=accent if n==hi else (255,255,255),stroke_width=11,stroke_fill=INK)
            x+=d.textlength(w+' ',font=F(size)); n+=1
