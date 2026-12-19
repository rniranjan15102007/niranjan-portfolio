"""Original mascot and accessories. Run with Blender 4.3+ in background mode."""
import bpy as b
import os
from mathutils import Vector
from math import pi, sin, cos
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=int(os.getenv("SAMPLES","5"))
sc.cycles.max_bounces=5
sc.cycles.diffuse_bounces=2
sc.cycles.glossy_bounces=3
sc.cycles.use_denoising=False
sc.cycles.use_adaptive_sampling=False
sc.render.film_transparent=True
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGBA'
sc.render.resolution_x=sc.render.resolution_y=int(os.getenv('SIZE','640'))
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.world=b.data.worlds.new('Studio')
sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.76,.72,.67,1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value=.52
def mat(name,rgb,rough=.35,metal=0,emit=0,coat=0):
    a=b.data.materials.new(name)
    a.use_nodes=True
    nd=a.node_tree.nodes['Principled BSDF']
    for k,v in [('Base Color',(*rgb,1)),('Roughness',rough),('Metallic',metal),('Emission Color',(*rgb,1)),('Emission Strength',emit),('Coat Weight',coat),('Coat Roughness',rough*.65)]:
        nd.inputs[k].default_value=v
    return a
gold=mat('Schoolbus yellow',(1,.458,.0002),.265,.045,0,.26)
gold2=mat('Yellow ABS',(1,.55,.0001),.315,.02,0,.28)
amber=mat('Seams',(.29,.102,.002))
black=mat('Rubber',(.009,.008,.009),.4)
plastic=mat('Onyx',(.018,.019,.023),.285,.2,0,.11)
trim=mat('Ebony',(.003,.003,.0035),.225,.17,0,.1)
leather=mat('Cushion',(.022,.021,.022),.5)
metal=mat('Aluminium',(.52,.53,.58),.255,.95)
gray=mat('Smoked alloy',(.084,.082,.081),.275,.76)
glass=mat('Screen',(.006,.006,.009),.21,.38,0,.14)
light=mat('Lemon LCD',(1,.565,.001),.36,0,1.18)
milk=mat('Ivory',(.98,.952,.87),.31,.04,0,.25)
orange=mat('Power',(1,.064,.008),.24,.06,.09,.2)
def group(name,loc=(0,0,0),parent=None,rot=(0,0,0)):
    o=b.data.objects.new(name,None);sc.collection.objects.link(o)
    o.parent=parent;o.location=loc;o.rotation_euler=rot;return o
head=group('Beat')
def finish(o,a,r=0,parent=head,rot=(0,0,0)):
    o.parent=parent;o.rotation_euler=rot
    if a: o.data.materials.append(a)
    if r:
        bevel=o.modifiers.new('Rolled edges','BEVEL')
        bevel.width=r;bevel.segments=8;bevel.harden_normals=True
        bevel.limit_method='ANGLE';bevel.angle_limit=.42
        n=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
        n.keep_sharp=True;n.weight=65
    for p in getattr(o.data,'polygons',[]): p.use_smooth=True
    return o
def box(loc,dims,a,r=0,parent=head,rot=(0,0,0)):
    b.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=b.context.object;o.dimensions=dims
    b.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return finish(o,a,r,parent,rot)
def mesh(loc,v,f,a,r=0,parent=head,rot=(0,0,0)):
    data=b.data.meshes.new(a.name);data.from_pydata(v,[],f);data.update()
    o=b.data.objects.new(a.name,data);sc.collection.objects.link(o);o.location=loc
    return finish(o,a,r,parent,rot)
