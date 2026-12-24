import math, subprocess, wave, array
from PIL import Image, ImageDraw, ImageFont
from draw import W,H,FPS,FONT,INK,el,line,friend

R=24000
L=[('h','hero',['KOI DEKH TOH NAHI RAHA?','ARE WAAH...','ITNI BURI BHI NAHI!']),
 ('d','caught',['PAKDE GAYE!','TU BHI APNI WALI','SOONGHTA HAI NA?']),
 ('h','nervous',['NAHI NAHI!','MAIN TOH BAS','CHECK KAR RAHA THA!']),
 ('g','brain',['SIR, GHABRAIYE MAT','APNI SMELL JAANI-PEHCHANI','TOH DIMAAG USSE','KAM GANDA MAANTA HAI']),
 ('h','hero',['MATLAB MERI WALI','SAFE HAI?']),
 ('g','brain',['SIRF AAPKE LIYE','BAAKI DUNIYA KE LIYE...','BILKUL NAHI!']),
 ('d','faint',['ABE YE KYA SAD GAYA?!','BHAI, KHIDKI KHOL...','MAIN JA RAHA HOON...']),
 ('h','end',['AB SACH BATA...','TU BHI KARTA HAI NA?'])]
BG={'hero':((35,45,95),(42,53,108)),'caught':((160,45,50),(175,55,60)),'nervous':((110,55,140),(122,65,153)),
 'brain':((20,110,115),(26,122,127)),'faint':((110,125,40),(122,138,48)),'end':((35,45,95),(42,53,108))}

def cloud(d,x,y,t,n=7,s=1.0):
    for i in range(n):
        u=(t*.55+i/n)%1
        cx=x+math.sin(i*2.4+t*2)*55*u*s+u*60*s; cy=y-u*260*s
        r=(18+u*45)*s
        el(d,cx,cy,r,r*.8,(150,215,80),4)

def brain(d,x,y,talk,t):
    line(d,[(x-45,y+110),(x-60,y+210)],22); line(d,[(x+45,y+110),(x+60,y+210)],22)
    for dx,dy,r in ((-80,0,80),(80,0,80),(-45,-60,75),(45,-60,75),(0,20,110)): el(d,x+dx,y+dy,r,r,(240,130,165))
    el(d,x,y-5,120,85,(240,130,165),0)
    for k in (-1,0,1): d.arc((x+k*75-35,y-100,x+k*75+35,y-40),20,200,fill=(185,70,115),width=8)
    d.chord((x-105,y-190,x+105,y-60),180,360,fill=(30,55,120),outline=INK,width=6)
    d.rounded_rectangle((x-120,y-132,x+120,y-105),10,fill=(20,35,80),outline=INK,width=5)
    el(d,x,y-160,20,20,(255,200,40),4)
    for s in (-1,1):
        el(d,x+s*45,y-25,30,34,'white',5); el(d,x+s*40,y-22,13,13,INK,0)
    el(d,x,y+55,35+talk*15,8+talk*40,(110,25,35))

