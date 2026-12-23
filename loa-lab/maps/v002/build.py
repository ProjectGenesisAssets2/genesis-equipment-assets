import bpy, math, random, os, json, struct, hashlib
from math import sin,cos,pi,sqrt
from mathutils import Vector
from collections import defaultdict
from pathlib import Path
B=bpy; D=B.data; S=B.context.scene; R=random.Random(218); rand=R.uniform
B.ops.wm.read_factory_settings(use_empty=True)
S=B.context.scene
out=Path('out').resolve();out.mkdir(exist_ok=True)
mats={}
def material(k,col,metal=0,em=0,rough=.78):
    m=D.materials.new(k);m.use_nodes=True
    rgb=[int(col[i:i+2],16)/255 for i in (0,2,4)]
    c=tuple(((x+.055)/1.055)**2.4 for x in rgb)+(1,)
    m.diffuse_color=c
    p=m.node_tree.nodes.get('Principled BSDF')
    for name,value in [('Base Color',c),('Roughness',rough),('Metallic',metal),('Emission Color',c),('Emission Strength',em)]:p.inputs[name].default_value=value
    mats[k]=m
for k,col in dict(shale='38434a',rock='52585a',lichen='656e59',earth='485843',peat='333e30',fir='163632',pine='24483d',spruce='305441',trunk='392d2a',wall='676567',slate='4a4b50',edge='998e7e',ash='857e72',pale='a89c81',black='252b38',tile='656263',blue='244d65',red='6d2935',depth='130d20').items():material(k,col)
material('brass','bf8740',.72,0,.34)
for k,c,e in [('A','3beaff',4),('B','ff5728',4),('ember','ffac4d',5),('rift','8b45ff',1.35),('purple','462776',.85)]:material(k,c,0,e)
buf=defaultdict(lambda:[[],[]]);group='Terrain'
def poly(k,v,f):
    vs,fs=buf[group,k];n=len(vs);vs.extend(v);fs.extend(tuple(n+a for a in face) for face in f)
