import {iconGroups,icons,menuIcon,staticSparkline,profiles,configDetails,titleCase,framework,expressivePalettes,oklch,paletteRoles,section,example,snippet,drawerFallback,page,doc,componentDoc,notice,table,mono} from './authoring.mjs';
const groups=[];
const group=(title,pages)=>{groups.push({title,pages});return pages;};
group('Foundation',[
 doc('architecture','Architecture','Responsibility-based native CSS architecture.',[
  section('Separation of concerns',table(['Mechanism','Responsibility'],[['Semantic HTML','Content and native behavior'],['Classes','Reusable layout and styling'],['Contextual data attributes','Inherited configuration'],['Individual data attributes','Explicit visual effects'],['Custom properties','Meaningful design values'],['Pseudo-classes','Native interaction states']])),
  section('Contextual component markup','<p>First use the native element defaults. Add a meaningful component class only when a distinct reusable pattern is needed, and keep compatible surface or layout classes when they provide a real benefit. Use native direct children and contextual nesting instead of child-specific classes. Scope selectors narrowly and keep specificity low. The following project-summary class is application CSS, not a new UIBMS class.</p>',[
    snippet('Native component structure',`<article class="card project-summary">
  <header><h2>Projects</h2></header>
  <p>12 active projects</p>
  <footer><small>Updated today</small></footer>
</article>`),
    snippet('Contextual application CSS',`:where(.project-summary) {
  display: grid;
  gap: var(--space);

  & > :where(header) > :where(h2) {
    margin: 0;
  }
  & > :where(footer) {
    color: var(--color-text-muted);
  }
}`,'css')
  ]),
  section('Mathematically derived contextual geometry','<p>GEO-002 is an approved engineering principle. Derive related sizes from existing typography, density, shape, border and target-size tokens. Use native logical CSS, intrinsic layouts and bounded math instead of independent magic numbers. A shared inset corner has radius max(0, outer radius - padding - border); a shape-safe text rail uses max(normal padding, outer radius - border) on the relevant logical side. Compact density never places text inside the rounded cap. Structural frames may retain a concentric inset; the text-bearing children establish their own rail. Padded surfaces provide a common logical text edge; explicit grids and clusters own their spacing, and stacked field labels and metric groups use line-height-bounded gaps. Keep native controls and accessible hit areas intact, respect explicit overrides, and use ordinary CSS fallbacks. This is not a new class system or geometry runtime.</p>',[
    example('Project notes at two densities',`<div class="grid" data-shape="organic">
  <details open data-density="compact">
    <summary>Compact</summary>
    <label class="stack">Project notes
      <textarea rows="4" placeholder="Add a note…"></textarea>
    </label>
  </details>
  <details open data-density="spacious">
    <summary>Spacious</summary>
    <label class="stack">Project notes
      <textarea rows="4" placeholder="Add a note…"></textarea>
    </label>
  </details>
</div>`),
    example('Shape-safe content rail at compact density',`<article class="card stack" data-shape="organic" data-density="compact">
  <h3>Workspace information</h3>
  <p>Every wrapped line stays inside the same tangent-safe rail, even at compact density. The heading and body follow the same shape.</p>
  <label class="stack">Workspace name<input value="UIBMS"></label>
</article>`),
    snippet('Shape-safe inline inset',`:where(.card, .panel) {
  --_uibms-surface-radius: calc(var(--radius) * 2);
  padding-block: var(--space);
  padding-inline: max(var(--space),
    calc(var(--_uibms-surface-radius) - var(--border-width)));
}`,'css'),
    snippet('Concentric corner relationship',`:where(details) {
  --_uibms-disclosure-padding: calc(var(--space) * 0.75);
  --_uibms-disclosure-inline-padding: max(var(--_uibms-disclosure-padding),
    calc(var(--radius) - var(--border-width)));
  --_uibms-disclosure-inner-radius: max(0px,
    calc(var(--radius) - max(var(--_uibms-disclosure-padding), var(--_uibms-disclosure-inline-padding)) - var(--border-width)));
  padding: var(--_uibms-disclosure-padding);
  padding-inline: var(--_uibms-disclosure-inline-padding);
}
:where(details > summary) {
  border-radius: var(--_uibms-disclosure-inner-radius, var(--radius));
}`,'css')
  ]),
  section('Source structure','<p>The maintained source is in src/. The distribution packager assembles native imports, preserving the CSS cascade. Generated bundles are not edited manually.</p>',[snippet('Source entry excerpt','@layer reset, defaults, configuration, features, preferences;\n@layer defaults.contexts;\n@import url("reset/reset.css");\n@import url("tokens/colors.css");','css')]),
  section('Scoped adoption','<p>The optional scope marker is data-uibms (presence only). Scoping limits selector matching, not every possible interaction with the host cascade.</p>')
 ]),
 doc('cascade','Cascade layers','A predictable, low-specificity native cascade.',[
  section('Layer order',table(['Layer','Purpose'],[['reset','Minimal box sizing and form font reset'],['defaults','Design tokens, native element styling and optional default interaction feedback'],['configuration','Contextual profiles and palettes'],['features','Explicit class patterns and requested effects'],['preferences','User preference adjustments and accessibility-sensitive fallbacks']]),[snippet('Layer declaration','@layer reset, defaults, configuration, features, preferences;\n@layer defaults.contexts;','css')]),
  section('Ordinary CSS overrides','<p>Normal unlayered author rules can override layered UIBMS rules. Most framework selectors use :where() to deliberately reduce specificity. Avoid treating priority as a reason to add unnecessary !important declarations.</p>',[snippet('Application CSS','button { border-radius: 0; }','css')]),
  section('Contexts sublayer','<p>defaults.contexts establishes foreground/background and contextual typography below the rest of defaults, so semantic elements can retain their own native styling.</p>')
 ]),
 doc('tokens','Design tokens','The meaningful custom properties used by the framework.',[
  section('Color roles',`<p>The framework exposes ${framework.colorRoles.length} color roles. All maintained palette roles use OKLCH, with light and dark values resolved in their consuming context. Natural separates the foundational background, surface, panel and field roles from accent fills, accessible accent ink, independent link ink, selected-state tint, neutral structure and semantic status colors. Native slash alpha (for example, <code>oklch(65% 0.18 250 / 50%)</code>) and color-mix() support translucent colors without fading the content. Derived borders retain their independent intensity profiles. These swatches inherit the sitewide palette and scheme and report their resolved colors.</p>`,[],{swatches:framework.colorRoles}),
  section('Typography',table(['Token','Default'],[[mono('--font-family'),'system-ui, sans-serif'],[mono('--font-family-mono'),'ui-monospace, SFMono-Regular, Consolas, Liberation Mono, monospace'],[mono('--font-size'),'1rem'],[mono('--line-height'),'1.6'],[mono('--heading-line-height'),'1.2'],[mono('--reading-width'),'65ch'],[mono('--heading-weight'),'650 (consumer fallback)'],[mono('--heading-scale'),'1 (consumer fallback)']])),
  section('Geometry and spacing',table(['Token','Default'],[[mono('--space'),'1rem'],[mono('--radius'),'0.5rem'],[mono('--border-width'),'1px'],[mono('--target-size'),'max(44px, 2.75rem)'],[mono('--shadow'),'0 0.2rem 0.9rem with scheme-aware OKLCH alpha; configurable via data-shadow']])),
  section('Motion',table(['Token','Default'],[[mono('--motion-duration'),'180ms'],[mono('--motion-easing'),'cubic-bezier(.2, .7, .3, 1)'],[mono('--motion-distance'),'0.25rem']])),
  section('Customize a context','<p>Custom properties can be overridden with ordinary CSS. Avoid changing internal --_ channels; they are implementation details.</p>',[snippet('Local spacing and geometry','.workspace {\n  --space: 1.25rem;\n  --radius: 0.75rem;\n}','css')])
 ])
]);
export {groups};
