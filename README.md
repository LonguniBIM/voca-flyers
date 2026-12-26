# Rise Voca Flyers

An offline-capable, topic-based English word builder for phones, tablets, and computers. The source vocabulary, clues, original topic membership, stable IDs, first-correct scoring, and local history schema are preserved.

## Learn and resume
Choose topics and 5 / 10 / 15 / 20 / All, or a custom count. Listen, arrange letters, retry, use Hint or Skip. Correct answers are spoken automatically. Skip reveals the answer and waits for **Next word** while remaining recorded as skipped, not solved. A new session avoids duplicate spellings. Save & pause and Resume keep the original session settings and progress. By default, pictures appear after a correct response or an explicit Skip.

### Show picture before answering

Enable **Set your session > Show picture before answering** before starting a session to show an approved illustration above the letter tiles. The word, Vietnamese meaning, example and **Hear the word** remain hidden until the learner solves or skips the question. This option is separate from **Practice mode** and **Automatically read each clue**; turn off automatic reading to let the learner look first.

The option starts off and remembers the preferred setting for new sessions on this device. An unfinished session keeps its original setting through pause, reload, resume and history backup/restore, even when the preference for future sessions changes. Older sessions without this setting retain the original behavior.

Only existing approved, meaning-matched pictures are eligible. Unreviewed or rejected candidates never become approved by enabling the option. If a picture is missing, unavailable offline or fails to load, the normal **Listen**, **Show question** and letter controls remain usable. Name dictation does not show a picture. Save approved OpenMoji pictures for offline use before a session; bundled local pictures still require their existing individual approval.

History records picture support only after a preview actually displays. Previewing creates no answer attempt, success or Hint event. Reports and CSV/JSON exports identify pictures seen before answering and solved responses with picture support; those responses are excluded from **audio-only first try**. Existing first-correct snapshots and legacy backups are preserved.

## Tiếng Anh 1 - Chia theo Unit

Use **Learning library / Bộ từ** to choose the original **Flyers** library , **Tiếng Anh 1 - Chia theo Unit** or **Tiếng Anh 5 - Chia theo Unit**. English 1 contains 28 targets from the supplied images, writing worksheets and semester-I Speaking review:

| Unit | Topic | Words |
|---|---|---|
| 1 | In the school playground | Bill, book, ball, bike |
| 2 | In the dining room | cake, car, cup, cat |
| 3 | At the street market | apple, hat, bag, can |
| 4 | In the bedroom | duck, dog, door, desk |
| 5 | Food and drinks (descriptive study title) | fish, milk, chips, chicken |
| 6 | Lesson 1 | pen, pencil, bell, red |
| 7 | Lesson 1 | girl, gate, garden, goat |

Units 1–7 each have four targets. Unit 1 starts selected with a four-word session; choose any Unit or **All units**. Under **Library & source**, every English 1 Unit includes its letter and three Speaking sections (Look and say, Ask and answer, Talk about yourself) with parent prompts, model answers and Listen buttons for fixed English lines. Pictures use existing approved local mappings; for unavailable pictures, use real objects as in the PDF. Speaking does not create spelling questions, attempts or mastery records. The review supplies I/i, E/e and G/g but not phoneme notation for Units 5–7. Bill remains name dictation; can remains a drinks-container noun.

The original 954 Flyers records, identifiers and history remain unchanged. The English 1 library ID and all existing English 1 word IDs stay stable as new Units are added. English 1 uses its own library and word identifiers, so identical spellings do not share mastery or review results. Topic/Unit selections and session sizes are remembered separately. **Learning history**, **Library & source**, filtered CSVs and content exports follow the selected library; **Back up all history (JSON)** includes all three libraries and any unfinished session. **Resume** restores the unfinished session's library and its own picture setting. There is still one unfinished session at a time across the app.

The new source file is `data/english1-units.json`, embedded in the HTML and included in the offline cache. Matching existing illustrations are reused for the exact same senses. Local picture candidates require approval for their English 1 word records in **Review replacement illustrations**. Can and bell have no exact picture mapping; garden has a matching word record but no available picture. These words use the normal clue fallback. Bill uses listening dictation. Existing Flyers candidate approvals do not silently approve the new Unit records. The selected-library catalog export includes these image references and source metadata. See `docs/ENGLISH1_UNITS.md` for transcription and provenance details.

## Tiếng Anh 5 - Chia theo Unit

Unit 8 — Weather and Modal Verbs contains 20 targets (13 weather forms and 7 modal forms) and a grammar reference. It is now exclusively in the dedicated English 5 library. Other Grade 5 Units were not supplied. The stable word and topic IDs are retained to preserve picture-review decisions. Existing Unit 8 session snapshots remain under their original English 1 history, are filterable by Unit 8, and paused sessions can be resumed. New sessions use the English 5 library ID. The canonical data file is `data/english5-units.json`, bundled in the offline cache.

## Illustration expansion
Open **Library & source > Review replacement illustrations**. Filter by Topic, Source, Review status, and word or Vietnamese meaning. The gallery uses 24-card pages. Select **Preview local picture**, then **Approve for lessons** or **Reject / stop using**. Image-loading failures disable approval. Review does not create sessions, attempts, or mastery.

The existing 170 user-approved OpenMoji mappings in the Flyers library are unchanged. Flyers has 469 attached candidates in total: the original two replacements and 467 additional word/sense mappings. These candidates are NOT automatically approved. The 263 remaining vocabulary meanings without a suitable candidate stay explicitly missing; 52 proper names are excluded from illustration coverage. See `docs/IMAGE_COVERAGE.md` and `data/image-coverage.json` for auditable Flyers counts.

