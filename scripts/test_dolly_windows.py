"""Black-box test of the extracted Windows build in a real browser."""
import os,sys,subprocess,shutil,base64,io,csv,json,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)/'Mesa de prueba'
    shutil.copytree('dist/Dolly',root)
    env={k:v for k,v in os.environ.items() if not k.upper().startswith('PYTHON')}
    env['PATH']=os.environ['SystemRoot']+'\\System32;'+os.environ['SystemRoot']
    proc=subprocess.Popen([str(root/'motor'/'python.exe'),'-B','abrir.py','--test'],env=env,cwd=root,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    try:
        for raw in proc.stdout:
            if raw.startswith(b'http://127.0.0.1:'):
                url=raw.decode().strip()
                break
            print(raw.decode(errors='replace'))
        else:raise RuntimeError('Startup failed')
        with sync_playwright() as pw:
            browser=pw.chromium.launch(channel='chrome',headless=True)
            page=browser.new_page(viewport=dict(width=1366,height=768))
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.set_default_timeout(30000)
            page.goto(url)
            page.wait_for_selector('#call')
            def snap(name):
                data=page.screenshot(path=name+'.jpg',type='jpeg',quality=85,full_page=True)
                s=base64.b64encode(data).decode()
                for i in range(0,len(s),7000):print('PIC'+name+'='+s[i:i+7000])
            snap('mesa')
            assert page.locator('.bot .back').count()==2
            page.click('#help')
            page.click('#ok')
            page.click('#half')
            page.click('#raise')
            page.wait_for_function('state.done || (state.actor===0 && state.rev>1)')
            for i in range(10):
                if page.evaluate('state.done'):break
                page.click('#call')
                page.wait_for_function('!busy && (state.done || state.actor===0)')
            page.wait_for_selector('#next')
            assert page.locator('#count').inner_text()=='1'
            snap('fin')
            page.click('#next')
            page.wait_for_function('!busy && state.hand===2 && (state.done || state.actor===0)')
            if not page.evaluate('state.done'):
                if page.locator('#fold').is_enabled():page.click('#fold')
                else:
                    page.click('#max')
                    page.click('#raise')
            page.wait_for_selector('#next')
            for ext in ['csv','json']:
                with page.expect_download() as downloaded:page.click('a[download][href$="'+ext+'"]')
                path=downloaded.value.path()
                raw=path.read_text(encoding='utf-8-sig')
                data=json.loads(raw) if ext=='json' else list(csv.DictReader(io.StringIO(raw)))
                assert len(data)==2
            page.click('#new')
            page.select_option('#n','10')
            page.click('#start')
            page.wait_for_function('state.players.length===10 && !busy')
            assert page.locator('.player').count()==10
            page.evaluate('auto=false;clearTimeout(timer)')
            snap('diez')
            assert not errors,errors
            page.wait_for_function('!busy')
            page.on('dialog',lambda d:d.accept())
            page.click('#exit')
            assert proc.wait(timeout=20)==0
            browser.close()
        print('DOLLY_WINDOWS_OK')
    finally:
        if proc.poll() is None:
            proc.terminate()
            proc.wait(timeout=10)
