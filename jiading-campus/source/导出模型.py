"""在安装 bpy 5.2 的 Python 中运行，读取《湖风》装配数据并写出自包含的 Blender 工程。"""
from pathlib import Path
from math import pi,atan2
import csv
import bpy
import numpy as np
from mathutils import Vector,Matrix
import 几何,泛舟,风与水

src=Path(__file__).resolve().parent
work=src.parent/'.work'
target=src.parents[1]/'私有模型'/'同济大学嘉定校区.blend'
species=('香樟1','梧桐1','银杏0','樱花2','水杉0','红枫1')
pigment='Col'
sun=Vector((-.67431,-.40469,.61767))
labels={0:'抹灰',1:'砖石',2:'草坪',3:'屋顶',4:'镀膜玻璃',6:'湖水',7:'浅砖',9:'金属',10:'栈道木',
        11:'喷漆',12:'灯罩',13:'岩石',14:'树皮',15:'绿叶',16:'花与红叶',22:'石材',24:'广场铺地',25:'路面',26:'街区立面',28:'远景',35:'赭石',37:'花叶',18:'草梢',90:'蓝旗布',91:'国旗布',92:'白旗布'}

def material(k):
    name=f'{k:02d} · '+labels.get(k,'建筑饰面')
    if name in bpy.data.materials:return bpy.data.materials[name]
    m=bpy.data.materials.new(name)
    nodes,links=m.node_tree.nodes,m.node_tree.links
    shader=nodes.get('Principled BSDF')
    v=nodes.new('ShaderNodeVertexColor');v.layer_name=pigment;v.location=(-720,300)
    color=v.outputs['Color']
    if k in (14,15,16):
        info=nodes.new('ShaderNodeObjectInfo');info.location=(-720,65)
        tint=nodes.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.location=(-390,265)
        tint.inputs[0].default_value=1.
        links.new(color,tint.inputs[1]);links.new(info.outputs['Color'],tint.inputs[2])
        color=tint.outputs[0]
    links.new(color,shader.inputs['Base Color'])
    shader.inputs['Roughness'].default_value={4:.16,6:.105,9:.33,11:.5,12:.35}.get(k,.78)
    shader.inputs['Metallic'].default_value={4:.48,9:.58}.get(k,0.)
    if k in (4,6):
        shader.inputs['IOR'].default_value=1.333 if k==6 else 1.50
        shader.inputs['Coat Weight'].default_value=.7
        shader.inputs['Coat Roughness'].default_value=.09
    if k==12:
        shader.inputs['Emission Color'].default_value=(1,.94,.82,1)
        shader.inputs['Emission Strength'].default_value=2.
    if k in (2,6,13,22,25):
        pos=nodes.new('ShaderNodeNewGeometry');pos.location=(-930,-60)
        n=nodes.new('ShaderNodeTexNoise');n.location=(-685,-60)
        n.inputs['Scale'].default_value={2:4.,6:1.7,13:3.,22:10.,25:23.}[k]
        n.inputs['Detail'].default_value=3.
        if k==6:
            n.noise_dimensions='4D'
            for f,value in [(1,0),(1920,32.)]:
                n.inputs['W'].default_value=value
                n.inputs['W'].keyframe_insert(data_path='default_value',frame=f)
        bump=nodes.new('ShaderNodeBump');bump.location=(-385,-75)
        bump.inputs['Strength'].default_value=.31 if k==6 else .18
        bump.inputs['Distance'].default_value=.09 if k==6 else .025
        links.new(pos.outputs['Position'],n.inputs['Vector'])
        links.new(n.outputs['Fac'],bump.inputs['Height'])
        links.new(bump.outputs['Normal'],shader.inputs['Normal'])
    return m

def mesh(name,a,tree=False):
    # 逐面原色存入面角属性，共边只存一组顶点，避免在材质交界处串色。
    p=a[:,:9].reshape(-1,3)
    origin=np.zeros(3,'f') if tree else (p.min(0)+p.max(0))*.5
    if not tree:origin[2]=p[:,2].min()
    points,indices=np.unique(p,axis=0,return_inverse=True)
    m=bpy.data.meshes.new(name)
    m.vertices.add(len(points));m.loops.add(len(p));m.polygons.add(len(a))
    m.vertices.foreach_set('co',(points-origin).astype('f').ravel())
    m.loops.foreach_set('vertex_index',indices.astype('i').ravel())
    m.polygons.foreach_set('loop_start',np.arange(0,len(p),3,dtype='i'))
    k,mi=np.unique(a[:,12].astype(int),return_inverse=True)
    for t in k:m.materials.append(material(t))
    m.polygons.foreach_set('material_index',mi.astype('i'))
    c=m.color_attributes.new(name=pigment,type='BYTE_COLOR',domain='CORNER')
    rgba=np.ones((len(a),4),'f')
    rgba[:,:3]=np.clip(a[:,9:12]/255.,0.,1.)
    c.data.foreach_set('color_srgb',rgba.repeat(3,axis=0).ravel())
    m.update(calc_edges=True)
    if m.validate():print('清除重复或无效面',name,len(a)-len(m.polygons),flush=True)
    return m,origin

