'use strict';
const siteData=JSON.parse(document.getElementById('customizer-data').textContent);
const DEFAULTS=Object.fromEntries(siteData.profiles.map(p=>[p.key,p.default]));
const appearanceKey='uibmscss:appearance:v1';
const profiles={
 theme:[['auto','Auto','Follow system'],['light','Light','Pure white'],['dark','Dark','Near-black']],
 palette:[['default','Default','Solar Yellow','oklch(83.771849% .17119772 88.66836)','oklch(83.771849% .17119772 88.66836)',false,false],['ocean','Ocean','Electric Azure','oklch(73% .14 235)','oklch(45% .095 235)',false,true],['forest','Forest','Vibrant Emerald','oklch(74% .19 150)','oklch(45% .12 150)',false,true],['gold','Gold','Radiant Amber','oklch(77% .165 68)','oklch(77% .165 68)',false,false],['bordeaux','Bordeaux','Ruby Crimson','oklch(48% .19 12)','oklch(44% .17 12)',true,true],['royal','Royal','Imperial Violet','oklch(48% .23 295)','oklch(44% .21 295)',true,true],['slate','Slate','Titanium Blue','oklch(47% .085 253)','oklch(43% .075 253)',true,true],['terracotta','Terracotta','Volcanic Coral','oklch(73% .165 36)','oklch(47% .135 36)',false,true]],
 density:[['compact','Compact','0.75rem','3px'],['default','Default','1rem','5px'],['spacious','Spacious','1.5rem','8px'],['auto','Auto','Device-aware','5px']],
 shape:[['sharp','Sharp','0','0px'],['soft','Soft','0.25rem','4px'],['default','Default','0.5rem','8px'],['rounded','Rounded','0.75rem','12px'],['organic','Organic','1rem','16px']],
 border:[['subtle','Subtle','Quiet','28%'],['default','Default','Balanced','50%'],['strong','Strong','Defined','100%']],
 shadow:[['none','None','Flat',0],['subtle','Subtle','0.5×',.5],['default','Default','1×',1],['strong','Strong','1.75×',1.75]],
 typography:[['default','Default','System UI'],['editorial','Editorial','Serif'],['technical','Technical','Monospace'],['expressive','Expressive','Bold headings']],
 effects:[['none','None','0ms','0px'],['minimal','Minimal','100ms','0px'],['default','Default','180ms','-3px'],['fluid','Fluid','280ms','-5px'],['dynamic','Dynamic','220ms','-9px']],
 material:[['default','Default','Native surfaces'],['liquid-silicone','Liquid Silicone','Experimental']]
};
// Five existing documentation-only concepts. Their main/secondary roles are
// exchanged between schemes in the same manner as the documentation generator.
const experimental=[['cobalt-archive','Cobalt Archive','Ultramarine / Ivory / Tangerine','oklch(43% .19 265)','oklch(94% .025 89)',true,false],['glacier-ember','Glacier Ember','Glacial Blue / Oxblood / Electric Lemon','oklch(33% .092 18)','oklch(91% .045 210)',true,false],['peach-reactor','Peach Reactor','Apricot / Violet Ink / Neon Emerald','oklch(30% .09 291)','oklch(85% .08 54)',true,false],['midnight-marigold','Midnight Marigold','Black Orchid / Powder Blue / Marigold','oklch(24% .07 335)','oklch(80% .07 240)',true,false],['graphite-punch','Graphite Punch','Warm Graphite / Bubblegum / Electric Mint','oklch(24% .018 55)','oklch(76% .13 350)',true,false]];
const names={theme:'Theme',palette:'Palette',density:'Density',shape:'Shape',border:'Border intensity',shadow:'Shadow',typography:'Typography',effects:'Effects',material:'Material'};
const customKeys=['palette','density','shape','border','typography'];
for(const key of customKeys){profiles[key].push(key==='palette'?['custom','Custom','Create your own','oklch(83.77% .1712 88.67)','oklch(83.77% .1712 88.67)',false,false]:['custom','Custom','Define your own',key==='density'?'5px':key==='shape'?'8px':key==='border'?'65%':undefined]);}
const allPalettes=[...profiles.palette,...experimental];
const roles=[['accent','Accent'],['on-accent','Button text'],['accent-ink','Accent ink'],['link','Links'],['background','Page'],['surface','Surface'],['surface-subtle','Subtle surface'],['text','Text'],['text-muted','Muted text'],['border-strong','Border'],['focus','Focus'],['success','Success'],['warning','Warning'],['danger','Error'],['info','Info']];
const freshCustom=()=>({palette:{name:'My palette',base:'default',initialized:false,light:null,dark:null},density:.75,shape:.25,border:{width:1,intensity:28},font:{source:'system',family:'',url:'',fallback:'sans-serif',data:'',fileName:'',format:'',size:1,line:1.6,weight:650}});
let custom=freshCustom(), editScheme='light', selectedRole='accent', activeFont=null, fontFaces=[], fontLoadTicket=0;

