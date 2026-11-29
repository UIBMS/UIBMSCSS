// Site-only preference model. Never parse saved data as arbitrary CSS.
export const customKeys=['palette','density','shape','border','typography'];
export const roles=[['accent','Accent'],['on-accent','Button text'],['accent-ink','Accent ink'],['link','Links'],['background','Page'],['surface','Surface'],['surface-subtle','Subtle surface'],['text','Text'],['text-muted','Muted text'],['border-strong','Border'],['focus','Focus'],['success','Success'],['warning','Warning'],['danger','Error'],['info','Info']];
export const freshCustom=()=>({palette:{name:'My palette',base:'default',initialized:false,light:null,dark:null},density:.75,shape:.25,border:{width:1,intensity:28},font:{source:'system',family:'',url:'',fallback:'sans-serif',data:'',fileName:'',format:'',size:1,line:1.6,weight:650,applied:false}});
export const asOKLCH=([l,c,h])=>`oklch(${l}% ${c} ${h})`;
export const appearanceKey='uibmscss:appearance:v1';
export const legacyCustomizerKey='uibmscss:customizer:v1';

const bounded=(x,min,max,fallback)=>typeof x==='number'&&Number.isFinite(x)?Math.max(min,Math.min(max,x)):fallback;
const validColor=x=>Array.isArray(x)&&x.length===3&&x.every(Number.isFinite)&&x[0]>=0&&x[0]<=100&&x[1]>=0&&x[1]<=.4&&x[2]>=0&&x[2]<=360;
const validScheme=x=>x&&roles.every(([k])=>validColor(x[k]));
export function sanitizeCustom(raw,paletteValues){
 const d=freshCustom(),c=raw&&typeof raw==='object'?raw:{};
 if(c.palette){
  d.palette.name=String(c.palette.name||'My palette').slice(0,80);
  d.palette.base=paletteValues.includes(c.palette.base)?c.palette.base:'default';
  if(validScheme(c.palette.light)&&validScheme(c.palette.dark)){
   d.palette.light=Object.fromEntries(roles.map(([k])=>[k,[...c.palette.light[k]]]));
   d.palette.dark=Object.fromEntries(roles.map(([k])=>[k,[...c.palette.dark[k]]]));
   d.palette.initialized=!!c.palette.initialized;
  }
 }
 d.density=bounded(c.density,.25,2,d.density);d.shape=bounded(c.shape,0,2,d.shape);
 d.border.width=bounded(c.border?.width,1,4,d.border.width);
 d.border.intensity=bounded(c.border?.intensity,5,100,d.border.intensity);
 if(c.font){
  const f=c.font;
  for(const k of ['family','url','fileName','format'])if(typeof f[k]==='string')d.font[k]=f[k].slice(0,2048);
  if(['system','google','stylesheet','url','upload'].includes(f.source))d.font.source=f.source;
  if(['sans-serif','serif','monospace'].includes(f.fallback))d.font.fallback=f.fallback;
  if(typeof f.data==='string'&&/^data:font\/(?:woff2?|ttf|otf);base64,[A-Za-z0-9+/=]+$/.test(f.data)&&f.data.length<3e6)d.font.data=f.data;
  d.font.size=bounded(f.size,.875,1.5,d.font.size);d.font.line=bounded(f.line,1.4,2.2,d.font.line);d.font.weight=bounded(f.weight,400,900,d.font.weight);
  d.font.applied=f.applied===true;
 }
 return d;
}
export function customTokens(state,custom,family,preferences={}){
 const t={};
 if(state.palette==='custom'&&custom.palette.light&&custom.palette.dark){
  for(const [role] of roles)t['--color-'+role]='light-dark('+asOKLCH(custom.palette.light[role])+', '+asOKLCH(custom.palette.dark[role])+')';
  t['--color-panel']='var(--color-surface)';
  t['--color-field']='var(--color-surface)';
  t['--color-selection']='color-mix(in oklab, var(--color-surface), var(--color-accent) 18%)';
  if(preferences.contrast)t['--color-border-strong']='light-dark(oklch(0% 0 0), oklch(100% 0 0))';
  if(preferences.forced)t['--color-border-strong']='CanvasText';
 }
 if(state.density==='custom')t['--space']=custom.density+'rem';
 if(state.shape==='custom')t['--radius']=custom.shape+'rem';
 if(state.border==='custom'){
  t['--border-width']=custom.border.width+'px';
  const strong=preferences.contrast||preferences.forced;
  t['--border-intensity']=(strong?100:custom.border.intensity)+'%';
  t['--border-subtle-intensity']=(strong?100:+(custom.border.intensity*12/28).toFixed(2))+'%';
  t['--color-border']='color-mix(in srgb, var(--color-border-strong) var(--border-intensity), transparent)';
  t['--color-border-subtle']='color-mix(in srgb, var(--color-border-strong) var(--border-subtle-intensity), transparent)';
 }
 if(state.typography==='custom'){
  t['--font-family']=family||('system-ui, '+custom.font.fallback);
  t['--font-size']=custom.font.size+'rem';
  t['--line-height']=String(custom.font.line);
  t['--heading-weight']=String(custom.font.weight);
 }
 return t;
}
// Only explicitly requested font registrations are loaded. The returned CSS is
// used solely for file export, not inserted into a document's head.
const safeFamily=v=>v.trim().replace(/[^\p{L}\p{N} _.-]/gu,'').slice(0,100);
const quoteCSS=v=>JSON.stringify(String(v)).replaceAll('<','\\3c ');
function httpsURL(v){const u=new URL(v);if(u.protocol!=='https:'||u.username||u.password)throw Error('Use an HTTPS URL without embedded credentials.');return u.href}

