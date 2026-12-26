'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root=path.join(__dirname,'..');
const base={library:JSON.parse(fs.readFileSync(path.join(root,'data/library.json'),'utf8')),illustrations:JSON.parse(fs.readFileSync(path.join(root,'data/illustrations.json'),'utf8')),initialTopics:['animals'],initialCount:10,speaking:[]};
test('separate learning libraries preserve the original and scope picture approvals to each new meaning',()=>{
 const L=require('../scripts/library-packs.js');
 const book=base.library.words.find(w=>w.word==='book');
 const bag=base.library.words.find(w=>w.word==='bag');
 const extra={schema_version:1,library_id:'english1-global-success-units-1-4',title:'Tiếng Anh 1 - Chia theo Unit',fingerprint:'fixture',topics:[{id:'ta1-unit-01',title:'Unit 1',kind:'vocabulary'}],words:[{...book,id:'ta1-u01-book',topic_ids:['ta1-unit-01'],illustration_source_id:book.id},{...bag,id:'ta1-u03-bag',topic_ids:['ta1-unit-01'],illustration_source_id:bag.id},{...book,id:'ta1-u03-can',word:'can',meaning_vi:'cái lon',topic_ids:['ta1-unit-01'],illustration_source_id:null}]};
 const before=JSON.stringify(base),packs=L.create({...base,english1:extra});
 assert.equal(packs.length,2);assert.equal(packs[0].library,base.library);assert.equal(packs[1].library,extra);
 assert.equal(packs[1].label,'Tiếng Anh 1 - Chia theo Unit');assert.deepEqual(packs[1].initialTopics,['ta1-unit-01']);assert.equal(packs[1].initialCount,3);
 assert.equal(JSON.stringify(base),before);
 const r=packs[1].illustrations;
 assert.equal(r.byWordId['ta1-u01-book'].review_status,'approved_by_user');assert.equal(r.byWordId['ta1-u01-book'].source_word_id,book.id);
 assert.equal(r.candidatesByWordId['ta1-u03-bag'].review_status,'needs_manual_review');assert.equal(r.candidatesByWordId['ta1-u03-bag'].review_scope,'ta1-u03-bag');
 assert.equal(r.byWordId['ta1-u03-can'],undefined);assert.equal(r.candidatesByWordId['ta1-u03-can'],undefined);
 assert.ok(!Object.hasOwn(r.byWordId,book.id));
});

test('three library packs contain independent grade catalogs and preserve moved Unit 8 illustration IDs',()=>{
 const L=require('../scripts/library-packs.js'),english1=JSON.parse(fs.readFileSync(path.join(root,'data/english1-units.json'),'utf8')),english5=JSON.parse(fs.readFileSync(path.join(root,'data/english5-units.json'),'utf8'));
 const packs=L.create({...base,english1,english5});
 assert.equal(packs.length,3);assert.deepEqual(packs.map(p=>p.library.words.length),[954,28,20]);
 assert.equal(packs[2].label,'Tiếng Anh 5 - Chia theo Unit');assert.deepEqual(packs[2].initialTopics,['ta1-unit-08']);
 for(const w of english5.words){assert.ok(!english1.words.some(x=>x.id===w.id));if(w.illustration_source_id){const e=packs[2].illustrations.byWordId[w.id]||packs[2].illustrations.candidatesByWordId[w.id];if(e)assert.equal(e.word_id,w.id);}}
});

test('Unit 5 reuses food-sense candidates without approving them',()=>{
 const L=require('../scripts/library-packs.js'),english1=JSON.parse(fs.readFileSync(path.join(root,'data/english1-units.json'),'utf8'));
 const registry=L.create({...base,english1})[1].illustrations;
 for(const word of ['fish','milk','chicken']){
  const id='ta1-u05-'+word,entry=registry.candidatesByWordId[id];
  assert.equal(entry.review_scope,id);
  assert.equal(entry.review_status,'needs_manual_review');
  assert.equal(registry.byWordId[id],undefined);
 }
 assert.equal(registry.candidatesByWordId['ta1-u05-chips'],undefined);
});