const valid=(key,value)=>key==='palette'?(value==='natural'||allPalettes.some(x=>x[0]===value)):profiles[key]?.some(x=>x[0]===value);
const storageKey='uibmscss:customizer:v1';let state={...DEFAULTS};let saved=false;
const siteSettings=()=>Object.fromEntries(siteData.profiles.map(p=>[p.key,p.values.includes(document.documentElement.dataset[p.key])?document.documentElement.dataset[p.key]:p.default]));
try{
 const current=siteSettings();
 state={...current,palette:current.palette==='natural'?'default':current.palette};
 const old=JSON.parse(localStorage.getItem(storageKey)||'null');
 if(old?.profiles&&old?.site&&old?.custom){
  for(const k of Object.keys(DEFAULTS))if(valid(k,old.profiles[k])&&old.site[k]===current[k])state[k]=old.profiles[k]==='natural'?'default':old.profiles[k];
  const d=freshCustom(),c=old.custom;
  const bounded=(x,min,max,fallback)=>typeof x==='number'&&Number.isFinite(x)?Math.max(min,Math.min(max,x)):fallback;
  const validColor=x=>Array.isArray(x)&&x.length===3&&x.every(Number.isFinite)&&x[0]>=0&&x[0]<=100&&x[1]>=0&&x[1]<=.4&&x[2]>=0&&x[2]<=360;
  const validScheme=x=>x&&roles.every(([k])=>validColor(x[k]));
  if(c.palette){
   d.palette.name=String(c.palette.name||'My palette').slice(0,80);
   d.palette.base=valid('palette',c.palette.base)&&c.palette.base!=='custom'?c.palette.base:'default';
   if(validScheme(c.palette.light)&&validScheme(c.palette.dark)){d.palette.light=c.palette.light;d.palette.dark=c.palette.dark;d.palette.initialized=true}
  }
  d.density=bounded(c.density,.25,2,d.density);d.shape=bounded(c.shape,0,2,d.shape);
  d.border.width=bounded(c.border?.width,1,4,d.border.width);d.border.intensity=bounded(c.border?.intensity,5,100,d.border.intensity);
  if(c.font){
   const f=c.font;
   for(const k of ['family','url','fileName','format'])if(typeof f[k]==='string')d.font[k]=f[k].slice(0,2048);
   if(['system','google','stylesheet','url','upload'].includes(f.source))d.font.source=f.source;
   if(['sans-serif','serif','monospace','system-ui'].includes(f.fallback))d.font.fallback=f.fallback;
   if(typeof f.data==='string'&&/^data:font\/(?:woff2?|ttf|otf);base64,[A-Za-z0-9+/=]+$/.test(f.data)&&f.data.length<5e6)d.font.data=f.data;
   d.font.size=bounded(f.size,.875,1.5,d.font.size);d.font.line=bounded(f.line,1.4,2.2,d.font.line);d.font.weight=bounded(f.weight,400,900,d.font.weight);
  }
  custom=d;saved=true;
 }
}catch{}
const $=id=>document.getElementById(id);
const ink=white=>white?'oklch(100% 0 0)':'oklch(20.462653% 0 0)';
const art=(key,x)=>{const [id,label,description,v]=x;if(id==='custom'&&key!=='palette')return '<span class="custom-art" aria-hidden="true">+</span>';switch(key){case 'theme':{const glyph=id==='light'?'<circle cx="12" cy="12" r="4"/><path d="M12 2v3m0 14v3M2 12h3m14 0h3M5 5l2 2m10 10 2 2M5 19l2-2M17 7l2-2"/>':id==='dark'?'<path d="M20 15.4A9 9 0 0 1 8.6 4a9 9 0 1 0 11.4 11.4Z"/>':'<rect x="3" y="4" width="18" height="13" rx="2"/><path d="M12 17v4m-5 0h10"/>';return `<span class="theme-art"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true">${glyph}</svg><span class="scheme-sample ${id}"><i></i><i></i></span></span>`}case 'palette':return `<span class="swatch" style="--sample-light:${x[3]};--sample-dark:${x[4]};--sample-light-ink:${ink(x[5])};--sample-dark-ink:${ink(x[6])}"><i aria-hidden="true">L</i><i aria-hidden="true">D</i></span>`;case 'density':return `<span class="density-art" style="--sample-gap:${v}"><i></i><i></i><i></i></span>`;case 'shape':return `<span class="shape-art" style="--sample-radius:${v}"><i></i></span>`;case 'border':return `<span class="border-art" style="--sample-strength:${v}"><i></i></span>`;case 'shadow':return `<span class="shadow-art" style="--sample-shadow:${v}"><i></i></span>`;case 'typography':return `<span class="type-art ${id}" aria-hidden="true">Aa</span>`;case 'effects':return `<span class="effect-art" style="--sample-lift:${v}"><i></i><i></i><i></i></span>`;case 'material':return `<span class="material-art ${id==='liquid-silicone'?'silicone':''}"><i></i></span>`;default:return ''}};
function makeChoices(key,items,container){container.dataset.profile=key;container.innerHTML=items.map(x=>`<label class="choice" title="${x[2]}"><input type="radio" name="${key}" value="${x[0]}" aria-label="${x[1]}, ${x[2]}">${art(key,x)}<span class="choice-title"><span>${x[1]}</span><span class="radio-dot" aria-hidden="true"></span></span>${key==='palette'?'':`<span class="choice-description">${x[2]}</span>`}</label>`).join('')}
for(const [k,items] of Object.entries(profiles))makeChoices(k,items,$(k+'-options'));
makeChoices('palette',experimental,$('experimental-options'));
// Preserve the two accent variants of each existing experimental palette.
// Experimental palettes use the documentation's real generated stylesheet.
const quickKeys=['theme','palette','density','shape','border','shadow','typography','effects','material'];
$('quick-fields').style.display='grid';$('quick-fields').style.gap='8px';
for(const k of quickKeys){const label=document.createElement('label');label.textContent=names[k];const select=document.createElement('select');select.name=k;select.dataset.quick=k;for(const x of (k==='palette'?allPalettes:profiles[k])){const o=document.createElement('option');o.value=x[0];o.textContent=x[1];select.append(o)}label.append(select);$('quick-fields').append(label);select.addEventListener('change',()=>set(k,select.value))}
function labelFor(key){if(key==='palette'&&state.palette==='custom')return custom.palette.name;return (key==='palette'?allPalettes:profiles[key]).find(x=>x[0]===state[key])?.[1]||state[key]}
// Author colors in OKLCH; retain the exact approved maintained palette values.
const exportBaseColors=siteData.baseColors;
const exportPaletteColors=siteData.palettes;
const fontDefaults={
 '--font-family':'system-ui, sans-serif','--font-family-mono':'ui-monospace, SFMono-Regular, Consolas, "Liberation Mono", monospace',
 '--font-size':'1rem','--line-height':'1.6','--heading-line-height':'1.2','--reading-width':'65ch','--heading-weight':'650','--heading-scale':'1'
};
const exportTypography={default:{},editorial:{'--font-family':'Georgia, "Times New Roman", serif','--font-size':'1.125rem','--line-height':'1.75','--heading-line-height':'1.25','--heading-weight':'600'},technical:{'--font-family':'var(--font-family-mono)','--line-height':'1.55','--reading-width':'72ch'},expressive:{'--heading-line-height':'1.15','--heading-weight':'750','--heading-scale':'1.125'}};
const exportEffects={none:['0ms','none','none','auto'],minimal:['100ms','none','0 0.03125rem','smooth'],default:['180ms','0 -0.0625rem','0 0.0625rem','smooth'],fluid:['280ms','0 -0.125rem','0 0.09375rem','smooth'],dynamic:['220ms','0 -0.25rem','0 0.125rem','smooth']};
const cssBlock=(selector,values,indent='')=>indent+selector+' {\n'+Object.entries(values).map(([k,v])=>indent+'    '+k+': '+v+';').join('\n')+'\n'+indent+'}';
const cssMedia=(query,values)=>'@media '+query+' {\n'+cssBlock(':root',values,'    ')+'\n}';
function configuration(){
 const selected=state.palette==='natural'?'default':state.palette;
 const colors={...exportBaseColors,...(exportPaletteColors[selected]||{})};
 const experimentalPreset=experimental.find(x=>x[0]===selected);

 const density={compact:'.75rem',default:'1rem',auto:'1rem',spacious:'1.5rem'};
 const shapes={sharp:'0px',soft:'.25rem',default:'.5rem',rounded:'.75rem',organic:'1rem'};
 const borders={subtle:['28%','12%'],default:['50%','22%'],strong:['100%','100%']};
 const [intensity,subtle]=borders[state.border]||borders.subtle;
 const [duration,lift,press,scroll]=exportEffects[state.effects]||exportEffects.minimal;
 const tokens={
  'color-scheme':state.theme==='auto'?'light dark':state.theme,
  ...colors,
  '--color-panel':'var(--color-surface)','--color-field':'var(--color-surface)',
  '--color-selection':'color-mix(in oklab, var(--color-surface), var(--color-accent) 18%)',
  '--space':density[state.density]||density.compact,'--radius':shapes[state.shape]||shapes.soft,'--border-width':'1px',
  '--border-intensity':intensity,'--border-subtle-intensity':subtle,
  '--color-border':'color-mix(in srgb, var(--color-border-strong) var(--border-intensity), transparent)',
  '--color-border-subtle':'color-mix(in srgb, var(--color-border-strong) var(--border-subtle-intensity), transparent)',
  '--_uibms-shadow-scale':String(profiles.shadow.find(x=>x[0]===state.shadow)?.[3]??0),
  '--shadow':'0 calc(0.2rem * var(--_uibms-shadow-scale)) calc(0.9rem * var(--_uibms-shadow-scale)) light-dark(oklch(0% 0 0 / calc(0.08 * var(--_uibms-shadow-scale))), oklch(0% 0 0 / min(0.55, calc(0.35 * var(--_uibms-shadow-scale)))))',
  ...fontDefaults,...(exportTypography[state.typography]||{}),
  '--signature-time':duration,'--explicit-time':duration,'--signature-lift':lift,'--signature-press':press,'--signature-scroll':scroll,'scroll-behavior':'var(--signature-scroll)',
  ...tokenOverrides()
 };
 // A user-selected profile is the global default; local framework contexts may still override it.
 const meta=Object.entries(state).map(([k,v])=>`${k}=${v}`).join(', ');
 const intro=['/* UIBMS CSS | User appearance configuration',' * uibms-custom.css',' * Load after the UIBMS CSS framework (global distribution).',' * '+meta, state.palette==='custom'?' * Custom palette: '+String(custom.palette.name).replaceAll('*/','* /').replace(/[\r\n]/g,' ') : '', experimentalPreset?' * Experimental documentation palette; not a maintained core preset.':'',state.material==='liquid-silicone'?' * Liquid Silicone: use the existing optional Material Engine and data-material="liquid-silicone".':'',' */'].filter(Boolean).join('\n');
 const parts=[intro];
 if(state.typography==='custom'&&activeFont?.css)parts.push(activeFont.css);
 parts.push(cssBlock(':root',tokens));
 if(state.density==='auto')parts.push(cssMedia('(pointer: coarse)',{'--space':'1.5rem'}));
 parts.push(cssMedia('(prefers-contrast: more)',{'--color-border-strong':state.palette==='custom'?'light-dark(oklch(0% 0 0), oklch(100% 0 0))':'light-dark(oklch(39.792681% 0 0), oklch(80.465802% 0 0))','--border-intensity':'100%','--border-subtle-intensity':'100%'}));
 parts.push(cssMedia('(forced-colors: active)',{'--color-border-strong':'CanvasText','--border-intensity':'100%','--border-subtle-intensity':'100%'}));
 parts.push(cssMedia('(prefers-reduced-motion: reduce)',{'--signature-time':'0ms','--explicit-time':'0ms','--signature-lift':'none','--signature-press':'none','--signature-scroll':'auto','scroll-behavior':'auto'}));
 return parts.join('\n\n')+'\n';
}
function refreshExport(){const css=configuration();const bytes=new Blob([css]).size;$('code-output').textContent=css.replace(/(data:font\/[^;]+;base64,)[A-Za-z0-9+/=]+/g,'$1[embedded font data omitted from preview]');$('css-size').textContent=(bytes<1024?bytes+' B':(bytes/1024).toFixed(1)+' KB')+' · Native CSS / OKLCH';$('material-export-note').hidden=state.material!=='liquid-silicone'}
function downloadCSS(){const css=configuration();const blob=new Blob([css],{type:'text/css;charset=utf-8'});const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download='uibms-custom.css';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),2000);$('copy-status').textContent='uibms-custom.css generated and download started.';$('save-status').textContent='CSS generated · uibms-custom.css'}
const presetFor=(k,v)=>v==='custom'?(k==='palette'?custom.palette.base:DEFAULTS[k]):v;
function apply(){
 const preview=$('preview');ensurePalette();
 for(const [k,v] of Object.entries(state)){
  preview.dataset[k]=presetFor(k,v);
  document.querySelectorAll('input[type=radio][name="'+k+'"]').forEach(i=>i.checked=i.value===v);
  const select=document.querySelector('[data-quick="'+k+'"]');if(select)select.value=v;
 }
 const root=document.documentElement;
 root.dataset.theme=state.theme;root.dataset.palette=presetFor('palette',state.palette);
 for(const k of ['density','shape','border','shadow','typography','effects','material'])root.dataset[k]=DEFAULTS[k];
 for(const k of customKeys)$('custom-'+k).hidden=state[k]!=='custom';
 applyOverrides();syncCustom();refreshExport();
 $('preview-profile').textContent=['theme','palette','density','shape'].map(labelFor).join(' · ');
 if(experimental.some(x=>x[0]===state.palette))document.querySelector('.experiments').open=true;
}
function set(k,v){if(!valid(k,v))return;if(v==='custom'&&k==='palette'&&state.palette!=='custom'&&!custom.palette.initialized){custom.palette.base=profiles.palette.some(x=>x[0]===state.palette&&x[0]!=='custom')?state.palette:'default';custom.palette.light=null;custom.palette.dark=null;custom.palette.initialized=true}state[k]=v;apply();$('save-status').textContent='Unsaved preferences · preview updated';$('copy-status').textContent=''}
for(const el of document.querySelectorAll('.choice input'))el.addEventListener('change',()=>{if(el.checked)set(el.name,el.value)});
function reset(){state={...DEFAULTS};custom=freshCustom();clearFont();apply();$('save-status').textContent='Defaults restored · save to keep';$('copy-status').textContent=''}
$('reset').addEventListener('click',reset);$('quick-reset').addEventListener('click',reset);$('full-options-link').addEventListener('click',()=>{$('quick').open=false});
$('save').addEventListener('click',()=>{
 const site=Object.fromEntries(Object.entries(state).map(([k,v])=>[k,presetFor(k,v)]));
 try{
  localStorage.setItem(appearanceKey,JSON.stringify(site));
  localStorage.setItem(storageKey,JSON.stringify({profiles:state,custom,site}));
  $('save-status').textContent='Preferences saved · custom tokens remain in your stylesheet';
 }catch{$('save-status').textContent='Could not save all preferences; download your CSS to keep this configuration.'}
});
for(const b of document.querySelectorAll('[data-device]'))b.addEventListener('click',()=>{const mobile=b.dataset.device==='mobile';$('preview-window').classList.toggle('mobile',mobile);$('preview-width').textContent=mobile?'Mobile · 375px':'Desktop';document.querySelectorAll('[data-device]').forEach(x=>x.setAttribute('aria-pressed',String(x===b)))});
$('download-css').addEventListener('click',downloadCSS);$('download-css-panel').addEventListener('click',downloadCSS);
$('copy-code').addEventListener('click',async()=>{const css=configuration();try{await navigator.clipboard.writeText(css);$('copy-status').textContent='CSS copied.'}catch{const t=document.createElement('textarea');t.value=css;document.body.append(t);t.select();const ok=document.execCommand('copy');t.remove();$('copy-status').textContent=ok?'CSS copied.':'Copy unavailable; use Download CSS for the complete stylesheet.';}});
$('sample-form').addEventListener('submit',e=>{e.preventDefault();$('preview-message').textContent='Example settings saved'});$('sample-form').addEventListener('reset',()=>{$('preview-message').textContent='Example settings reset'});$('new-project').addEventListener('click',()=>{$('preview-message').textContent='New project action triggered';$('settings-sample').scrollIntoView({block:'nearest'})});$('more-action').addEventListener('click',()=>{const d=$('preview').querySelector('details');d.open=!d.open});

