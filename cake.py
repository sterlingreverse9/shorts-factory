import math, random, subprocess, wave, array
from PIL import Image, ImageDraw, ImageFont
W,H,FPS,R=720,1280,30,44100
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
F={s:ImageFont.truetype(FONT,s) for s in (24,30,34,40,54,96)}
INTRO,DUR=2.6,3.3
S=[(0,'One whole cake','cake',(150,90,120)),(7,'Sponge and cream layers','cake',(135,85,125)),(17,'Crumbs full of air bubbles','sponge',(150,110,60)),
 (28,'Walls of starch and gluten','crumb',(125,100,60)),(40,'One starch granule','starch',(70,105,100)),(55,'Growth rings inside it','rings',(55,95,120)),
 (70,'Stacked starch crystals','crystal',(45,75,125)),(78,'Twisted sugar chains','helix',(35,55,110)),(83,'One sugar unit','sugar',(25,40,90)),
 (91,'ONE CARBON ATOM','atom',(12,30,75)),(112,'Almost all empty space','empty',(15,20,55)),(136,'The nucleus','nucleus',(45,18,50)),
 (150,'Quarks and gluons','quark',(55,15,55)),(210,'Too small to measure','dot',(20,12,45)),(290,"Nobody knows what's here",'dot',(8,8,25)),(340,'The Planck length','foam',(4,4,12))]
def size(n):
    m=0.2/2**(n/3)
    for u,s in ((1e-2,'cm'),(1e-3,'mm'),(1e-6,'\u00b5m'),(1e-9,'nm'),(1e-12,'pm'),(1e-15,'fm')):
        if m>=u: return '%.3g %s'%(m/u,s)
    e=math.floor(math.log10(m)); sup=str(e).translate(str.maketrans('-0123456789','\u207b\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079'))
    return '%.2f \u00d7 10%s m'%(m/10**e,sup)
def mix(a,b,u): return tuple(int(x+(y-x)*u) for x,y in zip(a,b))
def P(x,y,z,dx=0,dy=0): return (360+(x-y)*260+dx, 760+(x+y)*150-z*300+dy)
def face(a,b,c):
    return lambda u,v:(a[0]+(b[0]-a[0])*u+(c[0]-a[0])*v, a[1]+(b[1]-a[1])*u+(c[1]-a[1])*v)
def disc(d,f,u,v,r,col,sx=1,out=None):
    d.polygon([f(u+r*sx*math.cos(i/14*6.283),v+r*math.sin(i/14*6.283)) for i in range(14)],fill=col,outline=out)
def texture(d,f,look,top,shade):
    rnd=random.Random(7 if top else 11)
    c=lambda col:tuple(int(v*shade) for v in col)
    if look=='cake':
        if top:
            for i in range(60): u,v=rnd.random(),rnd.random(); d.line([f(u,v),f(u+.03,v+.015)],fill=rnd.choice([(255,220,60),(80,190,255),(120,230,120)]),width=7)
        else:
            d.polygon([f(0,0),f(1,0),f(1,.14),f(0,.14)],fill=c((255,135,170)))
            for i in range(7): disc(d,f,.07+i*.145,.14,.05,c((255,135,170)))
            for v in (.42,.71): d.polygon([f(0,v),f(1,v),f(1,v+.08),f(0,v+.08)],fill=c((255,246,225)))
            for i in range(90): disc(d,f,rnd.random(),.2+rnd.random()*.77,.009,c((205,145,70)))
    elif look=='sponge':
        for i in range(70): disc(d,f,rnd.uniform(.05,.95),rnd.uniform(.05,.95),rnd.uniform(.012,.055),c((190,130,55)))
    elif look=='crumb':
        for i in range(6):
            for j in range(6): disc(d,f,(i+.5+rnd.uniform(-.2,.2))/6,(j+.5+rnd.uniform(-.2,.2))/6,.075,c((250,225,165)),1,c((150,105,50)))
    elif look=='starch':
        for r,col in ((.42,(245,240,225)),(.33,(235,228,210)),(.07,(200,190,170))): disc(d,f,.5,.5,r,c(col),1,c((150,140,125)))
    elif look=='rings':
        for i in range(9): disc(d,f,.5,.5,.48-i*.05,c((240,236,220) if i%2 else (170,190,200)))
    elif look=='crystal':
        for j in range(9):
            for i in range(14): disc(d,f,.05+i*.07,.08+j*.105,.03,c((190,225,255) if j%3 else (120,170,235)))
def box(d,x0,x1,y0,y1,base,look,dx=0,dy=0):
    a,b,c_,e=P(x0,y0,.5,dx,dy),P(x1,y0,.5,dx,dy),P(x1,y1,.5,dx,dy),P(x0,y1,.5,dx,dy)
    g,h,i=P(x0,y1,-.35,dx,dy),P(x1,y1,-.35,dx,dy),P(x1,y0,-.35,dx,dy)
    top=(255,140,175) if look=='cake' else mix(base,(255,255,255),.18)
    for pts,col,fc,sh,isT in (([a,b,c_,e],top,face(a,b,e),1,True),([e,c_,h,g],base,face(e,c_,g),.88,False),([c_,b,i,h],mix(base,(0,0,0),.22),face(c_,b,h),.72,False)):
        d.polygon(pts,fill=col); texture(d,fc,look,isT,sh); d.line(pts+[pts[0]],fill=(60,30,25),width=3)
