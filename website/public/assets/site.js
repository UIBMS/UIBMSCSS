import {load, save, setupAppearance} from './appearance.js';

// Website behavior only. The CSS framework has no JavaScript runtime.
const $=(selector,root=document)=>root.querySelector(selector);
const $$=(selector,root=document)=>[...root.querySelectorAll(selector)];
const data=JSON.parse($('#site-data').textContent);
const root=document.documentElement;
const navKey='uibmscss:navigation:v2';
const scrollKey='uibmscss:navigation-scroll:v2';
function setupNavigation(){
  // Native details supplies disclosure; JavaScript only persists its state.
  // Both authored navigation trees use the same catalogue and group keys.
  const sidebar=$('#site-sidebar'), nav=$('#site-doc-nav'), mobile=$('#site-mobile-doc-nav');
  const groups=$$('[data-site-nav-group]',nav).concat($$('[data-site-nav-group]',mobile));
  const saved=load(navKey,{});
  for(const group of groups){
    const key=group.dataset.siteNavGroup;
    const active=!!$('a[aria-current="page"]',group);
    if(active)group.open=true;else if(typeof saved[key]==='boolean')group.open=saved[key];
    group.addEventListener('toggle',()=>{
      const states=load(navKey,{});states[key]=group.open;save(navKey,states);
      for(const peer of groups)if(peer!==group&&peer.dataset.siteNavGroup===key&&peer.open!==group.open)peer.open=group.open;
    });
  }
  // CSS controls all breakpoint visibility. Close an active native modal if
  // its invoker disappears after rotation/resizing, otherwise it stays modal.
  const drawers=$$('#site-main-menu-drawer,#site-doc-drawer,#site-toc-drawer');
  const invoker=dialog=>$('button[commandfor="'+dialog.id+'"]');
  const reconcile=()=>{for(const drawer of drawers)if(drawer.open&&!invoker(drawer)?.getClientRects().length)drawer.close();};
  window.addEventListener('resize',reconcile,{passive:true});
  for(const drawer of drawers){
    drawer.addEventListener('beforetoggle',event=>{if(event.newState==='open')$('#site-appearance').open=false;});
    drawer.addEventListener('click',event=>{
      const link=event.target.closest('a[href^="#"]');
      if(link&&drawer.contains(link)&&!event.metaKey&&!event.ctrlKey&&!event.altKey&&!event.shiftKey){
        drawer.close();
        const target=document.getElementById(link.getAttribute('href').slice(1));
        if(target){target.setAttribute('tabindex','-1');target.focus({preventScroll:true});}
      }
    });
  }
  let restoring=true;
  const visible=()=>!!sidebar.getClientRects().length;
  if(visible()){sidebar.scrollTop=Number(load(scrollKey,0))||0;const active=$('a[aria-current="page"]',nav);if(active){const a=active.getBoundingClientRect(),b=sidebar.getBoundingClientRect();if(a.bottom>b.bottom||a.top<b.top)sidebar.scrollTop+=a.top-b.top-60;}}
  requestAnimationFrame(()=>{restoring=false;});
  sidebar.addEventListener('scroll',()=>{if(!restoring&&visible())save(scrollKey,sidebar.scrollTop);},{passive:true});
}
function setupSearch(){
  const dialog=$('#site-search'), input=$('#site-search-input'), results=$('#site-search-results'), count=$('#site-search-count');
  let index;
  const searchIndex=()=>index??=[...data.index,...data.sections].map(p=>{
    const title=p.title.toLowerCase(),aliases=(p.aliases||'').toLowerCase();
    const main=(p.title+' '+p.slug+' '+(p.pageTitle||'')+' '+p.description+' '+p.group+' '+aliases).toLowerCase();
    return {p,title,aliases,main,all:main+' '+(p.terms||'').toLowerCase()};
  });
  const render=()=>{
    const q=input.value.toLowerCase().trim(),words=q.split(/\s+/).filter(Boolean);
    let hits=q?searchIndex().map(({p,title,aliases,main,all})=>({p,score:words.every(w=>all.includes(w))?
      words.reduce((s,w)=>s+(aliases.split(/\s+/).includes(w)?24:title.includes(w)?12:main.includes(w)?5:1),0)+(title===q?32:0)+(p.topic?3:0):-1}))
      .filter(x=>x.score>=0).sort((a,b)=>b.score-a.score):data.index.filter(p=>p.slug.startsWith('docs/')).map(p=>({p}));
    const seen=new Set();
    hits=hits.filter(({p})=>{const key=p.slug+'#'+(p.anchor||'');if(seen.has(key))return false;seen.add(key);return true});
    results.replaceChildren();
    for(const {p} of hits.slice(0,25)){
      const li=document.createElement('li'), a=document.createElement('a'), title=document.createElement('strong'), description=document.createElement('small');
      a.href=data.base+(p.slug?p.slug+'/':'')+(p.anchor?'#'+p.anchor:'');
      title.textContent=p.title;description.textContent=[p.group,p.pageTitle&&p.pageTitle!==p.title?p.pageTitle:'',p.description].filter(Boolean).join(' · ');
      a.append(title,description);li.append(a);results.append(li);
    }
    count.textContent=q?(hits.length?hits.length+' matching result'+(hits.length===1?'':'s')+(hits.length>25?' (first 25 shown)':'')+'.':'No matches. Try another term.'):'Reference guides. Type to find a component, attribute, token or section.';
  };
  const open=()=>{if(!dialog.open){$('#site-appearance').open=false;dialog.showModal();render();input.focus();}};
  $('#site-search-open').addEventListener('click',open);
  input.addEventListener('input',render);
  document.addEventListener('keydown',e=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'&&!document.querySelector('dialog:modal')){e.preventDefault();open();}});
}
function setupComponentDirectory(){
 const form=$('#component-filter');if(!form)return;
 const query=$('#component-query'),category=$('#component-category'),count=$('#component-filter-count');
 const groups=$$('[data-site-component-category]');
 const indexLinks=$$('#component-index a[href^="#"]');
 function render(){
  const words=query.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
  let total=0;const visible=new Set();
  for(const group of groups){
   let matches=0;
   for(const component of $$('[data-site-component]',group)){
    const text=($('h3',component).textContent+' '+component.dataset.siteComponentKeywords).toLowerCase();
    const show=(!category.value||category.value===group.id)&&words.every(w=>text.includes(w));
    component.hidden=!show;if(show){matches++;total++;visible.add(component.id)}
   }
   group.hidden=matches===0;if(matches)visible.add(group.id);
  }
  for(const a of indexLinks)a.parentElement.hidden=!visible.has(a.getAttribute('href').slice(1));
  count.textContent=total?total+' component'+(total===1?'':'s')+' shown.':'No components match. Try another search or category.';
 }
 form.hidden=false;query.addEventListener('input',render);category.addEventListener('change',render);
 form.addEventListener('submit',e=>e.preventDefault());
 form.addEventListener('reset',()=>requestAnimationFrame(render));render();
}
function setupSectionNavigation(){
 const links=$$(':is(#site-toc-nav,#site-mobile-toc-nav) a[href^="#"]');if(!links.length)return;
 const targets=[...new Set(links.map(a=>a.getAttribute('href').slice(1)))].map(id=>document.getElementById(id)).filter(Boolean);
 let requested=false;
 function update(){
  requested=false;const header=$('#site-header'),rail=header.getBoundingClientRect().bottom+24;
  let active=targets[0];
  for(const target of targets){if(target.getBoundingClientRect().top<=rail)active=target;else break}
  if(!active)return;
  for(const a of links){if(a.getAttribute('href')==='#'+active.id)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')}
 }
 function schedule(){if(!requested){requested=true;requestAnimationFrame(update)}}
 window.addEventListener('scroll',schedule,{passive:true});window.addEventListener('resize',schedule,{passive:true});window.addEventListener('hashchange',schedule);schedule();
}
function setupCopy(){
 document.addEventListener('click',async e=>{
  const button=e.target.closest('[data-site-copy]');if(!button)return;
  const block=button.closest('[data-site-code]'), code=$('code',block), status=$('output',block), text=code.textContent;
  try{if(!navigator.clipboard?.writeText)throw new Error('Clipboard unavailable');await navigator.clipboard.writeText(text);status.textContent='Copied!';}
  catch{const range=document.createRange();range.selectNodeContents(code);const selection=window.getSelection();selection.removeAllRanges();selection.addRange(range);let copied=false;try{copied=document.execCommand('copy');}catch{}if(copied){selection.removeAllRanges();status.textContent='Copied!';}else{status.textContent='Code selected. Press Ctrl/Cmd+C.';}}
  clearTimeout(button.copyTimer);button.copyTimer=setTimeout(()=>{status.textContent='';},4000);
 });
}
function setupDemos(){
 for(const wrapper of $$('[data-site-preview]')){
  const run=wrapper.dataset.siteDemoRun;
  if(run==='indeterminate'){const input=$('input[type=checkbox]',wrapper);if(input)input.indeterminate=true;}
  if(run?.startsWith('dialog:')){
    const [,id,button]=run.split(':'),dialog=wrapper.querySelector('#'+CSS.escape(id)),trigger=wrapper.querySelector('#'+CSS.escape(button));
    if(trigger&&dialog&&(!('commandForElement' in trigger)||!('command' in trigger)))
      trigger.addEventListener('click',()=>{if(!dialog.open)dialog.showModal();});
  }
  wrapper.addEventListener('submit',e=>{if(e.target.getAttribute('method')?.toLowerCase()==='dialog')return;e.preventDefault();$('[data-site-demo-status]',wrapper).textContent='Valid submission. This documentation demo does not transmit data.';});
  const status=$('[data-site-demo-status]',wrapper);
  wrapper.addEventListener('reset',()=>{status.textContent='Native form reset.';});
  wrapper.addEventListener('click',e=>{
    const button=e.target.closest('button[type=button],input[type=button]');
    if(['toast','stepper','pagination','chips','command','dashboard'].includes(run)||!button||button.disabled||button.matches('[popovertarget],[commandfor],[aria-pressed],[role=tab]')||button.closest('[data-uibms-form-popup],[data-uibms-form-control]'))return;
    if(run?.startsWith('dialog:')&&button.id===run.split(':')[2])return;
    status.textContent='Button activated. This is a local styling demonstration; no application action is connected.';
  });
  wrapper.addEventListener('input',e=>{
    const input=e.target;
    if(input.matches('input[type=range]'))status.textContent=(input.labels?.[0]?.textContent.trim()||'Range')+': '+input.value;
    else if(input.matches('input[type=checkbox],input[type=radio]'))status.textContent=(input.labels?.[0]?.textContent.trim()||'Choice')+': '+(input.checked?'selected':'not selected');
    else if(input.matches('select'))status.textContent='Selected: '+[...input.selectedOptions].map(o=>o.label).join(', ');
  });
 }
}
function setupLiveContext(){
 const frames=$$('[data-site-scope-frame]'),swatches=$$('[data-site-swatch]');
 if(!frames.length&&!swatches.length)return;
 function syncFrame(frame){
   try{const region=frame.contentDocument?.querySelector('[data-uibms]');if(!region)return;for(const p of data.profiles){if(p.key!=='material')region.setAttribute('data-'+p.key,root.getAttribute('data-'+p.key)||p.default);}}catch{/* Cross-origin frames cannot be synchronized. */}
 }
 function update(){
   for(const frame of frames)syncFrame(frame);
   for(const swatch of swatches){const output=swatch.parentElement.querySelector('[data-site-swatch-value]');if(output)output.textContent=getComputedStyle(swatch).backgroundColor;}
 }
 for(const frame of frames)frame.addEventListener('load',()=>syncFrame(frame));
 new MutationObserver(update).observe(root,{attributes:true,attributeFilter:data.profiles.map(p=>'data-'+p.key)});
 root.addEventListener('uibms:appearancechange',update);
 matchMedia('(prefers-color-scheme: dark)').addEventListener?.('change',update);update();
}
setupAppearance(data.profiles);setupNavigation();setupSearch();setupCopy();setupDemos();setupLiveContext();setupComponentDirectory();setupSectionNavigation();
const header=$('#site-header');
function resizeHeader(){const size=header.getBoundingClientRect().height+'px';if(root.style.getPropertyValue('--site-header-size')!==size)root.style.setProperty('--site-header-size',size);}
resizeHeader();if('ResizeObserver' in window)new ResizeObserver(resizeHeader).observe(header);else window.addEventListener('resize',resizeHeader);
root.setAttribute('data-site-ready','');