def profile(loc,w,h,R,levels,a,parent=head,rot=(0,0,0)):
    # rounded rectangular profiles from front to back. (depth, inset)
    n=12
    v=[];f=[]
    for depth,off in levels:
        for j in range(4):
            for k in range(n):
                theta=(j+k/(n-1))*pi*.5
                x=(w/2-R)*(1 if j==0 or j==3 else -1)+(R-off)*cos(theta)
                z=(h/2-R)*(1 if j<2 else -1)+(R-off)*sin(theta)
                v.append((x,depth,z))
    N=n*4
    for j in range(len(levels)-1):
        for k in range(N):
            i=j*N+k;l=j*N+(k+1)%N
            f.append((i,i+N,l+N,l))
    f+=[tuple(range(N)),tuple(reversed(range(len(v)-N,len(v))))]
    o=mesh(loc,v,f,a,0,parent,rot)
    for p in o.data.polygons[-2:]:p.use_smooth=False
    return o
def rounded(loc,w,d,h,R,bev,a,parent=head,rot=(0,0,0)):
    levels=[]
    for i in range(9):
        t=pi/2*i/8
        levels.append((-d/2+bev*(1-cos(t)),bev*(1-sin(t))))
    levels+=[(-d,s) for d,s in reversed(levels)]
    return profile(loc,w,h,R,levels,a,parent,rot)
def cyl(loc,rad,depth,a,r=0,axis='x',parent=head):
    b.ops.mesh.primitive_cylinder_add(vertices=80,radius=rad,depth=depth,location=loc)
    return finish(b.context.object,a,r,parent,{'x':(0,pi/2,0),'y':(pi/2,0,0),'z':(0,0,0)}[axis])
def torus(loc,rad,s,a,parent=head):
    b.ops.mesh.primitive_torus_add(major_radius=rad,minor_radius=s,major_segments=84,minor_segments=12,location=loc)
    return finish(b.context.object,a,0,parent,(0,pi/2,0))
def ball(loc,dims,a,parent=head):
    b.ops.mesh.primitive_uv_sphere_add(segments=36,ring_count=20,location=loc)
    b.context.object.scale=dims
    return finish(b.context.object,a,0,parent)
def line(pts,r,a,parent=head,smooth=False):
    c=b.data.curves.new('Path','CURVE')
    c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=5;c.use_fill_caps=True;c.resolution_u=15
    if smooth:
        s=c.splines.new('BEZIER');s.bezier_points.add(len(pts)-1)
        for bp,pt in zip(s.bezier_points,pts):
            bp.co=pt;bp.handle_left_type='AUTO';bp.handle_right_type='AUTO'
    else:
        s=c.splines.new('POLY');s.points.add(len(pts)-1)
        for bp,pt in zip(s.points,pts):bp.co=(*pt,1)
    o=b.data.objects.new('Path',c);sc.collection.objects.link(o)
    return finish(o,a,0,parent)
def geo(points,d,loc,a,r=0,parent=head,rot=(0,0,0)):
    n=len(points);v=[(x,j*d,z) for j in (-.5,.5) for x,z in points]
    f=[tuple(range(n)),tuple(reversed(range(n,2*n)))]
    for i in range(n):
        j=(i+1)%n; f.append((i,i+n,j+n,j))
    o=mesh(loc,v,f,a,r,parent,rot)
    if not r:
        for p in o.data.polygons: p.use_smooth=False
    return o
