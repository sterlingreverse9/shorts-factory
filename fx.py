import math, random, wave, array, subprocess, os
src=open('draw.py').read()
def sub(a,b):
    global src
    assert a in src, a
    src=src.replace(a,b,1)
sub("Image.new('RGB',(W,H),(40,120,135))","Image.new('RGB',(W,H),BG[shot][0])")
sub("fill=(46,130,145)","fill=BG[shot][1]")
sub("el(d,x,y-25,32 if talk else 30,6+talk*38,(110,25,35))","el(d,x,y-22,32+talk*18,7+min(1,talk*1.7)*48,(110,25,35))")
sub("    friend(d,520,800-bob","    if shot not in ('a','vip'): friend(d,520,800-bob")
sub("'mos':(430,580)","'mos':(360,580)")
sub("    if shot!='wide':\n","    extra(d,k,lt)\n    if shot!='wide':\n")
BG={'wide':((40,120,135),(46,130,145)),'a':((125,60,140),(137,70,152)),'mos':((150,45,55),(166,55,62)),
    'vip':((180,130,20),(198,148,30)),'mom':((190,75,125),(205,90,140))}
def extra(d,k,lt):
    f=ImageFont.truetype(FONT,46)
    if k==2:
        d.rounded_rectangle((80,850,320,1040),18,fill=(255,245,215),outline=INK,width=8)
        for i,s in enumerate(('MENU','O+  Rs 20','B+  Rs 30')): d.text((200,882+i*55),s,font=ImageFont.truetype(FONT,36),anchor='mm',fill=INK)
    if k==7 and lt<.6:
        u=min(1,lt*7); hx=-80+u*430; hy=520
        for i in range(4): d.rounded_rectangle((hx-70+i*42,hy-150,hx-34+i*42,hy),18,fill=(235,170,120),outline=INK,width=6)
        el(d,hx+10,hy+30,95,80,(235,170,120))
        if lt>.14:
            pts=[(490+(150 if i%2==0 else 80)*math.cos(i*math.pi/8),800+(150 if i%2==0 else 80)*math.sin(i*math.pi/8)) for i in range(16)]
            d.polygon(pts,fill=(255,235,60),outline=INK,width=6); d.text((490,800),'CHATAAK!',font=f,anchor='mm',fill=(200,20,30))
exec(compile(src.replace("if __name__=='__main__': main()",''),'draw','exec'))

R=22050
def sfx(starts,dur):
    random.seed(1); a=[0.0]*int(dur*R)
    def add(t,length,fn,vol):
        s=int(t*R)
        for i in range(int(length*R)):
            if s+i<len(a): a[s+i]+=fn(i/R)*vol*min(1,i/200,(length-i/R)*30)
    for k,t in enumerate(starts):
        add(t,.09,lambda x:math.sin(2*math.pi*(500*x+2500*x*x)),.18)
        if SEG[k][3] in ('mos','mom','wide'):
            add(t,.9,lambda x:((x*(590+25*math.sin(x*31)))%1)*2-1,.05)
    add(starts[7]+.14,.22,lambda x:random.uniform(-1,1)*math.exp(-x*18),.8)
    for n,hz in enumerate((880,1175,1568)): add(starts[8]+n*.11,.4,lambda x,h=hz:math.sin(2*math.pi*h*x)*math.exp(-x*6),.25)
    w=wave.open('sfx.wav','w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R)
    w.writeframes(array.array('h',[int(max(-1,min(1,v))*32000) for v in a]).tobytes()); w.close()

def run():
    from faster_whisper import WhisperModel
    words=[x for s in WhisperModel('small',compute_type='int8').transcribe('voice.mp3',language='hi',word_timestamps=True)[0] for x in s.words]
    total=sum(s[0] for s in SEG); starts=[]; c=0
    for s in SEG:
        starts.append(words[min(len(words)-1,round(c/total*len(words)))].start if c else 0.0); c+=s[0]
    main()
    sfx(starts,words[-1].end+.5)
    subprocess.run(['ffmpeg','-y','-i','short.mp4','-i','sfx.wav','-filter_complex',
        '[0:v]setpts=PTS/1.1[v];[0:a][1:a]amix=inputs=2:duration=first:normalize=0,atempo=1.1,alimiter=limit=0.95[a]',
        '-map','[v]','-map','[a]','-r','24','-c:v','libx264','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','final.mp4'],check=True)
    os.replace('final.mp4','short.mp4')
    subprocess.run(['ffmpeg','-y','-i','short.mp4','-vf','fps=1/2.3,scale=216:384,tile=4x3','-frames:v','1','sheet.jpg'],check=True)
if __name__=='__main__': run()
