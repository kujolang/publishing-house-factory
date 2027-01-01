// Text nodes only. No submitted markup executes in the desk.
function labels(values) {
  ['floor','outputs','reviews'].forEach((id,i)=>$('tab-'+id).textContent=values[i]);
}
function legacyLabels(){labels(['Factory floor','Campaign outputs','Review desk'])}
function showEdition(run,desk){
  const doc=desk.document;
  const floor=$('floor'), outputs=$('outputs'), reviews=$('reviews');
  labels(['Reading desk','Editions & files','Review history']);
  $('run-context').textContent='AUTHORED EDITION / '+run.run;
  $('headline').textContent=run.title;
  $('subhead').textContent=doc?doc.house.effective.name+' · '+doc.locale+' · Local review copy':'This copy is unavailable for review.';
  $('status').textContent=doc?'Human review required':desk.status||'Verification failed';
  $('metrics').replaceChildren();
  $('notice').textContent='';
  for(const root of [floor,outputs,reviews])root.replaceChildren();
  showTab(tab);
  if(!doc){
    $('notice').textContent=desk.next||'Inspect current bytes with npm run factory -- verify '+run.run;
    return;
  }
  for(const [number,label] of [[desk.pieces.length,'pieces'],[desk.claims.length,desk.claims.length===1?'mapped claim':'mapped claims'],[desk.uncovered.length,'awaiting review'],[desk.calls,'model calls']]){
    const m=el('div',undefined,'metric');
    m.append(el('strong',String(number)),el('span',label));$('metrics').append(m);
  }
  const grid=el('div',undefined,'reader'),page=el('div',undefined,'page'),rail=el('aside',undefined,'rail');
  rail.tabIndex=-1;
  rail.setAttribute('aria-label','Passage evidence');
  const controls=el('div',undefined,'filters');
  const selector=el('select');selector.setAttribute('aria-label','Filter by channel');
  const addOption=(select,value,label)=>{const o=el('option',label);o.value=value;select.append(o)};
  addOption(selector,'','All channels');
  for(const channel of new Set(doc.blocks.map(x=>x.channel)))addOption(selector,channel,channel);
  const filter=el('select');filter.setAttribute('aria-label','Filter by review state');
  for(const [value,label] of [['','All passages'],['change','Changed passages'],['flag','Open findings'],['missing','Missing review']])addOption(filter,value,label);
  const role=el('select');role.setAttribute('aria-label','Filter by desk');
  addOption(role,'','All desks');
  for(const name of new Set(Object.values(doc.pieces).map(x=>x.role).filter(Boolean)))addOption(role,name,name.replaceAll('-',' '));
  controls.append(selector,filter,role,el('span','Select a passage to inspect its evidence.','muted'));
  grid.append(page,rail);floor.append(controls,grid);
  const flags=[...doc.flags,...desk.feedback.flatMap(r=>r.findings)];
  function show(b,focus){
    for(const btn of page.querySelectorAll('button'))btn.setAttribute('aria-pressed',String(btn.dataset.key===b.id));
    rail.replaceChildren(el('div',b.piece+' / '+b.field,'eyebrow'),el('h2','Passage evidence'));
    const change=desk.diff?.changed[b.id];
    if(change){
      const compare=el('div',undefined,'compare');
      compare.append(el('del',change.before||'Added'),el('ins',change.after));
      rail.append(compare,el('small','New review required · '+change.reason));
    }
    for(const flag of flags.filter(x=>x.block===b.id))rail.append(el('p',flag.reason||flag.correction));
    const refs=b.spans.concat(...(doc.assets||[]).filter(a=>a.block===b.id).flatMap(a=>[a.captionSpans,a.altSpans]));
    if(!refs.length)rail.append(el('p','No declared claims. Check this passage for unmarked assertions.','muted'));
    for(const id of new Set(refs.map(x=>x.claim))){
      const claim=doc.claims[id];
      rail.append(el('h3',claim.text),el('p',claim.qualification));
      for(const e of claim.evidence){
        const q=el('blockquote');
        const rights=desk.rights.find(x=>x.id===e.source);
        if(rights)rail.append(el('small',[doc.credits?.[e.source]||e.source,rights.rights,rights.disclosure].join(' · ')));
        q.append(document.createTextNode((e.start>e.before.length?'…':'')+e.before),el('mark',e.quote),document.createTextNode(e.after));
        rail.append(q,el('small',e.source+' · characters '+e.start+'–'+e.end+' · '+e.sha256.slice(0,12)));
      }
      rail.append(el('h3','Also used in'));
      for(const k of new Set(doc.reuses[id])){
        const target=doc.blocks.find(x=>x.id===k);
        if(!target||target===b)continue;
        rail.append(action(target.piece+' / '+target.id,()=>{
          selector.value='';filter.value='';role.value='';draw(target.id);
          page.querySelector('[aria-pressed=true]').focus();
        }));
      }
    }
    if(focus)rail.focus();
  }
  function draw(key){
    page.replaceChildren();rail.replaceChildren();
    const blocks=doc.blocks.filter(b=>(!role.value||doc.pieces[b.piece].role===role.value)&&(!selector.value||selector.value===b.channel)&&
      (!filter.value||(filter.value==='change'&&desk.diff?.changed[b.id])||
        (filter.value==='flag'&&flags.some(f=>f.block===b.id))||
        (filter.value==='missing'&&desk.uncovered.includes(b.piece))));
    for(const b of blocks){
      const button=action('',()=>show(b,true),'line');
      button.dataset.key=b.id;
      button.append(el('small',(b.channel===b.piece?b.channel:b.channel+' / '+b.piece)+' · '+b.field),document.createTextNode(b.text.replace(/^#{1,3} /,'')));
      page.append(button);
    }
    if(blocks.length)show(blocks.find(b=>b.id===key)||blocks[0],false);
    else page.append(el('p','No passages match this filter.'));
  }
  role.onchange=selector.onchange=filter.onchange=()=>draw();draw();
  outputs.append(el('h2','Local files'));
  for(const [key,piece] of Object.entries(doc.pieces)){
    const row=el('div',undefined,'filters');
    row.append(el('strong',key+' · '+piece.channel));
    for(const ext of ['md','html',...(piece.channel==='email'?['txt']:piece.channel==='script'?['json']:[])])
      row.append(link(ext.toUpperCase(),artifact('output/pieces/'+key+'.'+ext)));
    outputs.append(row);
  }
  if(doc.blocks.some(b=>b.channel==='chapter'))outputs.append(link('Download EPUB',artifact('output/pieces/edition.epub')));
  outputs.append(el('h2','Rights and disclosure'));
  const rightsFilter=el('select');rightsFilter.setAttribute('aria-label','Filter rights');
  addOption(rightsFilter,'','All rights');
  for(const label of new Set(desk.rights.flatMap(s=>[s.rights,s.disclosure])))addOption(rightsFilter,label,label);
  const list=el('div');
  rightsFilter.onchange=()=>list.replaceChildren(...desk.rights.filter(s=>!rightsFilter.value||[s.rights,s.disclosure].includes(rightsFilter.value)).map(s=>el('p',[s.id,s.rights,s.disclosure].join(' · '))));
  outputs.append(rightsFilter,list);rightsFilter.onchange();
  for(const f of desk.priorFindings||[]){
    reviews.append(el('h3','Previous finding · '+f.block),el('p',f.correction));
    if(f.redline){
      const change=el('div',undefined,'compare');
      change.append(el('del',f.redline.before),el('ins',f.redline.after||'Removed'));reviews.append(change);
    }
    reviews.append(el('small','Independent recheck required'));
  }
  reviews.append(el('h2','Verified package'),el('p',desk.packageSha256),el('p','Editorial feedback cannot authorize publication.'));
  reviews.append(el('h3','Outstanding reviews'));
  if(!desk.uncovered.length)reviews.append(el('p','All requested review scopes are covered. Publication remains disabled.'));
  for(const [piece,scopes] of Object.entries(desk.missingReviews||{})){
    reviews.append(el('p',piece+' · '+scopes.join(' and ')));
  }
  reviews.append(el('p','Model cost · '+desk.cost+' · Operator attempts '+JSON.stringify(desk.attempts)));
  if(desk.parent)reviews.append(el('p','Parent edition · '+desk.parent.run));
  if(!desk.feedback.length)reviews.append(el('p','No independent feedback recorded.'));
  for(const entry of desk.feedback){
    reviews.append(el('h3',entry.reviewer+' · '+entry.scope+' · '+entry.verdict));
    for(const f of entry.findings)reviews.append(el('p',f.block+' · '+f.severity+' · '+f.correction));
  }
}
