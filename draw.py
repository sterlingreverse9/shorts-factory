import math, os, subprocess, wave, array
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=720,1280,24
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
INK=(25,20,35)
# (hindi word count, caption, speaker, shot)
SEG=[(4,'DO DOST, EK MACHHAR...','n','wide'),(4,'AUR KAATEGA SIRF TU!','n','a'),(3,'HMM, MENU DIKHAO','m','mos'),
 (5,'YE ZYADA SAANS CHHOD RAHA HAI','m','a'),(2,'CO2, MAST!','m','mos'),(11,'SAANS + GARMI + SKIN KI SMELL = TARGET','n','a'),
 (4,'TOH MAIN NAHA LOON?','a','a'),(9,'NAHA LE, SKIN KI KHUSHBOO TOH RAHEGI','m','mos'),(2,'VIP CUSTOMER!','m','vip'),
 (6,'KAATTI SIRF FEMALE HAI','n','mom'),(4,'BACHCHON KE LIYE, BETA','m','mom'),(10,'AB BATA, KAATEGA KISKO?','n','wide')]

def el(d,x,y,rx,ry,fill,w=6): d.ellipse((x-rx,y-ry,x+rx,y+ry),fill=fill,outline=INK if w else None,width=w)
def line(d,p,w,fill=INK): d.line(p,fill=fill,width=w,joint='curve')

def friend(d,x,y,shirt,talk,scared,blink,crown):
    line(d,[(x-35,y+200),(x-40,y+300)],30); line(d,[(x+35,y+200),(x+40,y+300)],30)
    up=-70 if scared else 90
    for s in (-1,1): line(d,[(x+s*70,y+70),(x+s*135,y+70+up)],28,(222,150,105))
    d.rounded_rectangle((x-90,y+25,x+90,y+220),60,fill=shirt,outline=INK,width=6)
    el(d,x,y-75,120,115,(235,170,120))
    d.chord((x-124,y-198,x+124,y-55),180,360,fill=INK)
    for s in (-1,1):
        ex=x+s*45
        if blink: line(d,[(ex-28,y-80),(ex+28,y-80)],7)
        else:
            el(d,ex,y-80,32,38 if scared else 30,'white',5); el(d,ex+(0 if scared else s*-6),y-77,9 if scared else 14,9 if scared else 14,INK,0)
        tilt=s*-14 if scared else 0
        line(d,[(ex-30,y-128+tilt),(ex+30,y-128-tilt)],11)
    el(d,x,y-25,32 if talk else 30,6+talk*38,(110,25,35))
    if scared:
        for s in (-1,1): el(d,x+s*130,y-90,10,18,(120,200,255),3)
    if crown is not None:
        t=y-190-crown
        d.polygon([(x-75,t),(x-75,t-90),(x-37,t-40),(x,t-105),(x+37,t-40),(x+75,t-90),(x+75,t)],fill=(255,200,30),outline=INK,width=6)

def mosquito(d,x,y,s,t,talk,female=False):
    flap=1 if int(t*24)%2 else .35
    for k in (-1,1): el(d,x+k*55*s,y-75*s,42*s,80*s*flap,(200,235,255),4)
    for k in range(3): line(d,[(x+(k-1)*30*s,y+35*s),(x+(k-1)*65*s,y+90*s),(x+(k-1)*75*s,y+135*s)],max(3,int(7*s)))
    el(d,x+90*s,y+25*s,90*s,45*s,(85,70,95))
    for k in range(3): line(d,[(x+(60+k*35)*s,y-10*s),(x+(55+k*35)*s,y+62*s)],max(3,int(8*s)),(235,235,240))
    el(d,x-30*s,y,75*s,72*s,(105,85,115))
    line(d,[(x-65*s,y+45*s),(x-135*s,y+125*s)],max(3,int(12*s)),(210,40,50))
    for k in (-1,1):
        ex=x-30*s+k*33*s
        el(d,ex,y-18*s,30*s,34*s,'white',4); el(d,ex-8*s,y-14*s,13*s,15*s,(190,25,35),0)
        line(d,[(ex-26*s,y-62*s-k*12*s),(ex+26*s,y-62*s+k*12*s)],max(3,int(9*s)))
    el(d,x-30*s,y+38*s,24*s,(6+talk*24)*s,(90,15,30),3)
    if female:
        bx,by=x-30*s,y-82*s
        for k in (-1,1): d.polygon([(bx,by),(bx+k*55*s,by-30*s),(bx+k*55*s,by+30*s)],fill=(255,60,140),outline=INK)
        el(d,bx,by,14*s,14*s,(255,60,140),4)

