#!/usr/bin/env python3
"""Library selection and separate learning-history checks in disposable profiles."""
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
FLYERS = 'flyers-user-word-list-17p'
ENGLISH1 = 'english1-global-success-units-1-4'
ENGLISH5 = 'english5-units'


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


def download_json(page, selector):
    with page.expect_download() as pending:
        page.locator(selector).click()
    return json.loads(Path(pending.value.path()).read_text(encoding='utf-8-sig'))


def import_backup(page, payload):
    page.locator('[data-view=history]').click()
    page.locator('#importFile').set_input_files({
        'name': 'test-history.json', 'mimeType': 'application/json',
        'buffer': json.dumps(payload).encode('utf-8'),
    })


def hold_storage(page, store_name):
    """Delay real IndexedDB writes while allowing user-interface interactions."""
    page.evaluate("""storeName=>new Promise((resolve,reject)=>{
        const request=indexedDB.open('rise-voca-flyers-v1',1);
        request.onerror=()=>reject(request.error);
        request.onsuccess=()=>{
            const db=request.result,transaction=db.transaction(storeName,'readwrite');
            let held=true,started=false;
            const deadline=performance.now()+15000;
            window.__releaseTestStorageLock=()=>{const wasHeld=held;held=false;return wasHeld;};
            transaction.oncomplete=()=>db.close();
            transaction.onerror=()=>{db.close();reject(transaction.error);};
            function keepOpen(){
                const read=transaction.objectStore(storeName).get('__test_transaction_hold__');
                read.onsuccess=()=>{
                    if(!started){started=true;resolve(true);}
                    if(held&&performance.now()<deadline)keepOpen();
                };
            }
            keepOpen();
        };
    })""", store_name)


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
        check(page.locator('#learningLibrary').count() == 1,
              'a single global learning-library selector is available')
        check(page.locator('#learningLibrary').input_value() == FLYERS,
              'a fresh profile starts with the original Flyers library')
        page.locator('#learningLibrary').select_option(ENGLISH1)
        check(page.locator('#topicCards input').evaluate_all('(items)=>items.map(i=>i.value)')
              == ['ta1-unit-01', 'ta1-unit-02', 'ta1-unit-03', 'ta1-unit-04', 'ta1-unit-05', 'ta1-unit-06', 'ta1-unit-07'],
              'English 1 has seven supplied Unit cards including Unit 5')
        check(page.locator('#topicCards input:checked').evaluate_all('(items)=>items.map(i=>i.value)') == ['ta1-unit-01'],
              'English 1 initially selects only Unit 1')
        check(page.locator('#sessionSize').input_value() == '4' and page.locator('#availableCount').inner_text() == '4',
              'the initial English 1 lesson is a manageable four-word Unit')
        page.locator('#allTopics').click()
        check(page.locator('#topicCards input:checked').count() == 7 and page.locator('#availableCount').inner_text() == '28',
              'All Units offers the twenty-eight supplied targets without Flyers words')
        page.locator('[data-view=library]').click()
        check(page.locator('#unitReference').is_visible(),
              'English 1 shows its letter sound and communication reference')
        reference = page.locator('#unitReference').inner_text()
        check(all(text in reference for text in ['Bb', '/b/', 'Cc', '/k/', 'Aa', '/æ/', 'Dd', '/d/', "Hi, I'm Bill.", 'This is my can.']),
              'the reference preserves the four supplied letters sounds and sentence patterns')
        check(page.locator('#unitReference .speaking-practice details').count() == 21,
              'all 21 speaking sections are rendered separately from spelling practice')
        speaking5 = page.locator('#unitReference article').filter(has=page.get_by_role('heading', name='Unit 5 - Food and drinks', exact=True))
        speaking5.get_by_text('Part II: Ask and answer', exact=True).click()
        check(speaking5.get_by_text('What do you like?', exact=False).first.is_visible()
              and speaking5.locator('details[open]').get_by_role('button', name='Listen: I like fish.', exact=True).is_visible(),
              'Unit 5 Speaking shows question and listenable answers')
        english_library = download_json(page, '#exportLibrary')
        check(english_library['library_id'] == ENGLISH1 and english_library['title'] == 'Tiếng Anh 1 - Chia theo Unit',
              'library JSON export names the selected English 1 library')
        check('7 UNITS' in page.locator('#libraryEyebrow').inner_text(),
              'the English 1 library heading reflects the seven available Units')
        expected = {'ta1-unit-01': ['Bill', 'book', 'ball', 'bike'],
                    'ta1-unit-02': ['cake', 'car', 'cup', 'cat'],
                    'ta1-unit-03': ['apple', 'hat', 'bag', 'can'],
                    'ta1-unit-04': ['duck', 'dog', 'door', 'desk'],
                    'ta1-unit-05': ['fish', 'milk', 'chips', 'chicken'],
                    'ta1-unit-06': ['pen', 'pencil', 'bell', 'red'],
                    'ta1-unit-07': ['girl', 'gate', 'garden', 'goat'],
                    'ta1-unit-08': ['sunshine', 'cloud', 'clouds', 'rain', 'snow', 'storm', 'thunder', 'lightning', 'heavy', 'light', 'flood', 'drought', 'snowstorm', 'shall', 'may', 'might', 'could', "couldn't", 'should', "shouldn't"]}
        check(all([w['word'] for w in english_library['words'] if unit in w['topic_ids']] == words
                  for unit, words in expected.items() if unit != 'ta1-unit-08'),
              'downloaded English 1 vocabulary matches seven supplied Unit word sets')
        check('Unit 8' not in reference and all(w['topic_ids'] != ['ta1-unit-08'] for w in english_library['words']), 'Unit 8 is absent from English 1 content')
        page.locator('#learningLibrary').select_option(ENGLISH5)
        grade5 = download_json(page, '#exportLibrary')
        reference5 = page.locator('#unitReference').inner_text()
        check(grade5['library_id']==ENGLISH5 and len(grade5['topics'])==1 and [w['word'] for w in grade5['words']]==expected['ta1-unit-08'], 'Grade 5 export contains exactly the moved twenty Unit 8 records')
        check('Grammar / Ngữ pháp' in reference5 and 'Should / shouldn’t' in reference5 and 'TIẾNG ANH 5' in page.locator('#brandSubtitle').inner_text(), 'Grade 5 heading and Unit 8 grammar reference are visible')
        page.locator('[data-view=home]').click()
        check(page.locator('#topicCards input').count()==1 and page.locator('#availableCount').inner_text()=='20', 'Grade 5 has one selectable Unit 8 card with twenty available targets')
        page.locator('[data-view=library]').click()
        page.locator('#learningLibrary').select_option(ENGLISH1)
        for unit_id in ['ta1-unit-05', 'ta1-unit-06', 'ta1-unit-07']:
            topic = next(t for t in english_library['topics'] if t['id'] == unit_id)
            unit_reference = page.locator('#unitReferenceBody article').filter(
                has=page.get_by_role('heading', name=topic['title'], exact=True)).inner_text()
            check(all(re.search(r'\b' + re.escape(word) + r'\b', unit_reference)
                      for word in expected[unit_id]),
                  f'{unit_id} reference shows all four supplied vocabulary words')
            check('undefined' not in unit_reference and 'null' not in unit_reference
                  and all((label + ' ' + topic[field] in unit_reference) if topic.get(field) else label not in unit_reference
                          for field, label in [('letter', 'Chữ cái:'), ('phoneme', 'Âm:')]),
                  f'{unit_id} reference shows supplied letters and omits missing sound cleanly')
        check(next(w for w in english_library['words'] if w['word'] == 'Bill')['mode'] == 'name_dictation'
              and 'lon' in next(w for w in english_library['words'] if w['word'] == 'can')['meaning_vi'],
              'Bill is a name and can means a container in the exported library')
        for library_id in [FLYERS, ENGLISH1, FLYERS, ENGLISH1]:
            page.locator('#learningLibrary').select_option(library_id)
        page.get_by_text('Review replacement illustrations', exact=True).click()
        check(all(page.locator('#' + control).count() == 1 for control in
                  ['pictureReviewTopic', 'pictureReviewProvider', 'pictureReviewSearch', 'exportCatalog', 'exportPictureReviews']),
              'repeated library switches keep one set of image review controls')
        english_catalog = download_json(page, '#exportCatalog')
        check(english_catalog['library']['library_id'] == ENGLISH1
              and all(w['id'].startswith('ta1-') for w in english_catalog['library']['words']),
              'image catalog export follows the current library after repeated switches')
        page.locator('#learningLibrary').select_option(FLYERS)
        check(page.locator('#unitReference').is_hidden(),
              'the original Flyers library does not show the English 1 Unit reference')
        check(download_json(page, '#exportLibrary')['library_id'] == FLYERS,
              'switching back restores the original library export')
        page.locator('[data-view=history]').click()
        check(download_json(page, '#exportHistory')['sessions'] == [],
              'library selection and content exports do not create learning history')

        page.locator('[data-view=home]').click()
        page.locator('#learningLibrary').select_option(ENGLISH1)
        page.locator('#autolisten').uncheck()
        page.locator('#clearTopics').click()
        page.locator('#topicCards input[value="ta1-unit-01"]').check()
        page.locator('#sessionSize').fill('4')
        page.locator('#start').click()
        page.locator('#game').wait_for(state='visible')
        check(page.locator('#learningLibrary').is_disabled(),
              'library selection is locked while a question is active')
        page.locator('#pool button:not([disabled])').first.click()
        partial_letter = page.locator('#slots .filled').first.inner_text()
        page.locator('#pause').click()
        page.locator('#learningLibrary').select_option(FLYERS)
        check(page.locator('#resume').is_visible(),
              'a paused English 1 session remains resumable from the Flyers selection')
        page.locator('#resume').click()
        page.locator('#game').wait_for(state='visible')
        check(page.locator('#learningLibrary').input_value() == ENGLISH1
              and page.locator('#slots .filled').first.inner_text() == partial_letter,
              'Resume restores the original library and partial letter arrangement')
        revealed = []
        for _ in range(4):
            page.locator('#skip').click()
            page.locator('#answerBox').wait_for(state='visible')
            word = page.locator('#correctWord').inner_text()
            revealed.append(word)
            if word == 'Bill':
                check('name' in page.locator('#questionTitle').inner_text().lower(),
                      'Unit 1 treats Bill as a listening-and-spelling name')
            page.locator('#next').click()
        page.locator('#detail').wait_for(state='visible')
        check(set(revealed) == {'Bill', 'book', 'ball', 'bike'},
              'a complete Unit 1 lesson contains exactly its four supplied words')
        english_report = download_json(page, '#exportSessionJson')
        check(english_report['libraryId'] == ENGLISH1
              and all(row['wordId'].startswith('ta1-u01-') for row in english_report['rows']),
              'English 1 session reports preserve the separate library and word identities')
        page.locator('#detailNew').click()
        page.locator('#learningLibrary').select_option(FLYERS)
        page.locator('#clearTopics').click()
        page.locator('#topicCards input').first.check()
        page.locator('#sessionSize').fill('1')
        page.locator('#start').click()
        page.locator('#game').wait_for(state='visible')
        page.locator('#skip').click()
        page.locator('#next').click()
        page.locator('#detail').wait_for(state='visible')
        flyers_report = download_json(page, '#exportSessionJson')
        check(flyers_report['libraryId'] == FLYERS
              and all(not row['wordId'].startswith('ta1-') for row in flyers_report['rows']),
              'the original Flyers lesson retains its original library and word identities')
        page.locator('#detailBack').click()
        check(page.locator('#historyTable tbody tr').count() == 1
              and 'school playground' not in page.locator('#historyTable').inner_text(),
              'Flyers history shows only the Flyers session')
        page.locator('#learningLibrary').select_option(ENGLISH1)
        check(page.locator('#historyTable tbody tr').count() == 1
              and 'school playground' in page.locator('#historyTable').inner_text(),
              'English 1 history shows only the English 1 session')
        page.locator('[data-history=words]').click()
        check(page.locator('#historyTable tbody tr').count() == 4,
              'English 1 word history contains its four studied word records')
        all_history = download_json(page, '#exportHistory')
        check(len(all_history['sessions']) == 2
              and {s['libraryId'] for s in all_history['sessions']} == {FLYERS, ENGLISH1},
              'full-history backup includes both libraries despite the active history filter')
        context.close()

        restored_context = browser.new_context(service_workers='block')
        restored = restored_context.new_page()
        restored.on('dialog', lambda dialog: dialog.accept())
        restored.goto(url, wait_until='networkidle')
        ready(restored)
        import_backup(restored, all_history)
        restored.wait_for_function("document.getElementById('toast').textContent.includes('Imported 2 session')")
        check(restored.locator('#historyTable tbody tr').count() == 1,
              'restored Flyers history remains scoped to its own library')
        restored.locator('#learningLibrary').select_option(ENGLISH1)
        check(restored.locator('#historyTable tbody tr').count() == 1,
              'restored English 1 history remains scoped to its own library')
        restored.locator('#historyTable button').first.click()
        restored.locator('#detail').wait_for(state='visible')
        check(download_json(restored, '#exportSessionJson')['sessionId'] == english_report['sessionId'],
              'restored English 1 report keeps the original session identity')
        import_backup(restored, all_history)
        restored.wait_for_function("document.getElementById('toast').textContent.includes('already present')")
        check(len(download_json(restored, '#exportHistory')['sessions']) == 2,
              're-importing the same mixed-library backup adds no duplicates')
        restored_context.close()

        legacy_history = json.loads(json.dumps(all_history))
        legacy_session = next(s for s in legacy_history['sessions'] if s['libraryId'] == FLYERS)
        legacy_session.pop('showPictureBeforeAnswer', None)
        legacy_history['sessions'] = [legacy_session]
        legacy_history['activeId'] = None
        legacy_context = browser.new_context(service_workers='block')
        legacy_page = legacy_context.new_page()
        legacy_page.on('dialog', lambda dialog: dialog.accept())
        legacy_page.goto(url, wait_until='networkidle')
        ready(legacy_page)
        import_backup(legacy_page, legacy_history)
        legacy_page.wait_for_function("document.getElementById('toast').textContent.includes('Imported 1 session')")
        legacy_export = download_json(legacy_page, '#exportHistory')
        check(legacy_export['sessions'][0] == legacy_session
              and 'showPictureBeforeAnswer' not in legacy_export['sessions'][0],
              'legacy Flyers sessions without the new option import without being rewritten')
        import_backup(legacy_page, legacy_history)
        legacy_page.wait_for_function("document.getElementById('toast').textContent.includes('already present')")
        check(len(download_json(legacy_page, '#exportHistory')['sessions']) == 1,
              're-importing legacy history does not create a default-field conflict')
        legacy_context.close()

        race_context = browser.new_context(service_workers='block')
        race_page = race_context.new_page()
        race_page.goto(url, wait_until='networkidle')
        ready(race_page)
        race_page.locator('[data-view=library]').click()
        race_page.get_by_text('Review replacement illustrations', exact=True).click()
        race_page.locator('#pictureReviewSearch').fill('toothpaste')
        original_card = race_page.locator('#candidatePreviews article').first
        original_word_id = original_card.get_attribute('data-word')
        original_card.get_by_role('button', name='Preview local picture').click()
        original_card.locator('img').wait_for(state='visible')
        # Hold the real storage transaction, allowing UI activity while the two
        # review writes and intervening library preference write remain queued.
        hold_storage(race_page, 'meta')
        original_card.get_by_role('button', name='Approve for lessons').click()
        race_page.locator('#learningLibrary').select_option(ENGLISH1)
        race_page.locator('#pictureReviewSearch').fill('ball')
        english_card = race_page.locator('#candidatePreviews article[data-word="ta1-u01-ball"]')
        english_card.get_by_role('button', name='Preview local picture').click()
        english_card.locator('img').wait_for(state='visible')
        english_card.get_by_role('button', name='Approve for lessons').click()
        race_page.evaluate('window.__releaseTestStorageLock()')
        race_page.wait_for_function("document.querySelector('#candidatePreviews .picture-source').textContent.includes('Approved on this device')")
        race_page.reload(wait_until='networkidle')
        ready(race_page)
        check(race_page.locator('#learningLibrary').input_value() == ENGLISH1,
              'switching libraries during a pending review save preserves the final library preference')
        race_page.locator('[data-view=library]').click()
        race_page.get_by_text('Review replacement illustrations', exact=True).click()
        english_reviews = download_json(race_page, '#exportPictureReviews')
        check(next(r for r in english_reviews['reviews'] if r['id'] == 'ta1-u01-ball')['review']['status'] == 'approved',
              'the new-library approval survives an earlier pending review and reload')
        race_page.locator('#learningLibrary').select_option(FLYERS)
        original_reviews = download_json(race_page, '#exportPictureReviews')
        check(next(r for r in original_reviews['reviews'] if r['id'] == original_word_id)['review']['status'] == 'approved',
              'the old-library approval survives switching away while its save was pending')
        race_page.locator('[data-view=history]').click()
        check(download_json(race_page, '#exportHistory')['sessions'] == [],
              'queued image review decisions do not create learning history')
        race_context.close()

        start_context = browser.new_context(service_workers='block')
        start_page = start_context.new_page()
        start_page.goto(url, wait_until='networkidle')
        ready(start_page)
        start_page.locator('#learningLibrary').select_option(ENGLISH1)
        start_page.locator('#autolisten').uncheck()
        start_page.locator('#sessionSize').fill('2')
        hold_storage(start_page, 'sessions')
        start_page.locator('#start').click()
        start_page.wait_for_function('FlyersAppStatus().pending > 0')
        check(start_page.locator('#learningLibrary').is_disabled()
              and start_page.locator('#game').is_hidden(),
              'Start locks library selection before its delayed session save completes')
        start_page.locator('[data-view=history]').click()
        check(start_page.locator('#learningLibrary').is_disabled()
              and start_page.locator('#learningLibrary').input_value() == ENGLISH1,
              'navigation during a pending Start cannot unlock or change the session library')
        start_page.evaluate('window.__releaseTestStorageLock()')
        start_page.locator('#game').wait_for(state='visible')
        check(start_page.locator('#learningLibrary').input_value() == ENGLISH1
              and 'school playground' in start_page.locator('#gameTopic').inner_text(),
              'the question header and selected library agree after the delayed save commits')
        start_page.locator('#skip').click()
        start_page.locator('#next').click()
        start_page.wait_for_function("document.getElementById('questionNumber').textContent === 'Question 2 / 2'")
        start_page.locator('#pause').click()
        start_page.locator('#learningLibrary').select_option(FLYERS)
        start_page.locator('#resume').click()
        start_page.locator('#game').wait_for(state='visible')
        check(start_page.locator('#learningLibrary').input_value() == ENGLISH1
              and start_page.locator('#questionNumber').inner_text() == 'Question 2 / 2',
              'a session created through delayed storage still resumes its original library and question')
        start_page.locator('#skip').click()
        start_page.locator('#next').click()
        start_page.locator('#detail').wait_for(state='visible')
        delayed_report = download_json(start_page, '#exportSessionJson')
        check(delayed_report['libraryId'] == ENGLISH1
              and all(row['wordId'].startswith('ta1-u01-') for row in delayed_report['rows']),
              'the delayed-start session report retains the same library as its question header')
        start_page.locator('#detailBack').click()
        check(start_page.locator('#historyTable tbody tr').count() == 1,
              'the delayed-start session appears in English 1 history')
        start_page.locator('#learningLibrary').select_option(FLYERS)
        check(start_page.locator('#historyTable tbody tr').count() == 0,
              'the delayed-start session does not leak into Flyers history')
        start_context.close()

        new_units_context = browser.new_context(service_workers='block')
        new_units_page = new_units_context.new_page()
        new_units_page.goto(url, wait_until='networkidle')
        ready(new_units_page)
        new_units_page.locator('#learningLibrary').select_option(ENGLISH1)
        new_units_page.locator('#autolisten').uncheck()
        for unit_id, word_prefix in [('ta1-unit-05', 'ta1-u05-'), ('ta1-unit-06', 'ta1-u06-'), ('ta1-unit-07', 'ta1-u07-')]:
            new_units_page.locator('[data-view=home]').click()
            new_units_page.locator('#clearTopics').click()
            new_units_page.locator(f'#topicCards input[value="{unit_id}"]').check()
            new_units_page.locator('#sessionSize').fill('4')
            check(new_units_page.locator('#availableCount').inner_text() == '4'
                  and new_units_page.locator('#topicCards input:checked').count() == 1,
                  f'{unit_id} can be selected as its own four-word lesson')
            new_units_page.locator('#start').click()
            new_units_page.locator('#game').wait_for(state='visible')
            new_units_page.locator('#pool button:not([disabled])').first.click()
            saved_letter = new_units_page.locator('#slots .filled').first.inner_text()
            new_units_page.locator('#pause').click()
            new_units_page.wait_for_function('!FlyersAppStatus().pending')
            new_units_page.reload(wait_until='networkidle')
            ready(new_units_page)
            new_units_page.locator('#resume').click()
            new_units_page.locator('#game').wait_for(state='visible')
            check(new_units_page.locator('#learningLibrary').input_value() == ENGLISH1
                  and new_units_page.locator('#questionNumber').inner_text() == 'Question 1 / 4'
                  and new_units_page.locator('#slots .filled').first.inner_text() == saved_letter,
                  f'{unit_id} resumes its original question and partial answer after reload')
            unit_answers = []
            for _ in range(4):
                new_units_page.locator('#skip').click()
                new_units_page.locator('#answerBox').wait_for(state='visible')
                unit_answers.append(new_units_page.locator('#correctWord').inner_text())
                new_units_page.locator('#next').click()
            new_units_page.locator('#detail').wait_for(state='visible')
            check(set(unit_answers) == set(expected[unit_id]),
                  f'{unit_id} lesson contains exactly the four supplied new words')
            unit_report = download_json(new_units_page, '#exportSessionJson')
            check(unit_report['libraryId'] == ENGLISH1 and len(unit_report['rows']) == 4
                  and all(row['wordId'].startswith(word_prefix) and row['topicId'] == unit_id
                          for row in unit_report['rows']),
                  f'{unit_id} report preserves its separate word and topic identities')
        new_units_page.locator('#detailBack').click()
        check(new_units_page.locator('#historyTable tbody tr').count() == 3,
              'three Unit lessons appear in the existing English 1 history')
        new_unit_backup = download_json(new_units_page, '#exportHistory')
        check(len(new_unit_backup['sessions']) == 3
              and {tuple(s['selectedTopicIds']) for s in new_unit_backup['sessions']}
              == {('ta1-unit-05',), ('ta1-unit-06',), ('ta1-unit-07',)},
              'full backup preserves both new Unit sessions with their selected topics')
        new_units_context.close()
        grade_context = browser.new_context(service_workers='block')
        grade_page = grade_context.new_page()
        grade_page.on('dialog', lambda dialog: dialog.accept())
        grade_page.goto(url, wait_until='networkidle')
        ready(grade_page)
        # Simulate a pre-move saved Unit 8 session and saved Grade 1 selection.
        legacy = grade_page.evaluate('''()=>{const d=JSON.parse(document.getElementById('appData').textContent);
          const old={...d.english1,topics:[...d.english1.topics,...d.english5.topics],words:[...d.english1.words,...d.english5.words]};
          const s=FlyersCore.createSession(old,['ta1-unit-08'],1,{id:'legacy-grade1-unit8'});FlyersCore.present(s);
          const q=s.questions[0]; RiseG5Core.placeTile(q,q.tiles[0].id);
          return FlyersCore.backup([s],s.id,{});}''')
        import_backup(grade_page,legacy)
        grade_page.wait_for_function("document.getElementById('toast').textContent.includes('Imported 1 session')")
        grade_page.evaluate('''async()=>{const store=await new FlyersStore().open();await store.setMeta('preferences',{libraryId:'english1-global-success-units-1-4',topics:['ta1-unit-08'],count:20,autolisten:false});store.db.close();}''')
        grade_page.reload(wait_until='networkidle')
        ready(grade_page)
        check(grade_page.locator('#learningLibrary').input_value()==ENGLISH5 and grade_page.locator('#availableCount').inner_text()=='20', 'old Unit 8 selection reopens in Grade 5 without changing historical records')
        grade_page.locator('#resume').click()
        grade_page.locator('#game').wait_for(state='visible')
        check(grade_page.locator('#learningLibrary').input_value()==ENGLISH1 and grade_page.locator('#slots .filled').count()==1, 'legacy paused Unit 8 restores original library and placed letter')
        grade_page.locator('#skip').click()
        grade_page.locator('#next').click()
        grade_page.locator('#detail').wait_for(state='visible')
        check(download_json(grade_page,'#exportSessionJson')['libraryId']==ENGLISH1, 'legacy session keeps its original report identity')
        grade_page.locator('#detailBack').click()
        grade_page.locator('#historyTopic').select_option('ta1-unit-08')
        check(grade_page.locator('#historyTable tbody tr').count()==1, 'legacy Unit 8 remains filterable in English 1 history')
        grade_page.locator('[data-view=home]').click()
        grade_page.locator('#learningLibrary').select_option(ENGLISH5)
        grade_page.locator('#sessionSize').fill('20')
        grade_page.locator('#start').click()
        grade_page.locator('#game').wait_for(state='visible')
        grade_page.locator('#pause').click()
        grade_page.locator('[data-view=history]').click()
        backup=download_json(grade_page,'#exportHistory')
        check({s['libraryId'] for s in backup['sessions']}=={ENGLISH1,ENGLISH5}
              and next(s for s in backup['sessions'] if s['libraryId']==ENGLISH5)['requestedCount']==20,'new Grade 5 session is scoped separately and all history is preserved')
        grade_context.close()
        browser.close()
finally:
    server.shutdown()
    server.server_close()

report = {'passed': len(checks), 'checks': checks}
Path(args.report).write_text(json.dumps(report, indent=2), encoding='utf-8')
print(json.dumps(report, indent=2))
