"""Run in a background Blender session. Convert the supplied campus to the project's east/up/north coordinates."""
from pathlib import Path
import bpy, numpy as np, json, os
from collections import defaultdict
wd=Path(__file__).resolve().parents[1]/'.work'
wd.mkdir(exist_ok=True)
os.chdir(wd)
scene=bpy.context.scene
deps=bpy.context.evaluated_depsgraph_get()
print(bpy.data.filepath, len(scene.objects),flush=True)
forest=defaultdict(list)
parts=[]
def read(data,prop,n=1,typ='f'):
    a=np.empty((len(data),n),typ)
    data.foreach_get(prop,a.ravel())
    return a
def geometry(m):
    m.calc_loop_triangles()
    tr=read(m.loop_triangles,'loops',3,'i')[:,[0,2,1]]
    ix=read(m.loops,'vertex_index',1,'i').ravel()[tr]
    vert=read(m.vertices,'co',3)[:,[0,2,1]][ix]
    ids=read(m.loop_triangles,'material_index',1,'i').ravel()
    if m.color_attributes:
        c=m.color_attributes[0]
        rgb=read(c.data,'color_srgb',4)[(tr if c.domain=='CORNER' else ix)[:,0],:3]*255
        kind=np.array([int(a.name[:2]) for a in m.materials])[ids]
    else:
        palette=[]
        for a in m.materials:
            rgb=(193,181,169)
            if '红花岗' in a.name:rgb=(144,75,55)
            if '芝麻灰' in a.name:rgb=(151,143,130)
            if '鎏金' in a.name:rgb=(234,171,79)
            if '瞳' in a.name or '虹膜' in a.name:rgb=(112,103,96)
            palette.append(rgb)
        rgb=np.array(palette)[ids]
        kind=np.full(len(ids),13)
    return np.column_stack([vert.reshape(-1,9),rgb,kind]).astype('f')
def transform(o):
    mat=np.array(o.matrix_world,dtype='f')[[0,2,1]][:,[0,2,1,3]]
    mat[:,3]-=[180.,0.,-421.]
    return mat
for o in scene.objects:
    if o.type!='MESH' or o.hide_render or o.name.startswith(('飞鸽','三好坞 · 水中游鱼与涟漪','建筑标识 · ')):continue
    m=o.data
    mat=transform(o)
    if m.name.endswith(('近','中','远')):
        if m.name not in forest:
            np.save(m.name,geometry(m))
        forest[m.name].append(mat.tolist())
        continue
    obj=o.evaluated_get(deps)
    g=geometry(obj.data)
    pos=g[:,:9].reshape(-1,3)
    g[:,:9]=(pos@mat[:,:3].T+mat[:,3]).reshape(-1,9)
    if o.name.startswith('周边街区 · 地表'):g[:,12]=28
    # Break ties between overlapping layers of walkways, without touching the source.
    if o.name.startswith('道路与操场'):
        g[g[:,12]==24,1:9:3]+=.002
    if o.name.startswith(("四平路正门","正门校徽","国立柱 · ","校门原题字")):
        if o.name.startswith("校门原题字"):np.save("题字",g)
        continue
    parts.append(g)
    print(o.name,len(g),flush=True)
np.save('site',np.vstack(parts))
Path('groves.json').write_text(json.dumps(forest,ensure_ascii=False))
print('saved',len(forest),'tree meshes',sum(map(len,forest.values())),'instances',sum(map(len,parts)),'fixed triangles',flush=True)
