import bpy, bmesh, math, random, os, sys
from mathutils import Vector, noise
from PIL import Image, ImageDraw, ImageFont
FPS=24; N=120
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def lin(c): return tuple((v/255)**2.2 for v in c)
def mat(c,rough=.4,metal=0,trans=0,emit=0,sss=0,coat=0,bump=0,scale=30,alpha=1):
    m=bpy.data.materials.new('m'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    for k,v in (('Base Color',(*lin(c),1)),('Roughness',rough),('Metallic',metal),('Transmission Weight',trans),('Coat Weight',coat),('Alpha',alpha)): b.inputs[k].default_value=v
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Scale'].default_value=.12
    if emit: b.inputs['Emission Color'].default_value=(*lin(c),1); b.inputs['Emission Strength'].default_value=emit
    if bump:
        g=nt.nodes.new('ShaderNodeNewGeometry'); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=8
        p=nt.nodes.new('ShaderNodeBump'); p.inputs['Strength'].default_value=bump; p.inputs['Distance'].default_value=.05
        nt.links.new(g.outputs['Position'],n.inputs['Vector']); nt.links.new(n.outputs['Fac'],p.inputs['Height']); nt.links.new(p.outputs['Normal'],b.inputs['Normal'])
    return m
HULL=mat((235,150,20),.18,coat=1,sss=.35,bump=.15,scale=18)
CORN=mat((255,240,200),.6,sss=.6,bump=.8,scale=14); BUTTER=mat((250,190,60),.3,sss=.5,bump=.5)
PAN=mat((38,38,44),.28,metal=.9,bump=.2,scale=60); OIL=mat((255,196,40),.02,trans=.95)
WATER=mat((90,190,255),.03,trans=.85,emit=.3); STARCH=mat((255,226,150),.5,sss=.5,bump=.6,scale=22); STEAM=mat((235,250,255),.3,emit=.35,alpha=.5)
FIRE=mat((255,110,30),.5,emit=4)
def mesh(fn):
    me=bpy.data.meshes.new('x'); bm=bmesh.new(); fn(bm); bm.to_mesh(me); bm.free(); me.use_fake_user=True
    for p in me.polygons: p.use_smooth=True
    return me
def shape(bm,kind,seed=0):
    bmesh.ops.create_icosphere(bm,subdivisions=5,radius=1)
    for v in bm.verts:
        p=v.co.copy()
        if kind=='kernel':
            z=p.z; taper=1-.72*max(0,-z)**1.3; v.co=Vector((p.x*.74*taper,p.y*.5*taper,z*(.95 if z>0 else 1.35)))
            v.co*=1+.035*noise.noise(p*2.3)+(.06 if z>.7 else 0)*noise.noise(p*6)
        else:
            a=noise.noise(p*1.6+Vector((seed,0,0))); b=abs(noise.noise(p*4+Vector((0,seed,0))))
            v.co=p*(1+.75*a+.28*b)
KERNEL=mesh(lambda b:shape(b,'kernel'))
LOBES=[mesh(lambda b,s=s:shape(b,'corn',s*7.3)) for s in range(4)]
SPH=mesh(lambda b:bmesh.ops.create_icosphere(b,subdivisions=3,radius=1))
def half(bm):
    shape(bm,'kernel')
    bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=(0,-1,0),clear_outer=True)
HALF=mesh(half)
def panmesh(bm):
    n=96
    prof=[(4.2,0),(4.9,.35),(5.25,1.4),(5.5,1.4),(5.15,.15)]
    rings=[[bm.verts.new((r*math.cos(i/n*6.283),r*math.sin(i/n*6.283),z)) for i in range(n)] for r,z in prof]
    bm.faces.new(rings[0])
    for a,b in zip(rings,rings[1:]):
        for i in range(n): bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
PANM=mesh(panmesh)
dyn=bpy.data.collections.new('d'); sc.collection.children.link(dyn)
def obj(me,m,loc=(0,0,0),scale=(1,1,1),rot=(0,0,0)):
    o=bpy.data.objects.new('o',me); dyn.objects.link(o); o.location=loc; o.scale=scale; o.rotation_euler=rot
    if not o.material_slots: me.materials.append(None)
    o.material_slots[0].link='OBJECT'; o.material_slots[0].material=m; return o
def ball(p,r,m,s=(1,1,1)): return obj(SPH,m,p,(r*s[0],r*s[1],r*s[2]))
def popped(p,s,rz=0,seed=0):
    r=random.Random(seed)
    for i in range(7):
        d=Vector((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-.7,1))).normalized()*s*(.55 if i else 0)
        obj(LOBES[i%4],BUTTER if i==3 else CORN,Vector(p)+d,(s*r.uniform(.45,.72),)*3,(r.random()*6,r.random()*6,rz))
    ball(Vector(p)+Vector((0,-s*.6,-s*.55)),s*.22,HULL,(1,.5,.7))
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; bg=wd.node_tree.nodes['Background']
bg.inputs['Color'].default_value=(*lin((96,190,240)),1); bg.inputs['Strength'].default_value=.95
def light(loc,e,size,col):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=size; l.color=col
    o=bpy.data.objects.new('l',l); sc.collection.objects.link(o); o.location=loc
    o.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler()
