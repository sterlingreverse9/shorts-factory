import bpy, bmesh, math, random, os, sys
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw, ImageFont
FPS=20; DUR=41.8; AMP='1199678679489999480000476787870088976799739594000077890000182355600039640005966885530000935357520656496641000735955001646645602986100036378375680063990005388003655400009667200001480002586656589631000054878104461685461888000000554101745987000055167768279757900059630000649410055465445454562861000022141431000039524666762768779793660000481524507159996000002529866740000775666661000307023967655725463700070552784547673200'
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
L=[0,6.7,11.6,16.6,22.3,26.6,30.6,36.5,41.8]
C=[['DO AUNTY PAANI KE LIYE','LAD RAHI THI...','MAIN CHHUDANE GAYA,','AUR UNHONE MERA HI','SIR PHOD DIYA!'],
['HASO MAT!','DAS SECOND DO...','AUR BATAO,','GALTI MERI THI KYA?'],['EK AUNTY BOLI,','PEHLE MERI BAALTI!','DOOSRI BOLI,','TERI BAALTI MEIN','TOH CHHED HAI!'],
['MAIN BEECH MEIN KOODA','AUR BOLA,','AUNTY, SHANTI!','DONO CHUP...','MUJHE LAGA MAIN HERO HOON!'],['PHIR DONO DHEERE SE','MERI TARAF GHOOMI...','TU HOTA KAUN HAI?!'],
['AUR HAWA MEIN','UDTA HUA AAYA...','BELAN!'],['BAZAAR MEIN BELAN','LAYA KAUN?','MERI MUMMY!','RED SAREE WALI AUNTY','MERI HI MUMMY THI!'],
['AB GHAR JAANA HAI...','COMMENT MEIN BAHANA DO','SABSE TAGDA WALA','MUMMY PAR TRY KARUNGA','PART 2 MEIN BATAUNGA!']]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def lin(c): return tuple((v/255)**2.2 for v in c)
M={}
def mat(c,rough=.45,emit=0,metal=0,coat=.2):
    k=(c,rough,emit,metal)
    if k not in M:
        m=bpy.data.materials.new('m'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value=(*lin(c),1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
        b.inputs['Coat Weight'].default_value=coat
        if emit: b.inputs['Emission Color'].default_value=(*lin(c),1); b.inputs['Emission Strength'].default_value=emit
        M[k]=m
    return M[k]
def mk(fn,smooth=True):
    me=bpy.data.meshes.new('x'); bm=bmesh.new(); fn(bm); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth=True
    me.materials.append(None); return me
SPH=mk(lambda b: bmesh.ops.create_icosphere(b,subdivisions=4,radius=1))
CUBE=mk(lambda b: bmesh.ops.create_cube(b,size=1),False)
CYL=mk(lambda b: bmesh.ops.create_cone(b,cap_ends=True,segments=32,radius1=1,radius2=1,depth=1),False)
CONE=mk(lambda b: bmesh.ops.create_cone(b,cap_ends=True,segments=32,radius1=1,radius2=.48,depth=1),False)
def torusmesh(r):
    def f(b):
        n,k=48,10
        v=[[b.verts.new(((1+r*math.cos(j/k*6.283))*math.cos(i/n*6.283),(1+r*math.cos(j/k*6.283))*math.sin(i/n*6.283),r*math.sin(j/k*6.283))) for j in range(k)] for i in range(n)]
        for i in range(n):
            for j in range(k): b.faces.new((v[i][j],v[(i+1)%n][j],v[(i+1)%n][(j+1)%k],v[i][(j+1)%k]))
    return mk(f)
TOR=torusmesh(.18)
dyn=bpy.data.collections.new('d'); sc.collection.children.link(dyn)
def add(me,m,loc,scale=(1,1,1),rot=(0,0,0),parent=None,bev=0):
    o=bpy.data.objects.new('o',me); dyn.objects.link(o); o.material_slots[0].link='OBJECT'; o.material_slots[0].material=m
    o.location=loc; o.scale=scale; o.rotation_euler=rot; o.parent=parent
    if bev:
        md=o.modifiers.new('b','BEVEL'); md.width=bev; md.segments=3
    return o
def ball(p,r,m,par=None,s=(1,1,1),rot=(0,0,0)): return add(SPH,m,p,(r*s[0],r*s[1],r*s[2]),rot,par)
def box(p,s,m,par=None,rot=(0,0,0),bev=.04): return add(CUBE,m,p,s,rot,par,bev)
def rod(a,b,r,m,par=None):
    a,b=Vector(a),Vector(b); v=b-a
    return add(CYL,m,(a+b)/2,(r,r,v.length),v.to_track_quat('Z','Y').to_euler(),par)
def empty(loc,rz=0,s=1,par=None):
    o=bpy.data.objects.new('e',None); dyn.objects.link(o); o.location=loc; o.rotation_euler=(0,0,rz); o.scale=(s,s,s); o.parent=par; return o
SKIN=(236,170,120); INK=(25,15,25); WHITE=(245,245,245)
def person(kind,loc,rz=0,s=1.0,mood='ok',talk=0.0,arms='down',head_turn=0.0,t=0.0,lump=False,mom=False):
    r=empty(loc,rz,s); sk=mat(SKIN,.5)
    cloth={'raju':(45,110,225),'red':(215,35,55),'green':(30,150,90)}[kind]; c=mat(cloth,.55)
    if kind=='raju':
        for x in (-.2,.2):
            rod((x,0,.12),(x,0,.75),.13,mat((40,50,90),.7),r); ball((x,-.07,.11),.17,mat(WHITE,.3),r,(1,1.35,.7))
        add(CONE,c,(0,0,1.15),(.47,.38,.85),(0,0,0),r,.08); ball((0,0,1.52),.33,c,r,(1.12,.85,.6))
        box((0,-.36,1.0),(.38,.06,.2),mat((30,85,190),.6),r)
    else:
        add(CONE,c,(0,0,.6),(.72,.6,1.2),(0,0,0),r,.05)
        for z,w in ((.05,.73),(.16,.70)): add(TOR,mat((245,190,50),.3,metal=.6),(0,0,z),(w,w*.83,.12),(0,0,0),r)
        add(CONE,c,(0,0,1.35),(.4,.32,.5),(0,0,0),r,.08)
        rod((-.3,-.3,1.05),(.32,-.24,1.62),.09,mat(tuple(min(255,v+45) for v in cloth),.6),r)
        ball((0,0,1.55),.3,c,r,(1.1,.85,.6))
    for side in (-1,1):
        sh=Vector((side*.38,0,1.45))
        if arms=='up': el,hd=sh+Vector((side*.36,-.05,.05)),sh+Vector((side*.45,-.12,.55+.06*math.sin(t*9+side)))
        elif arms=='front': el,hd=sh+Vector((side*.12,-.34,-.15)),Vector((side*.2,-.72,1.25+.07*math.sin(t*11)))
        elif arms=='hips': el,hd=sh+Vector((side*.34,0,-.3)),Vector((side*.36,-.1,.98))
        elif arms=='point' and side==1: el,hd=sh+Vector((.12,-.35,0)),sh+Vector((.12,-.82,.1+.08*math.sin(t*12)))
        else: el,hd=sh+Vector((side*.16,0,-.34)),sh+Vector((side*.2,-.05,-.66))
        rod(sh,el,.1,c,r); rod(el,hd,.085,sk,r); ball(el,.1,c,r); ball(hd,.13,sk,r)
    h=empty((0,0,2.18+.025*math.sin(t*5)+.05*talk),head_turn,1,r)
    ball((0,0,0),.55,sk,h,(1,.93,1))
    for x in (-1,1):
        ball((x*.54,.02,-.02),.13,sk,h,(.6,.8,1))
        ball((x*.31,-.45,-.12),.1,mat((240,120,120),.6),h,(1,.35,.7))
    hair=mat((35,22,28),.35)
    if kind=='raju':
        ball((0,.08,.2),.57,hair,h,(1.02,.98,.82))
        for i,(x,z) in enumerate(((-.28,.5),(-.08,.58),(.14,.57),(.32,.47))): ball((x,-.3,z),.17,hair,h,(1.2,1,.8),(0,.3*i-.4,0))
    else:
        ball((0,.1,.14),.58,hair,h,(1.02,.98,.9)); ball((0,.55,.25),.27,hair,h)
        ball((0,-.5,.27),.045,mat((220,20,40),.2),h)
        for x in (-1,1): add(TOR,mat((250,200,60),.2,metal=.9),(x*.58,-.02,-.22),(.09,.09,.09),(math.pi/2,0,math.pi/2),h)
        if kind=='red' and not mom: ball((0,.13,.2),.63,mat((185,25,45),.6),h,(1.04,.95,.95))
    wide=1.2 if mood=='shock' else 1.0
    for x in (-1,1):
        ex=x*.2
        if mood=='happy':
            for k in range(7):
                a=math.radians(20+k*23.3); ball((ex+.1*math.cos(a),-.5,.02+.07*math.sin(a)),.028,mat(INK,.3),h)
        else:
            ball((ex,-.45,.03),.135*wide,mat(WHITE,.15,coat=1),h,(1,.55,1.12))
            ball((ex,-.525,.025),.07 if mood!='shock' else .048,mat((70,40,25),.1,coat=1),h,(1,.45,1.1))
            ball((ex-.025,-.565,.065),.018,mat(WHITE,.1,emit=1),h)
        tilt={'angry':x*.45,'sad':-x*.4,'shock':-x*.15}.get(mood,0)
        box((ex,-.52,.25 if mood!='shock' else .3),(.24,.06,.06),hair,h,(0,tilt,0),.02)
    ball((0,-.54,-.1),.075,mat((220,140,100),.5),h)
    o=max(talk,.6 if mood=='shock' else 0)
    ball((0,-.475,-.27),.13,mat((110,20,40),.4),h,(1+.15*o,.45,.22+o*.85))
    if o>.25: box((0,-.53,-.21+o*.02),(.15,.03,.045),mat(WHITE,.2),h,(0,0,0),.012)
    if lump:
        ball((.18,-.12,.53),.19,mat((235,80,80),.4),h)
        for a in (.6,-.6): box((.18,-.29,.57),(.2,.03,.06),mat((245,220,180),.6),h,(0,a,0))
    return r
def bucket(p,col,holes=False,t=0,s=1.0,tilt=0):
    r=empty(p,0,s); r.rotation_euler=(0,tilt,0); m=mat(col,.3,coat=.8)
    add(CONE,m,(0,0,.28),(.34,.34,.55),(math.pi,0,0),r,.02)
    add(TOR,m,(0,0,.55),(.34,.34,.18),(0,0,0),r); ball((0,0,.52),.3,mat((60,150,235),.05,coat=1),r,(1,1,.08))
    add(TOR,mat((190,195,205),.2,metal=1),(0,0,.6),(.31,.31,.09),(math.pi/2,0,0),r)
    if holes:
        for a,z in ((-1.7,.3),(-1.1,.18),(-2.2,.2)):
            q=Vector((.25*math.cos(a),.25*math.sin(a),z)); ball(q,.04,mat(INK,.8),r)
            for k in range(7):
                u=(t*2.2+k/7)%1
                ball(q+Vector((math.cos(a)*u*.55,math.sin(a)*u*.55,-u*u*.5)),.035*(1-u*.5),mat((90,180,255),.05,emit=.5),r)
def belan(p,rot,s=1.0):
    r=empty(p,0,s); r.rotation_euler=rot; w=mat((190,125,65),.35,coat=.6)
    rod((-.42,0,0),(.42,0,0),.13,w,r)
    for x in (-1,1): rod((x*.42,0,0),(x*.68,0,0),.055,mat((150,90,45),.4),r); ball((x*.7,0,0),.08,w,r)
STAR=None
def star(p,s,rz):
    def f(b):
        v=[b.verts.new(((1 if i%2==0 else .45)*math.sin(i*math.pi/5),0,(1 if i%2==0 else .45)*math.cos(i*math.pi/5))) for i in range(10)]
        fc=b.faces.new(v); e=bmesh.ops.extrude_face_region(b,geom=[fc])
        for x in [g for g in e['geom'] if isinstance(g,bmesh.types.BMVert)]: x.co.y+=.3
    global STAR
    if STAR is None: STAR=mk(f,False)
    add(STAR,mat((255,210,40),.3,emit=1.5),p,(s,s,s),(0,rz,0))
def bazaar(t):
    box((0,0,-.1),(60,60,.2),mat((190,140,100),.9),bev=0)
    r=random.Random(3)
    for i in range(70):
        x,y=r.uniform(-6,6),r.uniform(-4,5); box((x,y,.02+i*.0004),(r.uniform(.3,.8),r.uniform(.3,.8),.01),mat((170+r.randrange(30),125,90),.9),bev=0)
    for k,x in enumerate((-3.4,0,3.4)):
        col=((225,60,70),(40,130,200),(245,170,40))[k]
        box((x,4.3,.5),(2.6,1,1),mat((140,90,55),.7))
        for dx in (-1.25,1.25): rod((x+dx,3.8,0),(x+dx,3.8,2.7),.06,mat((90,60,40),.6))
        for j in range(8): box((x-1.22+j*.35,3.9,2.8),(.35,1.3,.1),mat(col if j%2 else WHITE,.7),rot=(.3,0,0),bev=.02)
        for j in range(22): ball((x+r.uniform(-1.1,1.1),4.0+r.uniform(-.3,.3),1.08+r.uniform(0,.12)),.15,mat(r.choice(((235,70,50),(250,160,30),(110,190,60),(250,210,60))),.35))
    for x,h,col in ((-6,5,(240,190,120)),(-2.6,6.2,(120,185,190)),(1.4,5.4,(235,140,140)),(5.4,6,(170,150,220))):
        box((x,7,h/2),(3.6,1,h),mat(col,.8))
        for i in range(3):
            for j in range(3): box((x-1+i,6.45,1.8+j*1.3),(.55,.1,.75),mat((60,70,110),.2),bev=.02)
    rod((-2.5,1.6,0),(-2.5,1.6,1.5),.14,mat((60,90,80),.3,metal=.8)); rod((-2.5,1.6,1.35),(-1.95,1.4,1.35),.09,mat((60,90,80),.3,metal=.8))
    for k in range(6):
        u=(t*1.6+k/6)%1; ball((-1.95,1.4,1.3-u*1.2),.05,mat((90,180,255),.05,emit=.4),s=(1,1,1.6))
    for x,y in ((-2.9,2.6),(-2.2,3.0),(2.6,2.4),(3.1,2.9)):
        ball((x,y,.32),.34,mat((200,110,70),.6),s=(1,1,.95)); add(TOR,mat((180,95,60),.6),(x,y,.66),(.16,.16,.16))
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; bg=wd.node_tree.nodes['Background']
def sun(rot,e,col):
    l=bpy.data.lights.new('s','SUN'); l.energy=e; l.color=col; l.angle=.15
    o=bpy.data.objects.new('s',l); sc.collection.objects.link(o); o.rotation_euler=rot; return l
KEY=sun((math.radians(48),math.radians(-28),0),3.2,(1,.93,.82)); RIM=sun((math.radians(-50),math.radians(40),0),2.0,(.65,.78,1))
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam
cam.data.dof.use_dof=True
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=int(os.environ.get('SPP',20)); sc.cycles.use_denoising=True
sc.cycles.max_bounces=4; sc.render.use_persistent_data=True; sc.render.resolution_x,sc.render.resolution_y=720,1280
sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=95
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def V(*a): return Vector(a)
def shot(pos,tgt,lens=45,shake=0,t=0,roll=0):
    pos=Vector(pos)+V(math.sin(t*53),math.cos(t*47),math.sin(t*61))*shake; tgt=Vector(tgt)
    cam.location=pos; q=(tgt-pos).to_track_quat('-Z','Y')
    cam.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler(); cam.data.lens=lens
    cam.data.dof.focus_distance=(tgt-pos).length; cam.data.dof.aperture_fstop=1.1
def lumpfx(x,y,t,z=3.0):
    for k in range(5):
        a=t*5+k*1.257; star((x+math.cos(a)*.6,y+math.sin(a)*.35,z+math.sin(a*2)*.05),.13,a)
def scene(t):
    for o in list(dyn.objects): bpy.data.objects.remove(o)
    i=max(k for k in range(8) if L[k]<=t); lt=t-L[i]; d=L[i+1]-L[i]; u=lt/d
    talk=int(AMP[min(len(AMP)-1,int(t*10))])/9
    sky=(150,205,250); KEY.energy=3.2; KEY.color=(1,.93,.82)
    A,B=(-1.05,.3,0),(1.05,.3,0)
    if i==0:
        if t<1.1:
            bazaar(t); v=t/1.1
            person('raju',(0,.6,0),mood='shock',arms='up',t=t)
            belan((-.2+v*.1,.2-v*5.6,2.2+v*.1),(0,v*14,v*5),1.1)
            shot((0,-6.6,2.4),(0,.4,2.0),40,.02+.05*v,t)
        elif t<4.2:
            bazaar(t); w=math.sin(t*9)*.18
            person('red',(-1.15+w,.3,0),math.radians(55),mood='angry',talk=talk,arms='front',t=t)
            person('green',(1.15+w,.3,0),math.radians(-55),mood='angry',arms='front',t=t)
            bucket((w*1.6,.05,.85),(240,200,40),t=t,s=1.05,tilt=w*1.5)
            if t>2.4: person('raju',(1.9-ease((t-2.4)/1.5)*1.9,1.3,0),mood='sad',talk=talk,t=t)
            a=(t-1.1)/3.1; shot((math.sin(a*1.6-.8)*3.2,-7.6+a,2.9),(0,.3,1.6),42,.015,t)
        else:
            bazaar(t); hit=t-4.6
            person('raju',(0,0,-.12*math.exp(-max(0,hit)*5)),mood='shock' if t<5.3 else 'sad',talk=talk,lump=t>4.6,arms='up' if t<5.6 else 'down',t=t)
            person('red',(-1.6,1.2,0),.5,mood='angry',arms='up',t=t); person('green',(1.6,1.2,0),-.5,mood='angry',arms='hips',t=t)
            if t<4.6: belan((0,-.3,4.6-(t-4.2)*4.5),(0,t*20,0))
            else: lumpfx(0,0,t)
            shot((0,-6.2+ease((t-4.2)/2.4)*2.0,2.55),(0,0,2.25),48,.18*math.exp(-abs(hit)*7),t)
    elif i==1:
        bazaar(t)
        person('raju',(0,-.4,0),mood='happy' if lt<1.4 else 'sad',talk=talk,lump=True,arms='up' if lt<1.4 else ('point' if u<.75 else 'up'),t=t)
        person('red',(-2,2,0),.4,mood='angry',arms='hips',t=t); person('green',(2,2,0),-.4,mood='angry',arms='hips',t=t)
        lumpfx(0,-.4,t)
        shot((math.sin(t*1.3)*.6,-5.2+u*.9,2.45),(0,-.4,2.05),48,.05*math.exp(-lt*5),t,.06*math.sin(t*2))
    elif i==2:
        bazaar(t)
        second=u>.5
        person('red',A,math.radians(38),mood='angry',talk=0 if second else talk,arms='point' if not second else 'hips',t=t)
        person('green',B,math.radians(-38),mood='angry',talk=talk if second else 0,arms='point' if second else 'hips',t=t)
        bucket((-.6,-.75,0),(225,50,60),holes=u>.66,t=t,s=1.15); bucket((.6,-.75,0),(30,170,110),t=t,s=1.15)
        if u<.25: shot((0,-7.6,2.7),(0,0,1.5),45,.01,t)
        elif not second: shot((.6,-4.6,2.4),(-.9,.2,1.85),52,.02,t,-.07)
        elif u<.72: shot((-.6,-4.6,2.4),(.9,.2,1.85),52,.02,t,.07)
        else: shot((.1,-3.9,1.5),(-.6,-.75,.45),50,.015,t)
    elif i==3:
        bazaar(t); j=ease(lt/1.0)
        chup=u>.6; hero=u>.73
        person('red',(-1.35,.5,0),math.radians(45),mood='shock' if chup else 'angry',arms='down' if chup else 'front',t=t)
        person('green',(1.35,.5,0),math.radians(-45),mood='shock' if chup else 'angry',arms='down' if chup else 'front',t=t)
        person('raju',(0,2.2-2.4*j,math.sin(j*math.pi)*1.4),mood='happy' if hero else 'ok',talk=talk,lump=True,arms='up' if (lt<1.1 or hero) else 'front',t=t)
        if hero:
            box((0,.32,1.0),(1.25,.06,1.5),mat((225,30,45),.5),rot=(.18+.07*math.sin(t*9),0,0))
            for k in range(14):
                a=k*.45+t; star((math.cos(a)*1.5,.9,1.9+math.sin(a)*1.5),.13,a)
        shot((math.sin(u*3-1.5)*1.6,-7+2.2*ease((u-.7)*4),1.5 if hero else 2.5),(0,0,1.8),45,.1*math.exp(-abs(lt-1)*8),t)
    elif i==4:
        bazaar(t); sky=(95,40,70); KEY.energy=1.7; KEY.color=(1,.45,.35)
        turn=ease((u-.1)*2.2)
        person('red',(-.72,.2,0),math.radians(45*(1-turn)),mood='angry',talk=talk if u>.7 else 0,arms='hips',head_turn=math.radians(50)*(1-turn),t=t)
        person('green',(.72,.2,0),math.radians(-45*(1-turn)),mood='angry',talk=talk if u>.7 else 0,arms='hips',head_turn=math.radians(-50)*(1-turn),t=t)
        if u<.72: shot((0,-6.8+u*2.6,1.45),(0,.2,1.9),48,.006,t)
        else: shot((0,-4.3+(u-.72)*2,2.3),(0,.2,2.1),50,.05,t,.03*math.sin(t*30))
    elif i==5:
        bazaar(t)
        if u<.62:
            v=u/.62; p=V(-4.5+v*8,1.0-v*1.4,2.0+math.sin(v*math.pi)*2.1)
            belan(p,(t*2,t*16,t*5),1.3)
            for k in range(1,8):
                q=max(0,v-k*.02); ball((-4.5+q*8,1.0-q*1.4,2.0+math.sin(q*math.pi)*2.1),.09*(1-k/9),mat((255,230,120),.4,emit=3))
            person('raju',(2.6,.2,0),mood='shock',arms='up',lump=True,t=t)
            shot((p.x*.5,-7.6,2.6),(p.x*.8,0,p.z*.75),40,.015,t)
        else:
            person('raju',(0,0,0),mood='shock',talk=talk,arms='up',lump=True,t=t)
            belan((0,-1.0-math.sin(t*3)*.05,3.35),(0,.15,0),1.0)
            for k in range(3): belan((math.cos(t*3+k*2.1)*1.8,1.2,2.2+math.sin(t*3+k*2.1)*1.3),(0,t*5+k,0),.55)
            shot((0,-6.4+(u-.62)*2.5,2.6),(0,0,2.35),50,.12*math.exp(-(u-.62)*14),t)
    elif i==6:
        bazaar(t)
        if u<.36:
            person('red',(0,.2,0),mood='angry',arms='hips',head_turn=math.pi*(1-ease(u*2.2))*.25,t=t)
            belan((.95,-.4,1.3),(0,.9,0),.9)
            shot((-1.2+u*3,-5.6+u*3,2.5),(0,.2,2.1),50,.01,t)
        elif u<.62:
            KEY.color=(1,.75,.55)
            person('red',(0,.2,0),mood='angry',arms='hips',mom=True,t=t); belan((.95,-.4,1.3),(0,.9,0),.9)
            shot((0,-3.7-(.62-u),2.3),(0,.2,2.2),55,.14*math.exp(-(u-.36)*18),t)
        else:
            person('red',(-.95,.5,0),.3,mood='angry',arms='hips',mom=True,t=t); belan((-.1,.05,1.3),(0,.7+.3*math.sin(t*8),0),.9)
            person('raju',(.9,-.2,0),-.35,mood='shock',talk=talk,arms='up',lump=True,t=t)
            for k in range(3): ball((1.45,-.55,2.55-((t*1.5+k/3)%1)*.7),.07,mat((120,200,255),.05,emit=1),s=(1,1,1.5))
            shot((0,-7.2+(u-.62)*2,2.6),(0,.2,1.7),45,.01,t)
    else:
        sky=(30,32,80); KEY.energy=2.2; KEY.color=(.75,.8,1)
        box((0,0,-.1),(40,40,.2),mat((80,70,100),.9),bev=0)
        box((0,3,3),(12,.4,6),mat((190,130,110),.8))
        box((-.9,2.72,1.6),(2.0,.12,3.2),mat((95,55,35),.4))
        box((-.9,2.66,1.6),(1.6,.04,2.8),mat((255,190,90),.5,emit=1.6))
        box((2.2,2.75,2.8),(1.5,.1,1.3),mat((255,220,130),.5,emit=2.2))
        ball((2.8,2.0,5.0),.45,mat((255,245,200),.5,emit=2))
        mz=ease((u-.05)*1.6)
        person('red',(-.9,2.6-mz*.9,0),mood='angry',arms='hips',mom=True,t=t); belan((-.1,1.55-mz*.6,1.3+.12*math.sin(t*7)),(0,.8,0),.9)
        person('raju',(.55,-.7,0),-.15,mood='happy' if u>.72 else 'sad',talk=talk,lump=True,arms='front' if u<.45 else ('up' if u<.72 else 'point'),t=t)
        shot((math.sin(t*.9)*.7,-7.4+u*1.2,2.8),(0,.3,1.75),45,.008,t)
    bg.inputs['Color'].default_value=(*lin(sky),1); bg.inputs['Strength'].default_value=.75
    return i,lt,d,u
def F(s): return ImageFont.truetype(FONT,s)
def overlay(path,t,i,lt,d,u):
    im=Image.open(path).convert('RGB'); dr=ImageDraw.Draw(im); yellow=(255,222,40); ink=(20,10,25)
    def text(x,y,s,size,col,sw=9):
        while dr.textlength(s,font=F(size))>680: size-=3
        dr.text((x,y),s,font=F(size),anchor='mm',fill=col,stroke_width=sw,stroke_fill=ink)
    lens=[len(c) for c in C[i]]; q=min(.999,u)*sum(lens); k=0
    while q>=lens[k]: q-=lens[k]; k+=1
    pop=int(max(0,.12-(q/sum(lens))*d)*180)
    text(360,220,C[i][k],58+pop,yellow if k%2==0 else (255,255,255))
    if i==1 and lt>1.3:
        left=max(0,10-int((lt-1.3)*10/(d-1.3)))
        dr.ellipse((300,40,420,160),fill=(232,36,56),outline=ink,width=8); text(360,100,str(left),66,(255,255,255),4)
    if i==0 and 4.55<t<5.35: text(360,420,'DHADAAM!',96+int(max(0,4.75-t)*200),(255,70,60),12)
    if i==3 and u>.75: text(360,330,'HERO RAJU',60,(120,230,255))
    if i==6 and .36<u<.62: text(360,1010,'MUMMY?!',120,(255,60,60),14)
    if i==7 and u>.2:
        w=1+.05*math.sin(t*9); dr.rounded_rectangle((360-290*w,1030-55*w,360+290*w,1030+55*w),30,fill=(232,36,56),outline=ink,width=8)
        text(360,1030,'BAHANA COMMENT KARO',40,(255,255,255),4)
        if u>.75: text(360,1140,'PART 2 ?',70,yellow)
    if lt<.1 and i>0: im=Image.blend(im,Image.new('RGB',im.size,(255,255,255)),.45)
    im.save(path,quality=95)
def render(f,path):
    t=f/FPS; a=scene(t); sc.render.filepath=os.path.abspath(path); bpy.ops.render.render(write_still=True); overlay(path,t,*a)
if __name__=='__main__':
    os.makedirs('out',exist_ok=True)
    if sys.argv[1]=='test':
        for j,x in enumerate(sys.argv[2:]): render(int(float(x)*FPS),'out/t%d.jpg'%j)
    else:
        for f in range(int(sys.argv[1]),int(DUR*FPS),20): render(f,'out/%05d.jpg'%f)
