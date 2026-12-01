import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {pages,docPages,groups,allPages,topLinks,componentShowcase,sourcePages,legacyPages,guidePages,referenceTargets,canonicalReference,sectionId} from '../src/content/catalog.mjs';
import {demos} from '../src/content/demos.mjs';
import {profiles,basePath,configDetails} from '../src/lib/config.mjs';
import {framework} from '../src/lib/contract.mjs';
import {expressivePalettes,expressiveStyles,paletteRoles,oklch} from '../src/lib/expressive-palettes.mjs';
import {renderHtml,slugify} from '../src/lib/render.mjs';
import {codeBlock} from '../src/lib/code.mjs';
import {assertPreferredMarkup,assertPreferredScript,assertDocumentReferences,requiredStyles} from './semantic.mjs';
const allowedClasses=new Set(framework.classes);
const componentClasses=new Set(["nav-horizontal","nav-vertical","nav-mega","tabs","segmented","dropdown","tooltip","drawer","drawer-start","drawer-bottom","toasts","toast","stepper","stepper-vertical","stepper-panel","pagination","tags","tag","chips","chip","command-palette","command-results"]);
const dashboardClasses=new Set(["app-shell","app-shell-grid","dashboard-topbar","dashboard-sidebar","dashboard-workspace","sidebar-toggle","sidebar-drawer-toggle","dashboard-nav-drawer","sidebar-nav","sidebar-icon","sidebar-label","topbar-brand","topbar-actions","dashboard-page-header","page-heading","page-actions","dashboard-breadcrumb","split-workspace","split-workspace-grid","split-pane","split-handle","dashboard-view","metric-card","metric-label","metric-value","metric-change","metric-context","widget-grid","sparkline","sparkline-plot","sparkline-values","progress-ring","quick-actions"]);
const attrs=new Set([...profiles.map(p=>'data-'+p.key),'data-uibms',...framework.effectAttributes,...framework.localAttributes]);
assert.deepEqual(framework.localAttributes,['data-variant']);
const css=await readFile(new URL('../../dist/uibms.full.css',import.meta.url),'utf8')+'\n'+expressiveStyles();
for(const variant of ['secondary','flat'])assert(css.includes('[data-variant="'+variant+'"]'), 'Missing button variant '+variant);
assert(docPages.find(p=>p.slug==='docs/buttons').sections.some(s=>s.examples.some(e=>e.html?.includes('data-variant="secondary"')&&e.html?.includes('data-variant="flat"'))),'Missing local action variant documentation');
assert.equal(expressivePalettes.length,5);
for(const p of expressivePalettes){assert.deepEqual(paletteRoles(p,p.scheme),p.colors);assert.deepEqual(paletteRoles(p,p.scheme==='light'?'dark':'light'),[p.colors[1],p.colors[0],p.colors[2]]);for(const color of p.colors)assert(expressiveStyles().includes(oklch(color)));assert(expressiveStyles(true).includes('[data-palette="'+p.id+'"]'));}
for(const p of profiles){assert(p.values.includes(p.default),p.key);assert.deepEqual(p.values,configDetails[p.key].values.map(([v])=>v));if(p.key!=='material')for(const v of p.values)assert(css.includes('[data-'+p.key+'="'+v+'"]'),`Missing supported profile ${p.key}/${v}`);}
// The gallery and standalone apps share the visible Natural palette option.
for(const page of [componentShowcase,...demos]){
 const html=renderHtml(page,'/UIBMSCSS/');
 assert(html.includes('<option value="natural">Natural (yellow accent)</option>'),page.slug);
 for(const [key,value] of Object.entries({theme:"auto",palette:"default",density:"compact",shape:"soft",border:"subtle",shadow:"none",effects:"minimal",material:"default"})) assert(html.includes(`data-${key}="${value}"`),page.slug+" "+key);
}
// Dashboard stylesheet dependencies are authored once in the catalogue.
const dashboardPages=sourcePages.filter(p=>p.group==='Dashboard');
for(const p of dashboardPages){
  assert(Array.isArray(p.stylesheets)&&p.stylesheets.length>0,p.slug+' missing stylesheet metadata');
  assert.equal(new Set(p.stylesheets).size,p.stylesheets.length,p.slug+' duplicate stylesheet');
  for(const file of p.stylesheets){
    assert(/^(dashboard|components)\/[a-z-]+\.css$/.test(file),file);
    await readFile(new URL('../../extensions/engines/'+file,import.meta.url),'utf8');
  }
}
// Preferred markup is checked throughout the catalogue, including source-only
// examples, and every standalone application, not only selected dashboard pages.
assertPreferredMarkup('<article class="card stack"><header><h2>Title</h2></header></article>','validator self-test');
assert.throws(()=>assertPreferredMarkup('<uibms-card>Example</uibms-card>','validator self-test'));
assert.throws(()=>assertPreferredMarkup('<span class="metric-value">1</span>','validator self-test'));
assert.throws(()=>assertPreferredScript("document.querySelector('.dashboard-view')",'validator self-test'));
assert.throws(()=>assertDocumentReferences('<button commandfor="missing" command="show-modal">Open</button>','validator self-test'));
assertDocumentReferences('<button commandfor="sample" command="show-modal">Open</button><dialog id="sample"><form method="dialog"><button>Close</button></form></dialog>','validator self-test');
for(const name of ['classes','effects','native-html','profiles','scoped']){
  const html=await readFile(new URL('../../examples/'+name+'.html',import.meta.url),'utf8');
  assertPreferredMarkup(html,name+' showcase');
  assertDocumentReferences(html,name+' showcase');
  if(name==='native-html')assert(!/\bclass=/.test(html),'native HTML showcase remains classless');
}
// Widgets must not introduce a private fixed palette or duplicate card surfaces.
for(const file of ['metrics','widget-grid','quick-actions','sparkline','progress-ring']){
  const source=await readFile(new URL('../../extensions/engines/dashboard/'+file+'.css',import.meta.url),'utf8');
  assert(!/#[0-9a-f]{3,8}\b|\b(?:rgb|rgba|hsl|hsla|oklch|oklab)\s*\(/i.test(source),'Fixed widget colour '+file);
}
const slugs=new Set(pages.map(p=>p.slug));assert.equal(slugs.size,pages.length,'Duplicate page slug: '+pages.map(p=>p.slug).filter((slug,i,all)=>all.indexOf(slug)!==i).join(', '));
assert.deepEqual(groups.map(g=>g.title),['Getting started','Foundations','Appearance','Layout & surfaces','Components','Application patterns','Optional engines','Development']);
assert.equal(docPages.length,44);assert.equal(guidePages.length,45);
assert.deepEqual(topLinks.map(([name])=>name),['Documentation','Components','Demos','Theme Customizer','Downloads']);
for(const g of groups.filter(g=>g.title==='Components'||g.title==='Optional engines')){
 const titles=g.pages.map(p=>p.title);assert.deepEqual(titles,[...titles].sort((a,b)=>a.localeCompare(b,'en',{sensitivity:'base'})),g.title+' alphabetical');
}
const canonicalPages=new Map(pages.map(p=>[p.slug,p]));
function assertCoverage(slug){
 const source=sourcePages.find(p=>p.slug===slug);assert(source,'Missing original topic '+slug);
 const target=referenceTargets.get(slug);assert(target,'Missing canonical topic '+slug);
 const guide=canonicalPages.get(target.slug);assert(guide,'Missing guide '+target.slug);
 const sections=guide.componentShowcase?guide.overview:guide.sections;
 for(const original of source.sections){
  const id=target.fragments[slugify(original.title)];
  const current=sections.find(s=>sectionId(s)===id);
  assert(current,'Missing original section '+slug+'/'+original.title);
  assert.equal(current.examples.length,original.examples.length,'Lost examples '+slug+'/'+original.title);
 }
 if(target.anchor)assert(guide.componentShowcase&&target.anchor==='using-components'||guide.topics?.some(t=>t.anchor===target.anchor),'Missing topic anchor '+slug);
}
assert.equal(sourcePages.length,94);
for(const p of sourcePages)assertCoverage(p.slug);
for(const cls of allowedClasses)assertCoverage('docs/'+cls);
for(const cls of ['navigation','tabs','segmented','dropdown','tooltip','drawer','toast','stepper','pagination','chips','command-palette'])assertCoverage('docs/'+cls);
for(const p of profiles){assertCoverage('docs/'+p.key);const examples=sourcePages.find(d=>d.slug==='docs/'+p.key).sections.flatMap(s=>s.examples).filter(e=>e.html);assert(examples.some(e=>!e.html.includes('data-'+p.key+'=')),`Missing inherited example for ${p.key}`);}
for(const attr of framework.effectAttributes)assertCoverage('docs/'+(attr==='data-effect'?'materials':attr.slice(5)));
for(const p of legacyPages){
 assert(!canonicalPages.has(p.slug));assert(canonicalPages.has(p.canonicalSlug));
 const html=renderHtml(p,'/UIBMSCSS/');
 assert(html.includes('rel="canonical" href="/UIBMSCSS/'+p.canonicalSlug+'/"'));
 assert(html.includes('data-site-legacy')&&html.includes('noindex, follow'));
}
const referenceAndSitePages=[...pages,...legacyPages];
let checks=0,codeExamples=0,liveExamples=0;
for(const p of referenceAndSitePages){
  const ids=new Set(),styles=new Set();
  for(const s of p.sections){assert(!ids.has(sectionId(s)),`Duplicate section ${p.slug}/${s.title}`);ids.add(sectionId(s));
    for(const ex of s.examples){codeExamples++;assert(ex.code&&ex.lang,`Missing code ${p.slug}`);
      const label=p.slug+'/'+ex.label;
      if(ex.lang==='html')assertPreferredMarkup(ex.code,label);
      for(const script of [ex,...(ex.scripts||[])])if(script.lang==='javascript')assertPreferredScript(script.code,label);
      if(ex.html){for(const stylesheet of requiredStyles(ex.html))styles.add(stylesheet);liveExamples++;assert.equal(ex.html,ex.code,`Source differs from rendered markup ${p.slug}`);
        for(const match of ex.html.matchAll(/\bclass="([^"]+)"/g))for(const cls of match[1].split(/\s+/)){assert(allowedClasses.has(cls)||(p.slug==='docs/icons'&&cls==='menu-icon')||((s.originGroup||p.originGroup||p.group)==='Components'&&componentClasses.has(cls))||((s.originGroup||p.originGroup||p.group)==='Dashboard'&&(dashboardClasses.has(cls)||componentClasses.has(cls))),`Unknown demo class ${cls}`);checks++;}
        for(const match of ex.html.matchAll(/\b(data-[\w-]+)(?:=|[\s>])/g)){assert(attrs.has(match[1])||(p.slug==='docs/icons'&&['data-icon','data-morph'].includes(match[1]))||((p.slug==='docs/chips'||(s.originGroup||p.originGroup||p.group)==='Dashboard')&&match[1]==='data-tone'),`Unknown demo attribute ${match[1]}`);checks++;}
        assert(!/\bcontenteditable\b|<script\b/i.test(ex.html));
      }
    }
  }
  for(const base of ['/','/UIBMSCSS/']){const html=renderHtml(p,base);assert(html.includes(`href="${basePath(base)}framework/uibms.full.min.css?v=`));assert(html.includes('id="site-doc-nav"'));for(const id of ['site-main-menu-drawer','site-doc-drawer',...(p.componentShowcase?[]:['site-toc-drawer'])]){assert(html.includes('id="'+id+'" class="drawer'));assert(html.includes('commandfor="'+id+'" command="show-modal"'));}assert(!html.includes('data-site-menu-open')&&!html.includes('data-site-mobile-open'));assert(html.includes('id="site-appearance"'));assert(!html.includes('{{base}}'),p.slug+' unresolved base placeholder');assertDocumentReferences(html,p.slug+' '+base);for(const name of styles)assert(html.includes('engines/'+name+'?v='),p.slug+' missing component stylesheet '+name);checks+=6;}
}
for(const p of referenceAndSitePages){
  const html=renderHtml(p,'/UIBMSCSS/');
  const actual=[...html.matchAll(/href="[^"]*\/engines\/(dashboard\/[a-z-]+\.css)\?v=/g)].map(m=>m[1]).sort();
  assert.deepEqual(actual,(p.stylesheets||[]).filter(s=>s.startsWith('dashboard/')).sort(),p.slug+' dashboard asset scope');
}
// The gallery embeds component markup from the reference catalogue.
const showcaseTopics=componentShowcase.sections.flatMap(section=>section.topics);
const showcaseExamples=showcaseTopics.flatMap(topic=>topic.examples);
assert.equal(new Set(showcaseTopics.map(topic=>topic.source.slug)).size,showcaseTopics.length);
for(const {source,examples} of showcaseTopics){
 const reference=source.sections.flatMap(section=>section.examples);
 assert(examples.length && examples.every(example=>reference.includes(example)&&example.html&&!example.frame),source.slug);
}
for(const slug of ['navigation','buttons','text-inputs','card','panel','dialogs','tabs','drawer','stepper','pagination','app-shell']){
 assert(showcaseTopics.some(topic=>topic.source.slug==='docs/'+slug),'gallery missing '+slug);
}
for(const [title,slug] of [
 ['Forms and input','text-inputs'],
 ['Navigation and workflows','tabs'],
 ['Overlays and notifications','dialogs'],
 ['Cards and expandable content','card'],
 ['Tables, metrics and charts','tables'],
 ['Page and workspace layouts','app-shell'],
 ['Images and media','media']
]){
 const group=componentShowcase.sections.find(section=>section.title===title);
 assert(group?.topics.some(topic=>topic.source.slug==='docs/'+slug),title+' missing '+slug);
}
assert(topLinks.some(([name,slug])=>name==='Components'&&slug===componentShowcase.slug));
for(const base of ['/','/UIBMSCSS/']){
 const html=renderHtml(componentShowcase,base);
 assert.equal((html.match(/<section data-site-example>/g)||[]).length,showcaseExamples.length+componentShowcase.overview.flatMap(s=>s.examples).length);
 assert(!/Show code|data-site-preview-context/.test(html),'gallery displays live components directly');
 assert(!/<iframe\b/i.test(html),'showcase must not embed iframes');
 assert(!html.includes('id="site-toc"')&&!html.includes('id="site-toc-drawer"'),'gallery uses the inline directory');
 assert(html.includes('id="component-index"')&&html.includes('href="#component-tabs"'),'gallery links directly to live components');
 assertDocumentReferences(html,'component showcase '+base);
 for(const stylesheet of requiredStyles(html))assert(html.includes('engines/'+stylesheet+'?v='),'showcase missing '+stylesheet);
 // Duplicate radio names across examples would couple otherwise independent groups.
 const radioOwners=new Map();
 for(const e of showcaseExamples)for(const match of e.html.matchAll(/<input\b[^>]*type="radio"[^>]*name="([^"]+)"/g)){
  const owner=radioOwners.get(match[1]);
  assert(!owner||owner===e,'radio group crosses independent examples: '+match[1]);
  radioOwners.set(match[1],e);
 }
}
// Standalone applications have independent layouts and a shared registry.
assert.equal(new Set(allPages.map(p=>p.slug)).size,allPages.length);
assert(topLinks.some(([name,slug])=>name==='Demos'&&slug==='demos'));
const gallery=pages.find(p=>p.slug==='demos');assert(gallery);
for(const variant of ['horizontal','vertical','mega']){
 const demo=demos.find(d=>d.slug==='demos/navigation-'+variant);assert(demo,'Missing complete navigation demo '+variant);
 assert.equal(demo.entry,'navigation-demo');
 const html=renderHtml(demo,'/UIBMSCSS/');
 assert(html.includes('class="nav-'+variant+'" id="navigation-demo-primary"'));
 assert.equal((html.match(/id="navigation-demo-list"/g)||[]).length,1,'One authored list '+variant);
 assert(html.includes('commandfor="navigation-demo-drawer"')&&html.includes('class="drawer" id="navigation-demo-drawer"'));
 assert(html.includes('id="site-appearance"'));
 assert(demo.stylesheets.includes('icons/menu.css'));
 assert.equal((html.match(/<svg class="menu-icon"/g)||[]).length,2,'Shared two-stroke SVG launcher and close '+variant);
 assert(html.includes('aria-label="Menu" hidden><svg class="menu-icon"')&&html.includes('aria-label="Close" autofocus><svg class="menu-icon"'),'Named native icon controls '+variant);
 if(variant==='mega')assert(html.includes('Explore products</summary><div class="grid">')&&html.includes('Featured collection'));
}
for(const demo of demos){
 assert(demo.standalone&&demo.slug.startsWith('demos/')&&demo.features.length);
 assert(canonicalPages.has(canonicalReference(demo.documentation).slug));
 assert(gallery.sections.some(s=>s.body.includes('{{base}}'+demo.slug+'/')));
 for(const name of demo.stylesheets)await readFile(new URL('../../extensions/engines/'+name,import.meta.url),'utf8');
 for(const ext of ['css','js'])await readFile(new URL('../public/assets/'+demo.entry+'.'+ext,import.meta.url),'utf8');
 for(const base of ['/','/UIBMSCSS/']){
  const html=renderHtml(demo,base);
  assertPreferredMarkup(html,demo.slug+' '+base);
  assertDocumentReferences(html,demo.slug+' '+base);
  for(const name of requiredStyles(html))assert(demo.stylesheets.includes(name),demo.slug+' missing component stylesheet '+name);
  assert(!/<iframe\b/i.test(html)&&!html.includes('id="site-doc-nav"')&&!html.includes('id="site-header"')&&!html.includes('assets/site.js?v='));
  assert.equal((html.match(/<main\b/g)||[]).length,1);
  assert(html.includes('href="'+basePath(base)+'demos/"'));
  for(const stylesheet of demo.stylesheets)assert(html.includes('engines/'+stylesheet+'?v='));
 }
}
const customizer=allPages.find(p=>p.slug==='customizer');
assert(customizer?.customizer&&customizer.standalone);
for(const base of ['/','/UIBMSCSS/']){
 const html=renderHtml(customizer,base);
 assertPreferredMarkup(html,'theme customizer');
 assertDocumentReferences(html,'theme customizer '+base);
 assert(html.includes('id="customizer-data"')&&html.includes('uibms-custom.css'));
 assert(html.includes('assets/theme-customizer.js?v=')&&html.includes('assets/theme-customizer.css?v='));
 assert(html.includes('framework/uibms.full.min.css?v=')&&!html.includes('<iframe'));
 for(const page of [...pages,...demos])assert(renderHtml(page,base).includes('href="'+basePath(base)+'customizer/"'),page.slug+' missing full customizer link');
}
assert(codeBlock('<button>Copy</button>').includes('token tag'));
console.log(JSON.stringify({pages:pages.length,documentationPages:docPages.length,groups:groups.length,codeExamples,liveExamples,checks},null,2));
