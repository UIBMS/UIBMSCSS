import {renderBlogDemo} from '../content/blog-demo.mjs';
import {renderNavigationDemo} from '../content/navigation-demos.mjs';
import {renderTableDemo} from '../content/table-demo.mjs';
import {renderAuthDemo} from '../content/auth-demos.mjs';
import {menuIcon} from './menu-icon.mjs';
import manifest from '../../../dist/manifest.json' with { type: 'json' };
import { groups, docPages, guidePages, sourcePages, pages, topLinks, canonicalReference, sectionId, slugify } from '../content/catalog.mjs';
export {slugify};
import { profiles, initialAttributes, esc, jsonScript, href, asset, basePath, appearanceOptions } from './config.mjs';
import { codeBlock } from './code.mjs';
import { framework } from './contract.mjs';
import { renderAdminDemo } from '../content/demos.mjs';
import { customizerPage, renderThemeCustomizer } from '../content/theme-customizer.mjs';
const demoRenderers={'theme-customizer':renderThemeCustomizer,'admin-demo':renderAdminDemo,'auth-demo':(base,page)=>renderAuthDemo(base,page,appearance(base,true)),'table-demo':base=>renderTableDemo(base,appearance(base,true)),'blog-demo':(base,page)=>renderBlogDemo(base,appearance(base,true),page),'navigation-demo':(base,page)=>renderNavigationDemo(base,page,appearance(base,true))};

const frameworkAsset=(base,name)=>asset(base,'framework/'+name)+'?v='+manifest.files[name].sha256;
const revision=encodeURIComponent(process.env.GITHUB_SHA||manifest.files['uibms.full.min.css'].sha256);
const siteAsset=(base,name)=>asset(base,'assets/'+name)+'?v='+revision;
const engineAsset=(base,name)=>asset(base,'engines/'+name)+'?v='+revision;
const summary = {pages:pages.length,docs:docPages.length,classes:framework.classes.length,attributes:profiles.length+framework.effectAttributes.length,stylesheets:framework.stylesheets.length};

