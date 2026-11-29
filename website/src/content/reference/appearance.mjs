import {iconGroups,icons,menuIcon,staticSparkline,profiles,configDetails,titleCase,framework,expressivePalettes,oklch,paletteRoles,section,example,snippet,drawerFallback,page,doc,componentDoc,notice,table,mono} from './authoring.mjs';
const groups=[];
const group=(title,pages)=>{groups.push({title,pages});return pages;};
group('Configuration',[
 doc('configuration','Configuration overview',`${profiles.length} independent, inheritable contextual properties, including optional material.`,[
  section('Sitewide and local settings','<p>Use one value per contextual attribute. Omission and unrecognized values preserve the inherited/default behavior; explicit default restores the applicable defaults where supported. Use the header Appearance menu for quick settings, or open the <a href="{{base}}customizer/">Theme Customizer</a> to define, save and export custom appearance across the documentation and standalone demos.</p>',[example('Nested independent contexts',`<section class="card stack" data-theme="dark" data-palette="ocean">\n  <h3>Ocean / dark</h3>\n  <article class="card stack" data-theme="light" data-density="compact">\n    <p>Light, compact, still Ocean.</p>\n    <button type="button">Continue</button>\n  </article>\n</section>`)]),
  section('Contextual attributes',table(['Attribute','Role'],profiles.map(p=>[mono('data-'+p.key),configDetails[p.key].description])))
 ]),
 ...profiles.map(p=>{const d=configDetails[p.key];const values=d.values;return doc(p.key,p.label,d.description,[
  section('Supported values',table(['Value','Behavior'],values.map(([v,desc])=>[mono(v),desc]))),
  section('Live examples','<p>The first example inherits every sitewide setting. Each subsequent comparison overrides only the attribute being explained. Other settings still inherit from the page.</p>',[example('Current site appearance',`<section class="card stack">\n  <h3>Inherited appearance</h3>\n  <p>Changes with the website Appearance menu.</p>\n  <button type="button">Try button</button>\n</section>`),...values.map(([v])=>example(titleValue(v),`<section class="card stack" data-${p.key}="${v}">\n  <h3>${titleValue(v)} ${p.label.toLowerCase()}</h3>\n  <p>Context-aware native content.</p>\n  <button type="button">Continue</button>\n</section>`))]),
  ...(p.key==='shadow'?[section('Compare elevation','<p>All four cards use the same structure, dimensions and palette. Only their outer shadow changes. Flat panels do not acquire a shadow, and focus indicators remain independent.</p>',[example('Shadow levels',`<div class="grid">
  <article class="card" data-shadow="none"><h3>None</h3><p>Flat surface.</p></article>
  <article class="card" data-shadow="subtle"><h3>Subtle</h3><p>Light elevation.</p></article>
  <article class="card" data-shadow="default"><h3>Default</h3><p>Original elevation.</p></article>
  <article class="card" data-shadow="strong"><h3>Strong</h3><p>Prominent elevation.</p></article>
</div>`),example('Nested reset',`<section class="panel stack" data-shadow="none">
  <article class="card"><h3>Inherited none</h3><p>Flat card.</p></article>
  <article class="card" data-shadow="default"><h3>Default restored</h3><p>Local elevation.</p></article>
</section>`)])]:[]),
  ...(p.key==='palette'?[section('Natural — functional color foundation','<p>Default/Natural is the maintained functional color foundation. White page, card, panel, header and field surfaces in light mode; near-black page and slightly raised neutral surfaces in dark mode. Softer dark borders preserve structural clarity; keyboard focus remains distinct. Neutral borders and text remain independent of the yellow primary accent. Color follows function, not a 60/30/10 quota.</p>',[example('Natural color hierarchy',`<section class="card stack" data-palette="natural">
  <h3>Workspace settings</h3>
  <p>White structural surfaces, neutral borders, accent actions.</p>
  <section class="panel stack">
    <label class="stack">Project name<input value="UIBMS"></label>
    <label><input type="checkbox" checked> Notifications</label>
    <div class="cluster">
      <button type="button">Save settings</button>
      <button type="button" data-variant="secondary">Cancel</button>
      <button type="button" data-variant="flat">More options</button>
    </div>
    <p><a href="#natural-reference">Read the guide</a></p>
    <small id="natural-reference">The accent ink is darker where contrast requires it.</small>
  </section>
</section>`)]),section('Expressive OKLCH collection','<p>Five retained experimental palette identities. Select a palette in Appearance or the Theme Customizer to explore it. The original triplets remain available without prescribing any proportions of the screen. The alternate scheme exchanges the main and secondary colors. All buttons use the same derived interaction rules; the third color is optional complementary emphasis. The optional stylesheet is separate from the released core and full bundles.</p>',expressivePalettes.map(p=>expressiveExample(p)))]:[]),
  section('Inheritance and limits',`<p>${d.note}</p>`)
 ]);})
]);
function expressiveExample(p){
  const colors=p.colors.map(oklch);
  return example(p.name+' / original '+p.scheme+' scheme',`<section class="stack" data-palette="${p.id}" data-theme="${p.scheme}" style="padding:var(--space);border-radius:var(--radius)">
  <h3>${p.name}</h3>
  <p>${p.description}</p>
  <div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));min-block-size:3rem;border:var(--border-width) solid var(--color-border);border-radius:var(--radius);overflow:hidden">
    <div style="background:var(--color-main);color:var(--color-on-main);display:grid;place-items:center;font-size:.75em">Main</div>
    <div style="background:var(--color-secondary);color:var(--color-on-secondary);display:grid;place-items:center;font-size:.75em">Accent</div>
    <div style="background:var(--color-loud);color:var(--color-on-loud);display:grid;place-items:center;font-size:.75em">Complement</div>
  </div>
  <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,10rem),1fr));gap:calc(var(--space)*.75)">
    <div class="stack" style="background:var(--color-secondary);color:var(--color-on-secondary);padding:var(--space);border-radius:var(--radius)">
      <small>Workspace</small>
      <strong style="font-size:1.5em">84%</strong>
      <div style="background:var(--color-loud);color:var(--color-on-loud);padding:.4em;border-radius:var(--radius)">Performance</div>
    </div>
    <div class="panel stack">
      <strong>Make it happen.</strong>
      <p>Try the button: subtle hover, loud press.</p>
      <button type="button">Continue</button>
    </div>
  </div>
  <small>Dominant: ${colors[0]}</small>
  <small>Secondary: ${colors[1]}</small>
  <small>Loud: ${colors[2]}</small>
</section>`);
}
function titleValue(v){return titleCase(v);}
group('Effects & materials',[
 doc('individual-effects','Individual effects',`Explicit, independent visual behavior through ${framework.effectAttributes.length} feature attributes.`,[
  section('Composition rules','<p>Individual feature attributes accept space-separated words, not comma-separated values. Order does not determine precedence. Unknown words are ignored; empty/unknown-only requests preserve applicable defaults. Where supported, none suppresses the optional effect for that attribute. Default plus an explicit compatible request retains applicable default feedback.</p>',[example('Compose hover, press and focus',`<button type="button" data-hover="lift glow" data-active="press" data-focus="glow">\n  Continue\n</button>`),example('Disable optional hover only',`<button type="button" data-hover="none">\n  Native focus and activation remain\n</button>`)]),
  section('Accessibility preferences','<p>Preferences override optional motion and decorative effects. A reduced-motion preference suppresses framework translations, transitions and scroll animations. Explicit none in a contextual effects profile has different semantics from an individual none.</p>')
 ]),
 doc('materials','Materials','CSS-inspired material surfaces: glass, frosted, metallic and matte.',[
  section('Supported materials','<p>Materials currently apply to div, section, article, aside, header, footer, main, nav, figure and dialog. They are not a replacement for native button/input styling. Choose exactly one material; none or competing recognized materials leave the underlying surface intact. Existing solid surfaces need no effect.</p>', ['glass','frosted','metallic','matte'].map(v=>example(titleValue(v),`<article class="card stack" data-effect="${v}">\n  <h3>${titleValue(v)} surface</h3>\n  <p>Context-aware color, depth and geometry.</p>\n  <button type="button">Continue</button>\n</article>`))),
  section('Optical limits',table(['Material','Implementation'],[['glass','98% surface tint; 12px backdrop blur and 130% saturation when supported; inset highlights.'],['frosted','99% surface tint; 18px blur and 110% saturation when supported.'],['metallic','Directional inset highlights, not actual reflection.'],['matte','Subtle opaque background and no decorative shadow.']])),
  section('Preferences and fallback','<p>Without backdrop-filter, glass and frosted fall back to opaque surfaces. Forced colors, higher contrast and reduced-transparency preferences suppress blur and decorative depth. These are CSS appearances, not physically rendered glass, mirror or silicone. Elastic Mirror is experimental research only.</p>')
 ]),
 doc('hover','Hover effects','Fine-pointer hover lift and decorative glow.',[
  section('Hover values','<p>Lift uses negative --motion-distance; glow adds a halo to the local depth channel. Explicit lift/glow replace the optional native hover default unless default is included. Hover effects run only with hover and fine-pointer capability.</p>',[example('Hover options',`<div class="cluster">\n  <button type="button" data-hover="lift">Lift</button>\n  <button type="button" data-hover="glow">Glow</button>\n  <button type="button" data-hover="lift glow">Lift + glow</button>\n  <button type="button" data-hover="default glow">Default + glow</button>\n  <button type="button" data-hover="none">None</button>\n</div>`)]),
  section('Accessibility','<p>Do not reveal essential information only on hover. Touch users must retain native activation and keyboard users retain focus. Reduced motion disables framework translation.</p>')
 ]),
 doc('active','Activation effects','Explicit pressed feedback through data-active.',[
  section('Press','<p>Press translates downward by half the motion-distance token; it takes precedence over explicit hover translation while active. Native buttons otherwise use the profile press. Individual none suppresses optional press translation, not essential native state feedback.</p>',[example('Press the controls',`<div class="cluster">\n  <button type="button" data-active="press">Press</button>\n  <button type="button" data-active="none">None</button>\n  <button type="button" data-hover="lift" data-active="press">Lift then press</button>\n</div>`)]),
  section('Target geometry','<p>Translation rather than scale avoids reducing the actual control dimensions. Application pointer handling and accessible target placement still matter.</p>')
 ]),
 doc('focus','Focus effects','Optional decorative halo without replacing essential focus-visible outline.',[
  section('Glow','<p>Use Tab to reach the button and observe the native focus-visible outline plus decorative halo. None disables the optional feature only.</p>',[example('Keyboard focus',`<div class="cluster">\n  <button type="button" data-focus="glow">Tab to me</button>\n  <button type="button" data-focus="none">Outline only</button>\n</div>`)]),
  section('Accessibility','<p>Forced-color and higher-contrast preferences suppress the decorative halo. Never remove the required focus indication just because a glow is available.</p>')
 ]),
 doc('entrance','Entrance effects','Native dialog and popover opening effects.',[
  section('Fade and rise','<p>Fade animates decorative edge illumination, not content opacity. Rise moves the overlay by the motion-distance token. The opening transition uses @starting-style and native overlay state.</p>',[example('Open animated popover',`<button type="button" popovertarget="enter-pop">Open popover</button>\n<div id="enter-pop" popover data-entrance="fade rise">\n  <h3>Welcome</h3>\n  <p>Opening effects retain readable content.</p>\n  <button type="button" popovertarget="enter-pop" popovertargetaction="hide">Close</button>\n</div>`)]),
  section('Applicability','<p>Only native dialog and popover lifecycle is implemented. This is not a generic page-load animation system. Unsupported starting-style or reduced motion leaves normal opening behavior.</p>')
 ]),
 doc('exit','Exit effects','Native overlay closing with optional discrete transitions.',[
  section('Fade and rise','<p>Exit supports fade (edge light) and rise (movement). Animated closing requires overlay:auto and transition-behavior:allow-discrete support. Closing surfaces become pointer-inert during the transition.</p>',[example('Close an animated dialog',`<button type="button" id="open-exit-dialog" commandfor="exit-dialog" command="show-modal">Open dialog</button>\n<dialog id="exit-dialog" data-entrance="rise" data-exit="fade rise" aria-labelledby="exit-title">\n  <h3 id="exit-title">Close to see exit</h3>\n  <form method="dialog">\n    <button>Close</button>\n  </form>\n</dialog>`,{scripts:[{lang:'javascript',code:'// Optional compatibility fallback for browsers without native commands.\nconst dialog = document.getElementById("exit-dialog");\nconst trigger = document.getElementById("open-exit-dialog");\nif (!("commandForElement" in trigger && "command" in trigger)) {\n  trigger.addEventListener("click", () => dialog.showModal());\n}'}],run:'dialog:exit-dialog:open-exit-dialog'})]),
  section('Fallback','<p>Without discrete overlay support the overlay closes normally. Reduced motion disables the optional transition; essential dismissal remains native.</p>')
 ]),
 doc('scroll','Scroll effects','Feature-detected native view and document scroll timelines.',[
  section('Reveal, parallax and progress','<p>Reveal moves a small distance during entry. Parallax moves through a small range over the view timeline. Progress draws a decorative 2px document-scroll line; it is not an accessible task progressbar. Reveal wins over parallax when both are specified, while progress can coexist.</p>',[example('Scroll this page',`<article class="card" data-scroll="reveal progress">\n  <h3>Reveal and document progress</h3>\n  <p>Scroll down and up to see the subtle native effect.</p>\n</article>\n<section class="card" data-scroll="parallax">\n  <h3>Parallax</h3>\n  <p>Small, content-preserving movement.</p>\n</section>`)]),
  section('Constraints','<p>Eligible content containers are div, section, article, aside, header, footer, main, nav and figure, excluding hidden content, popovers and visually-hidden recipients. Focus within suppresses scroll motion; reduced motion disables scroll animations. The feature is guarded by @supports for animation timeline and range syntax.</p>'),
  section('Native scroll behavior','<p>Default smooth navigation uses native scroll-behavior; effects none and reduced motion restore auto. Scrollbars are styled through native scrollbar-color. There is no scroll hijacking, custom physics, or global snapping.</p>')
 ])
]);
export {groups};
