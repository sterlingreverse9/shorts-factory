import bpy, math, os, subprocess, wave, array, random
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
from faster_whisper import WhisperModel

random.seed(1)
FPS = 12
os.makedirs('frames', exist_ok=True)
subprocess.run(['ffmpeg','-y','-i','voice.mp3','-ac','1','-ar','12000','voice.wav'], check=True)
w = wave.open('voice.wav')
sm = array.array('h', w.readframes(w.getnframes()))
DUR = len(sm) / 12000
N = int(DUR * FPS) + 6
step = 12000 // FPS
amp = [sum(abs(x) for x in sm[i*step:(i+1)*step]) / step for i in range(N)]
peak = max(amp) or 1

# (hindi word count, caption, speaker, shot)
SEG = [(4,'DO DOST, EK MACHHAR...','n','wide'), (4,'AUR KAATEGA SIRF TU!','n','a'),
 (3,'HMM, MENU DIKHAO','m','mos'), (5,'YE ZYADA SAANS CHHOD RAHA HAI','m','a'), (2,'CO2, MAST!','m','mos'),
 (11,'SAANS + GARMI + SKIN KI SMELL = TARGET','n','a'), (4,'TOH MAIN NAHA LOON?','a','a'),
 (9,'NAHA LE, SKIN KI KHUSHBOO TOH RAHEGI','m','mos'), (2,'VIP CUSTOMER!','m','vip'),
 (6,'KAATTI SIRF FEMALE HAI','n','mom'), (4,'BACHCHON KE LIYE, BETA','m','mom'),
 (10,'AB BATA, KAATEGA KISKO?','n','wide')]
words = [x for s in WhisperModel('small', compute_type='int8').transcribe('voice.wav', language='hi', word_timestamps=True)[0] for x in s.words]
total = sum(s[0] for s in SEG)
starts, c = [], 0
for s in SEG:
    i = min(len(words)-1, round(c / total * len(words)))
    starts.append(words[i].start if c else 0.0)
    c += s[0]

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mat(name, col, rough=0.6, emit=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough
    if emit:
        b.inputs['Emission Color'].default_value = (*col, 1)
        b.inputs['Emission Strength'].default_value = emit
    return m

skin = mat('skin',(0.55,0.27,0.13)); black = mat('black',(0.01,0.01,0.01),0.3); white = mat('white',(0.9,0.9,0.9),0.3)
red = mat('red',(0.7,0.03,0.02)); blue = mat('blue',(0.02,0.18,0.65)); yellow = mat('yellow',(0.95,0.55,0.02))
wall = mat('wall',(0.05,0.28,0.32),0.9); floor = mat('floor',(0.3,0.13,0.05)); gold = mat('gold',(1,0.65,0.05),0.2,0.6)
bodym = mat('mos',(0.09,0.07,0.09),0.35); wing = mat('wing',(0.6,0.8,1),0.1); gas = mat('gas',(0.3,1,0.35),0.4,1.2); pink = mat('pink',(1,0.1,0.35))
wing.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.4

def empty(loc, parent=None):
    o = bpy.data.objects.new('e', None); sc.collection.objects.link(o); o.location = loc; o.parent = parent; return o

def obj(kind, loc, scale, m, parent=None, rot=(0,0,0)):
    if kind == 's': bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12)
    elif kind == 'c': bpy.ops.mesh.primitive_cylinder_add(vertices=20)
    elif kind == 'k': bpy.ops.mesh.primitive_cone_add(vertices=16)
    else: bpy.ops.mesh.primitive_cube_add()
    o = bpy.context.object
    o.location = loc; o.scale = scale; o.rotation_euler = rot; o.parent = parent
    o.data.materials.append(m)
    if kind in 'sc':
        for p in o.data.polygons: p.use_smooth = kind == 's'
    else:
        b = o.modifiers.new('b','BEVEL'); b.width = 0.08; b.segments = 3
    return o

obj('b',(0,2.4,3),(8,0.1,5),wall); obj('b',(0,0,-0.2),(8,5,0.2),floor)
obj('b',(-1.9,2.25,4.2),(0.8,0.05,0.9),mat('night',(0.01,0.02,0.12),1)); obj('s',(-1.55,2.15,4.6),(0.22,0.05,0.22),mat('moon',(1,0.95,0.6),1,2))
obj('b',(1.9,2.2,3.8),(0.75,0.06,0.55),yellow); obj('b',(0,1.7,0.55),(2.8,0.6,0.35),red)

