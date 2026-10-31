'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),crypto=require('node:crypto');
const root=path.join(__dirname,'..');
const load=()=>JSON.parse(fs.readFileSync(path.join(root,'data/english1-units.json'),'utf8'));
const expected=[
  ['In the school playground','Bb','/b/',['Bill','book','ball','bike']],
  ['In the dining room','Cc','/k/',['cake','car','cup','cat']],
  ['At the street market','Aa','/æ/',['apple','hat','bag','can']],
  ['In the bedroom','Dd','/d/',['duck','dog','door','desk']]
];

test('English 1 is a separate four-unit library matching the supplied word cards',()=>{
  const lib=load();
  assert.equal(lib.library_id,'english1-global-success-units-1-4');
  assert.equal(lib.title,'Tiếng Anh 1 - Chia theo Unit');
  assert.equal(lib.topics.length,4);assert.equal(lib.words.length,16);
  expected.forEach(([title,letter,phoneme,words],i)=>{
    const topic=lib.topics[i],id='ta1-unit-'+String(i+1).padStart(2,'0');
    assert.equal(topic.id,id);assert.equal(topic.unit_number,i+1);
    assert.equal(topic.title,'Unit '+(i+1)+' - '+title);
    assert.equal(topic.letter,letter);assert.equal(topic.phoneme,phoneme);
    assert.deepEqual(lib.words.filter(w=>w.topic_ids.includes(id)).map(w=>w.word),words);
    assert.equal(topic.target_count,4);assert.equal(topic.distinct_answers,4);
  });
});

test('English 1 content works through the existing learning core without mixing Flyers records',()=>{
  const lib=load(),html=fs.readFileSync(path.join(root,'index.html'),'utf8'),ctx=vm.createContext({console});
  for(const match of html.matchAll(/<script>([\s\S]*?)<\/script>/g)){
    if(match[1].startsWith('/* Grade 5 learning core')||match[1].startsWith('/* Additive Flyers domain'))vm.runInContext(match[1],ctx);
  }
  assert.equal(ctx.RiseG5Core.validateLibrary(lib),true);
  assert.equal(ctx.RiseG5Core.distinctWordCount(lib.words),16);
  for(const topic of lib.topics){
    const session=ctx.FlyersCore.createSession(lib,[topic.id],4,{id:'english1-content-'+topic.unit_number,at:'2026-10-31T00:00:00Z'});
    assert.equal(ctx.FlyersCore.validateSession(session),true);
    assert.equal(session.libraryId,lib.library_id);
    assert.deepEqual(Array.from(session.questions,q=>q.answer).sort(),expected[topic.unit_number-1][3].slice().sort());
    assert.ok(session.librarySnapshot.words.every(w=>w.id.startsWith('ta1-')));
  }
});

test('Bill stays name dictation; can stays a drinks-container noun; Ba is only an example',()=>{
  const lib=load(),bill=lib.words.find(w=>w.word==='Bill'),can=lib.words.find(w=>w.word==='can');
  assert.equal(bill.mode,'name_dictation');assert.equal(bill.audio_text,'Bill');
  assert.equal(bill.illustration_source_id,null);
  assert.equal(lib.words.some(w=>w.word==='Ba'),false);
  assert.equal(can.mode,'description');assert.equal(can.meaning_vi,'cái lon đựng đồ uống');
  assert.equal(can.illustration_source_id,null);
  assert.equal(can.example_en,'This is my can.');
  assert.equal(lib.words.filter(w=>w.mode==='name_dictation').length,1);
});

test('communication examples preserve the supplied image sentences',()=>{
  const topics=load().topics;
  assert.deepEqual(topics[0].communication_patterns,["Hi, I'm Bill.","Hi, I'm Ba.",'Bye, Bill.']);
  assert.deepEqual(topics[1].communication_patterns,['I have a car.','I have a cake.','I have a cup.','I have a cat.']);
  assert.deepEqual(topics[2].communication_patterns,['This is my bag.','This is my hat.','This is my apple.','This is my can.']);
  assert.deepEqual(topics[3].communication_patterns,['This is a dog.','This is a duck.','This is a door.','This is a desk.']);
});

test('source provenance distinguishes transcription from authored translations and clues',()=>{
  const lib=load();
  const hashes=[
    '1eef790d514e820abd2ee765d175905648bc645e522e654ed6ff20d1570528bd',
    '0965ddc4dc9398e991181421a4a3557fb7cb9c82d6ab322a3371a823443a4a9c',
    '9592e02383432741ffba820be6028ffc260b9a05c684483bfd9ddb4d400cc1e9',
    '38516bab19d64bb7843515d929a4feb3984b40fc506266e9e6bb9156f73693f9'
  ];
  assert.deepEqual(lib.source_images.map(s=>s.sha256),hashes);
  for(const w of lib.words){
    const topic=lib.topics.find(t=>t.id===w.topic_ids[0]);
    assert.equal(w.source_image_sha256,hashes[topic.unit_number-1]);
    assert.equal(w.source_ref,'User-supplied image / Unit '+topic.unit_number);
    assert.deepEqual(w.source_pages,[]);
    assert.equal(w.meaning_vi_source,null);assert.match(w.meaning_origin,/Authored Vietnamese/);
    assert.match(w.teaching_content_origin,/English clues and Vietnamese meanings are authored/);
    assert.equal(w.example_origin.startsWith('Transcribed'),topic.communication_patterns.includes(w.example_en));
  }
});

test('original Flyers library is unchanged and new image links point to explicit existing senses',()=>{
  const bytes=fs.readFileSync(path.join(root,'data/library.json'));
  assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'),'c38abb08d3fe0c8cf6f0ca2004e2f7a08d6e718046a6f9dabaad97191f4ec11d');
  const original=JSON.parse(bytes),lib=load(),ids=new Set(original.words.map(w=>w.id));
  assert.equal(original.words.length,954);assert.notEqual(lib.library_id,original.library_id);
  assert.match(lib.fingerprint,/^[a-f0-9]{20}$/);
  for(const w of lib.words){
    assert.equal(ids.has(w.id),false);
    if(w.illustration_source_id){
      const source=original.words.find(old=>old.id===w.illustration_source_id);
      assert.ok(source);assert.equal(source.word,w.word);
      assert.equal(w.illustration_key,w.id);
    }
  }
});
