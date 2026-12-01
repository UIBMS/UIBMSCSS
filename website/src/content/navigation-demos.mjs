import {asset,esc,href} from '../lib/config.mjs';
import {menuIcon} from '../lib/menu-icon.mjs';

// One catalogue supplies the three complete applications, their destinations,
// and the demo gallery. The navigation module owns the responsive lifecycle.
const variants=[
  {
    variant:'horizontal',title:'Horizontal navigation',brand:'UIBMS Studio',
    description:'A complete product website with nested dropdowns, real section links and a responsive navigation drawer.',
    features:['Native horizontal navigation','Nested disclosure groups','Single-list mobile drawer','Shared appearance profiles'],
    intro:'Build expressive interfaces with a smaller, native vocabulary.',
    sections:[
      ['overview','Build with confidence','A semantic foundation for interfaces, from the first heading to a complete application.'],
      ['framework','CSS framework','Compose native elements, contextual design tokens and intrinsic layouts.'],
      ['studio','Animation Studio','Explore motion and interaction as progressive enhancements to native content.'],
      ['solutions','Solutions','Create websites, dashboards and component libraries with one visual language.'],
      ['guides','Guides','Learn how to build, customize and adopt the framework.'],
      ['examples','Examples','Explore complete standalone interfaces and their reference markup.'],
      ['support','Support','Find the implementation reference, downloads and contributor guidance.']
    ],
    groups:[['Products',['framework','studio',['More',['solutions']]]],['Resources',['guides',['Explore',['examples']]]],'support']
  },
  {
    variant:'vertical',title:'Vertical navigation',brand:'UIBMS Workspace',
    description:'A responsive workspace with hierarchical sidebar navigation, active destinations and a native mobile drawer.',
    features:['Recursive expandable sidebar','Native current-location state','Responsive drawer','Shared dashboard components'],
    intro:'A clear overview of your workspace, projects and reporting.',
    sections:[
      ['overview','Workspace overview','Review a small, illustrative operations workspace.'],
      ['projects','Projects','Organize active work and keep the next action visible.'],
      ['reports','Reports','Review delivery progress and project status.'],
      ['team','Team','Keep project ownership and team information organized.'],
      ['settings','Settings','Use the shared Appearance settings to customize this workspace.'],
      ['help','Help and resources','Read the navigation implementation and explore other demos.']
    ],
    groups:[['Management',['projects',['Reporting',['reports']],'team']],['Workspace',['settings','help']]]
  },
  {
    variant:'mega',title:'Mega navigation',brand:'UIBMS Library',
    description:'A full product catalogue with multicolumn rich navigation, grouped destinations, imagery and featured content.',
    features:['Intrinsic multicolumn panels','Rich cards, imagery and descriptions','Native nested groups','Responsive single-list drawer'],
    intro:'Explore the framework, application patterns and the resources that bring them together.',
    sections:[
      ['overview','Explore the library','A collection of native interface patterns and complete working demos.'],
      ['framework','CSS framework','Start with semantic HTML and the standard framework distributions.'],
      ['studio','Motion and materials','Explore contextual effects and optional optical enhancements.'],
      ['workspace','Application patterns','Compose dashboards, navigation, forms and tables.'],
      ['guides','Developer guides','Understand the design tokens, cascade and geometry principles.'],
      ['examples','Live examples','Find a component or open a standalone demonstration.'],
      ['support','Support and downloads','Find installation guidance and current distributions.'],
      ['featured','Featured: responsive interfaces','Explore a complete blog masthead, workspace and responsive navigation system.']
    ]
  }
];

export const navigationDemos=variants.map(({variant,title,description,features})=>({
  slug:'demos/navigation-'+variant,title,description,features,
  variant,kind:'application',standalone:true,sections:[],
  documentation:'docs/navigation',entry:'navigation-demo',appearance:true,
  stylesheets:['components/navigation.css','components/drawer.css','icons/menu.css']
}));

const destination=(model,id)=>model.sections.find(section=>section[0]===id);
const link=(model,id,current=false)=>{
  const [,title]=destination(model,id);
  return '<a href="#'+id+'"'+(current?' aria-current="location"':'')+'>'+esc(title)+'</a>';
};
const listItems=(model,items,top=false)=>items.map(item=>typeof item==='string'
  ?'<li>'+link(model,item)+'</li>'
  :'<li><details'+(top?' name="navigation-demo-groups"':'')+'><summary>'+esc(item[0])+'</summary><ul>'+listItems(model,item[1])+'</ul></details></li>'
).join('');
const group=(model,title,items)=>'<section><h2>'+esc(title)+'</h2><ul>'+listItems(model,items)+'</ul></section>';

function megaItems(base,model){
  return '<li><details name="navigation-demo-groups"><summary>Explore products</summary><div class="grid">'+
    group(model,'Products',['framework','studio',['Applications',['workspace']]])+
    group(model,'Resources',['guides','examples','support'])+
    '<article class="card stack"><img src="'+asset(base,'engines/landscape.svg')+'" alt="" width="900" height="800"><small>Featured collection</small><h2>Responsive interfaces</h2><p>Bring native navigation, contextual geometry and real application layouts together.</p>'+link(model,'featured')+'</article>'+
    '</div></details></li>';
}

