import math
from PIL import Image, ImageDraw, ImageFont
import fart
from fart import W,H,FONT,INK,el,line,friend

fart.cloud=lambda *a,**k:None
fart.L=[('h','mirror',['YAAR, SHEESHE MEIN','TOH THEEK LAGTA HOON...','PAR PHOTO MEIN','YE KAUN AA JAATA HAI?']),
 ('d','caught',['DUNIYA KO TU ROZ','WAISA HI DIKHTA HAI','BAS TUJHE AADAT NAHI']),
 ('g','flip',['SHEESHE MEIN CHEHRA','ULTA DIKHTA HAI','ROZ WAHI DEKHTE HO','TOH WAHI SAHI LAGTA HAI']),
 ('g','lens',['UPAR SE, PHONE PAAS HO','TOH LENS NAAK KO','THODA BADA DIKHATA HAI']),
 ('h','hero',['ACHHA... MATLAB','PHONE THODA DOOR RAKHUN?']),
 ('d','far',['HAAN, DOOR SE LO','AUR ZOOM KAR LO','NAAK AUKAAT MEIN RAHEGI']),
 ('h','end',['TUMHE KAUN SA','CHEHRA PASAND HAI?']),('h','both',['SHEESHE WALA','YA CAMERA WALA?'])]
for k in ('mirror','flip','lens','far','both'): fart.BG[k]=((35,45,95),(42,53,108))
base=fart.scene
def F(s): return ImageFont.truetype(FONT,s)
def face(talk,nose=1.0,flip=False,shock=False):
    im=Image.new('RGBA',(400,440),(0,0,0,0)); d=ImageDraw.Draw(im)
    el(d,200,240,150,160,(235,170,120))
    d.chord((45,70,355,270),180,360,fill=INK); d.polygon([(70,160),(190,90),(250,175)],fill=INK)
    for s in (-1,1):
        x=200+s*60; el(d,x,220,38,46 if shock else 36,'white',5); el(d,x,224,13,13,INK,0)
        line(d,[(x-38,165-s*(14 if shock else 0)),(x+38,165+s*(14 if shock else 0))],12)
    el(d,200,268,22*nose,30*nose,(225,150,100))
    el(d,200,345,40,8+talk*30,(110,25,35))
    el(d,285,300,9,9,(90,50,30),0)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
def cap(d,chunks,lt,dur):
    k=min(len(chunks)-1,int(min(.999,lt/dur)*len(chunks))); s=chunks[k]; size=56
    while d.textlength(s,font=F(size))>660: size-=2
    d.text((360,210),s,font=F(size),anchor='mm',fill=(255,228,40),stroke_width=9,stroke_fill=INK)
def put(im,f,cx,cy,w):
    g=f.resize((int(w),int(w*1.1)),Image.BILINEAR); im.paste(g,(int(cx-w/2),int(cy-w*.55)),g)
def frame_(d,x0,y0,x1,y1,label,phone=False):
    d.rounded_rectangle((x0,y0,x1,y1),50,fill=(20,20,28) if phone else (190,140,70),outline=INK,width=8)
    d.rounded_rectangle((x0+24,y0+24,x1-24,y1-24),32,fill=(235,240,245) if phone else (175,215,235))
    d.text(((x0+x1)/2,y1+45),label,font=F(36),anchor='mm',fill='white',stroke_width=6,stroke_fill=INK)
def scene(t,i,lt,talk,dur):
    shot=fart.L[i][1]; chunks=fart.L[i][2]
    if shot not in ('mirror','flip','lens','far','both'):
        return base(t,i,lt,talk,dur)
    im=Image.new('RGB',(W,H),(35,45,95)); d=ImageDraw.Draw(im)
    for x in range(0,W,120): d.rectangle((x,0,x+55,H),fill=(42,53,108))
    bob=math.sin(t*4)*6
    if shot=='mirror':
        if lt<dur*.55: frame_(d,110,360,610,990,'SHEESHA'); put(im,face(talk),360,680+bob,400)
        else: frame_(d,110,360,610,990,'CAMERA',True); put(im,face(talk,1.7,True,True),360,680+bob,420)
    elif shot in ('flip','both'):
        frame_(d,25,420,345,900,'SHEESHA'); frame_(d,375,420,695,900,'CAMERA',True)
        put(im,face(0),185,660+bob,270); put(im,face(0,1,True),535,660-bob,270)
        d=ImageDraw.Draw(im)
        if shot=='flip': d.text((360,1050),'TIL DEKHO: SIDE BADAL GAYA!',font=F(30),anchor='mm',fill=(255,228,40),stroke_width=6,stroke_fill=INK)
    else:
        u=min(1,lt/(dur*.8))
        nose=1+.9*min(1,u*2) if shot=='lens' else 1.0
        frame_(d,110,360,610,990,'PHONE PAAS' if shot=='lens' else 'PHONE DOOR + ZOOM',True)
        put(im,face(talk if shot=='far' else 0,nose),360,680+bob,400)
    d=ImageDraw.Draw(im)
    cap(d,chunks,lt,dur)
    if i==0 and t<1.8:
        d.rounded_rectangle((50,270,670,345),22,fill=(230,35,45),outline=INK,width=7)
        d.text((360,308),'CAMERA MEIN AJEEB KYUN?',font=F(36),anchor='mm',fill='white')
    return im
fart.scene=scene
if __name__=='__main__': fart.main()