def build_head():
    rounded((0,.18,0),3.74,2.26,2.99,.58,.35,gold)
    rounded((0,-.65,0),3.795,.53,3.045,.605,.18,amber)
    rounded((0,-.49,0),3.794,.8,3.04,.6,.17,gold)
    rounded((0,-.895,0),3.82,.61,3.06,.615,.195,gold2)
    rounded((0,-1.169,.115),3.46,.196,2.44,.537,.082,amber)
    rounded((0,-1.204,.115),3.40,.215,2.385,.51,.1,black)
    rounded((0,-1.259,.115),3.265,.16,2.258,.457,.073,trim)
    # curved glass
    profile((0,-1.285,.115),3.205,2.20,.46,[(-.139,.444),(-.12,.302),(-.099,.18),(-.073,.069),(-.055,.032),(-.028,.007),(.001,0),(.04,0)],glass)
    for s in (-1,1):
        rounded((s*.68,-1.431,.295),.22,.045,.58,.11,.02,light)
    pts=[(.345*cos(t),-1.438,-.105-.247*sin(t)) for t in [pi*(.10+i*.8/40) for i in range(41)]]
    line(pts,.052,light)
    for pt in [pts[0],pts[-1]]:ball(pt,(.052,)*3,light)
    for i in range(6):
        rounded((-1.31+.113*i,-1.202,-1.264),.06,.022,.18,.03,.009,amber)
        rounded((-1.31+.113*i,-1.213,-1.259),.045,.016,.15,.0225,.006,black)
    for x,a in [(.97,milk),(1.236,orange)]:
        cyl((x,-1.201,-1.257),.109,.043,amber,.018,'y');cyl((x,-1.239,-1.257),.087,.078,a,.022,'y')
    for s in (-1,1):
        for i in range(4):
            rounded((s*1.85,.57+i*.126,.45),.066,.05,.85,.032,.014,amber,head,(0,0,pi/2))
        for i in range(7):
            box((s*(.58+i*.115),.24,1.491),(.057,.76,.025),amber,.012)
    # layered headphone arch
    def arch(rad,thick,w,y,a):
        v=[];f=[];n=66
        for j in range(n):
            t=-.015+(pi+.03)*j/(n-1)
            for r,q in [(rad,-w/2),(rad,w/2),(rad+thick,w/2),(rad+thick,-w/2)]:
                v.append((r*cos(t),q+y,.365+r*.914*sin(t)))
        for j in range(n-1):
            for k in range(4):
                i=4*j+k;l=4*j+(k+1)%4
                f.append((i,i+4,l+4,l))
        f+=[(0,1,2,3),tuple(reversed(range(len(v)-4,len(v))))]
        mesh((0,0,0),v,f,a,min(thick*.475,.094))
    arch(2.138,.164,.56,-.003,plastic)
    arch(1.949,.215,.665,-.004,leather)
    arch(2.163,.043,.574,-.002,gray)
    for s in (-1,1):
        box((s*2.21,0,.57),(.196,.56,.74),plastic,.092)
        box((s*2.21,0,.695),(.204,.563,.136),gold,.035)
        box((s*2.21,0,.355),(.148,.44,.46),gray,.055)
        # ear pads, housing and accent rings
        p=group('Ear',(s*1.865,-.005,-.225),head,(0,-s*.041,0))
        for x,rad,h,a,r in [(.143,.875,.397,leather,.19),(.345,.822,.147,trim,.055),(.43,.849,.10,plastic,.037),(.49,.8,.061,gold2,.019),(.622,.8,.313,plastic,.148),(.758,.638,.083,trim,.041),(.787,.58,.096,plastic,.046)]:
            cyl((s*x,0,0),rad,h,a,r,'x',p)
        torus((s*.178,0,0),.871,.011,black,p)
        torus((s*.802,0,0),.629,.016,gray,p)
        # sound bars
        for i,h in enumerate([.18,.35,.54,.30,.195]):
            rounded((s*.839,(i-2)*.105,0),.062,.019,h,.03,.008,gold2,p,(0,0,pi/2))
    # short cable with glinting jack
    line([(2.412,-.01,-.994),(2.42,-.04,-1.5),(2.23,-.12,-1.81),(1.66,-.32,-1.84),(1.36,-.42,-1.94),(.84,-.48,-1.907),(.52,-.5,-2.07),(.69,-.56,-2.32),(1.1,-.62,-2.39),(1.55,-.68,-2.29),(1.90,-.72,-2.16)],.044,black,head,True)
    cyl((2.41,0,-1.071),.084,.247,plastic,.025,'z')
    jack=group('jack',(1.90,-.72,-2.16),head,(0,-.265,-.1))
    cyl((.18,0,0),.104,.424,plastic,.026,'x',jack)
    for x in (.03,.1,.17):cyl((x,0,0),.112,.025,black,.006,'x',jack)
    cyl((.363,0,0),.108,.057,gold,.009,'x',jack)
    cyl((.575,0,0),.049,.38,metal,.015,'x',jack)
    for x in (.5,.613,.67):cyl((x,0,0),.051,.021,black,.002,'x',jack)