def friend(x, shirt):
    r = empty((x,0,0))
    obj('s',(0,0,1.15),(0.55,0.42,0.8),shirt,r)
    for s in (-1,1):
        obj('c',(s*0.23,0,0.3),(0.15,0.15,0.35),black,r)
        obj('c',(s*0.6,0,1.25),(0.1,0.1,0.5),skin,r,(0,s*-0.5,0))
    h = empty((0,0,2.45),r)
    obj('s',(0,0,0),(0.68,0.62,0.66),skin,h)
    obj('s',(0,0.08,0.3),(0.72,0.64,0.45),black,h)
    eyes, brows = [], []
    for s in (-1,1):
        eyes.append(obj('s',(s*0.24,-0.55,0.05),(0.18,0.12,0.2),white,h))
        obj('s',(s*0.23,-0.67,0.04),(0.07,0.04,0.08),black,h)
        brows.append(obj('b',(s*0.25,-0.64,0.31),(0.15,0.03,0.035),black,h))
    obj('s',(0,-0.63,-0.11),(0.1,0.1,0.09),skin,h)
    mouth = obj('s',(0,-0.58,-0.33),(0.17,0.07,0.05),black,h)
    return r, h, mouth, brows

A = friend(-1.05, blue); B = friend(1.05, yellow)

def mosquito(scale, female=False):
    r = empty((0,-0.6,3.6)); r.scale = (scale,)*3
    obj('s',(0.45,0,-0.08),(0.55,0.25,0.25),bodym,r,(0,0.3,0))
    for i in range(3): obj('s',(0.3+i*0.22,0,-0.04-i*0.07),(0.05,0.26,0.26),white,r,(0,0.3,0))
    obj('s',(-0.15,0,0.05),(0.3,0.3,0.3),bodym,r); obj('s',(-0.52,0,0.15),(0.3,0.3,0.3),bodym,r)
    for s in (-1,1):
        obj('s',(-0.6,s*0.15-0.12,0.23),(0.15,0.15,0.17),white,r); obj('s',(-0.7,s*0.15-0.2,0.23),(0.07,0.07,0.08),red,r)
        for i in range(3): obj('c',(-0.2+i*0.25,s*0.22,-0.4),(0.025,0.025,0.3),black,r,(s*0.4,0.3-i*0.3,0))
    obj('k',(-0.9,0,-0.05),(0.06,0.06,0.35),red,r,(0,math.radians(-115),0))
    wings = [obj('s',(0.05,s*0.45,0.45),(0.28,0.55,0.03),wing,r) for s in (-1,1)]
    if female:
        for s in (-1,1): obj('k',(-0.5+s*0.14,-0.1,0.55),(0.13,0.13,0.14),pink,r,(0,s*-1.57,0))
        obj('s',(-0.5,-0.1,0.55),(0.07,0.07,0.07),pink,r)
    return r, wings

M = mosquito(0.9)
MOM = mosquito(1.0, True)
kids = [mosquito(0.3) for _ in range(3)]
crown = empty((0,0,3.45), A[0])
obj('c',(0,0,0),(0.35,0.35,0.12),gold,crown)
for i in range(6):
    a = i*math.pi/3
    obj('k',(0.28*math.cos(a),0.28*math.sin(a),0.27),(0.1,0.1,0.18),gold,crown)
puffs = [obj('s',(0,0,0),(0.1,0.1,0.1),gas) for _ in range(9)]

cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 50
def light(loc, energy, size, col):
    l = bpy.data.lights.new('l','AREA'); l.energy = energy; l.size = size; l.color = col
    o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0,0,2))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
light((-3,-4,6),450,3,(1,0.93,0.82)); light((4,-2,3),180,3,(0.6,0.75,1)); light((1,1.5,5),150,1,(1,0.6,0.3))
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True
wd.node_tree.nodes['Background'].inputs['Color'].default_value = (0.25,0.3,0.45,1)
wd.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.6

sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 10; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y = 540, 960

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def caption(path, text, t):
    im = Image.open(path).convert('RGB'); d = ImageDraw.Draw(im)
    size = 46 if t > 0.12 else 54
    f = ImageFont.truetype(FONT, size)
    lines, cur = [], ''
    for wd_ in text.split():
        test = (cur+' '+wd_).strip()
        if d.textlength(test, font=f) > 470 and cur: lines.append(cur); cur = wd_
        else: cur = test
    lines.append(cur)
    y = 660
    for ln in lines:
        d.text((270,y), ln, font=f, anchor='ma', fill=(255,225,30), stroke_width=5, stroke_fill=(0,0,0)); y += size+10
    im.save(path)

