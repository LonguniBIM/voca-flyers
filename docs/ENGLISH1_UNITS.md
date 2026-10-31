# Tiếng Anh 1 - Chia theo Unit

This separate study library contains the **16 printed vocabulary targets from the four user-supplied Unit 1–4 images**. It does not replace or append words to the original 954-record Flyers catalog. It is not a claim to reproduce a complete or independently verified official Global Success syllabus.

Canonical data: `data/english1-units.json`.

Library ID: `english1-global-success-units-1-4`.

## Supplied content

| Unit | Title printed in the image | Letter / sound | Vocabulary targets, in image order |
| --- | --- | --- | --- |
| 1 | In the school playground | Bb /b/ | Bill, book, ball, bike |
| 2 | In the dining room | Cc /k/ | cake, car, cup, cat |
| 3 | At the street market | Aa /æ/ | apple, hat, bag, can |
| 4 | In the bedroom | Dd /d/ | duck, dog, door, desk |

The topic IDs are `ta1-unit-01` through `ta1-unit-04`. Word IDs use the separate `ta1-uNN-` namespace. Each topic records its letter, sound and communication sentences exactly as transcribed from its supplied image. Topic Vietnamese titles are separately identified as authored translations.

**Bill** is a name-dictation target, with `audio_text: "Bill"`. It is included in Unit 1, rather than moved to a separate names topic. **Ba** occurs in the supplied communication example only and is not added as a vocabulary target.

**Can** in Unit 3 means a metal drinks container, translated as **cái lon đựng đồ uống**. It is not the modal verb. Although the supplied illustration also includes a cat behind the container, the printed vocabulary target and sentence both say **can**.

## Transcription and authored teaching material

The image titles, printed vocabulary, letter/sound labels and communication sentences are transcribed. Vietnamese vocabulary definitions are not printed on the word cards: the `meaning_vi` values are authored translations and `meaning_vi_source` is `null`. English question clues are newly authored, short and checked by the existing learning core so they do not include the target answer.

Each word's `example_origin` says whether its example is transcribed from the image or authored for the app. Unit 1's Bill example is transcribed; book, ball and bike have authored examples. Unit 2–4 examples are taken from their communication panels.

The supplied images have no printed source page numbers. Every word therefore has `source_pages: []` and an explicit `source_ref` such as `User-supplied image / Unit 3`.

## Illustration mappings

`illustration_source_id` explicitly identifies the matching existing Flyers word/sense for 14 common vocabulary targets. The new word IDs remain independent learning records. The field supplies a correspondence for deriving the new image catalog; it is not an approval decision.

Bill and can have `illustration_source_id: null`. A person's portrait cannot establish an unfamiliar proper name, and no exact existing can-noun target is available for reuse. Missing pictures must retain the normal clue fallback.

Only the existing approved-picture selection policy may determine lesson eligibility. An attached candidate remains subject to review, and a source mapping must not silently approve it for the new word. No original image artwork is copied into this catalog.

## Source image provenance

The original uploads are identified by filename and SHA-256 in `source_images`; the source bytes are not bundled in the repository. Each topic and word also records the relevant image hash.

| Unit | Original upload filename | SHA-256 |
| --- | --- | --- |
| 1 | 1WUpuksFldW8l0SI0H7Ekxa5CxeHeSje5UeK1eb0cBWqvqSBpJ38zDa20U5AbdGHgJT.jpg | 1eef790d514e820abd2ee765d175905648bc645e522e654ed6ff20d1570528bd |
| 2 | 1WUpuksFldW7K9NMezUu7U4aZDabaoTkUVwgd8qRiOf3D49tM1CFOOr9nx2pYGIjiNs.jpg | 0965ddc4dc9398e991181421a4a3557fb7cb9c82d6ab322a3371a823443a4a9c |
| 3 | 1WUpuksFldW8l0SI0H7EkxaBIi6q1HDjYdeGO5lw2GI5D3WjcODJ8n6Vt1vQGfb5pu2.jpg | 9592e02383432741ffba820be6028ffc260b9a05c684483bfd9ddb4d400cc1e9 |
| 4 | 1WUpuksFldW7K9NMezUu7U3pt2LGiCiQBLqTs5EbBFGeNDOhGX5BNM4z4aT8isZpaGR.jpg | 38516bab19d64bb7843515d929a4feb3984b40fc506266e9e6bb9156f73693f9 |

The catalog fingerprint is the first 20 hexadecimal characters of SHA-256 over its JSON without the `fingerprint` property, serialized with sorted keys, UTF-8 characters and compact separators. This uses the same short fingerprint shape expected by the existing session storage; the original Flyers fingerprint is unchanged.

## Content verification

`tests/english1-content.test.cjs` checks the literal supplied unit/word lists, sounds and communication sentences; validates the new library and four-word sessions through the existing learning core; checks name and noun semantics; verifies provenance; and confirms that the original Flyers catalog bytes and word IDs are unchanged.