const isCurrent=(slug,target)=>target==='docs/introduction'?slug.startsWith('docs/'):slug===target;
const canonicalHref=(base,slug,fragment='')=>{const target=canonicalReference(slug,fragment);return href(base,target.slug)+(target.fragment?'#'+target.fragment:'');};
const link=(base,slug,title,current=false)=>`<a href="${esc(canonicalHref(base,slug))}"${current?' aria-current="page"':''}>${esc(title)}</a>`;
// Rewrite site reference links, not external links, local control targets or
// consumer asset paths. Both project-base variants work.
function rewriteReferenceLinks(html,base){
 const prefix=basePath(base);
 return html.replace(/\bhref="([^"]+)"/g,(match,value)=>{
  if(value.startsWith('{{base}}'))value=prefix+value.slice(8);
  if(!value.startsWith(prefix)||value.startsWith('//'))return match;
  const relative=value.slice(prefix.length),m=relative.match(/^([^?#]*?)(?:#([^?]*))?$/);
  if(!m)return match;
  const slug=m[1].replace(/\/$/,'');
  const next=canonicalReference(slug,m[2]||'');
  if(next.slug===slug&&next.fragment===(m[2]||''))return 'href="'+value+'"';
  return 'href="'+esc(href(base,next.slug)+(next.fragment?'#'+next.fragment:''))+'"';
 });
}
const strip=s=>String(s||'').replace(/<[^>]*>/g,' ').replace(/\s+/g,' ').trim();
const searchIndex=[...pages,customizerPage].map(p=>({slug:p.slug,title:p.title,group:p.group||'Website',description:p.description,terms:''}));
const profileNames=new Set(profiles.map(p=>p.key));
const sectionIndex=pages.flatMap(p=>{
 const group=p.group||'Website';
 const topics=(p.sourceTopics||[]).filter(t=>p.topics).map(t=>({
  slug:p.slug,anchor:t.anchor,title:t.title,group,pageTitle:p.title,description:t.description,
  aliases:[t.anchor,'docs/'+t.anchor,profileNames.has(t.anchor)?'data-'+t.anchor:'', '.'+t.anchor].join(' '),terms:'',topic:true
 }));
 const sections=p.sections.map(s=>({slug:p.slug,anchor:sectionId(s),title:s.title,group,pageTitle:p.title,description:strip(s.body).slice(0,180),aliases:s.topic||'',terms:[strip(s.body),...s.examples.flatMap(e=>[e.label,e.code])].join(' ')}));
 if(p.componentShowcase){
  for(const {source} of p.sections.flatMap(s=>s.topics)){
   const target=canonicalReference(source.slug);
   topics.push({slug:target.slug,anchor:target.fragment,title:source.title,group:'Components',pageTitle:p.title,description:source.description,aliases:source.slug+' .'+source.slug.slice(5),terms:'',topic:true});
  }
  for(const s of p.overview)sections.push({slug:p.slug,anchor:sectionId(s),title:s.title,group,pageTitle:p.title,description:strip(s.body).slice(0,180),terms:strip(s.body)});
 }
 return [...topics,...sections];
});
sectionIndex.push({slug:'customizer',anchor:'',title:'Custom appearance',group:'Appearance',pageTitle:'Theme Customizer',description:'Design custom palettes, density, shapes, borders and fonts. Save preferences or download uibms-custom.css.',aliases:'custom theme custom palette custom density custom shape font typography uibms-custom.css',terms:'',topic:true});
const boot=()=>`(()=>{const profiles=${jsonScript(profiles)};let saved={};try{saved=JSON.parse(localStorage.getItem('uibmscss:appearance:v1')||'{}')||{}}catch{};for(const p of profiles){document.documentElement.setAttribute('data-'+p.key,p.values.includes(saved[p.key])?saved[p.key]:p.default)}})();`;
export function renderHead(page,base){
 const compatibility=page.legacy?`<link rel="canonical" href="${esc(href(base,page.canonicalSlug))}"><meta name="robots" content="noindex, follow">`:'';
 if(page.standalone){
  // Standalone demos share the framework and material styles without the documentation shell.
  const optionalStyles=[...new Set([...page.stylesheets,'liquid-silicone.css','forms.css'])];
  return `<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>${esc(page.title)} | UIBMS CSS${page.customizer?'':' Demos'}</title><meta name="description" content="${esc(page.description)}">${compatibility}${process.env.SITE_PUBLIC==='1'?'':'<meta name="robots" content="noindex, nofollow">'}<script>${boot()}</script><link rel="icon" href="${asset(base,'assets/brand.svg')}" type="image/svg+xml"><link rel="stylesheet" href="${frameworkAsset(base,'uibms.full.min.css')}"><link rel="stylesheet" href="${siteAsset(base,'expressive-palettes.css')}">${optionalStyles.map(name=>'<link rel="stylesheet" href="'+engineAsset(base,name)+'">').join('')}${page.appearance?`<link rel="stylesheet" href="${siteAsset(base,'appearance.css')}">`:''}<link rel="stylesheet" href="${siteAsset(base,page.entry+'.css')}"><script type="module" src="${siteAsset(base,page.entry+'.js')}"></script>`;
 }

 // All optional component dependencies belong to the catalogue.
 const optionalStyles=['components/drawer.css','icons/menu.css',...(page.stylesheets||[])];
 return `<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>${esc(page.title)}${page.home?' — Native CSS framework':' | UIBMS CSS'}</title><meta name="description" content="${esc(page.description)}">${compatibility}${process.env.SITE_PUBLIC==='1'?'':'<meta name="robots" content="noindex, nofollow">'}<script>${boot()}</script><link rel="icon" href="${asset(base,'assets/brand.svg')}" type="image/svg+xml"><link rel="stylesheet" href="${frameworkAsset(base,'uibms.full.min.css')}"><link rel="stylesheet" href="${siteAsset(base,'expressive-palettes.css')}">${[...new Set(optionalStyles)].map(name=>'<link rel="stylesheet" href="'+engineAsset(base,name)+'">').join('')}<link rel="stylesheet" href="${siteAsset(base,'appearance.css')}"><link rel="stylesheet" href="${siteAsset(base,'site.css')}"><link rel="stylesheet" href="${engineAsset(base,'liquid-silicone.css')}"><link rel="stylesheet" href="${engineAsset(base,'forms.css')}"><script type="module" src="${siteAsset(base,'site.js')}"></script><script type="module" src="${siteAsset(base,'engines.js')}"></script>`;
}
// Render mobile and desktop navigation from the same catalogue; no client-side cloning.
function topNavigation(page,base,id,mobile=false){return `<nav id="${id}" aria-label="Main navigation">${topLinks.map(([title,slug])=>link(base,slug,title,isCurrent(page.canonicalSlug||page.slug,slug))).join('')}${mobile?`<a id="site-mobile-github" href="https://github.com/UIBMS/UIBMSCSS">${icon('github')} GitHub</a>`:''}</nav>`;}
function navigationDrawer(id,title,content,side='start'){return `<dialog id="${id}" class="drawer${side==='start'?' drawer-start':''}" aria-labelledby="${id}-title" closedby="any"><div class="stack"><header data-site-drawer-heading><h2 id="${id}-title">${esc(title)}</h2><form method="dialog"><button type="submit" data-variant="flat" autofocus aria-label="Close ${esc(title.toLowerCase())}">${menuIcon(true)}</button></form></header>${content}</div></dialog>`;}
function navigationButton(id,target,label,content){return `<button type="button" data-variant="flat" id="${id}" commandfor="${target}" command="show-modal" aria-haspopup="dialog" aria-controls="${target}" aria-label="${esc(label)}">${content}</button>`;}
function appearance(base,standalone=false){return `<details id="site-appearance"${standalone?' hidden':''}><summary aria-label="Appearance settings">${icon('sliders')}<span>Appearance</span></summary><div id="site-appearance-panel" class="stack"><h2>Appearance</h2><p><small>One configuration for the entire website.</small></p><form id="site-appearance-form" class="stack">${profiles.map(p=>`<label for="appearance-${p.key}">${esc(p.label)} <select id="appearance-${p.key}" name="${p.key}">${appearanceOptions(p)}</select></label>`).join('')}<button type="button" data-variant="secondary" id="site-appearance-reset">Restore defaults</button></form><a id="site-appearance-customizer" href="${href(base,'customizer')}">Full Theme Customizer</a><output id="site-appearance-status" role="status" aria-live="polite"></output></div></details>${standalone?`<script id="demo-appearance-profiles" type="application/json">${jsonScript(profiles)}</script>`:''}`;}
function header(page,base){return `<a id="site-skip" class="visually-hidden" href="#site-main">Skip to main content</a><header id="site-header"><div id="site-header-inner"><a id="site-brand" href="${href(base)}"><img src="${asset(base,'assets/brand.svg')}" width="36" height="36" alt=""><span>UIBMS <strong>CSS</strong><small>Development candidate</small></span></a>${topNavigation(page,base,'site-top')}<div id="site-actions"><button type="button" id="site-search-open" aria-label="Search documentation">${icon('search')}<span>Search</span></button>${appearance(base)}<a id="site-github" href="https://github.com/UIBMS/UIBMSCSS" aria-label="UIBMS CSS on GitHub">${icon('github')}<span>GitHub</span></a>${navigationButton('site-menu-toggle','site-main-menu-drawer','Main menu',menuIcon())}</div></div></header>${navigationDrawer('site-main-menu-drawer','Main menu',topNavigation(page,base,'site-mobile-top',true),'end')}`;}
function icon(name){const paths={search:'<circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/>',sliders:'<path d="M4 6h16M4 12h16M4 18h16"/><circle cx="8" cy="6" r="2" fill="var(--color-surface)"/><circle cx="16" cy="12" r="2" fill="var(--color-surface)"/><circle cx="10" cy="18" r="2" fill="var(--color-surface)"/>',github:'<path d="M8 19c-4 1-4-2-6-2m12 4v-3.3c0-.9.3-1.4.7-1.8 2.6-.3 5.3-1.3 5.3-6A4.7 4.7 0 0 0 18.7 7 4.5 4.5 0 0 0 18.5 3S17.5 2.7 15 4.5a13.4 13.4 0 0 0-6 0C6.5 2.7 5.5 3 5.5 3A4.5 4.5 0 0 0 5.3 7 4.7 4.7 0 0 0 4 9.9c0 4.7 2.7 5.7 5.3 6 .4.4.7.9.7 1.8V21"/>'};return `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${paths[name]}</svg>`;}
function documentationNavigation(page,base,id){return `<nav id="${id}" aria-label="Documentation"><p data-site-nav-label>DOCUMENTATION</p>${groups.map((g,i)=>`<details data-site-nav-group="${esc(slugify(g.title))}"${page.group===g.title||(!page.group&&i===0)?' open':''}><summary>${esc(g.title)}</summary><ul>${g.pages.map(p=>`<li>${link(base,p.slug,p.title,p.slug===(page.canonicalSlug||page.slug))}</li>`).join('')}</ul></details>`).join('')}</nav>`;}
function sidebar(page,base){return `<aside id="site-sidebar">${documentationNavigation(page,base,'site-doc-nav')}</aside>`;}
function mobileNavigation(page,base){
 const onThisPage=page.componentShowcase?'':navigationButton('site-toc-toggle','site-toc-drawer','On this page','<span>On this page</span>'+menuIcon());
 return `<div id="site-compact-navigation" class="cluster">${navigationButton('site-nav-toggle','site-doc-drawer','Documentation menu','<span>Documentation</span>'+menuIcon())}${onThisPage}</div>${navigationDrawer('site-doc-drawer','Documentation',documentationNavigation(page,base,'site-mobile-doc-nav'))}${onThisPage?navigationDrawer('site-toc-drawer','On this page',tocNavigation(page,'site-mobile-toc-nav'),'end'):''}`;
}
function tocNavigation(page,id){
 const item=s=>'<li><a href="#'+esc(sectionId(s))+'">'+esc(s.title)+'</a></li>';
 const items=page.topics?page.topics.map(t=>'<li><a href="#'+esc(t.anchor)+'">'+esc(t.title)+'</a><ul>'+t.sections.map(item).join('')+'</ul></li>').join(''):page.sections.map(item).join('');
 return '<nav id="'+id+'" aria-label="On this page"><p data-site-nav-label>ON THIS PAGE</p><ul>'+items+'</ul></nav>';
}
function toc(page){return `<aside id="site-toc">${tocNavigation(page,'site-toc-nav')}</aside>`;}
function manifestTable(kind,base){const files=Object.entries(manifest.files).filter(([name])=>kind==='main'?!name.includes('/'):name.includes('/'));return `<div data-site-table-scroll role="region" tabindex="0" aria-label="${kind==='main'?'Main':'Extension'} distribution files"><table><thead><tr><th scope="col">Stylesheet</th><th scope="col">Bytes</th><th scope="col">Gzip</th></tr></thead><tbody>${files.map(([name,v])=>`<tr><th scope="row"><a href="${esc(asset(base,'framework/'+name))}" download>${esc(name)}</a></th><td>${v.bytes.toLocaleString('en-US')}</td><td>${v.gzip.toLocaleString('en-US')}</td></tr>`).join('')}</tbody></table></div><p><small>Source: <a href="${asset(base,'framework/manifest.json')}">distribution manifest (SHA-256 included)</a> · <a href="${asset(base,'framework/LICENSE')}" download>MIT License</a>.</small></p>`;}
function previewContext(e){
 if(e.frame)return 'Scoped CSS only: core profiles follow the site; the host remains unstyled.';
 const keys=new Set([...profiles.map(p=>'data-'+p.key),...framework.effectAttributes]);
 const overrides=[...new Set([...e.html.matchAll(/\b(data-[a-z-]+)="([^"]*)"/g)].filter(m=>keys.has(m[1])).map(m=>m[1]+'="'+m[2]+'"'))];
 if(/style="[^"]*--[a-z-]+\s*:/.test(e.html))overrides.push('local CSS tokens');
 return overrides.length?'Local overrides: '+overrides.join(' · ')+'. Other settings inherit.':'Inherits the current site appearance.';
}
function example(e,base,sourcePage,showLabel=true,heading=3){
 const substitute=s=>rewriteReferenceLinks(s,base).replaceAll('{{base}}',basePath(base));
 const frame=e.frame?'<iframe src="'+asset(base,'assets/scoped-demo.html')+'" title="Scoped framework versus unstyled host" loading="lazy" sandbox="allow-same-origin" data-site-scope-frame></iframe>':'';
 // Fragment links to reference sections cannot point at a section that was not
 // copied into the showcase. Keep native control targets untouched.
 const liveHtml=e.html&&sourcePage?e.html.replace(/\bhref="(#([^"]+))"/g,(match,fragment,id)=>
   sourcePage.sections.some(section=>slugify(section.title)===id)
     ?'href="'+esc(href(base,sourcePage.slug)+fragment)+'"':match):e.html;
 const live=liveHtml||frame;
 const scroll=e.html&&/<table(?:\s|>)/i.test(e.html)?` data-site-table-scroll role="region" tabindex="0" aria-label="${esc(e.label)}"`:'';
 const preview=live?`<div data-site-preview${e.run?` data-site-demo-run="${esc(e.run)}"`:''}><div data-site-demo-content${scroll}>${liveHtml?substitute(liveHtml):frame}</div><output data-site-demo-status role="status" aria-live="polite"></output>${sourcePage?'':`<p data-site-preview-context>${esc(previewContext(e))}</p>`}</div>`:'';
 if(sourcePage)return `<section data-site-example>${showLabel?`<h4>${esc(e.label)}</h4>`:''}${preview}</section>`;
 const code=[e,...(e.scripts||[])].map(source=>codeBlock(substitute(source.code),source.lang)).join('');
 const source=live?`<details><summary><span>Show code</span><span>Hide code</span></summary>${code}</details>`:code;
 return `<section data-site-example><h${heading}>${esc(e.label)}</h${heading}>${e.note?`<p><small>${esc(e.note)}</small></p>`:''}${preview}${source}</section>`;
}
const componentAnchor=source=>'component-'+source.slug.slice('docs/'.length);
const componentTitle=source=>source.title.charAt(0).toUpperCase()+source.title.slice(1);
function showcaseContent(page,base){
 const categories=page.sections.map(group=>`<li><a href="#${slugify(group.title)}">${esc(group.title)}</a></li>`).join('');
 const components=page.sections.flatMap(group=>group.topics.map(({source})=>source))
   .sort((a,b)=>componentTitle(a).localeCompare(componentTitle(b),'en'));
 const index=components.map(source=>`<li><a href="#${componentAnchor(source)}">${esc(componentTitle(source))}</a></li>`).join('');
 const filters=`<form id="component-filter" class="stack" role="search" aria-label="Filter components" hidden><div class="cluster"><label>Find a component <input id="component-query" type="search" autocomplete="off" placeholder="Buttons, radio, dialog…"></label><label>Category <select id="component-category"><option value="">All categories</option>${page.sections.map(g=>'<option value="'+slugify(g.title)+'">'+esc(g.title)+'</option>').join('')}</select></label><button type="reset" data-variant="secondary">Clear</button></div><output id="component-filter-count" role="status" aria-live="polite"></output></form>`;
 const directory=`<nav id="component-index" aria-label="Browse components">${filters}<ul class="cluster">${categories}</ul><details><summary>All components A–Z</summary><ul class="cluster">${index}</ul></details></nav>`;
 const gallery=page.sections.map(group=>`<section data-site-section data-site-component-category id="${slugify(group.title)}"><h2>${esc(group.title)}</h2>${group.topics.map(({source,examples})=>`<section data-site-component id="${componentAnchor(source)}" data-site-component-keywords="${esc(source.slug+' '+source.description+' '+examples.map(e=>e.label+' '+e.code.replace(/<[^>]*>/g,' ')).join(' '))}"><h3>${link(base,source.slug,componentTitle(source))}</h3>${examples.map(e=>example(e,base,source,examples.length>1)).join('')}</section>`).join('')}</section>`).join('');
 const overview='<section id="using-components" data-site-section><h2>Using components</h2>'+page.overview.map(s=>renderSection(s,base,3)).join('')+'</section>';
 return directory+gallery+overview;
}
function renderSection(s,base,heading=2){
 const examples=s.examples.map(e=>example(e,base,undefined,true,heading+1)).join('');
 const comparison=s.title==='Live examples'&&s.originGroup==='Configuration'&&s.examples.length>1;
 return `<section data-site-section id="${esc(sectionId(s))}"><h${heading}>${esc(s.title)}</h${heading}>${s.body.replaceAll('{{base}}',basePath(base))}${s.swatches?`<div class="grid" data-site-swatches>${s.swatches.map(role=>`<div class="panel stack"><span data-site-swatch style="background-color:var(--color-${role})" aria-hidden="true"></span><code>--color-${role}</code><output data-site-swatch-value aria-label="Resolved color"></output></div>`).join('')}</div>`:''}${s.manifest?manifestTable(s.manifest,base):''}${comparison?'<div class="grid" data-site-comparison>'+examples+'</div>':examples}</section>`;
}
function content(page,base){
 if(page.componentShowcase)return showcaseContent(page,base);
 if(page.topics)return page.topics.map(t=>`<section data-site-topic id="${esc(t.anchor)}"><header><h2>${esc(t.title)}</h2><p>${esc(t.description)}</p><small>${esc(t.status)}</small></header>${t.sections.map(s=>renderSection(s,base,3)).join('')}</section>`).join('');
 return page.sections.map(s=>renderSection(s,base)).join('');
}
function pager(page,base){const i=guidePages.findIndex(p=>p.slug===(page.canonicalSlug||page.slug));if(i<0)return '';return `<nav id="site-pager" aria-label="Documentation pagination">${i>0?`<a href="${href(base,guidePages[i-1].slug)}"><small>Previous</small><strong>${esc(guidePages[i-1].title)}</strong></a>`:'<span></span>'}${i<guidePages.length-1?`<a href="${href(base,guidePages[i+1].slug)}"><small>Next</small><strong>${esc(guidePages[i+1].title)}</strong></a>`:''}</nav>`;}
function search(base,page){return `<dialog id="site-search" aria-labelledby="site-search-title"><div class="stack"><div data-site-search-heading><h2 id="site-search-title">Search documentation</h2><form method="dialog"><button type="submit" data-variant="secondary">Close</button></form></div><label for="site-search-input">Search guides, components and sections</label><input id="site-search-input" type="search" autofocus placeholder="Try: glass, data-theme, grid" autocomplete="off"><output id="site-search-count" role="status" aria-live="polite"></output><ul id="site-search-results"></ul></div></dialog><script id="site-data" type="application/json">${jsonScript({profiles,base:basePath(base),deferPreviews:!!page.componentShowcase,index:searchIndex,sections:sectionIndex}).replaceAll('{{base}}',basePath(base))}</script>`;}
function rawBody(page,base){if(page.standalone){const render=demoRenderers[page.entry];if(!render)throw new Error('Missing demo renderer '+page.entry);return render(base,page);}const breadcrumb=`<nav id="site-breadcrumb" aria-label="Breadcrumb">${link(base,'','Home')}<span aria-hidden="true">/</span>${page.group?`${link(base,'docs/introduction','Documentation')}<span aria-hidden="true">/</span><span>${esc(page.group)}</span><span aria-hidden="true">/</span>`:''}<span aria-current="page">${esc(page.title)}</span></nav>`;
 const hero=page.home?`<div id="site-hero"><p data-site-kicker>UIBMS / DESIGN SYSTEM</p><h1>Native CSS.<br>Meaningful HTML.<br>Living interfaces.</h1><p class="lead">A modern, lightweight foundation for humans and AI coding agents.</p><div class="cluster"><a data-site-primary href="${href(base,'docs/introduction')}">Read documentation</a><a href="${href(base,'demos')}">Explore full-page demos</a><a href="${href(base,'components')}">Explore all components</a></div><div id="site-stats" class="grid">${[[manifest.files['uibms.min.css'].gzip+' B','Standard / gzip'],[summary.classes,'Public classes'],[summary.attributes,'Configuration + effects'],[summary.stylesheets,'Stylesheet variants']].map(([v,label])=>`<div class="panel stack"><strong>${esc(v)}</strong><small>${esc(label)}</small></div>`).join('')}</div></div>`:`${breadcrumb}<header data-site-page-heading><p data-site-kicker>${esc(page.group||'UIBMS CSS')}</p><h1>${esc(page.title)}</h1><p class="lead">${esc(page.description)}</p>${page.implementation?`<p data-site-implementation><small>${esc(page.implementation)}</small></p>`:''}${page.legacy?`<p data-site-legacy><small>This topic is now part of a consolidated guide. <a href="${esc(href(base,page.canonicalSlug)+(page.canonicalAnchor?'#'+page.canonicalAnchor:''))}">Open the complete guide</a>.</small></p>`:''}</header>`;
 const related=page.group?`<nav id="site-related" aria-label="Related documentation"><h2>Related documentation</h2><div class="cluster">${groups.find(g=>g.title===page.group).pages.filter(p=>p.slug!==(page.canonicalSlug||page.slug)).slice(0,4).map(p=>link(base,p.slug,p.title)).join('')}</div></nav>`:'';
 return `<noscript><span id="site-no-script" hidden></span></noscript>${header(page,base)}<div id="site-layout">${sidebar(page,base)}<main id="site-main" tabindex="-1">${mobileNavigation(page,base)}${hero}${content(page,base)}${related}${pager(page,base)}<footer id="site-footer"><p><small>UIBMS CSS · Development release candidate · ${link(base,'docs/compatibility','Verification status')} · ${link(base,'laboratory','Laboratory')} · <a href="https://github.com/UIBMS/UIBMSCSS">Source on GitHub</a></small></p></footer></main>${page.componentShowcase?'':toc(page)}</div>${search(base,page)}`;}
export function renderBody(page,base){return rewriteReferenceLinks(rawBody(page,base),base);}
export function renderHtml(page,base){return '<!doctype html><html lang="en" '+Object.entries(initialAttributes).map(([k,v])=>`${k}="${esc(v)}"`).join(' ')+'><head>'+renderHead(page,base)+'</head><body>'+renderBody(page,base)+'</body></html>';}
export function renderScopedFrame(base){
 const example=sourcePages.find(p=>p.slug==='docs/scoped').sections.flatMap(s=>s.examples).find(e=>e.frame);
 const markup=example.code.replace('dist/uibms.scoped.full.min.css',frameworkAsset(base,'uibms.scoped.full.min.css'));
 const split=markup.indexOf('\n');
 return `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">${markup.slice(0,split)}<link rel="stylesheet" href="${siteAsset(base,'expressive-palettes.scoped.css')}"><style>html{color-scheme:light;color:black;background:white}body{padding:12px}section[data-uibms]{margin-top:16px;padding:16px}</style><title>Scoped adoption demonstration</title></head><body>${markup.slice(split+1)}</body></html>`;
}
