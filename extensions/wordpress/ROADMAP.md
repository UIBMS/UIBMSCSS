# UIBMS WordPress theme — customization roadmap

## Active roadmap — 2026-12-01

WP-00 documentation/audit merged in [PR #51](https://github.com/UIBMS/UIBMSCSS/pull/51). Owner-approved WP-00A introduces [CI-001](../../docs/ARCHITECTURE.md#ci-001--impact-aware-regression-validation) before WP-01: conservative impact-aware checks, same-run verified package reuse, download caching and validation gates. WP-00A merged in [PR #52](https://github.com/UIBMS/UIBMSCSS/pull/52) after both gates passed. The approved WP-00–WP-19 product requirements and historical handover are unchanged.

The owner approved all ten phases on 2026-12-01. [HANDOVER.md](HANDOVER.md) §5 is the complete approved specification; §7 contains the active WP-00–WP-19 dependency-driven sequence. [WP-00-BASELINE.md](WP-00-BASELINE.md) is the traceable baseline and gap/evidence register. The existing roadmap below is preserved as the historical legacy Batches 9–16 plan; Batches 17–18 and native Sections v0.0.3/recursive geometry v0.0.4 are accounted for in the WP-00 audit. Do not restart Batch 9, treat earlier pending statements as current, or change functional code before owner authorization of WP-01 following WP-00 validation. Root AGENTS.md and ARCHITECTURE.md remain authoritative. No production publication, generated artifact promotion, mandatory plugin or Animation Studio dependency authorized.

WP-01 configuration foundation: [contract and evidence requirements](WP-01-CONFIGURATION.md). The existing supplementary option is versioned without creating another settings store. Native property ownership is unchanged; current candidate remains experimental. WP-01 passed both exact-head gates and installed migration/lifecycle checks; merged in [PR #53](https://github.com/UIBMS/UIBMSCSS/pull/53). WP-02 is owner-authorized: [layout contract and WordPress CLS-004 interpretation](WP-02-LAYOUT.md). WP-02 passed both exact-head gates, all three representative browser suites and the full Chromium layout/lifecycle regression; merged in [PR #54](https://github.com/UIBMS/UIBMSCSS/pull/54). WP-03 is owner-authorized: [typography and appearance contract](WP-03-APPEARANCE.md). WP-03 passed both gates and full Chromium typography/appearance/lifecycle, including the strengthened native section insertion test in all three engines; merged in [PR #55](https://github.com/UIBMS/UIBMSCSS/pull/55). WP-04 is owner-authorized: [unified builder shell contract](WP-04-BUILDER.md). Liquid Silicone is explicitly deferred from the current WordPress roadmap; independent framework engine unaffected. WP-04 passed both gates and full Chromium native builder preview/publication/permission/lifecycle tests; merged in [PR #56](https://github.com/UIBMS/UIBMSCSS/pull/56). WP-05 is owner-authorized: [shared controls and named preset contract](WP-05-CONTROLS.md). WP-05 passed both gates and full Chromium native preset/geometry/rollback/reupgrade proof; merged in [PR #57](https://github.com/UIBMS/UIBMSCSS/pull/57). WP-06 is owner-authorized: [native header and navigation contract](WP-06-HEADER.md). WP-07 and WP-08 merged in PRs #59 and #60. WP-09 merged in [PR #61](https://github.com/UIBMS/UIBMSCSS/pull/61) after both exact-head gates, full WordPress regression/lifecycle and installed three-engine checks. CI-002 merged in [PR #62](https://github.com/UIBMS/UIBMSCSS/pull/62). WP-10 is owner-authorized: [native archive contract](WP-10-ARCHIVES.md). WP-10 merged in [PR #63](https://github.com/UIBMS/UIBMSCSS/pull/63) after full installed WordPress validation, including a successful retry of the Firefox login timeout. WP-11 is owner-authorized: [native single-post contract](WP-11-SINGLE-POSTS.md). WP-11 merged in [PR #64](https://github.com/UIBMS/UIBMSCSS/pull/64) after both exact-head gates, full installed WordPress validation and lifecycle. WP-12 is owner-authorized: [native block configuration contract](WP-12-BLOCK-CONFIGURATION.md). WP-12 merged in [PR #65](https://github.com/UIBMS/UIBMSCSS/pull/65) after both exact-head gates, installed three-engine WP-12/recursive geometry, full Chromium regression/lifecycle and reproducible package. WP-13 is owner-authorized: [necessary native block extension contract](WP-13-NATIVE-EXTENSIONS.md). WP-13 merged in [PR #66](https://github.com/UIBMS/UIBMSCSS/pull/66) after both exact-head gates, installed three-engine native extension/sections/hierarchy checks, full Chromium regression/lifecycle and reproducible package. WP-14 is owner-authorized: [native section library contract](WP-14-SECTION-PATTERNS.md). WP-14 merged in [PR #67](https://github.com/UIBMS/UIBMSCSS/pull/67) after both exact-head gates, all 49 installed section patterns, three-engine editor/geometry and full Chromium lifecycle checks. WP-15 is owner-authorized: [page composition and starter contract](WP-15-PAGE-STARTERS.md). WP-15 merged in [PR #68](https://github.com/UIBMS/UIBMSCSS/pull/68) after both exact-head gates, installed three-engine page starter and geometry tests, full Chromium regression/lifecycle and reproducible package. WP-16 is owner-authorized: [versioned transfer and restoration contract](WP-16-CONFIGURATION-TRANSFER.md). WP-16 merged in [PR #69](https://github.com/UIBMS/UIBMSCSS/pull/69) after full installed exact-head validation. Owner-authorized CI-003 engineering optimization precedes WP-17; it is not a product milestone and does not change the remaining roadmap. CI-003 passed both comprehensive exact-head gates, all 17 jobs and actual focused/full WordPress qualification; merged in [PR #70](https://github.com/UIBMS/UIBMSCSS/pull/70). [CI-003 evidence](../../docs/CI-003.md). WP-17 is owner-authorized: [qualification and OPT-WP-001 audit](WP-17-QUALIFICATION.md). WP-17 passed both exact-head gates, all nine WordPress jobs, full installed feature/regression/lifecycle and reproducible package; merged in [PR #71](https://github.com/UIBMS/UIBMSCSS/pull/71). WP-18 is owner-authorized: [comprehensive integration and evidence contract](WP-18-INTEGRATION.md). WP-18 merged in [PR #72](https://github.com/UIBMS/UIBMSCSS/pull/72) after comprehensive exact-head core/site/WordPress integration, native override/export and lifecycle validation. WP-19 is owner-authorized: [private evaluation candidate and distribution preparation](WP-19-RELEASE-CANDIDATE.md). Manual installation, accessibility, device, portability and public release acceptance remain separate.

## Historical roadmap (legacy Batches 9–16)

**Status:** proposed implementation plan for batches 9–16; no runtime changes in this document.  
**Recorded:** 2026-11-30.  
**Baseline:** [WordPress integration PR #36](https://github.com/UIBMS/UIBMSCSS/pull/36), tested implementation commit `8ae064da18aaaff551060b8fb26735bd6e69894e`.  
**Authoritative engineering rules:** [ARCHITECTURE.md](../../docs/ARCHITECTURE.md), especially [GEO-002](../../docs/ARCHITECTURE.md#geo-002--mathematically-derived-contextual-geometry), and [AGENTS.md](../../AGENTS.md).

## 1. Objective and product boundaries

Build a genuinely customizable native WordPress block theme, with the breadth
of design controls users expect from a mature theme such as Kadence, but
with UIBMS's semantic, token-driven and mathematically derived geometry.
WordPress owns content, native blocks, block settings, templates, patterns,
Global Styles, editor interactions and the media/font libraries. UIBMS owns
the default visual system and its dependent geometry. Gutenberg's editor
chrome and Animation Studio's editing interface retain native Gutenberg
appearance. The editor content canvas previews the published appearance.
Animation Studio owns authored animation behavior and remains a separate,
optional application, compatible with other themes; do not make the theme
or adapter require it.

Keep the universal CSS distribution independent. Keep the optional WordPress
adapter usable without the reference theme. Do not publish the WordPress
extension on the documentation website, add navigation/download links, or
promote the experimental distribution to the release manifest until
explicitly approved. Maintain source and tests in GitHub; package generated
test artifacts for private evaluation. Do not merge without verified checks.

## 2. Baseline and known gaps

Batches 1–8 delivered the optional adapter, generated reference theme,
inventory of 106 WordPress 6.9 core block metadata entries, selected
editor/frontend parity and responsive checks, eight site-wide appearance
settings and a successful optional Animation Studio coexistence test.
See [README.md](README.md) for precise scope.

- Core/theme CSS already shares native button, search and pagination formulas.
  However, a WordPress radius or padding declaration can change the rendered
  geometry without changing the inputs consumed by those formulas.
- The eight appearance choices persist and apply to both public content and
  the editor canvas, but require save/reload; native Global Styles and these
  profiles do not yet constitute a fully resolved, interoperable settings model.
- Native custom colors may not drive the source-derived interaction states;
  dynamic palette swatches, font management, outline styles, broader block
  variants, Site Editor live behavior and arbitrary author geometry need work.
- The 106-entry inventory is not an exhaustive visual or accessibility audit.
  Do not describe the current theme as production-ready or WCAG AAA certified.

## 3. Permanent configuration contract

### Ownership and precedence

Maintain a per-property ownership matrix, not a second database of WordPress
settings. The model is:

1. UIBMS maintained tokens and source-derived defaults.
2. Selected UIBMS appearance profiles and theme/style-variation defaults.
3. Explicit WordPress administrator Global Styles and presets.
4. Supported contextual/semantic defaults, including block type, registered
   variation and container settings, with nearest explicit context respected.
5. Explicit individual block values, including native presets and custom
   dimensions, and intentional developer overrides.

This is a conceptual inheritance model, not an assertion that CSS specificity
or the WordPress style engine already enforces a universal linear order.
Batch 9 must define and test the actual conflict rules property by property:
child themes, style variations, Global Styles, local data attributes, nested
blocks, preset classes, inline styles, selector ownership and cascade layers.
Treat missing, inherited, explicitly zero, and explicitly reset values
differently. Never silently replace user content or force a reset to our
defaults. Inheritance is reversible: removing an override restores the
nearest effective default.

Use native Global Styles for supported colors, typography, spacing, layout,
block settings and fonts. Keep extra UIBMS settings only for distinct
framework features WordPress does not already expose. The existing profile
option can remain a source of baseline choices; migration must preserve
existing values and not duplicate edits owned by native Global Styles.
Prefer documented theme.json v3, theme-layer data filters and normal block
supports. Validate exact hooks/selectors and supported block attributes on
installed WordPress 6.9 before relying on them. Respect WordPress's native
styles and structural rules; no blanket dequeue, indiscriminate !important,
admin-wide styling, monkey-patching core, or replacement editor.

### GEO-002: inputs versus dependent dimensions

| Independent inputs (examples) | Related derived values (when CSS owns the relationship) |
| --- | --- |
| Density, space, typography, line height | Related gap, padding, minimum control height, icon scale and label/control alignment |
| Circular radius, border, surface inset | Concentric inner radius, tangent content rail, nested control frame |
| Authored media ratio and available width | Proportional automatic height, appropriate object fitting |
| Container widths, intrinsic item size, gap | Column distribution, wrapping and reflow |
| Resting action fill and semantic ink | Default hover/press and readable foreground treatment, per existing color contract |

Do not force all headings, images, breakpoints, shadows or color roles into
one formula. Preserve real independent inputs and the semantic hierarchy.
The geometry bridge must feed supported explicit design inputs into the same
source-owned calculations rather than repainting over their outputs.

For equal insets and shared circular edges, inner radius is
`max(0px, outer-radius - inset - outer-border)`. For text-bearing circular
edges the minimum inline content rail is
`max(density-padding, radius - border-width)`; use the relevant logical
corners, the established bounded pill approximation and native typography.
Keep block padding independently density-aware. Preserve centered numeric
grids, structural media-only frames and intentional icon-only controls.
Do not invent a universal corner rule for arbitrary elliptical, mixed-unit or
asymmetric authored geometry. Respect actual ownership, supported cases and
documented fallback/explicit override boundaries. Follow the full GEO-002
specification rather than these abbreviated equations.

Do not attempt to read an arbitrary computed CSS property back into a
custom property using CSS; that capability is not generally available.
Normalize supported native authored inputs at their owning component, using
existing tokens or a justified private local value only where necessary.
Use shared normalization fixtures for PHP/editor integration if needed.
Keep authored block attributes as the authoritative persisted data; derived
styles are generated rather than duplicated in post content. Any required
editor integration JavaScript is limited to WordPress settings/preview
synchronization, not geometry calculations. Native CSS remains responsible
for runtime mathematics, wrapping and intrinsic layout.

Where arbitrary custom CSS, external content, explicitly authored dimensions
or unsupported units make a relationship unresolvable, preserve user
intent, document the boundary and use a safe fallback. Do not promise
automatic geometry for unknown CSS or strip user options to hide limitations.
A deliberate manual padding override may opt out of an automatic rail;
identify it clearly where the UI permits. Default automatic settings must
maintain their rail and accessible target minima.

## 4. Implementation sequence

Each batch delivers a focused source change, documentation, tests, and an
installable or reproducible test artifact where applicable. Review and
validate the batch before expanding its dependencies; keep distinct commits
and recorded evidence. Do not treat a green build as a visual pass.

### Batch 9 — Resolve configuration and geometry ownership (foundation)

**Depends on:** validated batches 1–8.

- Inventory all existing tokens, profile defaults, theme.json style fields,
  native block support attributes and the adapter's current cascade bridge.
- Define a machine-readable supported-input/ownership matrix, including
  source path, WordPress representation, selector/owner, unit constraints,
  effective precedence, derived properties, reset, fallback and tests.
- Prototype global, block-type and individual input normalization on
  button, text-bearing group and image/media frame. Avoid new public tokens,
  classes or attributes unless a genuine missing capability is approved.
- Demonstrate a native style-variation or Global Styles override feeding
  component math, and a local native radius override changing the rail;
  verify intentional padding remains explicit. Check neutral/default
  inheritance, migration from the current eight settings, caching and
  editor/public scope. Use supported WP APIs; audit generated CSS order.

**Acceptance:** With default, global, block-level, local and reset scenarios,
computed geometry is correct in the installed editor and frontend; native
attributes serialize and reload without invalid blocks; core distributions
unchanged. Explicit override/unsupported cases and API feasibility are
recorded before choosing an implementation for all blocks.

### Batch 10 — Typography and font management

**Depends on:** 9.

- Expose native font-library families, weights and supported font axes;
  system fonts, bundled/local or legitimately installed fonts. Prefer
  locally hosted files and explicit font licensing/privacy checks.
  Do not build another font upload or Google Fonts manager.
- Independent body, H1–H6, captions and supported block defaults: font
  family, size, weight, line height and letter spacing. Offer native fixed
  or fluid font sizes where supported; keep heading sizes independent.
- Connect root type scale and per-element typography to native CSS
  relationships such as rem, em, lh, cap and bounded control geometry.
  Audit actual root versus body font-size ownership in the iframe and public
  page; do not assume a body font override changes rem.
- Preserve explicit editor text formatting and alignment, font fallbacks
  and native preset slugs; distinguish the current typography profile from
  individual Global Styles settings.

**Acceptance:** Change body and H2 independently, select a font through
native controls, set/reset one heading, increase type to 200% in supported
scenarios, and verify shared rails, target sizes, wrapping, font loading,
saved state and computed styles in both canvases.

### Batch 11 — Semantic colors and palette integration

**Depends on:** 9; may proceed alongside 10 after the contract is stable.

- Expose maintained palette roles in native color presets with stable slugs,
  readable swatches and light/dark/auto behavior. Validate dynamic swatch
  support; use a documented native-compatible representation if needed.
- Allow user-defined global surfaces, text, accent, link, border, semantic
  state colors and custom palette values using native mechanisms. Retain
  UIBMS OKLCH source and white light/default foundation, neutral surfaces
  and functional accents. Do not mandate a 60/30/10 ratio.
- Route effective action fill/ink through existing state formulas;
  preserve explicit WordPress hover/active choices and author styles.
  Test gradients/transparency separately; do not infer foreground contrast
  against an unknown composite background.
- Cover focus, disabled/selected states, forced colors and reduced motion.
  Contrast checks use rendered color pairs; custom choices may fail the
  target and must be documented or warned about, not silently recolored.

**Acceptance:** A native global or supported local color change updates the
right semantic role and default hover/press states. Switching palette or
scheme does not replace explicit values; resetting restores the correct
baseline. Actual contrast is measured against appropriate WCAG targets;
default AAA goal is preserved where applicable, not asserted as certification.

### Batch 12 — Layout, spacing and responsive geometry

**Depends on:** 9 and 10; coordinate 11 where surfaces matter.

- Expose independent content width, wide width, gutters, block/section
  spacing and supported layout alignment through native WordPress controls.
  Keep header/footer/template parts and patterns editable.
- Use root-relative shared editorial rails, logical axes, intrinsic grids,
  flex wrapping, min/max/clamp and container queries as appropriate.
  Use the existing density and geometry inputs; no duplicate breakpoint
  or spacing system.
- Handle nested groups/rows/stacks, columns, query and taxonomy lists,
  cover/media-text, full/wide alignment and responsive nav. Use one owner
  for a gap so margins do not duplicate it. Preserve native sticky,
  overlay and menu functionality. Bound widths and allow long content
  to wrap without destroying authored layouts.
- Document intentional independent editorial dimensions, minimum useful
  input widths and responsive breakpoints.

**Acceptance:** Live tests at 320, 375, 768, 1024 and 1440 CSS pixels,
narrow nested containers, RTL/LTR, long multilingual strings and enlarged
typography. Shared text edges, reflow, full/wide semantics and valid
WordPress saved layout must pass; no unintended horizontal scrolling.

### Batch 13 — Contextual component configuration

**Depends on:** 9–12.

- Map existing components and WordPress-supported styles/variations using
  the catalogue: actions (including outline), fields/search, disclosures/
  accordions, tables, lists, navigation, pagination, social links and
  text-bearing surfaces. Keep native controls and user selected variants.
- Apply owner-level radius, border, density/spacing, typography and color
  inputs to the maintained native formulas; ensure actual rail, concentric
  corners where applicable, gaps and target geometry respond together.
- Add native Global Styles block defaults and scoped local overrides;
  don't make layout-only groups into cards or force visual changes on
  specialized/legacy blocks.
- Resolve genuine reusable core gaps in the maintained component source
  with separate review if necessary; no duplicate implementation in the
  adapter or editor. Core modifications, if any, must be justified and
  rebuild every distribution through the existing packager.

**Acceptance:** Each supported component has a documented property/owner
mapping and automated default, global, local, nested, explicit-override
and reset cases. Tests include radius 0, oversized pills, thick borders,
mixed density, focus/hover/press, long labels and inside/outside search.

### Batch 14 — Media geometry and image customization

**Depends on:** 9, 10, 12, 13.

- Preserve native image width/height, alignment, intrinsic ratio, aspect
  ratio, crop/focal point, fit, responsive srcset/sizes, captions and
  the WordPress media library. Cover images, video, galleries, featured
  images and media-text.
- If one dimension and an aspect ratio are authored, let native CSS and
  intrinsic sizing determine the automatic dimension. If both dimensions
  are intentional, respect them and the selected fit/crop policy.
- Derive concentric image/figure corners only for actual shared edges
  with known insets. Keep text/caption rails distinct from media-only
  frames. Preserve alt text, native controls, loading behavior and
  meaningful media semantics.
- Recheck optional Animation Studio coexistence for native Cover/Video:
  no duplicate media wrappers, no animation-state writes, no altered
  native saved metadata; pinning/scrubbing, overlays and reduced motion
  remain the plugin's responsibility.

**Acceptance:** Resize/crop/change ratio, reset to intrinsic behavior,
  test nested frame changes with equal and asymmetric insets, caption
  alignment, responsive sources and native video controls; verify the
  same authored content in editor and frontend. Run the separate Studio
  coexistence suite on the exact theme revision.

### Batch 15 — Native Site Editor integration and UX

**Depends on:** 9–14. Prototype supported APIs during 9, not here for
the first time.

- Make Appearance > Editor / Styles the primary home for native controls.
  Keep only UIBMS-specific preferences (e.g. distinct density, shape and
  effects profiles) in a clearly named native-styled settings surface.
  Avoid duplicate border, font or color controls with conflicting storage.
- Expose supported style variations, clear descriptions and individual
  inherited/default/manual state and reset semantics where WordPress's
  UI allows. Verify that native Global Styles history, save, undo and
  revisions continue to work. Any additional UI must use supported
  WordPress extension APIs; if a live Site Editor panel is not supported
  reliably, retain the native settings page and honest reload behavior.
- Provide editor-canvas live preview where supported, same resolved values
  after save/reload and consistent Post Editor, Site Editor and public
  template parts. Keep all admin chrome and Studio docks native.
- Confirm authorization, nonces, sanitization, cache invalidation,
  accessibility of additional UI, safe upgrades/rollback and reset.
  Native Font Library owns fonts; custom CSS remains a deliberate
  developer escape hatch. Optional material engines stay opt-in.

**Acceptance:** Actual administrator changes styles through the native
interface, previews, saves, reloads, resets a single setting and restores
a revision where supported. Existing site/block content stays editable,
admin shell is isolated, no duplicate state or global JS styling.
Unsupported native UI integrations have a documented fallback, not an
invented/private editor hook.

### Batch 16 — Comprehensive verification and pre-release gate

**Depends on:** 9–15.

- Expand the 106-entry block catalogue into a coverage matrix: geometry/
  style owner, supported properties, default/global/local/reset behavior,
  editor/frontend coverage, browser/version evidence, untested cases and
  rationale for native/WordPress/external/legacy/nonvisual exclusions.
- Execute unit/schema/static build checks, generated-source declaration
  parity, actual WP serialization and native UI tests, responsive visual
  comparisons and accessibility regressions. Use browser-computed
  measurements with justified subpixel tolerance, not only CSS strings.
- Run the existing Chromium, Firefox and WebKit core/adapter suites;
  extend installed WordPress frontend/editor tests across applicable
  engines. Record exact WP/PHP/browser versions, compare supported
  compatibility targets and document actual limitations. Test one clean
  install, an upgrade from the current experimental theme, reset/rollback,
  theme switch and plugin coexistence; never touch a production site.
- Run the website/dashboard integrity regression despite no public
  documentation change. Validate build reproducibility, package
  contents, no new mandatory runtime dependency, no admin style leak
  and no universal CSS contamination.
- Assess keyboard, focus, contrast, target sizes, forced colors, reduced
  motion, reflow, zoom/text scaling, RTL and meaningful assistive-tech
  manual scenarios. Distinguish automated checks, browser emulation,
  human evaluation and untested real devices; do not claim WCAG
  certification from automated checks alone.
- Produce versioned test ZIP/CSS artifacts, exact commit and CI evidence,
  known-limitations register and a release-readiness checklist. Keep the
  feature unlisted on the documentation website and experimental until
  the owner explicitly approves promotion.

**Acceptance:** All applicable checks green on the final revision; no
unresolved blocking geometry/cascade, saved-content, admin isolation,
security or accessibility defects in the supported contract; verified
artifact install/upgrade/rollback; documented exceptions and pending
coverage. Merge/release/publish are distinct decisions. Do not claim a
batch or production readiness based solely on earlier commits.

## 5. Milestone and regression policy

| Gate | Batches | Evidence required |
| --- | --- | --- |
| A — Ownership contract proven | 9 | Input/precedence matrix, three representative component proofs, migration/reset and scoped parity |
| B — Site design foundation | 10–12 | Native fonts/colors/layout, derived geometry, visual/editor parity and responsive measurements |
| C — Component and media coverage | 13–14 | Block/variation matrix, actual local-input geometry, media behavior, optional Studio coexistence |
| D — Native editing workflow | 15 | Save/reload, supported preview/history, permissions, cache/reset, native editor isolation |
| E — Candidate acceptance | 16 | All required CI jobs, verified artifacts, compatibility/accessibility evidence, documented limits |

Every batch must test defaults and changed inputs independently (no
single all-settings-at-once scenario), combinations of density/shape/
typography, explicit values and reset, zero and large supported values,
narrow containers, both writing directions and scope isolation. Use
pairwise or risk-focused combinations plus representative extremes
rather than an unbounded Cartesian test explosion. Keep screenshots
from actual installed WordPress and inspect representative diffs.
Maintain an evidence log of tested, failing, skipped and not-applicable
cases; fix failures before declaring a milestone. No time estimate is
a substitute for acceptance criteria.

## 6. Implementation starting point and references

Start with Batch 9: inspect `tools/wordpress-theme.cjs`,
`tools/wordpress-appearance.cjs`, `tools/wordpress.cjs`,
`src/integrations/wordpress.css`, `extensions/wordpress/theme/` and
the existing `tests/wordpress*.py` / build tests. Preserve the current
working baseline and add the three proof cases before broadening
settings. Proposed internal paths and APIs may evolve after those proofs;
do not create a new core geometry subsystem.

WordPress references:
- [Global settings and styles](https://developer.wordpress.org/themes/global-settings-and-styles/)
- [Global styles filters](https://developer.wordpress.org/block-editor/reference-guides/filters/global-styles-filters/)
- [Global settings and styles specification](https://developer.wordpress.org/block-editor/how-to-guides/themes/global-settings-and-styles/)
- [WordPress 6.9 theme.json schema](https://schemas.wp.org/wp/6.9/theme.json)

**Historical next action at the time of this plan:** Batch 16 candidate verification, after the merged
Batch 9–15 increments. Track exact-revision evidence and open cases in
[ACCEPTANCE.md](ACCEPTANCE.md) and [coverage.json](coverage.json). No
website publication or change to the Animation Studio editing interface
is part of this roadmap.
