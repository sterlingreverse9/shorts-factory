import math
from PIL import Image, ImageDraw
import fart
from rich import *
C=[['YAAR BUNTY,','SHEESHE MEIN TOH HERO LAGTA HOON...','PHIR PHOTO MEIN','YE KAUN AA JAATA HAI?'],
 ['ARRE BHAI, WAHI TOH TU HAI!','POORI DUNIYA ROZ','YAHI JHELTI HAI'],['KYA BAAT KAR RAHA HAI?','TOH SHEESHE WALA','HERO KAUN THA?'],
 ['SHEESHE MEIN CHEHRA','ULTA DIKHTA HAI','ROZ WAHI DEKHTE HO','TOH WAHI SAHI LAGTA HAI'],['UPAR SE, PHONE PAAS HO','TOH LENS NAAK KO','THODA BADA DIKHATA HAI'],
 ['ACHHA... MATLAB','PHONE THODA DOOR RAKHUN?'],['HAAN, DOOR SE LE','AUR ZOOM KAR LE','NAAK BHI AUKAAT MEIN RAHEGI'],['AB TUM BATAO...','SHEESHE WALA PASAND','YA CAMERA WALA?']]
def screen(im,x0,y0,x1,y1,nose,talk,t,flip,label,frame=(30,30,44),mood='ok'):
    g=P(im); g.rr(x0,y0,x1,y1,48,frame,6)
    w,h=x1-x0-36,y1-y0-36
    s=Image.new('RGB',(720*K,1280*K),(190,224,240))
    q=P(s,360,620,1); q.rr(-360,-620,360,660,0,(196,226,242),0)
    person(s,360,560,1.35,'hero',mood,talk,t,'down',nose,False)
    P(s,360,560,1.35).el(66,58,7,7,(92,48,34),0)
    crop=s.crop(((360-215)*K,(560-250)*K,(360+215)*K,int((560-250+430*h/w)*K))).resize((int(w*K),int(h*K)),Image.LANCZOS)
    if flip: crop=crop.transpose(Image.FLIP_LEFT_RIGHT)
    m=Image.new('L',crop.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,*crop.size),34*K,fill=255)
    im.paste(crop,(int((x0+18)*K),int((y0+18)*K)),m)
    g=P(im); g.rr((x0+x1)/2-120,y1-22,(x0+x1)/2+120,y1+38,28,(255,255,255),5); g.text((x0+x1)/2,y1+8,label,28,INK)
