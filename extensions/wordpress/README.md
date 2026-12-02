# UIBMS CSS — WordPress compatibility draft

Status: experimental, not released or approved for production. No WordPress
selectors are included in the standard or full core distributions. This is
a CSS-only adapter, not a WordPress plugin or a new Gutenberg block library.

## Active development: approved WordPress theme architecture (2026-12-01)

[Engineering Handover](HANDOVER.md) is the authoritative approved theme product specification (ten phases, 245 defaults); [WP-00 baseline audit](WP-00-BASELINE.md) maps each requirement to source evidence and the proposed closure batch. The active sequence is WP-00–WP-19 in HANDOVER.md §7. Historical Batches 1–18 are retained below as existing history, not restarted or renumbered. WP-00 is documentation-only; verify its exact PR head CI before merging. WP-01 requires owner authorization. Current source candidate v0.0.4, WordPress 6.9, PHP 8.3; see [ACCEPTANCE.md](ACCEPTANCE.md). The extension remains experimental; no public promotion until separate release approval. Core UIBMSCSS and Animation Studio remain independent.

## WP-01 — Configuration foundation

See [WP-01 configuration contract](WP-01-CONFIGURATION.md) for the versioned single-option representation, native ownership, mode distinction, explicit migration, validation and rollback limits. WP-02 remains a separate batch. Existing factory appearance and theme geometry are unchanged.

## WP-02 — Global layout architecture

[WP-02 layout contract](WP-02-LAYOUT.md) records the approved permanent WordPress-specific interpretation of CLS-004, native layout ownership, independent content/wide/site widths, shell modes and verification requirements. Read it alongside the root architecture and handover before future WordPress work. No new public class is needed for this batch.

## WP-03 — Typography and appearance

[WP-03 typography and appearance contract](WP-03-APPEARANCE.md) records the native font and typography defaults, existing profile ownership, optional contextual CSS coverage, and the outstanding physical material integration. WP-04 is separate. All source-derived geometry and the standalone distribution remain independent.

## WP-04 — Unified Theme Builder

[WP-04 builder shell contract](WP-04-BUILDER.md) records the native administration workspace, same-request validated visual homepage preview, draft/publish boundaries and outstanding shared controls. Liquid Silicone is owner-deferred for the WordPress theme. No independent engine changes. The former UIBMS Appearance menu is now UIBMS Theme Builder; its existing URL and option remain.

## WP-05 — Shared configuration controls

[WP-05 controls and preset contract](WP-05-CONTROLS.md) documents named supplementary density/shape/border/shadow/palette presets, native ownership, validation, ordering, selection and reset boundaries. The existing Theme Builder form and option are reused. Liquid Silicone remains deferred.

## WP-06 — Header and navigation builder

[WP-06 native header contract](WP-06-HEADER.md) documents the actual reusable header parts, visual editing and native assignments, shared Navigation records, native docked drawer and optional header placement/mega style. The unified workspace reads the native catalogue; no secondary template or menu store.

## WP-19 — Evaluation candidate preparation

[WP-19 release candidate contract](WP-19-RELEASE-CANDIDATE.md) records the verified WP-18 baseline, deterministic ZIP build and checksum verification, evaluation release notes, disposable staging installation/update/rollback instructions, and manual acceptance gates. Experimental identity remains UIBMS Reference 0.0.4; no public distribution, production certification or automatic update channel.

## WP-A01 — Categorized Theme Builder workspace

[WP-A01](WP-A01-BUILDER-WORKSPACE.md) describes the owner-approved AJAX administration redesign, actual shared Split Workspace adoption, visual source-derived profile controls, draft and publication boundaries, and manual acceptance requirements. The original form remains an explicit basic/no-script fallback. No frontend or native content ownership changes.

## Historical development phases

See the [GEO-002 customization roadmap (batches 9–16)](ROADMAP.md).
The plan is maintained in the repository and is not published on the
public documentation website. Batches 1–15 are merged as validated
increments; Batch 16 is the experimental candidate acceptance gate.
See [ACCEPTANCE.md](ACCEPTANCE.md) and [coverage.json](coverage.json)
for the current verification plan and explicit gaps. Historical batch
sections below describe their original implementation scope; the evidence
register supersedes older pending-status statements.