def place(group,name,data,location):
    col=bpy.data.collections.get(group)
    if col is None:
        col=bpy.data.collections.new(group)
        bpy.context.scene.collection.children.link(col)
    obj=bpy.data.objects.new(name,data)
    obj.location=location
    col.objects.link(obj)
    return obj

def category(name):
    for group,keywords in (
        ('01 地标','满天星广场 嘉园广场 承前 启后 同心楼 济人楼 济事楼 同德楼 嘉图 图书馆 蝴蝶桥 仰望星空 艺嘉楼'),
        ('02 运动','运动场 田径 篮球 网球 体育 羽毛球 高尔夫'),
        ('03 教学与科研','安楼 博楼 诚楼 德楼 迩楼 复楼 广楼 华楼 教学 教室 馆 学院 实验 工程 研究 风洞'),
        ('04 生活','友园 朋园 公寓 宿舍 餐厅 食堂 餐饮 驿站'),
        ('05 道路与景观','路 桥 河 济海 湖 水 绿篱 沿岸 草 车 灯 围栏 广场 校园 地表 铺装 园林'),
        ('06 环境','外围 远景 周边 街区 城市')):
        if any(word in name for word in keywords.split()):return 'COL_'+group
    return 'COL_07 其他建筑'

def breeze(obj,k):
    m=obj.data
    co=np.empty(len(m.vertices)*3,'f')
    m.vertices.foreach_get('co',co)
    local=co.reshape(-1,3)
    pos=local+np.asarray(obj.location,'f')
    if k>=90:
        def cloth(t):return (风与水.flutter(pos,k-90,t)-np.asarray(obj.location,'f')).astype('f').ravel()
        m.vertices.foreach_set('co',cloth(0))
        obj.shape_key_add(name='起幅')
        keys=m.shape_keys;keys.use_relative=False
        for i in range(1,31):
            pose=obj.shape_key_add(name=f'风中旗面 {i:02}',from_mix=False)
            pose.data.foreach_set('co',cloth(i/15))
        for frame,time in [(1,0),(61,pose.frame)]:
            keys.eval_time=time
            keys.keyframe_insert(data_path='eval_time',frame=frame)
    else:
        obj.shape_key_add(name='草根')
        keys=m.shape_keys
        phase=pos[:,0]*.55-pos[:,1]*.38+pos[:,2]*.42
        tip=np.clip((pos[:,2]-.046)/.129,0,1)
        amp=tip**2*(3-2*tip)*.022
        for j,wave in enumerate([np.sin(phase),np.cos(phase)]):
            pose=obj.shape_key_add(name=['风起','风落'][j],from_mix=False)
            v=local+np.outer(wave*amp,[-.82,.57,.074])
            pose.data.foreach_set('co',v.astype('f').ravel())
            pose.slider_min=-1.
            for f in range(0,121,10):
                pose.value=np.cos(pi*f/60-j*pi/2)
                pose.keyframe_insert(data_path='value',frame=f+1)
    anim=keys.animation_data
    for curve in anim.action.layers[0].strips[0].channelbag(anim.action_slot).fcurves:
        for key in curve.keyframe_points:key.interpolation='LINEAR'
        curve.modifiers.new('CYCLES')

def kayaking():
    matrices=np.fromfile(work/'paddle.bin','f').reshape(-1,19,4,4).swapaxes(2,3)
    mats=matrices[:,:,[0,2,1,3],:][:,:,:,[0,2,1,3]]
    for j,name in enumerate(泛舟.build()):
        m,origin=mesh(name,几何.parts[name])
        obj=place('COL_11 济海 · 三人划桨',name,m,(0,0,0))
        obj.rotation_mode='QUATERNION'
        last=None
        for f,mat in enumerate(mats[:-1,j],1):
            r=Matrix(mat[:3,:3]).to_quaternion()
            if last is not None and r.dot(last)<0:r.negate()
            last=r
            obj.rotation_quaternion=r
            obj.location=mat[:3,:3]@origin+mat[:3,3]
            obj.keyframe_insert(data_path='rotation_quaternion',frame=f)
            obj.keyframe_insert(data_path='location',frame=f)
        anim=obj.animation_data
        for c in anim.action.layers[0].strips[0].channelbag(anim.action_slot).fcurves:
            for point in c.keyframe_points:point.interpolation='LINEAR'

