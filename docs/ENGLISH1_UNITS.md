# Tiếng Anh 1 - Chia theo Unit

This separate study library contains **44 learning targets across seven supplied Units: 1–4, 6, 7 and 8**. Units 1–4 come from four user-supplied images; Units 6 and 7 come from two one-page writing worksheets supplied as PDFs. Unit 8 comes from parent-supplied text, with 13 vocabulary forms and 7 modal forms. **No Unit 5 source was supplied**, so no Unit 5 is added. The library does not replace or append words to the original 954-record Flyers catalog. It is not a claim to reproduce a complete or independently verified official Global Success syllabus.

Canonical data: `data/english1-units.json`.

Library ID: `english1-global-success-units-1-4`. This established identifier is deliberately retained when adding Units 6 and 7, so existing English 1 sessions remain in the same history collection. The ID is a stable storage key, not the current unit range. The original four topic records, 16 word records and their IDs are unchanged; the expanded catalog receives a new content fingerprint. Existing saved session snapshots retain their original content and fingerprint.

## Supplied content

| Unit | Supplied title or lesson label | Letter / sound printed in source | Vocabulary targets, in source order |
| --- | --- | --- | --- |
| 1 | In the school playground | Bb /b/ | Bill, book, ball, bike |
| 2 | In the dining room | Cc /k/ | cake, car, cup, cat |
| 3 | At the street market | Aa /æ/ | apple, hat, bag, can |
| 4 | In the bedroom | Dd /d/ | duck, dog, door, desk |
| 6 | Unit 6 – Lesson 1 | Not provided | pen, pencil, bell, red |
| 7 | Unit 7 – Lesson 1 | Not provided | girl, gate, garden, goat |
| 8 | Weather and Modal Verbs (authored title) | Not provided | sunshine, cloud, clouds, rain, snow, storm, thunder, lightning, heavy, light, flood, drought, snowstorm; shall, may, might, could, couldn't, should, shouldn't |

The topic IDs are `ta1-unit-01` through `ta1-unit-04`, followed by `ta1-unit-06` and `ta1-unit-07`. Word IDs use the separate `ta1-uNN-` namespace. The original four topics record their letter, sound and communication sentences as transcribed from the supplied images. The two new topics use the conservative display titles **Unit 6 - Lesson 1** and **Unit 7 - Lesson 1**. Their PDF sources do not establish a contextual textbook title, letter, phoneme or communication sentence: `letter` and `phoneme` are omitted, and `communication_patterns` is an empty array. Topic Vietnamese titles are separately identified as authored translations.

**Bill** is a name-dictation target, with `audio_text: "Bill"`. It is included in Unit 1, rather than moved to a separate names topic. **Ba** occurs in the supplied communication example only and is not added as a vocabulary target.

**Can** in Unit 3 means a metal drinks container, translated as **cái lon đựng đồ uống**. It is not the modal verb. Although the supplied illustration also includes a cat behind the container, the printed vocabulary target and sentence both say **can**.

## Transcription and authored teaching material

The image titles, printed vocabulary, letter/sound labels and communication sentences for Units 1–4 are transcribed. For Units 6 and 7, the printed vocabulary and lesson labels are transcribed from PDF page 1. Vietnamese vocabulary definitions are not printed on the word cards or PDF worksheets: the `meaning_vi` values are authored translations and `meaning_vi_source` is `null`. English question clues are newly authored, short and checked by the existing learning core so they do not include the target answer.

Each word's `example_origin` says whether its example is transcribed from the image or authored for the app. Unit 1's Bill example is transcribed; book, ball and bike have authored examples. Unit 2–4 examples are taken from their communication panels. All eight examples for Units 6 and 7 are authored because those PDFs contain vocabulary writing practice but no example sentences.

The supplied images have no printed source page numbers. Unit 1–4 words retain `source_pages: []` and an explicit `source_ref` such as `User-supplied image / Unit 3`. Unit 6–7 words have `source_pages: [1]`; their topics have `pages: [1]`, and their references name the **PDF page**, for example `User-supplied PDF / Unit 6 / page 1`. This does not assert a page number in a textbook.

In Unit 6, **pen** means **bút mực**, **pencil** means **bút chì**, **bell** means **cái chuông**, and **red** is the color **màu đỏ**. In Unit 7, **girl** means **bé gái**, **gate** means **cái cổng**, **garden** means **khu vườn**, and **goat** means **con dê**. Decorative objects in the worksheet illustrations are not added as extra vocabulary targets.

## Illustration mappings

`illustration_source_id` explicitly identifies the matching existing Flyers word/sense for **21 vocabulary targets**: the original 14 mappings and seven additions for Units 6–7. The English 1 word IDs remain independent learning records. The field supplies a correspondence for deriving the new image catalog; it is not an approval decision.

