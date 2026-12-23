import bpy,sys,math,random,numpy as np
from mathutils import Vector,Matrix
T=math.radians(15); PX=1.2; HERE=__import__('os').path.dirname(__import__('os').path.abspath(sys.argv[0]))+'/'; OUT=__import__('os').environ.get('OUT',HERE+'out/')
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
COL=['#e0142f','#1668f0','#12a04a','#ffc800','#8a2be0','#ff8c1a','#12bcd4','#ff4fae']
def lin(h): return tuple(((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in (1,3,5)))+(1,)
def mat(name,col,rough=.5,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=lin(col); b.inputs['Roughness'].default_value=rough
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    return m
def nodes(m): t=m.node_tree; return t,t.nodes['Principled BSDF']
def wood(name,dark,light,axis,scale=1.):      # satin walnut: long, quiet grain
    m=mat(name,light,.42,Coat_Weight=.35,Coat_Roughness=.22); t,b=nodes(m); N=t.nodes.new; L=t.links.new
    co=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); s=(.16,1.5,1.5) if axis=='x' else (1.5,.16,1.5); mp.inputs['Scale'].default_value=[v*scale for v in s]; L(co.outputs['Object'],mp.inputs[0])
    oi=N('ShaderNodeObjectInfo'); ad=N('ShaderNodeVectorMath'); L(mp.outputs[0],ad.inputs[0]); mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=37; L(oi.outputs['Random'],mu.inputs[0]); L(mu.outputs[0],ad.inputs[1])
    n1=N('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=1.1; n1.inputs['Detail'].default_value=3; n1.inputs['Distortion'].default_value=.6; L(ad.outputs[0],n1.inputs['Vector'])
    rg=N('ShaderNodeMath'); rg.operation='MULTIPLY'; rg.inputs[1].default_value=9; L(n1.outputs[0],rg.inputs[0]); fr=N('ShaderNodeMath'); fr.operation='PINGPONG'; fr.inputs[1].default_value=1; L(rg.outputs[0],fr.inputs[0])
    n2=N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=16; n2.inputs['Detail'].default_value=4; L(ad.outputs[0],n2.inputs['Vector'])
    mx=N('ShaderNodeMix'); mx.inputs[0].default_value=.38; L(fr.outputs[0],mx.inputs[2]); L(n2.outputs[0],mx.inputs[3])
    cr=N('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.12; cr.color_ramp.elements[1].position=.8; cr.color_ramp.elements[0].color=lin(dark); cr.color_ramp.elements[1].color=lin(light); L(mx.outputs[0],cr.inputs[0]); L(cr.outputs[0],b.inputs['Base Color'])
    bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.12; bp.inputs['Distance'].default_value=.02; L(n2.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); return m
def mottled(name,a,b_,rough,scale,**k):       # one colour with a slow, quiet drift, and a little difference from piece to piece
    m=mat(name,a,rough,**k); t,b=nodes(m); N=t.nodes.new; L=t.links.new; ge=N('ShaderNodeNewGeometry'); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=3; L(ge.outputs['Position'],n.inputs['Vector'])
    oi=N('ShaderNodeObjectInfo'); mx=N('ShaderNodeMix'); mx.inputs[0].default_value=.45; L(n.outputs[0],mx.inputs[2]); L(oi.outputs['Random'],mx.inputs[3]); cr=N('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.25; cr.color_ramp.elements[1].position=.75; cr.color_ramp.elements[0].color=lin(a); cr.color_ramp.elements[1].color=lin(b_); L(mx.outputs[0],cr.inputs[0]); L(cr.outputs[0],b.inputs['Base Color']); return m
def add(o,m): sc.collection.objects.link(o); o.data.materials.append(m); return o
def rr(x,y,w,h,r,rev=False):                 # rounded rectangle, design units, centre
    k=.5523*r; X,Y=w/2,h/2; P=[]
    for (sx,sy,first) in ((1,1,0),(-1,1,1),(-1,-1,0),(1,-1,1)):
        a=((X*sx,(Y-r)*sy),(X*sx,(Y-r+k)*sy) if 0 else None); p1=(sx*X,sy*(Y-r)); p2=(sx*(X-r),sy*Y); h1=(sx*X,sy*(Y-r+k)); h2=(sx*(X-r+k),sy*Y)
        P+= [(p1,None,h1),(p2,h2,None)] if not first else [(p2,None,h2),(p1,h1,None)]
    Q=[]
    for i,(p,l,rgt) in enumerate(P):
        q0=P[i-1][0]; q1=P[(i+1)%len(P)][0]; Q.append((p,l or tuple(p[j]+(q0[j]-p[j])/3 for j in(0,1)),rgt or tuple(p[j]+(q1[j]-p[j])/3 for j in(0,1))))
    if rev: Q=[(p,b,a) for p,a,b in reversed(Q)]
    return [tuple((x+c[0],-y+c[1]) for c in q) for q in Q]
def circ(x,y,r,rev=False):
    k=.5523*r; Q=[((r,0),(r,-k),(r,k)),((0,r),(k,r),(-k,r)),((-r,0),(-r,k),(-r,-k)),((0,-r),(-k,-r),(k,-r))]
    return [tuple((x+a,-y+b) for a,b in q) for q in Q]
def poly(pts): return [((a,-b),)*3 for a,b in pts]
def plate(sp,z0,h,bev,m,res=6):
    c=bpy.data.curves.new('p','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.resolution_u=16; bev=min(bev,h/2*.999)
    for s in sp:
        q=c.splines.new('BEZIER'); q.bezier_points.add(len(s)-1); q.use_cyclic_u=True
        for b,(p,l,r) in zip(q.bezier_points,s):
            b.co=(p[0]/100,p[1]/100,0); b.handle_left_type=b.handle_right_type='FREE'; b.handle_left=(l[0]/100,l[1]/100,0); b.handle_right=(r[0]/100,r[1]/100,0)
    c.extrude=max(h/200-bev/100,0); c.bevel_depth=bev/100; c.bevel_resolution=res; c.offset=-bev/100
    o=bpy.data.objects.new('p',c); o.location=(0,0,(z0+h/2)/100); return add(o,m)
def tube(pts,r,z,m,cyc=False,res=8):         # round bar along design points
    c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=r/100; c.bevel_resolution=res; c.use_fill_caps=True; q=c.splines.new('POLY'); q.points.add(len(pts)-1); q.use_cyclic_u=cyc
    for a,(x,y) in zip(q.points,pts): a.co=(x/100,-y/100,z/100,1)
    q.use_smooth=True; return add(bpy.data.objects.new('t',c),m)
def ball(x,y,z,r,m,seg=48,sq=1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=r/100,location=(x/100,-y/100,z/100)); o=bpy.context.object; o.scale.z=sq; bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
def ring(x,y,z,R,r,m): bpy.ops.mesh.primitive_torus_add(major_segments=72,minor_segments=20,major_radius=R/100,minor_radius=r/100,location=(x/100,-y/100,z/100)); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
FONT=bpy.data.fonts.load(HERE+'font.ttf')
def text(s,x,y,size,z0,h,m,bev=1.6,sp=1.05):
    c=bpy.data.curves.new('x','FONT'); c.font=FONT; c.body=s; c.size=size/100*1.4; c.align_x='CENTER'; c.space_character=sp; c.extrude=max(h/200-bev/100,0); c.bevel_depth=bev/100; c.bevel_resolution=4; c.offset=-bev/100*1.0; o=add(bpy.data.objects.new('x',c),m)
    o.location=(x/100,-y/100-size/100*.5,(z0+h/2)/100); return o   # size is about the height of a capital
# materials
walnut_x=wood('wx','#2a1208','#7a4120','x'); walnut_y=wood('wy','#2a1208','#7a4120','y')
well=mat('well','#1c1210',.8); felt=mottled('felt','#040f12','#071a1e',.8,2,Specular_IOR_Level=.12)
tile=mottled('tile','#103c43','#1b525a',.34,1.4,Coat_Weight=.25,Coat_Roughness=.12); glaze=mottled('glaze','#0f4a52','#16606a',.22,1.,Coat_Weight=.6,Coat_Roughness=.05)
table=mottled('table','#07252b','#0e343b',.7,.35,Specular_IOR_Level=.2)
brass=mat('brass','#e0a544',.24,Metallic=1.); gold=mat('gold','#ffbe2e',.27,Metallic=1.); ivory=mat('ivory','#fff1d6',.35,Subsurface_Weight=.25,Subsurface_Scale=.06,Coat_Weight=.4,Coat_Roughness=.15); dull=mat('dull','#2a3f42',.6)
def shell(name):                             # thin clear glass: a mirror at the edges, nothing in the middle
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; L=t.links.new; o=N('ShaderNodeOutputMaterial'); mx=N('ShaderNodeMixShader'); fr=N('ShaderNodeFresnel'); fr.inputs[0].default_value=1.5; g=N('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.03; tr=N('ShaderNodeBsdfTransparent'); L(fr.outputs[0],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(g.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0]); return m
glass=shell('glass')
def liquid(j,k=1.): 
    m=mat(f'liq{j}{k}',COL[j],.03,Transmission_Weight=.72,IOR=1.36,Subsurface_Weight=1.,Subsurface_Scale=.3,Coat_Weight=1.,Coat_Roughness=.02); b=nodes(m)[1]; c=lin(COL[j]); b.inputs['Subsurface Radius'].default_value=[.25+c[i] for i in range(3)]; b.inputs['Emission Color'].default_value=c; b.inputs['Emission Strength'].default_value=(.42 if j==3 else .2)*k; return m
LIQ=[liquid(j) for j in range(8)]
bubble=mat('bub','#ffffff',.05,Alpha=.38,Coat_Weight=1.)
# light: a window high on the left, a weaker one to the right, a dim warm room; all far away, so every piece is lit alike wherever it lies
def room():
    H,W=512,1024; e=np.zeros((H,W,4),np.float32); v=np.linspace(-90,90,H)[:,None]; u=np.linspace(-180,180,W)[None]; e[...,3]=1
    base=.09+.2*np.clip((v+20)/110,0,1); e[...,:3]=base[...,None]*np.array([1.,.97,.92])
    el,az=np.radians(v),np.radians(u); d=np.stack([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)*np.ones_like(az)],-1)
    def pane(at,w,h,power,col,cross=False,soft=.03):
        c=np.array(at,float); c/=np.linalg.norm(c); r=np.cross(c,[0,0,1.]) ; r/=np.linalg.norm(r); up=np.cross(r,c); z=np.clip(d@c,1e-3,None); a=(d@r)/z; b=(d@up)/z; m=(np.clip((w-abs(a))/soft,0,1)*np.clip((h-abs(b))/soft,0,1))*(d@c>0)
        if cross: m*=1-np.clip((.03-np.minimum(abs(a),abs(b)))/.015,0,1)*.9
        e[...,:3]+=m[...,None]*power*np.array(col)
    pane((-.75,.95,1.25),.46,.58,17,(1.,.95,.87),True); pane((1.4,-.1,.8),.25,.6,1.7,(.75,.88,1.)); pane((0,-1.5,.75),.9,.12,.8,(1,.9,.8))
    im=bpy.data.images.new('room',W,H,float_buffer=True); im.pixels.foreach_set(e.ravel()); im.update(); w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; t=w.node_tree; n=t.nodes.new('ShaderNodeTexEnvironment'); n.image=im; t.links.new(n.outputs[0],t.nodes['Background'].inputs[0]); t.nodes['Background'].inputs[1].default_value=1.
room()
def shoot(name,x0,y0,w,h,spp,clear=False,px=PX,lift=0):   # the part of the table x0..x0+w, y0..y0+h (design units, at height `lift`)
    cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; o=bpy.data.objects.new('c',cam); sc.collection.objects.link(o); sc.camera=o
    c=Vector(((x0+w/2)/100,-(y0+h/2)/100,lift/100)); d=Vector((0,-math.sin(T),math.cos(T))); o.location=c+d*20; o.rotation_euler=(T,0,0); cam.clip_end=60
    W,H=round(w*px),round(h*px*math.cos(T)); sc.render.resolution_x=W; sc.render.resolution_y=H; cam.sensor_fit='HORIZONTAL'; cam.ortho_scale=w/100
    r=sc.render; r.engine='CYCLES'; r.film_transparent=clear; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'; r.image_settings.color_depth='8'; c=sc.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=8; c.transmission_bounces=6; c.caustics_refractive=True; c.diffuse_bounces=3; c.glossy_bounces=3; c.transparent_max_bounces=8; c.sample_clamp_indirect=4
    sc.view_settings.view_transform='Khronos PBR Neutral'; sc.view_settings.exposure=float(EXPO); r.filepath=OUT+name+'.png'; bpy.ops.render.render(write_still=True)
    from PIL import Image; Image.open(r.filepath).resize((W,round(h*px)),Image.LANCZOS).save(r.filepath)
EXPO=0
