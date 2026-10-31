'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const root=path.join(__dirname,'..'),html=fs.readFileSync(path.join(root,'index.html'),'utf8');
const D=JSON.parse(html.match(/id="appData">([\s\S]*?)<\/script>/)[1]);
const ctx=vm.createContext({URL,console,location:{href:'https://longunibim.github.io/voca-flyers/index.html'}});
for(const m of html.matchAll(/<script>([\s\S]*?)<\/script>/g))if(!m[1].includes('window.FlyersAppStatus'))vm.runInContext(m[1],ctx);
const C=ctx.RiseG5Core,F=ctx.FlyersCore,copy=x=>JSON.parse(JSON.stringify(x));
const at='2026-10-31T03:00:00Z';
function create(options={}){return F.createSession(D.library,['animals'],1,{id:'picture-session',at,rng:()=>0,...options});}
function solve(s,when='2026-10-31T03:00:03Z'){
 const q=s.questions[s.index];
 for(const letter of C.letters(q.answer))C.placeTile(q,q.tiles.find(t=>t.letter===letter&&!q.slots.includes(t.id)).id);
 return C.check(q,when);
}

test('the picture-before-answer option belongs to a session and survives backup restore',()=>{
 const enabled=create({showPictureBeforeAnswer:true}),disabled=create();
 assert.equal(enabled.showPictureBeforeAnswer,true);
 assert.equal(disabled.showPictureBeforeAnswer,false);
 assert.equal(enabled.reviewOnly,false);
 assert.equal(F.validateSession(enabled),true);
 const restored=F.prepareImport(F.backup([enabled],enabled.id,{showPictureBeforeAnswer:false}),[]).additions[0];
 assert.equal(restored.showPictureBeforeAnswer,true);
 const legacy=copy(disabled);delete legacy.showPictureBeforeAnswer;
 const before=JSON.stringify(legacy);
 assert.equal(F.validateSession(legacy),true);
 assert.equal(F.report(legacy).showPictureBeforeAnswer,false);
 assert.equal(JSON.stringify(legacy),before);
 assert.equal(F.prepareImport(F.backup([legacy]),[legacy]).additions.length,0);
 assert.equal(F.validateSession({...enabled,showPictureBeforeAnswer:'true'}),false);
});

test('a displayed preview is recorded once without an attempt and excludes audio-only success',()=>{
 const s=create({showPictureBeforeAnswer:true});
 const q=F.present(s,'2026-10-31T03:00:01Z');
 assert.equal(F.recordPicturePreview(s,q.instanceId,'2026-10-31T03:00:02Z'),true);
 assert.equal(F.recordPicturePreview(s,q.instanceId,'2026-10-31T03:00:02.500Z'),false);
 assert.equal(q.picturePreviewShownAt,'2026-10-31T03:00:02Z');
 assert.equal(q.attempts.length,0);
 assert.equal(q.firstCorrect,null);
 assert.equal(solve(s).kind,'correct');
 assert.equal(q.firstCorrect.pictureShownBeforeFirstCorrect,true);
 assert.equal(q.firstCorrect.independentFirstAttemptCorrect,true);
 const frozen=JSON.stringify(q.firstCorrect),report=F.report(s);
 assert.equal(report.audioOnlyFirstTryCount,0);
 assert.equal(report.picturePreviewCount,1);
 assert.equal(report.pictureSupportedSolvedCount,1);
 assert.equal(report.rows[0].pictureShownBeforeAnswer,true);
 assert.equal(report.rows[0].picturePreviewShownAt,q.picturePreviewShownAt);
 assert.equal(F.validateSession(s),true);
 assert.equal(F.recordPicturePreview(s,q.instanceId,'2026-10-31T03:00:04Z'),false);
 assert.equal(JSON.stringify(q.firstCorrect),frozen);
});

