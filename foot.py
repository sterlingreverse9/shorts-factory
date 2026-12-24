import math, subprocess, wave, array
from PIL import Image, ImageDraw, ImageFont
W,H,FPS,R=720,1280,24,24000
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
INK=(25,20,35); SKIN=(235,170,120); Y=(255,228,40)
CAP=[['LIFT YOUR RIGHT FOOT','SPIN IT CLOCKWISE',"DON'T STOP!"],['NOW DRAW A 6','IN THE AIR','WITH YOUR RIGHT HAND'],
     ['YOUR FOOT JUST','CHANGED DIRECTION,',"DIDN'T IT? 0_0"],['YOUR BRAIN HATES THAT!','THINK YOU CAN BEAT IT?','TRY AGAIN...']]
BG=[(40,70,160),(120,50,150),(200,45,55),(20,120,110)]
def F(s): return ImageFont.truetype(FONT,s)
def text(d,y,s,size,fill=Y):
    while d.textlength(s,font=F(size))>670: size-=3
    d.text((360,y),s,font=F(size),anchor='mm',fill=fill,stroke_width=8,stroke_fill=INK)
def el(d,x,y,rx,ry,fill,w=7): d.ellipse((x-rx,y-ry,x+rx,y+ry),fill=fill,outline=INK,width=w)
def foot(d,x,y):
    d.line([(x-150,y-260),(x-40,y-30)],fill=INK,width=114); d.line([(x-150,y-260),(x-40,y-30)],fill=(50,90,200),width=96)
    d.rounded_rectangle((x-95,y-55,x+125,y+55),55,fill=(230,40,50),outline=INK,width=8)
    d.rounded_rectangle((x-95,y+30,x+125,y+62),14,fill='white',outline=INK,width=6)
    for i in range(3): d.line([(x-15+i*30,y-50),(x+5+i*30,y-15)],fill='white',width=9)
def arrow(d,cx,cy,r,a,cw,col):
    s=1 if cw else -1
    pts=[(cx+r*math.cos(a+s*i*.1),cy+r*math.sin(a+s*i*.1)) for i in range(46)]
    d.line(pts,fill=INK,width=30,joint='curve'); d.line(pts,fill=col,width=18,joint='curve')
    x,y=pts[-1]; t=a+s*4.5+s*math.pi/2
    tri=[(x+55*math.cos(t),y+55*math.sin(t)),(x+38*math.cos(t+2.2),y+38*math.sin(t+2.2)),(x+38*math.cos(t-2.2),y+38*math.sin(t-2.2))]
    d.polygon(tri,fill=col,outline=INK,width=6)
def six():
    p=[(70-145*math.sin(u*1.57),-170+240*u) for u in [i/30 for i in range(31)]]
    p+=[(0+75*math.cos(math.pi-i/40*6.28),70-75*math.sin(math.pi-i/40*6.28)) for i in range(41)]
    return p
def hand(d,x,y):
    for i in range(4): d.rounded_rectangle((x-48+i*26,y-(95 if i==0 else 40),x-22+i*26,y+20),13,fill=SKIN,outline=INK,width=6)
    el(d,x+4,y+40,58,52,SKIN)
def face(d,x,y,mood,talk,t):
    el(d,x,y,105,100,SKIN); d.chord((x-110,y-108,x+110,y+15),180,360,fill=INK)
    for s in (-1,1):
        el(d,x+s*40,y-5,28,32 if mood=='shock' else 26,'white',5)
        ox=0 if mood=='shock' else math.sin(t*5)*9
        el(d,x+s*40+ox,y-3,9,9,INK,1)
    el(d,x,y+48,22+talk*14+(12 if mood=='shock' else 0),7+talk*30+(14 if mood=='shock' else 0),(110,25,35),5)
def scene(t,i,lt,talk,dur):
    im=Image.new('RGB',(W,H),BG[i]); d=ImageDraw.Draw(im)
    for k in range(14):
        a=k*math.pi/7+t*.15
        d.polygon([(360,720),(360+1200*math.cos(a),720+1200*math.sin(a)),(360+1200*math.cos(a+.2),720+1200*math.sin(a+.2))],fill=tuple(min(255,c+13) for c in BG[i]))
    wob=t*6
    if i==0:
        x,y=360+55*math.cos(wob),700+55*math.sin(wob); foot(d,x,y); arrow(d,360,700,200,wob,True,Y); mood='calm'
    elif i==1:
        x,y=230+35*math.cos(wob),760+35*math.sin(wob); foot(d,x,y); arrow(d,230,760,160,wob,True,Y)
        p=[(510+a*.95,610+b*.95) for a,b in six()]; n=max(2,int(len(p)*min(1,((lt/max(dur,.1))*1.6)%1.25)))
        d.line(p,fill=(95,35,120),width=22,joint='curve')
        d.line(p[:n],fill=INK,width=38,joint='curve'); d.line(p[:n],fill='white',width=22,joint='curve'); hand(d,p[n-1][0]+25,p[n-1][1]+10); mood='calm'
    elif i==2:
        x,y=360+55*math.cos(-wob),700+55*math.sin(-wob); foot(d,x,y); arrow(d,360,700,200,-wob,False,(255,70,70) if int(t*6)%2 else 'white')
        text(d,455,'?!',110,'white'); mood='shock'
    else:
        x,y=360+55*math.cos(wob),700+55*math.sin(wob); foot(d,x,y); arrow(d,360,700,200,wob,True,Y); mood='calm'
    face(d,360,1010,mood,talk,t)
    n=len(CAP[i]); k=min(n-1,int(lt/dur*n)); pop=int(max(0,.15-lt%(dur/n))*120)
    text(d,230,CAP[i][k],62+pop)
    if i<2: text(d,345,'TRY IT RIGHT NOW',34,'white')
    return im
def main():
    pcm=array.array('h'); spans=[]
    for n in range(1,5):
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'a{n}.mp3','-af',
          'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-15:TP=-1.5',
          '-ac','1','-ar',str(R),'l.wav'],check=True)
        w=wave.open('l.wav'); a=array.array('h',w.readframes(w.getnframes())); w.close()
        s=len(pcm)/R; pcm.extend(a)
        pcm.extend([0]*int(R*(1.6 if n==2 else .12))); spans.append((s,len(pcm)/R))
    w=wave.open('all.wav','w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes(pcm.tobytes()); w.close()
    total=len(pcm)/R; speed=min(1.15,max(1.0,total/20)); print('duration',total,'speed',speed)
    step=R//FPS; N=int(total*FPS)
    amp=[sum(map(abs,pcm[i*step:(i+1)*step]))/step for i in range(N)]; peak=sorted(amp)[int(N*.97)] or 1
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','all.wav',
      '-filter_complex',f'[0:v]setpts=PTS/{speed},scale=1080:1920:flags=lanczos[v];[1:a]atempo={speed},aresample=48000[a]',
      '-map','[v]','-map','[a]','-r','24','-c:v','libx264','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','short.mp4'],stdin=subprocess.PIPE)
    for f in range(N):
        t=f/FPS; i=max(k for k,s in enumerate(spans) if s[0]<=t); s,e=spans[i]
        p.stdin.write(scene(t,i,t-s,min(1,amp[f]/peak),e-s).tobytes())
    p.stdin.close(); p.wait()
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','short.mp4','-vf',f'fps=8/{total/speed},scale=270:480,tile=4x2','-frames:v','1','sheet.jpg'],check=True)
if __name__=='__main__': main()
