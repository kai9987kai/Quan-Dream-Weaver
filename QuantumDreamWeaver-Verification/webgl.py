"""Separate numerical backend smoke test using software WebGL. See README.md."""
from pathlib import Path
import json,sys,os,hashlib
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent
app=Path(sys.argv[1] if len(sys.argv)>1 else root.parent/'QuantumDreamWeaver.html').resolve()
errors=[]
results=[]
options=['--enable-unsafe-swiftshader','--disable-accelerated-2d-canvas','--use-gl=angle','--use-angle=swiftshader','--ignore-gpu-blocklist','--enable-webgl','--in-process-gpu']
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM'),args=options)
    page=b.new_page(viewport={'width':900,'height':650},offline=True)
    page.set_default_timeout(90000)
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(app.as_uri());page.wait_for_function('state.ready')
    renderer=page.evaluate('''()=>{const gl=document.createElement("canvas").getContext("webgl2");const debug=gl.getExtension("WEBGL_debug_renderer_info");return gl.getParameter(debug.UNMASKED_RENDERER_WEBGL)}''')
    reference=page.evaluate('Array.from(state.raw)')
    n=page.evaluate('tf.memory().numTensors')
    for backend in ['wasm','webgl','cpu','wasm','cpu']:
        page.evaluate('''v=>{ui.tfBackend.value=v;ui.tfBackend.dispatchEvent(new Event('change',{bubbles:true}))}''',backend)
        page.wait_for_function('!state.busy')
        data=page.evaluate('Array.from(state.raw)')
        actual=page.evaluate('tf.getBackend()')
        err=max(abs(a-b) for a,b in zip(reference,data))
        count=page.evaluate('tf.memory().numTensors')
        results.append(dict(backend=actual,requested=backend,max_absolute_error=err,tensors=count,passed=bool(actual==backend and err<1e-5 and len(data)==len(reference) and count==n)))
    info=dict(app_sha256=hashlib.sha256(app.read_bytes()).hexdigest(),browser=b.version,renderer=renderer,elements=len(reference),checks=results,errors=errors)
    (root/'backend-results.json').write_text(json.dumps(info,indent=2))
    print(json.dumps(info,indent=2),flush=True)
    b.close()
assert not errors and all(r['passed'] for r in results)