SHOTS = {'wide':((0,-12.5,3.3),(0,0,2.4)), 'a':((-0.55,-7.6,2.9),(-0.8,0,2.55)), 'mos':((0.2,-6.2,3.8),(0,-0.5,3.45)),
         'vip':((-1.05,-7.5,3.1),(-1.05,0,2.9)), 'mom':((0,-7.8,3.4),(0,-0.5,3.2))}

for f in range(N):
    t = f / FPS
    k = max(i for i, s in enumerate(starts) if s <= t)
    _, text, who, shot = SEG[k]
    lt = t - starts[k]
    talk = amp[f] / peak
    pos, tgt = map(Vector, SHOTS[shot])
    pos.y += max(0, 0.9 - lt*3) + min(lt,4)*-0.12
    cam.location = pos
    cam.rotation_euler = (tgt-pos).to_track_quat('-Z','Y').to_euler()
    for i, F in enumerate((A,B)):
        r, h, mouth, brows = F
        r.location.z = abs(math.sin(t*4+i))*0.03
        h.rotation_euler = (0, math.sin(t*2+i*2)*0.06, 0)
        mouth.scale = (0.17, 0.07, 0.04 + (talk*0.18 if who == 'a' and i == 0 else 0.02))
        scared = i == 0 and k in (1,3,5,8,11)
        for j, br in enumerate(brows):
            br.rotation_euler = (0, (-0.4 if j == 0 else 0.4) if scared else 0, 0)
        if scared: r.location.x = -1.05 + math.sin(t*30)*0.025
        else: r.location.x = -1.05 if i == 0 else 1.05
    mom = shot == 'mom'
    wide = shot == 'wide'
    if wide: mp = Vector((math.sin(t*3)*1.3, -0.7, 3.8+math.sin(t*5)*0.2))
    elif shot == 'a': mp = Vector((-0.2+math.sin(t*4)*0.25, -0.9, 3.25+math.sin(t*7)*0.1))
    else: mp = Vector((0.1, -0.6, 3.45+math.sin(t*6)*0.08))
    if k == 1: mp = Vector((0.5,-0.9,3.5)).lerp(Vector((-0.45,-0.9,2.7)), min(1,lt*1.5))
    M[0].location = mp if not mom else Vector((0,0,-9))
    M[0].scale = (0.9+ (talk*0.12 if who == 'm' else 0),)*3
    M[0].rotation_euler = (0, math.sin(t*5)*0.12, 0 if mp.x >= M[0].location.x and k != 4 else 0.2)
    MOM[0].location = Vector((0.1,-0.6,3.5+math.sin(t*6)*0.08)) if mom else Vector((0,0,-9))
    for i, (r, wg) in enumerate(kids):
        r.location = Vector((math.cos(t*4+i*2.1)*0.9, -0.9, 2.75+math.sin(t*5+i*2)*0.2)) if mom and k == 10 else Vector((0,0,-9))
    for r, wg in [M, MOM] + kids:
        for j, o in enumerate(wg):
            o.rotation_euler = ((1 if j else -1) * (0.9 if f % 2 else -0.3), 0, 0)
    crown.location.z = 3.45 + max(0, 0.6-lt)*3 if shot == 'vip' else -20
    for i, p in enumerate(puffs):
        u = (t*0.8 + i/9) % 1
        show = k in (3,4,5)
        p.location = (-0.9+u*1.1+math.sin(i*3)*0.15, -0.8, 2.15+u*1.1) if show else (0,0,-9)
        p.scale = (0.04+u*0.12,)*3
    path = 'frames/%04d.png' % f
    sc.render.filepath = os.path.abspath(path)
    bpy.ops.render.render(write_still=True)
    caption(path, text, lt)

subprocess.run(['ffmpeg','-y','-framerate',str(FPS),'-i','frames/%04d.png','-i','voice.mp3','-vf','scale=1080:1920:flags=lanczos,fps=24',
                '-c:v','libx264','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','short.mp4'], check=True)
subprocess.run(['ffmpeg','-y','-i','short.mp4','-vf','fps=1/2.5,scale=216:384,tile=4x3','-frames:v','1','sheet.jpg'], check=True)