def scene(t,i,lt,talk,dur):
    who,shot,chunks=L[i]
    im=Image.new('RGB',(W,H),BG[shot][0]); d=ImageDraw.Draw(im)
    for x in range(0,W,120): d.rectangle((x,0,x+55,930),fill=BG[shot][1])
    d.rectangle((0,930,W,H),fill=(140,82,45)); line(d,[(0,930),(W,930)],8)
    blink=(t%3)<.12; bob=math.sin(t*5)*6
    if shot=='hero':
        d.rounded_rectangle((60,820,660,1000),45,fill=(190,50,55),outline=INK,width=6)
        cloud(d,440,900,t)
        friend(d,330,830+bob,(40,100,210),talk,False,(i==0 and lt>1.2) or blink,None)
    elif shot=='caught':
        d.polygon([(280,0),(440,0),(690,1150),(30,1150)],fill=(240,215,130))
        friend(d,200,850+math.sin(t*35)*4,(40,100,210),0,True,False,None)
        pop=min(1,lt*6)
        friend(d,int(840-310*pop),820+bob,(245,165,30),talk,False,blink,None)
        line(d,[(int(770-310*pop),880),(int(650-310*pop),850)],30,(235,170,120))
    elif shot=='nervous':
        friend(d,360+math.sin(t*30)*6,790,(40,100,210),talk,True,False,None)
        cloud(d,540,920,t,5,.7)
    elif shot=='brain':
        d.rounded_rectangle((90,1000,630,1070),20,fill=(90,60,45),outline=INK,width=6)
        brain(d,360,720+bob,talk,t)
        d.rounded_rectangle((165,940,555,1010),14,fill=(255,245,215),outline=INK,width=6)
        d.text((360,975),'DIMAAG SECURITY',font=ImageFont.truetype(FONT,34),anchor='mm',fill=INK)
    elif shot=='faint':
        d.rectangle((470,420,670,660),fill=(150,200,240),outline=INK,width=10); line(d,[(570,420),(570,660)],8)
        cloud(d,520,960,t,10,1.2)
        lay=Image.new('RGBA',(W,H),(0,0,0,0)); friend(ImageDraw.Draw(lay),240,750,(245,165,30),talk,True,lt>dur*.65,None)
        ang=-85*min(1,max(0,(lt-dur*.55)*2.2))
        lay=lay.rotate(ang,center=(240,1040),resample=Image.BILINEAR)
        im.paste(lay,(0,0),lay); d=ImageDraw.Draw(im)
    else:
        friend(d,360,790+bob,(40,100,210),talk,False,blink,None)
        d.text((560,540+math.sin(t*6)*15),'?',font=ImageFont.truetype(FONT,150),anchor='mm',fill=(255,228,40),stroke_width=9,stroke_fill=INK)
    z=1.17+min(lt,4)*.015+max(0,.18-lt)*.7
    cw,ch=W/z,H/z
    im=im.resize((W,H),Image.BILINEAR,box=((W-cw)/2,(H-ch)*.65,(W-cw)/2+cw,(H-ch)*.65+ch)); d=ImageDraw.Draw(im)
    lens=[len(c) for c in chunks]; u=min(.999,lt/dur)*sum(lens); k=0
    while u>=lens[k]: u-=lens[k]; k+=1
    f=ImageFont.truetype(FONT,60)
    rows,cur=[],''
    for w in chunks[k].split():
        s=(cur+' '+w).strip()
        if d.textlength(s,font=f)>640 and cur: rows.append(cur); cur=w
        else: cur=s
    rows.append(cur)
    for n,s in enumerate(rows): d.text((360,170+n*84),s,font=f,anchor='ma',fill=(255,228,40),stroke_width=9,stroke_fill=INK)
    if i==0 and t<1.8:
        d.rounded_rectangle((60,400,660,500),22,fill=(230,35,45),outline=INK,width=8)
        d.text((360,450),'APNI HI ACHHI KYUN?',font=ImageFont.truetype(FONT,44),anchor='mm',fill='white')
    return im

def main():
    pcm=array.array('h'); spans=[]
    for n in range(1,9):
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'a{n}.mp3','-af',
            'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-15:TP=-1.5',
            '-ac','1','-ar',str(R),'l.wav'],check=True)
        w=wave.open('l.wav'); a=array.array('h',w.readframes(w.getnframes())); w.close()
        s=len(pcm)/R; pcm.extend(a); pcm.extend([0]*int(R*.12)); spans.append((s,len(pcm)/R))
    w=wave.open('all.wav','w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes(pcm.tobytes()); w.close()
    total=len(pcm)/R; speed=min(1.2,max(1.0,total/29))
    print('duration',total,'speed',speed)
    step=R//FPS; N=int(total*FPS)
    amp=[sum(map(abs,pcm[i*step:(i+1)*step]))/step for i in range(N)]; peak=sorted(amp)[int(N*.97)] or 1
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','all.wav',
        '-filter_complex',f'[0:v]setpts=PTS/{speed},scale=1080:1920:flags=lanczos[v];[1:a]atempo={speed},aresample=48000[a]',
        '-map','[v]','-map','[a]','-r','24','-c:v','libx264','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','short.mp4'],stdin=subprocess.PIPE)
    for f in range(N):
        t=f/FPS; i=max(k for k,s in enumerate(spans) if s[0]<=t); s,e=spans[i]
        p.stdin.write(scene(t,i,t-s,min(1,amp[f]/peak),e-s).tobytes())
    p.stdin.close(); p.wait()
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','short.mp4','-vf',f'fps=12/{total/speed},scale=216:384,tile=4x3','-frames:v','1','sheet.jpg'],check=True)

if __name__=='__main__': main()