test('picture support is included in exported reports without rewriting old sessions',()=>{
 const s=create({showPictureBeforeAnswer:true}),q=F.present(s,'2026-10-31T03:00:01Z');
 F.recordPicturePreview(s,q.instanceId,'2026-10-31T03:00:02Z');
 solve(s);F.finish(s,false,'2026-10-31T03:00:04Z');
 const report=F.report(s),restored=F.prepareImport(F.backup([s]),[]).additions[0];
 assert.equal(report.showPictureBeforeAnswer,true);
 assert.deepEqual(copy(F.report(restored)),copy(report));
 const sessionCsv=F.sessionsCsv([s]),detailCsv=F.detailsCsv([s]);
 assert.match(sessionCsv,/"show_picture_before_answer"/);
 assert.match(sessionCsv,/"pictures_seen_before_answer"/);
 assert.match(sessionCsv,/"picture_supported_solved"/);
 assert.match(detailCsv,/"picture_shown_before_answer"/);
 assert.match(detailCsv,/"picture_preview_shown_at_utc"/);
 assert.match(detailCsv,/"2026-10-31T03:00:02Z"/);
 const old=create();delete old.showPictureBeforeAnswer;
 F.present(old,'2026-10-31T03:00:01Z');solve(old);
 old.questions[0].firstCorrect=copy(old.questions[0].firstCorrect);delete old.questions[0].firstCorrect.pictureShownBeforeFirstCorrect;
 const before=JSON.stringify(old);
 assert.equal(F.validateSession(old),true);
 assert.equal(F.report(old).audioOnlyFirstTryCount,1);
 assert.equal(F.report(old).picturePreviewCount,0);
 assert.equal(JSON.stringify(old),before);
 assert.equal(F.prepareImport(F.backup([old]),[old]).additions.length,0);
});

test('preview exposure rejects stale, unopened, closed, disabled and name-dictation questions',()=>{
 const enabled=create({showPictureBeforeAnswer:true}),question=enabled.questions[0];
 assert.equal(F.recordPicturePreview(enabled,question.instanceId),false);
 F.present(enabled,'2026-10-31T03:00:01Z');
 assert.equal(F.recordPicturePreview(enabled,'another-session:0'),false);
 assert.equal(F.recordPicturePreview(enabled,question.instanceId,'not-a-date'),false);
 assert.equal(question.picturePreviewShownAt,undefined);
 C.skip(question,'2026-10-31T03:00:02Z');
 assert.equal(F.recordPicturePreview(enabled,question.instanceId),false);
 assert.equal(F.report(enabled).skippedCount,1);
 assert.equal(F.report(enabled).solvedCount,0);
 assert.equal(F.report(enabled).picturePreviewCount,0);
 const disabled=create(),dq=F.present(disabled,'2026-10-31T03:00:01Z');
 assert.equal(F.recordPicturePreview(disabled,dq.instanceId),false);
 solve(disabled);
 assert.equal(F.report(disabled).audioOnlyFirstTryCount,1);
 const names=F.createSession(D.library,['names'],1,{showPictureBeforeAnswer:true,id:'names',at,rng:()=>0});
 const name=F.present(names,'2026-10-31T03:00:01Z');
 assert.equal(F.recordPicturePreview(names,name.instanceId),false);
 assert.equal(F.validateSession(names),true);
});

test('preview evidence and immutable success must agree when importing a backup',()=>{
 const s=create({showPictureBeforeAnswer:true}),q=F.present(s,'2026-10-31T03:00:01Z');
 F.recordPicturePreview(s,q.instanceId,'2026-10-31T03:00:02Z');solve(s);
 for(const alter of [
  x=>{x.showPictureBeforeAnswer=false;},
  x=>{x.questions[0].picturePreviewShownAt='bad-date';},
  x=>{x.questions[0].firstCorrect.pictureShownBeforeFirstCorrect=false;},
  x=>{delete x.questions[0].firstCorrect.pictureShownBeforeFirstCorrect;},
  x=>{delete x.questions[0].picturePreviewShownAt;}
 ]){
  const invalid=copy(s);alter(invalid);
  assert.equal(F.validateSession(invalid),false);
  assert.throws(()=>F.prepareImport(F.backup([invalid]),[]),/Invalid session/);
 }
});
