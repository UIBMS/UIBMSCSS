// The authored topics are the only source of examples. Canonical guides, legacy
// topic views, search and live component discovery derive from this registry.
import {page,section} from './reference/authoring.mjs';
import {plan} from './reference/plan.mjs';
import {home,demoGallery,showcase,laboratory,downloads} from './site-pages.mjs';
import {demos} from './demos.mjs';
import {journalPages} from './blog-demo.mjs';
import {customizerPage} from './theme-customizer.mjs';
import {groups as source0} from './reference/getting-started.mjs';
import {groups as source1} from './reference/foundations.mjs';
import {groups as source2} from './reference/appearance.mjs';
import {groups as source3} from './reference/native-elements.mjs';
import {groups as source4} from './reference/layouts-surfaces.mjs';
import {groups as source5} from './reference/adoption-customization.mjs';
import {groups as source6} from './reference/development.mjs';
import {groups as source7} from './reference/engines.mjs';
import {groups as source8} from './reference/components.mjs';
import {groups as source9} from './reference/application-patterns.mjs';
export const sourceGroups=[source0,source1,source2,source3,source4,source5,source6,source7,source8,source9].flat();
export const sourcePages=sourceGroups.flatMap(g=>g.pages.map(p=>({...p,group:g.title})));
const sourceMap=new Map(sourcePages.map(p=>[p.slug,p]));
export const slugify=s=>s.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
export const sectionId=s=>s.id||slugify(s.title);
export const referenceTargets=new Map();
const displayTitles={grid:'Grid',flex:'Flex',stack:'Stack',cluster:'Cluster',sidebar:'Sidebar layout',split:'Split',center:'Center',container:'Container',card:'Card',panel:'Panel',lead:'Lead text',truncate:'Text truncation','visually-hidden':'Visually hidden',material:'Material profile',effects:'Effects profile',styling:'Surface composition',layouts:'Choosing a layout',dashboard:'Build a dashboard',typography:'Typography profile',configuration:'Configuration overview'};
const topicName=p=>displayTitles[p.slug.slice(5)]||p.title;
function status(p){
 if(['docs/form-engine','docs/liquid-silicone','docs/material'].includes(p.slug))return 'Experimental enhancement';
 if(p.stylesheets?.length)return 'Optional stylesheet / engine';
 return 'Native CSS';
}
function localLinks(text,fragments){
 return typeof text==='string'?text.replace(/href="\#([^"]+)"/g,(match,id)=>fragments[id]?'href="#'+fragments[id]+'"':match):text;
}
function makeGuide(group,route,title,keys){
 const slug=route.startsWith('/')?route.slice(1):'docs/'+route;
 const originals=keys.map(key=>{const p=sourceMap.get('docs/'+key);if(!p)throw Error('Missing reference topic '+key);return p});
 const merged=originals.length>1;
 const topics=originals.map(source=>{
  const anchor=source.slug.slice(5);
  const fragments=Object.fromEntries(source.sections.map(s=>[slugify(s.title),merged&&source.slug!==slug?anchor+'-'+slugify(s.title):slugify(s.title)]));
  referenceTargets.set(source.slug,{slug,anchor:merged&&source.slug!==slug?anchor:'',fragments});
  const sections=source.sections.map(s=>{
   const examples=s.examples.map(e=>{
    const html=localLinks(e.html,fragments),code=localLinks(e.code,fragments);
    return {...e,...(e.html!==undefined?{html}:{}),code};
   });
   return {...s,id:fragments[slugify(s.title)],body:localLinks(s.body,fragments),examples,originSlug:source.slug,originGroup:source.group,topic:anchor};
  });
  return {anchor,title:topicName(source),description:source.description,status:status(source),source,sections};
 });
 const sections=topics.flatMap(t=>t.sections);
 const page={slug,title,group,description:merged?({
 'quick-start':'Install a single distribution, build your first native interface and choose global or scoped adoption.',
 'html-semantics':'Start with meaningful HTML, document structure and native content.',
 'architecture':'Understand responsibilities, the cascade and mathematically derived contextual geometry.',
 'configuration':'Configure the entire site, override individual contexts and export your own CSS.',
 'themes':'Independent color schemes, maintained OKLCH palettes and experimental accents.',
 'typography':'Native headings, text, quotations, code and contextual typography.',
 'geometry':'Coordinate density, shape, border intensity and shadows without independent magic numbers.',
 'effects':'Configure motion globally or compose explicit native effects per element.',
 'materials':'Choose native CSS surface effects or the optional physical material profile.',
 'layouts':'Choose and combine the eight intrinsic layout patterns.',
 'surfaces':'Compose semantic cards and flat panels with contextual geometry.',
 'buttons':'Native actions and navigation with accessible interaction states.',
 'dialogs':'Native modal dialogs and popovers with independent interaction semantics.',
 'input-fields':'Text, numeric, date, time, file and color inputs with native behavior.',
 'progress-charts':'Native progress, meter, circular indicators and lightweight SVG trends.',
 'application-shell':'Build responsive application shells with native navigation and optional controllers.',
 'navigation-actions':'Compose sidebars, topbars, page identity and native actions.',
 'workspace-layouts':'Build responsive master-detail and adaptive widget workspaces.',
 'metrics':'Compose business metrics, native measurements and statistic cards.',
 'building-testing':'Reproduce distributions and validate framework and website behavior.',
 'downloads':'Choose a distribution and download verified optional extensions.'
 }[route.replace(/^\//,'')]||originals[0].description):originals[0].description,
 sections,topics:merged?topics:undefined,sourceTopics:topics,
 stylesheets:[...new Set(originals.flatMap(p=>p.stylesheets||[]))],
 implementation:merged?[...new Set(topics.map(t=>t.status))].join(' · '):status(originals[0])};
 if(slug==='downloads'){
  // The download manifest is shown exactly once per bundle kind. Preserve
  // the additional installation guidance and all extension code examples.
  const manifests=new Set();
  for(const s of sections)if(s.manifest){if(manifests.has(s.manifest))delete s.manifest;else manifests.add(s.manifest)}
 }
 if(slug==='docs/configuration'){
  sections[0].body+='<p><a data-site-primary href="{{base}}customizer/">Open Theme Customizer</a></p><p>Save preferences applies the complete appearance to this browser’s documentation and demos. Download CSS exports <code>uibms-custom.css</code> for your own site. Load it after the main UIBMS stylesheet.</p>';
 }
 if(slug==='docs/contributing')sections.push(section('Research and experiments','<p>Implemented optional engines have their own reference. Unimplemented research is kept in the <a href="{{base}}laboratory/">Laboratory</a>.</p>'));
 return page;
}
export const groups=plan.map(([title,guides])=>({title,pages:guides.map(([route,name,keys])=>makeGuide(title,route,name,keys))}));
export const guidePages=groups.flatMap(g=>g.pages);
export const docPages=guidePages.filter(p=>p.slug.startsWith('docs/'));
const downloadsPage=guidePages.find(p=>p.slug==='downloads');
const componentsOverview=sourceMap.get('docs/components');
referenceTargets.set('docs/components',{slug:'components',anchor:'using-components',fragments:Object.fromEntries(componentsOverview.sections.map(s=>[slugify(s.title),slugify(s.title)]))});
referenceTargets.set('examples',{slug:'demos',anchor:'interface-examples',fragments:Object.fromEntries(showcase.sections.map(s=>[slugify(s.title),slugify(s.title)]))});
export function canonicalReference(slug,fragment=''){
 const r=referenceTargets.get(slug);
 if(!r)return {slug,fragment};
 return {slug:r.slug,fragment:fragment?(r.fragments[fragment]||fragment):r.anchor};
}
const previewGroups = [
  ['Navigation and workflows', ['navigation', 'tabs', 'segmented', 'pagination', 'stepper', 'topbar', 'dashboard-sidebar', 'quick-actions']],
  ['Cards and expandable content', ['card', 'panel', 'disclosure']],
  ['Overlays and notifications', ['dialogs', 'popovers', 'drawer', 'dropdown', 'tooltip', 'toast', 'command-palette']],
  ['Tables, metrics and charts', ['tables', 'kpi-cards', 'statistic-cards', 'indicators', 'progress-rings', 'sparklines']],
  ['Page and workspace layouts', ['app-shell', 'page-header', 'split-workspace', 'widget-grid']],
  ['Forms and input', ['buttons', 'text-inputs', 'selection', 'special-inputs', 'form-validation', 'chips']],
  ['Images and media', ['media']]
];
// Use more than one reference example where each shows a distinct control or media type.
const previewSelections = {
  navigation: ['Horizontal navigation', 'Vertical navigation', 'Mega navigation', 'Single-list responsive navigation'],
  selection: ['Selection', 'Choice controls', 'Native range'],
  'special-inputs': ['Specialized inputs', 'Local file and color'],
  media: ['Responsive image', 'Native video', 'Native audio']
};
const showcaseSections=previewGroups.map(([title,slugs])=>{
 const topics=slugs.map(slug=>{
  const source=sourceMap.get('docs/'+slug);
  const live=source.sections.flatMap(section=>section.examples).filter(example=>example.html&&!example.frame);
  const labels=previewSelections[slug];
  const examples=labels?live.filter(example=>labels.includes(example.label)):live.slice(0,1);
  return {source,examples};
 });
 return section(title,'',[],{topics});
});
export const componentShowcase=page('components','Components','Find a native or optional component, try the live preview, and open its implementation reference.',showcaseSections,{
 componentShowcase:true,overview:componentsOverview.sections,
 stylesheets:[...new Set(showcaseSections.flatMap(s=>s.topics.flatMap(({source})=>source.stylesheets||[])))]
});
const demosPage={...demoGallery,sections:[...demoGallery.sections,section('Interface examples','<p>Smaller interface compositions complement the complete standalone applications. Each uses the existing framework and includes its source.</p>'),...showcase.sections]};
export const pages=[home,...docPages,componentShowcase,demosPage,laboratory,downloadsPage];
const canonicalMap=new Map(pages.map(p=>[p.slug,p]));
// Keep focused legacy topic URLs as canonical-linked compatibility views.
// This preserves direct fragment links and no-script access while the
// sidebar, search, index and internal links expose only consolidated guides.
export const legacyPages=[...sourcePages,showcase].filter(p=>!canonicalMap.has(p.slug)).map(p=>{
 const target=referenceTargets.get(p.slug);
 if(!target)throw Error('Orphan reference '+p.slug);
 const guide=canonicalMap.get(target.slug);
 return {...p,legacy:true,originGroup:p.group,canonicalSlug:target.slug,canonicalAnchor:target.anchor,group:guide.group||p.group,implementation:status(p)};
});
export const allPages=[...pages,...legacyPages,...demos,...journalPages,customizerPage];
export const topLinks=[['Documentation','docs/introduction'],['Components','components'],['Demos','demos'],['Theme Customizer','customizer'],['Downloads','downloads']];
