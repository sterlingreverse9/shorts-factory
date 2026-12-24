import subprocess, wave, array
from PIL import Image, ImageDraw, ImageFont
W,H,FPS,R=720,1280,24,24000
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
INK=(20,20,30); RED=(225,35,45)
HOLD=[7.0,7.0,1.0]
CAP=[['CLOSE YOUR LEFT EYE','STARE ONLY AT THE +','BRING PHONE CLOSER'],['DID THE DOT VANISH?','NOW WATCH THE GAP','SAME EYE, SAME +'],
     ['YOUR BRAIN PAINTED IT!','THAT IS YOUR BLIND SPOT','NOW TRY THE OTHER EYE']]
def scene(i,lt,voice,dur):
    im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
    f=lambda s:ImageFont.truetype(FONT,s)
    hold=lt>voice
    cap=('SLOWLY... CLOSER' if i==0 else 'KEEP STARING AT THE +') if hold and i<2 else CAP[i][min(2,int(lt/voice*3))]
    size=56
    while d.textlength(cap,font=f(size))>660: size-=2
    d.text((360,190),cap,font=f(size),anchor='mm',fill=INK)
    d.rectangle((70,552,150,568),fill=INK); d.rectangle((102,520,118,600),fill=INK)
    if i==0 or i==2: d.ellipse((582,532,638,588),fill=RED)
    else:
        d.rectangle((400,548,575,572),fill=INK); d.rectangle((645,548,720,572),fill=INK)
    if hold and i<2:
        p=min(1,(lt-voice)/(dur-voice))
        d.rounded_rectangle((160,1000,560,1022),11,fill=(225,225,230))
        d.rounded_rectangle((160,1000,160+max(22,400*p),1022),11,fill=(60,110,220))
    d.text((360,310),'ROUND %d'%(i+1) if i<2 else 'WOW',font=f(30),anchor='mm',fill=(120,120,135))
    return im
def main():
    pcm=array.array('h'); spans=[]
    for n in range(1,4):
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'a{n}.mp3','-af',
          'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-15:TP=-1.5',
          '-ac','1','-ar',str(R),'l.wav'],check=True)
        w=wave.open('l.wav'); a=array.array('h',w.readframes(w.getnframes())); w.close()
        s=len(pcm)/R; pcm.extend(a); v=len(a)/R; pcm.extend([0]*int(R*HOLD[n-1])); spans.append((s,len(pcm)/R,v))
    w=wave.open('all.wav','w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes(pcm.tobytes()); w.close()
    total=len(pcm)/R; print('duration',total,spans); N=int(total*FPS)
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','all.wav',
      '-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-ar','48000','-b:a','192k','short.mp4'],stdin=subprocess.PIPE)
    for fr in range(N):
        t=fr/FPS; i=max(k for k,s in enumerate(spans) if s[0]<=t); s,e,v=spans[i]
        p.stdin.write(scene(i,t-s,v,e-s).tobytes())
    p.stdin.close(); p.wait()
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','short.mp4','-vf',f'fps=8/{total},scale=270:480,tile=4x2','-frames:v','1','sheet.jpg'],check=True)
if __name__=='__main__': main()