Bill, can and bell have `illustration_source_id: null`. A person's portrait cannot establish an unfamiliar proper name, and no exact existing can-noun or bell target is available for reuse. Garden has an exact matching Flyers sense but no approved or candidate illustration in the current catalog. Missing pictures must retain the normal clue fallback.

| New target | Existing Flyers sense ID | Current source-image status |
| --- | --- | --- |
| pen | p10-t1-r06-c3-w1 | Approved OpenMoji |
| pencil | p10-t1-r06-c3-w2 | Approved OpenMoji |
| bell | None | No matching source target |
| red | p01-t2-r02-c1-w1 | Local candidate; review required |
| girl | p05-t2-r02-c2-w2 | Local candidate; review required |
| gate | p04-t1-r02-c1-w1 | Local candidate; review required |
| garden | p03-t1-r07-c3-w1 | Matching sense; no illustration |
| goat | p02-t1-r06-c3-w1 | Approved OpenMoji |

Only the existing approved-picture selection policy may determine lesson eligibility. An attached candidate remains subject to review, and a source mapping must not silently approve it for the new word. No original image artwork is copied into this catalog.

## Source image provenance

The original uploads are identified by filename and SHA-256 in `source_images`; the source bytes are not bundled in the repository. Each topic and word also records the relevant image hash.

| Unit | Original upload filename | SHA-256 |
| --- | --- | --- |
| 1 | 1WUpuksFldW8l0SI0H7Ekxa5CxeHeSje5UeK1eb0cBWqvqSBpJ38zDa20U5AbdGHgJT.jpg | 1eef790d514e820abd2ee765d175905648bc645e522e654ed6ff20d1570528bd |
| 2 | 1WUpuksFldW7K9NMezUu7U4aZDabaoTkUVwgd8qRiOf3D49tM1CFOOr9nx2pYGIjiNs.jpg | 0965ddc4dc9398e991181421a4a3557fb7cb9c82d6ab322a3371a823443a4a9c |
| 3 | 1WUpuksFldW8l0SI0H7EkxaBIi6q1HDjYdeGO5lw2GI5D3WjcODJ8n6Vt1vQGfb5pu2.jpg | 9592e02383432741ffba820be6028ffc260b9a05c684483bfd9ddb4d400cc1e9 |
| 4 | 1WUpuksFldW7K9NMezUu7U3pt2LGiCiQBLqTs5EbBFGeNDOhGX5BNM4z4aT8isZpaGR.jpg | 38516bab19d64bb7843515d929a4feb3984b40fc506266e9e6bb9156f73693f9 |

## Source PDF provenance

`source_documents` records the two PDF filenames, unit/lesson numbers, page counts and SHA-256 values. Each new topic and word carries its corresponding `source_document_sha256`. Both files have one A4 page with image-only worksheet content; the words and lesson labels were verified visually. Both worksheets are headed **LET’S PRACTISE WRITING!**. The PDF files and their artwork are not bundled in the repository.

| Unit | Original PDF filename | Source page | SHA-256 |
| --- | --- | --- | --- |
| 6 | Unit_6_Lets_Practise_Writing_A4.pdf | 1 of 1 | 5afa3c0a39d8aa45fa0d7aba9e8b68c0820e55b70805356a91dbdb71a07fa262 |
| 7 | Unit_7_Lets_Practise_Writing_A4.pdf | 1 of 1 | a7583851da7a7b50770362de5bdeb14672c1b703dd22b6780e49860606e81b2d |

The combined library uses `source_kind: "user_supplied_images_and_pdfs"`; the original `source_images` entries are unchanged.

The catalog fingerprint is the first 20 hexadecimal characters of SHA-256 over its JSON without the `fingerprint` property, serialized with sorted keys, UTF-8 characters and compact separators. This uses the same short fingerprint shape expected by the existing session storage; the original Flyers fingerprint is unchanged.

## Content verification

`tests/english1-content.test.cjs` covers the supplied unit/word lists, the source-provided sounds and communication sentences, the absence of invented metadata for the PDF units, and four-word sessions through the existing learning core. It also checks name and noun semantics, provenance, the unchanged original English 1 records and IDs, and the original Flyers catalog bytes.

## Unit 8 study scope

Parent-supplied text is the source; contextual weather clues, Vietnamese definitions, modal examples and grammar reference are authored. Cloud(s) is assessed as both singular and plural. Heavy/light are rain intensity; may is a modal, not the month or a name. Six exact same-sense weather mappings are reused from the Flyers catalog; unmapped words and abstract grammar use verbal clues, not misleading pictures. The English 1 library ID and all preceding word IDs remain unchanged. The original Flyers catalog is unchanged.
