import bpy, bmesh, math, random, os, sys
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw
import cake
cake.INTRO, cake.DUR = 2.4, 2.6
INTRO,DUR,FPS,S=2.4,2.6,24,cake.S
def total(): return INTRO+DUR*(len(S)-1)+1.2

bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def lin(c): return tuple((v/255)**2.2 for v in c)
MATS={}
def mat(name,col,rough=.45,metal=0,trans=0,emit=0,bump=0,scale=30,sss=0,coat=0,vor=None,col2=None):
    if name in MATS: return MATS[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; L=nt.links.new
    b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*lin(col),1); b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal; b.inputs['Transmission Weight'].default_value=trans
    b.inputs['Coat Weight'].default_value=coat
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Scale'].default_value=.08
    if emit:
        b.inputs['Emission Color'].default_value=(*lin(col),1); b.inputs['Emission Strength'].default_value=emit
    tc=nt.nodes.new('ShaderNodeNewGeometry')
    h=None
    if vor:
        v=nt.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=scale
        if vor=='edge': v.feature='DISTANCE_TO_EDGE'
        L(tc.outputs['Position'],v.inputs['Vector'])
        r=nt.nodes.new('ShaderNodeValToRGB')
        e=r.color_ramp.elements; e[0].position=.03 if vor=='edge' else .18; e[1].position=.12 if vor=='edge' else .42
        e[0].color=(*lin(col2),1); e[1].color=(*lin(col),1)
        L(v.outputs['Distance'],r.inputs['Fac']); L(r.outputs['Color'],b.inputs['Base Color']); h=v.outputs['Distance']
    if bump:
        if h is None:
            n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=6
            L(tc.outputs['Position'],n.inputs['Vector']); h=n.outputs['Fac']
        bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.06
        L(h,bp.inputs['Height']); L(bp.outputs['Normal'],b.inputs['Normal'])
    MATS[name]=m; return m

dyn=bpy.data.collections.new('dyn'); sc.collection.children.link(dyn)
def add(mesh,m,loc=(0,0,0),rot=(0,0,0),scale=(1,1,1),bevel=0,smooth=False):
    o=bpy.data.objects.new('o',mesh); dyn.objects.link(o)
    o.location=loc; o.rotation_euler=rot; o.scale=scale
    if not o.material_slots: mesh.materials.append(None)
    o.material_slots[0].link='OBJECT'; o.material_slots[0].material=m
    if bevel:
        md=o.modifiers.new('b','BEVEL'); md.width=bevel; md.segments=4
        for p in mesh.polygons: p.use_smooth=True
    if smooth:
        for p in mesh.polygons: p.use_smooth=True
    return o
def mk(name,fn):
    me=bpy.data.meshes.new(name); bm=bmesh.new(); fn(bm); bm.to_mesh(me); bm.free(); me.use_fake_user=True; return me
SPH=mk('s',lambda bm: bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1))
LOW=mk('l',lambda bm: bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1))
CYL=mk('c',lambda bm: bmesh.ops.create_cone(bm,cap_ends=True,segments=24,radius1=1,radius2=1,depth=1))
for p in SPH.polygons: p.use_smooth=True
BOXES={}
def box(x0,x1,y0,y1,z0,z1,m,bev=.03,off=(0,0,0),rot=(0,0,0)):
    sx,sy,sz=x1-x0,y1-y0,z1-z0
    key=(round(sx,3),round(sy,3),round(sz,3))
    if key not in BOXES:
        def f(bm):
            bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=key,verts=bm.verts)
        BOXES[key]=mk('b',f)
    return add(BOXES[key],m,((x0+x1)/2+off[0],(y0+y1)/2+off[1],(z0+z1)/2+off[2]),rot,bevel=min(bev,min(key)*.3))
def ball(p,r,m,low=False): return add(LOW if low else SPH,m,p,scale=(r,r,r))
def rod(a,b,r,m):
    a,b=Vector(a),Vector(b); v=b-a
    o=add(CYL,m,(a+b)/2,scale=(r,r,v.length)); o.rotation_euler=v.to_track_quat('Z','Y').to_euler(); return o
def torus(p,R,r,m,rot=(0,0,0)):
    key=('t',round(R,3),round(r,3))
    if key not in BOXES:
        def f(bm):
            n,k=48,8
            vs=[[bm.verts.new(((R+r*math.cos(j/k*6.283))*math.cos(i/n*6.283),(R+r*math.cos(j/k*6.283))*math.sin(i/n*6.283),r*math.sin(j/k*6.283))) for j in range(k)] for i in range(n)]
            for i in range(n):
                for j in range(k): bm.faces.new((vs[i][j],vs[(i+1)%n][j],vs[(i+1)%n][(j+1)%k],vs[i][(j+1)%k]))
        BOXES[key]=mk('t',f)
    return add(BOXES[key],m,p,rot,smooth=True)