## Build and preview

```sh
npm --prefix tools install
npm --prefix tools run test:wordpress
```

The existing native packager generates four experimental files under
`extensions/wordpress/generated/`: `uibms.wordpress.css`,
`uibms.wordpress.min.css`, `uibms.wordpress.scoped.css` and
`uibms.wordpress.scoped.min.css`. The usual core packages are reproduced
unchanged. Draft outputs are ignored by Git and excluded from the release
manifest until the integration is approved. Open
[the standalone HTML fixture](../../examples/wordpress.html) after building.

Use matching global or scoped pairs, core first:

```html
<link rel="stylesheet" href="uibms.min.css">
<link rel="stylesheet" href="uibms.wordpress.min.css">
```

Scoped adoption uses `uibms.scoped.min.css` and
`uibms.wordpress.scoped.min.css` inside the existing `data-uibms` boundary.
No new WordPress classes, runtime or geometry tokens are introduced.

## Mapping inventory (batch 4)

The [machine-readable catalogue](catalogue.json) classifies every **106** block
metadata entry shipped by WordPress 6.9. It is checked against the installed
version's `wp-includes/blocks/blocks-json.php` in CI. The categories describe
styling ownership, not a claim that every variation was visually tested.

| Category | Count | Meaning |
| --- | ---: | --- |
| Projected | 12 | Build-time aliases from native/optional UIBMS components |
| Structural | 13 | Narrow wrapper, control role, or intrinsic layout adaptation |
| Native | 55 | Semantic HTML covered by existing core rules |
| WordPress | 12 | Native layouts and interactions retained; descendants use core |
| External | 4 | External or arbitrary content; preserve its own renderer |
| Legacy | 5 | Legacy/compatibility markup remains WordPress-owned |
| Nonvisual | 5 | Editor/control-flow/composition block, not a new CSS component |

The new mapped blocks include file downloads and both query and comments
pagination. The pagination adapter projects the existing optional pagination
component onto Gutenberg's native direct links and number wrappers; no
duplicate geometry, native behavior changes or runtime dependencies.
Search, social links, navigation, the 6.9 accordion heading and collection
wrappers receive narrow, low-specificity structural adaptations. Column,
gallery and media-text dimensions remain author/WordPress-owned. Ordinary
Read More, post, comment and taxonomy links stay links, not action buttons.

A selector projection retains the original declarations, cascade layer,
conditional rules, nested states and GEO-002 mathematics. The adapter
source adds only differences required by WordPress wrappers and anchor
display. The core stays independent. WordPress owns block semantics,
interactivity, navigation, user-selected widths and layouts.

## Important integration boundary

The CSS intentionally preserves the framework's existing low-specificity,
layered cascade. WordPress core block styles, generated global styles
(`theme.json`), theme styles and inline block overrides may take precedence
over these defaults. Merely enqueueing both files in an arbitrary existing
theme does **not** guarantee identical appearance to the standalone fixture.
For headless output with no competing WordPress style defaults, the adapter
can supply the initial baseline directly. In a WordPress theme, establish
an explicit, tested theme.json/cascade integration that preserves structural
block CSS and user customizations; do not strip the block library wholesale
or force rules with !important.

Native outline and other block variants, broader editor/frontend parity, and
additional theme/plugin compatibility remain release gates. The standalone
fixture approximates markup; the reference-theme CI installs real WordPress,
generates the saved fixture through Gutenberg's native serialization API,
checks block validity before and after storage, and checks rendered blocks. The CSS adapter is not a replacement
for WordPress block-library styles, server rendering, or its Interactivity API. Anchor links
remain links, and CSS cannot implement disabled link behavior.