def campus():
    with np.load(work/'校园.npz') as scene:
        for name,a in scene.items():
            obj=place(category(name),name,*mesh(name,a))
            obj['来源三角面数']=len(a)
            if name.endswith(('蓝旗','国旗','白旗','随风草梢')):breeze(obj,int(a[0,12]))
    trees=np.load(work/'园林.npy')
    for j,sp in enumerate(species):
        copies=trees[trees[:,7]==j]
        if not len(copies):continue
        # 树模源数据以 Y 为高度，交换两轴时反转三角形绕序。
        a=np.load(work/(sp+'远.npy'))[:,[0,2,1,6,8,7,3,5,4,9,10,11,12]]
        m,_=mesh(sp+'远',a,True)
        for i,(x,h,y,tone,u,v,s,_) in enumerate(copies):
            tree=place('COL_08 园林 · '+sp[:-1],f'{sp[:-1]} · {i+1:04d}',m,(x,y,h))
            tree.rotation_euler.z=atan2(v,u)
            tree.scale=(s,s,s)
            tree.color=(*([float(tone)**2.2]*3),1.)

def daylight(sc):
    for x in (186,202,218,231):
        strip=bpy.data.lights.new('羽毛球馆 · 顶灯','AREA')
        strip.shape='RECTANGLE';strip.size=11;strip.size_y=15;strip.energy=2750
        strip.color=(1,.966,.924)
        place('COL_09 光照','LGT_场馆照明 '+str(x),strip,(x,656.3,12.89))
    world=bpy.data.worlds.new('晴空 · HDR')
    sc.world=world
    n,l=world.node_tree.nodes,world.node_tree.links
    env=n.new('ShaderNodeTexEnvironment');env.location=(-570,285)
    env.image=bpy.data.images.load(str(src.parent/'材质/sky.hdr'))
    env.image.pack();env.image.filepath='//../视频制作/材质/sky.hdr'
    v=n.new('ShaderNodeTexCoord');v.location=(-1070,285)
    rot=n.new('ShaderNodeMapping');rot.location=(-835,285)
    # HDR 太阳中心横坐标约为 2458 / 4096，令天空与日照方向一致。
    rot.inputs['Rotation'].default_value[2]=2*pi*(.5-2458/4096)-atan2(sun.y,sun.x)
    l.new(v.outputs['Generated'],rot.inputs['Vector'])
    l.new(rot.outputs['Vector'],env.inputs['Vector'])
    l.new(env.outputs['Color'],n['Background'].inputs['Color'])
    n['Background'].inputs['Strength'].default_value=1.15
    light=bpy.data.lights.new('日光','SUN')
    light.energy=3.3;light.color=(1.,.945,.84);light.angle=.018
    lamp=place('COL_09 光照','LGT_西南日光',light,(-320,-200,350))
    lamp.rotation_euler=(-sun).to_track_quat('-Z','Y').to_euler()