def box(k,x,y,z,w,d,h,a=0):
    c,s=cos(a),sin(a)
    poly(k,[(x+i*c-j*s,y+i*s+j*c,z+t) for t in (0,h) for i,j in ((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def cone(k,x,y,z,r,t,h,n=10,noise=0,dy=1):
    v=[];a=pi/n
    for b,radius in [(0,r),(h,max(.012,t))]:
        for i in range(n):
            ang=a+2*pi*i/n;rr=radius*(1+noise*rand(-.5,.5))
            v.append((x+rr*cos(ang),y+dy*rr*sin(ang),z+b+noise*h*rand(-.14,.14)))
    poly(k,v,[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
def ring(k,x,y,z,r,w,h,n=24):
    for i in range(n):
        a=2*pi*i/n
        box(k,x+r*cos(a),y+r*sin(a),z,w,2*r*math.tan(pi/n)*1.01,h,a)
def tree(x,y,h,z=0):
    cone('trunk',x,y,z,.25,.12,h*.68,6)
    k=R.choice(['fir','pine','spruce'])
    for i in range(5):
        cone(k,x,y,z+h*(.15+.14*i),h*(.22-.028*i),.015,h*(.5-i*.046),9,.55)
def crystal(k,x,y,z,r,h):
    cone(k,x,y,z,.06,r,h*.38,6)
    cone(k,x,y,z+h*.38,r,.02,h*.62,6)
def rock(x,y,z,r,h):
    cone(R.choice(['shale','rock','shale','lichen']),x,y,z,r,r*rand(.4,.86),h,7,.66,rand(.7,1.4))
# Rounded diamond lanes: independent from the nexus plaza to the opposite plaza.
HALF_ROAD=4.2
NEXUS_Y=63
PLAZA_R=11
TOWER_OFFSET=7.6
def lane(i,y):
    a=1.2*max(0,NEXUS_Y-abs(y))
    b=51.0
    h=max(10-abs(a-b),0)/10
    return i*(min(a,b)-h*h*2.5)
def bound(y):
    return max(29,86-abs(y))
def dist_segment(x,y,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]
    t=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy)))
    return math.hypot(x-a[0]-t*dx,y-a[1]-t*dy)
paths={i:[(lane(i,j/4),j/4) for j in range(-252,253)] for i in (-1,0,1)}
def route_dist(i,x,y):
    # Nearest point cannot be outside this longitudinal window if it is close
    # enough to interfere with a road, tower or prop. Full scan for validation.
    return min(dist_segment(x,y,a,b) for a,b in zip(paths[i],paths[i][1:]))
def pathdist(x,y):
    lo=max(0,min(503,int((y+63-12)*4)))
    hi=max(lo+1,min(504,int((y+63+12)*4)+1))
    return min(dist_segment(x,y,paths[i][j],paths[i][j+1]) for i in (-1,0,1) for j in range(lo,hi))
def placement(i,y,s):
    y=s*y
    a=-math.atan(lane(i,y+.5)-lane(i,y-.5))
    # Outside edge for side lanes, mirror the center lane by team.
    d=(i if i else -s)*TOWER_OFFSET
    return lane(i,y)+d*cos(a), y+d*sin(a)
tower_specs=[(i,s,n,placement(i,t,s),2.8*(.8+.07*n)) for i in (-1,0,1) for s in (-1,1) for n,t in enumerate((14,29,44))]
def obstacle(x,y,margin=3):
    return any(math.hypot(x-p,y-q)<r+margin for i,s,n,(p,q),r in tower_specs)
def inside(x,y,r=0):
    return abs(y)+r<=77 and abs(x)+r<=bound(abs(y)+r)
def plateau(side):
    # Tapered, clipped diamond, with space for base fortifications.
    outline=[(-bound(7),side*7),(bound(7),side*7),(29,side*57),(29,side*77),(-29,side*77),(-29,side*57)]
    if side<0:outline.reverse()
    n=len(outline)
    poly('earth',[(x,y,z) for z in (-9,0) for x,y in outline],[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)])
# Validate the design before any export. Tower foundations must clear every lane.
min_tower_gap=min(route_dist(j,x,y)-HALF_ROAD-r for i,s,n,(x,y),r in tower_specs for j in (-1,0,1))
assert min_tower_gap>.25, min_tower_gap
min_pair_gap=min(math.hypot(a[3][0]-b[3][0],a[3][1]-b[3][1])-a[4]-b[4] for n,a in enumerate(tower_specs) for b in tower_specs[n+1:])
assert min_pair_gap>1, min_pair_gap
assert all(inside(x,y,r) for i,s,n,(x,y),r in tower_specs)
assert all(math.hypot(x,y-s*NEXUS_Y)>PLAZA_R+r for i,s,n,(x,y),r in tower_specs)
# Road centerlines must clear one another outside the common plaza.
min_lane_gap=min(route_dist(j,x,y) for i in (-1,0,1) for j in (-1,0,1) if i!=j for x,y in paths[i] if abs(y)<=51.75 and math.hypot(x,y-(63 if y>0 else -63))>=12)
assert min_lane_gap>=2*HALF_ROAD, min_lane_gap
print('LAYOUT_OK',min_tower_gap,min_pair_gap,min_lane_gap)

# Fractured gorge and two plateaus
box('depth',0,0,-12,158,16,1)
for side in [-1,1]:
    plateau(side)
    for j in range(154):
        x=j-77;y=side*rand(7,9)
        rock(x,y,-11,rand(1.3,2.2),rand(9,10.8))
        if pathdist(x,0)>5 and R.random()<.45:
            crystal(R.choice(['purple','rift']),x,y*.68,-8,rand(.3,1),rand(3,6))
    for j in range(480):
        y=side*rand(9,76);x=rand(-bound(y),bound(y))
        if not inside(x,y,1.4) or pathdist(x,y)<6 or math.hypot(x,y-side*63)<12:continue
        r=rand(.25,1.3)
        cone(R.choice(['peat','lichen','earth']),x,y,-.04,r,r*.9,.07,7,.25)
    for j in range(530):
        y=side*rand(10,76);x=rand(-bound(y),bound(y))
        edge=abs(x)>bound(y)-6 or abs(y)>70
        if edge or R.random()<.19:
            r=rand(1,3.6) if edge else rand(.6,2.3)
            if not inside(x,y,1.8*r) or obstacle(x,y,1.8*r+1) or pathdist(x,y)<HALF_ROAD+1.8*r+1 or math.hypot(x,y-side*63)<13+1.8*r:continue
            rock(x,y,-1,r,r*rand(1.3,3.0))
        else:
            h=rand(3,8);r=h*.30
            if not inside(x,y,r) or obstacle(x,y,r+1) or pathdist(x,y)<HALF_ROAD+r+1 or math.hypot(x,y-side*63)<13+r:continue
            tree(x,y,h)
    for i in [-1,1]:
        for j in range(34):
            x=i*rand(12,20);y=side*rand(18,39)
            r=rand(1.5,3.5)
            if not inside(x,y,1.8*r) or pathdist(x,y)<HALF_ROAD+1.8*r+1 or obstacle(x,y,1.8*r+1):continue
            rock(x,y,-1,r,r*rand(1.5,3))
for i in range(200):
    x=rand(-72,72);y=rand(-4,4)
    cone('purple',x,y,-10,rand(.4,3),rand(.4,2),.35,6,.2,.4)
group='Roads'
for i in [-1,0,1]:
    for j in range(-63,63):
        y=j+.5;x=lane(i,y)
        a=-math.atan(lane(i,j+1)-lane(i,j));d=1/cos(a)
        base=.25 if abs(y)<9 else .04
        def course(k,l,r,z,h):
            v=[]
            for top in [z,z+h]:
                for dy,b in [(0,l),(0,r),(1,r),(1,l)]:
                    Y=j+dy;u=-math.atan(lane(i,Y+.5)-lane(i,Y-.5))
                    v.append((lane(i,Y)+b*cos(u),Y+b*sin(u),top))
            poly(k,v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
        course('slate',-4.2,4.2,base-.18,.18)
        for l in range(-3,4):
            course(R.choice(['ash','tile','ash','wall']),l-.49,l+.49,base,.035)
        for side in [-1,1]:
            b=side*3.88
            course('edge',b-.31,b+.31,base,.14)
    x=lane(i,0)
    for s in [-1,1]:
        for y in [-7,0,7]:
            cone('shale',x+3.9*s,y,-11,1.68,1,11.7,8)
            cone('edge',x+3.9*s,y,.64,1,1,.35,8)
            cone('brass',x+3.9*s,y,.99,.72,.45,.33,8)
            crystal('ember',x+3.9*s,y,1.32,.36,1.28)
        for j in range(-9,9):
            box('wall',x+3.95*s,j+.5,.35,.58,.98,.57)
            box('pale',x+3.95*s,j+.5,.92,.72,.98,.13)
    cone('black',x,0,.31,2.65,2.65,.07,12);ring('brass',x,0,.39,2.3,.16,.05,12)
    box('rift',x,0,.4,1.6,1.6,.08,pi/4)
def turret(x,y,s,k,roof):
    for z,r,t,h,m in [(0,2.8,2.5,.5,'edge'),(.5,2.45,2,1,'slate'),(1.5,1.93,1.65,4,'wall'),(5.5,1.7,2.28,.55,'edge'),(6.05,2.3,2.3,.28,'brass'),(6.33,2.32,2.32,.35,roof),(6.68,1.8,1.8,.12,k)]:
        cone(m,x,y,z*s,r*s,t*s,h*s,12)
    for i in range(8):
        a=pi*i/4
        for z,r,w,d,h,m in [(6.6,2,.67,.85,1,'wall'),(1,1.86,.52,.59,3.3,'slate'),(3.2,1.91,.14,.26,1.6,k)]:
            box(m,x+r*s*cos(a),y+r*s*sin(a),z*s,w*s,d*s,h*s,a)
    cone('black',x,y,6.9*s,1.55*s,.7*s,1.7*s,8)
    crystal(k,x,y,8.6*s,.78*s,2.65*s)
data={'lanes':[],'nexuses':{},'towers':[],'validation':{'min_tower_to_road_edge_gap':min_tower_gap,'min_tower_pair_gap':min_pair_gap,'min_lane_center_gap_away_from_plazas':min_lane_gap}}
for i,label in enumerate(['left','center','right'],-1):
    data['lanes'].append(dict(id=label,points=[[round(lane(i,y),4),y] for y in range(-63,64)]))
    for s,k in [(-1,'A'),(1,'B')]:
        for n,(pos,y) in enumerate(zip(['outer','middle','inner'],[14,29,44])):
            x,ty=placement(i,y,s)
            group='Tower_'+k+'_'+label+'_'+pos
            data['towers'].append(dict(id=group,x=round(x,4),y=round(ty,4)))
            turret(x,ty,.8+.07*n,k,'blue' if k=='A' else 'red')
for s,k in [(-1,'A'),(1,'B')]:
    y=s*63;group='Nexus_'+k;data['nexuses'][k]=[0,y]
    cone('slate',0,y,0,11,10,.6,24)
    cone('ash',0,y,.6,9.5,9.5,.23,24)
    ring('brass',0,y,.85,8.3,.28,.1)
    ring(k,0,y,.85,6.2,.18,.13)
    for i in range(8):
        a=2*pi*i/8
        x1,y1=4.5*cos(a),y+4.5*sin(a)
        cone('black',x1,y1,.8,1,.65,4.5,8)
        cone('brass',x1,y1,5.3,.78,0,2.8,8)
    cone('black',0,y,.84,3.88,3,2,12)
    cone('brass',0,y,2.84,3.1,3.3,.4,12)
    crystal(k,0,y,3.24,2.65,12)
    for i in [-1,1]:
        cone('slate',i*10,y+s*5,0,2.2,1.7,5,8)
        cone('blue' if k=='A' else 'red',i*10,y+s*5,5,2.2,.05,6,8)
        box('slate',i*6,y+s*7,0,12,2,4)
        for j in range(8):box('edge',i*(j*1.5+.75),y+s*7,4,.85,2,1)
        for j in range(4):
            cone('slate',i*(14+4*j),y+s*4,0,2.6,2.2,5+j%2,8)
            cone('blue' if k=='A' else 'red',i*(14+4*j),y+s*4,5+j%2,2.6,0,6,8)
assert len(data['towers'])==len({t['id'] for t in data['towers']})==18
for j in range(3):
    for n in range(3):
        t,u=data['towers'][6*j+n],data['towers'][6*(2-j)+3+n]
        assert abs(t['x']+u['x'])<.001 and abs(t['y']+u['y'])<.001
assert all(l['points'][0]==[0,-63] and l['points'][-1]==[0,63] for l in data['lanes'])
(out/'layout.json').write_text(json.dumps(data,indent=1))
roots={}
for (g,k),(vs,fs) in buf.items():
    if g not in roots:
        root=D.objects.new(g,None);S.collection.objects.link(root);roots[g]=root
    mesh=D.meshes.new(g+'_'+k);mesh.from_pydata(vs,[],fs);mesh.update()
    obj=D.objects.new(mesh.name,mesh);S.collection.objects.link(obj);obj.parent=roots[g];mesh.materials.append(mats[k])
B.ops.object.select_all(action='SELECT')
B.ops.export_scene.fbx(filepath=str(out/'Abyss.fbx'),use_selection=True,add_leaf_bones=False,bake_anim=False,axis_forward='-Z',axis_up='Y')
B.ops.export_scene.gltf(filepath=str(out/'Abyss.glb'),export_format='GLB',use_selection=True)
raw=(out/'Abyss.glb').read_bytes()
assert struct.unpack_from('<4sII',raw)==(b'glTF',2,len(raw))
doc=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
assert set(roots)<={n.get('name') for n in doc['nodes']}
tri=sum(doc['accessors'][p['indices']]['count']//3 for m in doc['meshes'] for p in m['primitives'])
print('MAP_OK',len(roots),tri,len(raw))
world=S.world=D.worlds.new('Dusk');world.use_nodes=True
hdri=world.node_tree.nodes.new('ShaderNodeTexEnvironment')
hdri.image=D.images.load(str(Path('sky.hdr').resolve()))
assert hdri.image.is_float
bg=world.node_tree.nodes['Background'];world.node_tree.links.new(hdri.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.45
def light(x,y,z,e,c,r):
    l=D.lights.new('Light','POINT');l.energy=e;l.color=c;l.shadow_soft_size=r
    ob=D.objects.new('Light',l);S.collection.objects.link(ob);ob.location=(x,y,z)
for x in range(-70,71,10):light(x,0,-3,1900,(.38,.048,1),3)
for s in [-1,1]:
    light(0,63*s,8,3800,(1,.09,.015) if s==1 else (.02,.65,1),4)
    for i in [-1,0,1]:light(lane(i,0),s*7,3,400,(1,.38,.07),2)
sun=D.lights.new('Sun','SUN');sun.energy=2.4;sun.color=(1,.76,.52);sun.angle=.13
ob=D.objects.new('Sun',sun);S.collection.objects.link(ob);ob.rotation_euler=(.63,-.72,-.45)
cam=D.objects.new('Survey',D.cameras.new('Survey'));S.collection.objects.link(cam);S.camera=cam;cam.data.type='ORTHO';cam.data.clip_end=900
S.render.engine='CYCLES';S.cycles.samples=16;S.cycles.use_denoising=True;S.cycles.max_bounces=3
S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG'
S.view_settings.look='AgX - Medium High Contrast'
for name,w,h,scale,loc,target in [('plan',1440,1440,164,(0,0,220),(0,0,0)),('vista',1440,1200,170,(145,-180,210),(0,0,2)),('bridge',1200,800,48,(43,-39,38),(51,0,1))]:
    cam.data.ortho_scale=scale;cam.location=loc;cam.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if name=='plan':cam.rotation_euler=(0,0,pi/4)
    S.render.resolution_x=w;S.render.resolution_y=h;S.render.filepath=str(out/(name+'.png'))
    B.ops.render.render(write_still=True)

# Save the editable Blender source with packed HDRI and the review camera.
hdri.image.pack()
B.ops.wm.save_as_mainfile(filepath=str(out/'Abyss.blend'))
