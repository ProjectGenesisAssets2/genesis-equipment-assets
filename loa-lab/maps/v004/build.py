import bpy, math, random, os, json, struct, hashlib
from math import sin,cos,pi,sqrt
from mathutils import Vector
from mathutils.noise import noise_vector, fractal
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
# Blender look-development: world-space procedural weathering, not yet baked for Unity.
material('dirt','6c6250')
material('moss','4a5934')
material('leaf','35513a')
material('deadleaf','63432f')
material('water','242e38',.18,0,.29)
def surface(k,scale,variation,bump_dist,rough_min,rough_max):
    m=mats[k];nt=m.node_tree;n=nt.nodes;L=nt.links
    p=n.get('Principled BSDF');base=tuple(p.inputs['Base Color'].default_value)
    coord=n.new('ShaderNodeTexCoord')
    noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=scale
    noise.inputs['Detail'].default_value=4.0;noise.inputs['Roughness'].default_value=.72
    L.new(coord.outputs['Object'],noise.inputs['Vector'])
    ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.22;ramp.color_ramp.elements[1].position=.82
    ramp.color_ramp.elements[0].color=tuple(v*(1-variation) for v in base[:3])+(1,)
    ramp.color_ramp.elements[1].color=tuple(min(1,v*(1+variation)) for v in base[:3])+(1,)
    L.new(noise.outputs['Fac'],ramp.inputs['Fac']);L.new(ramp.outputs['Color'],p.inputs['Base Color'])
    fine=n.new('ShaderNodeTexNoise');fine.inputs['Scale'].default_value=scale*8;fine.inputs['Detail'].default_value=3
    L.new(coord.outputs['Object'],fine.inputs['Vector'])
    bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.65;bump.inputs['Distance'].default_value=bump_dist
    L.new(fine.outputs['Fac'],bump.inputs['Height']);L.new(bump.outputs['Normal'],p.inputs['Normal'])
    rough=n.new('ShaderNodeMapRange');rough.inputs['To Min'].default_value=rough_min;rough.inputs['To Max'].default_value=rough_max
    L.new(noise.outputs['Fac'],rough.inputs['Value']);L.new(rough.outputs[0],p.inputs['Roughness'])
for k in ('shale','rock','lichen','wall','slate','edge','ash','pale','black','tile'):
    surface(k,1.9,.52,.16,.62,.94)
for k in ('earth','peat','dirt','moss','deadleaf'):
    surface(k,.6,.62,.14,.82,.98)
for k in ('fir','pine','spruce','leaf','trunk','blue','red'):
    surface(k,2.8,.42,.09,.68,.96)
surface('brass',3.1,.36,.025,.3,.7)
surface('water',.42,.3,.12,.23,.44)
# Photogrammetric PBR surface maps acquired from the CC0 Poly Haven library.
# Box-projected world coordinates, master Blender scene; UV baking for Unity is separate.
def scanned(k,asset,scale,tint=(1,1,1)):
    m=mats[k];nt=m.node_tree;n=nt.nodes;L=nt.links;p=n.get('Principled BSDF')
    coord=n.new('ShaderNodeTexCoord');mul=n.new('ShaderNodeVectorMath');mul.operation='SCALE';mul.inputs['Scale'].default_value=scale
    L.new(coord.outputs['Object'],mul.inputs[0])
    def tex(suffix,noncolor):
        path=Path('pbr')/(asset+'_'+suffix+'.jpg')
        assert path.exists(),path
        t=n.new('ShaderNodeTexImage');t.image=D.images.load(str(path.resolve()),check_existing=True)
        if noncolor:t.image.colorspace_settings.name='Non-Color'
        t.projection='BOX';t.projection_blend=.24;L.new(mul.outputs[0],t.inputs['Vector'])
        return t
    diffuse=tex('diff',False)
    mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(*tint,1)
    L.new(diffuse.outputs['Color'],mix.inputs[1]);L.new(mix.outputs[0],p.inputs['Base Color'])
    rough=tex('rough',True);L.new(rough.outputs['Color'],p.inputs['Roughness'])
    # Triplanar scalar height derived from luminance avoids tangent-space errors.
    height=tex('disp',True);b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.6;b.inputs['Distance'].default_value=.12
    L.new(height.outputs['Color'],b.inputs['Height']);L.new(b.outputs[0],p.inputs['Normal'])
