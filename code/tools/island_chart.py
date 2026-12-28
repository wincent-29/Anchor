# Gambar pulau dari atas untuk Sea Chart (Client/Ui/MapView): model .glb + tanaman Plan.Decor, warna bahan sama dengan Studio.
# Dari code/: python tools/island_chart.py <folder keluar> [Id prefab ...]   (kosong = semua; "Fortress" juga bisa)
# Keluar: <Id>.png (1024, latar transparan, air dangkal & buih digambar di sini) + spans.json (lebar gambar dalam stud,
# disalin ke IslandChartsConfig). Model direvisi = jalankan lagi, unggah, ganti ID-nya.
# island_chart_tones.json = rata-rata ColorMap x SurfaceAppearance.Color tiap bahan di ServerStorage.Assets.
import json, os, subprocess, sys
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..').replace('\\','/')
BLENDER=r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
SIZE=1024; WATER=-4.0 # permukaan laut relatif permukaan tanah pulau
# Id: (berkas model, nama Plan, model wujud tambahan)
ISLANDS={'Fortress':('Fortress','Fortress',None),
 'T1_Palms':('IslandThreePalms','ThreePalms',None),'T1_MossyHollow':('IslandMossyHollow','MossyHollow',None),
 'T1_OldCampsite':('IslandOldCampsite','OldCampsite',None),'T1_VerdantGorge':('IslandVerdantGorge','VerdantGorge',None),
 'T1_MistyPines':('IslandMistyPines','MistyPines',None),'T1_AmberMeadow':('IslandAmberMeadow','AmberMeadow',None),
 'T2_ShipbreakerYard':('IslandShipbreakerYard','ShipbreakerYard',None),'T2_Outpost':('IslandRaiderOutpost','RaiderOutpost',None),
 'T2_Lighthouse':('IslandLighthousePoint','LighthousePoint',None),'T2_Harbor':('IslandAbandonedHarbor','AbandonedHarbor',None),
 'T2_SailorsRest':('IslandSailorsRest','SailorsRest',None),'T2_SmugglersDen':('IslandSmugglersDen','SmugglersDen',None),
 'T3_CorsairsHollow':('IslandCorsairsHollow','CorsairsHollow',None),'T3_TimberfallChute':('IslandTimberfallChute','TimberfallChute',None),
 'T3_FloodgateValley':('IslandFloodgateValley','FloodgateValley',None),'T3_PinewatchFort':('IslandPinewatchFort','PinewatchFort',None),
 'DS1_SignalCove':('IslandSignalCove','SignalCove',None),'DS3_RedtideHold':('IslandRedtideHold','RedtideHold',None),
 'DS2_Havenbrook':('IslandHavenbrook','Havenbrook','IslandHavenbrookRuin'),
 'DS2_Havenbrook_Rebuilt':('IslandHavenbrook','Havenbrook','IslandHavenbrookRebuilt')}

