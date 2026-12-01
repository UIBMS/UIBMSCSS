# WP-02 — Global layout architecture

**Owner-approved scope:** Phase 1 defaults (HANDOVER.md), after WP-01 merged in [PR #53](https://github.com/UIBMS/UIBMSCSS/pull/53). Native WordPress rendering and UIBMSCSS remain independent. This candidate is experimental. Do not promote the package or proceed to WP-03 without validation and authorization.

## Permanent WordPress interpretation of CLS-004 (approved 2026-12-01)

Root [contributor instructions](../../AGENTS.md) and [architecture](../../docs/ARCHITECTURE.md) remain authoritative. Preserve semantic HTML and native WordPress classes/attributes; reuse existing meaningful UIBMS components and contextual selectors. Native block style variations are legitimate. Additional WordPress-specific classes are permitted only for a distinct, documented component, layout or functional responsibility that the native structures and shared components cannot adequately express. A clear semantic class is preferable to a fragile selector. Keep such classes within the WordPress integration; do not extend the universal CSS distribution merely to solve a theme-specific problem. Reuse shared style/geometry rules, avoid utility-class combinatorics, redundant wrappers and classes/data attributes solely to activate mathematical geometry. This is an interpretation of CLS-004, not a relaxation of GEO-002, TOK-005 or TOK-011. No extra public class is needed by WP-02.

## Independent inputs and owners

| Input | Factory default | Owner |
| --- | --- | --- |
| Website container | Fluid | Existing versioned supplementary appearance option, site-layout axis; only the layout mode, not a second style record |
| Contained/boxed maximum | 90rem | Native theme.json settings.custom.uibms.siteWidth; WordPress emits the custom property, child/theme/global settings can override it |
| Content rail | 70ch | Native theme.json settings.layout.contentSize and native Global Styles |
| Wide rail | 80rem | Native theme.json settings.layout.wideSize and native Global Styles |
| Full alignment | Native alignfull | Native layout engine and the owning region |
| Gutter and gaps | Automatic | Existing --space/source-derived container and stack gap, native Global Styles and local attributes own explicit overrides |
| Section height | Content-driven | Native Group/Cover and block dimensions; no imposed global section height |
| Sidebar | None by default | Native template compositions; detailed optional sidebar layouts in WP-08 |

The previous compiler generated wideSize from the independent framework container token (72rem); the source base only declared 42rem contentSize. The approved WordPress values are declared in theme.base.json rather than redefining core tokens. Native custom settings are documented in the [WordPress Theme Handbook](https://developer.wordpress.org/themes/global-settings-and-styles/settings/custom/). The native content/wide controls and local layout attributes remain authoritative. The supplementary profile selects fluid/contained/boxed only; it uses the established WP-01 Inherit/Automatic/Custom preset contract, no new option. A dedicated native-style editor for the outer custom width and richer presets is later builder work; no second width input database.

## Layout geometry

Fluid spans its available parent. Contained is centered and bounded by the native maximum. Boxed uses the same maximum with an independent, density-derived outer margin on both axes; it does not force any accent background, outer radius, border or shadow. Native .wp-site-blocks is the owning shell; a canvas-local native root is the equivalent editor owner. The width is the smaller of the selected maximum and available space minus two outer gutters, bounded at zero. Native root padding-aware alignment is preserved. Full means the owning region, not an arbitrary viewport; nested constrained groups and local sizes stay native.

Resolve the inherited native content and wide length values at body/canvas typography through private CSS registered length-percentage inputs. This avoids inconsistent 70ch heading/paragraph rails caused by resolving ch independently on each child. The native layout variables are projected at the root and native per-block sizes and explicit overrides remain authoritative. Gutenberg's post-only root emits literal max-width values, so the existing editor-only bridge projects the already resolved CSS rail into top-level inherited-width block wrappers. Native template local sizes, root flow, explicit block dimensions and full/float alignment remain native. No JS size measurement or arithmetic, persisted derived values, hardcoded pixel approximation or new geometry class. Unregistered-property fallback retains native CSS width substitution. Unsupported authored values outside the registered length/valid width keyword grammar need native regression evidence before broadening; the current target browsers support registration. Native global and local width overrides and reset must be exercised on the installed theme.

A native root containing a direct main and no intentional top-level floats is a minimum-viewport-height flex column; main expands, footer stays in normal flow. Long content grows normally. The viewport minimum subtracts the actual native admin-bar variable and boxed outer margins, with vh fallback and svh enhancement. Ordinary post editing canvases are not forced to a document-height flex layout. Header/footer compositions and detailed template assignment work remain WP-06/07/08.

## Validation

- Generated theme defaults, nine profile entries (eight maintained existing appearance axes plus website container), source-derived spacing, matching scoped editor rules and package reproducibility.
- Installed native content/wide controls, actual 70ch rail at body typography, custom widths and reset, zero/native gutters/gaps, nested layout, Cover/Media & Text, RTL, enlarged typography, editor isolation, native serialization. The previous 42rem/72rem pixel assertions are updated to test approved inputs rather than weakened.
- Fluid, contained and boxed at wide/mobile viewport; full alignment reaches shell edges; native custom maximum 76rem; matching actual editor canvas root; short-page footer normal flow. Existing full-width native section inserter and templates remain; test actual 70ch instead of 672px.
- No changes to shared framework CSS, core appearance defaults, generated files by hand, CI, dependencies or Animation Studio. CI-001 selects WordPress tests; exact-head gates must pass. Real Safari/device and assistive-technology testing remain open. No accessibility certification claim.