def caption(d,text,lt):
    f=ImageFont.truetype(FONT,int(62+max(0,.15-lt)*90))
    lines,cur=[],''
    for w in text.split():
        t=(cur+' '+w).strip()
        if d.textlength(t,font=f)>640 and cur: lines.append(cur); cur=w
        else: cur=t
    lines.append(cur)
    for i,l in enumerate(lines): d.text((360,120+i*82),l,font=f,anchor='ma',fill=(255,228,40),stroke_width=8,stroke_fill=INK)

def frame(t,k,lt,talk):
    _,text,who,shot=SEG[k]
    im=Image.new('RGB',(W,H),(40,120,135)); d=ImageDraw.Draw(im)
    for x in range(0,W,120): d.rectangle((x,0,x+55,920),fill=(46,130,145))
    d.rectangle((50,400,250,640),fill=(20,28,70),outline=INK,width=10); el(d,185,465,32,32,(255,240,170),0)
    d.rectangle((0,920,W,H),fill=(150,85,45)); line(d,[(0,920),(W,920)],8)
    d.rounded_rectangle((30,800,690,960),40,fill=(190,50,55),outline=INK,width=6)
    scared=k in (1,3,5,8,11)
    shake=math.sin(t*38)*5 if scared else 0
    bob=math.sin(t*5)*6; blink=(t%3)<.12
    crown=max(0,.5-lt)*500 if shot=='vip' else None
    friend(d,200+shake,800+bob,(40,100,210),talk if who=='a' else 0,scared,blink,crown)
    friend(d,520,800-bob,(245,165,30),0,False,blink,None)
    mx,my,ms=360+math.sin(t*3)*170,590+math.sin(t*7)*30,.9
    if shot=='a': mx,my=390+math.sin(t*4)*40,520+math.sin(t*8)*20
    if shot in ('mos','vip'): mx,my,ms=470+math.sin(t*3)*15,520+math.sin(t*6)*15,1.35
    if k==1: u=min(1,lt*1.4); mx,my=560-240*u,470+180*u
    if k in (3,4,5):
        for i in range(8):
            u=(t*.8+i/8)%1
            el(d,230+u*170,765-u*190+math.sin(i*3)*25,10+u*24,10+u*24,(120,255,130),4)
    if shot=='mom':
        mosquito(d,360,540+math.sin(t*6)*14,1.4,t,talk,True)
        if k==10:
            for i in range(3): mosquito(d,160+i*200+math.sin(t*4+i)*30,810+math.sin(t*5+i*2)*30,.38,t+i*.04,0)
    else: mosquito(d,mx,my,ms,t,talk if who=='m' else 0)
    if shot!='wide':
        cx,cy={'a':(250,690),'mos':(430,580),'vip':(280,620),'mom':(360,620)}[shot]
        z=(1.28 if shot in('a','vip') else 1.12)+min(lt,3)*.025+max(0,.2-lt)*.8
        cw,ch=W/z,H/z
        l=min(max(cx-cw/2,0),W-cw); tp=min(max(cy-ch/2,0),H-ch)
        im=im.resize((W,H),Image.BILINEAR,box=(l,tp,l+cw,tp+ch)); d=ImageDraw.Draw(im)
    caption(d,text,lt)
    return im

def main():
    from faster_whisper import WhisperModel
    subprocess.run(['ffmpeg','-y','-i','voice.mp3','-ac','1','-ar','12000','voice.wav'],check=True)
    w=wave.open('voice.wav'); sm=array.array('h',w.readframes(w.getnframes()))
    N=int(len(sm)/12000*FPS)+8; step=500
    amp=[sum(map(abs,sm[i*step:(i+1)*step]))/step for i in range(N)]; peak=max(amp) or 1
    words=[x for s in WhisperModel('small',compute_type='int8').transcribe('voice.wav',language='hi',word_timestamps=True)[0] for x in s.words]
    total=sum(s[0] for s in SEG); starts=[]; c=0
    for s in SEG:
        starts.append(words[min(len(words)-1,round(c/total*len(words)))].start if c else 0.0); c+=s[0]
    p=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','voice.mp3',
        '-vf','scale=1080:1920:flags=lanczos','-af','apad','-c:v','libx264','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','short.mp4'],stdin=subprocess.PIPE)
    for f in range(N):
        t=f/FPS; k=max(i for i,s in enumerate(starts) if s<=t)
        p.stdin.write(frame(t,k,t-starts[k],amp[f]/peak if f%2==0 or amp[f]>peak*.15 else 0).tobytes())
    p.stdin.close(); p.wait()
    subprocess.run(['ffmpeg','-y','-i','short.mp4','-vf','fps=1/2.5,scale=216:384,tile=4x3','-frames:v','1','sheet.jpg'],check=True)

if __name__=='__main__': main()
