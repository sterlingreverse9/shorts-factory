import math
from PIL import Image, ImageDraw, ImageFont
import fart
from fart import W,H,FONT,INK,el,line,friend

fart.cloud=lambda *a,**k:None
fart.L=[('h','hero',['BHAI...','TANKI FULL HAI','AB TOH PHATEGI!']),('d','caught',['ROK LE ROK LE!','BAS DO GHANTE AUR']),
 ('h','nervous',['DO GHANTE?!','YAHAN DO SECOND','BHI BHAARI HAIN!']),('g','brain',['BLADDER BHAR KE','GUBBARA BAN CHUKA HAI','POORA SYSTEM','HIGH ALERT PAR!']),
 ('h','relief',['AAAAH...','JANNAT!','YEHI TOH MOKSH HAI!']),('g','brain',['PRESSURE HATA','TOH DIMAAG KO MILTA HAI','FULL RAHAT!']),
 ('d','caught',['PAR BHAI,','ZYADA MAT ROKNA,','INFECTION HO SAKTA HAI!']),('h','end',['AB SACH BATA...','TERI TANKI KABHI','LAST SECOND PE BACHI?'])]
fart.BG['relief']=((40,150,210),(52,164,222))
base=fart.scene
def F(s): return ImageFont.truetype(FONT,s)
def relief(t,lt,talk,dur):
    im=Image.new('RGB',(W,H),(40,150,210)); d=ImageDraw.Draw(im)
    for k in range(14):
        a=k*math.pi/7+t*.5
        d.polygon([(360,700),(360+1100*math.cos(a),700+1100*math.sin(a)),(360+1100*math.cos(a+.2),700+1100*math.sin(a+.2))],fill=(70,175,230))
    friend(d,360,720+math.sin(t*3)*14,(40,100,210),talk,False,True,None)
    d.rounded_rectangle((170,790,550,1200),24,fill=(150,95,55),outline=INK,width=10)
    d.text((360,900),'WC',font=F(90),anchor='mm',fill='white',stroke_width=7,stroke_fill=INK); el(d,505,1010,18,18,(255,205,50),5)
    n=min(2,int(min(.999,lt/dur)*3)); s=['AAAAH...','JANNAT!','YEHI TOH MOKSH HAI!'][n]
    d.text((360,200),s,font=F(58),anchor='mm',fill=(255,228,40),stroke_width=9,stroke_fill=INK)
    return im
def scene(t,i,lt,talk,dur):
    if fart.L[i][1]=='relief': return relief(t,lt,talk,dur)
    im=base(t,i,lt,talk,dur); d=ImageDraw.Draw(im)
    if i==0 and t<1.8:
        d.rounded_rectangle((60,400,660,500),22,fill=(230,35,45),outline=INK,width=8)
        d.text((360,450),'ROKNE KE BAAD JANNAT?',font=F(40),anchor='mm',fill='white')
    elif i<4:
        p=min(1,.55+i*.15+min(lt,3)*.02)
        d.rounded_rectangle((110,420,610,480),30,fill='white',outline=INK,width=7)
        d.rounded_rectangle((120,430,120+480*p,470),20,fill=(255,205,30) if p<.85 else (230,35,45))
        d.text((360,450),'TANKI %d%%'%int(p*100),font=F(30),anchor='mm',fill=INK)
    return im
fart.scene=scene
if __name__=='__main__': fart.main()