const clamp=(x,min,max)=>Math.max(min,Math.min(max,x));
function rgbToOklch(rgb){const lin=rgb.map(v=>{v/=255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4});const [r,g,b]=lin;const l=Math.cbrt(.4122214708*r+.5363325363*g+.0514459929*b),m=Math.cbrt(.2119034982*r+.6806995451*g+.1073969566*b),q=Math.cbrt(.0883024619*r+.2817188376*g+.6299787005*b);const L=.2104542553*l+.793617785*m-.0040720468*q,a=1.9779984951*l-2.428592205*m+.4505937099*q,z=.0259040371*l+.7827717662*m-.808675766*q;const c=Math.hypot(a,z),h=c<.00001?0:(Math.atan2(z,a)*180/Math.PI+360)%360;return [+(L*100).toFixed(4),+c.toFixed(5),+h.toFixed(3)]}
const asOKLCH=([l,c,h])=>`oklch(${l}% ${c} ${h})`;
const colorCanvas=document.createElement('canvas');colorCanvas.width=colorCanvas.height=1;const ctx=colorCanvas.getContext('2d',{willReadFrequently:true});
function pixel(value){ctx.clearRect(0,0,1,1);ctx.fillStyle='#ff00ff';ctx.fillStyle=value;ctx.fillRect(0,0,1,1);return [...ctx.getImageData(0,0,1,1).data].slice(0,3)}
const toHex=v=>'#'+pixel(v).map(x=>x.toString(16).padStart(2,'0')).join('');
function parseColor(value){const match=/^oklch\(\s*([\d.]+)(%?)\s+([\d.]+)\s+([\d.]+|none)/.exec(value);return match?[+(Number(match[1])*(match[2]?1:100)).toFixed(5),+match[3],match[4]==='none'?0:+match[4]]:rgbToOklch(pixel(value))}
const lum=v=>pixel(v).map(x=>{x/=255;return x<=.04045?x/12.92:((x+.055)/1.055)**2.4}).reduce((a,b,i)=>a+b*[.2126,.7152,.0722][i],0);
const ratio=(a,b)=>(Math.max(lum(a),lum(b))+.05)/(Math.min(lum(a),lum(b))+.05);
function capturePalette(base,scheme){const node=document.createElement('div');node.dataset.palette=base;node.dataset.theme=scheme;node.style.cssText='position:fixed;left:-10000px;top:0;visibility:hidden;';const probe=document.createElement('span');node.append(probe);document.body.append(node);const result={};for(const [role] of roles){probe.style.color=`var(--color-${role})`;result[role]=parseColor(getComputedStyle(probe).color)}node.remove();return result}
function ensurePalette(){if(!custom.palette.light||!custom.palette.dark){custom.palette.light=capturePalette(custom.palette.base,'light');custom.palette.dark=capturePalette(custom.palette.base,'dark')}}
const baseSelect=$('palette-base');for(const p of profiles.palette.filter(x=>x[0]!=='custom')){const o=new Option(p[1],p[0]);baseSelect.add(o)}
for(const [key,label] of roles){const o=new Option(label,key);$('role-select').add(o);const button=document.createElement('button');button.type='button';button.className='role-chip';button.dataset.role=key;button.innerHTML='<i aria-hidden="true"></i><span></span>';button.querySelector('span').textContent=label;button.addEventListener('click',()=>{selectedRole=key;syncPalette()});$('color-roles').append(button)}
function syncPalette(){const p=custom.palette,colors=p[editScheme];$('palette-name').value=p.name;$('palette-base').value=p.base;$('palette-rebase').textContent='Copy preset colors';$('role-select').value=selectedRole;for(const b of document.querySelectorAll('[data-edit-scheme]'))b.setAttribute('aria-pressed',String(b.dataset.editScheme===editScheme));for(const b of document.querySelectorAll('[data-role]')){b.setAttribute('aria-pressed',String(b.dataset.role===selectedRole));b.querySelector('i').style.backgroundColor=asOKLCH(colors[b.dataset.role])}const v=colors[selectedRole];$('ok-l').value=v[0];$('ok-c').value=v[1];$('ok-h').value=v[2];$('color-picker').value=toHex(asOKLCH(v));$('ok-value').textContent=asOKLCH(v)+' · '+toHex(asOKLCH(v)).toUpperCase()+' (sRGB preview)';const a=ratio(asOKLCH(colors.accent),asOKLCH(colors['on-accent']));$('accent-contrast').textContent=a.toFixed(2)+':1 · '+(a>=7?'AAA':a>=4.5?'AA':'Below AA');$('text-contrast').textContent=ratio(asOKLCH(colors.link),asOKLCH(colors.background)).toFixed(2)+':1 / '+ratio(asOKLCH(colors.text),asOKLCH(colors.background)).toFixed(2)+':1';const chip=document.querySelector('#palette-options input[value=custom]').closest('label').querySelector('.swatch');for(const scheme of ['light','dark']){chip.style.setProperty('--sample-'+scheme,asOKLCH(p[scheme].accent));chip.style.setProperty('--sample-'+scheme+'-ink',asOKLCH(p[scheme]['on-accent']))}}
function markCustom(){apply();$('save-status').textContent='Unsaved preferences · preview updated';$('copy-status').textContent=''}
$('palette-name').addEventListener('change',()=>{custom.palette.name=$('palette-name').value.trim()||'My palette';markCustom()});$('palette-base').addEventListener('change',()=>{$('palette-rebase').textContent='Copy '+$('palette-base').selectedOptions[0].textContent+' colors'});$('palette-rebase').addEventListener('click',()=>{custom.palette.base=$('palette-base').value;custom.palette.initialized=true;custom.palette.light=capturePalette(custom.palette.base,'light');custom.palette.dark=capturePalette(custom.palette.base,'dark');markCustom()});for(const b of document.querySelectorAll('[data-edit-scheme]'))b.addEventListener('click',()=>{editScheme=b.dataset.editScheme;syncPalette()});$('preview-edit-scheme').addEventListener('click',()=>set('theme',editScheme));$('role-select').addEventListener('change',()=>{selectedRole=$('role-select').value;syncPalette()});
for(const [id,index,min,max] of [['ok-l',0,0,100],['ok-c',1,0,.4],['ok-h',2,0,360]])$(id).addEventListener('change',()=>{const v=$(id).valueAsNumber;if(Number.isFinite(v)){custom.palette[editScheme][selectedRole][index]=clamp(v,min,max);markCustom()}});$('color-picker').addEventListener('input',()=>{const h=$('color-picker').value;custom.palette[editScheme][selectedRole]=rgbToOklch([1,3,5].map(i=>parseInt(h.slice(i,i+2),16)));markCustom()});$('auto-ink').addEventListener('click',()=>{const p=custom.palette[editScheme];p['on-accent']=ratio(asOKLCH(p.accent),'#000')>=ratio(asOKLCH(p.accent),'#fff')?[0,0,0]:[100,0,0];markCustom()});
function bindRange(id,get,set,min,max){for(const suffix of ['range','value']){const el=$(id+'-'+suffix);el.addEventListener(suffix==='range'?'input':'change',()=>{const v=el.valueAsNumber;if(Number.isFinite(v)){set(clamp(v,min,max));markCustom()}})}}
bindRange('density',()=>custom.density,v=>custom.density=v,.25,2);bindRange('shape',()=>custom.shape,v=>custom.shape=v,0,2);bindRange('border-width',()=>custom.border.width,v=>custom.border.width=v,1,4);bindRange('border',()=>custom.border.intensity,v=>custom.border.intensity=v,5,100);
function fontFamily(){return activeFont?.family||('system-ui, '+custom.font.fallback)}
function clearFont(){fontLoadTicket++;for(const face of fontFaces)document.fonts.delete(face);fontFaces=[];activeFont=null}
const safeFamily=v=>v.trim().replace(/[^\p{L}\p{N} _.-]/gu,'').slice(0,100);
const quoteCSS=v=>JSON.stringify(String(v)).replaceAll('<','\\3c ');
function httpsURL(v){const u=new URL(v);if(u.protocol!=='https:'||u.username||u.password)throw Error('Use an HTTPS URL without embedded credentials.');return u.href}
function fontUI(){const f=custom.font;$('font-source').value=f.source;$('font-family').value=f.family;$('font-url').value=f.url;$('font-fallback').value=f.fallback;$('font-url-row').hidden=!['url','stylesheet'].includes(f.source);$('font-upload-row').hidden=f.source!=='upload';$('font-family-row').hidden=['url','upload'].includes(f.source);$('font-specimen').style.fontFamily=fontFamily();$('font-size').value=f.size;$('font-line').value=f.line;$('font-weight').value=f.weight;}
for(const [id,key] of [['font-source','source'],['font-family','family'],['font-url','url'],['font-fallback','fallback']])$(id).addEventListener('change',()=>{custom.font[key]=$(id).value;if(key==='source'){fontUI();$('font-status').textContent='Choose a source, then apply the font.'}if(key==='fallback'&&activeFont){activeFont.family=activeFont.family.replace(/,\s*(sans-serif|serif|monospace)$/,', '+custom.font.fallback);markCustom()}});
for(const [id,key,min,max] of [['font-size','size',.875,1.5],['font-line','line',1.4,2.2],['font-weight','weight',400,900]])$(id).addEventListener('change',()=>{const v=$(id).valueAsNumber;if(Number.isFinite(v)){custom.font[key]=clamp(v,min,max);markCustom()}});
$('font-upload').addEventListener('change',async()=>{const file=$('font-upload').files?.[0];if(!file)return;const ext=file.name.split('.').pop().toLowerCase();if(!['woff2','woff','ttf','otf'].includes(ext)||file.size>2*1024*1024){$('font-status').textContent='Choose a supported font file up to 2 MB.';$('font-upload').value='';return}try{const raw=new Uint8Array(await file.arrayBuffer());let str='';for(let i=0;i<raw.length;i+=8192)str+=String.fromCharCode(...raw.subarray(i,i+8192));const type={woff2:'font/woff2',woff:'font/woff',ttf:'font/ttf',otf:'font/otf'}[ext];custom.font.data=`data:${type};base64,${btoa(str)}`;custom.font.fileName=file.name;custom.font.format={woff2:'woff2',woff:'woff',ttf:'truetype',otf:'opentype'}[ext];$('font-status').textContent=file.name+' selected. Apply font to preview.'}catch(e){$('font-status').textContent='Could not read the file.'}});
async function loadFont(){
 const f={...custom.font};clearFont();const ticket=fontLoadTicket,status=$('font-status');
 status.textContent='Loading font…';
 try{
  let family=safeFamily(f.family),css='';
  if(f.source==='system'){
   family=family||'system-ui';
   activeFont={family:(family==='system-ui'?family:quoteCSS(family))+', '+f.fallback};
   status.textContent='System font requested. The installed font or fallback will be used.';
  }else if(['google','stylesheet'].includes(f.source)){
   if(!family)throw Error('Enter the font family name.');
   const sheet=f.source==='google'?'https://fonts.googleapis.com/css2?'+new URLSearchParams({family,display:'swap'}):httpsURL(f.url);
   const response=await fetch(sheet,{mode:'cors',credentials:'omit',referrerPolicy:'no-referrer'});
   if(!response.ok)throw Error('Font stylesheet could not load.');
   const content=await response.text();
   if(content.length>500000)throw Error('Font stylesheet is too large.');
   if(ticket!==fontLoadTicket)return;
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
   for(const {face} of registrations){document.fonts.add(face);fontFaces.push(face)}
   const matches=await document.fonts.load('16px '+quoteCSS(family));
   if(ticket!==fontLoadTicket)return;
   if(!matches.length)throw Error('The requested font could not load.');
   css=registrations.map(x=>x.css).join('\n');
   activeFont={family:quoteCSS(family)+', '+f.fallback,css};status.textContent=family+' loaded.';
  }else{
   const source=f.source==='upload'?f.data:httpsURL(f.url);if(!source)throw Error('Choose a font file first.');
   if(f.source==='upload'&&!/^data:font\/(?:woff2?|ttf|otf);base64,[A-Za-z0-9+/=]+$/.test(source))throw Error('Invalid font file.');
   family='UIBMS Custom Font';
   const face=new FontFace(family,'url('+quoteCSS(source)+')');await face.load();
   if(ticket!==fontLoadTicket)return;
   document.fonts.add(face);fontFaces.push(face);
   css='@font-face { font-family: '+quoteCSS(family)+'; src: url('+quoteCSS(source)+'); font-display: swap; }';
   activeFont={family:quoteCSS(family)+', '+f.fallback,css};status.textContent=(f.source==='upload'?f.fileName:'Online font')+' loaded.';
  }
  if(ticket===fontLoadTicket)markCustom();
 }catch(e){if(ticket!==fontLoadTicket)return;clearFont();status.textContent=e.message+' Using the fallback font.';markCustom()}
}
$('font-load').addEventListener('click',loadFont);
function tokenOverrides(){const t={};if(state.palette==='custom'){for(const [role] of roles)t['--color-'+role]=`light-dark(${asOKLCH(custom.palette.light[role])}, ${asOKLCH(custom.palette.dark[role])})`;t['--color-panel']='var(--color-surface)';t['--color-field']='var(--color-surface)';t['--color-selection']='color-mix(in oklab, var(--color-surface), var(--color-accent) 18%)'}if(state.density==='custom')t['--space']=custom.density+'rem';if(state.shape==='custom')t['--radius']=custom.shape+'rem';if(state.border==='custom'){t['--border-width']=custom.border.width+'px';t['--border-intensity']=custom.border.intensity+'%';t['--border-subtle-intensity']=+(custom.border.intensity*12/28).toFixed(2)+'%';t['--color-border']='color-mix(in srgb, var(--color-border-strong) var(--border-intensity), transparent)';t['--color-border-subtle']='color-mix(in srgb, var(--color-border-strong) var(--border-subtle-intensity), transparent)'}if(state.typography==='custom'){t['--font-family']=fontFamily();t['--font-size']=custom.font.size+'rem';t['--line-height']=String(custom.font.line);t['--heading-weight']=String(custom.font.weight)}return t}
let appliedKeys=[];function applyOverrides(){const preview=$('preview');for(const k of appliedKeys)preview.style.removeProperty(k);const t=tokenOverrides();appliedKeys=Object.keys(t);for(const [k,v] of Object.entries(t))preview.style.setProperty(k,v);}
function syncCustom(){syncPalette();for(const [id,v] of [['density',custom.density],['shape',custom.shape],['border-width',custom.border.width],['border',custom.border.intensity]]){for(const suffix of ['range','value'])$(id+'-'+suffix).value=v} $('density-detail').textContent=`Base ${custom.density}rem · ${+(custom.density*16).toFixed(2)}px at a 16px root. Minimum interaction target remains 44px.`;$('shape-detail').textContent=`Base radius ${custom.shape}rem · card radius ${custom.shape*2}rem. Text rails use the owner's radius and actual border width.`;$('border-detail').textContent=`${custom.border.width}px width · ${custom.border.intensity}% decorative intensity · ${+(custom.border.intensity*12/28).toFixed(2)}% subtle intensity.`;fontUI()}

apply();if(saved){$('save-status').textContent='Saved preferences restored';if(state.typography==='custom')loadFont()}
const revision=new URL(import.meta.url).search;
import('./appearance-engines.js'+revision).then(({loadAppearanceEngines})=>loadAppearanceEngines({loadMaterial:()=>import('../engines/material.mjs'+revision),loadForms:()=>import('../engines/forms.mjs'+revision),loadMedia:()=>import('../engines/media-deformation.mjs'+revision),filter:element=>!!element.closest('#preview')})).catch(error=>console.error('Optional material engine unavailable',error));
document.documentElement.dataset.customizerReady='true';