def finish(path):   # gaya peta laut kuno: warna diredam, garis tinta di tiap beda tinggi, air dangkal & garis pantai bertinta
    import numpy as np
    from PIL import Image, ImageFilter
    im=Image.open(path).convert('RGBA'); a=im.getchannel('A'); w,h=im.size
    soft=lambda m,r: np.asarray(m.filter(ImageFilter.GaussianBlur(r)),float)/255
    grow=lambda r: Image.fromarray(((np.asarray(solid.filter(ImageFilter.GaussianBlur(r)),float)>10)*255).astype('uint8'))
    solid=a.point(lambda v:255 if v>100 else 0)
    def over(base,color,alpha):
        c=np.array(color,float)/255; al=alpha[...,None]; oa=al+base[...,3:]*(1-al)
        return np.concatenate([np.where(oa>0,(c*al+base[...,:3]*base[...,3:]*(1-al))/np.maximum(oa,1e-6),c),oa],2)
    out=np.zeros((h,w,4)); out[...,:3]=np.array((176,204,190))/255
    for r,color,al in ((24,(168,200,190),.45),(12,(190,212,194),.6),(5,(214,218,190),.75)):
        zone=grow(r); out=over(out,color,soft(zone,1.2)*al)
        edge=Image.fromarray(np.asarray(zone.filter(ImageFilter.MaxFilter(3)))-np.asarray(zone)); out=over(out,(88,96,84),soft(edge,.6)*.55)
    out=over(out,(58,40,24),soft(solid.filter(ImageFilter.MaxFilter(5)),.7))
    land=np.asarray(im,float)/255; al=land[...,3:]; rgb=land[...,:3]
    grey=(rgb@np.array((.3,.59,.11)))[...,None]
    rgb=grey+(rgb-grey)*.58; rgb=rgb**.9; rgb=rgb*(1-.26)+(rgb*np.array((1.06,.95,.74)))*.26; rgb=rgb*.86+np.array((.93,.85,.68))*.12
    z=np.asarray(Image.open(path[:-4]+'.z.png').convert('L'),float)*1.0; ink=np.zeros((h,w))
    for ax in (0,1):
        d=np.abs(np.diff(z,axis=ax,append=np.take(z,[-1],axis=ax))); ink=np.maximum(ink,np.clip((d-2.2)/9,0,1))
    ink=soft(Image.fromarray((ink*255).astype('uint8')),.55)[...,None]*.62
    rgb=rgb*(1-ink)+np.array((.2,.13,.08))*ink
    rng=np.random.default_rng(7); grain=np.asarray(Image.fromarray((rng.random((h//2,w//2))*255).astype('uint8')).resize((w,h),Image.BICUBIC).filter(ImageFilter.GaussianBlur(.8)),float)/255-.5
    rgb=rgb*(1+grain[...,None]*.16)
    rgb=rgb*al+out[...,:3]*(1-al); oa=al+out[...,3:]*(1-al)
    Image.fromarray((np.concatenate([rgb,oa],2)*255+.5).clip(0,255).astype('uint8')).save(path,optimize=True); os.remove(path[:-4]+'.z.png')

def main():
    out=sys.argv[1]; os.makedirs(out,exist_ok=True); ids=sys.argv[2:] or list(ISLANDS)
    sys.path.insert(0,ROOT+'/assets/models/source'); import luau_config
    tones=json.load(open(HERE+'/island_chart_tones.json')); spans={}
    if os.path.exists(out+'/spans.json'): spans=json.load(open(out+'/spans.json'))
    for id in ids:
        model,plan,extra=ISLANDS[id]
        decor=luau_config.load(f'{ROOT}/src/shared/Config/Plans/{plan}Plan.luau').get('Decor') or []
        job=dict(id=id,models=ROOT+'/assets/models',files=[model]+([extra] if extra else []),decor=decor,tones=tones[id.replace('_Rebuilt','')],out=os.path.abspath(out).replace('\\','/'),size=SIZE,water=WATER)
        path=f'{out}/{id}.job.json'; json.dump(job,open(path,'w'))
        r=subprocess.run([BLENDER,'--background','--factory-startup','--python-exit-code','1','--python',os.path.abspath(__file__),'--',os.path.abspath(path)],capture_output=True,text=True)
        os.remove(path)
        if r.returncode: sys.exit(r.stdout[-1500:]+r.stderr[-3000:])
        info=[l for l in r.stdout.splitlines() if l.startswith('CHART ')]; print(id,*info,flush=True)
        spans[id]=float(info[-1].split()[1]); finish(f'{out}/{id}.png')
        json.dump(spans,open(out+'/spans.json','w'),indent=1)

def render(job):
    import bpy, math, re
    from mathutils import Matrix, Vector
    scene=bpy.context.scene
    for o in list(scene.objects): bpy.data.objects.remove(o)
    def load(file):
        before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f"{job['models']}/{file}.glb"); bpy.context.view_layer.update()
        return [o for o in bpy.data.objects if o not in before]
    lin=lambda h:[((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in (0,2,4))]
    flat={}
    def tone(name):   # warna Studio + bercak halus supaya bidang luas tidak polos
        if name in flat: return flat[name]
        m=bpy.data.materials.new('T_'+name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=1
        base=lin(job['tones'][name]); soft=name in ('Grass','Sand','Rock','RockDark','Cliff','CliffDark','Soil','TownRock')
        g=nt.nodes.new('ShaderNodeNewGeometry'); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.09 if soft else .35; n.inputs['Detail'].default_value=5
        r=nt.nodes.new('ShaderNodeValToRGB'); k=.26 if soft else .12
        r.color_ramp.elements[0].position=.36; r.color_ramp.elements[1].position=.64
        r.color_ramp.elements[0].color=[c*(1-k) for c in base]+[1]; r.color_ramp.elements[1].color=[min(1,c*(1+k)) for c in base]+[1]
        nt.links.new(g.outputs['Position'],n.inputs['Vector']); nt.links.new(n.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color'])
        flat[name]=m; return m
    land=[]
    for file in job['files']:
        for o in load(file):
            if o.type!='MESH': continue
            suffix=re.sub(r'\.\d+$','',o.name).split('_')[-1]
            if file=='Fortress' and re.match(r'(Leaf|Plant|Yard|FortBarrel)',o.name): o.hide_render=True; continue   # cetakan di titik asal
            if suffix=='Rock' and 'TownRock' in job['tones'] and re.match('Town|Stair',o.name): suffix='TownRock'
            if suffix not in job['tones']: print('CHART-TANPA-WARNA',o.name); suffix='Rock'
            m=tone(suffix); o.data=o.data.copy(); o.data.materials.clear(); o.data.materials.append(m)
            for p in o.data.polygons: p.material_index=0
            land.append(o)
    # cetakan tanaman: ThemePlants (nama = awalan node), kit tropis Lobby, dan tanaman Fortress
    kits=['MistForest','GorgeForest','PineForest','PineStump','BogPlants','BirchMeadow','RedwoodForest']; molds={}
    need={d['Name'] for d in job['decor']}
    def mold(name):
        if name in molds: return molds[name]
        found=[]
        if name.startswith('AO_') and os.path.exists(f"{job['models']}/{name}.glb"): found=[o for o in load(name) if o.type=='MESH']
        else:
            for kit in kits+['Fortress']:
                if kit not in loaded: loaded[kit]=[o for o in load(kit) if o.type=='MESH']
                found=[o for o in loaded[kit] if re.sub(r'\.\d+$','',o.name).rsplit('_',1)[0]==name]
                if found: break
        for o in found:
            if o.name.startswith('Plant'): o.data.materials.clear(); o.data.materials.append(tone('Foliage'))
        for o in found:   # semak Lobby: teksturnya putih di Blender, pakai warna Studio dan bentuk daunnya saja
            if name=='AO_TropicalBush':
                for m in o.data.materials:
                    b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); s=b.inputs['Base Color']
                    for l in list(s.links): m.node_tree.links.remove(l)
                    s.default_value=lin('356224' if 'Core' in o.name else '56812b')+[1]
        molds[name]=found
        if not found: print('CHART-TANPA-CETAKAN',name)
        return found
    loaded={}; copies=[]
    for d in job['decor']:
        x,y,z=d['Position']; s=d.get('Scale') or 1
        place=Matrix.Translation((x,-z,y))@Matrix.Rotation(math.radians(d.get('Yaw') or 0),4,'Z')@Matrix.Scale(s,4)
        for o in mold(d['Name']):
            c=bpy.data.objects.new('D',o.data); c.matrix_world=place@o.matrix_world; scene.collection.objects.link(c); copies.append(c)
    keep=set(land+copies)
    for o in scene.objects:
        if o not in keep: o.hide_render=True
    # lebar gambar: semua daratan di atas air, berpusat di pusat pulau (titik putarnya di peta)
    reach=0; peak=0
    for o in land:
        w=o.matrix_world
        for v in o.data.vertices:
            p=w@v.co
            if p.z>job['water']: reach=max(reach,abs(p.x),abs(p.y)); peak=max(peak,p.z)
    for o in copies: peak=max(peak,*((o.matrix_world@Vector(c)).z for c in o.bound_box))
    span=math.ceil(reach*2*1.13)
    s=next((o for o in land if o.name.startswith(('Shore_Sand','Ground_Sand','Beach_Sand'))),None)
    if s: c=sum((s.matrix_world@Vector(v) for v in s.bound_box),Vector())/8; print('CHART-PUSAT',s.name,round(c.x,1),round(c.z,1),round(-c.y,1))
    cam=bpy.data.objects.new('Cam',bpy.data.cameras.new('Cam')); scene.collection.objects.link(cam); scene.camera=cam
    cam.data.type='ORTHO'; cam.data.ortho_scale=span; cam.location=(0,0,peak+10); cam.data.clip_start=.1; cam.data.clip_end=peak+10-job['water']
    sun=bpy.data.objects.new('Sun',bpy.data.lights.new('Sun','SUN')); scene.collection.objects.link(sun); sun.data.energy=2.6; sun.data.angle=.35; sun.data.color=(1,.95,.84); sun.rotation_euler=(math.radians(-32),math.radians(-28),0)
    world=bpy.data.worlds.new('W'); scene.world=world; world.use_nodes=True; bg=world.node_tree.nodes['Background']; bg.inputs[0].default_value=(.86,.93,1,1); bg.inputs[1].default_value=1.25
    scene.render.engine='CYCLES'; scene.cycles.samples=48; scene.cycles.use_denoising=True; scene.cycles.max_bounces=3; scene.cycles.transparent_max_bounces=96
    try:
        pref=bpy.context.preferences.addons['cycles'].preferences
        for kind in ('OPTIX','CUDA','HIP'):
            try: pref.compute_device_type=kind
            except TypeError: continue
            pref.get_devices()
            if any(d.type==kind for d in pref.devices):
                for d in pref.devices: d.use=d.type==kind
                scene.cycles.device='GPU'; break
    except Exception as e: print('CPU',e)
    scene.render.film_transparent=True; scene.view_settings.view_transform='Standard'
    scene.render.resolution_x=scene.render.resolution_y=job['size']; scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGBA'
    scene.render.filepath=f"{job['out']}/{job['id']}.png"; bpy.ops.render.render(write_still=True)
    # gambar kedua: tinggi permukaan (untuk garis tinta), 0 = air, 1 = puncak
    m=bpy.data.materials.new('Height'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    g=nt.nodes.new('ShaderNodeNewGeometry'); s=nt.nodes.new('ShaderNodeSeparateXYZ'); f=nt.nodes.new('ShaderNodeMapRange'); e=nt.nodes.new('ShaderNodeEmission'); q=nt.nodes.new('ShaderNodeOutputMaterial')
    f.inputs['From Min'].default_value=job['water']; f.inputs['From Max'].default_value=max(peak,40)
    nt.links.new(g.outputs['Position'],s.inputs[0]); nt.links.new(s.outputs[2],f.inputs['Value']); nt.links.new(f.outputs[0],e.inputs[0]); nt.links.new(e.outputs[0],q.inputs[0])
    for o in copies: o.hide_render=o.dimensions.z<9   # rumput & pakis tidak bergaris
    scene.view_layers[0].material_override=m; scene.cycles.samples=4; scene.cycles.use_denoising=False; scene.view_settings.view_transform='Raw'
    scene.render.filepath=f"{job['out']}/{job['id']}.z.png"; bpy.ops.render.render(write_still=True)
    print('CHART',span)

if __name__=='__main__':
    if '--' in sys.argv: render(json.load(open(sys.argv[sys.argv.index('--')+1])))
    else: main()