A=.7
def inside(x,y,x0,x1,y0,y1,pad=.04): return x0+pad<x<x1-pad and y0+pad<y<y1-pad
def block(look,x0,x1,y0,y1,off,topper):
    ox,oy,oz=off
    def B(z0,z1,m,bev=.03,grow=0): box(x0-grow,x1+grow,y0-grow,y1+grow,z0,z1,m,bev,off)
    def pt(x,y,z): return (x+ox,y+oy,z+oz)
    r=random.Random(4)
    if look=='cake':
        sp=mat('spg',(240,180,85),.75,bump=1,scale=22,sss=.1,vor='f1',col2=(185,115,40))
        cr=mat('crm',(255,243,222),.35,sss=.3,bump=.25,scale=8)
        fr=mat('frost',(255,95,150),.18,coat=.6,sss=.1,bump=.12,scale=5)
        for z0,z1,m,g in ((0,.3,sp,0),(.3,.4,cr,.012),(.4,.68,sp,0),(.68,.78,cr,.012),(.78,1.06,sp,0),(1.06,1.2,fr,.02)): B(z0,z1,m,.035,g)
        for i in range(36):
            a=-A+(i%9+.5)*2*A/9+r.uniform(-.03,.03); side=i//9; L=r.uniform(.08,.3)
            x,y=[(a,-A),(a,A),(-A,a),(A,a)][side]
            if x0-.01<=x<=x1+.01 and y0-.01<=y<=y1+.01:
                rod(pt(x,y,1.1),pt(x,y,1.1-L),.038,fr); ball(pt(x,y,1.1-L),.048,fr)
        cols=[(255,220,60),(70,180,255),(110,230,120),(255,255,255),(170,110,255)]
        for i in range(90):
            x,y,c=r.uniform(-A,A),r.uniform(-A,A),r.randrange(5); a=r.uniform(0,3.14)
            if inside(x,y,x0,x1,y0,y1) and not (topper and x*x+y*y<.05):
                rod(pt(x-.035*math.cos(a),y-.035*math.sin(a),1.215),pt(x+.035*math.cos(a),y+.035*math.sin(a),1.215),.013,mat('sp%d'%c,cols[c],.3))
        if topper:
            ball(pt(0,0,1.36),.17,mat('cherry',(190,8,35),.08,coat=1,sss=.15))
            rod(pt(0,0,1.5),pt(.07,.02,1.72),.014,mat('stem',(80,110,35),.5))
    elif look=='sponge':
        B(0,1.2,mat('sp2',(245,188,92),.7,bump=1,scale=7,sss=.15,vor='f1',col2=(160,95,30)),.07)
        for i in range(260):
            f=r.randrange(3); u,v=r.uniform(-A,A),r.uniform(0,1.2); s=r.uniform(.015,.05)
            p=[(u,v*1.17-A,1.2),(u,-A,v),(A,u,v)][f]
            if x0<=p[0]<=x1+.001 and y0-.001<=p[1]<=y1 : ball(pt(*p),s,mat('hole',(150,88,30),.9),True)
    elif look=='crumb':
        B(0,1.2,mat('cr2',(250,215,140),.35,bump=1,scale=6,sss=.2,vor='edge',col2=(170,110,45),coat=.3),.05)
    elif look in ('starch','rings'):
        glass=mat('gl_'+look,(255,244,214) if look=='starch' else (205,235,250),.06,trans=.92,coat=.5)
        B(0,1.2,glass,.06)
        cx,cz=(x0+x1)/2,.6
        if look=='starch':
            for i in range(26):
                x,y,z,s=r.uniform(-A,A),r.uniform(-A,A),r.uniform(.18,1.02),r.uniform(.09,.19)
                if inside(x,y,x0,x1,y0,y1,s*.7): ball(pt(x,y,z),s,mat('gran',(250,238,205),.3,sss=.3))
        else:
            rr=min(.55,(x1-x0)/2-.06,(y1-y0)/2-.06)
            for i in range(6):
                torus(pt(cx,(y0+y1)/2,cz),max(.04,rr*(1-i*.16)),.022,mat('rg%d'%(i%2),(240,225,190) if i%2 else (90,150,200),.3),(math.radians(70),0,.5))
    elif look=='crystal':
        a,b=mat('cy1',(120,190,255),.15,metal=.3,coat=1),mat('cy2',(225,240,255),.2,coat=1)
        for i in range(12):
            for j in range(12):
                for k in range(10):
                    x,y,z=-A+(i+.5)*2*A/12,-A+(j+.5)*2*A/12,(k+.5)*.12
                    if inside(x,y,x0,x1,y0,y1,0) and (i in (0,11) or j in (0,11) or k in (0,9) or i==5 or i==6 or j==5 or j==6): ball(pt(x,y,z),.054,b if k%3==0 else a)