def cameras(sc,frames):
    labels={}
    sheet=src/'镜头表.csv'
    if sheet.exists():
        with sheet.open(encoding='utf-8-sig') as f:
            for row in list(csv.reader(f))[1:]:labels[int(row[4])]=row[1]
    cuts=np.r_[0,np.flatnonzero(np.diff(frames[:,10]))+1]
    for j,a in enumerate(cuts):
        sc.timeline_markers.new(f'{j+1:02d} '+labels.get(a+1,'镜头 '+str(int(frames[a,10]))),frame=int(a)+1)
    data=bpy.data.cameras.new('湖风 · 36 mm 画幅')
    data.sensor_width=36;data.sensor_fit='HORIZONTAL';data.clip_end=8000;data.clip_start=.08
    cam=place('COL_10 摄影机','CAM_湖风 · MV',data,(0,0,0))
    sc.camera=cam
    for i,(x,h,y,yaw,pitch,mm,focus,*_) in enumerate(frames,1):
        cam.location=(x,y,h);cam.rotation_euler=(pi/2+pitch,0,-yaw)
        data.lens=mm;data.dof.focus_distance=focus
        cam.keyframe_insert(data_path='location',frame=i)
        cam.keyframe_insert(data_path='rotation_euler',frame=i)
        data.keyframe_insert(data_path='lens',frame=i)
        data.keyframe_insert(data_path='dof.focus_distance',frame=i)
    for ob in [cam,data]:
        for c in ob.animation_data.action.layers[0].strips[0].channelbag(ob.animation_data.action_slot).fcurves:
            for key in c.keyframe_points:key.interpolation='LINEAR'
            for cut in cuts[1:]:c.keyframe_points[int(cut)-1].interpolation='CONSTANT'
            c.update()
    pano=bpy.data.cameras.new('济海 · 等距柱状')
    pano.type='PANO';pano.panorama_type='EQUIRECTANGULAR';pano.clip_end=8000
    other=place('COL_10 摄影机','CAM_济海 · 360°',pano,(-172,92,38))
    other.rotation_euler=(pi/2,0,0)
    sc.frame_set(1)

def export(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    sc=bpy.context.scene
    sc.name='湖风 · 同济大学嘉定校区'
    sc.unit_settings.system='METRIC'
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU';sc.cycles.samples=24;sc.cycles.max_bounces=2
    sc.cycles.use_denoising=True
    sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.16
    sc.render.resolution_x=3840;sc.render.resolution_y=2160;sc.render.resolution_percentage=100
    sc.render.fps=30;sc.sync_mode='AUDIO_SYNC'
    frames=np.fromfile(work/'camera.bin','f').reshape(-1,14)
    sc.frame_start=1;sc.frame_end=len(frames)
    kayaking()
    campus()
    daylight(sc)
    cameras(sc,frames)
    audio=sc.sequence_editor_create().strips.new_sound('湖风 · 配乐',str(src.parent/'湖风.wav'),1,1)
    audio.sound.pack();audio.sound.filepath='//../视频制作/湖风.wav'
    sc['底图']='© OpenStreetMap contributors · ODbL 1.0 · https://www.openstreetmap.org/copyright'
    sc['地理原点']='东经 121.2093181°，北纬 31.2865184°。X 向东，Y 向北，Z 向上。'
    sc['素材']='天空与表面贴图来源 Poly Haven · CC0。钢琴采样 Alexander Holm · CC BY 3.0。'
    bpy.data.texts.new('关于湖风.txt').write(f"""同济大学嘉定校区 · 湖风

{sc['地理原点']}
外景依据公开轮廓和照片做艺术重建，建筑细部和植被为估计。
默认视口显示顶点色，使用渲染预览查看日照与反射。
MV 摄影机与三人艇逐帧记录，旗帜与近景草梢使用形态键。声音已打包。\n影片用独立 Metal 渲染，飞鸟、花瓣、船尾波纹、动态树叶和片名在成片中可见。\n第 136 帧旗台，第 781 帧划桨，第 961 帧起校前四楼，第 1321 帧满天星广场，第 1531 帧羽毛球馆，第 1621 帧艺嘉楼前草坪。
默认使用 Cycles。选择济海全景相机，使用 2∶1 画幅即可输出等距柱状全景。

{sc['底图']}
https://opendatacommons.org/licenses/odbl/1-0/
{sc['素材']}
https://polyhaven.com/license
https://creativecommons.org/licenses/by/3.0/
""")
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            v=area.spaces.active
            v.clip_start=.1;v.clip_end=9500;v.lens=45;v.overlay.show_overlays=False
            v.shading.type='SOLID';v.shading.color_type='VERTEX';v.shading.light='STUDIO';v.shading.studio_light='outdoor.sl'
            v.shading.show_object_outline=False;v.shading.show_specular_highlight=False
            v.shading.use_scene_world=True;v.shading.use_scene_lights=True
            r=v.region_3d
            r.view_perspective='PERSP';r.view_location=(0,104,0);r.view_distance=1720
            r.view_rotation=Vector((.48,.65,-.79)).to_track_quat('-Z','Y')
    assert audio.sound.packed_file and len(sc.timeline_markers)
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False,check_existing=False)
    print('已写出',path,len(sc.objects),'对象',len(bpy.data.meshes),'网格',len(bpy.data.materials),'材质',len(frames),'帧',flush=True)

if __name__=='__main__':
    assert (work/'camera.bin').stat().st_size==1920*14*4
    export(target)