light((-4,-4,7),900,3,(1,.93,.82)); light((5,1,3),300,4,(.8,.9,1)); light((0,5,5),600,2,(1,.82,.6))
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam
cam.data.dof.use_dof=True
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=int(os.environ.get('SPP',48)); sc.cycles.use_denoising=True
sc.cycles.max_bounces=8; sc.cycles.transmission_bounces=8; sc.cycles.transparent_max_bounces=12; sc.render.use_persistent_data=True
sc.render.resolution_x,sc.render.resolution_y=720,1280; sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=-.2
sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=95
def look(pos,tgt,lens,fstop):
    pos,tgt=Vector(pos),Vector(tgt); cam.location=pos; cam.rotation_euler=(tgt-pos).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens; cam.data.dof.focus_distance=(tgt-pos).length; cam.data.dof.aperture_fstop=fstop
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def pan(t):
    obj(PANM,PAN)
    r=random.Random(8)
    for i in range(40):
        x,y=r.uniform(-3.6,3.6),r.uniform(-3.4,3.4); ball((x,y,.02),r.uniform(.08,.4),OIL,(1,1,.18))
    for i in range(26):
        u=(t*1.7+r.random())%1; x,y=r.uniform(-3,3),r.uniform(-2.8,2.8); ball((x,y,.05+u*.12),.03+.05*u,OIL)
def render(f,path):
    t=f/FPS
    for o in list(dyn.objects): bpy.data.objects.remove(o)
    r=random.Random(2); cap=''
    if t<1.5:
        pan(t)
        for i in range(14):
            x,y=r.uniform(-2.8,2.8),r.uniform(-2.2,3.2)
            if x*x+y*y>1: obj(KERNEL,HULL,(x,y,.3),(.42,)*3,(1.45,r.uniform(-.4,.4),r.uniform(0,6)))
        j=math.sin(t*46)*.012*t
        obj(KERNEL,HULL,(j,0,.95),(.78,)*3,(.35,.45+j,.1))
        u=ease(t/1.5); look((2.3-u*1.1,-6.4+u*1.3,4.0-u*.9),(0,0,.8),70,.5)
        cap='Popcorn kyun phatta hai?'
    elif t<3.3:
        u=(t-1.5)/1.8
        sh=Vector((math.sin(t*60),0,math.cos(t*53)))*.02*u*u
        obj(HALF,HULL,sh,(1.6,)*3)
        obj(HALF,STARCH,sh+Vector((0,-.04,0)),(1.44,1.2,1.45))
        heat=ease(u*1.3)
        for i in range(34):
            a,q=r.uniform(0,6.283),math.sqrt(r.random()); x,z=q*math.cos(a)*.62,q*math.sin(a)*.95
            p=sh+Vector((x+math.sin(t*9+i)*.025*(1+heat*3),-.1,z+.05+math.cos(t*8+i)*.025*(1+heat*3)))
            ball(p,r.uniform(.05,.1)*(1+heat*.6),STEAM if r.random()<heat else WATER)
        for k in range(9):
            q=(t*.9+k/9)%1; ball((-1.8+k*.45,.6,-2.7+q*1.1),.07+.1*q,FIRE)
        look((.7-u*.5,-9.6+u*1.6,.8),(0,0,-.2),75,.7)
        cap='Andar paani hota hai...' if u<.45 else 'garam hoke bhaap banta hai'
    else:
        u=t-3.3; pan(t)
        if u<.35:
            s=1+ease(u/.35)*.45
            j=math.sin(t*90)*.05
            obj(KERNEL,HULL,(j,0,1.15),(.8*s,.8*s,.8),(.3,j,.3))
            for k in range(5): ball((math.cos(k*1.3)*.5*s,-.45,1.1+math.sin(k*2.1)*.5),.06,STEAM,(.3,.3,1.8))
            look((.3,-4.8,2.3),(0,0,1.05),70,.6); cap='pressure badhta hai...'
        else:
            v=u-.35; k=1-math.exp(-v*11)
            z=1.1+2.4*v-1.4*v*v
            popped((0,0,z),.2+.62*k*(1+.12*math.exp(-v*6)*math.sin(v*30)),v*2.5,4)
            for i in range(60):
                d=Vector((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-.2,1))).normalized()
                p=Vector((0,0,1.1))+d*(.4+r.uniform(1.2,3.6)*k)+Vector((0,0,-v*v))
                ball(p,r.uniform(.03,.08)*(1-min(1,v)*.4),STEAM if i%3 else HULL)
            for i in range(9):
                x,y=r.uniform(-3,3),r.uniform(-1,3)
                if x*x+y*y>2: popped((x,y,.5+max(0,math.sin(v*5+i))*.6),.32,i,i+20)
            back=ease(v/1.3); look((.6+v*.5,-7.0-back*1.6,2.9+v*.6),(0,0,1.3+v*.8),60,.6); cap='aur... POP!'
    sc.render.filepath=os.path.abspath(path); bpy.ops.render.render(write_still=True)
    im=Image.open(path).convert('RGB'); d=ImageDraw.Draw(im)
    d.text((360,990),cap,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',40),anchor='mm',fill='white',stroke_width=4,stroke_fill=(20,20,30))
    im.save(path,quality=95)
if __name__=='__main__':
    os.makedirs('out',exist_ok=True)
    for f in range(int(sys.argv[1]),N,20): render(f,'out/%05d.jpg'%f)