KNIFE=None
def knife(z,axis):
    def f(bm):
        pts=[(-.95,.34),(.8,.34),(1.08,.13),(.88,0),(-.95,0)]
        vs=[bm.verts.new((u,0,v)) for u,v in pts]
        fc=bm.faces.new(vs); ex=bmesh.ops.extrude_face_region(bm,geom=[fc])
        for v in [e for e in ex['geom'] if isinstance(e,bmesh.types.BMVert)]: v.co.y+=.035
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    global KNIFE
    if KNIFE is None: KNIFE=mk('k',f)
    rot=(0,0,math.radians(90) if axis==0 else 0)
    o=add(KNIFE,mat('steel',(215,220,228),.22,metal=1,bump=.03,scale=90),(0,0,z),rot)
    md=o.modifiers.new('b','BEVEL'); md.width=.008; md.segments=2
    d=Vector((0,-1,0)) if axis==0 else Vector((-1,0,0))
    rod(d*.93+Vector((0,0,z+.2)),d*1.55+Vector((0,0,z+.2)),.085,mat('wood',(70,38,22),.35,coat=.5,bump=.2,scale=14))

def wire():
    m=mat('wire',(170,205,255),.2,emit=1.2)
    v=[Vector((x,y,z)) for x in (-A,A) for y in (-A,A) for z in (0,1.2)]
    for i in range(8):
        for j in (1,2,4):
            if not i&j: rod(v[i],v[i|j],.009,m)
def micro(look,t,chopq):
    r=random.Random(3); c=Vector((0,0,.6)); wire()
    red,grey,white,blue=mat('ar',(230,55,55),.2,coat=1),mat('ag',(85,90,105),.25,coat=1),mat('aw',(225,230,240),.2,coat=1),mat('ab',(60,125,240),.2,coat=1)
    if look=='helix':
        for k,ph in enumerate((0,math.pi)):
            prev=None
            for i in range(24):
                a=i*.5+t*1.5+ph; p=c+Vector((.33*math.cos(a),.33*math.sin(a),-.55+i*.048))
                ball(p,.085,red if i%3==0 else grey if i%3==1 else white)
                if prev: rod(prev,p,.022,white)
                prev=p
    elif look=='sugar':
        rot=Matrix.Rotation(t*.7,4,'Z')@Matrix.Rotation(.5,4,'X')
        pts=[c+rot@Vector((.36*math.cos(i*1.047),.36*math.sin(i*1.047),.08*(-1)**i)) for i in range(6)]
        for i,p in enumerate(pts):
            rod(p,pts[(i+1)%6],.035,white); q=c+(p-c)*1.65
            rod(p,q,.028,white); ball(p,.13,red if i==0 else grey); ball(q,.095,red); ball(q+(q-c)*.25,.055,white)
    elif look=='atom':
        e=mat('el',(110,200,255),.5,emit=4)
        for i in range(1100):
            d=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized()
            rad=abs(r.gauss(0,.27))+.02
            p=Matrix.Rotation(t*.5/(rad+.3),4,'Z')@(d*rad)
            ball(c+p,.0085,e,True)
        ball(c,.035,mat('core',(255,190,70),.4,emit=9))
    elif look=='empty':
        ball(c,.022,mat('core',(255,190,70),.4,emit=9))
    elif look=='nucleus':
        for i in range(12):
            z=1-2*(i+.5)/12; a=i*2.399+t*.8; q=math.sqrt(1-z*z)
            ball(c+Vector((q*math.cos(a),q*math.sin(a),z))*.25,.16,red if i%2 else blue)
    elif look=='quark':
        pts=[c+Vector((.34*math.cos(t*1.8+k*2.094),.34*math.sin(t*1.8+k*2.094),.14*math.sin(t*3+k*2))) for k in range(3)]
        glu=mat('glu',(255,215,110),.4,emit=3)
        for k,m in enumerate((red,mat('gq',(60,200,100),.2,coat=1),blue)):
            a,b=pts[k],pts[(k+1)%3]; ball(a,.14,m)
            seq=[a.lerp(b,i/30)+Vector((0,0,.05*math.sin(i*1.9+t*9))) for i in range(31)]
            for u,v in zip(seq,seq[1:]): rod(u,v,.012,glu)
    elif look=='dot': ball(c,.04+.006*math.sin(t*6),mat('dt',(255,90,140),.4,emit=7))
    elif look=='foam':
        cols=[(255,110,110),(255,200,70),(110,200,255),(190,120,255)]
        for i in range(150):
            p=c+Vector((r.uniform(-.55,.55),r.uniform(-.55,.55),r.uniform(-.48,.48)))
            torus(p,r.choice((.05,.08,.12)),.006,mat('fm%d'%(i%4),cols[i%4],.3,emit=3),(r.random()*3+t*r.uniform(-2,2),r.random()*3+t,0))

