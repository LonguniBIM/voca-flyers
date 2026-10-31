#!/usr/bin/env python3
"""Picture-before-answer behavior in disposable browser profiles."""
import argparse
import http.server
import json
import re
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser()
parser.add_argument('--report', required=True)
parser.add_argument('--channel')
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
checks = []


class Handler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        path = path.split('?', 1)[0]
        if not path.startswith('/voca-flyers/'):
            return str(root / '__missing__')
        target = (root / path[len('/voca-flyers/'):]).resolve()
        return str(target) if target.is_relative_to(root) else str(root / '__missing__')

    def log_message(self, *unused):
        pass


def check(value, name):
    assert value, name
    checks.append(name)


def ready(page):
    page.wait_for_function("window.FlyersAppStatus && !document.getElementById('start').disabled")


def state(page):
    return page.evaluate("""async()=>{
        const store = await new FlyersStore().open();
        const value = {sessions: await store.list(), prefs: await store.meta('preferences', {})};
        store.db?.close();
        return value;
    }""")


def active(page):
    return next(s for s in state(page)['sessions'] if s['status'] == 'in_progress')


def select_words(page, words, topic='house'):
    page.locator('[data-view=home]').click()
    page.locator('#autolisten').uncheck()
    page.locator('#clearTopics').click()
    page.locator(f'#topicCards input[value="{topic}"]').check()
    page.locator('#sessionSize').fill(str(len(words)))
    page.evaluate("""words=>{
        RiseG5Core.sample = pool => words.map(text => {
            const word = pool.find(w => w.word === text);
            if (!word) throw Error('Missing test word: '+text);
            return word;
        });
    }""", words)


def approve_toothpaste(page):
    page.locator('[data-view=library]').click()
    page.get_by_text('Review replacement illustrations', exact=True).click()
    page.locator('#pictureReviewSearch').fill('toothpaste')
    card = page.locator('#candidatePreviews article').first
    card.get_by_role('button', name='Preview local picture').click()
    card.locator('img').wait_for(state='visible')
    card.get_by_role('button', name='Approve for lessons').click()
    page.wait_for_function("document.querySelector('#candidatePreviews .picture-source').textContent.includes('Approved on this device')")


server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{server.server_port}/voca-flyers/'

try:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, channel=args.channel)
        context = browser.new_context(service_workers='block')
        page = context.new_page()
        page.goto(url, wait_until='networkidle')
        ready(page)
        check(page.locator('#showPictureBeforeAnswer').count() == 1, 'session offers a picture-before-answer option')
        check(not page.locator('#showPictureBeforeAnswer').is_checked(), 'picture-before-answer starts off')
        approve_toothpaste(page)
        select_words(page, ['toothpaste'])
        page.locator('#showPictureBeforeAnswer').check()
        page.locator('#start').click()
        page.locator('#questionImage').wait_for(state='visible')
        check(page.locator('#answerBox').is_hidden(), 'preview does not reveal the answer card')
        check('toothpaste' not in page.locator('#game').inner_text().lower(), 'preview does not show the target word')
        check(page.locator('#questionImage').get_attribute('alt') == 'Picture clue', 'preview alt text does not reveal the answer')
        preview = active(page)
        check(preview['showPictureBeforeAnswer'] and preview['questions'][0].get('picturePreviewShownAt'), 'successful image load records session-scoped exposure')
        check(preview['questions'][0]['attempts'] == [] and preview['questions'][0]['firstCorrect'] is None, 'a preview is not an answer or attempt')
        page.set_viewport_size({'width': 390, 'height': 844})
        check(page.evaluate('document.documentElement.scrollWidth<=innerWidth'), 'picture option preserves the phone layout')
        page.set_viewport_size({'width': 1200, 'height': 950})

        page.locator('#pause').click()
        page.locator('#showPictureBeforeAnswer').uncheck()
        page.wait_for_function('!FlyersAppStatus().pending')
        page.wait_for_function("async()=>{const s=await new FlyersStore().open();const p=await s.meta('preferences',{});s.db?.close();return p.showPictureBeforeAnswer===false;}")
        page.reload(wait_until='networkidle')
        ready(page)
        check(not page.locator('#showPictureBeforeAnswer').is_checked(), 'future-session picture preference survives reload independently')
        page.locator('#resume').click()
        page.locator('#questionImage').wait_for(state='visible')
        resumed = active(page)
        check(resumed['showPictureBeforeAnswer'] and resumed['questions'][0]['picturePreviewShownAt'] == preview['questions'][0]['picturePreviewShownAt'], 'resume retains the session setting and first actual exposure')
        page.evaluate("""()=>{
            window.__spokenAnswers=[];
            speechSynthesis.cancel=()=>{};
            speechSynthesis.getVoices=()=>[];
            speechSynthesis.speak=u=>{window.__spokenAnswers.push(u.text);u.onstart?.();u.onend?.();};
        }""")
        page.locator('#questionTitle').click()
        page.keyboard.type('toothpaste')
        page.locator('#check').click()
        page.locator('#answerBox').wait_for(state='visible')
        check(page.locator('#questionPicture').is_hidden(), 'success replaces the preview with the full answer card')
        check(page.locator('#correctWord').inner_text() == 'toothpaste', 'correct answer text remains available')
        check(page.evaluate('window.__spokenAnswers') == ['toothpaste'], 'successful answer is automatically pronounced once')
        page.locator('#next').click()
        page.locator('#detail').wait_for(state='visible')
        check('Pictures seen: 1' in page.locator('#detailMeta').inner_text(), 'HTML session report records picture support')
        check('picture before answer: yes' in page.locator('#detailTable').inner_text(), 'HTML word report identifies picture-supported practice')
        check('Audio-only first try: 0' in page.locator('#reportText').input_value(), 'summary excludes picture-supported success from audio-only count')
        with page.expect_download() as pending:
            page.locator('#exportSessionJson').click()
        report_payload = json.loads(Path(pending.value.path()).read_text(encoding='utf-8'))
        check(report_payload['showPictureBeforeAnswer'] and report_payload['picturePreviewCount'] == 1 and report_payload['audioOnlyFirstTryCount'] == 0, 'downloaded JSON reports picture support accurately')

        select_words(page, ['toothpaste'])
        check(not page.locator('#showPictureBeforeAnswer').is_checked(), 'completed session does not replace the next-session preference')
        page.locator('#start').click()
        page.locator('#game').wait_for(state='visible')
        check(page.locator('#questionPicture').is_hidden() and page.locator('#answerBox').is_hidden(), 'default session preserves the original hidden-image behavior')
        page.locator('#skip').click()
        page.locator('#answerBox').wait_for(state='visible')
        check(active(page)['questions'][0].get('picturePreviewShownAt') is None, 'after-answer images never count as previews')
        page.locator('#next').click()
        page.locator('#detail').wait_for(state='visible')

        select_words(page, ['toothpaste', 'cupboard'])
        page.locator('#showPictureBeforeAnswer').check()
        page.locator('#start').click()
        page.locator('#questionImage').wait_for(state='visible')
        page.locator('#skip').click()
        page.locator('#answerBox').wait_for(state='visible')
        skipped = active(page)
        check(skipped['index'] == 0 and skipped['questions'][0]['skippedAt'] and not skipped['questions'][0]['firstCorrect'], 'Skip still reveals in place and is recorded as skipped')
        page.locator('#pause').click()
        page.locator('#resume').click()
        page.locator('#answerBox').wait_for(state='visible')
        check(page.locator('#questionPicture').is_hidden(), 'resuming a skipped question preserves the answer state')
        page.locator('#next').click()
        page.wait_for_function("document.getElementById('questionNumber').textContent==='Question 2 / 2'")
        check(page.locator('#questionImage').is_hidden() and 'No approved picture' in page.locator('#questionPictureStatus').inner_text(), 'unapproved picture falls back to the normal clue controls')
        check(page.locator('#answerBox').is_hidden() and active(page)['questions'][1].get('picturePreviewShownAt') is None, 'Next clears earlier images and does not invent new exposure')
        page.locator('#skip').click()
        page.locator('#next').click()
        page.locator('#detail').wait_for(state='visible')

        select_words(page, ['toothpaste'])
        page.route('**/assets/illustrations/toothpaste-*.svg', lambda route: route.fulfill(status=404, body='missing'))
        page.locator('#start').click()
        page.wait_for_function("document.getElementById('questionPictureStatus').textContent.includes('could not be displayed')")
        check(page.locator('#questionImage').is_hidden() and page.locator('#answerBox').is_hidden(), 'broken image never reveals the answer or blocks the question')
        check(active(page)['questions'][0].get('picturePreviewShownAt') is None, 'failed image loading does not record exposure')
        page.locator('#skip').click()
        page.locator('#next').click()
        page.locator('#detail').wait_for(state='visible')
        page.unroute('**/assets/illustrations/toothpaste-*.svg')

        held = []
        page.route('**/assets/illustrations/toothpaste-*.svg', lambda route: held.append(route))
        select_words(page, ['toothpaste', 'cupboard'])
        with page.expect_request('**/assets/illustrations/toothpaste-*.svg'):
            page.locator('#start').click()
        page.locator('#skip').click()
        page.locator('#next').click()
        page.wait_for_function("document.getElementById('questionNumber').textContent==='Question 2 / 2'")
        svg = next((root / 'assets/illustrations').glob('toothpaste-*.svg')).read_bytes()
        for route in held:
            route.fulfill(status=200, content_type='image/svg+xml', body=svg)
        page.wait_for_timeout(100)
        late = active(page)
        check(page.locator('#questionImage').is_hidden() and all(q.get('picturePreviewShownAt') is None for q in late['questions']), 'late image response cannot expose or record a previous question')
        page.unroute('**/assets/illustrations/toothpaste-*.svg')
        page.locator('#skip').click()
        page.locator('#next').click()
        page.locator('#detail').wait_for(state='visible')

        name = page.evaluate("JSON.parse(document.getElementById('appData').textContent).library.words.find(w=>w.mode==='name_dictation').word")
        select_words(page, [name], 'names')
        page.locator('#start').click()
        page.locator('#game').wait_for(state='visible')
        check(page.locator('#questionPicture').is_hidden() and 'name' in page.locator('#questionTitle').inner_text(), 'name dictation continues without a picture')
        context.close()
        browser.close()
finally:
    server.shutdown()
    server.server_close()

report = {'passed': len(checks), 'checks': checks}
Path(args.report).write_text(json.dumps(report, indent=2), encoding='utf-8')
print(json.dumps(report, indent=2))
