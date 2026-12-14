"""Offline browser regression suite. See README.md for the commands."""
import sys, hashlib, json, tempfile, os, re, subprocess, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
from time import monotonic
root=Path(__file__).resolve().parent
app=Path(sys.argv[1] if len(sys.argv)>1 else root.parent/'QuantumDreamWeaver.html').resolve()
legacy=Path(sys.argv[2] if len(sys.argv)>2 else root/'QuantumDreamWeaver-v4.html').resolve()
html=app.read_text(encoding='utf8')
out={'application':app.name,'sha256':hashlib.sha256(app.read_bytes()).hexdigest(),'bytes':app.stat().st_size,'offline':True,'checks':[],'errors':[]}
def check(label,passed=True,**info):
    entry={'name':label,'passed':bool(passed),**info}
    out['checks'].append(entry)
    print(('PASS ' if passed else 'FAIL ')+label,info,flush=True)
    if not passed:raise AssertionError(label)
def checksum(s):return hashlib.sha256(s.encode()).hexdigest()
def collect(page):
    page.wait_for_function('!state.busy && !state.playing')
def click(s):
    page.locator(s).first.click(timeout=24000);collect(page)
def tab(t):click('[data-panel="'+t+'"]')
def current_image():
    return page.evaluate('ui.canvas.toDataURL()')
def imagehash():
    return checksum(current_image())
def form(id,v):
    page.evaluate('''([id,v])=>{const el=$(id);if(typeof v==="boolean")el.checked=v;else el.value=v;for(const x of ["input","change"])el.dispatchEvent(new Event(x,{bubbles:true}))}''',[id,v]);collect(page)
def importfile(selector,files):
    click('#project')
    with page.expect_file_chooser(timeout=5000) as pick:page.click(selector)
    pick.value.set_files(files);page.wait_for_timeout(200);collect(page)
def exercise_legacy(context,folder):
    o=legacy.read_text(encoding='utf8')
    ids=lambda s: set(re.findall(r'\bid="([a-zA-Z][a-zA-Z0-9_-]+)"',s))
    check('Original UI identifiers',ids(o).issubset(ids(html)),original=len(ids(o)),missing=list(ids(o)-ids(html)))
    # Use the exact TensorFlow runtime embedded in the release for both versions.
    scripts=re.findall(r'<script>\s*([\s\S]*?)</script>',html)
    deps=[scripts[0],scripts[2]]
    original=re.sub(r'<script src="https://cdn.jsdelivr.net/[^"]+"></script>',lambda _: '<script>'+deps.pop(0)+'</script>',o)
    path=folder/'original-test.html';path.write_text(original,encoding='utf8')
    old=context.new_page();old.set_default_timeout(22000)
    old.add_init_script('let testSeed=23417; Math.random=()=>((testSeed=(Math.imul(1664525,testSeed)+1013904223)>>>0)/4294967296)')
    old.goto(path.as_uri());old.wait_for_function('ui.status.textContent.includes("Ready.")')
    old.evaluate('''async()=>{ui.tfBackend.value="cpu";ui.imgSize.value=32;ui.seedInput.value="weaver-legacy";ui.itersPerEpoch.value=1;ui.nuancesPerArch.value=1;ui.minLayers.value=ui.maxLayers.value=1;ui.microTraversal.checked=false;ui.serendipityMode.checked=false;ui.paletteMode.value="ocean";ui.postEffect.value="edgeglow";await startMetaLoop();addGalleryItem();}''')
    check('Original v4 graph produces a result',old.evaluate('!!state.lastDataURL && state.gallery.length===1'))
    vec=old.evaluate('Array.from(state.currentFullLatentForMicroLoop.dataSync())')
    data=old.evaluate('state.lastDataURL')
    dl=[]
    old.on('download',lambda f:dl.append(f))
    old.click('#saveArchitecture');old.wait_for_timeout(800)
    files=[]
    for f in dl:
        target=folder/f.suggested_filename;f.save_as(target);files.append(target)
    check('Original three-file model download',len(files)==3)
    with old.expect_download() as d: old.click('#exportSession')
    session=folder/'v4-session.json';d.value.save_as(session)
    old.close()
    return files,session,vec,data