for k in ('ash','tile','pale'):
    scanned(k,'cobblestone_floor_08',.23,(.73,.71,.78))
for k in ('wall','slate','edge','black'):
    scanned(k,'medieval_blocks_03',.35,(.61,.59,.67))
for k in ('rock','shale','lichen'):
    scanned(k,'dark_rock',.19,(.70,.66,.85))
for k in ('earth','peat','moss','deadleaf','dirt'):
    scanned(k,'forest_leaves_02',.17,(.65,.83,.62) if k!='dirt' else (.83,.72,.55))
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
def bough(k,x,y,z,r,h,angle):
    # Irregular radial branch silhouette, with layered needles instead of a perfect cone.
    n=14;v=[]
    for t,rr in ((0,.40),(.17,1),(.44,.79),(.75,.40),(1,.04)):
        for j in range(n):
            a=angle+2*pi*j/n
            amp=rr*r*(1+(.20 if j%2 else -.13)+rand(-.12,.12))
            v.append((x+amp*cos(a),y+amp*sin(a),z+h*t+rand(-.045,.045)*h))
    poly(k,v,[tuple(reversed(range(n))),tuple(range(4*n,5*n))]+[(m*n+j,m*n+(j+1)%n,(m+1)*n+(j+1)%n,(m+1)*n+j) for m in range(4) for j in range(n)])
def tree(x,y,h,z=0):
    cone('trunk',x,y,z,h*.052,h*.014,h*.97,9,.27)
    k=R.choice(['fir','pine','spruce'])
    for i in range(10):
        u=i/10;rad=h*(.28-.25*u)*rand(.9,1.1);basez=z+h*(.14+.076*i)
        a0=rand(0,2*pi)
        for j in range(7):
            a=a0+2*pi*j/7
            # Separate branch fans and secondary shoots.
            dx,dy=cos(a),sin(a)
            for q in (.43,.69,.88):
                xx=x+rad*q*dx;yy=y+rad*q*dy
                bough(k,xx,yy,basez+h*.08*q,rad*(.40-.19*q),h*(.15-.055*u),a+rand(-.6,.6))
                for m in range(4):
                    ang=a+rand(-1.1,1.1);r=rad*rand(.12,.25)
                    zz=basez+h*(.07*q+rand(.04,.13))
                    poly(R.choice([k,'leaf']),[(xx,yy,zz),(xx+r*cos(ang-.22),yy+r*sin(ang-.22),zz+h*.04),(xx+r*1.55*cos(ang),yy+r*1.55*sin(ang),zz+h*.02),(xx+r*cos(ang+.22),yy+r*sin(ang+.22),zz+h*.04)],[(0,1,2,3)])
    for i in range(3):
        a=rand(0,2*pi);r=h*.24
        # scattered low growth around mature trees
        bough('leaf',x+r*cos(a),y+r*sin(a),z,h*.07,h*.16,a)
def crystal(k,x,y,z,r,h):
    cone(k,x,y,z,.06,r,h*.38,6)
    cone(k,x,y,z+h*.38,r,.02,h*.62,6)
