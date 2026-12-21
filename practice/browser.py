from playwright.sync_api import sync_playwright
import subprocess,sys,shutil
p=subprocess.Popen([sys.executable,'practice/server.py'],stdout=subprocess.PIPE,text=True)
try:
    assert '8765' in p.stdout.readline()
    with sync_playwright() as w:
        b=w.chromium.launch(executable_path=shutil.which('google-chrome'))
        page=b.new_page()
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('dialog',lambda d:d.accept())
        page.goto('http://127.0.0.1:8765')
        page.wait_for_selector('#actions button')
        for j in range(40):
            if page.evaluate('state.board.length>=3 && !state.end'):break
            with page.expect_response('**/play') as r:page.click('#actions button.main')
            page.wait_for_function('v=>state.rev===v',arg=r.value.json()['rev'])
        page.screenshot(path='mesa.png',full_page=True)
        for n,width in [(2,390),(10,390),(6,1280)]:
            page.set_viewport_size({'width':width,'height':880})
            page.select_option('#n',str(n))
            with page.expect_response('**/play') as reset:page.click('#reset')
            assert len(reset.value.json()['seats'])==n
            page.wait_for_function('n=>document.querySelectorAll(".seat").length===n-1',arg=n)
            assert page.evaluate('document.body.scrollWidth<=innerWidth')
            if n==10:page.screenshot(path='movil.png',full_page=True)
            for i in range(3):
                for j in range(100):
                    end=page.locator('#actions button.main').inner_text()=='Siguiente mano'
                    with page.expect_response('**/play') as r:page.click('#actions button.main')
                    assert r.value.ok
                    page.wait_for_function('v=>state.rev===v',arg=r.value.json()['rev'])
                    if end:break
                else:raise AssertionError()
        assert not errors,errors
        print('Browser OK')
        b.close()
finally:p.terminate();p.wait()