def run(browser,tmp):
    global page
    out['browser']='Chromium '+browser.version
    context=browser.new_context(offline=True,accept_downloads=True,viewport={'width':1366,'height':768})
    exports=[]
    if legacy.is_file():
        out['v4_sha256']=hashlib.sha256(legacy.read_bytes()).hexdigest()
        oldfiles,oldsession,vector,reference=exercise_legacy(context,tmp)
    page=context.new_page();page.set_default_timeout(90000)
    page.on('pageerror',lambda error:out['errors'].append(str(error)))
    requests=[]
    page.on('request',lambda r:requests.append(r.url.split('?')[0]) if r.url.startswith('http') else None)
    page.on('download',lambda e:exports.append(e))
    page.on('dialog',lambda dialog:dialog.accept())
    page.goto(app.as_uri());page.wait_for_function('state.ready')
    ev=page.evaluate
    check('Offline launch and twelve working previews',ev('state.presets.length===12 && ui.canvas.width>500 && state.lastMetrics.score>0 && tf.getBackend()==="cpu"'))
    if not ev("!!$('qdw-encoder-graph')"):
        check('Compact edition defaults to local conditioning',ev("$('encoder').value==='local'"))
    original_hash=imagehash();orig_v=ev('state.latent');orig_tensors=ev('tf.memory().numTensors')
    click('#lock');click('#generateNewPattern')
    check('Locked seed reproduces the same latent and PNG',ev('state.latent')==orig_v and original_hash==imagehash())
    click('#lock');click('#generateNewPattern')
    next_hash=imagehash()
    check('Unlocked generation produces a different pattern',next_hash!=original_hash)
    click('#undo');v1=imagehash();click('#redo');v2=imagehash()
    check('Undo and redo reconstruct exact pixels',original_hash==v1 and next_hash==v2)
    click('#compare');form('wipe',29)
    check('Comparison divider',ev('!$("comparison").hidden && $("comparison").style.getPropertyValue("--x")==="29%"'))
    click('#compare');click('#fullscreen')
    page.keyboard.press('Escape')
    check('Focus and escape',ev('!document.body.classList.contains("focus")'))
    click('#score');check('Five score components',page.locator('.metric').count()==5);click('#closeDialog')
    click('#themeToggle');check('Light theme',ev('document.body.dataset.theme==="light"'));click('#themeToggle')
    models={}
    for i in [1,2,3,0]:
        click('[data-preset="'+str(i)+'"]');models[ev('state.mode')]=imagehash()
    check('Four field renderers give distinct images',len(set(models.values()))==4)
    click('#classic');check('Classic mode keeps native pixels',ev('ui.canvas.width===96 && ui.canvas.height===96'))
    results=[]
    for effect in ['none','contrast','posterize','dream','edgeglow','chroma','grain','mirror','kaleido']:
        form('postEffect',effect);results.append(imagehash())
    check('Nine distinct Classic effects',len(set(results))==len(results))
    form('postEffect','none')
    for palette in ['aurora','plasma','mono','ocean','ink','ember']:
        form('paletteMode',palette)
    check('Live palette and effect changes retain the tensor count',ev('tf.memory().numTensors')==orig_tensors,tensors=orig_tensors)
    with page.expect_download() as d:page.keyboard.press('s')
    fixture=tmp/'fixture.png';d.value.save_as(fixture)
    check('Quick PNG download',fixture.read_bytes()[:8]==bytes.fromhex('89504e470d0a1a0a'))
    click('#paletteOpen')
    with page.expect_file_chooser() as pick:page.click('#sampleImage')
    pick.value.set_files(fixture);page.wait_for_timeout(200)
    click('#applyCustom')
    check('Sample a local image into seven colours',ev('customColors.length===7 && validColors(customColors) && ui.paletteMode.value==="custom"'))
    form('latentDim',12);form('imgSize',48);form('colorOutput',True);form('textPrompt','light and ocean');form('encoder','local')
    click('#generateNewPattern')
    check('Native RGB and 512-element offline text vector',ev('state.raw.length===48*48*3 && state.latent.length===524 && state.currentModelMetadata.encoder==="local"'))
    form('textPrompt','another sky');click('#generateNewPattern')
    check('Text cache populated',ev('state.cachedText.size>=2'))
    form('textPrompt','');form('colorOutput',False);form('imgSize',32);click('#generateNewPattern')
    check('Switch to visual-only model',ev('state.latent.length===12 && state.currentModel.inputs[0].shape[1]===12'))
    tab('mix')
    click('#mix [data-open=map]');page.wait_for_function("document.querySelectorAll('#mapList canvas').length===9")
    before_latent=ev('state.latent')
    check('Nine previews keep the current model intact',ev('!!state.currentModel && tf.memory().numTensors===27'))
    check('Latent map axes are orthogonal',ev("(()=>{const [a,b]=axes(12,'test');return Math.abs(a.reduce((s,x,i)=>s+x*b[i],0))<1e-10})()"))
    click('#mapList button:first-child')
    check('Choose a neighbouring latent and retain graph dimensions',ev('state.latent')!=before_latent and ev('state.latent.length===12'))
    click('#setLatentA');a=ev('state.latent')
    click('#randomB');b=ev('state.latent')
    form('latentInterpolateSlider',0.5);v=ev('state.latent')
    check('Exact latent midpoint',a!=b and max(abs((x+y)*.5-z) for x,y,z in zip(a,b,v))<1e-6)
    form('curve','slerp');check('Spherical interpolation',ev('state.latent.every(Number.isFinite)') and ev('state.latent')!=v)
    click('#selectArchA');click('#twin');click('#selectArchB')
    check('Twin and compatible weight selection',ev('!!matches()'))
    expected=ev('Array.from(state.archA.weights[0].dataSync()).map((x,i)=>(x+state.archB.weights[0].dataSync()[i])*.5)')
    click('#createAdmixture')
    got=ev('Array.from(state.currentModel.getWeights()[0].dataSync())')
    err=max(abs(x-y) for x,y in zip(expected,got))
    check('50% admixture matches independent elementwise calculation',err<1e-6 and ev('!state.archA.weights && !state.archB.weights'),max_absolute_error=err)
    mixed=imagehash()
    exports.clear();click('#project');click('#saveArchitecture');page.wait_for_timeout(700)
    fs=[]
    for d in exports:
        path=tmp/d.suggested_filename;d.save_as(path);fs.append(path)
    check('Download mixed model and metadata',len(fs)==3)
    tab('create');click('[data-preset="2"]')
    importfile('#loadArchitecture',fs)
    check('Mixed model save/load preserves canvas',mixed==imagehash(),message=ev('$("toast").textContent'))
    tab('evolve');click('#setStyleRef');click('#likePattern')
    check('Reference and liked parent',ev('!!state.styleReference.arch && !!state.likedArchPool.length'))
    for k,v in [('numEpochs',2),('itersPerEpoch',1),('nuancesPerArch',2),('minLayers',1),('maxLayers',1),('minUnits',24),('maxUnits',32),('autoCurateThreshold',0),('autoCurate',True),('pickBest',True),('microTraversal',True),('serendipityMode',False)]:form(k,v)
    click('#startMetaLoop')
    check('Two epochs, micro traversal, best and auto curation',ev('state.currentEpoch===2 && state.gallery.length===4 && state.lastMetrics.score===Math.max(...state.gallery.map(p=>p.metrics.score))'),log=ev('$("toast").textContent'))
    form('autoCurate',False);form('microTraversal',False);form('numEpochs',0)
    page.click('#startMetaLoop');page.wait_for_function('state.busy&&state.generation>0')
    page.click('#pause');page.wait_for_function('state.paused')
    paused=ev('state.generation');page.wait_for_timeout(170)
    check('Pause continuous search',paused==ev('state.generation'))
    page.click('#pause');page.wait_for_function('state.generation>'+str(paused))
    page.keyboard.press('Escape');collect(page)
    check('Resume and stop continuous search',ev('state.stopAll && !state.metaRunning && !ui.start.disabled'))
    form('numEpochs',1);click('#remixFromStyle')
    check('Style remix',ev('state.generation===1 && !!state.latent'))
    tab('create')
    click('#batchOpen');form('batchSize',3);click('#batchGenerate')
    check('Ranked batch',ev('state.gallery.length>=7 && state.gallery[0].metrics.score===state.lastMetrics.score && state.gallery[0].metrics.score>=state.gallery[1].metrics.score'))
    click('#pinToGallery');pins=ev('state.gallery.length');pinned=imagehash()
    click('#generateNewPattern');click('#gallery .thumb')
    check('Pin restores editable latent and image',imagehash()==pinned and ev('!state.still'))
    with page.expect_download() as d:
        click('#project');click('#exportSession')
    session=tmp/'session.json';d.value.save_as(session)
    click('#clearGallery');click('#generateNewPattern');importfile('#importSession',session)
    check('Session restores current canvas and gallery',imagehash()==pinned and ev('state.gallery.length')==pins)
    bad=tmp/'invalid.json';bad.write_text(json.dumps({'version':'4.0','ui':{},'gallery':[{'title':'broken','dataURL':'invalid'}]}))
    importfile('#importSession',bad)
    check('Invalid pin data rejected without replacing work',ev('state.gallery.length')==pins and imagehash()==pinned)
    page.wait_for_timeout(450);page.reload();page.wait_for_function('state.ready')
    check('Reload from browser storage',ev('state.gallery.length')==pins and imagehash()==pinned)
    if legacy.is_file():
        importfile('#importSession',oldsession)
        check('Original v4 session and PNG open as a still',ev('!!state.still && state.gallery.length===1') and current_image()==reference)
        importfile('#loadArchitecture',oldfiles)
        check('Original v4 model loads',ev('!!state.currentModelMetadata.external && state.mode==="classic" && !state.still'),message=ev('$("toast").textContent'))
        ev('v=>{predict(v);draw()}',vector)
        check('Original-vs-upgraded rendering parity for same v4 weights and latent',current_image()==reference,png_data_url_sha256=checksum(reference))
    click('[data-shelf="presets"]');click('[data-preset="0"]')
    old=ev('Array.from(state.raw)')
    form('tfBackend','wasm')
    new=ev('Array.from(state.raw)')
    diff=max(abs(a-b) for a,b in zip(old,new))
    check('Embedded WASM matches CPU within 1e-5',ev('tf.getBackend()==="wasm"') and diff<1e-5,max_absolute_error=diff)
    form('tfBackend','webgl')
    ev('predict();draw()')
    check('WebGL selection or explicit CPU fallback',ev('["cpu","webgl"].includes(tf.getBackend()) && state.raw.every(Number.isFinite)'),backend=ev('tf.getBackend()'))
    form('tfBackend','cpu')
    if ev("!!$('qdw-encoder-graph')"):
        check('Semantic model loads only when needed',ev('!state.encoder'))
        form('encoder','use');form('textPrompt','Silk waves flowing through light');click('#generateNewPattern')
        check('Embedded Universal Sentence Encoder, offline',ev("state.currentModelMetadata.encoder==='use' && state.latent.length===532 && Math.abs(Math.hypot(...state.latent.slice(20))-1)<1e-5"))
        count=ev('tf.memory().numTensors')
        form('textPrompt','The red car drives across London');click('#generateNewPattern')
        check('A second semantic prompt reuses weights',ev("state.currentModelMetadata.encoder==='use' && tf.memory().numTensors") == count,tensors=count)
        click('[data-preset="0"]')
    click('#ratioOpen');click('[data-aspect="1"]')
    click('#export');form('resolution',4096)
    with page.expect_download(timeout=90000) as d:click('#savePatternImage')
    path=tmp/'large.png';d.value.save_as(path)
    header=path.read_bytes()[:24]
    check('4096 by 4096 PNG',int.from_bytes(header[16:20],'big')==4096 and int.from_bytes(header[20:24],'big')==4096,bytes=path.stat().st_size)
    for fmt in ['jpeg','webp']:
        click('#export');form('resolution',1080);form('format',fmt)
        with page.expect_download() as d:click('#savePatternImage')
        check(fmt.upper()+' export',d.value.suggested_filename.endswith('.'+fmt))
    click('[data-preset="2"]')
    start=ev('tf.memory().numTensors')
    page.click('#play');page.wait_for_function('state.time>.04');page.click('#play');collect(page)
    check('Play and pause',ev('state.time>0 && !state.playing'))
    form('route','drift');page.click('#play');page.wait_for_timeout(650);page.keyboard.press('Escape');collect(page)
    check('Latent drift releases temporary tensors',ev('tf.memory().numTensors')==start,tensors_before=start,tensors_after=ev('tf.memory().numTensors'))
    click('#motion');form('route','field');form('seconds',2)
    with page.expect_download(timeout=12000) as d:page.click('#record')
    movie=tmp/d.value.suggested_filename;d.value.save_as(movie);collect(page)
    check('A recorded sequence downloads',movie.stat().st_size>1024,bytes=movie.stat().st_size)
    if shutil.which('ffprobe'):
        info=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=nb_read_frames,width,height,codec_name','-of','json',str(movie)]))['streams'][0]
        check('Recorded video contains multiple decodable frames',int(info['nb_read_frames'])>=2,**info)
    check('No HTTP requests during these workflows',not requests,requests=requests)
    for w,h in [(1440,900),(1366,768),(1024,768),(800,900),(390,844),(320,650)]:
        page.set_viewport_size({'width':w,'height':h});page.wait_for_timeout(230)
        check('Layout '+str(w)+' × '+str(h),ev('document.documentElement.scrollWidth<=innerWidth && $("frame").clientWidth>120 && $("frame").clientHeight>90'))
    check('No uncaught page errors',not out['errors'])
    context.close()
if __name__=='__main__':
    t=monotonic()
    try:
        with tempfile.TemporaryDirectory() as temp,sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM'),args=['--enable-unsafe-swiftshader','--disable-accelerated-2d-canvas']+(['--use-gl=angle','--use-angle=swiftshader','--ignore-gpu-blocklist','--enable-webgl','--in-process-gpu'] if os.environ.get('USE_SWIFTSHADER') else []))
            try:run(browser,Path(temp))
            except Exception:
                if 'page' in globals() and not page.is_closed():
                    print(page.evaluate('ui.status.textContent.slice(-1700)'))
                    print('Browser errors',out['errors'])
                raise
            finally:browser.close()
    finally:
        out['duration_s']=round(monotonic()-t,2)
        out['passed']=sum(e['passed'] for e in out['checks'])
        print('Passed',out['passed'],'of',len(out['checks']),flush=True)
        (root/('results-compact.json' if 'Compact' in app.name else 'results.json')).write_text(json.dumps(out,indent=2),encoding='utf8')
