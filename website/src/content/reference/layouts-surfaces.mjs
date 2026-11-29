import {iconGroups,icons,menuIcon,staticSparkline,profiles,configDetails,titleCase,framework,expressivePalettes,oklch,paletteRoles,section,example,snippet,drawerFallback,page,doc,componentDoc,notice,table,mono} from './authoring.mjs';
const groups=[];
const group=(title,pages)=>{groups.push({title,pages});return pages;};
const layoutData=[
 ['grid','Adaptive grid','Auto-fit columns with a minimum of min(100%,16rem). Items share available space; narrow screens collapse naturally.',`<div class="grid">\n  <article class="card">Project A</article>\n  <article class="card">Project B</article>\n  <article class="card">Project C</article>\n</div>`],
 ['flex','Flexible content','Wrapped flex children use flex:1 1 auto and consume available space.',`<div class="flex">\n  <article class="card">Short</article>\n  <article class="card">Longer content</article>\n  <article class="card">Medium</article>\n</div>`],
 ['stack','Vertical flow','Flex column with contextual gap and reset direct-child block margins.',`<article class="card stack">\n  <h3>Account details</h3>\n  <p>Consistent vertical flow.</p>\n  <button type="button">Continue</button>\n</article>`],
 ['cluster','Wrapping group','Wrapping horizontal flex with centered cross-axis alignment; children do not grow to fill remaining width.',`<div class="cluster">\n  <button type="button">Save</button>\n  <button type="button">Publish</button>\n  <a href="#basic-usage">Read more</a>\n</div>`],
 ['sidebar','Adaptive sidebar','Use two direct content regions. The first has a 14rem flex basis; subsequent content grows with a 50% basis and wraps when space is constrained.',`<div class="sidebar">\n  <aside class="panel">\n    <h3>Navigation</h3>\n    <p>First region</p>\n  </aside>\n  <section class="card">\n    <h3>Content</h3>\n    <p>Second region grows.</p>\n  </section>\n</div>`],
 ['split','Coordinated regions','Wrapped flex children use an 18rem basis and grow equally.',`<div class="split">\n  <article class="card"><h3>Plan</h3><p>First region.</p></article>\n  <article class="card"><h3>Build</h3><p>Second region.</p></article>\n</div>`],
 ['center','Centered content','Uses grid when standalone; can combine with an applicable primary layout and sets place-content and place-items.',`<div class="panel center" style="min-block-size: 10rem;">\n  <p>Centered content.</p>\n</div>`],
 ['container','Content width','100% inline size, max 72rem, auto inline margins and contextual horizontal padding.',`<div class="container">\n  <article class="card">A centered content region.</article>\n</div>`]
];
group('Layouts',[
 doc('layouts','Layout patterns','Eight intrinsic layout classes, with no imposed wrapper structure.',[
  section('Choose one primary layout','<p>Grid, flex, stack, cluster, sidebar and split are mutually exclusive on the same element. Multiple competing primary layouts suppress the conflicting primary rules. Center and container can be used where their responsibilities are compatible. Hidden elements, closed dialogs and closed popovers stay hidden.</p>',[example('Compose patterns',`<div class="grid">\n  <article class="card stack">\n    <h3>One</h3>\n    <p>Vertical flow within an adaptive grid.</p>\n  </article>\n  <article class="card stack">\n    <h3>Two</h3>\n    <p>Independent content.</p>\n  </article>\n</div>`)]),
  section('Catalog',table(['Class','Purpose'],layoutData.map(([v,t,d])=>[mono(v),d])))
 ]),
 ...layoutData.map(([v,t,d,html])=>doc(v,v,t,[section('Basic usage',`<p>${d} The gap follows the contextual --space token.</p>`,[example(t,html)]),section('Composition','<p>Use semantic elements as appropriate. Do not combine competing primary layouts on the same element. Nested layouts, surface classes and ordinary developer CSS are allowed. Native source order remains the reading and keyboard order.</p>')]))
]);
const styleData=[
 ['card','Self-contained surface','Surface color, text, border, contextual padding, twice the base radius and a shadow.',`<article class="card">\n  <h3>Project card</h3>\n  <p>A self-contained content surface.</p>\n  <button type="button">Open project</button>\n</article>`],
 ['panel','Structured surface','Panel surface, text, border, contextual padding and twice the base radius; no card shadow. Natural uses the same neutral surface as cards.',`<section class="panel">\n  <h3>System information</h3>\n  <p>A restrained interface surface.</p>\n</section>`],
 ['lead','Introductory text','1.125em font size, contextual line height and reading-width constraint.',`<p class="lead">Build professional interfaces using native HTML and a minimal, predictable design system.</p>\n<p>Ordinary supporting text uses the normal body scale.</p>`],
 ['truncate','Single-line truncation','Ellipsis when the element is constrained and does not contain focus. Full text is restored while focused.',`<p class="truncate" tabindex="0" style="max-inline-size: 15rem;">A long project title that can be read in full when the element receives focus.</p>\n<details>\n  <summary>Read the complete title</summary>\n  <p>A long project title that can be read in full when the element receives focus.</p>\n</details>`],
 ['visually-hidden','Accessible hidden content','One-pixel clipped content stays in the accessibility tree; focus within reveals it.',`<button type="button">\n  + <span class="visually-hidden">Add project</span>\n</button>\n<p>Tab to the link to reveal it:</p>\n<a class="visually-hidden" href="#basic-usage">Skip to basic usage</a>`]
];
group('Styling',[
 doc('styling','Styling patterns','Five optional reusable styling classes.',[
  section('Purpose','<p>Styling classes express reusable intent, not arbitrary CSS declarations. Card and panel conflict on the same element and neither surface rule applies in that case. The text classes are independent where their responsibilities make sense.</p>',[example('Surface comparison',`<div class="split">\n  <article class="card">Card surface with shadow</article>\n  <section class="panel">Panel surface without shadow</section>\n</div>`)]),
  section('Catalog',table(['Class','Purpose'],styleData.map(([v,t,d])=>[mono(v),d])))
 ]),
 ...styleData.map(([v,t,d,html])=>doc(v,v,t,[section('Basic usage',`<p>${d}</p>`,[example(t,html)]),section('Usage notes',`<p>${v==='card'||v==='panel'?'Use card or panel, not both. Compose the surface with a compatible layout class. The element remains semantic HTML.':v==='truncate'?'Use only when content can be constrained. Important text needs an explicit accessible means to read the complete value; the visual ellipsis does not replace that requirement.':v==='visually-hidden'?'Do not use for hiding sensitive information or removing controls from the accessibility tree. Use the native hidden attribute for content that should be hidden from everyone.': 'Use for introductory prose; do not replace heading semantics or treat this as a general font-size utility.'}</p>`) ]))
]);
export {groups};
