# UIBMS WordPress Theme — Engineering Handover

**Handover date:** 2026-12-01  
**Repository:** [UIBMS/UIBMSCSS](https://github.com/UIBMS/UIBMSCSS)  
**Documentation:** [UIBMSCSS documentation](https://uibms.github.io/UIBMSCSS/)  
**Planning status:** All 10 phases approved; 245 individually approved defaults.  
**New implementation roadmap:** WP-00 through WP-19; none started in this planning session.  
**Next action:** WP-00 — specification and baseline audit.  
**Authorization:** Planning and handover only. Do not start implementation or modify the repository until the owner explicitly authorizes the next batch.

## 1. Read this first — instructions for the succeeding session

This handover replaces the need to reconstruct the long design discussion. It records the approved defaults, product boundaries, technical guardrails, verified repository baseline, proposed implementation batches, and acceptance procedure. It is not a claim that the features have already been implemented.

The owner wants a comprehensive, independently installable **native WordPress block theme**, with the configuration flexibility of mature themes such as Kadence, but strictly following UIBMSCSS's own engineering philosophy. Do not imitate competing markup, add another design system, or replace Gutenberg. Factory defaults are starting values, not restrictions on what a user can build. All ten sets of defaults were explicitly accepted on 2026-12-01.

The Gutenberg Animation Studio is a **separate product**. Do not implement, redesign, integrate or make the WordPress theme dependent on it in this workstream. Preserve the existing separation, and do not break independent compatibility where it already exists.

Before doing any work, fetch the current `main`, inspect open PRs and read the repository's current instructions, including any nested instructions governing the files to be changed. Do not assume the previous session's SHA, tests, or tool permissions are still current. Repository approved architecture and contributor instructions govern the technical implementation. If a new theme requirement appears to conflict with a framework principle, identify the conflict and resolve it explicitly; do not silently override the principle.

The owner values coherent completed batches, meaningful progress only, exact-head CI validation, safe merging when authorized, and verification of real outputs. Do not ask again for already approved defaults. Do not promise background work or claim to have performed a tool operation that was not actually performed.

## 2. Authoritative engineering sources

The handover was prepared after a read-only GitHub connector inspection of `main` at the following exact revision:

**`c1bab79a8e119d1e4ba5c29392537ce9139e8fbd`** — [commit](https://github.com/UIBMS/UIBMSCSS/commit/c1bab79a8e119d1e4ba5c29392537ce9139e8fbd), “Merge shared mobile SVG menu morph (#50)”.

Read these files in their current versions at the start of every applicable batch; the pinned references provide the handover baseline:

- [AGENTS.md](https://github.com/UIBMS/UIBMSCSS/blob/c1bab79a8e119d1e4ba5c29392537ce9139e8fbd/AGENTS.md) — mandatory contributor rules.
- [docs/ARCHITECTURE.md](https://github.com/UIBMS/UIBMSCSS/blob/c1bab79a8e119d1e4ba5c29392537ce9139e8fbd/docs/ARCHITECTURE.md) — established principles, approved architecture, historical decisions and unresolved proposals. Later explicit approvals supersede earlier decisions only for the specific resolved details.
- [CLS-004](https://github.com/UIBMS/UIBMSCSS/blob/c1bab79a8e119d1e4ba5c29392537ce9139e8fbd/docs/ARCHITECTURE.md#cls-004--minimal-component-markup-and-contextual-native-css).
- [GEO-002](https://github.com/UIBMS/UIBMSCSS/blob/c1bab79a8e119d1e4ba5c29392537ce9139e8fbd/docs/ARCHITECTURE.md#geo-002--mathematically-derived-contextual-geometry).
- [TOK-005](https://github.com/UIBMS/UIBMSCSS/blob/c1bab79a8e119d1e4ba5c29392537ce9139e8fbd/docs/ARCHITECTURE.md#tok-005--intelligent-hybrid-color-system), [TOK-011](https://github.com/UIBMS/UIBMSCSS/blob/c1bab79a8e119d1e4ba5c29392537ce9139e8fbd/docs/ARCHITECTURE.md#tok-011--context-aware-surface-and-depth-system), and the native-first responsive navigation section in ARCHITECTURE.md.
- [WordPress integration README](https://github.com/UIBMS/UIBMSCSS/blob/c1bab79a8e119d1e4ba5c29392537ce9139e8fbd/extensions/wordpress/README.md).
- [Previous WordPress roadmap](https://github.com/UIBMS/UIBMSCSS/blob/c1bab79a8e119d1e4ba5c29392537ce9139e8fbd/extensions/wordpress/ROADMAP.md).
- [Acceptance and evidence register](https://github.com/UIBMS/UIBMSCSS/blob/c1bab79a8e119d1e4ba5c29392537ce9139e8fbd/extensions/wordpress/ACCEPTANCE.md), [coverage.json](https://github.com/UIBMS/UIBMSCSS/blob/c1bab79a8e119d1e4ba5c29392537ce9139e8fbd/extensions/wordpress/coverage.json), [catalogue.json](https://github.com/UIBMS/UIBMSCSS/blob/c1bab79a8e119d1e4ba5c29392537ce9139e8fbd/extensions/wordpress/catalogue.json).
- [WordPress theme source](https://github.com/UIBMS/UIBMSCSS/tree/c1bab79a8e119d1e4ba5c29392537ce9139e8fbd/extensions/wordpress/theme), [base configuration](https://github.com/UIBMS/UIBMSCSS/blob/c1bab79a8e119d1e4ba5c29392537ce9139e8fbd/extensions/wordpress/theme/theme.base.json), [theme metadata](https://github.com/UIBMS/UIBMSCSS/blob/c1bab79a8e119d1e4ba5c29392537ce9139e8fbd/extensions/wordpress/theme/style.css).
- [WordPress CI workflow](https://github.com/UIBMS/UIBMSCSS/blob/c1bab79a8e119d1e4ba5c29392537ce9139e8fbd/.github/workflows/wordpress-draft.yml).
- If changing SVG icons, menu morphs or icon generation, also read `extensions/engines/icons/AGENTS.md`.

Useful official WordPress references: [Global settings and styles](https://developer.wordpress.org/themes/global-settings-and-styles/), [template hierarchy](https://developer.wordpress.org/themes/templates/template-hierarchy/), [block editor reference](https://developer.wordpress.org/block-editor/), [Global Styles filters](https://developer.wordpress.org/block-editor/reference-guides/filters/global-styles-filters/), [6.9 theme.json schema](https://schemas.wp.org/wp/6.9/theme.json). Verify version-specific features in the installed supported release rather than trusting a current documentation page alone.

## 3. Permanent non-negotiable UIBMSCSS rules

These are a working summary of the verified repository rules, not a replacement for the complete architecture.

### 3.1 Native-first and CLS-004

- Semantic HTML first. Use native landmarks, forms, links, lists, headings and controls. Use meaningful component classes only where semantics are insufficient. Preserve native WordPress generated classes and required wrappers; do not manufacture redundant UIBMS child classes, utility classes or custom HTML elements.
- Prefer native CSS nesting and contextual structural selectors, direct-child selectors where the component owns the structure, and `:where()` where appropriate. Avoid brittle deep selectors, excessive specificity, unrelated descendant effects and geometry-specific data attributes.
- Preserve the existing public API, independent contextual appearance axes, cascade layers, scoped adoption and ordinary user/developer overrides. Avoid `!important` fixes and blanket removal of WordPress block CSS.
- Reuse the shared components, documentation catalogue, and Component Showcase. Do not copy component implementations into WordPress or each builder. Maintain sources and regenerate distributions with the existing packager; do not edit generated assets manually.
- Class minimization is not an arbitrary numerical target. Accessibility, legitimate composition and structural ownership take priority over removing a required hook.

### 3.2 GEO-002 — mathematically derived contextual geometry

- Use existing authoritative `--space`, `--radius`, `--border-width`, `--target-size`, typography and related tokens. Distinguish genuine independent design inputs from dependent dimensions. Do not create a parallel geometry system, duplicated sizing scale or JavaScript geometry runtime.
- Calculate dependent values at the owning component; use local private CSS properties only for genuinely reused relationships. Relative custom-property units resolve where consumed; do not assume they carry a measured ancestor value. Preserve authored values, including explicit zero and resets.
- Use logical axes, `em`, `lh`, `cap`, `ch`, intrinsic layout, container queries and bounded native CSS math (`calc`, `min`, `max`, `clamp`) with interoperable fallbacks. Avoid independent magic numbers and unnecessary device breakpoints.
- Shared circular inset radius: `max(0, outer radius - intervening padding - outer border)`, only for the corresponding shared inset edges owned by the layout. Normalize length-valued zero to `0px` where necessary; asymmetric, elliptical and independent corners require appropriate treatment. Structural transparent wrappers must transmit geometry without inventing insets.
- Shape-safe content rail: on each applicable rounded text-bearing logical side, use at least `max(0px, R - B)` padding and combine it with the normal density-dependent padding. Use the larger applicable corner radius for asymmetric sides; a docked square edge has no curve contribution. The whole wrapped text block must respect the tangent. Compact density must not move text into rounded caps.
- Menu/list row groups must satisfy both outer and inner tangent relationships. Structural-only inset frames, homogeneous scalar grids, icon-only targets and native controls retain their proper independent geometry. Do not shrink every corner to evade the tangent rule.
- For oversized single-line pill controls, use the bounded nominal half-height approximation based on local line height, vertical padding, border and accessible target size. Do not pretend to measure glyph outlines or arbitrary elliptical radii.
- Overlays follow the current GEO-002 bound: smaller of twice the base radius and the base radius plus actual surface padding and border; retain sharp/docked edge behavior.
- Text-bearing surfaces own their common logical text edge; avoid duplicate margin-plus-gap spacing. Use bounded line-height relationships for grouped label/control and metric label/value spacing. Preserve glyph metrics, multiline wrapping and semantic type hierarchy.
- Preserve accessible hit targets, keyboard focus, native control behavior, RTL, independent density/shape/typography settings, forced colors, reduced motion and responsive fallback behavior. Test new relationships in actual rendered geometry, not only CSS strings or static snapshots.

### 3.3 Color, palette and elevation (TOK-005, TOK-011)

- Factory appearance: Auto theme, Default/Natural palette, Compact density, Soft shape, Subtle borders, None outer shadow, Minimal effects, Default material.
- Maintained palette/root colors use OKLCH; color follows function, not an imposed 60/30/10 ratio. Natural and approved light palettes use pure white structural foundations and neutral structure. Natural has a **yellow** primary action accent, not the blue used in illustrative planning mockups. Do not infer production colors from those mockups.
- Native primary buttons use the functional accent and readable on-accent ink; local secondary and flat variants retain neutral appearances. Preserve the existing hover/press derivation (5% and 12% OKLab mixes toward black for primary or foreground for neutral actions). Do not color neutral borders, headers and panels with the action accent.
- Natural/Default links use independent black link ink in light mode and approved yellow in dark mode; other palettes use their approved roles. Keep semantic status colors independent, preserve focus and non-color state cues, and validate actual rendered contrast and compositing. Some existing approved color/state pairs meet AA rather than AAA; never claim universal AAA.
- Shadow is orthogonal to geometry, focus, density, material lighting and stacking. Reuse `--shadow` and `data-shadow`, with existing none/subtle/default/strong profiles; don't invent per-component elevation scales, elevate flat panels by default or alter z-index/hit targets through shadows.
- User-defined palette, density, shape, border and shadow presets are allowed. Effects/materials remain curated framework options. Do not introduce independent duplicate theme styles for each appearance combination.

### 3.4 CSS-first, accessibility and navigation

- CSS owns appearance, typography, geometry and layout. Prefer native HTML behavior, browser features and CSS responsive queries. JavaScript is justified for genuine dynamic data, accessible interaction, native lifecycle compatibility, persistence and unavoidable measurements. Administration JavaScript is allowed through native editor APIs; it must not become a mandatory frontend runtime.
- Use current cross-engine interoperable CSS across Chromium, Firefox and Safari/WebKit. Maintain runtime-free core CSS and progressive fallbacks. Do not rely on an experimental feature as a required baseline.
- Accessibility target is applicable WCAG 2.2 AAA criteria, including lower levels. It is a design target, not a claim of certified website conformance. User content and custom colors must be considered separately. Verify real keyboard focus/return, assistive technology, reflow, touch, zoom, forced colors and reduced motion.
- Reuse `.nav-horizontal`, `.nav-vertical`, `.nav-mega`, shared optional navigation CSS, Drawer and existing responsive navigation controller. Preserve one live/authored primary list across desktop and mobile; do not generate duplicate menus or custom focus traps. Use native labelled navigation, disclosures, popover/dialog where appropriate. Secondary navigation with a distinct purpose may have a separate authored menu. Rich mega-menu content must retain semantics.
- Keep no decorative accordion hover effect, flat low-emphasis navigation styling, and independent active-state cues. Preserve existing mobile SVG morph when relevant; do not redesign it as part of unrelated theme work.
- Preserve framework/core independence from the WordPress adapter, theme and any other extension. Shared design system improvements must be reusable at the correct ownership layer and independently validated.

## 4. Product, configuration and storage architecture

**Product boundaries:** UIBMSCSS core -> optional CSS-only WordPress adapter -> native WordPress block theme -> user-owned WordPress website. The adapter remains independently usable. The Theme Builder augments WordPress editing; it is not a proprietary content/page builder. Animation Studio is excluded and remains independent.

**Configuration principle:** One property has one authoritative owner. The conceptual inheritance is framework tokens -> factory theme defaults -> user Global Styles/profile -> template -> page/post -> nearest section/block context -> explicit applicable user/developer overrides. Actual precedence must be verified property by property against native WordPress styles, child themes, style variations, inline styles, local data attributes and CSS cascade; it is not universally linear.

| Configuration | Authoritative source |
|---|---|
| Shared tokens and geometry | Maintained UIBMSCSS source |
| Factory WP design defaults | Maintained theme source and generated `theme.json` |
| Supported global colors, typography, spacing, layouts, block defaults | Native Global Styles |
| Fonts | Native Font Library |
| Templates | Native `wp_template` entities |
| Headers, footers, reusable structural parts | Native `wp_template_part` entities |
| Navigation | Native WordPress navigation entities |
| User patterns | Native WordPress pattern storage |
| Authored content | Native Gutenberg serialization |
| Native individual block settings | Native block attributes |
| Distinct UIBMS axes, presets, missing assignments | Versioned supplementary settings only where a genuine gap exists |
| Generated CSS/export | Derived output; not a second source of truth |

Modes: Inherit (remove local override), Automatic (derive using contextual framework relationships), Custom (explicit validated user input). Distinguish absent, zero and explicit reset. Supported native settings must be edited through the same records whether accessed via Site Editor or Theme Builder.

The unified administration workspace should retain native WordPress chrome: left configuration navigation, real website/editor preview, contextual controls, device previews, explicit review and publish. Share control implementations, editing state, validation and native APIs. Areas: Overview, Appearance, Typography, Layout, Header, Footer, Page Templates, Blog Archives, Single Posts, Blocks, Patterns, Website Starters, Import/Export, System. Post Card Builder is shared by archive and related-article compositions. Preserve draft/live separation, granular resets, history, conflict checking and authorization. Avoid duplicating native controls where a direct native editing workflow works.

## 5. Approved requirements — all 245 defaults, by planning phase

The following entries reproduce the explicit acceptance messages. All are approved; no items were left unselected. Narrative details outside these tables are interpretation or proposed implementation guidance, not new approvals.

### P1. Global layout (17)

| Setting | Approved value |
|---|---|
| Website container | Fluid |
| Contained maximum width | 90rem |
| Content width | 70ch |
| Wide width | 80rem |
| Full-width alignment | Enabled |
| Custom content widths | Enabled |
| Root padding-aware alignment | Enabled |
| Website gutters | Automatic |
| Section spacing | Automatic |
| Block spacing | Automatic |
| Default section height | Content-driven |
| Default layout | Constrained flow |
| Sidebar | None |
| Responsive behaviour | Intrinsic / automatic |
| Page vertical layout | Header, expanding main, footer |
| User overrides | Enabled |
| Editor and frontend layout parity | Required |

Implementation intent: independent website/container width, outer section alignment and inner content width; contained/boxed modes remain configurable. Native Group/Cover, flow/flex/grid and WordPress layout support first. Standard pages must support top-level full-width sections, without a special template. A nested full-width block fills its owning layout region, not arbitrarily the viewport; sidebars must not be overlapped. Root-padding-aware backgrounds may bleed to the appropriate container while inner text remains padded. Prefer minimum height, intrinsic responsive stacking and logical start/end sidebars. The boxed maximum inheriting 90rem and particular sidebar preset details were proposals, not additional explicitly accepted defaults.

### P2. Typography (20)

| Setting | Approved value |
|---|---|
| Typography profile | Default |
| Body font | System Sans |
| Heading font | Inherited |
| Code font | System Monospace |
| Root font size | Browser preference |
| Body font size | 1rem |
| Body font weight | 400 |
| Body line height | 1.6 |
| Heading font weight | 650, where supported |
| Heading line height | 1.2 |
| Heading sizes | Existing UIBMS scale |
| Fluid headings | Existing bounded H1/H2 formulas |
| Letter spacing | Normal |
| Reading width | 70ch |
| Component geometry | GEO-002 |
| Native Font Library | Enabled |
| External fonts by default | None |
| Individual element overrides | Enabled |
| Native Global Styles | Primary configuration interface |
| Editor and frontend parity | Required |

Implementation intent: reuse existing typography profiles and formula sources rather than hardcode values from illustrations. Body size changes must not change the root font size or inadvertently rescale rem-based layout widths. WordPress theme reading width is 70ch; do not change the general-purpose framework default solely for this theme. Native Font Library and licensed local font assets; no automatic external font requests. Per-element fonts, sizes, weights, line heights and meaningful local overrides.

### P3. Header and navigation (18)

| Setting | Approved value |
|---|---|
| Visual Header Builder | Enabled |
| Custom header presets | Enabled |
| Default layout | Classic |
| Header width | Full |
| Inner content width | 80rem |
| Default rows | One |
| Logo position | Start |
| Navigation position | End |
| Height and spacing | Automatic / GEO-002 |
| Navigation orientation | Horizontal |
| Background | Inherited |
| Border and shadow | None |
| Sticky and transparent modes | Disabled |
| Mobile navigation | Drawer |
| Navigation source | Native WordPress |
| Shared primary navigation list | Required |
| Custom header assignments | Enabled |
| Editor and frontend parity | Required |

Implementation intent: user-customizable rows, alignment, components and presets (Classic, centered, split, multilevel, vertical, minimal); mega-menu support through existing shared architecture. Native menu management and template parts, with independently assigned reusable headers. Natural empty-row collapse; optional search, CTA, social links and compatible native blocks. Do not force sticky or transparent behavior. Preserve one primary menu model/live list, including responsive drawer behavior, keyboard focus and real touch.

### P4. Footer (20)

| Setting | Approved value |
|---|---|
| Visual Footer Builder | Enabled |
| Custom footer presets | Enabled |
| Default layout | Classic |
| Default rows | Two |
| Footer width | Full website container |
| Inner content width | 80rem |
| Main row | Site identity and optional navigation |
| Bottom row | Editable copyright |
| Column sizing | Intrinsic / automatic |
| Height and spacing | Automatic / GEO-002 |
| Appearance and typography | Inherited |
| Border and shadow | None |
| Empty rows | Collapse automatically |
| Mobile layout | Automatic stacking |
| Footer positioning | Normal document flow |
| Footer on short pages | Naturally at bottom |
| Custom footer assignments | Enabled |
| Native template parts | Required |
| Mandatory UIBMS branding | None |
| Editor and frontend parity | Required |

Implementation intent: independently configurable rows, column proportions and compatible blocks; natural mobile reflow without duplicated content trees; optional footer-specific appearance; template-part reuse. No fixed overlay footer, forced branding, fabricated contacts or social links. Subscription features must use genuine compatible integrations, not nonfunctional default forms.

### P5. Page templates (22)

| Setting | Approved value |
|---|---|
| Visual Template Builder | Enabled |
| Custom user templates | Enabled |
| Default page template | Standard |
| Website container | Inherit — Fluid |
| Default content width | 70ch |
| Wide alignment | 80rem |
| Full-width sections | Supported in all applicable templates |
| Default header | Inherit global header |
| Default footer | Inherit global footer |
| Default sidebar | None |
| Page title | Visible / H1 |
| Page title alignment | Logical start |
| Featured image | Hidden on standard pages |
| Breadcrumbs | Disabled |
| Hero section | Disabled by default |
| Content spacing | Automatic / GEO-002 |
| Individual page overrides | Enabled |
| Canvas templates | Enabled |
| Native template hierarchy | Preserved |
| Native template storage | Required |
| User customizations during updates | Preserved |
| Editor and frontend parity | Required |

Implementation intent: Standard, Full width, logical Start/End sidebar, dual sidebar, Content Canvas (header/footer retained; no auto title), Blank Canvas (no theme header/footer/title). Landing-page designs primarily use native patterns with suitable canvas templates, not redundant templates. Native hierarchy for `index`, `page`, `front-page`, `home`, `single`, `singular`, `archive`, `category`, `tag`, `author`, `date`, `search`, `404` and applicable attachment/custom post-type or taxonomy templates. Respect WordPress Reading settings. Avoid duplicate H1; hidden auto title requires author-controlled meaningful headings. Distinguish shared-template changes from per-page overrides.

### P6. Blog archives (31)

| Setting | Approved value |
|---|---|
| Visual Archive Builder | Enabled |
| Visual Post Card Builder | Enabled |
| Custom archive and card presets | Enabled |
| Default archive layout | Card grid |
| Archive width | Wide — 80rem |
| Maximum default columns | Three |
| Responsive columns | Intrinsic / automatic |
| Sidebar | None |
| Archive title | Visible |
| Archive description | Visible when available |
| Featured image | Visible when available |
| Image aspect ratio | 16:9 |
| Image fitting | Cover |
| Missing images | Omit without placeholder |
| Post title and category | Visible |
| Author and published date | Visible |
| Excerpt | Visible |
| Read more | Text link |
| Reading time and tags | Optional / disabled by default |
| Card background | Inherited |
| Card border | Subtle |
| Card shadow | None |
| Card geometry and spacing | Automatic / GEO-002 |
| Native archive query | Preserved |
| Posts per page | Inherit WordPress |
| Pagination | Numbered |
| Featured article sections | Optional |
| Visitor-facing filters | Disabled by default |
| Custom archive assignments | Enabled |
| Native Query Loop and Post Template | Primary architecture |
| Editor and frontend parity | Required |

Implementation intent: separate query, collection layout and repeating card composition. User can reorder/add/remove post-card native blocks, choose grid/list/horizontal/alternating/editorial/magazine/featured layouts. Masonry only with stable accessible ordering and grid fallback. Main archive preserves actual native category, taxonomy, author, date and search query (including search relevance). Use native links/forms for optional visitor filtering, shareable URLs and numbered pagination without JS. Featured sections must avoid duplicates without breaking pagination. No missing-image placeholders, nested interactive links or click-anywhere card scripts by default. Keep Read More a link, not an action button.

### P7. Single posts (33)

| Setting | Approved value |
|---|---|
| Visual Post Builder | Enabled |
| Custom post templates and presets | Enabled |
| Default post layout | Classic editorial |
| Article content width | 70ch |
| Wide and full-width blocks | Enabled |
| Header and footer | Inherit global templates |
| Sidebar | None |
| Article title | Visible / H1 |
| Title alignment | Logical start |
| Category | Visible when available |
| Author and published date | Visible |
| Author avatar and modified date | Disabled |
| Featured image | Visible when available |
| Featured image width | Wide — 80rem |
| Featured image aspect ratio | Original / no cropping |
| Missing featured image | Omit |
| Article excerpt above content | Disabled |
| Breadcrumbs | Disabled |
| Tags | Visible when available |
| Author biography | Disabled by default |
| Previous and next article navigation | Enabled |
| Related articles | Optional / disabled by default |
| Related article design | Reuse Post Card Builder |
| Social sharing | Disabled by default |
| Table of contents | Disabled by default |
| Reading time and progress | Disabled by default |
| Comments | Respect native WordPress settings |
| Print-friendly styling | Enabled |
| Article geometry and spacing | Automatic / GEO-002 |
| Individual post overrides | Enabled |
| Native template storage | Required |
| Native Gutenberg article editing | Preserved |
| Editor and frontend parity | Required |

Implementation intent: Classic editorial default; template builder rearranges reusable dynamic components, never rewrites article content. Localize dates, support optional metadata and uncropped image by default, omit missing fields cleanly. Native previous/next links and comments preserve settings; when comments close, existing comments remain where native behavior permits. Related articles reuse the card/query architecture and exclude current/duplicate posts. Optional TOC uses stable native support or semantic server-rendered anchors if necessary, not experimental dependencies. Optional share links avoid trackers. Wide tables/code/media retain appropriate local overflow. Native-supported feature availability must be checked on the actual WP version.

### P8. Native Gutenberg blocks (28)

| Setting | Approved value |
|---|---|
| Global Block Configuration Builder | Enabled |
| Native Gutenberg blocks | Primary content architecture |
| Stable native block coverage | Comprehensive |
| Native appearance tools | Enabled where supported |
| Global per-block customization | Enabled |
| Individual block overrides | Enabled |
| Custom block presets | Enabled |
| Custom typography and colors | Enabled |
| Custom dimensions and spacing | Enabled |
| Custom measurement units | Enabled where valid |
| Advanced CSS mathematical values | Enabled with validation |
| Automatic geometry | GEO-002 |
| Native block styles and variations | Preferred |
| Group and section defaults | Neutral / unstyled |
| Full-width native layouts | Supported |
| Responsive layout behaviour | Intrinsic / automatic |
| Shared UIBMS components | Required |
| Independent appearance axes | Preserved |
| Contextual appearance overrides | Enabled |
| New proprietary content blocks | Only for verified functional gaps |
| Native WordPress classes | Preserved |
| Content portability | Required |
| Native editor experience | Preserved |
| CSS-first frontend | Required |
| Conditional asset loading | Required |
| Mandatory additional plugins | None |
| Experimental Gutenberg dependencies | None |
| Editor and frontend parity | Required |

Implementation intent: cover stable typography, media, layout, website/navigation, editorial, data, forms and compatible external content. Native styles and variations before extensions; proprietary content blocks last. Native Group is neutral, not a card by default. Extend native Group/Cover/Grid/Columns only for demonstrated missing functionality; reuse existing section variations. Valid units and validated math depend on property, schema, browser support and safe value handling (not arbitrary injected CSS). Preserve native classes/markup and editable content after theme switch. Preserve ordinary tables, media, native controls, no decorative accordion hover. The 106-entry inventory is not proof of exhaustive visual or accessibility coverage.

### P9. Patterns and website compositions (26)

| Setting | Approved value |
|---|---|
| Native WordPress pattern library | Primary architecture |
| Reusable section patterns | Enabled |
| Complete page compositions | Enabled |
| Coordinated website starter designs | Enabled |
| Visual pattern creation and management | Enabled |
| Bundled patterns | Unsynced / independently editable |
| User-created patterns | Synced or unsynced |
| Supported synced content overrides | Enabled |
| Custom pattern categories | Enabled |
| Pattern search and previews | Enabled |
| Native pattern import and export | Enabled |
| Starter page selection | Optional |
| Blank page creation | Always available |
| Initial section library | Target 40–60 quality patterns |
| Native Gutenberg blocks | Preferred throughout |
| Global appearance inheritance | Required |
| Local appearance overrides | Enabled |
| Pattern geometry | Automatic / GEO-002 |
| Shared UIBMS styling and CLS-004 | Required |
| Content portability | Required |
| Additional frontend runtime | None unless necessary |
| External asset requests by default | None |
| Existing website content | Preserved |
| Automatic demo imports | Disabled / deferred |
| Mandatory plugins | None |
| Editor and frontend parity | Required |

Implementation intent: native reusable patterns, page compositions and coordinated starter suggestions, not independent themes or a separate storage model. Pattern families: hero, about, services, features, team, testimonials, pricing, portfolio, gallery, blog, statistics, FAQ, contact, CTA, partners, timeline, newsletter, legal/text and navigation starters. Business, editorial, creative, technology, hospitality and professional are suggested starter categories. Use licensed local assets, translate sample text and distinguish example content from real claims. No auto imports or overwrites; regular pattern insertion must not change global settings. Reuse appearance axes instead of hardcoding per-color variants.

### P10. Unified Theme Builder (30)

| Setting | Approved value |
|---|---|
| Unified Theme Builder | Enabled |
| Administration appearance | Native WordPress |
| Visual website preview | Enabled |
| Shared configuration controls | Required |
| User-defined appearance presets | Enabled |
| Configuration modes | Inherit / Automatic / Custom |
| Native Global Styles | Authoritative for supported settings |
| Native template and pattern storage | Required |
| Supplementary settings | Only for genuine WordPress gaps |
| Duplicate configuration storage | Prohibited |
| Explicit saving and publishing | Required |
| Configuration history and restoration | Enabled |
| Granular reset controls | Enabled |
| Content preservation during resets | Required |
| Import and export | Enabled / versioned |
| UIBMS custom CSS export | Enabled |
| Editor and frontend parity | Required |
| CSS-first frontend | Required |
| Conditional asset loading | Required |
| External requests and telemetry | None by default |
| Security and capability validation | Required |
| Mandatory additional plugins | None |
| Distribution | Direct UIBMS / GitHub Releases initially |
| WordPress.org edition | Deferred for compatibility evaluation |
| Installable theme ZIP | Required for releases |
| User customizations during updates | Preserved |
| Dedicated WordPress integration tests | Required |
| GEO-002 and CLS-004 | Permanent requirements |
| Semantic HTML and AAA accessibility target | Permanent requirements |
| Animation Studio | Independent / excluded |

Implementation intent: use shared WordPress-native editor components; no competing data model. Native revision support where available; supplementary snapshots only for gaps. Import/export versioned, validated and conflict-aware; portable `uibms-custom.css` generated from settings, not treated as an authoritative database or injected as an uncontrolled second stylesheet. Theme configuration export is not a whole-website backup. Enforce capabilities, nonces/authorization, escaping, sanitization and safe CSS inputs. Direct distribution approved as the eventual model, not an authorization to publish experimental packages now. The WordPress.org edition and automatic demo importer are deferred.

## 6. Repository state and known gaps at handover

### Verified read-only facts

- `main` was `c1bab79a8e119d1e4ba5c29392537ce9139e8fbd` at inspection; PR #50 mobile SVG menu morph is included.
- [PR #49](https://github.com/UIBMS/UIBMSCSS/pull/49), “Navigation demos: three consistent standalone applications”, is merged, closed, exact PR head `a53a38e3d385899f860beb5a6fc6acf344d70f91`, merge commit `adaaa3ee2633d11d6cbe5dd642dc3b7437976e59`, merged 2026-12-01 07:01:21 UTC. Prior session reported CI/deployment verification; Firefox core was skipped for that website-only PR and direct public URL inspection was unavailable. Do not treat that report as freshly verified deployment or current WordPress CI evidence.
- Experimental theme: **UIBMS Reference**, `uibms-reference`, version **0.0.4**, declared WordPress minimum **6.9**, PHP minimum **8.3**, MIT license. It is not a production release.
- The current `theme.base.json` has `contentSize: 42rem`, no explicit `wideSize` in its base layout configuration, `appearanceTools: true`, and `useRootPaddingAwareAlignments: true`. The latter is already present; do not reimplement it. Inspect generated configuration and actual editor/frontend before concluding the full extent of the mismatch.
- The README records native **Full-width Sections** and **Blank Full-width Canvas** templates plus **UIBMS Section** and **UIBMS Full-width Container** native Group variations. These are existing solutions, not proposals to create custom block types. Top-level native full alignment already exists; nested blocks remain constrained by their owning layout. The owner's full-width usability issue still needs actual installed verification.
- The README records Batch 18 recursive layout geometry candidate: Group/Columns/Column plus Cover and Media & Text, native explicit values/zero preserved, private depth-local values, CSS-owned arithmetic. Reuse and verify this, do not build a parallel solution.
- The adapter is intentionally CSS-only and isolated from standard/full core distributions. Its generated global/scoped files remain experimental and excluded from public release manifest. Native WordPress interactions, structural CSS and user customization remain authoritative where applicable.
- The README records a 106-entry WordPress 6.9 block metadata catalogue with coverage categories. Read the actual coverage register for tested versus untested entries; metadata inventory is not exhaustive testing.
- CI workflow includes Chromium/Firefox/WebKit adapter and installed WordPress tests (PHP 8.3). The current workflow names include `WordPress draft (...)` and `WordPress 6.9 installed (..., PHP ...)`. Some installed suites are representative by browser, others Chromium-only. Read the actual conditions and exact-head logs before claiming coverage.
- Historical roadmap/acceptance documents are inconsistent with current candidate version: older Batch 16 descriptions cite v0.0.2 and PHP 7.4; appended Batch 18 candidate and current metadata use PHP 8.3 and v0.0.4. Reconcile documentation and evidence rather than treating historical pending tables as current truth.

### Earlier planning assessment — recheck in WP-00

The previous read-only planning assessment identified basic header/footer and single post templates, limited bundled archive hierarchy, no bundled pattern directory, and no complete unified Theme Builder. These are candidate gaps, not a fresh exhaustive source audit. Existing native appearance persistence, typography/color projection, geometry ownership, sections, native Site Editor and lifecycle integration should be audited and reused. Do not infer completeness or missing features from directory names alone.

Relevant source entry points from the repository's existing roadmap: `tools/wordpress-theme.cjs`, `tools/wordpress-appearance.cjs`, `tools/wordpress.cjs`, `src/integrations/wordpress.css`, `extensions/wordpress/theme/`, `tests/wordpress*.py`, the generated package/manifest tooling and current WordPress workflow. Inspect actual paths on the new baseline.

### Navigation reference demos

- [Horizontal](https://uibms.github.io/UIBMSCSS/demos/navigation-horizontal/)
- [Vertical](https://uibms.github.io/UIBMSCSS/demos/navigation-vertical/)
- [Mega](https://uibms.github.io/UIBMSCSS/demos/navigation-mega/)
- [Demos catalogue](https://uibms.github.io/UIBMSCSS/demos/)

Use these as existing reference applications and source reuse opportunities; do not duplicate them as new theme-specific component implementations.

## 7. Proposed implementation roadmap (not started)

The approved design is final; the following twenty batch identifiers and sequence are the planning proposal. These are **not** a renumbering of the old WordPress Batches 1–18. Reconcile existing progress in WP-00, retain working features, adjust the batch scope only with an explicit reason, and avoid redoing previous validated work. Each batch needs tests as it is implemented, not just at the end.

| Stage | Batch | Scope and acceptance target |
|---|---|---|
| A — Foundation | WP-00 | Specification and baseline audit. Persist approved requirements in maintained repository documentation when authorized; inventory existing/partial/missing functionality, map per-property owners and risks, reconcile historical roadmap/acceptance, identify actual test/compatibility gates. No functional code changes in this batch. |
| A | WP-01 | Configuration foundation. Native authoritative settings, minimal supplementary schemas, inheritance, validation, migration, reset; test explicit zero, removal, local overrides and existing customization survival. |
| A | WP-02 | Global layout. 70ch/80rem/90rem, fluid/contained/boxed, intrinsic spacing and reflow, nested full alignment and sidebar boundaries, short-page footer, real editor/frontend parity. Reuse existing section work. |
| A | WP-03 | Typography and appearance. Reconcile existing projections, native fonts and semantic palettes, all independent appearance axes and contextual overrides; preserve native editor chrome and core independence. |
| B — Builder infrastructure | WP-04 | Unified Theme Builder shell. Actual native editing workspace, shared state and preview, capability enforcement, draft/live distinction, publish and reset; no disconnected mockup. |
| B | WP-05 | Shared controls. Color, typography, dimensions, spacing, shape, border, shadow, layout, ordering and assignment, Inherit/Automatic/Custom, keyboard access, validation and persistence. |
| C — Website structure | WP-06 | Header and navigation. Native template parts/menu entities, Classic default, reusable headers, horizontal/vertical/mega layouts and accessible mobile drawer with one primary list. |
| C | WP-07 | Footer. Two-row Classic, intrinsic configurable columns/rows, native reusable parts and assignments, empty-row collapse, mobile stacking, no forced branding. |
| C | WP-08 | Templates. Native hierarchy and Reading settings, standard/full/sidebar/canvas layouts, custom templates and assignments, individual overrides without affecting other pages. |
| D — Blog | WP-09 | Post Card Builder. Native Post Template composition, reorder/toggle components, default card style and 16:9 image, missing-field behavior, reusable preset architecture. |
| D | WP-10 | Archive Builder. Native main query inheritance, responsive grid/list and other layouts, featured queries, numbered pagination, optional filters with non-JS navigation and no duplicate/omitted posts. |
| D | WP-11 | Single Post Builder. Classic editorial, configurable native components, wide original image, tags/adjacent posts/comments, optional editorial tools, related cards reused, no article-content rewriting. |
| E — Blocks/patterns | WP-12 | Global Block Configuration. Comprehensive stable inventory, native appearance tools, global and individual configuration ownership, presets, overrides and parity. |
| E | WP-13 | Necessary block extensions. Demonstrated gaps only; native variants first, documented portability/accessibility, conditional assets, no speculative custom content types. |
| E | WP-14 | Section pattern library. Target 40–60 quality patterns, native compositions, inherited appearance/GEO-002, no duplicate CSS or new runtime. |
| E | WP-15 | Page compositions and website starters. Coordinated designs, editable patterns/parts, optional selection, no automatic demo import or existing-content overwrite. |
| F — Release | WP-16 | Presets, import/export and restoration. Versioned safe round trips, granular resets and content preservation, conflict review, native interoperability and portable `uibms-custom.css` generation. |
| F | WP-17 | Performance, security and accessibility audit. Asset isolation, native behavior, rendered contrast, capabilities/escaping/validation, manual accessibility evidence and no default remote requests/telemetry. |
| F | WP-18 | Comprehensive integration verification. Exact-candidate core/adapter/installed WordPress CI, all browser suites, parity, geometry, lifecycle, real Safari/device and assistive-technology evidence or explicit release-blocking gaps. |
| F | WP-19 | Release candidate and distribution. Reproducible installable ZIP, release notes, compatibility and update/rollback instructions, private installation acceptance, explicit separate approval before public release. |

Milestones: foundation candidate after WP-03; unified builder candidate after WP-05; standard website candidate after WP-08; blog candidate after WP-11; block/pattern candidate after WP-15; release candidate after WP-18/19. Deliver private installable test builds at meaningful milestones when authorized; do not confuse a merged PR with package acceptance or public release.

## 8. Mandatory per-batch procedure and validation gates

1. Fetch current repository baseline and PR status. Read applicable `AGENTS.md`, architecture and prior acceptance evidence. Confirm authorized scope and exact requirement IDs/defaults addressed. Identify reuse opportunities and potential conflicts before coding.
2. Maintain source ownership. Make a coherent focused change on a branch; avoid unrelated refactors, new geometry systems, copied components, hardcoded demo values and speculative blocks. Preserve user content/settings and core isolation. Follow the repository's actual build/packaging instructions.
3. Add meaningful behavioral, geometry and integration regression tests. Test changed inputs independently, combinations of appearance axes, explicit zero, override removal/reset, larger type, narrow containers, RTL and scoped adoption. Prefer risk-based/pairwise coverage and representative extremes over an arbitrary test-count target.
4. Rebuild generated outputs using the maintained packager; verify core distributions remain reproducible and unchanged where expected, manifest/package policies are respected, and the actual installable ZIP has the correct source identity and allowlist. Do not modify generated bundles by hand.
5. Open a focused PR when authorized, documenting rationale, reuse, requirements, behavior, migration, limitations, and validation evidence. Run/trigger the applicable workflows according to repo rules.
6. **Exact-head gate:** retrieve latest full PR head SHA, all required checks/Actions runs/jobs for that exact SHA, and inspect results. Verify build, core browsers, WordPress adapter and actual installed WordPress browsers, and applicable standalone/demo regressions. A check on an older SHA is not valid. Pending, canceled, failed, missing or unexpectedly skipped checks are not a successful behavioral verification. Identify legitimate workflow conditions and rerun required coverage or report a blocker; never equate a skip with a pass.
7. Diagnose failures using actual logs, reproduction and implementation contracts. Fix root implementation problems or demonstrably outdated expectations. Do not weaken assertions, change thresholds just to pass, delete browser coverage, hide skipped jobs, or bypass protection. Any test expectation change must be justified by approved behavior and keep equivalent meaningful coverage.
8. Re-fetch exact latest head after changes and after waiting for tests. Merge only with explicit user authorization/applicable standing authorization, all required evidence successful, and an expected-head guard when the tool supports it. If head moved, repeat the gate. Do not merge simply because a PR is technically mergeable.
9. Verify actual merge result, new main SHA and relevant main workflows. If applicable and authorized, verify actual Pages deployment URL/content or exact installable artifact, not only a green build. Verify ZIP on real WordPress installation for theme batches. Experimental WordPress outputs must not be publicly promoted before explicit approval. If direct verification is unavailable, state that limitation precisely.
10. Record the completed batch, final SHA, PR link, CI/job links and results, artifact/deployment identity, manual tests and unresolved blockers. Report meaningful progress/actionable blockers/verified completion. Never claim background work or completion unsupported by evidence. Update the handover/evidence register as appropriate.

### Existing test entry points (verified from README/workflow)

```sh
npm --prefix tools install --no-audit --no-fund
npm --prefix tools run test:wordpress
python tests/wordpress.py --browser chromium
python tests/wordpress.py --browser firefox
python tests/wordpress.py --browser webkit
```

The installed WordPress workflow handles real isolated WordPress/PHP setup, package generation, Playwright and suite orchestration. Inspect it before invoking scripts directly; do not assume these scripts will run without their environment variables/fixtures. Current suite paths include:

- `tests/wordpress-theme.py`, `tests/wordpress-appearance.py`, `tests/wordpress-geometry.py`, `tests/wordpress-typography.py`, `tests/wordpress-colors.py`, `tests/wordpress-layout.py`, `tests/wordpress-media.py`, `tests/wordpress-site-editor.py`.
- `tests/wordpress-candidate.py`, `tests/wordpress-sections.py`, `tests/wordpress-geometry-hierarchy.py`, `tests/wordpress-candidate-lifecycle.py`, `tests/wordpress-candidate-package.py`.
- Core build and cross-engine geometry/site regression workflows, and navigation/demo regressions as applicable; discover current names at the actual baseline.

### Minimum evidence matrix for release

| Area | Evidence required |
|---|---|
| Build and distributions | Source identity, reproducible core/adapter/theme artifacts, exact package content and no unauthorized release manifest changes |
| Browser engines | Actual Chromium, Firefox, WebKit jobs with complete relevant assertions, not a generic aggregate status |
| Installed WordPress | Supported core/PHP matrix, native serialization, editor/frontend and real saved configuration |
| GEO-002 | Tangent rail, shared inset, nested layout ownership, explicit zero/reset, Cover/Media & Text, density/shape/type, RTL, responsive bounds |
| CLS-004 | Native semantic markup, no redundant classes/wrappers, preserved native WordPress classes and scope isolation |
| Templates and blog | Hierarchy, full alignment, template/part assignments, native queries, pagination, missing fields, comments, portable content |
| Builders | Edit/preview/validate/publish/reopen, authorized APIs, reset, history, import/export conflicts and restoration |
| Security | Permission/nonce checks, validated CSS and data, escaping, safe imports, no unexpected remote assets |
| Accessibility | Keyboard, focus and drawer dismissal, screen readers, contrast actual rendered states, reduced motion, forced colors, zoom/reflow, real mobile touch |
| Lifecycle | Clean ZIP install, upgrade, switch themes, rollback/re-upgrade, preserve existing content/templates/styles/presets/navigation/patterns |
| Actual outputs | Relevant Pages deployment or exact private installable ZIP, release notes and verifiable artifact identity |

Actual real Safari and physical devices, OS/browser zoom, and human assistive-technology checks are distinct from Playwright WebKit/emulation. Automated checks alone do not certify WCAG AAA. Record what was actually tested and explicitly identify pending manual checks. Do not present metadata-only block inventory as live visual coverage.

## 9. WP-00 — immediate action after owner authorization

**Goal:** consolidate the approved specification into durable project documentation, reconcile the experimental theme's real existing implementation, and produce an actionable gap/evidence register without modifying functional code.

Suggested outputs (proposed file locations; inspect repository conventions first): a permanent WordPress theme specification, updated WordPress roadmap with the new WP-00–WP-19 IDs, and a traceable acceptance/gap matrix tied to the 245 approved settings. Existing `ROADMAP.md`, `ACCEPTANCE.md`, `README.md`, `coverage.json` and relevant architecture references should be reconciled, not duplicated into conflicting documentation. Preserve historical evidence and distinguish design approval from implementation/test status.

For every approved requirement classify: implemented and verified on a named revision; implemented but not fully verified; partial; missing; conflicting/historical; deferred/not applicable. Include source path/owner, relevant regression suite or missing evidence, next batch, and decision/blocker. Verify current installed support and actual generated package, not just presence of source. Establish a per-property configuration ownership matrix and a list of genuine native gaps. Identify whether any planned features require changed distribution/compatibility decisions before coding.

Acceptance for WP-00:

- [ ] Current baseline, open PRs, root/nested contributor rules and architecture reviewed.
- [ ] All ten phases and 245 approved settings faithfully documented without making mockups authoritative.
- [ ] Legacy batch history distinguished from new WP identifiers; current candidate metadata/acceptance discrepancies reconciled.
- [ ] Gap matrix identifies existing implementation, relevant tests and actual missing functionality; no fabricated evidence.
- [ ] Ownership/precedence risks, theme slug migration, compatibility, release and manual-test blockers explicitly recorded.
- [ ] No functional CSS/PHP/JS/template changes, no generated artifact promotion, no new mandatory dependency, no Animation Studio changes.
- [ ] If authorized as a PR: relevant documentation/build checks pass on exact latest head; merge verified under normal gate. Provide durable links and next-batch recommendation.

## 10. Open technical questions — not approved as final implementation decisions

- Keep existing WordPress 6.9 and PHP 8.3 minimum initially as a recommendation; validate supported versions against required native APIs and real CI. Do not silently raise/lower the minimum or rely on experimental Gutenberg features.
- Production theme name/slug and migration from `uibms-reference`: preserve WordPress theme-specific Global Styles/template customizations and existing user content; do not rename destructively.
- Actual supplementary settings schema, property-by-property native ownership, conflict handling and exact builder integration points; avoid duplicating native records or rewriting saved block attributes unnecessarily.
- Template assignment rules beyond native assignment, reusable card presets and related/featured query edge cases; determine genuine missing functionality first.
- Secure update delivery, release identity, source/license compatibility, and exact export formats. `uibms-custom.css` is portable derived appearance, not an entire website backup. The proposed filenames and internal package layout are not binding.
- Direct release is approved as a future strategy, but the repository currently restricts experimental WordPress publication/download links/manifest promotion until explicit release approval. WordPress.org-compatible edition is deferred; review current directory rules if ever pursued.
- Accessibility certification and real-device validation are unresolved release evidence, not automatic outcomes of CI.

## 11. Session transition and continuing handovers

At each session transition, record last verified `main` SHA, active branch/PR and full head SHA, batch ID, changed files, exact CI run/job IDs and conclusions, artifact/deployment links, completed versus remaining acceptance criteria, blockers and next action. Do not assume any job is running or finished after switching sessions. Re-query status. If the current environment lacks a required execution/connector capability, describe the blocker and preserve actionable evidence rather than invent results.

**Status for this handover:** All planning defaults approved; WP-00 through WP-19 pending. Current repository inspection was read-only. No new implementation, documentation commit, branch, PR, build, CI run, release or deployment was created by this handover. The prior navigation PR merge was verified as repository metadata only. No new installed-theme execution, comprehensive file-by-file audit, direct Pages deployment check or manual accessibility testing was performed. The roadmap/batch ordering and suggested file locations are proposed implementation decisions to reconcile during WP-00. No secrets or credentials are required by this handover.

### Copy this message into the next session (attach this Markdown file)

> Read the attached UIBMS WordPress Theme Engineering Handover in full. Continue work in UIBMS/UIBMSCSS using the current repository baseline, not a stale commit. All 10 planning phases and 245 defaults are approved; do not ask me to approve them again. Read the root and applicable nested AGENTS.md and docs/ARCHITECTURE.md before touching anything. GEO-002, CLS-004, TOK-005, TOK-011, semantic HTML, native CSS-first architecture, contextual appearance, native Gutenberg ownership, existing shared components, content portability and AAA accessibility target are permanent requirements. Animation Studio is a separate product and excluded. Start WP-00 only: consolidate the specification and reconcile the existing WordPress roadmap, actual implementation, test evidence and gaps. Do not modify functional code or promote experimental packages. Report meaningful progress and actionable blockers only. For any authorized PR, verify required checks on the exact latest head before merging; never weaken behavioral assertions. Verify actual merge and relevant outputs. Do not proceed to WP-01 or later until I authorize the next batch.

