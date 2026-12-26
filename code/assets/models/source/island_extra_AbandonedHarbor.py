# Abandoned Harbor di island_model.py: hanya tiga pulau kecil yang dibuat di sini (pasir, rumput, batu). Dermaga, bangunan, dan bangkai diambil dari
# HarborDocks.blend (harbor_docks.py), kapal andalan dari HarborFlagship.blend (harbor_flagship.py); keduanya di folder kerja.
HOLLOW=True;CELL=(62,53)
OURS={'Dock','Stage','DockRamp','LoftRamp','Loft','Quay','Dais','HouseWall','ShedRoof','Post','LampPost','Crane','Salvage','Hull','HullWall','ShipHold','ShipDeck','ShipRail','ShipWall','ShipStair','ShipProp','Mast','Prop'}
HIDDEN_EXTRA|=OURS
for _n in OURS:SPECIAL[_n]=lambda k,b:None
def adopt():
    for blend,at,yaw in(('HarborDocks',(0,0,0),0),('HarborFlagship',(8,-4,-62),95)):
        with bpy.data.libraries.load(f'{SCR}/{blend}.blend') as (a,b):b.objects=list(a.objects)
        M=Matrix.Translation((at[0],-at[2],at[1]))@Matrix.Rotation(math.radians(yaw),4,'Z')
        for o in b.objects:
            if o.type!='MESH':continue
            o.data.transform(M);n=o.name.split('.')[0];o.name=o.data.name=n if blend=='HarborDocks' else 'Ship'+n;bpy.context.scene.collection.objects.link(o)
    if MODE not in('shot','around'):   # berkas digabung: rapikan sekali lagi antarbagian
        for f in('zfight','znudge'):exec(open(f'{AV[1]}/{f}.py',encoding='utf8').read(),globals())
        settle([o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(('Ship','Pier','House','Roof','Loft','Quay','Crane','Lamps','Salvage','Wreck','Ruin','Growth'))])
    import bmesh
    for o in [o for o in bpy.context.scene.objects if o.type=='MESH' and len(o.data.polygons)>16000]:   # batas Roblox 20 ribu segitiga per mesh: belah haluan / buritan
        stem,g=o.name.rsplit('_',1);xs=sorted(p.center.x for p in o.data.polygons);cut=xs[len(xs)//2];c=o.copy();c.data=o.data.copy();bpy.context.scene.collection.objects.link(c)
        for q,keep in((o,lambda x:x<cut),(c,lambda x:x>=cut)):
            bm=bmesh.new();bm.from_mesh(q.data);bmesh.ops.delete(bm,geom=[f for f in bm.faces if not keep(f.calc_center_median().x)],context='FACES');bm.to_mesh(q.data);bm.free()
        o.name=o.data.name=f'{stem}Fore_{g}';c.name=c.data.name=f'{stem}Aft_{g}'
def gather(small=420):   # mesh kecil disatukan ke mesh terdekat yang bahannya sama: lebih sedikit gambar, dan unggahan > 200 mesh ditolak Roblox
    size=lambda o:sum(len(p.vertices)-2 for p in o.data.polygons);mid=lambda o:sum((v.co for v in o.data.vertices),Vector())/len(o.data.vertices)
    for ship in(0,1):
        L=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('Ship')==bool(ship) and o.name.startswith(('Ship','Pier','House','Roof','Loft','Quay','Crane','Lamps','Salvage','Wreck','Ruin','Growth'))]
        while True:
            L.sort(key=size);hit=None
            for o in L:
                if size(o)>=small:break
                T=[q for q in L if q is not o and q.name.rsplit('_',1)[-1]==o.name.rsplit('_',1)[-1] and size(q)+size(o)<9000]
                if T:hit=(o,min(T,key=lambda q:(mid(q)-mid(o)).length));break
            if not hit:break
            o,t=hit;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);t.select_set(True);bpy.context.view_layer.objects.active=t;L.remove(o);bpy.ops.object.join()
    print('MESH',sum(o.type=='MESH' for o in bpy.context.scene.objects))
FINISH+=[adopt,gather]
def trim():   # sesudah zcheck: pemeriksa itu butuh benda yang masih utuh
    exec(open(f'{AV[1]}/bury.py',encoding='utf8').read(),globals());bury([o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(('Ship','Pier','House','Roof','Loft','Quay','Crane','Lamps','Salvage','Wreck','Ruin','Growth'))])
LATE.append(trim)
SEALED=[((76.2,3.5,-68),(32,17,20),95),((-59.7,3.5,-56.1),(28,17,18),95)]   # buritan & haluan kapal andalan di balik sekat
# Kamera pulau dermaga (kamera bawaan dibuat untuk pulau kecil): VIEWS=udara,barat,... run.sh shot
CAMS_=dict(tiang=((-60,120,60),(0,60,-62),24),udara=((-190,190,250),(0,0,-6),24),atas=((0,470,1),(0,0,0),26),alun=((-62,17,104),(-8,8,30),20),barat=((-108,14,40),(-160,2,-30),20),kapal=((-78,20,2),(20,18,-60),20),timur=((108,16,22),(160,8,-70),20),gudang=((66,14,38),(122,8,84),20),selatan=((-70,14,160),(0,6,112),22),kantor=((-98,14,78),(-142,7,104),22),utara=((70,20,-176),(-10,16,-50),22),
    muat=((-22,9,-10),(-6,6,-44),18),panggung=((2,24,2),(26,18,-34),20),laut0=((0,14,-260),(0,14,0),22),laut90=((290,14,0),(0,14,0),22),laut180=((0,14,260),(0,14,0),22),laut270=((-290,14,0),(0,14,0),22),bangkai=((-128,10,-46),(-172,2,-14),20),kompon=((130,8,-6),(150,4,-64),20))
if MODE=='shot':
    _shots=shots
    def shots(name,cams,**k):
        n=os.environ.get('VIEWS','udara').split(',');k['res']=(900,560);_shots('H_',[CAMS_[q] for q in n],**k)
