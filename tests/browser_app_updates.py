#!/usr/bin/env python3
"""Exercise real waiting-worker activation, durable history and failure guards."""
import argparse
import http.server
import json
import re
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser()
parser.add_argument('--report', required=True)
parser.add_argument('--engine', choices=['chromium', 'webkit'], default='chromium')
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
checks = []
release = 1
base_sw = (root / 'sw.js').read_text()
base_html = (root / 'index.html').read_text()

class Handler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        path = path.split('?', 1)[0]
        if not path.startswith('/voca-flyers/'):
            return str(root / '__missing__')
        target = (root / path[len('/voca-flyers/'):]).resolve()
        return str(target) if target.is_relative_to(root) else str(root / '__missing__')
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()
    def do_GET(self):
        path = self.path.split('?', 1)[0]
        if path in ['/voca-flyers/sw.js', '/voca-flyers/index.html', '/voca-flyers/']:
            if path.endswith('sw.js'):
                data = re.sub(r'const VERSION="[^"]+"', f'const VERSION="test-release-{release}"', base_sw).encode()
                mime = 'text/javascript'
            else:
                data = base_html.replace('<body', f'<body data-test-release="{release}"', 1).encode()
                mime = 'text/html; charset=utf-8'
            self.send_response(200)
            self.send_header('Content-Type', mime)
            self.send_header('Content-Length', str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        super().do_GET()
    def log_message(self, *unused):
        pass

def check(value, label):
    assert value, label
    checks.append(label)

def state(page):
    return page.evaluate("""async()=>{const s=await new FlyersStore().open();
        const result={sessions:await s.list(),prefs:await s.meta('preferences',{}),active:await s.meta('activeId')};
        s.db?.close();return result;}""")

def ready(page):
    page.wait_for_function("window.FlyersAppStatus && !document.getElementById('start').disabled")
    page.wait_for_function("document.getElementById('pwaVersion').textContent.includes('test-release-')", timeout=120000)

def settled(page):
    page.wait_for_function("FlyersAppStatus().pending===0 && !FlyersAppStatus().saveFailed")

server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{server.server_port}/voca-flyers/'
try:
    with sync_playwright() as p:
        browser = getattr(p, args.engine).launch(headless=True)
        context = browser.new_context()
        page = context.new_page()
        page.goto(url)
        ready(page)
        page.locator('#learningLibrary').select_option('english1-global-success-units-1-4')
        page.locator('#autolisten').uncheck()
        page.locator('#sessionSize').fill('1')
        page.locator('#start').click()
        page.locator('#game').wait_for(state='visible')
        page.locator('#skip').click()
        page.locator('#next').click()
        page.locator('#detail').wait_for(state='visible')
        page.locator('#detailNew').click()
        page.locator('#sessionSize').fill('2')
        page.locator('#start').click()
        page.locator('#game').wait_for(state='visible')
        page.locator('#pool button').first.click()
        page.locator('#pause').click()
        page.locator('[data-view=library]').click()
        settled(page)
        before = state(page)
        check(len(before['sessions']) == 2 and before['active'], 'completed and paused sessions saved before update')
        page.locator('#checkAppUpdates').click()
        page.wait_for_function("document.getElementById('pwaUpdateStatus').textContent.includes('up to date')")
        check(page.locator('#updateAppNow').is_disabled(), 'no available update cannot be activated')
        release = 2
        page.locator('#checkAppUpdates').click()
        page.wait_for_function("!document.getElementById('updateAppNow').disabled", timeout=120000)
        check(page.locator('body').get_attribute('data-test-release') == '1', 'waiting worker does not automatically reload')
        other = context.new_page()
        other.goto(url)
        other.wait_for_function("window.FlyersAppStatus")
        page.locator('#updateAppNow').click()
        page.wait_for_function("document.getElementById('pwaUpdateStatus').textContent.includes('Close other Voca Flyers tabs and app windows, then retry here.') && !document.getElementById('pwaUpdateDialog').open && !document.getElementById('updateAppNow').disabled")
        check(page.locator('body').get_attribute('data-test-release') == '1', 'second open window blocks activation')
        other.close()
        page.evaluate("()=>{window.__setMeta=FlyersStore.prototype.setMeta;FlyersStore.prototype.setMeta=async()=>{throw Error('Simulated storage failure');};}")
        page.locator('#updateAppNow').click()
        page.wait_for_function("document.getElementById('pwaUpdateStatus').textContent.includes('Simulated storage failure')")
        check(page.locator('body').get_attribute('data-test-release') == '1', 'failed durable write blocks activation')
        page.evaluate("()=>{FlyersStore.prototype.setMeta=window.__setMeta;}")
        page.locator('#updateAppNow').click()
        page.wait_for_function("document.body.getAttribute('data-test-release')==='2'", timeout=90000)
        ready(page)
        settled(page)
        after = state(page)
        check(after['active'] == before['active'] and len(after['sessions']) == 2, 'both session IDs and active pointer survive real reload')
        def stable(s):
            return {k:v for k,v in s.items() if k!='updatedAt'}
        check([stable(s) for s in before['sessions']] == [stable(s) for s in after['sessions']], 'question state, attempts, results and progress unchanged')
        check(before['prefs']==after['prefs'], 'library selection and preferences unchanged')
        page.locator('#resume').click()
        page.locator('#game').wait_for(state='visible')
        check(page.locator('#slots .slot.filled').count()==1, 'paused answer resumes with its placed letter')
        page.locator('#pause').click()
        settled(page)
        context.close()
        browser.close()
finally:
    server.shutdown()
Path(args.report).write_text(json.dumps({'engine':args.engine,'checks':checks},indent=2),encoding='utf-8')
print(json.dumps({'engine':args.engine,'checks':checks},indent=2))