def scene(t,i,lt,talk,dur):
    u=lt/dur; cx,cy,z=360,640,1+.05*u
    if i==0:
        if u<.55:
            im=bg('bath').copy()
            screen(im,170,340,550,880,1.0,talk,t,False,'SHEESHA: HERO',(196,140,70))
            person(im,600,850,.95,'hero','laugh' if u>.3 and talk<.1 else 'ok',talk,t,'down')
        else:
            im=bg('room').copy(); screen(im,90,360,630,1060,1.75,talk,t,True,'CAMERA: ???',mood='shock'); z=1.12-.12*min(1,(u-.55)*8)+.04*u
    elif i in (1,2):
        im=bg('room').copy()
        a,b=(i==2),(i==1)
        person(im,190,720,1.0,'hero','confused' if a else 'sad',talk if a else 0,t,'up' if a else 'down')
        person(im,535,720,1.0,'bunty','laugh' if b else 'ok',talk if b else 0,t,'phone' if b else 'down')
        if a:
            g=P(im)
            for k,(x,y) in enumerate(((70,520),(330,480))): g.text(x,y+math.sin(t*5+k*2)*14,'?',110,(255,224,48),7)
        cx,cy,z=(390,760,1.06+.03*u) if b else (336,760,1.06+.03*u)
    elif i==3:
        im=bg('lab').copy()
        screen(im,110,360,340,640,1.0,0,t,False,'SHEESHA',(196,140,70)); screen(im,385,360,610,640,1.0,0,t,True,'CAMERA')
        g=P(im); s=math.sin(t*4)*8
        g.line([(250+s,710),(470-s,710)],10,(230,70,80))
        for x,dx in ((250+s,1),(470-s,-1)): g.poly([(x-dx*6,710),(x+dx*22,692),(x+dx*22,728)],(230,70,80),3)
        brain(im,360,900,talk,t)
    elif i==4:
        im=bg('lab').copy(); q=min(1,u*2)
        screen(im,190,350,530,700,1+.95*q,0,t,False,'PHONE BAHUT PAAS')
        g=P(im); g.el(560,420,54,54,None,14,(230,70,80)); g.line([(596,460),(650,520)],22,(230,70,80))
        brain(im,360,900,talk,t)
    elif i==5:
        im=bg('room').copy(); person(im,330,700,1.15,'hero','confused' if u<.5 else 'ok',talk,t,'phone'); cx,cy,z=390,720,1.2+.06*u
    elif i==6:
        im=bg('room').copy()
        screen(im,80,350,400,780,1.0,0,t,False,'DOOR + ZOOM',mood='laugh')
        person(im,520,760,.98,'bunty','laugh' if u>.55 and talk<.15 else 'ok',talk,t,'point')
        g=P(im)
        for k,(x,y) in enumerate(((70,330),(410,380),(400,760))):
            r=22+10*math.sin(t*7+k*2); g.poly([(x,y-r),(x+r*.3,y-r*.3),(x+r,y),(x+r*.3,y+r*.3),(x,y+r),(x-r*.3,y+r*.3),(x-r,y),(x-r*.3,y-r*.3)],(255,236,90),3)
    else:
        im=bg('studio').copy()
        screen(im,30,390,345,760,1.0,0,t,False,'SHEESHA',(196,140,70)); screen(im,375,390,690,760,1.0,0,t,True,'CAMERA')
        g=P(im); g.el(360,575,46,46,(230,45,60),6); g.text(360,575,'VS',38,(255,255,255),3)
        person(im,200,930,.66,'hero','confused',0,t,'down'); person(im,520,930,.66,'bunty','ok',talk,t,'up'); z=1
    out=finish(im,cx,cy,z+max(0,.16-lt)*.5)
    caption(out,C[i],lt,dur)
    if i==0 and t<1.9:
        d=ImageDraw.Draw(out); d.rounded_rectangle((90,1600,990,1730),34,fill=(232,36,56),outline=INK,width=9)
        d.text((540,1665),'CAMERA MEIN AJEEB KYUN?',font=F(54),anchor='mm',fill='white')
    return out
def brain(im,x,y,talk,t):
    g=P(im,x,y+math.sin(t*3)*6,.95); pk=(244,138,170)
    for s in (-1,1): limb(g,[(s*45,100),(s*58,215)],(60,40,70),22); g.el(s*66,222,34,16,(30,30,44))
    for s in (-1,1): limb(g,[(s*120,30),(s*180,60),(s*198,-10 if s>0 else 90)],pk,24); hand(g,s*198,-6 if s>0 else 96,pk,.8)
    for dx,dy,r in ((-82,0,80),(82,0,80),(-48,-62,76),(48,-62,76),(0,30,112)): g.el(dx,dy,r,r,pk,5)
    g.el(0,-12,122,92,pk,0)
    for k in (-1,0,1): g.arc(k*76-38,-112,k*76+38,-48,20,200,(196,76,122),8); g.arc(k*88-30,40,k*88+30,92,190,340,(196,76,122),6)
    g.el(-60,-70,26,16,lt_(pk,.45),0)
    for s in (-1,1):
        g.el(s*44,-8,28,30,(255,255,255),4); g.el(s*42,-4,11,13,INK,0); g.el(s*46,-10,4,4,(255,255,255),0)
        g.el(s*44,-8,38,38,None,8,(52,40,70))
    g.line([(-8,-10),(8,-10)],8,(52,40,70))
    g.el(0,62,26+talk*16,7+talk*34,(108,24,44),4)
    g.poly([(-14,104),(14,104),(22,160),(0,184),(-22,160)],(60,110,220),4)
fart.scene=scene
if __name__=='__main__': fart.main()