def area(loc,power,w,h,col=(1,1,1)):
    b.ops.object.light_add(type='AREA',location=loc)
    ob=b.context.object;ob.data.energy=power;ob.data.shape='RECTANGLE'
    ob.data.size=w;ob.data.size_y=h;ob.data.color=col
    ob.rotation_euler=(Vector((0,0,0))-ob.location).to_track_quat('-Z','Y').to_euler()
area((-4,-5,7),870,4.8,4.2,(1,.96,.885))
area((5,-3.5,3.6),365,3,5,(.85,.90,1))
area((.5,4,5.5),1100,3.6,2.2,(1,.97,.84))
area((-5,.1,1.5),340,2,4.5)
area((2,-1,-4),95,3.6,3.6,(1,.81,.52))
b.ops.object.camera_add(location=(6.35,-14,3.15))
cam=b.context.object;sc.camera=cam
def aim(target):
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
aim((0,0,-.09))
cam.data.lens=91
mode=os.getenv('MODE','head')
folder=os.path.abspath(os.getenv('OUT','render'))
os.makedirs(folder, exist_ok=True)
def draw(name):
    sc.render.filepath=os.path.join(folder,name+'.png')
    b.ops.render.render(write_still=True)
if mode=='head':
    build_head()
    for i in range(int(os.getenv('START','12')),int(os.getenv('END','13'))):
        t=(i-12)/12
        head.rotation_euler=(-.135+.051*t,.099-.065*t,.28*t)
        draw('beat%02d'%i)
else:
    cam.location=(0,-12,.25);aim((0,0,0));cam.data.lens=136
    if mode=='code':
        rounded((0,.05,0),2.38,.43,1.68,.37,.14,milk)
        rounded((0,-.18,.016),2.29,.14,1.59,.34,.063,milk)
        for path in [[(-.505,.29),(-.848,0),(-.505,-.29)],[(.505,.29),(.848,0),(.505,-.29)],[(.154,.426),(-.154,-.426)]]:
            pts=[(x,-.256,z) for x,z in path];line(pts,.093,trim)
            for p in pts:ball(p,(.093,)*3,trim)
        head.rotation_euler=(-.235,-.265,.33)
    if mode=='play':
        rounded((0,0,0),2.29,.56,1.86,.55,.185,gold2)
        geo([(-.346,-.588),(.631,0),(-.346,.588)],.168,(.006,-.302,0),plastic,.078)
        head.rotation_euler=(.235,.36,-.45)
    if mode=='clapper':
        rounded((0,0,-.442),2.22,.3,1.345,.18,.07,plastic)
        box((0,-.15,-.524),(1.87,.024,.058),milk,.011)
        box((0,-.15,-.248),(1.87,.024,.058),milk,.011)
        for x in (-.42,.42):box((x,-.15,-.730),(.053,.024,.413),milk,.01)
        for q in (0,1):
            rail=group('Rail',(-.99,0,.186+q*.328),head,(0,-q*.34,0))
            box((.99,0,0),(2.25,.327,.337),black,.054,rail)
            for i in range(4):
                dx=.113*(1 if q==0 else -1)
                x=.24+i*.498
                geo([(x-.123-dx,-.164),(x+.123-dx,-.164),(x+.123+dx,.164),(x-.123+dx,.164)],.035,(0,-.16,0),milk,.012,rail)
        geo([(-1.12,.022),(-.566,.022),(-.9,.632),(-1.12,.632)],.08,(0,-.182,0),gray,.031)
        for x,z in [(-1,.149),(-.77,.149),(-1,.504)]:cyl((x,-.225,z),.051,.034,metal,.012,'y')
        head.rotation_euler=(-.175,-.252,.375)
        cam.data.lens=121
    draw(mode)
