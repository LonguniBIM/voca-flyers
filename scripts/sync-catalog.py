#!/usr/bin/env python3
"""Keep exportable JSON catalogs and the offline inline copy identical."""
from pathlib import Path
import argparse,json,re
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');a=p.parse_args()
path=ROOT/'index.html';s=path.read_text(encoding='utf-8');m=re.search(r'(<script type="application/json" id="appData">)(.*?)(</script>)',s,re.S);D=json.loads(m[2])
library=json.loads((ROOT/'data/library.json').read_text(encoding='utf-8'));images=json.loads((ROOT/'data/illustrations.json').read_text(encoding='utf-8'))
english1=json.loads((ROOT/'data/english1-units.json').read_text(encoding='utf-8'))
english5=json.loads((ROOT/'data/english5-units.json').read_text(encoding='utf-8'))
packs=(ROOT/'scripts/library-packs.js').read_text(encoding='utf-8')
packs_marker='/* Separate learning libraries;'
ids=[w['id'] for w in library['words']];assert len(ids)==len(set(ids));assert set(images['candidatesByWordId']).issubset(ids)
helper=(ROOT/'scripts/illustration-pictures-v2.js').read_text(encoding='utf-8');gallery=(ROOT/'scripts/image-review-gallery.js').read_text(encoding='utf-8');assert helper.count('/* EMBED_REVIEW_GALLERY */')==1;helper=helper.replace('/* EMBED_REVIEW_GALLERY */',gallery)
start=s.index('/* Curated pictures only.');end=s.index('</script>',start)
if a.check:
 assert D['library']==library and D['illustrations']==images,'Inline catalog differs from exportable JSON'
 assert D.get('english1')==english1,'Inline English 1 library differs from exportable JSON'
 assert D.get('english5')==english5,'Inline English 5 library differs from exportable JSON'
 assert s[start:end]==helper,'Embedded image module is stale'
 packs_start=s.index(packs_marker);packs_end=s.index('</script>',packs_start)
 assert s[packs_start:packs_end]==packs,'Embedded library selection module is stale'
else:
 s=s[:start]+helper+s[end:];m=re.search(r'(<script type="application/json" id="appData">)(.*?)(</script>)',s,re.S)
 D['library']=library;D['illustrations']=images;D['english1']=english1;D['english5']=english5;s=s[:m.start(2)]+json.dumps(D,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+s[m.end(2):]
 if packs_marker in s:
  packs_start=s.index(packs_marker);packs_end=s.index('</script>',packs_start);s=s[:packs_start]+packs+s[packs_end:]
 else:
  ui="<script>(function(){'use strict';\nconst C=window.RiseG5Core"
  assert ui in s,'Application entry point not found'
  s=s.replace(ui,'<script>'+packs+'</script>'+ui,1)
 path.write_text(s,encoding='utf-8',newline='\n')
print('Catalog and image module', 'verified' if a.check else 'synchronized',':',len(ids),'records')