Official references:
- [Button](https://developer.wordpress.org/block-editor/reference-guides/core-blocks/core-blocks-design/core-block-button/)
- [Buttons](https://developer.wordpress.org/block-editor/reference-guides/core-blocks/core-blocks-design/core-block-buttons/)
- [Theme support and structural block styles](https://developer.wordpress.org/block-editor/how-to-guides/themes/theme-support/)
- [Global styles and theme.json](https://developer.wordpress.org/themes/global-settings-and-styles/)

## Validation before release

The draft build tests assert source declaration parity, selector isolation,
scoped output, and absence of WordPress selectors in principal bundles.
The browser regression fixture checks button geometry across density,
shape, font size, and text direction, layout fallback, hidden state,
unlayered author overrides, and scope isolation.

```sh
python tests/wordpress.py --browser chromium
python tests/wordpress.py --browser firefox
python tests/wordpress.py --browser webkit
```

Do not promote outputs to the release manifest until real WordPress editor
and frontend tests, block-style precedence and the repository's full
GEO-002 validation have passed.


## Reference theme (batches 2–3)

The generated `uibms-reference/` directory is a minimal installable block
theme for WordPress 6.9+. Build with `npm --prefix tools run test:wordpress`,
then copy that **generated** directory to `wp-content/themes/` or install
the CI ZIP artifact. Activate UIBMS Reference on a test WordPress site.
It is an optional test theme, not a dependency of the standalone CSS adapter.

### Cascade and token contract

1. Native UIBMS CSS remains layered, with a single source for geometry and colors.
2. Keep WordPress block-library CSS and its native layout/interactive behavior.
3. The theme's generated theme.json references UIBMS variables directly for
   the document background, text, font, and block gap. It projects the native
   button declarations into WordPress's supported element-style fields where
   unlayered WordPress defaults would otherwise mask the framework.
   Native hover and press color formulas are also projected; the physical
   padding fields use the same symmetric logical tangent-rail calculation.
4. Gutenberg presets, inline block styles, WordPress user Global Styles, and
   ordinary custom CSS remain available. No blanket stylesheet stripping or
   broad !important overrides. Later qualified solid action states and inside
   search wrapper geometry use narrowly scoped importance at their native
   owners; see the ownership register. Explicit unsupported styles and
   arbitrary author CSS remain native. Touch-state parity remains a gate.
5. The frontend receives the ordinary core/adapter. The editor receives
   build-generated equivalents scoped to WordPress's existing
   .editor-styles-wrapper. No new JS or admin-wide styling is required.
   Document-wide layer names and keyframes are not selector-isolated.

The theme intentionally uses independent editorial layout widths of 42rem/72rem.
The ordinary width is root-relative, rather than a local 65ch, so headings and
large social icons share the prose rail. WordPress owns root-padding-aware
wide/full alignment, using the existing UIBMS space token for the gutters.
These are reference-theme layout choices, not new framework geometry tokens.
Native palette swatches, appearance settings and qualified outline variants
were implemented in later batches. Touch-state parity and unsupported
custom style variations remain acceptance limits. The core is not changed. The theme and bridge
are experimental. A real WordPress smoke test validates selected core paths;
full block/variation and cross-version visual parity remain future work.

See [WordPress global styles](https://developer.wordpress.org/themes/global-settings-and-styles/styles/applying-styles/)
and [editor asset loading](https://developer.wordpress.org/block-editor/how-to-guides/enqueueing-assets-in-the-editor/).


## Frontend/editor consistency (batch 5)

The reference theme's global style controls project the maintained optional
pagination link color and text decoration, while the adapter maps Gutenberg's
href-less preview anchors and current-page class to the same geometry/state
as the frontend. A narrow query-number editor adjustment removes the preview's
extra per-item margin so the shared native row gap owns spacing. The editor's
social-link editing button and the public link share the target-size baseline.
Their behavior, brand colors and native variants remain WordPress-owned.

The installed WordPress test compares content rails within each viewport,
pagination number and current-page computed styles, author-controlled heading
alignment and size, and social target sizes in both contexts. The public
frontend is tested without the admin toolbar. Editor previews may deliberately
show different query results, example page numbers and editing controls.
Responsive, additional variants and comprehensive accessibility auditing
remain subsequent work; no claim of pixel equality for the editor chrome.


## Batch 6 — Responsive geometry and accessibility

The reference theme's search cascade bridge extracts the existing native
field, intrinsic search row and focus declarations; the public search button
and Gutenberg's editable label use the native button projection. Ordinary
search controls can wrap. The inside-button composite also wraps when needed,
retaining a useful field rail and theme-aware concentric frame instead of
crushing the button label. Expandable search retains WordPress's native
layout and interactive behavior. The inside wrapper restores a focus indicator
when WordPress suppresses its input outline. The existing default density,
radius and target tokens remain authoritative; inline/preset choices are
preserved. Tests exercise real frontend/editor search style parity, 320px
reflow, RTL and increased root type size, keyboard focus and default action
text contrast. These checks are selected regression scenarios, not a WCAG
AAA conformance audit or a real-device browser matrix.


## Batch 7 — Site-wide appearance settings

The reference theme includes Appearance → UIBMS Appearance, using native
WordPress settings and capability/nonce enforcement. Eight independent
maintained profiles (theme, palette, density, shape, border, shadow,
typography, effects) persist in the theme's namespaced option. Choices and
defaults are derived from the documentation's profile catalogue and the
maintained CSS source. Build-generated configuration-layer declarations
apply to the public root and the editor canvas, without injecting runtime
JavaScript or accepting arbitrary CSS through the settings form. Root-level
explicit data attributes and ordinary local contexts remain authoritative.
Save then reload the website/editor; this is not a live preview panel.
WordPress Global Styles remains available for explicit custom block
typography, color and supported spacing controls. The web Theme Customizer
still exports custom CSS for developer-managed integrations. Liquid Silicone
and the experimental documentation-only palettes are intentionally not
included in this reference theme. No second design system or new attributes.


## Batch 9 — configuration ownership proof

See [geometry-ownership.json](geometry-ownership.json) for the initial
supported-input matrix and the existing [roadmap](ROADMAP.md).
The reference theme reads WordPress's resolved native Global Styles
and the native block attributes. It uses a narrow server-side render filter
and the public editor.BlockListBlock filter for preview-only input
projection; saved markup, block schemas and the eight appearance options
remain unchanged. The editor script does not read DOM dimensions or perform
geometry arithmetic. The packager extracts the button rail, group rail and
concentric media expression from the existing native sources. Only qualified
ordinary native blocks are adapted; no new public class, attribute or token.

The initial supported cases are uniform px/rem circular radii and borders,
ordinary native buttons without manual padding, a background group with
direct text children and automatic padding, and a native Flow (layout.type `default`) background group
with one ordinary 100%-width image and a known uniform inset. Individual
corners, percentages, arbitrary CSS, registered variants, mixed content,
custom classes, unknown border styles, manual text-group padding, captioned
or linked media and explicit image borders retain native behavior.
The group must already be an authored surface, not a generic layout.
The initial global settings snapshot applies after save/reload; live
unsaved Site Editor Global Styles synchronization is a later batch.
Child-theme custom CSS and third-party style overrides are not inferred.


## Batch 10 — contextual typography and native Font Library

The reference theme's generated `theme.json` exposes the existing native
H1–H6 sizes, common heading weight/line-height, and caption size from
the maintained typography and media CSS. H1/H2 keep their bounded fluid
formulas; H3–H6 remain independent. Native Global Styles own body,
headings, captions and supported block-level font family, size, weight,
style, line height and letter spacing. The existing typography profile
remains an inherited baseline, not a second store of individual font
settings. Removing a native override restores inheritance. Changing one
heading does not change all others.

The native font picker offers System Sans, Editorial Serif and System
Monospace using the same maintained family stacks. Native Font Library
(Styles > Typography > Manage fonts) owns installed font files, family
slugs, weights, faces and permitted imports. No external font is loaded
by default and no custom font-upload service or third-party request is
added. The site owner must have a license for any uploaded font. Native
fixed-size presets remain available; the optional UIBMS Text, Heading
(fluid) and Display (fluid) presets reuse the existing source values
and are independent of the selected typography profile.

Body typography is not the document root font size: a native body
font-size change must not unexpectedly rescale content widths, rem-based
density, radii or target-size tokens. Text descendants and native controls
inherit actual font metrics. The source-owned em/lh/cap relationships
and bounded button rail react to those metrics at the owning element,
including local typography overrides. Do not copy computed typography
into CSS variables, alter the HTML root, or calculate text geometry in
JavaScript. Headings retain their independent scale and author styles.
The browser's own text sizing still scales rem-based geometry normally.

Native settings are saved by WordPress and apply after reload. Fluid
preview values depend on the actual editor iframe viewport; matching
viewport widths are required when comparing numeric sizes. The editor
shell and Animation Studio editing interface remain native. Live unsaved
Site Editor synchronization beyond native WordPress behavior remains
in Batch 15. The extension stays experimental and unlisted on the
public documentation website.


## Batch 11 — semantic colors and native palette customization

The reference theme exposes the fifteen independent maintained roles in
native WordPress as named Light and Dark swatches with stable
`uibms-light-*` / `uibms-dark-*` preset slugs. The build reads the
maintained OKLCH tokens and palette source, resolving the source pair
and aliases into concrete sRGB picker previews. This is not a new
runtime palette: untouched semantic defaults still use the original
OKLCH CSS, including the neutral foundation and light-dark() resolution.
A native preset explicitly chosen for a block is a fixed scheme swatch.
The adaptive semantic defaults respond to the current color scheme.
Using separate light/dark slots avoids pretending a browser-dependent
light-dark() value is an editable single-color WordPress swatch.

Appearance > UIBMS Appearance chooses the inherited base palette and
theme. Styles > Colors > Edit palette edits the native theme palette
and adds independent custom swatches. WordPress saves the edited
theme palette as a complete list, so it remains a native palette
snapshot across base-profile changes until the native theme palette
is reset. No second stored palette or custom color picker. Partial
native role overrides are supported, too; absent slots inherit the
selected source. Explicit local UIBMS palette boundaries remain
independent. Root native Background, Text and Links styles take
precedence over corresponding semantic role defaults when their
colors are supported; direct button styles are action defaults,
not a reason to tint the neutral surfaces. Panel/field and
decorative-border/selection derivations stay in the maintained CSS.

Ordinary solid core/button colors use the source's actual resting fill
for default hover/press mixes, including native global/block-type
and local preset/custom overrides. Explicit native state colors take
precedence where supported. WordPress emits its native preset classes
with important color declarations, and local custom colors are inline.
A narrowly qualified state rule for the existing button owner is
therefore important only while a supported authored solid action is
hovered/pressed, never at rest or in forced colors. The bridge does
not add a public class or mutate saved content; it uses the existing
render/preview input adapter and source-derived state expressions.
Explicit variants, gradients, translucent/unsupported action colors,
and intentional developer CSS retain native behavior. A user-selected
foreground/background can have inadequate contrast; preserve the
choice and native contrast warnings rather than automatically changing
the authored color. The default framework contrast targets remain
unchanged; no blanket AAA guarantee is implied.

Native saved settings apply after reload. Live unsaved Site Editor
synchronization beyond native WordPress behavior remains Batch 15.
Only the optional reference theme is changed; core distributions and
public documentation website remain independent.


## Batch 12 — native layout, spacing and responsive geometry

The reference theme's native Layout settings own the independent editorial
content width (42rem default), wide width (generated from the maintained
UIBMS container), site padding and block gap. The default inline gutter
and gap are generated from the existing container and stack declarations
and resolve the active density token. Native spacing presets, custom
units, per-block padding/margin/gap, local content widths, alignment,
template parts and patterns remain WordPress-owned. There is no separate
layout setting store or JavaScript layout engine.

Page and single templates give the native Post Content block full
alignment inside the root constrained main container. Its own constrained
layout then controls ordinary and wide content; WordPress's native
root-padding-aware alignment calculates full-width escape using the
actual configured padding. This avoids accidentally nesting a wide
child in an ordinary-width Post Content box. Header and footer remain
native editable template parts on the shared editorial rail.

The optional reference-only layout stylesheet adds intrinsic safeguards
to native WordPress owners. Equal automatic Columns that allow stacking
use the maintained UIBMS grid minimum, bounded by 100% of their own
available width. The native flex algorithm accounts for the actual gap
and wraps when the items cannot fit. The single important declaration
overrides WordPress's own forced desktop nowrap only for these automatic
columns; explicit flex-basis ratios and the no-stack choice retain
native behavior. Native Row, Stack, Grid, Query and Terms keep their
own layout, explicit track counts, gaps, margins and order. The native
flow margin and flex/grid gap each have one owner.

Ordinary Media/Text blocks that allow stacking also respond to their
own container at WordPress's existing 600px breakpoint, including
narrow desktop columns. The native media position and crop, explicit
ratios and no-stack option remain intact; the content inset derives
from the existing density token, and RTL text direction is preserved.
The container query only establishes containment in normal flow,
constrained, editor-root or column contexts, not arbitrary intrinsic
flex items. Cover retains native dimensions, crop, overlay, layout and
content positioning. Navigation retains the native responsive menu,
keyboard/focus and overlay behavior. No generic structural element
is turned into a layout or surface.

These safeguards are generated as an extra reference-theme stylesheet,
with the same rules scoped to the existing editor canvas. The standalone
WordPress adapter and universal CSS distribution remain unchanged.
Explicit widths, custom layout variants, nowrap and custom CSS are
author choices; not every unreasonable dimension can be made responsive
without changing that intent. Broader component shape-rail and media
geometry coverage remains Batches 13–14. No public documentation website
publication is part of this batch.

## Batch 13 — contextual component configuration (draft)

The initial component work extends the existing input adapter, not the
universal framework or native block attributes. The native outline variation's default padding is generated from the same
source-owned button formula as the fill variant. Native resolved element,
block, variation and local radius/border inputs feed the formula. Its
native border and color/state ownership remain independent; manual
outline padding opts out. Qualified explicit outside/no-button text
search radius and border inputs feed the maintained field/action rails.
An authored ordinary accordion surface with a supported uniform border
and no manual padding uses the maintained surface rail; its native
heading and panel semantics stay intact. The accordion toggle uses the
source target and gap, and removes only WordPress's decorative hover
underline (authored text decoration and keyboard focus remain). A list
with an explicitly authored uniform border and no manual padding uses
that same surface rail plus the independently maintained marker inset.
Table cell padding follows the native table declaration independently of
the figure padding; WordPress retains cell borders and variants.

This draft deliberately does not infer a global border for nested lists,
or rewrite WordPress's
inside-search composite inline geometry. Existing native details,
navigation, pagination and social-link mappings retain native controls,
layout, icon/brand choices and source geometry; their full contextual
coverage and remaining inside search/variant cases are not claimed here.
Global/live editing scope and media geometry remain the later batches.
No new public classes, settings, runtime calculations or saved block
metadata. Shared normalization cases and native editor/frontend checks
are added; validation evidence and completion status are pending.

The inside-search composite takes the native uniform inner radius and
actual outer border as separate inputs. Its wrapper uses the maintained
bounded composite radius and structural inset; WordPress's generated
inner-radius-plus-4px wrapper declaration is replaced only for qualified
native values. That one scoped important declaration is necessary to
supersede the native calculated inline radius, not an author's inner
radius, border, width or arbitrary CSS. The inner field's rail uses the
source's borderless rule; the independently bordered button uses its
own native global element input. Expandable search stays native.
The palette test also waits for iframe stylesheet readiness before
measuring colors; expected colors and tolerances are unchanged.

## Batch 14 — native media geometry (draft)

The existing Group frame input adapter now also recognizes a sole ordinary
uncaptioned native Video and a 100%-width Image with a native aspect ratio
and automatic height. For explicit asymmetric, completely known px/rem
padding, CSS bounds the circular inner radius by the largest inset;
this is a conservative bound, not a claim of true concentricity when
insets differ. Uniform padding keeps the existing exact relationship.
Native margins, child borders, explicit image height, links, captions,
lightbox, custom variants and configured Studio scroll video remain
independent. No added wrappers, metadata, media editor or runtime
measurement. Native Cover, Gallery, Featured Image and Media/Text
keep their own dimensions, crop, focal point and responsive sources.
The shared input fixtures verify qualification and fallback. Installed
WordPress and separate Studio coexistence passed on the Batch 14 revision
([PR #42](https://github.com/UIBMS/UIBMSCSS/pull/42)); Batch 16 retests
the final candidate.

## Batch 15 — Native Site Editor integration (draft)

Appearance > Editor > Styles remains the primary interface for WordPress
colors, typography, fonts, layout, spacing and individual block styles.
The existing UIBMS Appearance settings page provides baseline profiles
only, using the native Settings API, a native Site Editor link, per-profile
reset and the existing all-profile reset. Existing option values are retained.
The native theme JSON cache is invalidated on a profile update.

The Site Editor geometry bridge now reads the edited native Global Styles
entity through the public core-data selector (no experimental selector,
private slot, dispatch, second save, or persistent state). The server exposes
the existing authorized entity ID and separate native base-origin inputs.
The existing plan functions then receive current native authored values for
supported geometry and local/block-type solid action colors, including
unsaved resets. CSS still computes the relationships. Missing/unauthorized
entities fall back to the existing saved snapshot; ordinary Post Editor
and public frontend use saved settings.

Native undo, save, revision history and block content stay under Gutenberg
ownership. Site-wide UIBMS profiles and the server-projected semantic root
roles still require save and reload for full parity; native controls preview
their own styles normally. Do not promise live root-role preview through a
private canvas hook or inject a competing editor-wide stylesheet. Installed
Site Editor preview/save/reset/undo/revision and authorization evidence
passed on the Batch 15 revision ([PR #43](https://github.com/UIBMS/UIBMSCSS/pull/43)).
Revision application used the native data API, not the revision browser UI.

The native linked-corner and complete uniform per-side border representations
are normalized at their input owner before the existing CSS formula consumes
them. Incomplete, conflicting, or genuinely different corners/sides remain
native. No corner or border metadata is rewritten in a saved block.

## Theme page building — full-width sections (v0.0.3 candidate)

The normal Page and Single templates already permit top-level native full
alignment. A block nested inside an ordinary content-width Group cannot
escape that Group just by requesting full alignment; the parent owns the
available width. Move the section to the top-level page content or align
the parent to full. WordPress may omit the wide/full toolbar options in
flow, flex and grid parents because children already belong to that layout.

For deliberate full-width pages, select **Full-width Sections** (site header
and footer, no generated page title) or **Blank Full-width Canvas** (no theme
header, footer or generated title) in the native page Template control. Both
use one full-aligned native Content block with a constrained inner layout,
so individual children can choose ordinary, wide or full alignment.
Adjacent top-level sections have an editable native local block gap of
zero; no global spacing preference is changed. Add an appropriate H1 in
the content of title-free pages.

Search the ordinary Gutenberg block inserter for **UIBMS Section** (full
outer native Group/semantic section, constrained inner text) or
**UIBMS Full-width Container** (full outer native Group with unconstrained
flow children, useful for edge-to-edge media). These are native Group
variations registered in PHP using WordPress's supported filter.
There is no new custom block type, runtime, content schema, geometry
calculation, or independent configuration. Use native color, spacing,
layout, width, border and alignment controls. The latter variation has
no automatic text gutter; add native padding or a constrained inner
Group when placing readable text there. Custom local layouts, authored
padding, native template overrides and nested boundaries remain native.

The previous default templates and stored content are unchanged.
Existing customized templates are not overwritten on upgrade. The
new options are intended for top-level content; they do not force
arbitrarily nested blocks outside their owning layout. The
installed section suite checks the real native alignment toolbar,
inserter, template assignment, full-bleed outer and inner geometry,
native save/reparse, theme-independent Group markup and narrow RTL.
Final verification belongs to the exact candidate CI revision.

## Batch 18 — Recursive geometry candidate

Geometry is a structural input, not a decoration switch. Native Group, Columns and Column owners resolve the nearest ancestor context top-down in the render pass and editor block tree. Transparent structural wrappers transmit it without introducing a new inset. Each qualified owner publishes a private depth-local CSS value for descendants using the maintained concentric inset formula; explicit supported radius and padding (including zero) retain native ownership. Unsupported asymmetric geometry is not guessed. All arithmetic remains in CSS, and no new block attributes or saved classes are introduced. PHP 8.3 is the candidate minimum; installed browser checks run on Chromium, Firefox and WebKit. Cover derives its text or structural rail at the native outer layout owner; Media & Text derives the text rail at its existing content box, without padding the media grid or overriding its native crop/placement. All five owners have shared logic and installed browser acceptance tests; full native coverage is subject to those results.