function navigation(base,model){
  return '<nav class="nav-'+model.variant+'" id="navigation-demo-primary" aria-label="'+esc(model.title)+'">'+
    '<button type="button" commandfor="navigation-demo-drawer" command="show-modal" aria-haspopup="dialog" aria-controls="navigation-demo-drawer" data-variant="flat" aria-label="Menu" hidden>'+menuIcon()+'</button>'+
    '<ul id="navigation-demo-list"><li>'+link(model,'overview',true)+'</li>'+
    (model.variant==='mega'?megaItems(base,model):listItems(model,model.groups,true))+
    '</ul></nav>';
}

const drawer=()=>'<dialog class="drawer" id="navigation-demo-drawer" aria-labelledby="navigation-demo-drawer-title" closedby="any">'+
  '<header class="cluster"><h2 id="navigation-demo-drawer-title">Navigation</h2><form method="dialog"><button type="submit" data-variant="flat" aria-label="Close" autofocus>'+menuIcon(true)+'</button></form></header>'+
  '<nav class="nav-vertical" aria-label="Mobile navigation"></nav></dialog>';

const resources={
  framework:['docs/quick-start','Read the quick start'],
  studio:['docs/effects','Explore effects'],
  solutions:['demos','Explore applications'],
  guides:['docs/architecture','Read the architecture'],
  examples:['components','Browse components'],
  support:['downloads','Get the framework'],
  projects:['demos/admin','Open the administration demo'],
  reports:['docs/metrics','Explore metrics'],
  team:['demos/admin','Open the workspace'],
  settings:['customizer','Open the Theme Customizer'],
  help:['docs/navigation','Read the navigation reference'],
  workspace:['demos/admin','Open the workspace'],
  featured:['demos/blog','Open the editorial blog']
};

function renderContent(base,model){
  return '<div id="navigation-demo-content" class="stack">'+
    '<section id="overview" class="card stack" tabindex="-1"><small>UIBMSCSS · Standalone demo</small><h1>'+esc(model.sections[0][1])+'</h1><p class="lead">'+esc(model.intro)+'</p><p>'+esc(model.sections[0][2])+'</p><div class="cluster"><a href="#'+model.sections[1][0]+'">Explore '+esc(model.sections[1][1])+'</a><a href="'+href(base,'docs/navigation')+'">Implementation reference</a></div></section>'+
    (model.variant==='vertical'?'<div class="grid"><article class="panel stack"><small>Active projects</small><h2>8</h2><progress value="8" max="12" aria-label="8 active projects of 12"></progress></article><article class="panel stack"><small>Completed</small><h2>4</h2><meter value="4" max="12" aria-label="4 completed projects of 12"></meter></article><article class="panel stack"><small>Next review</small><h2>Friday</h2><a href="#reports">View reports</a></article></div>':'')+
    '<div class="grid">'+model.sections.slice(1).map(([id,title,description])=>{
      const [route,label]=resources[id];
      return '<section class="card stack" id="'+id+'" tabindex="-1"><h2>'+esc(title)+'</h2><p>'+esc(description)+'</p><a href="'+href(base,route)+'">'+esc(label)+'</a></section>';
    }).join('')+'</div></div>';
}

export function renderNavigationDemo(base,page,appearance){
  const model=variants.find(item=>item.variant===page.variant);
  if(!model)throw Error('Unknown navigation demo '+page.variant);
  const nav=navigation(base,model),vertical=model.variant==='vertical';
  return '<a class="visually-hidden" href="#navigation-demo-main">Skip to content</a>'+
    '<header id="navigation-demo-header"><div class="container stack"><div class="cluster" id="navigation-demo-brand-row">'+
    '<a id="navigation-demo-brand" href="'+href(base,'demos')+'"><img src="'+asset(base,'assets/brand.svg')+'" width="32" height="32" alt=""> <strong>'+esc(model.brand)+'</strong></a>'+
    '<div class="cluster"><a href="'+href(base,'demos')+'">All demos</a>'+appearance+'</div></div>'+
    (vertical?'':nav)+'</div></header>'+drawer()+
    '<main id="navigation-demo-main" class="container '+(vertical?'sidebar':'stack')+'" tabindex="-1">'+
    (vertical?'<aside class="panel">'+nav+'</aside>':'')+renderContent(base,model)+'</main>'+
    '<footer id="navigation-demo-footer" class="container stack"><p><small>Explore all three navigation patterns. These demos use sample content and the same shared navigation component.</small></p><nav aria-label="Navigation demonstrations"><ul class="cluster">'+
    navigationDemos.map(d=>'<li><a href="'+href(base,d.slug)+'"'+(d.slug===page.slug?' aria-current="page"':'')+'>'+esc(d.title)+'</a></li>').join('')+
    '</ul></nav><a href="'+href(base,'demos')+'">All demos</a></footer>';
}