BASE={'cake':(235,180,90),'sponge':(240,190,100),'crumb':(225,190,130),'starch':(215,200,170),'rings':(150,165,175),'crystal':(60,100,165)}
def ball(d,x,y,r,col):
    d.ellipse((x-r,y-r,x+r,y+r),fill=mix(col,(0,0,0),.3)); d.ellipse((x-r*.85,y-r*.9,x+r*.6,y+r*.55),fill=col)
    d.ellipse((x-r*.45,y-r*.55,x-r*.1,y-r*.2),fill=mix(col,(255,255,255),.7))
def wire(d,col):
    v=[P(x,y,z) for x in (-.5,.5) for y in (-.5,.5) for z in (-.35,.5)]
    for i in range(8):
        for j in (1,2,4):
            if not i&j: d.line([v[i],v[i|j]],fill=col,width=4)
def micro(d,look,t):
    cy=720; rnd=random.Random(3)
    wire(d,(170,195,235))
    if look=='helix':
        for k,ph in enumerate((0,math.pi)):
            for i in range(26):
                a=i*.48+t*1.6+ph; ball(d,360+math.cos(a)*105+k*8,cy-190+i*15,15+5*math.sin(a),(235,90,90) if i%2 else (200,205,215))
    elif look=='sugar':
        pts=[(360+125*math.cos(i*1.047+t*.5),cy+75*math.sin(i*1.047+t*.5)) for i in range(6)]
        d.line(pts+[pts[0]],fill=(210,215,230),width=12)
        for i,(x,y) in enumerate(pts):
            d.line([(x,y),(x+(x-360)*.6,y+(y-cy)*.6)],fill=(210,215,230),width=8)
            ball(d,x+(x-360)*.6,y+(y-cy)*.6,24,(230,70,70)); ball(d,x,y,34,(225,60,60) if i==0 else (95,100,115))
    elif look=='atom':
        for i in range(900):
            r=abs(rnd.gauss(0,75)); a=rnd.random()*6.283+t*(60/(r+40)); x,y=360+r*math.cos(a),cy+r*math.sin(a)*.95
            d.ellipse((x-2,y-2,x+2,y+2),fill=(140,215,255))
        ball(d,360,cy,9,(255,200,80))
    elif look=='empty': ball(d,360,cy,6,(255,190,90))
    elif look=='nucleus':
        for i in range(12):
            a=i*2.4+t*.7; r=18*math.sqrt(i)*1.4; ball(d,360+r*math.cos(a),cy+r*math.sin(a),42,(235,85,75) if i%2 else (80,130,230))
    elif look=='quark':
        pts=[(360+110*math.cos(t*1.8+k*2.094),cy+90*math.sin(t*1.8+k*2.094)) for k in range(3)]
        for k in range(3):
            (ax,ay),(bx,by)=pts[k],pts[(k+1)%3]
            d.line([(ax+(bx-ax)*i/30+9*math.sin(i*2),ay+(by-ay)*i/30+9*math.cos(i*2)) for i in range(31)],fill=(255,220,120),width=5)
        for (x,y),col in zip(pts,((235,70,70),(70,200,100),(80,120,240))): ball(d,x,y,38,col)
    elif look=='dot': ball(d,360,cy,10+3*math.sin(t*6),(255,120,160))
    elif look=='foam':
        for i in range(150):
            x=360+rnd.uniform(-190,190); y=cy+rnd.uniform(-150,150); r=(10+rnd.random()*22)*(1+.35*math.sin(t*5+i))
            d.ellipse((x-r,y-r,x+r,y+r),outline=rnd.choice([(255,120,120),(255,200,80),(120,200,255),(190,130,255)]),width=3)
def knife(d,z,axis):
    p=(lambda s,h:P(0,s,h)) if axis==0 else (lambda s,h:P(s,0,h))
    d.polygon([p(-.75,z+.2),p(.62,z+.2),p(.8,z+.06),p(.65,z),p(-.75,z)],fill=(208,214,224),outline=(90,95,110))
    d.line([p(-.75,z+.035),p(.66,z+.035)],fill=(250,252,255),width=5)
    d.line([p(-.75,z+.1),p(-1.15,z+.1)],fill=(45,30,28),width=38)
def txt(d,y,s,size_,col):
    f=F[size_]; d.text((360,y),s,font=f,anchor='mm',fill=col,stroke_width=4,stroke_fill=(10,8,20))
def chop(u):
    if u<.4: return 1.25-1.6*(u/.4)**2, 0.0, 0.0
    if u<.75: q=(u-.4)/.35; return -.35+1.6*q*q, 1-(1-q)**2, 0.0
    q=(u-.75)/.25; return 9, 1.0, q*q*(3-2*q)
