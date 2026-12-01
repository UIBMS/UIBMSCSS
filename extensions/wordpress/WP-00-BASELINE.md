# WP-00 — WordPress theme specification and baseline audit

**Recorded:** 2026-12-01.  
**Scope:** documentation and read-only source/evidence assessment; no functional code, package, dependency, generated CSS, workflow, public release or Animation Studio changes.  
**Product requirements:** [HANDOVER.md](HANDOVER.md), §5 (245 approved defaults in ten phases).  
**Engineering authority:** [AGENTS.md](../../AGENTS.md) and [docs/ARCHITECTURE.md](../../docs/ARCHITECTURE.md).  
**Active roadmap:** WP-00–WP-19 in HANDOVER.md §7, linked from [ROADMAP.md](ROADMAP.md).  
**Baseline:** [`c1bab79a8e119d1e4ba5c29392537ce9139e8fbd`](https://github.com/UIBMS/UIBMSCSS/commit/c1bab79a8e119d1e4ba5c29392537ce9139e8fbd), main merge of navigation PR #50. Handover PR #51 was the only open PR at inspection; initial head `9853514ccf43714bbc23dec1be984f267124954b`. WP-00 documentation is consolidated in that PR so the requirements and audit arrive together.

## 1. Executive conclusion and scope

The reference theme is an experimental native block theme with existing integration infrastructure. Preserve it; do not start a parallel implementation or duplicate the independent UIBMSCSS design system. Historical Batches 1–18 are not WP-00–WP-19.

The complete approved requirements remain in HANDOVER.md. This register traces each row to its next proof or development batch. Source aligned means implementation/default observed in maintained source, not a fully verified feature. Partial includes narrower existing support. Missing means the composition/setting/builder was not found in inspected source, not that WordPress core lacks the capability. Native/policy means native behavior or an architectural prohibition must be validated on the actual package. Conflict identifies a concrete mismatch or default requiring replacement. Deferred is explicitly outside current scope.

| Classification | Requirements |
| --- | ---: |
| Source aligned | 62 |
| Partial | 98 |
| Missing | 54 |
| Conflict | 13 |
| Native/policy; verify | 15 |
| Deferred | 3 |

Total: **245**, one row per approval. These classifications are engineering triage, not feature completion percentages. No row is claimed exhaustively verified on the WP-00 candidate. Historical evidence is recorded separately.

### Confirmed source findings

- Metadata: UIBMS Reference **0.0.4**, WordPress minimum **6.9**, PHP **8.3**, MIT, text domain uibms-reference. Preserve slug/options/templates and user records until migration is tested. Older 0.0.2/PHP 7.4 acceptance statements are historical.
- theme.base.json: contentSize **42rem**, no wideSize, root padding-aware alignment true, appearanceTools enabled, units px/em/rem/%/vw/vh. Approved 70ch/80rem/90rem and independent fluid/contained/boxed shell not represented. Core reading token 65ch (Technical 72ch) stays independent.
- Standard Page and Single already use full-aligned native Post Content with constrained inner layout. Full-width Sections and Blank Full-width Canvas templates and native Group variations UIBMS Section/UIBMS Full-width Container already exist. Preserve them; prove standard full alignment and owning-region limits. Do not invent a custom Section block or negative viewport-margin hack.
- Header: native site-title/navigation flex group with mobile overlay. Footer: separator and site title. Single: title, date, featured image, Post Content. Index: static Latest posts heading, inherited native Query Loop, title/date/excerpt, native pagination. Five bundled templates (index, page, single, uibms-sections, uibms-canvas), no dedicated archive hierarchy or bundled patterns directory. Visual builders not present in the inspected theme.
- appearance.php uses sanitized enum option uibms_reference_appearance with per-axis reset, defaults, cache invalidation and native Site Editor link; save/reload required. Compiler excludes material and experimental palettes. Existing enum profiles are not custom presets or the complete approved appearance system.
- colors.php reads native Global Styles and projects supported semantic colors/action states without second Global Styles record. Typography compiler projects source headings, family stacks and fluid presets. Native Font Library and native styles are preferred owners.
- geometry.php and editor-only geometry-editor.js normalize supported authored input, with native global/local ownership and private render metadata; no JS geometry measurement or derived geometry persisted in content. Current bridge validates limited circular length/uniform border values, explicit zero and particular native owners; unsupported asymmetry/calc/percentage remain native. Recursive Group/Columns/Column, Cover and Media & Text are existing foundations. Extend only owner-specific verified relationships.
- functions.php loads shared core, adapter and layout bundles, scoped in editor canvas. Preserve native structural block CSS and semantics; no broad unlayered !important overrides. Current adapter is not a replacement editor or plugin.
- catalogue.json classifies 106 WordPress 6.9 metadata entries; coverage.json distinguishes measured/composition/metadata-only/native-exclusion. Not exhaustive live visual/accessibility coverage. Build generated packages through maintained tooling.

## 2. Source/evidence register

Paths refer to inspected baseline unless marked historical. Named suites identify current or planned evidence; verify actual exact-head run/job/step identity before crediting a requirement.

| Code | Source / authoritative owner | Existing proof or next evidence |
| --- | --- | --- |
| L | [theme.base.json](theme/theme.base.json), [layout.css](layout.css), [layout compiler](../../tools/wordpress-layout.cjs); native layout engine owns width/align/gap; theme owns defaults | wordpress-layout.py, wordpress-sections.py, wordpress-geometry-hierarchy.py; add site shell/nested width |
| S | [sections.php](theme/sections.php), [section template](theme/templates/uibms-sections.html), [canvas](theme/templates/uibms-canvas.html); native Group/Post Content/templates | wordpress-sections.py; serialization/reparse, actual toolbar, narrow RTL |
| Y | [typography tokens](../../src/tokens/typography.css), [profiles](../../src/profiles/typography.css), [elements](../../src/elements/typography.css), [projection](../../tools/wordpress-typography.cjs) | wordpress-typography.py; broaden actual font/root/local tests |
| A | [appearance.php](theme/appearance.php), [colors.php](theme/colors.php), [appearance compiler](../../tools/wordpress-appearance.cjs), [color compiler](../../tools/wordpress-colors.cjs), Global Styles and Font Library | wordpress-appearance.py, wordpress-colors.py, wordpress-site-editor.py, wordpress-colors.test.cjs; ownership/custom presets/preview/migration |
| G | [geometry.php](theme/geometry.php), [geometry-editor.js](theme/geometry-editor.js), [geometry ownership](geometry-ownership.json), [generator](../../tools/wordpress-geometry.cjs), GEO-002 | wordpress-geometry.test.cjs, wordpress-geometry.py, wordpress-geometry-hierarchy.py, wordpress-media.py; CSS geometry, zero/reset/parity |
| H | [header.html](theme/parts/header.html), native Navigation and template parts | wordpress-theme.py, wordpress-candidate.py; add Header Builder, assignment and one-list drawer tests |
| N | Framework shared navigation [architecture](../../docs/ARCHITECTURE.md#native-first-responsive-navigation-and-behavior), [PR #48](https://github.com/UIBMS/UIBMSCSS/pull/48), [#49](https://github.com/UIBMS/UIBMSCSS/pull/49), [#50](https://github.com/UIBMS/UIBMSCSS/pull/50) | Reuse nav-horizontal/nav-vertical/nav-mega, shared disclosure, drawer, two-stroke SVG morph; native WP integration proof needed |
| F | [footer.html](theme/parts/footer.html), native template parts | Add two-row, custom composition, empty row, short page, responsive RTL, editor save and assignment |
| T | [templates](theme/templates/), [theme.base.json](theme/theme.base.json), native hierarchy/wp_template/wp_template_part | wordpress-theme.py, wordpress-sections.py, wordpress-candidate-lifecycle.py; add assignment/Reading settings/hierarchy/overrides |
| Q | [index.html](theme/templates/index.html); inherited Query Loop/Post Template/Query Pagination | Existing native serialization/pagination; add post card, main term/author/search query, numbered no-JS pagination and featured deduplication |
| J | [single.html](theme/templates/single.html); dynamic post blocks and Post Content | Add post template/content integrity, missing metadata/image, navigation, comments, print and related query |
| B | [catalogue](catalogue.json), [coverage](coverage.json), [adapter](../../src/integrations/wordpress.css), [functions.php](theme/functions.php) | wordpress.test.cjs, wordpress-coverage.test.cjs, wordpress.py, wordpress-theme.py, wordpress-candidate.py; stable native block inventory and missing controls/portability |
| P | Native WP patterns and synced records; no bundled theme/patterns directory | Add native unsynced/synced insertion, overrides, JSON round-trip, starter/composition; no auto-import |
| U | appearance.php settings page and native Site Editor; no complete unified builder | Shared controls and real draft preview, authorization, publish, reopen, reset, revision/restore, safe imports |
| R | [metadata](theme/style.css), [packager](../../tools/wordpress-theme.cjs), [README](README.md) | wordpress-theme.test.cjs, wordpress-candidate-package.py, wordpress-candidate-lifecycle.py; reproducible ZIP and migration; private candidates only |
| V | [WordPress workflow](../../.github/workflows/wordpress-draft.yml), [core workflow](../../.github/workflows/validate.yml), [acceptance](ACCEPTANCE.md) | Build, browser/installed, lifecycle, evidence/manual testing |

## 3. Historical evidence

- Baseline main push [Pages run 46599127026](https://github.com/UIBMS/UIBMSCSS/actions/runs/46599127026) reports success (deployment metadata, not visual inspection).
- Legacy Batch 18 [PR #47](https://github.com/UIBMS/UIBMSCSS/pull/47), head 2c2ea8969ed63464f307cffd66bb9fd8ff1493cc: [core 46492405418](https://github.com/UIBMS/UIBMSCSS/actions/runs/46492405418) six successful jobs, [WordPress 46492405370](https://github.com/UIBMS/UIBMSCSS/actions/runs/46492405370) six successful jobs, three adapter and three installed WP 6.9/PHP 8.3. Full installed regression and upgrade/switch/rollback steps ran on Chromium only; Firefox/WebKit explicitly skipped those steps. Candidate representative suites are valuable, not blanket parity.
- Native sections v0.0.3 [PR #45](https://github.com/UIBMS/UIBMSCSS/pull/45), head 282ba570af2d21113c36a7d6fae2e3704d21b2e0: [WordPress 46466448095](https://github.com/UIBMS/UIBMSCSS/actions/runs/46466448095) seven successful jobs including historical PHP 7.4 Chromium job. Current metadata/workflow use PHP 8.3.
- Navigation morph [PR #50](https://github.com/UIBMS/UIBMSCSS/pull/50) head 229cab4417a483cb2cbee7f7442282bd9bf2528f: [core 46596792755](https://github.com/UIBMS/UIBMSCSS/actions/runs/46596792755) reports success; no WordPress run for navigation-only head.

WP-00 requires existing workflows on final PR head. Inspect every job/step and report skipped coverage; no previous-head result substitutes. No local build, installed run, binary ZIP inspection, physical device, screen reader or independent accessibility audit performed during this read-only audit. Actual artifact proof remains required.

## 4. Property ownership and WP-01 entry contract

| Property family | Authoritative source | Required contract |
| --- | --- | --- |
| Core tokens, geometry, semantic color/elevation | Maintained core, AGENTS.md, architecture | Source formulas; projections consume rather than fork. Concentric shared inset radius max(0, outer radius - padding - border); tangent text rail max(density padding, radius - border) where applicable. Preserve target, focus, RTL, independent media/icon geometry and explicit overrides. |
| Theme layout defaults | theme.base.json and existing build projection | 70ch/80rem/90rem theme-specific; native width/align/gap and authored values remain authoritative. Full fills owning region, not arbitrarily viewport. |
| Native global/block colors, fonts, typography, layout, spacing and borders | Native Global Styles / theme.json resolved origins / Font Library | Prove property-by-property core/theme/child-theme/user/local precedence rather than assume linear cascade. Supported solid action states use source math; gradients/unsupported values stay native. |
| Local block size, radius, border, inset, gap, layout and media | Native attributes/preset classes/author style, native semantics | Existing narrow validated inputs; derive at owning component in CSS. Unsupported inputs remain native; zero, removal/reset, asymmetry and independent media settings preserved. |
| Extra appearance axes | Existing supplementary enum and maintained CSS catalogue | Migrate carefully to minimal versioned genuine gaps. Native-representable palette colors remain Global Styles-owned. Preset definitions reference owners, not a second style DB. Materials curated; conditional assets. |
| Templates/parts | wp_template/wp_template_part | User changes persist, native assignments first, additional conditions only genuine gaps; preserve theme-specific IDs and Reading settings. |
| Navigation | Native navigation record, one live authored list | Reuse shared drawer/disclosure; native semantics; no duplicate menus or custom focus traps. |
| Post/page content and individual overrides | Native content, block attributes, native template assignment | Extra per-post settings only verified gaps; never rewrite serialization for derived geometry. |
| Query/pagination/comments | Native WordPress | Extend contextual queries only where needed; preserve main query/relevance/taxonomy/pagination/Discussion. |
| Patterns and starters | Native pattern library and user records | Native unsynced/synced; explicit consent, no automatic import/overwrite. |
| Presets/history/import/export | Native revisions/settings; versioned supplement only gaps | Capabilities/nonce/REST authorization/schema/value validation/conflict review. Derived CSS is output, not authority. Theme export is not whole website backup. |

WP-01 must reconcile current enum normalization (missing, invalid and reset map to factory defaults) with Inherit/Automatic/Custom. Preserve existing records; differentiate absent, explicit zero, removal/reset and invalid input; test native-to-effective ownership, cascade, contextual overrides and migration on installed WP. Start with existing color, button/Group geometry and native layout/typography bridges. No new geometry runtime, CSS parser, arbitrary public classes or duplicate database.

## 5. Requirement traceability matrix

IDs are stable positional identifiers in HANDOVER.md P1–P10; exact approved values copied unchanged. Primary closure/proof batch is not a claim that later cross-cutting QA is unnecessary. Evidence codes resolve in §2 and gap IDs in §6.


### P1 (17)

| ID | Approved setting | Approved value | Baseline | Primary batch | Gap / evidence |
| --- | --- | --- | --- | --- | --- |
| P1-01 | Website container | Fluid | Missing | WP-02 | L0 (L) |
| P1-02 | Contained maximum width | 90rem | Missing | WP-02 | L0 (L) |
| P1-03 | Content width | 70ch | Conflict | WP-02 | L1 (L) |
| P1-04 | Wide width | 80rem | Conflict | WP-02 | L1 (L) |
| P1-05 | Full-width alignment | Enabled | Partial | WP-02 | L2 (L,S) |
| P1-06 | Custom content widths | Enabled | Partial | WP-02 | L2 (L,S) |
| P1-07 | Root padding-aware alignment | Enabled | Source aligned | WP-02 | L3 (L) |
| P1-08 | Website gutters | Automatic | Partial | WP-02 | L4 (L,G) |
| P1-09 | Section spacing | Automatic | Partial | WP-02 | L4 (L,G) |
| P1-10 | Block spacing | Automatic | Partial | WP-02 | L4 (L,G) |
| P1-11 | Default section height | Content-driven | Partial | WP-02 | L5 (L,S) |
| P1-12 | Default layout | Constrained flow | Source aligned | WP-02 | L6 (T,L) |
| P1-13 | Sidebar | None | Source aligned | WP-02 | L6 (T,L) |
| P1-14 | Responsive behaviour | Intrinsic / automatic | Partial | WP-02 | L5 (L,S) |
| P1-15 | Page vertical layout | Header, expanding main, footer | Missing | WP-02 | L7 (T,L) |
| P1-16 | User overrides | Enabled | Partial | WP-01 | L8 (L,G) |
| P1-17 | Editor and frontend layout parity | Required | Partial | WP-02 | L9 (L,G,V) |

### P2 (20)

| ID | Approved setting | Approved value | Baseline | Primary batch | Gap / evidence |
| --- | --- | --- | --- | --- | --- |
| P2-01 | Typography profile | Default | Source aligned | WP-03 | Y0 (Y,A) |
| P2-02 | Body font | System Sans | Source aligned | WP-03 | Y0 (Y,A) |
| P2-03 | Heading font | Inherited | Partial | WP-03 | Y1 (Y) |
| P2-04 | Code font | System Monospace | Partial | WP-03 | Y1 (Y) |
| P2-05 | Root font size | Browser preference | Partial | WP-03 | Y1 (Y) |
| P2-06 | Body font size | 1rem | Source aligned | WP-03 | Y0 (Y,A) |
| P2-07 | Body font weight | 400 | Partial | WP-03 | Y1 (Y) |
| P2-08 | Body line height | 1.6 | Source aligned | WP-03 | Y0 (Y,A) |
| P2-09 | Heading font weight | 650, where supported | Source aligned | WP-03 | Y2 (Y) |
| P2-10 | Heading line height | 1.2 | Source aligned | WP-03 | Y2 (Y) |
| P2-11 | Heading sizes | Existing UIBMS scale | Source aligned | WP-03 | Y2 (Y) |
| P2-12 | Fluid headings | Existing bounded H1/H2 formulas | Source aligned | WP-03 | Y2 (Y) |
| P2-13 | Letter spacing | Normal | Partial | WP-03 | Y1 (Y) |
| P2-14 | Reading width | 70ch | Conflict | WP-02 | Y3 (Y,L) |
| P2-15 | Component geometry | GEO-002 | Partial | WP-03 | Y4 (G,Y) |
| P2-16 | Native Font Library | Enabled | Partial | WP-03 | Y5 (A,Y) |
| P2-17 | External fonts by default | None | Native/policy; verify | WP-17 | Y6 (Y,A,V) |
| P2-18 | Individual element overrides | Enabled | Partial | WP-03 | Y5 (A,Y) |
| P2-19 | Native Global Styles | Primary configuration interface | Partial | WP-03 | Y5 (A,Y) |
| P2-20 | Editor and frontend parity | Required | Partial | WP-03 | Y7 (Y,G,V) |

### P3 (18)

| ID | Approved setting | Approved value | Baseline | Primary batch | Gap / evidence |
| --- | --- | --- | --- | --- | --- |
| P3-01 | Visual Header Builder | Enabled | Missing | WP-06 | H0 (H,U) |
| P3-02 | Custom header presets | Enabled | Missing | WP-06 | H0 (H,U) |
| P3-03 | Default layout | Classic | Partial | WP-06 | H1 (H) |
| P3-04 | Header width | Full | Partial | WP-06 | H2 (H,L) |
| P3-05 | Inner content width | 80rem | Partial | WP-06 | H2 (H,L) |
| P3-06 | Default rows | One | Source aligned | WP-06 | H3 (H) |
| P3-07 | Logo position | Start | Partial | WP-06 | H1 (H) |
| P3-08 | Navigation position | End | Source aligned | WP-06 | H3 (H) |
| P3-09 | Height and spacing | Automatic / GEO-002 | Partial | WP-06 | H4 (H,G) |
| P3-10 | Navigation orientation | Horizontal | Source aligned | WP-06 | H3 (H) |
| P3-11 | Background | Inherited | Source aligned | WP-06 | H5 (H) |
| P3-12 | Border and shadow | None | Source aligned | WP-06 | H5 (H) |
| P3-13 | Sticky and transparent modes | Disabled | Source aligned | WP-06 | H5 (H) |
| P3-14 | Mobile navigation | Drawer | Partial | WP-06 | H6 (H,N) |
| P3-15 | Navigation source | Native WordPress | Source aligned | WP-06 | H7 (H) |
| P3-16 | Shared primary navigation list | Required | Source aligned | WP-06 | H7 (H) |
| P3-17 | Custom header assignments | Enabled | Missing | WP-06 | H0 (H,U) |
| P3-18 | Editor and frontend parity | Required | Partial | WP-06 | H8 (H,V) |

### P4 (20)

| ID | Approved setting | Approved value | Baseline | Primary batch | Gap / evidence |
| --- | --- | --- | --- | --- | --- |
| P4-01 | Visual Footer Builder | Enabled | Missing | WP-07 | F0 (F,U) |
| P4-02 | Custom footer presets | Enabled | Missing | WP-07 | F0 (F,U) |
| P4-03 | Default layout | Classic | Conflict | WP-07 | F1 (F) |
| P4-04 | Default rows | Two | Conflict | WP-07 | F1 (F) |
| P4-05 | Footer width | Full website container | Partial | WP-07 | F2 (F,L) |
| P4-06 | Inner content width | 80rem | Partial | WP-07 | F2 (F,L) |
| P4-07 | Main row | Site identity and optional navigation | Conflict | WP-07 | F1 (F) |
| P4-08 | Bottom row | Editable copyright | Conflict | WP-07 | F1 (F) |
| P4-09 | Column sizing | Intrinsic / automatic | Partial | WP-07 | F2 (F,L) |
| P4-10 | Height and spacing | Automatic / GEO-002 | Partial | WP-07 | F3 (F,G) |
| P4-11 | Appearance and typography | Inherited | Source aligned | WP-07 | F4 (F) |
| P4-12 | Border and shadow | None | Source aligned | WP-07 | F4 (F) |
| P4-13 | Empty rows | Collapse automatically | Missing | WP-07 | F5 (F) |
| P4-14 | Mobile layout | Automatic stacking | Missing | WP-07 | F5 (F) |
| P4-15 | Footer positioning | Normal document flow | Source aligned | WP-07 | F6 (F) |
| P4-16 | Footer on short pages | Naturally at bottom | Missing | WP-02 | F7 (F,L) |
| P4-17 | Custom footer assignments | Enabled | Missing | WP-07 | F0 (F,U) |
| P4-18 | Native template parts | Required | Source aligned | WP-07 | F8 (F,T) |
| P4-19 | Mandatory UIBMS branding | None | Source aligned | WP-07 | F8 (F,T) |
| P4-20 | Editor and frontend parity | Required | Partial | WP-07 | F9 (F,V) |

### P5 (22)

| ID | Approved setting | Approved value | Baseline | Primary batch | Gap / evidence |
| --- | --- | --- | --- | --- | --- |
| P5-01 | Visual Template Builder | Enabled | Missing | WP-08 | T0 (T,U) |
| P5-02 | Custom user templates | Enabled | Native/policy; verify | WP-08 | T1 (T) |
| P5-03 | Default page template | Standard | Source aligned | WP-08 | T2 (T) |
| P5-04 | Website container | Inherit — Fluid | Partial | WP-02 | T3 (L,T) |
| P5-05 | Default content width | 70ch | Conflict | WP-02 | T4 (L) |
| P5-06 | Wide alignment | 80rem | Conflict | WP-02 | T4 (L) |
| P5-07 | Full-width sections | Supported in all applicable templates | Partial | WP-02 | T5 (S,T,L) |
| P5-08 | Default header | Inherit global header | Source aligned | WP-08 | T2 (T) |
| P5-09 | Default footer | Inherit global footer | Source aligned | WP-08 | T2 (T) |
| P5-10 | Default sidebar | None | Source aligned | WP-08 | T2 (T) |
| P5-11 | Page title | Visible / H1 | Source aligned | WP-08 | T2 (T) |
| P5-12 | Page title alignment | Logical start | Partial | WP-08 | T6 (T) |
| P5-13 | Featured image | Hidden on standard pages | Source aligned | WP-08 | T2 (T) |
| P5-14 | Breadcrumbs | Disabled | Source aligned | WP-08 | T2 (T) |
| P5-15 | Hero section | Disabled by default | Source aligned | WP-08 | T2 (T) |
| P5-16 | Content spacing | Automatic / GEO-002 | Partial | WP-02 | T7 (G,L) |
| P5-17 | Individual page overrides | Enabled | Missing | WP-08 | T0 (T,U) |
| P5-18 | Canvas templates | Enabled | Source aligned | WP-08 | T8 (S,T) |
| P5-19 | Native template hierarchy | Preserved | Partial | WP-08 | T9 (T) |
| P5-20 | Native template storage | Required | Native/policy; verify | WP-08 | T1 (T) |
| P5-21 | User customizations during updates | Preserved | Partial | WP-08 | T10 (T,V) |
| P5-22 | Editor and frontend parity | Required | Partial | WP-08 | T11 (T,V) |

### P6 (31)

| ID | Approved setting | Approved value | Baseline | Primary batch | Gap / evidence |
| --- | --- | --- | --- | --- | --- |
| P6-01 | Visual Archive Builder | Enabled | Missing | WP-10 | C1 (Q,U) |
| P6-02 | Visual Post Card Builder | Enabled | Missing | WP-09 | C0 (Q,U) |
| P6-03 | Custom archive and card presets | Enabled | Missing | WP-10 | C1 (Q,U) |
| P6-04 | Default archive layout | Card grid | Conflict | WP-10 | C2 (Q,L) |
| P6-05 | Archive width | Wide — 80rem | Conflict | WP-10 | C2 (Q,L) |
| P6-06 | Maximum default columns | Three | Conflict | WP-10 | C2 (Q,L) |
| P6-07 | Responsive columns | Intrinsic / automatic | Missing | WP-10 | C3 (Q) |
| P6-08 | Sidebar | None | Source aligned | WP-10 | C4 (Q) |
| P6-09 | Archive title | Visible | Source aligned | WP-10 | C4 (Q) |
| P6-10 | Archive description | Visible when available | Missing | WP-10 | C5 (Q) |
| P6-11 | Featured image | Visible when available | Missing | WP-09 | C6 (Q) |
| P6-12 | Image aspect ratio | 16:9 | Missing | WP-09 | C6 (Q) |
| P6-13 | Image fitting | Cover | Missing | WP-09 | C6 (Q) |
| P6-14 | Missing images | Omit without placeholder | Missing | WP-09 | C6 (Q) |
| P6-15 | Post title and category | Visible | Partial | WP-09 | C7 (Q) |
| P6-16 | Author and published date | Visible | Partial | WP-09 | C7 (Q) |
| P6-17 | Excerpt | Visible | Partial | WP-09 | C7 (Q) |
| P6-18 | Read more | Text link | Missing | WP-09 | C6 (Q) |
| P6-19 | Reading time and tags | Optional / disabled by default | Source aligned | WP-09 | C8 (Q) |
| P6-20 | Card background | Inherited | Missing | WP-09 | C9 (Q,G) |
| P6-21 | Card border | Subtle | Missing | WP-09 | C9 (Q,G) |
| P6-22 | Card shadow | None | Missing | WP-09 | C9 (Q,G) |
| P6-23 | Card geometry and spacing | Automatic / GEO-002 | Missing | WP-09 | C9 (Q,G) |
| P6-24 | Native archive query | Preserved | Source aligned | WP-10 | C10 (Q) |
| P6-25 | Posts per page | Inherit WordPress | Source aligned | WP-10 | C10 (Q) |
| P6-26 | Pagination | Numbered | Source aligned | WP-10 | C10 (Q) |
| P6-27 | Featured article sections | Optional | Missing | WP-10 | C3 (Q) |
| P6-28 | Visitor-facing filters | Disabled by default | Partial | WP-10 | C11 (Q) |
| P6-29 | Custom archive assignments | Enabled | Missing | WP-10 | C1 (Q,U) |
| P6-30 | Native Query Loop and Post Template | Primary architecture | Source aligned | WP-10 | C10 (Q) |
| P6-31 | Editor and frontend parity | Required | Partial | WP-10 | C12 (Q,V) |

### P7 (33)

| ID | Approved setting | Approved value | Baseline | Primary batch | Gap / evidence |
| --- | --- | --- | --- | --- | --- |
| P7-01 | Visual Post Builder | Enabled | Missing | WP-11 | J0 (J,U) |
| P7-02 | Custom post templates and presets | Enabled | Missing | WP-11 | J0 (J,U) |
| P7-03 | Default post layout | Classic editorial | Partial | WP-11 | J1 (J) |
| P7-04 | Article content width | 70ch | Conflict | WP-02 | J2 (J,L) |
| P7-05 | Wide and full-width blocks | Enabled | Partial | WP-02 | J3 (S,J,L) |
| P7-06 | Header and footer | Inherit global templates | Source aligned | WP-11 | J4 (J) |
| P7-07 | Sidebar | None | Source aligned | WP-11 | J4 (J) |
| P7-08 | Article title | Visible / H1 | Source aligned | WP-11 | J4 (J) |
| P7-09 | Title alignment | Logical start | Source aligned | WP-11 | J4 (J) |
| P7-10 | Category | Visible when available | Missing | WP-11 | J5 (J) |
| P7-11 | Author and published date | Visible | Missing | WP-11 | J5 (J) |
| P7-12 | Author avatar and modified date | Disabled | Source aligned | WP-11 | J7 (J) |
| P7-13 | Featured image | Visible when available | Source aligned | WP-11 | J4 (J) |
| P7-14 | Featured image width | Wide — 80rem | Partial | WP-11 | J6 (J) |
| P7-15 | Featured image aspect ratio | Original / no cropping | Partial | WP-11 | J6 (J) |
| P7-16 | Missing featured image | Omit | Partial | WP-11 | J6 (J) |
| P7-17 | Article excerpt above content | Disabled | Source aligned | WP-11 | J7 (J) |
| P7-18 | Breadcrumbs | Disabled | Source aligned | WP-11 | J7 (J) |
| P7-19 | Tags | Visible when available | Missing | WP-11 | J5 (J) |
| P7-20 | Author biography | Disabled by default | Source aligned | WP-11 | J7 (J) |
| P7-21 | Previous and next article navigation | Enabled | Missing | WP-11 | J5 (J) |
| P7-22 | Related articles | Optional / disabled by default | Source aligned | WP-11 | J7 (J) |
| P7-23 | Related article design | Reuse Post Card Builder | Missing | WP-11 | J5 (J) |
| P7-24 | Social sharing | Disabled by default | Source aligned | WP-11 | J7 (J) |
| P7-25 | Table of contents | Disabled by default | Source aligned | WP-11 | J7 (J) |
| P7-26 | Reading time and progress | Disabled by default | Source aligned | WP-11 | J7 (J) |
| P7-27 | Comments | Respect native WordPress settings | Missing | WP-11 | J5 (J) |
| P7-28 | Print-friendly styling | Enabled | Missing | WP-11 | J8 (J) |
| P7-29 | Article geometry and spacing | Automatic / GEO-002 | Partial | WP-11 | J9 (J,G) |
| P7-30 | Individual post overrides | Enabled | Missing | WP-11 | J0 (J,U) |
| P7-31 | Native template storage | Required | Source aligned | WP-11 | J10 (J,T) |
| P7-32 | Native Gutenberg article editing | Preserved | Source aligned | WP-11 | J10 (J,T) |
| P7-33 | Editor and frontend parity | Required | Partial | WP-11 | J11 (J,V) |

### P8 (28)

| ID | Approved setting | Approved value | Baseline | Primary batch | Gap / evidence |
| --- | --- | --- | --- | --- | --- |
| P8-01 | Global Block Configuration Builder | Enabled | Missing | WP-12 | B0 (B,U) |
| P8-02 | Native Gutenberg blocks | Primary content architecture | Source aligned | WP-12 | B1 (B,S) |
| P8-03 | Stable native block coverage | Comprehensive | Partial | WP-12 | B2 (B,V) |
| P8-04 | Native appearance tools | Enabled where supported | Source aligned | WP-12 | B1 (B,S) |
| P8-05 | Global per-block customization | Enabled | Partial | WP-12 | B3 (A,B,G) |
| P8-06 | Individual block overrides | Enabled | Partial | WP-12 | B3 (A,B,G) |
| P8-07 | Custom block presets | Enabled | Missing | WP-12 | B0 (B,U) |
| P8-08 | Custom typography and colors | Enabled | Partial | WP-12 | B3 (A,B,G) |
| P8-09 | Custom dimensions and spacing | Enabled | Partial | WP-12 | B3 (A,B,G) |
| P8-10 | Custom measurement units | Enabled where valid | Partial | WP-05 | B4 (G,B) |
| P8-11 | Advanced CSS mathematical values | Enabled with validation | Partial | WP-05 | B4 (G,B) |
| P8-12 | Automatic geometry | GEO-002 | Partial | WP-12 | B5 (G,B) |
| P8-13 | Native block styles and variations | Preferred | Source aligned | WP-13 | B6 (S,B) |
| P8-14 | Group and section defaults | Neutral / unstyled | Partial | WP-12 | B7 (G,L) |
| P8-15 | Full-width native layouts | Supported | Partial | WP-12 | B7 (G,L) |
| P8-16 | Responsive layout behaviour | Intrinsic / automatic | Partial | WP-12 | B7 (G,L) |
| P8-17 | Shared UIBMS components | Required | Partial | WP-12 | B5 (G,B) |
| P8-18 | Independent appearance axes | Preserved | Partial | WP-03 | B8 (A,G) |
| P8-19 | Contextual appearance overrides | Enabled | Partial | WP-03 | B8 (A,G) |
| P8-20 | New proprietary content blocks | Only for verified functional gaps | Source aligned | WP-13 | B9 (B,S) |
| P8-21 | Native WordPress classes | Preserved | Partial | WP-12 | B10 (B,V) |
| P8-22 | Content portability | Required | Partial | WP-12 | B10 (B,V) |
| P8-23 | Native editor experience | Preserved | Partial | WP-12 | B10 (B,V) |
| P8-24 | CSS-first frontend | Required | Partial | WP-17 | B11 (A,B,G) |
| P8-25 | Conditional asset loading | Required | Partial | WP-17 | B11 (A,B,G) |
| P8-26 | Mandatory additional plugins | None | Native/policy; verify | WP-17 | B12 (B,V) |
| P8-27 | Experimental Gutenberg dependencies | None | Native/policy; verify | WP-17 | B12 (B,V) |
| P8-28 | Editor and frontend parity | Required | Partial | WP-12 | B13 (B,V) |

### P9 (26)

| ID | Approved setting | Approved value | Baseline | Primary batch | Gap / evidence |
| --- | --- | --- | --- | --- | --- |
| P9-01 | Native WordPress pattern library | Primary architecture | Native/policy; verify | WP-14 | P0 (P) |
| P9-02 | Reusable section patterns | Enabled | Missing | WP-14 | P1 (P) |
| P9-03 | Complete page compositions | Enabled | Missing | WP-15 | P2 (P) |
| P9-04 | Coordinated website starter designs | Enabled | Missing | WP-15 | P2 (P) |
| P9-05 | Visual pattern creation and management | Enabled | Partial | WP-14 | P3 (P,U) |
| P9-06 | Bundled patterns | Unsynced / independently editable | Missing | WP-14 | P1 (P) |
| P9-07 | User-created patterns | Synced or unsynced | Native/policy; verify | WP-14 | P4 (P) |
| P9-08 | Supported synced content overrides | Enabled | Native/policy; verify | WP-14 | P4 (P) |
| P9-09 | Custom pattern categories | Enabled | Partial | WP-14 | P3 (P,U) |
| P9-10 | Pattern search and previews | Enabled | Partial | WP-14 | P3 (P,U) |
| P9-11 | Native pattern import and export | Enabled | Partial | WP-14 | P3 (P,U) |
| P9-12 | Starter page selection | Optional | Missing | WP-15 | P2 (P) |
| P9-13 | Blank page creation | Always available | Native/policy; verify | WP-15 | P5 (P,T) |
| P9-14 | Initial section library | Target 40–60 quality patterns | Missing | WP-14 | P1 (P) |
| P9-15 | Native Gutenberg blocks | Preferred throughout | Partial | WP-14 | P6 (P,B,G) |
| P9-16 | Global appearance inheritance | Required | Partial | WP-14 | P6 (P,B,G) |
| P9-17 | Local appearance overrides | Enabled | Partial | WP-14 | P6 (P,B,G) |
| P9-18 | Pattern geometry | Automatic / GEO-002 | Partial | WP-14 | P6 (P,B,G) |
| P9-19 | Shared UIBMS styling and CLS-004 | Required | Partial | WP-14 | P6 (P,B,G) |
| P9-20 | Content portability | Required | Partial | WP-14 | P6 (P,B,G) |
| P9-21 | Additional frontend runtime | None unless necessary | Native/policy; verify | WP-17 | P7 (P,V) |
| P9-22 | External asset requests by default | None | Native/policy; verify | WP-17 | P7 (P,V) |
| P9-23 | Existing website content | Preserved | Partial | WP-15 | P8 (P,V) |
| P9-24 | Automatic demo imports | Disabled / deferred | Deferred | WP-15 | P9 (P) |
| P9-25 | Mandatory plugins | None | Native/policy; verify | WP-17 | P7 (P,V) |
| P9-26 | Editor and frontend parity | Required | Partial | WP-14 | P10 (P,V) |

### P10 (30)

| ID | Approved setting | Approved value | Baseline | Primary batch | Gap / evidence |
| --- | --- | --- | --- | --- | --- |
| P10-01 | Unified Theme Builder | Enabled | Missing | WP-04 | U0 (U,A) |
| P10-02 | Administration appearance | Native WordPress | Source aligned | WP-04 | U1 (A) |
| P10-03 | Visual website preview | Enabled | Missing | WP-04 | U0 (U,A) |
| P10-04 | Shared configuration controls | Required | Missing | WP-05 | U2 (U,A) |
| P10-05 | User-defined appearance presets | Enabled | Missing | WP-05 | U2 (U,A) |
| P10-06 | Configuration modes | Inherit / Automatic / Custom | Partial | WP-01 | U3 (A,G) |
| P10-07 | Native Global Styles | Authoritative for supported settings | Partial | WP-01 | U4 (A,G,T,P) |
| P10-08 | Native template and pattern storage | Required | Partial | WP-01 | U4 (A,G,T,P) |
| P10-09 | Supplementary settings | Only for genuine WordPress gaps | Partial | WP-01 | U3 (A,G) |
| P10-10 | Duplicate configuration storage | Prohibited | Partial | WP-01 | U4 (A,G,T,P) |
| P10-11 | Explicit saving and publishing | Required | Partial | WP-04 | U5 (A,U) |
| P10-12 | Configuration history and restoration | Enabled | Partial | WP-16 | U6 (A,V) |
| P10-13 | Granular reset controls | Enabled | Partial | WP-16 | U6 (A,V) |
| P10-14 | Content preservation during resets | Required | Partial | WP-16 | U6 (A,V) |
| P10-15 | Import and export | Enabled / versioned | Missing | WP-16 | U7 (U,A) |
| P10-16 | UIBMS custom CSS export | Enabled | Missing | WP-16 | U7 (U,A) |
| P10-17 | Editor and frontend parity | Required | Partial | WP-04 | U8 (A,G,V) |
| P10-18 | CSS-first frontend | Required | Partial | WP-17 | U9 (A,B,G) |
| P10-19 | Conditional asset loading | Required | Partial | WP-17 | U9 (A,B,G) |
| P10-20 | External requests and telemetry | None by default | Native/policy; verify | WP-17 | U10 (A,V) |
| P10-21 | Security and capability validation | Required | Native/policy; verify | WP-17 | U10 (A,V) |
| P10-22 | Mandatory additional plugins | None | Native/policy; verify | WP-17 | U10 (A,V) |
| P10-23 | Distribution | Direct UIBMS / GitHub Releases initially | Deferred | WP-19 | U11 (R) |
| P10-24 | WordPress.org edition | Deferred for compatibility evaluation | Deferred | WP-19 | U12 (R) |
| P10-25 | Installable theme ZIP | Required for releases | Partial | WP-19 | U13 (R,V) |
| P10-26 | User customizations during updates | Preserved | Partial | WP-16 | U14 (A,T,V) |
| P10-27 | Dedicated WordPress integration tests | Required | Source aligned | WP-18 | U15 (V) |
| P10-28 | GEO-002 and CLS-004 | Permanent requirements | Partial | WP-17 | U16 (G,B,V) |
| P10-29 | Semantic HTML and AAA accessibility target | Permanent requirements | Partial | WP-17 | U16 (G,B,V) |
| P10-30 | Animation Studio | Independent / excluded | Source aligned | WP-00 | U17 (R) |

## 6. Evidence/gap detail

| Gap ID | Evidence codes | Required action / observed limitation |
| --- | --- | --- |
| L0 | L | Fluid/contained/boxed shell and 90rem setting absent in inspected base; independent outer/inner width ownership. |
| L1 | L | theme.base.json contentSize 42rem, no wideSize. Apply 70ch/80rem theme only. |
| L2 | L,S | Native full Post Content and Group variations exist; verify full-bleed, parent boundaries, custom widths. |
| L3 | L | Root padding-aware alignment declared true; prove actual nonzero root padding. |
| L4 | L,G | Existing safeguards and geometry, comprehensive gutter/section/gap policy not delivered; preserve explicit zero. |
| L5 | L,S | Native content-driven layouts; verify intrinsic reflow and height. |
| L6 | T,L | Native constrained Page/Single and no default sidebar observed. |
| L7 | T,L | No site-wide header/expanding-main/footer shell proven. |
| L8 | L,G | Native override bridges exist; comprehensive precedence/reset needs proof. |
| L9 | L,G,V | Representative installed layout/hierarchy tests; expanded parity outstanding. |
| Y0 | Y,A | Default contextual typography/system sans/1rem/1.6 observed; recheck generated/installed output. |
| Y1 | Y | Mono token, inherited heading family and root-independent profile; verify body weight, normal spacing and root preference. |
| Y2 | Y | Heading 650 fallback, 1.2 line height, maintained H1–H6 and bounded H1/H2 expressions. |
| Y3 | Y,L | Core reading token 65ch (Technical 72ch); theme base 42rem. 70ch is theme-specific. |
| Y4 | G,Y | Geometry bridge exists; broaden typography/geometry override tests. |
| Y5 | A,Y | Native Font Library and Global Styles documented; verify local override/reset and font workflow. |
| Y6 | Y,A,V | System stacks/no bundled external fonts observed; verify runtime network requests. |
| Y7 | Y,G,V | Typography suite exists; expand actual editor/frontend proof. |
| H0 | H,U | No visual Header Builder/preset/assignment workflow in inspected theme. |
| H1 | H | Basic site-title/navigation flex; Classic logo and custom arrangements incomplete. |
| H2 | H,L | Constrained native header; full outer/80rem inner width needs proof. |
| H3 | H | One flex row, space-between, native horizontal navigation observed. |
| H4 | H,G | Shared navigation/geometry; verify header targets/tangent rails/context. |
| H5 | H | No explicit background, border, shadow, sticky or transparent settings in bundled header; verify cascade. |
| H6 | H,N | Native mobile overlay; shared UIBMS drawer integration not established. |
| H7 | H | One authored core/navigation block; prove single live list across future layouts. |
| H8 | H,V | Native part preview; comprehensive header parity not yet proven. |
| F0 | F,U | No Footer Builder/presets/assignment workflow. |
| F1 | F | Separator and site title rather than two-row Classic, site identity/navigation and copyright. |
| F2 | F,L | Constrained footer; full outer/80rem inner width and intrinsic columns need specification. |
| F3 | F,G | Shared tokens; prove contextual height/spacing for rows/columns. |
| F4 | F | Inherited appearance, no explicit outer border/shadow or branding; separator currently visible; inspect rendered cascade. |
| F5 | F | No configurable empty-row collapse or responsive stacking workflow. |
| F6 | F | Normal-flow native footer part observed. |
| F7 | F,L | Short-page bottom positioning requires expanding main shell. |
| F8 | F,T | Native template part and no forced branding. |
| F9 | F,V | Basic part present; custom footer parity unverified. |
| T0 | T,U | No visual Template Builder/conditional assignment/local overrides workflow. |
| T1 | T | Native template storage/custom templates platform-owned; verify supported post types and assignments. |
| T2 | T | page.html native H1, header/footer, no sidebar, featured image, breadcrumbs or hero. |
| T3 | L,T | Fluid container and shell width rules need implementation. |
| T4 | L | 42rem and no wideSize conflict with approved widths. |
| T5 | S,T,L | Full Post Content and Group variations/canvas present; verify standard and nested limits. |
| T6 | T | H1 native; verify logical start, RTL and overrides. |
| T7 | G,L | Shared geometry/native spacing; broaden proof. |
| T8 | S,T | Two selectable native templates observed; extend without duplicating section feature. |
| T9 | T | Native hierarchy preserved; explicit home/front-page/archive/category/tag/author/date/search/404 compositions missing. |
| T10 | T,V | Native templates and prior lifecycle tests; verify customized templates on upgrade. |
| T11 | T,V | Representative tests not full hierarchy/builders. |
| C0 | Q,U | No Post Card Builder/preset or native card composition. |
| C1 | Q,U | No Archive Builder/presets/assignment workflow. |
| C2 | Q,L | Index fallback constrained, plain Post Template list rather than 80rem three-column grid. |
| C3 | Q | Intrinsic archive grid/featured sections missing. |
| C4 | Q | No sidebar; static Latest posts H1. Context-specific titles need native templates. |
| C5 | Q | No archive description block. |
| C6 | Q | Index title/date/excerpt only; add configurable featured image ratio/fitting/omission, categories/author/Read More. |
| C7 | Q | Linked title/date/excerpt present; category and author missing. |
| C8 | Q | No reading time/tags in fallback; optional controls not implemented. |
| C9 | Q,G | No card owner or GEO-002 card composition in index. |
| C10 | Q | Native Query Loop inherit:true, Post Template, previous/numbers/next; verify posts-per-page and main query. |
| C11 | Q | No visitor filters by default; optional native link/form behavior needs proof. |
| C12 | Q,V | Query foundation; full archive/card parity outstanding. |
| J0 | J,U | No Post Builder/presets/local override workflow. |
| J1 | J | Single H1/date/featured image/content; Classic editorial metadata/components incomplete. |
| J2 | J,L | Article rail from 42rem base, no wideSize. |
| J3 | S,J,L | Full-aligned Post Content; prove wide/full within article region. |
| J4 | J | Header/footer, no sidebar, native H1/date/featured image blocks observed; verify alignment/visibility. |
| J5 | J | Category/author/tags/previous-next/comments and related-card connection absent. |
| J6 | J | Featured image present without explicit crop; 80rem, original ratio and missing image require proof. |
| J7 | J | No excerpt, breadcrumbs, biography, related, sharing, TOC, reading time/progress, avatar or modified date in template. Disabled defaults observed; optional support not proven. |
| J8 | J | Print-friendly article styling not established; audit core print behavior before adding. |
| J9 | J,G | Shared geometry/native flow; article-specific proof needed. |
| J10 | J,T | Native single template/Post Content preserve article editing. |
| J11 | J,V | Representative editor/geometry tests; new post layouts need proof. |
| B0 | B,U | No unified block configuration builder or custom block presets. |
| B1 | B,S | Native blocks and appearanceTools enabled; native attributes/structure retained. |
| B2 | B,V | 106-entry catalogue and named evidence; metadata-only/exclusion/untested variants not blanket coverage. |
| B3 | A,B,G | Native global/block settings, local overrides exist; broaden reset/ownership proofs. |
| B4 | G,B | Native units px/em/rem/%/vw/vh; geometry bridge narrower px/rem/zero. Extra units/math need property-specific validation. |
| B5 | G,B | Source-derived recursive geometry and tests; extend genuine owners only. |
| B6 | S,B | Native Group variations; no proprietary saved block type required. |
| B7 | G,L | Native layout authoritative; neutral group/section, responsive/full-width invariants need broadened evidence. |
| B8 | A,G | Contextual attributes and enum profiles exist; per-block UI/custom presets/material axis not delivered. |
| B9 | B,S | Native-first current extension approach; verified gap only for new blocks. |
| B10 | B,V | Native classes/content/editor scoped rendering; broader portability and editor tests needed. |
| B11 | A,B,G | CSS-first/editor-only normalization; three shared bundles enqueued. Audit conditional additions and network. |
| B12 | B,V | No mandatory plugin/experimental dependency observed; verify package/runtime. |
| B13 | B,V | Representative installed suites, not every native block/variant. |
| P0 | P | Native pattern library platform-owned; verify actual native modes/ownership. |
| P1 | P | No bundled pattern directory/section library/unsynced insertion evidence; target 40–60. |
| P2 | P | Complete page compositions/coordinated starters/selection absent. |
| P3 | P,U | Native pattern management exists; unified integration, previews/categories/import-export need proof. |
| P4 | P | Native synced/unsynced/override support; verify stable WP 6.9 capabilities. |
| P5 | P,T | Native blank page creation; ensure starter chooser does not block it. |
| P6 | P,B,G | Native portability/shared styles already architecture; pattern library/overrides not proven. |
| P7 | P,V | No library/importer; verify no extra runtime, external requests or plugins once added. |
| P8 | P,V | Existing content/lifecycle safeguards; prove no pattern/starter overwrite. |
| P9 | P | Automatic demo import deferred; do not implement. |
| P10 | P,V | Add native editor/frontend pattern proof. |
| U0 | U,A | Only UIBMS Appearance Settings API page with save/reload; no unified workspace/live preview. |
| U1 | A | Native admin wrap/form-table and editor chrome retained. |
| U2 | U,A | No shared controls/custom presets; enum profiles only. |
| U3 | A,G | Distinct native settings and supplemental enum; formalize Inherit/Automatic/Custom including zero/reset. |
| U4 | A,G,T,P | Native records used; formalize ownership/prove no duplicate persistence. |
| U5 | A,U | Explicit form save; unified draft/preview/publish and review not present. |
| U6 | A,V | Per-axis/restore defaults; native revision/lifecycle foundation, broader restoration missing. |
| U7 | U,A | No theme configuration import/export or portable uibms-custom.css export observed. |
| U8 | A,G,V | Scoped canvas and tests; unified builder parity outstanding. |
| U9 | A,B,G | Shared CSS/narrow adapter/editor-only bridge; inspect assets/security/network. |
| U10 | A,V | No telemetry/mandatory plugins observed; verify package/runtime and capability/escaping. |
| U11 | R | Direct distribution approved for eventual release; no experimental publication/manifest promotion. |
| U12 | R | WordPress.org edition explicitly deferred. |
| U13 | R,V | Existing ZIP packager/package tests/CI artifacts; exact candidate reproducibility needed. |
| U14 | A,T,V | Prior upgrade/switch/rollback; broader user settings migration required. |
| U15 | V | Dedicated WP CI and regression suite exist; exact new candidate still needs verification. |
| U16 | G,B,V | Root architecture authoritative; representative geometry/semantic tests, no AAA certificate. |
| U17 | R | Animation Studio independent/excluded; no modification. |

## 7. Release and migration decisions

- Retain declared WP 6.9/PHP 8.3 initially; validate supported native capabilities and matrix. No PHP 7.4 promise from historical CI. No silent compatibility changes.
- Preserve theme slug, option and native template/pattern/navigation records/content until a tested migration strategy; actual ZIP upgrade/rollback acceptance separate.
- Keep universal distributions reproducible/independent. No required plugin, experimental editor dependency or Animation Studio change. No experimental publication/download promotion or release manifest addition. Direct distribution approved as eventual model only.
- Agree secure updates, versioned import/export, license packaging, conflict handling and genuine native gaps. No automatic demo import. WordPress.org edition deferred.
- Actual installed candidate, required CI, screenshot review, physical Safari/mobile, keyboard/screen-reader/zoom/forced-colors/contrast and accessibility audit remain evidence gates. AAA target is not certification.

## WP-01 follow-up

[WP-01 configuration contract](WP-01-CONFIGURATION.md) records the approach and required proof for native ownership/mode/persistence of P1-16 and P10-06–10. The matrix remains the pinned WP-00 source assessment, not a live completion count. Reclassify only with exact-head passing evidence and retain future-batch gaps.

## WP-02 follow-up

[WP-02 layout contract](WP-02-LAYOUT.md) records the permanent approved WordPress class interpretation, native layout owners and tests for P1-01–17. The matrix remains a pinned historical WP-00 baseline; the generated pre-WP-02 wide width was 72rem (derived from the independent container), not absent in the generated theme. WP-01 merged in PR #53. WP-02 candidate evidence must be verified before classifying new requirements as complete.

## WP-03 follow-up

[WP-03 typography and appearance contract](WP-03-APPEARANCE.md) documents the P2 default/ownership and contextual profile work (P8-18/19). WP-02 merged in PR #54. Preserve the pinned WP-00 matrix; classify new evidence after exact-head gates. The physical Material Engine and a native local-profile editing interface remain outstanding, not claimed implemented by contextual CSS probes.

## WP-04 follow-up

[WP-04 builder shell contract](WP-04-BUILDER.md) covers the initial P10 workspace, visual draft preview, native owners, explicit publication and security. WP-03 merged in PR #55. Liquid Silicone is owner-deferred; no material engine requirement in the current theme work. Keep the approved historical matrix pinned; verify new acceptance through exact-head CI before reclassification. Richer controls and history/import/export remain later batches.

## WP-05 follow-up

[WP-05 shared controls](WP-05-CONTROLS.md) records the supplementary named preset library, input validation, native ownership, ordering, selection and reset scope. WP-04 merged in PR #56. Keep the approved baseline matrix pinned; verify new evidence before reclassification. Native template assignment and deeper block controls remain later batches. Liquid Silicone is deferred.

## WP-06 follow-up

[WP-06 native header and navigation contract](WP-06-HEADER.md) records the six native header parts, current assignment catalogue, visual editing destinations, shared native menu model and optional placement/mega/drawer geometry. WP-05 merged in PR #57. Preserve the historical baseline matrix; verify exact-head installed evidence before reclassification. No claim of manual device/AT proof or arbitrary rich mega-panel support.

## WP-07 follow-up

[WP-07 native footer contract](WP-07-FOOTER.md) records the three native footer parts, shared native assignment catalogue, editable copyright, intrinsic layout, empty rows and short-page flow. WP-06 merged in PR #58. Verify exact-head evidence before reclassification; historical baseline remains pinned.

## WP-08 follow-up

[WP-08 native page template contract](WP-08-TEMPLATES.md) records the current native layouts, read-only catalogue, individual assignments, native Reading and template hierarchy. WP-07 merged in PR #59. Preserve historical requirement classifications; candidate evidence is verified separately.

## WP-09 follow-up

[WP-09 native Post Card contract](WP-09-POST-CARDS.md) records the Classic and Compact native patterns, editable repeating composition, native user presets, source-derived card rail and real archive/search and editor proof. WP-08 merged in PR #60. Preserve historical requirement classifications; candidate evidence is verified separately.

## 8. Acceptance and next session

- [x] Current main, open PR #51, root contributor rules/architecture reviewed; recursive tree contained no additional WordPress AGENTS.md.
- [x] Approved requirements preserved, 245 traceable matrix rows.
- [x] Historical roadmaps/candidate metadata reconciled through README/ROADMAP/ACCEPTANCE pointers; historical evidence retained.
- [x] Source inventory, property ownership, gap register and primary closure batches recorded.
- [x] Compatibility, migration, privacy, dependency and manual-test limitations recorded.
- [x] Documentation only; no functional implementation authorized in WP-00.
- [ ] Exact final PR head CI and merge verification: record actual status in PR/session handover; do not claim based on historical runs.

**Next batch after WP-00 validation/merge and owner authorization: WP-01 — global configuration foundation.** Re-read current architecture and this register, re-query branch/PR/head/checks, reuse existing ownership/geometry bridges, prove supported input/reset/override contract before adding UI. Do not proceed to WP-02 or later without authorization. Keep handover as historical design approval; update this register as batches land.

Matrix classifications, grouped evidence and proposed batch ownership are audit triage, not new design decisions. This is read-only source inspection plus CI metadata review. No fresh local installed-theme execution or manual device testing. Promote classifications only with actual package/live proof.