OpenMoji remains primary. Explicit selected fallback images use Pictogrammers Material Design Icons, Mulberry Symbols by Steve Lee, and the original Streamline toothpaste illustration. These are separate libraries; Pictogrammers MDI is not Google Material Symbols. The two rejected ARASAAC references are never requested. New truck and Moon replacements require a fresh approval; their old rejected images cannot reappear.

New approvals are scoped to the word ID and exact file hash. Previously saved approval keys for the original toothpaste and House cupboard candidates remain compatible. A House cupboard approval does not automatically approve the separate School cupboard record. Decisions and their timestamps are stored on this device, never published or treated as learning history.

All 414 distinct local SVGs are downloaded, source-pinned, hash-checked, and bundled with the offline app. Meaning-level screening is separate from technical checks, and final suitability remains a parent decision. Previously approved remote OpenMoji pictures keep **Save pictures for offline** and **Check saved pictures**. Do not assume speech works offline merely because pictures do.

## JSON library and exports
`data/library.json` is the canonical content library: all 954 original records, including 902 vocabulary senses/forms and 52 proper names. `data/illustrations.json` is the image catalog. A deterministic build embeds identical copies in the HTML so runtime startup does not require a second fetch.

**Export library JSON** preserves the original library-only export. The review panel adds:

- **Export library + images (JSON)**: all content, source provenance, and image references; no private history or device approvals. Relative image files remain separate assets, not embedded binary data in the JSON.
- **Export all image reviews (JSON)**: all candidate records and the actual decisions and timestamps on this device, regardless of filters or page.
- **Export words still missing images (JSON)**: all unresolved vocabulary senses; proper names excluded.

These exports are not substitutes for a complete learning-history backup.

## Voice settings on Safari / iPadOS

Open **Library & source > Illustrations & audio > English voice**. The app now exposes a preferred English accent, the English voices currently reported by the device, speaking speed, **Refresh voices**, and **Test voice**. The in-session speed selector and the library speed selector stay synchronized.

A selected voice is stored in local app preferences by voice URI plus name/language fallback. If iPadOS removes or renames that voice after an OS update, the saved choice is retained but the app falls back to a usable English voice for the selected accent instead of blocking learning. If the voice list is initially empty on Safari, use **Refresh voices** or **Test voice** after the page is fully open.

Voice availability is controlled by the browser and operating system. A voice marked on-device is preferred for offline use when available, but PWA installation alone does not guarantee that every system voice can speak offline. Voice tests do not create sessions, attempts, listening events, or other learning-history evidence.

## Learning history and backups
Sessions, By topic, and By word views preserve date/time, selected versus actually studied topics, attempts, first-correct time, hints, listening requests, transcript support, skipped/unseen outcomes, estimated active time, and elapsed time. Session filters include dates, studied topic, and status. Reports preserve original question snapshots. No automatic last-50-session deletion is used.

Use **Back up all history (JSON)** and **Restore / merge backup** for progress. Full backups include unfinished sessions; identical data is ignored on import and conflicts are rejected rather than overwritten. Filtered CSV exports and single-session reports are different formats. History stays in this browser/app storage container and origin; there is no automatic cross-device sync. Private browsing, deletion, and storage eviction can remove it. A durable-storage request is not a backup.

## Receive updates
Use Save & pause, close all windows/tabs for the app, and reopen. Do not clear site data to update. Service-worker updates do not force activation in a running lesson or delete the history database. The offline status becomes ready only after all declared files are saved. Installation downloads run with bounded concurrency; a failed new cache is removed only after all workers settle.

## Maintenance and tests

```text
python scripts/sync-catalog.py
python scripts/build-coverage.py
python scripts/build-offline.py
python scripts/sync-catalog.py --check
python scripts/build-coverage.py --check
python scripts/build-offline.py --check
node --test tests/*.test.cjs
python tests/browser_learning_flow.py --report /temporary/path/learning-flow-report.json
python tests/browser_illustrations.py --report /temporary/path/browser-report.json
python tests/browser_picture_prompts.py --report /temporary/path/picture-prompts-report.json
python tests/browser_library_packs.py --report /temporary/path/library-packs-report.json
```

On Windows with installed Edge, add `--channel msedge` to the browser test. Tests use disposable profiles and never touch learner browser data. Physical iOS/Android installation and actual audible speech still require real-device checks.

Image mappings are explicit in `scripts/image-expansion-map.tsv`. `scripts/expand-illustrations.py --cache /temporary/download-cache` downloads those pinned sources; inspect actual rendered files before accepting any addition, then run synchronization, coverage, offline build, and tests. The old `apply-illustrations-v2.py` script is a one-time historical migration, not a normal build command. GitHub Actions validates changes with read-only repository permissions.

Preserve SVG bytes and hashes. `.gitattributes` normalizes source text to LF while preserving SVG, PNG, CSV, and license payloads. Keep unreviewed or unsuitable candidates out of lessons.

See `THIRD_PARTY.md` and the image manifest for credits. Do not publish learner backups, private review exports, credentials, or the original source PDF. The image licenses do not establish redistribution rights for the supplied word list.

### Safe app updates (Safari / installed PWA)

Open **Library & source → App updates** and tap **Check for Updates**. When all new app files are downloaded, **Update Now** becomes available. Pause any lesson first. The app saves the current session and preferences to the existing IndexedDB, refuses activation if storage is not durable or another app tab is open, and reloads only after the new worker takes control. It does not clear your learning history, downloaded picture cache or review settings. If a check or save fails, retain the current page and export a JSON history backup. The first upgrade from an older app without these buttons still requires closing all its Safari tabs/app windows and reopening online.
