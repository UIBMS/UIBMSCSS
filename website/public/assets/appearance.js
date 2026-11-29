import {appearanceKey,legacyCustomizerKey,customKeys,sanitizeCustom,customTokens,createFontLoader} from './custom-appearance.js';
const $=(selector,root=document)=>root.querySelector(selector);
export function load(key,fallback){try{return JSON.parse(localStorage.getItem(key)||'null')??fallback;}catch{return fallback;}}
export function save(key,value){try{localStorage.setItem(key,JSON.stringify(value));return true;}catch{return false;}}

export function setupPreferenceControls(profiles,{form,reset,status}){
 const root=document.documentElement;
 const allowedPalettes=profiles.find(p=>p.key==='palette').values;
 let record=load(appearanceKey,{})||{},applied=new Set(),fontKey='',fontFamily='',fontTicket=0;
 const fonts=createFontLoader();
 const contrast=matchMedia('(prefers-contrast: more)'),forced=matchMedia('(forced-colors: active)');
 const current=()=>Object.fromEntries(profiles.map(p=>[p.key,root.getAttribute('data-'+p.key)]));
 const context=()=>{
  const state=current(),custom=sanitizeCustom(record.customizer?.custom,allowedPalettes);
  for(const key of customKeys){
   const fallback=key==='palette'?custom.palette.base:profiles.find(p=>p.key===key).default;
   if(record.customizer?.profiles?.[key]==='custom'&&state[key]===record[key]&&record[key]===fallback&&
      (key!=='palette'||(custom.palette.light&&custom.palette.dark)))state[key]='custom';
  }
  return {state,custom};
 };
 function sync(){
  const {state}=context();
  for(const p of profiles){
   const select=form.elements.namedItem(p.key);
   const active=state[p.key]==='custom';
   let option=select.querySelector('option[value="custom"]');
   if(active&&!option){option=new Option('Custom (saved)','custom');option.disabled=true;select.append(option)}
   if(!active&&option)option.remove();
   select.value=active?'custom':p.values.includes(state[p.key])?state[p.key]:p.default;
  }
 }
 function paint(){
  const {state,custom}=context();
  const tokens=customTokens(state,custom,fontFamily,{contrast:contrast.matches,forced:forced.matches});
  for(const key of applied)if(!(key in tokens))root.style.removeProperty(key);
  for(const [key,value] of Object.entries(tokens))if(root.style.getPropertyValue(key)!==value)root.style.setProperty(key,value);
  applied=new Set(Object.keys(tokens));
  // Also notify contextual documentation readouts when only token values change.
  root.dispatchEvent(new Event('uibms:appearancechange'));
  sync();
 }
 function refresh(){
  const {state,custom}=context(),f=custom.font;
  const next=state.typography==='custom'&&f.applied?JSON.stringify(f):'';
  if(next!==fontKey){
   fontKey=next;fontFamily='';const ticket=++fontTicket;fonts.clear();
   if(next)fonts.load(f).then(result=>{
    if(ticket!==fontTicket||!result)return;
    fontFamily=result.family;paint();
   }).catch(()=>{if(ticket===fontTicket){fontFamily='';paint();status.textContent='Saved font unavailable; using its fallback.'}});
  }
  paint();
 }
 function applyRecord(next){
  record=next&&typeof next==='object'&&!Array.isArray(next)?next:{};
  for(const p of profiles)root.setAttribute('data-'+p.key,p.values.includes(record[p.key])?record[p.key]:p.default);
  refresh();
 }
 // Restore even when storage is disabled; the static defaults remain usable.
 refresh();
 new MutationObserver(refresh).observe(root,{attributes:true,attributeFilter:profiles.map(p=>'data-'+p.key)});
 form.addEventListener('change',e=>{
  const p=profiles.find(p=>p.key===e.target.name);
  if(!p||!p.values.includes(e.target.value))return;
  const next={...record,...current(),[p.key]:e.target.value};
  if(record.customizer)next.customizer={...record.customizer,profiles:{...record.customizer.profiles,[p.key]:e.target.value}};
  applyRecord(next);
  status.textContent=save(appearanceKey,next)?'Appearance saved.':'Appearance applied for this page.';
 });
 form.addEventListener('submit',e=>e.preventDefault());
 reset.addEventListener('click',()=>{
  const next=Object.fromEntries(profiles.map(p=>[p.key,p.default]));
  applyRecord(next);
  const stored=save(appearanceKey,next);
  if(stored)try{localStorage.removeItem(legacyCustomizerKey)}catch{}
  status.textContent=stored?'Defaults restored.':'Defaults restored for this page.';
 });
 window.addEventListener('storage',e=>{if(e.key===appearanceKey||e.key===null)applyRecord(load(appearanceKey,{}))});
 contrast.addEventListener?.('change',paint);forced.addEventListener?.('change',paint);
}
export function setupAppearance(profiles){
 const details=$('#site-appearance');
 setupPreferenceControls(profiles,{form:$('#site-appearance-form'),reset:$('#site-appearance-reset'),status:$('#site-appearance-status')});
 details.hidden=false;
 document.addEventListener('pointerdown',e=>{if(details.open&&!details.contains(e.target))details.open=false;});
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&details.open){details.open=false;details.querySelector('summary').focus();}});
}