def frame(t):
    i=0 if t<INTRO else min(len(S)-1,1+int((t-INTRO)/DUR))
    lt=t if i==0 else t-INTRO-(i-1)*DUR
    n0,label,look,bg=S[i]; prev=S[i-1][0] if i else 0
    n=0 if i==0 else int(prev+(n0-prev)*min(1,lt/(DUR*.6)))
    col=Image.new('RGB',(1,32))
    for y in range(32): col.putpixel((0,y),mix(mix(bg,(0,0,0),.55),mix(bg,(255,255,255),.12),math.sin(y/31*2.6)))
    im=col.resize((W,H),Image.BILINEAR); d=ImageDraw.Draw(im)
    d.ellipse((140,930,580,1060),fill=mix(bg,(0,0,0),.45))
    cl=1.1; u=(lt%cl)/cl; axis=int(t/cl)%2; z,sep,grow=chop(u)
    cutting=lt<DUR-.25 and look!='foam'
    if not cutting: z,sep,grow=9,0,0
    if look in BASE:
        base=BASE[look]
        if sep==0: box(d,-.5,.5,-.5,.5,base,look)
        else:
            k=.5*grow
            if axis==0:
                box(d,-.5,k,-.5,.5,base,look)
                if grow<.5: box(d,0,.5,-.5,.5,base,look,int(sep*560+grow*900),int(sep*200))
            else:
                if grow<.5: box(d,-.5,.5,-.5,0,base,look,int(sep*560+grow*900),int(-sep*200))
                box(d,-.5,.5,-k,.5,base,look)
        if i<=1 and sep==0:
            x,y=P(.05,.05,.5); ball(d,x,y-34,40,(220,25,55)); d.arc((x-5,y-130,x+60,y-50),180,260,fill=(70,140,60),width=8)
    else: micro(d,look,t)
    if z<2: knife(d,z,axis)
    if i==0:
        txt(d,200,'CUT A CAKE IN HALF',54,(255,255,255)); txt(d,270,'again and again...',34,(255,255,255))
        txt(d,360,'Which cut leaves ONE ATOM?',40,(255,214,70))
    else:
        gold=(255,214,70) if look in ('atom','foam') else (255,255,255)
        txt(d,160,str(n),96,gold); txt(d,232,'C U T S',24,(225,225,235)); txt(d,292,label,40 if len(label)<26 else 34,(255,255,255))
        txt(d,352,size(n),54,(255,214,70) if look in ('atom','foam') else (255,160,190))
        if look=='foam': txt(d,410,'Known physics stops here',30,(230,230,240)); txt(d,1100,'Did you guess 91?',40,(255,214,70))
    return im
def total(): return INTRO+DUR*(len(S)-1)+1.2
def audio():
    a=[0.0]*int(total()*R); rnd=random.Random(5)
    def add(t,length,fn,vol):
        s=int(t*R)
        for i in range(int(length*R)):
            if 0<=s+i<len(a): a[s+i]+=fn(i/R)*vol
    def noise(k):
        y=[0.0]
        def f():
            y[0]+=k*(rnd.uniform(-1,1)-y[0]); return y[0]
        return f
    starts=[0]+[INTRO+DUR*j for j in range(len(S)-1)]
    for j,s in enumerate(starts):
        span=INTRO if j==0 else DUR
        if j: n=noise(.04); add(s-.25,.5,lambda x:n()*math.sin(math.pi*x/.5)**2,.9)
        for c in range(3):
            hit=s+c*1.1+.34
            if hit>s+span-.25 or S[j][2]=='foam': break
            sw=noise(.25); add(hit-.16,.16,lambda x:sw()*(x/.16)**2,.18)
            cr=noise(.5); add(hit,.14,lambda x:cr()*math.exp(-x*38)*min(1,x*900),.55)
            add(hit,.22,lambda x:math.sin(2*math.pi*(95*x-90*x*x))*math.exp(-x*20)*min(1,x*400),.55)
    s=starts[-1]
    for hz,v in ((55,.2),(110.4,.1),(164.8,.07)): add(s,DUR+1.2,lambda x,h=hz:math.sin(2*math.pi*h*x)*min(1,x*1.5)*min(1,(DUR+1.2-x)*2),v)
    w=wave.open('sfx.wav','w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R)
    w.writeframes(array.array('h',[int(max(-1,min(1,v))*31000) for v in a]).tobytes()); w.close()
def main():
    audio(); N=int(total()*FPS)
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','sfx.wav',
      '-vf','scale=1080:1920:flags=lanczos','-af','loudnorm=I=-16:TP=-1.5','-c:v','libx264','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-ar','48000','-b:a','192k','-shortest','short.mp4'],stdin=subprocess.PIPE)
    for f in range(N): p.stdin.write(frame(f/FPS).tobytes())
    p.stdin.close(); p.wait()
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','short.mp4','-vf',f'fps=16/{total()},scale=270:480,tile=4x4','-frames:v','1','sheet.jpg'],check=True)
if __name__=='__main__': main()