def rock(x,y,z,r,h):
    k=R.choice(['shale','rock','shale','lichen']);n=11
    a=rand(0,2*pi);aspect=rand(.72,1.28);v=[]
    radial=[rand(.78,1.16) for j in range(n)]
    tilt=rand(-.24,.24)*r
    for level,rr in ((0,.78),(.21,1),(.66,.84),(.9,.63),(1,.33)):
        for j in range(n):
            t=a+2*pi*j/n;q=r*rr*radial[j]*rand(.94,1.06)
            v.append((x+q*cos(t)+tilt*level,y+q*sin(t)*aspect,z+h*(level+rand(-.055,.055))))
    f=[tuple(reversed(range(n))),tuple(range(4*n,5*n))]
    f.extend((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(4) for j in range(n))
    poly(k,v,f)
# Rounded diamond lanes: independent from the nexus plaza to the opposite plaza.
HALF_ROAD=4.2
NEXUS_Y=63
PLAZA_R=16.5
TOWER_OFFSET=8.0
# Exact V001 centre-lines from Work.
def lane(i,y):
    u=min(1,max(0,(abs(y)-36)/26))
    return i*32*(1-u*u*(3-2*u))
def bound(y):
    return 55.0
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
    direction=i if i else -s
    lo,hi=0.0,16.0
    for j in range(30):
        mid=(lo+hi)/2
        if route_dist(i,lane(i,y)+direction*mid,y)<TOWER_OFFSET:lo=mid
        else:hi=mid
    return lane(i,y)+direction*hi,y
tower_specs=[(i,s,n,placement(i,t,s),2.8*(.8+.07*n)) for i in (-1,0,1) for s in (-1,1) for n,t in enumerate((14,29,44))]
def obstacle(x,y,margin=3):
    return any(math.hypot(x-p,y-q)<r+margin for i,s,n,(p,q),r in tower_specs)
def inside(x,y,r=0):
    return abs(y)+r<=85 and abs(x)+r<=bound(abs(y)+r)
# Retain the proven V002 paths; height and art do not change gameplay topology.
def simple_dist(x,y):
    return min(abs(x-lane(i,y)) for i in (-1,0,1))*.63
def trail_x(y):
    return abs(y)
def trail_dist(x,y):
    # two exploratory paths in each half; no gameplay contract is assigned to them
    return min(abs(abs(y)-u-1.6*sin(x*.12)) for u in (19,35))
def ground(x,y):
    if abs(y)<9:return 0
    d=min(simple_dist(x,y)-5,min(math.hypot(x-p,y-q)-r-1 for i,s,n,(p,q),r in tower_specs),math.hypot(x,abs(y)-63)-PLAZA_R-1,trail_dist(x,y)-2)
    w=max(0,min(1,d/4))
    return w*(.48+1.5*fractal(Vector((abs(x)*.067,abs(y)*.067,1.37)),1.1,2,4)+.35*cos(x*.16)*cos(y*.17))
def outside(y,side,sgn):
    return bound(y)+3+1.8*sin(y*.17)+1.3*sin(y*.43)
def plateau(side):
    # Rolling landscape, ragged rock edges and layered cliff faces.
    global group
    group='Ground'
    ny=79;nx=121;v=[]
    for j in range(ny):
        y=7+j
        l=outside(y,side,-1);r=outside(y,side,1)
        for i in range(nx):
            x=-l+(l+r)*i/(nx-1)
            v.append((x,side*y,ground(x,side*y)))
    f=[]
    for j in range(ny-1):
        for i in range(nx-1):
            a=j*nx+i;face=(a,a+1,a+nx+1,a+nx)
            f.append(face if side>0 else tuple(reversed(face)))
    poly('earth',v,f)
    group='Terrain'
    border=list(range(nx))+[j*nx+nx-1 for j in range(1,ny)]+list(range(ny*nx-2,(ny-1)*nx-1,-1))+[j*nx for j in range(ny-2,0,-1)]
    if side<0:border.reverse()
    for j,a in enumerate(border):
        b=border[(j+1)%len(border)];p=v[a];q=v[b]
        last=[p,q]
        for k,z in enumerate((-1.5,-4,-8,-11)):
            off=.5*sin(j*1.3+k)
            new=[(p[0]+off,p[1],z),(q[0]+.5*sin((j+1)*1.3+k),q[1],z)]
            poly(('shale','rock','shale','rock')[k],last+new,[ (0,2,3,1) ])
            last=new
    # Narrow organic dirt paths sit just above the ground, under the lane stones.
    group='JungleTrails'
    for u in (19,35):
        for j in range(-50,50):
            verts=[]
            for xx,dy in ((j,-1.0),(j+1,-1.0),(j+1,1.0),(j,1.0)):
                yy=side*(u+1.6*sin(xx*.12)+dy)
                verts.append((xx,yy,ground(xx,yy)+.026))
            if all(inside(x,y,1) and not obstacle(x,y,.8) and math.hypot(x,abs(y)-63)>PLAZA_R+1.0 for x,y,z in verts):
                poly('dirt',verts,[(0,1,2,3) if side>0 else (3,2,1,0)])
    group='Terrain'
# Validate the design before any export. Tower foundations must clear every lane.
min_tower_gap=min(route_dist(j,x,y)-HALF_ROAD-r for i,s,n,(x,y),r in tower_specs for j in (-1,0,1))
assert min_tower_gap>.25, min_tower_gap
min_pair_gap=min(math.hypot(a[3][0]-b[3][0],a[3][1]-b[3][1])-a[4]-b[4] for n,a in enumerate(tower_specs) for b in tower_specs[n+1:])
assert min_pair_gap>1, min_pair_gap
assert all(inside(x,y,r) for i,s,n,(x,y),r in tower_specs)
assert all(math.hypot(x,y-s*NEXUS_Y)>PLAZA_R+r for i,s,n,(x,y),r in tower_specs)
# Road centerlines must clear one another outside the common plaza.
min_lane_gap=min(route_dist(j,x,y) for i in (-1,0,1) for j in (-1,0,1) if i!=j for x,y in paths[i] if math.hypot(x,63-abs(y))>=PLAZA_R+HALF_ROAD)
assert min_lane_gap>=2*HALF_ROAD, min_lane_gap
for i in (-1,0,1):
    for x,y in paths[i]:
        a=-math.atan(lane(i,y+.5)-lane(i,y-.5))
        for off in (-4.2,-2.1,0,2.1,4.2):
            px=x+off*cos(a);py=y+off*sin(a)
            if math.hypot(px,63-abs(py))<=PLAZA_R:continue
            for j in (-1,0,1):
                if i!=j:assert route_dist(j,px,py)>HALF_ROAD-.025,(i,j,px,py)
assert all(y==s*(14,29,44)[n] for i,s,n,(x,y),r in tower_specs)
assert all(abs(lane(-1,y)+lane(1,y))<1e-8 and lane(0,y)==0 for y in range(-63,64))
print('LAYOUT_OK',min_tower_gap,min_pair_gap,min_lane_gap)

# Fractured gorge and two plateaus
group='River'
box('depth',0,0,-12,120,16,1)
box('water',0,0,-8.8,118,12,.12)
group='Terrain'
forest=[]
for side in [-1]:
    plateau(side)
    for j in range(115):
        x=j-57;y=side*rand(6.2,7.5)
        if pathdist(x,0)<6:continue
        rock(x,y,-11,rand(1.1,2.3),rand(7.5,10.8))
        if R.random()<.16:
            crystal(R.choice(['purple','rift']),x,y*.68,-8.7,rand(.15,.6),rand(1.2,3.1))
    for j in range(480):
        y=side*rand(9,76);x=rand(-bound(y),bound(y))
        if not inside(x,y,1.4) or pathdist(x,y)<5.2 or trail_dist(x,y)<1.5 or math.hypot(x,y-side*63)<PLAZA_R+1:continue
        r=rand(.12,.55)
        cone(R.choice(['peat','lichen','moss','deadleaf']),x,y,ground(x,y)-.025,r,r*.8,.055,8,.2)
    for j in range(800):
        y=side*rand(10,76);x=rand(-bound(y),bound(y))
        edge=abs(x)>bound(y)-6 or abs(y)>70
        if edge or R.random()<.19:
            r=rand(1,3.6) if edge else rand(.6,2.3)
            if not inside(x,y,1.8*r) or obstacle(x,y,1.8*r+1) or pathdist(x,y)<HALF_ROAD+1.8*r+1 or trail_dist(x,y)<1.5+r or math.hypot(x,y-side*63)<PLAZA_R+1+1.8*r:continue
            rock(x,y,ground(x,y)-.7,r,r*rand(1.0,2.0))
        else:
            h=rand(3.2,7.5);r=h*.36
            if not inside(x,y,r) or obstacle(x,y,r+1) or pathdist(x,y)<HALF_ROAD+r+1 or trail_dist(x,y)<1.2+r or math.hypot(x,y-side*63)<PLAZA_R+1+r:continue
            if any((x-a)**2+(y-b)**2<(r+q)**2*.55 for a,b,q in forest):continue
            forest.append((x,y,r));tree(x,y,h,ground(x,y))
    for i in [-1,1]:
        for j in range(34):
            x=i*rand(12,20);y=side*rand(18,39)
            r=rand(1.5,3.5)
            if not inside(x,y,1.8*r) or pathdist(x,y)<HALF_ROAD+1.8*r+1 or obstacle(x,y,1.8*r+1) or trail_dist(x,y)<1.5+r:continue
            rock(x,y,ground(x,y)-.7,r,r*rand(1.2,2.1))
for i in range(70):
    x=rand(-56,56);y=rand(-4,-.3)
    if pathdist(x,0)<5:continue
    rock(x,y,-8.9,rand(.5,2),rand(.25,1.7))
# Mirror the strategic terrain and decoration by an exact 180-degree rotation.
for (g,k),(vs,fs) in list(buf.items()):
    if g not in ('Ground','JungleTrails','Terrain'):continue
    old=list(vs);faces=list(fs);n=len(old)
    vs.extend([(-x,-y,z) for x,y,z in old])
    fs.extend(tuple(n+j for j in face) for face in faces)
group='Roads'
for i in [-1,0,1]:
    for j in range(-63,63):
        y=j+.5;x=lane(i,y)
        a=-math.atan(lane(i,j+1)-lane(i,j));d=1/cos(a)
        if math.hypot(x,63-abs(y))<PLAZA_R-4:continue
        base=.25 if abs(y)<9 else .04
        def course(k,l,r,z,h):
            v=[]
            for top in [z,z+h]:
                for dy,b in [(0,l),(0,r),(1,r),(1,l)]:
                    Y=j+dy;u=-math.atan(lane(i,Y+.5)-lane(i,Y-.5))
                    v.append((lane(i,Y)+b*cos(u),Y+b*sin(u),top))
            poly(k,v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
        course('dirt' if abs(y)>9 else 'slate',-4.2,4.2,base-.18,.18)
        # Broken flagstones, mixed sizes and recessed joints, continuous walking surface.
        edge=-3.7;idx=0
        while edge<3.7:
            w=min(3.7-edge,rand(.56,1.23))
            if w>.20:
                course(R.choice(['ash','tile','ash','wall','slate','pale']),edge+.035,edge+w-.035,base+rand(.005,.023),rand(.037,.065))
            idx+=1;edge+=w
        for side in [-1,1]:
            b=side*3.95
            if abs(y)<10 or R.random()>.16:
                course('edge',b-.22,b+.22,base,rand(.08,.19))
    x=lane(i,0)
    for side in (-1,1):
        for j in range(28):
            t0=pi*j/28;t1=pi*(j+1)/28
            # semicircular stone voussoirs along the vertical bridge face.
            verts=[]
            for xx in (x+side*3.1,x+side*4.0):
                for t,r in ((t0,6.1),(t1,6.1),(t1,6.85),(t0,6.85)):
                    verts.append((xx,r*cos(t),-6.6+r*sin(t)))
            poly('wall',verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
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
    # Radial hewn masonry courses and tapered buttress details.
    for row in range(10):
        z=1.56+row*.385;radius=1.97-row*.021
        for j in range(12):
            a=2*pi*(j+.5*(row%2))/12
            box(R.choice(['wall','slate','edge','wall']),x+radius*s*cos(a),y+radius*s*sin(a),z*s,.14*s,.90*s,.35*s,a)
    for i in range(8):
        a=pi*i/4
        for z,r,w,d,h,m in [(6.6,2,.67,.85,1,'wall'),(1,1.86,.52,.59,3.3,'slate'),(3.2,1.91,.14,.26,1.6,k)]:
            box(m,x+r*s*cos(a),y+r*s*sin(a),z*s,w*s,d*s,h*s,a)
    # Gothic crown, pointed ribs, gilded banding and an inset crystal.
    for a in [2*pi*j/8 for j in range(8)]:
        xx=x+1.63*s*cos(a);yy=y+1.63*s*sin(a)
        cone('slate',xx,yy,1.5*s,.32*s,.24*s,4.3*s,8)
        cone('brass',xx,yy,5.8*s,.33*s,.31*s,.18*s,8)
        cone('black',xx,yy,6.9*s,.40*s,.04*s,2.25*s,8)
        cone('brass',xx,yy,8.6*s,.16*s,.025*s,.65*s,8)
    for zz,rr in ((1.42,2.02),(3.0,1.94),(5.45,1.81),(6.45,2.16)):
        ring('brass',x,y,zz*s,rr*s,.08*s,.10*s,32)
    cone('black',x,y,6.9*s,1.55*s,.7*s,1.7*s,16)
    crystal(k,x,y,8.6*s,.78*s,2.65*s)
data={'lanes':[],'nexuses':{},'towers':[],'geometry_reference':'Work V001 / 47869edd1de7e67588166e6e74f8cc228d4ffaeb','plaza_radius':PLAZA_R,'road_width':8.4,'usable_width':7.2,'bridge_centers':[[-32,0],[0,0],[32,0]],'validation':{'min_tower_to_road_edge_gap':min_tower_gap,'min_tower_pair_gap':min_pair_gap,'min_lane_center_gap_away_from_plazas':min_lane_gap}}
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
    cone('slate',0,y,-.34,PLAZA_R,PLAZA_R,.51,96)
    cone('ash',0,y,.17,PLAZA_R-.15,PLAZA_R-.15,.07,96)
    for radius in (5.5,8.3,12.4,15.7):
        ring('brass',0,y,.24,radius,.13,.035,96)
    ring(k,0,y,.24,6.2,.13,.04,96)
    for i in range(36):
        a=2*pi*i/36
        box('slate',11*cos(a),y+11*sin(a),.24,9,.075,.035,a)
    for i in range(9):
        a=pi/2*s+(i-4)*.25
        x1=14.7*cos(a);y1=y+14.7*sin(a)
        cone('slate',x1,y1,.24,.93,.75,3.2,12)
        cone('edge',x1,y1,3.44,.95,.95,.24,16)
        crystal('ember',x1,y1,3.68,.28,.8)
    for i in range(8):
        a=2*pi*i/8
        x1,y1=4.5*cos(a),y+4.5*sin(a)
        cone('black',x1,y1,.8,1,.65,4.5,8)
        cone('brass',x1,y1,5.3,.78,0,2.8,8)
    cone('black',0,y,.84,3.88,3,2,12)
    cone('brass',0,y,2.84,3.1,3.3,.4,12)
    crystal(k,0,y,3.24,2.65,12)
    for i in (-1,1):
        for j in range(5):
            x1=i*(5+5*j);y1=y+s*(14+1.5*cos(j*.45))
            cone('slate',x1,y1,0,1.35,1.08,5.4,12)
            cone('edge',x1,y1,5.4,1.35,1.2,.4,16)
            cone('black',x1,y1,5.8,1.12,.08,2.8,12)
            crystal(k,x1,y1,8.6,.16,.7)
            if j<4:
                box('wall',x1+i*2.5,y1,0,5,1.8,3.5)
                for m in range(6):
                    box('edge',x1+i*(.35+.8*m),y1,3.5,.4,1.9,.65)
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
    if g=='Ground':
        for face in mesh.polygons:face.use_smooth=True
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
print('LOOKDEV_ONLY: procedural shader nodes need PBR texture baking before Unity parity')
world=S.world=D.worlds.new('Dusk');world.use_nodes=True
hdri=world.node_tree.nodes.new('ShaderNodeTexEnvironment')
hdri.image=D.images.load(str(Path('sky.hdr').resolve()))
assert hdri.image.is_float
bg=world.node_tree.nodes['Background'];world.node_tree.links.new(hdri.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.45
def light(x,y,z,e,c,r):
    l=D.lights.new('Light','POINT');l.energy=e;l.color=c;l.shadow_soft_size=r
    ob=D.objects.new('Light',l);S.collection.objects.link(ob);ob.location=(x,y,z)
for x in range(-56,57,8):light(x,0,-5.5,1250,(.36,.045,1),3)
for s in [-1,1]:
    light(0,63*s,8,3800,(1,.09,.015) if s==1 else (.02,.65,1),4)
    for i in [-1,0,1]:light(lane(i,0),s*7,3,400,(1,.38,.07),2)
sun=D.lights.new('Sun','SUN');sun.energy=1.65;sun.color=(1,.87,.72);sun.angle=.19
ob=D.objects.new('Sun',sun);S.collection.objects.link(ob);ob.rotation_euler=(.63,-.72,-.45)
cam=D.objects.new('Survey',D.cameras.new('Survey'));S.collection.objects.link(cam);S.camera=cam;cam.data.type='ORTHO';cam.data.clip_end=900
S.render.engine='CYCLES';S.cycles.samples=48;S.cycles.use_denoising=True;S.cycles.max_bounces=5
S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG'
S.view_settings.look='AgX - Medium High Contrast'
for name,w,h,scale,loc,target in [('plan',1440,1920,184,(0,0,240),(0,0,0)),('vista',1800,1440,190,(95,-160,230),(0,0,2)),('bridge',1500,1000,36,(20,-30,25),(0,-5,1)),('nexus',1400,1000,41,(22,-99,34),(0,-63,2))]:
    cam.data.ortho_scale=scale;cam.location=loc;cam.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if name=='plan':cam.rotation_euler=(0,0,0)
    S.render.resolution_x=w;S.render.resolution_y=h;S.render.filepath=str(out/(name+'.png'))
    B.ops.render.render(write_still=True)

# Save the editable Blender source with packed HDRI and the review camera.
B.ops.file.pack_all()
B.ops.wm.save_as_mainfile(filepath=str(out/'Abyss.blend'))
