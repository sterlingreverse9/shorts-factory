import math, subprocess, os
from PIL import Image, ImageDraw, ImageFont
import fart
from fart import W,H,FONT,INK,el,line,friend

fart.cloud=lambda *a,**k:None
fart.L=[('h','hero',['BHAI, AAJ APNI AWAAZ','RECORD KARKE','SUNTA HOON!']),('r','phone',['"HELLO DOSTON..."','"KAISE HO AAP SAB?"']),
 ('h','nervous',['CHHI!','YE KAUN BOL RAHA HAI?!','YE MAIN NAHI HOON!']),('d','caught',['YAHI HAI TERI AWAAZ!','HUM ROZ JHELTE HAIN!']),
 ('g','brain',['BOLTE WAQT','AWAAZ KHOPDI KI HADDIYON SE','BHI SUNAI DETI HAI']),('g','brain',['ISLIYE ANDAR SE','BHAARI LAGTI HAI','RECORDING MEIN','BASS GAAYAB!']),
 ('h','nervous',['MATLAB ITNE SAAL...','DUNIYA YE WALI','SUN RAHI THI?!']),('h','end',['AB SACH BATA...','APNI RECORDED AWAAZ','PASAND HAI?'])]
fart.BG['phone']=((30,35,60),(38,44,74))
base=fart.scene
def F(s): return ImageFont.truetype(FONT,s)
def phone(t,lt,talk,dur,chunks):
    im=Image.new('RGB',(W,H),(30,35,60)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((160,330,560,1080),55,fill=(20,20,28),outline=(200,205,215),width=10)
    d.rounded_rectangle((185,385,535,1020),24,fill=(245,245,250))
    d.text((360,450),'My Recording',font=F(34),anchor='mm',fill=INK)
    for i in range(17):
        h=12+talk*150*abs(math.sin(i*1.7+t*14))
        d.rounded_rectangle((205+i*19,660-h,217+i*19,660+h),6,fill=(230,45,70))
    el(d,360,910,55,55,(230,45,70)); d.rectangle((338,888,353,932),fill='white'); d.rectangle((367,888,382,932),fill='white')
    k=min(len(chunks)-1,int(min(.999,lt/dur)*len(chunks)))
    d.text((360,200),chunks[k],font=F(46),anchor='mm',fill=(255,228,40),stroke_width=8,stroke_fill=INK)
    return im
def scene(t,i,lt,talk,dur):
    if fart.L[i][1]=='phone': return phone(t,lt,talk,dur,fart.L[i][2])
    im=base(t,i,lt,talk,dur); d=ImageDraw.Draw(im)
    if i==0 and t<1.8:
        d.rounded_rectangle((50,400,670,500),22,fill=(230,35,45),outline=INK,width=8)
        d.text((360,450),'APNI AWAAZ ITNI GANDI KYUN?',font=F(34),anchor='mm',fill='white')
    if i in (4,5):
        for k in range(3):
            r=150+((t*90+k*60)%180)
            d.arc((360-r,620-r,360+r,620+r),150,210,fill=(255,228,40),width=9)
            d.arc((360-r,620-r,360+r,620+r),-30,30,fill=(255,228,40),width=9)
    return im
fart.scene=scene
def main():
    if not os.path.exists('pitched'):
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i','a2.mp3','-af','aresample=44100,asetrate=44100*1.25,aresample=44100,atempo=0.9','p.mp3'],check=True)
        os.replace('p.mp3','a2.mp3')
    fart.main()
if __name__=='__main__': main()
