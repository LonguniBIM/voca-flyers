/* Separate learning libraries; explicit sense mappings never merge learner history. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.FlyersLibraries=api;})(typeof globalThis!=='undefined'?globalThis:this,function(){
'use strict';
function create(data){
 const primary={...data,label:'Flyers',unitBased:false};
 return [primary,...[data.english1,data.english5].filter(Boolean).map(library=>unitPack(data,library))];
}
function unitPack(data,library){
 const source=data.illustrations;
 const illustrations={schema_version:source.schema_version,default_online_enabled:false,provider_priority:source.provider_priority.slice(),manual_only_providers:(source.manual_only_providers||[]).slice(),byWordId:{},candidatesByWordId:{},rejectedByWordId:{},notes:'Explicit same-meaning mappings from the Flyers catalog. Existing approved artwork is reused; local candidates require a separate decision for each Unit word. Unmapped words remain without a picture.'};
 for(const word of library.words){
  const id=word.illustration_source_id;if(!id||word.mode==='name_dictation')continue;
  const sourceWord=data.library.words.find(w=>w.id===id);
  if(!sourceWord||sourceWord.word.toLowerCase()!==word.word.toLowerCase())throw Error('Invalid illustration source for '+word.id);
  const adapt=entry=>({...entry,word:word.word,word_id:word.id,meaning_vi:word.meaning_vi,topic_ids:word.topic_ids.slice(),source_word_id:id,...(entry.review_status==='needs_manual_review'?{review_scope:word.id,alt:'Illustration to review for '+word.word}:{})});
  if(source.byWordId[id])illustrations.byWordId[word.id]=adapt(source.byWordId[id]);
  const candidates=source.candidatesByWordId?.[id];
  if(candidates)illustrations.candidatesByWordId[word.id]=Array.isArray(candidates)?candidates.map(adapt):adapt(candidates);
 }
 const initialTopics=library.topics.slice(0,1).map(t=>t.id);
 const initialCount=Math.min(4,library.words.filter(w=>w.topic_ids.some(id=>initialTopics.includes(id))).length);
 return {library,illustrations,label:library.title,unitBased:true,initialTopics,initialCount,speaking:[]};
}
return {create};
});