export function createFontLoader(doc=document){
 let faces=[],serial=0;
 function clear(){serial++;for(const face of faces)doc.fonts.delete(face);faces=[]}
 async function load(f){
 clear();const ticket=serial;
 let result;
 try{
  let family=safeFamily(f.family),css='';
  if(f.source==='system'){
   family=family||'system-ui';
   result={family:(family==='system-ui'?family:quoteCSS(family))+', '+f.fallback};
   result.message='System font requested. The installed font or fallback will be used.';
  }else if(['google','stylesheet'].includes(f.source)){
   if(!family)throw Error('Enter the font family name.');
   const sheet=f.source==='google'?'https://fonts.googleapis.com/css2?'+new URLSearchParams({family,display:'swap'}):httpsURL(f.url);
   const response=await fetch(sheet,{mode:'cors',credentials:'omit',referrerPolicy:'no-referrer'});
   if(!response.ok)throw Error('Font stylesheet could not load.');
   const content=await response.text();
   if(content.length>500000)throw Error('Font stylesheet is too large.');
   if(ticket!==serial)return null;
   // Parse only font descriptors; never apply arbitrary remote CSS or imports.
   const blocks=content.match(/@font-face\s*\{[^{}]*\}/gi)||[];
   const parsed=new CSSStyleSheet();parsed.replaceSync(blocks.join('\n'));
   const registrations=[];
   for(const rule of parsed.cssRules){
    if(rule.type!==CSSRule.FONT_FACE_RULE)continue;
    const d=rule.style;
    if(d.getPropertyValue('font-family').trim().replace(/^["']|["']$/g,'')!==family)continue;
    const src=d.getPropertyValue('src').replace(/url\(\s*(?:"([^"]*)"|'([^']*)'|([^)]*))\s*\)/gi,(_,a,b,c)=>'url('+quoteCSS(httpsURL(new URL((a??b??c).trim(),response.url||sheet).href))+')');
    if(!src)continue;
    const options={display:'swap'};
    for(const [name,key] of [['font-style','style'],['font-weight','weight'],['font-stretch','stretch'],['unicode-range','unicodeRange']]){const value=d.getPropertyValue(name);if(value)options[key]=value}
    const face=new FontFace(family,src,options);
    const declarations=[['font-family',quoteCSS(family)],['src',src],['font-display','swap'],...['font-style','font-weight','font-stretch','unicode-range'].map(k=>[k,d.getPropertyValue(k)]).filter(x=>x[1])];
    registrations.push({face,css:'@font-face { '+declarations.map(([k,v])=>k+': '+v+';').join(' ')+' }'});
   }
   if(!registrations.length)throw Error('No matching font-face was found. Check the family name and CORS support.');
   for(const {face} of registrations){doc.fonts.add(face);faces.push(face)}
   const matches=await doc.fonts.load('16px '+quoteCSS(family));
   if(ticket!==serial)return null;
   if(!matches.length)throw Error('The requested font could not load.');
   css=registrations.map(x=>x.css).join('\n');
   result={family:quoteCSS(family)+', '+f.fallback,css};result.message=family+' loaded.';
  }else{
   const source=f.source==='upload'?f.data:httpsURL(f.url);if(!source)throw Error('Choose a font file first.');
   if(f.source==='upload'&&!/^data:font\/(?:woff2?|ttf|otf);base64,[A-Za-z0-9+/=]+$/.test(source))throw Error('Invalid font file.');
   family='UIBMS Custom Font';
   const face=new FontFace(family,'url('+quoteCSS(source)+')');await face.load();
   if(ticket!==serial)return null;
   doc.fonts.add(face);faces.push(face);
   css='@font-face { font-family: '+quoteCSS(family)+'; src: url('+quoteCSS(source)+'); font-display: swap; }';
   result={family:quoteCSS(family)+', '+f.fallback,css};result.message=(f.source==='upload'?f.fileName:'Online font')+' loaded.';
  }
  return ticket===serial?result:null;
 }catch(e){if(ticket!==serial)return null;clear();throw e}
}

 return {load,clear};
}