floor_m=bpy.data.materials.new('floor'); floor_m.use_nodes=True
me=mk('fl',lambda bm: bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=60))
fl=bpy.data.objects.new('floor',me); sc.collection.objects.link(fl); me.materials.append(floor_m); fl.location.z=-.002
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; bg=wd.node_tree.nodes['Background']
def light(loc,e,size,col):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=size; l.color=col
    o=bpy.data.objects.new('l',l); sc.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector((0,0,.6))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
light((-3,-2.5,4.5),230,1.6,(1,.94,.86)); light((4,-1,2),70,3,(.72,.82,1)); light((0,3.5,3),180,1.2,(1,.8,.7))
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam
cam.data.lens=58; cam.data.dof.use_dof=True; cam.data.dof.aperture_fstop=.45
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=int(os.environ.get('SPP',28)); sc.cycles.use_denoising=True
sc.cycles.max_bounces=6; sc.cycles.transmission_bounces=6; sc.render.use_persistent_data=True
sc.render.resolution_x,sc.render.resolution_y=720,1280
sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=-.15
sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=95

def render(f,path):
    t=f/FPS
    i=0 if t<INTRO else min(len(S)-1,1+int((t-INTRO)/DUR))
    lt=t if i==0 else t-INTRO-(i-1)*DUR
    n0,label,look,col=S[i]; prev=S[i-1][0] if i else 0
    n=0 if i==0 else int(prev+(n0-prev)*min(1,lt/(DUR*.6)))
    for o in list(dyn.objects): bpy.data.objects.remove(o)
    floor_m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*lin(col),1)
    floor_m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.6
    bg.inputs['Color'].default_value=(*lin(col),1); bg.inputs['Strength'].default_value=.8
    cl=1.1; u=(lt%cl)/cl; axis=int(t/cl)%2; z,sep,grow=cake.chop(u)
    cutting=lt<DUR-.25 and look!='foam'
    if not cutting: z,sep,grow=9,0,0
    zk=z+.35 if z<2 else 9
    if look in ('cake','sponge','crumb','starch','rings','crystal'):
        top=i<=1
        if sep==0: block(look,-A,A,-A,A,(0,0,0),top)
        else:
            k=A*grow
            if axis==0:
                block(look,-A,k,-A,A,(0,0,0),False)
                if grow<.45: block(look,0,A,-A,A,(sep*.8+grow*7,0,0),False)
            else:
                block(look,-A,A,-k,A,(0,0,0),False)
                if grow<.45: block(look,-A,A,-A,0,(0,-sep*.8-grow*7,0),False)
    else: micro(look,t,sep)
    if zk<3: knife(zk,axis)
    push=1-.07*min(1,lt/DUR)
    tgt=Vector((0,0,.95)); pos=tgt+Vector((3.9,-5.0,3.3))*push*1.04
    cam.location=pos; cam.rotation_euler=(tgt-pos).to_track_quat('-Z','Y').to_euler()
    cam.data.dof.focus_distance=(Vector((0,0,.65))-pos).length-.3
    sc.render.filepath=os.path.abspath(path); bpy.ops.render.render(write_still=True)
    im=Image.open(path).convert('RGB'); d=ImageDraw.Draw(im); white=(255,255,255); txt=cake.txt
    if i==0:
        txt(d,170,'CUT A CAKE IN HALF',54,white); txt(d,240,'again and again...',34,white)
        txt(d,320,'Which cut leaves ONE ATOM?',40,(255,214,70))
    else:
        hot=look in ('atom','foam'); gold=(255,214,70)
        txt(d,130,str(n),96,gold if hot else white); txt(d,200,'C U T S',24,(230,230,240))
        txt(d,258,label,40 if len(label)<26 else 34,white); txt(d,320,cake.size(n),54,gold if hot else (255,175,200))
        if look=='foam': txt(d,378,'Known physics stops here',30,white); txt(d,1150,'Did you guess 91?',40,gold)
    im.save(path,quality=95)

if __name__=='__main__':
    os.makedirs('out',exist_ok=True)
    N=int(total()*FPS)
    if sys.argv[1]=='test':
        for j,f in enumerate(int(x) for x in sys.argv[2:]): render(f,'out/t%d.jpg'%j)
    else:
        for f in range(int(sys.argv[1]),N,20): render(f,'out/%05d.jpg'%f)
