# UIBMS CSS — Architecture and foundational principles

Status: foundational direction established; initial source implementation in progress.
Baseline date: 2026-11-24.

This document records the current, ground-up design direction. Earlier superseded CSS architecture discussions are not an active specification. The Established principles and Approved architectural decisions sections record adopted direction; proposals and open questions do not authorize implementation. Where an earlier decision leaves a detail open and a later explicit approval resolves it, the later approval governs that detail; historical decision text is retained.

## Product purpose

UIBMS CSS exists to deliver a genuinely easier, more approachable way to build professional web interfaces, especially for agentic coding. Its distinction must come from useful improvements, not novelty alone. Native CSS knowledge remains applicable, and developers retain freedom over their applications.

## Established principles

### P-001 — Modern interoperable CSS

Use modern native CSS features already reliably adopted across Chromium/Blink, Apple Safari/WebKit and Mozilla Firefox/Gecko. Prefer modern native solutions over outdated workarounds. Evaluate new CSS features as they achieve cross-engine interoperability. Minimum supported versions, feature acceptance criteria and the test matrix remain open; experimental or incomplete implementations are not part of the initial required baseline.

### P-002 — Minimalism and optimization

Aim for minimal necessary CSS, strong loading and rendering performance, maintainability, and continuous improvement as CSS evolves. Do not impose arbitrary size budgets, artificial restrictions or unnecessary design limitations. Avoid redundant functionality without sacrificing useful capabilities or clarity. Evaluate optimization through evidence rather than assumptions.

### P-003 — Meaningful tokenization

Tokenize where a value or relationship represents meaningful design intent, reuse, configuration or adaptation. Use native CSS custom properties where appropriate. Do not mechanically replace every declaration with a token. Avoid unnecessary indirection. The token hierarchy, categories and names remain undecided.

### P-004 — AAA accessibility by default

Framework-provided default styles and supported configurations must target applicable WCAG 2.2 Level AAA criteria, including applicable lower-level criteria. Accessible defaults must not depend on developer opt-in. Respect user accessibility preferences and preserve essential interaction feedback. Developers remain free to override defaults; the framework cannot certify full website conformance because HTML semantics, content and application behavior also matter. Verify applicable requirements through testing. The detailed accessibility test plan remains open.

### P-005 — Human-first and agent-oriented development

Make functionality approachable, discoverable, predictable and easy to use for humans and AI coding agents. Reduce unnecessary framework-specific knowledge and avoid requiring developers or agents to repeatedly solve the same styling problems. Aim for genuine ease of correct implementation, not a new proprietary styling language. Documentation and discoverability mechanisms remain open.

### P-014 — Meaningful data attributes

Provide useful, high-level HTML data attributes for design configuration. The user explicitly identified light/dark/automatic color schemes and named palettes such as Gold and Ocean. Other attributes should be justified by meaningful ease of work rather than mirroring individual CSS properties. Names, supported values, scope, inheritance, composition and customization are open for design. The exact spelling of illustrative attributes such as data-theme and data-palette is not yet a public contract.

### P-015 — Living interfaces

Provide useful CSS interaction and visual effects by default so screen interfaces feel responsive and alive rather than resemble flat print views. Effects must remain consistent with accessibility, performance and minimalism. Preserve essential feedback when decorative motion is reduced. Exact effect behaviors, strengths, timing and default element coverage are undecided.

### P-016 — Original and configurable visual effects identity

Treat effects as a major data-attribute-controlled design dimension. Develop a distinctive UIBMS visual and interaction identity by default, provide a useful catalog of general-purpose effects without unnecessary bloat, and allow developers to select alternative effect styles or platform-aware behavior. Maintain high engineering and accessibility standards. The exact default profile, alternative profiles, attribute syntax, individual effects, composition and delivery mechanism are open. Platform awareness must distinguish actual detectable browser capabilities and preferences from unsupported assumptions about operating systems.

## Proposals to evaluate, not approved requirements

The following ideas were raised during discussion and have not been individually selected:

- P-006: self-describing architecture.
- P-007: intent-oriented development.
- P-008: intrinsic adaptability.
- P-009: predictable composition.
- P-010: developer sovereignty / avoiding unnecessary lock-in.
- P-011: evidence-driven quality and comparative agentic coding benchmarks.
- P-012: a single authoritative source of truth for implementation, documentation and machine-readable interfaces.
- P-013: continuous native modernization (specific governance and migration policy remain open).

Additional architectural topics to resolve include semantic HTML-first defaults, responsibility boundaries between classes and data attributes, non-invasive adoption, modular extensibility, intelligent defaults and quality verification.

## Approved architectural decisions

### ARC-001 — Default HTML styling

Status: approved — Option C, 2026-11-24.

UIBMS CSS follows a native HTML-first approach with optional scoped adoption.

- Including the framework normally provides modern, accessible and interactive default styling for standard HTML elements without requiring framework-specific classes or attributes.
- Classes and data attributes enhance or customize the default experience rather than being prerequisites for basic styling.
- Existing applications must also be able to adopt UIBMS CSS within selected areas without applying framework styling to the entire document.
- Preserve ordinary CSS customization and avoid unnecessary duplication between global and scoped adoption.

The exact default element coverage, scoping interface, selector architecture, inheritance boundaries, reset behavior and delivery mechanism remain open. Scoped adoption must be tested for leakage and interaction with existing styles. This approval establishes the architectural direction, not a particular implementation.

### ARC-002 — Scope of default HTML styling

Status: approved — Option C, 2026-11-24.

UIBMS CSS provides comprehensive, context-aware default styling for relevant visual native HTML elements, preserving native semantics and functionality.

- Cover typography, links, buttons, form controls, tables, lists, basic document structure, dialogs, popovers, details and summaries, progress bars and meters, figures and captions, code blocks and quotations, fieldsets and legends, and media elements.
- Adapt elements meaningfully to their surrounding design context, interaction states, inherited settings and available space. Examples include buttons adapting to theme, density and effects; tables adapting to available space; dialogs adapting dimensions and effects; images respecting available content dimensions; and preformatted content handling overflow appropriately.
- Preserve predictable, minimal and overridable behavior. Do not automatically assign application-specific layout roles to structural or semantic elements (for example, do not turn every section into a card or every aside into a sidebar).
- Apply the same principles in global and scoped adoption, as established in ARC-001.

Exact element coverage, contextual adaptation rules, tokens, selectors and implementation details remain open. Illustrative behaviors are design targets rather than approved implementation contracts.

### ARC-003 — Separation of CSS classes and data attributes

Status: approved — Option C, 2026-11-24.

Maintain strict separation of responsibilities with contextual configuration.

- Native HTML provides document structure and semantics.
- CSS classes provide reusable styling and layout functionality.
- HTML data attributes express meaningful configuration, appearance and effects, including design contexts that apply to descendant elements where appropriate.
- Design tokens expose meaningful customizable design values.
- Native pseudo-classes express interaction states; native CSS mechanisms handle environmental conditions.
- Custom CSS remains unrestricted for individual developer requirements.
- Avoid offering the same framework functionality through interchangeable classes and data attributes. Keep their public responsibilities clear and predictable.
- Support nested design contexts and localized overrides through native cascade and inheritance where appropriate, without requiring repeated attributes on every descendant.

The precise class and attribute names, accepted values, responsibility boundaries, inheritance rules, precedence and scoping implementation remain open. Illustrative markup is not a finalized API.

### ARC-004 — CSS cascade, specificity and developer freedom

Status: approved — Option C, 2026-11-24.

Use native CSS cascade layers together with deliberately low-specificity framework defaults.

- Organize framework styling using native cascade layers (`@layer`), with explicit and predictable styling priorities.
- Prefer low-specificity selectors where appropriate, including `:where()`, to avoid specificity escalation.
- Avoid unnecessary `!important` declarations and preserve native CSS cascade and inheritance.
- Developers must be able to override framework visual decisions using ordinary CSS without requiring a special overriding mechanism. Normal unlayered author declarations take precedence over normal layered author declarations, subject to the native cascade.
- Apply these principles consistently to global and scoped adoption and contextual configuration.

The number, names, order, responsibilities and organization of layers, and exact selector conventions, remain open. This decision does not prescribe a particular layer structure or prohibit developers from using any valid CSS.

### ARC-005 — Modularity and CSS distribution

Status: approved — Option C, 2026-11-24.

Provide a ready-to-use, lightweight default distribution, independently available extensions, and an optional comprehensive distribution, all derived from the same source architecture.

- The default distribution must deliver the original UIBMS experience, including native HTML styling, meaningful tokens, applicable AAA accessibility defaults and fundamental interaction effects.
- Additional palettes, specialized effects and other optional capabilities may be distributed as independently loadable extensions.
- A comprehensive distribution may combine the default distribution and all standard extensions for developers who prefer complete functionality.
- Developers must not need build tools or mandatory configuration to consume the published CSS distributions.
- Avoid maintaining duplicate implementations of shared functionality. Keep the default distribution free of unnecessary optional CSS while retaining a complete default experience.
- Preserve the approved native cascade, contextual configuration and scoped adoption principles across distributions.

Exact source structure, distribution names, extension boundaries, dependency contracts, layer ordering and build tooling are open. Examples of how distributions could be consumed are illustrative, not an approved public API.

### ARC-006 — Source CSS language and build tooling

Status: approved — Option C, 2026-11-24.

Maintain exclusively native CSS source and use automated tooling to generate, validate and minify distributions.

- Author framework styles in native, interoperable CSS, not Sass, Less or a proprietary styling language.
- Automate distribution assembly, dependency resolution, validation and minification while preserving native CSS semantics and the approved cascade architecture.
- Build tooling serves maintainers and must not be required by consumers of published CSS distributions.
- Do not require experimental syntax transformations or browser runtime polyfills for the established native CSS baseline.
- Generate default, extension and comprehensive distributions from the same maintained source according to ARC-005.

The tooling, package manager, source directory structure, validation rules, build pipeline and output filenames remain undecided. This decision approves the approach, not a specific toolchain.

### ARC-007 — Cascade layer architecture

Status: approved — Option C, 2026-11-24.

Use a responsibility-based native CSS cascade layer architecture.

- Introduce a cascade layer only when it serves a meaningful styling-priority or precedence purpose, not merely because a source directory, feature or CSS category exists.
- Keep source organization independent from cascade layer organization.
- Use nested layers where they solve a genuine architectural problem, while avoiding unnecessary hierarchy and complexity.
- Maintain predictable framework priorities, low-specificity defaults and ordinary developer overrides, as established in ARC-004.
- Preserve consistency across default, extended, complete and scoped distributions.
- Accessibility must be integrated throughout the framework; it is not solely the responsibility of any dedicated preferences or accessibility layer.

The illustrated reset, defaults, configuration, features and preferences layers are candidates, not approved layer names, boundaries or ordering. Evaluate each proposed layer individually before establishing the actual architecture.

### LYR-001 — Minimal native reset layer

Status: approved — Option B, 2026-11-24.

Provide a dedicated, minimal UIBMS CSS reset layer using modern native CSS.

- Normalize meaningful browser inconsistencies and establish consistent box-sizing behavior.
- Include only declarations with a justified technical purpose. Avoid obsolete browser workarounds and unnecessary blanket resets.
- Preserve useful browser defaults, native HTML functionality and accessibility features.
- Support both global and scoped adoption without unintended changes outside the chosen scope.
- Keep visual identity, typography design, palettes, element appearance, layout features and effects outside the reset's responsibilities.
- Place reset declarations at a lower cascade priority than the framework's subsequent visual styling.

The exact layer identifier, selectors, declarations and scoped implementation remain open. Illustrative reset code is not an approved implementation.

### LYR-002 — Unified defaults layer

Status: approved — Option B, 2026-11-24.

Use a unified cascade layer for default design tokens and native HTML styling, with separate source files where useful. Do not introduce separate token, element or interaction sublayers without a demonstrated precedence requirement.

- Provide default design tokens, native element appearance, typography, colors, native interaction states and the original UIBMS visual identity.
- Give defaults higher cascade priority than the minimal reset approved in LYR-001.
- Keep browser normalization outside the defaults layer.
- Keep alternative palettes and profiles, and explicitly requested layout functionality, outside the defaults layer's responsibility; their precise cascade placement remains open.
- Preserve low specificity, native CSS customization, contextual behavior, scoped adoption, meaningful tokenization and applicable AAA accessibility defaults.
- Introduce nested layers only if a genuine cascade-priority problem subsequently justifies them.

The exact layer identifier, source file organization, token names, selectors and declarations remain open. Illustrative CSS is not an approved implementation.

### LYR-003 — Unified configuration layer

Status: approved — Option B, 2026-11-24.

Use a dedicated, unified configuration cascade layer with higher priority than the defaults layer approved in LYR-002.

- Handle color schemes, palettes, effects profiles, alternative design presets and other meaningful contextual design settings.
- Prefer overriding relevant design tokens and settings over duplicating native HTML styling or effect implementations.
- Allow independently distributed palettes, profiles and other configuration extensions to contribute to the same layer.
- Keep default token values, native HTML styling, individual effect implementations and layout functionality outside this layer's responsibility.
- Keep independent configuration dimensions composable and avoid unnecessary sublayers. Introduce nested priorities only when an actual precedence requirement justifies them.
- Preserve contextual inheritance, nested design environments, low specificity, scoped adoption, applicable AAA defaults and ordinary developer overrides. Cascade layer priority does not replace normal CSS inheritance rules.

The exact layer identifier, token and attribute names, supported values, inheritance boundaries, configuration precedence rules and implementation remain open. Illustrative CSS is not an approved implementation.

### LYR-004 — Unified features layer

Status: approved — Option B, 2026-11-24.

Use a dedicated, unified features cascade layer with higher priority than the configuration layer approved in LYR-003.

- Handle explicitly requested reusable layout and styling functionality through CSS classes, and individual visual effects through meaningful data attributes, preserving the responsibility separation approved in ARC-003.
- Keep default element styling and default interaction effects in the defaults layer, contextual design settings in the configuration layer, and browser normalization in the reset layer.
- Allow both default and optional distributions to contribute to the features layer. Distribution packaging and cascade priority remain independent architectural concepts.
- Introduce nested feature layers only where a demonstrated precedence problem justifies them.
- Preserve low specificity, contextual configuration, scoped adoption, native CSS customization, minimalism and applicable AAA accessibility defaults.

The exact layer identifier, feature catalog, class and attribute names, selectors, declarations, composition rules and packaging remain open. This approval does not authorize a particular component library or utility catalog; illustrative code is not an approved implementation.

### LYR-005 — Hybrid preferences layer

Status: approved — Option C, 2026-11-24.

Provide a dedicated preferences cascade layer for shared user and environmental adaptations requiring higher cascade priority, while keeping feature-specific adaptations with their respective implementations.

- Give the preferences layer the highest normal cascade priority within the framework.
- Respect reduced motion, contrast and forced-color preferences, input and hover capabilities, print conditions and automatic color scheme selection where applicable.
- Use shared preference overrides where meaningful; do not centralize every media query or duplicate feature-specific adaptation rules unnecessarily.
- Preserve essential interaction feedback, native accessibility behavior and ordinary developer customization.
- Ensure locally configured or inherited tokens do not accidentally defeat framework accessibility adaptations in nested or scoped design environments.
- Integrate accessibility across all layers, rather than delegating all accessibility responsibilities to preferences.

The exact layer identifier, media queries, token contracts, scope boundaries and declarations remain open. Illustrative CSS is not an approved implementation.

### Consolidated cascade architecture

The approved responsibility-based layer order, from lowest to highest priority for normal framework declarations, is:

1. Reset (LYR-001): minimal browser normalization.
2. Defaults (LYR-002): default tokens, native HTML styling and original UIBMS visual experience.
3. Configuration (LYR-003): contextual themes, palettes, effects profiles and design settings.
4. Features (LYR-004): explicitly requested layout, styling and individual effects.
5. Preferences (LYR-005): shared user and environmental adaptations requiring priority.

Normal unlayered author CSS overrides normal layered framework declarations according to the native CSS cascade. Layer priorities do not supersede inheritance rules; important declarations have reversed layer precedence. Source organization and distribution packaging remain independent of cascade layers. Exact public layer identifiers, declaration order syntax and extension contracts are not yet approved.

### ARC-008 — Natural, unprefixed naming

Status: approved — Option A, 2026-11-24.

Use natural, concise and descriptive unprefixed names as the framework's naming strategy. Prioritize UIBMS CSS's own coherent conventions rather than designing its public interfaces around compatibility with competing CSS frameworks.

- Use meaningful, readable names for CSS classes, data attributes and design tokens without requiring a UIBMS brand prefix.
- Avoid duplicate prefixed and unprefixed interfaces.
- Prioritize consistency, discoverability and ease of use for humans and AI coding agents.
- Do not introduce naming complexity merely to avoid collisions with other CSS frameworks. Document potential conflicts rather than promising automatic compatibility with competing naming systems.
- Retain native web standards compatibility, approved scoped adoption, ordinary CSS overrides and developer freedom. Independence from competing frameworks does not change these requirements.

Exact identifiers, naming grammar and any technically necessary private implementation identifiers remain open. No particular class, attribute, token or cascade layer identifier is approved by the illustrative naming examples.

### ARC-009 — Natural, descriptive and native CSS-aligned naming

Status: approved — Option C, 2026-11-24.

Use natural, concise and descriptive identifiers that follow established native CSS terminology wherever appropriate.

- Use lowercase, hyphen-separated words for framework-defined classes, data attributes, custom properties and their named values.
- Avoid arbitrary abbreviations and redundant words; prefer familiar terminology over framework-specific vocabulary.
- Use meaningful, discoverable names for attribute values instead of opaque codes.
- Preserve the unprefixed naming strategy approved in ARC-008.
- Prioritize clarity and consistency for both humans and AI coding agents without introducing a separate styling language.

The examples used in the decision discussion illustrate the naming grammar only. Exact public class, attribute, token and layer identifiers and supported values remain open.

### TOK-001 — Organic, relationship-based token architecture

Status: approved — Option C, 2026-11-24.

Design a flexible network of meaningful design values and relationships rather than requiring a fixed primitive, semantic and component hierarchy.

- Create independent tokens where independent control provides value, and derived tokens where a meaningful relationship exists.
- Introduce component-specific tokens only when independent customization justifies them.
- Use native CSS custom properties, mathematics and interoperable color functions where appropriate.
- Avoid redundant aliases, unnecessary intermediate tokens and mechanical tokenization of CSS declarations.
- Support contextual overrides and preserve native CSS cascade and inheritance. Dependent values must resolve in the intended context; inherited custom properties do not automatically recompute their variable references in a descendant context.
- Evaluate derived colors and other configurable values against applicable AAA accessibility requirements for framework-provided defaults and supported presets.

The token inventory, exact identifiers, values, relationships, computation strategies, inheritance boundaries and registration rules remain open. Illustrative CSS is not an approved implementation.

### TOK-002 — Context-aware token resolution

Status: approved — Option C, 2026-11-24.

Provide global token defaults, contextual overrides, scoped adoption and nested design environments using native CSS cascade and inheritance.

- Inherit settings from the surrounding design context unless explicitly overridden.
- Preserve independent configuration dimensions so changing one setting does not unintentionally reset unrelated settings.
- Support local developer overrides and ensure dependent values resolve within the intended context.
- Account for the fact that inherited custom properties have already resolved their variable references at the element on which their computed values were established. Overriding a referenced token on a descendant does not automatically recompute an inherited dependent custom property.
- Choose appropriate native computation strategies per relationship, including calculations at the point of consumption or context-local derived declarations where justified.
- Avoid mechanically redeclaring every token in every design context. Preserve minimalism, predictable composition, accessibility preferences and ordinary CSS customization.

Exact token declarations, computation strategies, context boundaries, selectors and inheritance rules remain open. Illustrative markup, palettes and CSS are not approved implementation contracts.

### TOK-003 — Meaningful custom property registration

Status: approved — Option C, 2026-11-24.

Use ordinary native CSS custom properties by default and register selected properties with `@property` only when a genuine technical benefit justifies registration.

- Consider registration for typed values, interpolatable custom properties used by visual effects, explicit inheritance behavior and meaningful initial values.
- Avoid registering every design token mechanically or unnecessarily restricting valid developer customization.
- Account for document-wide registration behavior: an individual scoped adoption area does not isolate a custom property's registration.
- Preserve the context-aware token architecture approved in TOK-002, the native CSS compatibility baseline, accessibility preferences and minimalism.
- Evaluate each proposed registration against its actual purpose, supported syntax, initial value, inheritance behavior and potential interactions with other declarations.

Exact registered properties, syntax descriptors, initial values, inheritance settings and implementation remain open. Illustrative animation code is not an approved implementation.

### TOK-004 — Foundational tokens with organic expansion

Status: approved — Option C, 2026-11-24.

Establish a coherent collection of meaningful foundational design tokens, then expand it in response to genuine implementation and customization requirements.

- Consider color, typography, spacing, geometry, borders, depth, motion and effects as potential foundational domains rather than mandatory token collections.
- Reuse established foundational tokens and meaningful relationships wherever appropriate.
- Introduce additional or component-specific tokens only when independent control or another concrete requirement provides value.
- Where appropriate, use native custom property fallbacks to expose optional overrides without redundant default declarations. Document supported override contracts, including their expected values and contextual behavior.
- Avoid speculative token inventories, unnecessary aliases and unused declarations.
- Preserve the relationship-based architecture, contextual resolution, selective property registration, applicable AAA accessibility defaults and unrestricted developer customization established in earlier decisions.

The initial token domains, inventory, public identifiers, default values, derivation rules and optional override contracts remain open. Illustrative CSS is not an approved implementation.

### TOK-005 — Intelligent hybrid color system

Status: approved — Option C, 2026-11-24.

Use meaningful foundational color roles, native computational relationships where appropriate, and explicitly defined and verified colors where accessibility or visual identity requires them.

- Define coordinated color identities rather than requiring extensive predefined numerical color scales.
- Use modern interoperable native CSS color capabilities, including OKLCH, OKLAB, color-mix(), light-dark(), currentColor and system colors, where technically appropriate.
- **OKLCH palette source (approved 2026-11-29):** author all maintained palette color roles and root defaults in OKLCH. Convert the original sRGB palettes without changing their intended rendered colors, role assignments or light/dark relationships. Preserve numerical precision and verify actual rendered color equivalence; do not compare CSSOM serialization strings to infer a visual change. Existing expressive palettes remain experimental until separately approved for distribution.
- **Functional color foundation (approved 2026-11-29; supersedes the earlier requirement to preserve Natural's exact sRGB colors).** Color follows functionality, semantic meaning and visual hierarchy; no framework-mandated 60/30/10 ratio or other color-area quota. Natural is the first redesigned palette: pure white page, card, panel, header, sidebar and field surfaces in light mode; achromatic dark surfaces in dark mode; achromatic text, borders, dividers and shadows. Supporting neutral tints are reserved for feedback, disabled controls and code/table structure. A yellow primary accent identifies actions, while contrast-appropriate accent ink serves thin/functional indicators. Default/Natural ordinary links use independent link ink: pure black in light mode and the approved yellow action accent in dark mode; other palettes retain their accent-derived link ink. Preserve underlines, focus, disabled semantics and nested palette overrides. Selected states use a derived tint and non-color state cues. Semantic success, warning, danger and information remain independent. Ocean, Gold, Forest, Bordeaux, Slate, Royal and Terracotta share the Natural foundation and have individually approved expressive accents. The documentation-only expressive palettes use the same neutral backgrounds and keep their experimental accent roles.
- **Approved accent and dark-foundation refinement (2026-11-29):** Default/Natural and Gold retain the same yellow/amber accent in both schemes. Ocean, Forest, Bordeaux, Royal, Slate and Terracotta use individually approved vibrant light-mode and deeper dark-mode OKLCH action fills. Dark page, surface and subtle surface are neutral OKLCH 16%, 20.462653% and 25.196475%, respectively; structural/control borders use neutral 56% OKLCH lightness in dark mode, with stronger boundaries restored when the user requests more contrast. Light structural surfaces and borders remain unchanged. Accent ink is independent from action fills where required for readable links and thin indicators. Preserve exact approved fills and assess actual text contrast in all states; some approved fill/state combinations meet AA rather than AAA, so do not claim blanket AAA conformance.
- **Action appearance:** native buttons default to the full primary accent with on-accent text. Local data-variant="secondary" uses the neutral surface; data-variant="flat" uses transparent resting fill and neutral interaction feedback. File selector buttons remain secondary. Derive hover and press with 5% and 12% OKLab mixes toward black for primary, or local foreground for neutral actions; hue continuity is preserved. Use existing neutral functional borders, keep focus, disabled/validation semantics and geometry independent, and verify rendered contrast across all states. Navigation, tabs, menus and other low-emphasis controls use neutral tonal feedback rather than a palette-wide hue jump. No new layout classes or color runtime.
- Use native slash alpha in OKLCH for explicitly translucent colors, and derive dependent opacity variants with color-mix() or supported relative color syntax. Preserve the existing interpolation/compositing space where needed for visual equivalence; do not replace transparent borders with whole-element opacity. Recheck contrast against the actual composited background. Native color inputs, external assets, test reference values and consumer overrides may retain their appropriate color formats.
- Support contextual inheritance, themes, palettes and effects through the approved token architecture.
- Prioritize applicable WCAG 2.2 AAA accessibility requirements for framework-provided defaults and supported color combinations over automatic color generation. Mathematical derivation does not by itself establish accessible contrast.
- Verify actual foreground/background combinations and interaction states, including those affected by derived colors, translucency or effects.
- Preserve developer customization, meaningful tokenization and minimal duplication.

The functional Natural foundation and button appearance rules above are approved; optional complementary accent values remain open. Illustrative palettes and CSS do not override these contracts.

### TOK-006 — Independent themes and coordinated palettes

Status: approved — Option C, 2026-11-24.

Keep color scheme selection and palette selection independent, with coordinated light and dark color values within each palette wherever required.

- Support light, dark and automatic color schemes; automatic selection follows the user's system preference.
- Palettes establish coordinated color identities rather than separate combined theme-palette names.
- Use native interoperable CSS mechanisms, including color-scheme and light-dark() where appropriate, to resolve the color scheme in the intended context.
- Permit nested light and dark environments to retain the inherited palette, and nested palette environments to retain their inherited color scheme unless explicitly overridden.
- Keep effects profiles independently configurable. Reuse shared element styling rather than duplicate implementations for each combination.
- Verify framework-provided palette and scheme combinations, including interaction states, against applicable AAA accessibility requirements. Do not rely on automatic color inversion or transformation alone.
- Preserve contextual token resolution, scoped adoption, low specificity and developer customization.

Exact attribute and token identifiers, default palette, color values, derivation methods and implementation remain open. The illustrative selectors, palettes and code are not approved implementation contracts.

### TOK-007 — Neutral foundation with configurable accent identity

Status: approved — Option C, 2026-11-24.

Establish a neutral foundational color identity with a distinctive, independently customizable accent.

- Provide coordinated neutral surfaces, backgrounds and foregrounds for light and dark environments.
- Give developers the ability to customize the accent identity independently or choose a complete palette that also changes coordinated surface and other color roles.
- Preserve the independence of color scheme, palette and effects configuration approved in TOK-006.
- Develop a recognizable UIBMS identity through typography, proportions, geometry, interaction behavior and signature effects rather than depending exclusively on a particular brand color.
- Preserve meaningful tokenization, contextual inheritance, native CSS customization and applicable AAA accessibility defaults; verify supported accent and palette combinations.

The default accent color, exact color values, public token identifiers, configuration mechanism and palette catalog remain open. Illustrative previews are not approved implementations.

Clarification — 2026-11-24: The default framework color identity must remain natural and brand-independent. Do not select Bordeaux or any other corporate branding color merely because it belongs to the UIBMS company identity. Company branding and the CSS framework's visual identity are independent. The exact default colors and accent values remain open. This clarification does not approve the proposed DAT-009 palette catalog or distribution strategy.

### TOK-008 — Intrinsic and computational typography

Status: approved — Option C, 2026-11-24.

Establish an adaptive, accessible typography system using meaningful foundational tokens, native CSS mathematics and context-aware relationships rather than a fixed or exclusively breakpoint-driven scale.

- Use native system fonts by default, without mandatory external font downloads. Preserve developer freedom to select other fonts and introduce optional typography profiles.
- Use relative units, fluid sizing, appropriate bounds and meaningful heading relationships where beneficial.
- Provide readable line heights, sensible long-form reading measures and modern interoperable text wrapping.
- Respect user font preferences, browser zoom, text resizing, reflow, writing direction and language-specific typography requirements.
- Verify typography against applicable WCAG 2.2 Level AAA criteria. Fluid sizing must not undermine text scaling or readability.
- Preserve contextual token resolution, predictable composition, minimal CSS and native developer overrides.

The exact font stacks, default sizes, scaling formulas, heading relationships, token identifiers, line heights, reading measures and optional profiles remain open. Illustrative code and previews are not approved implementation contracts.

### TOK-009 — Intrinsic and context-aware spacing

Status: approved — Option C, 2026-11-24.

Establish consistent spatial relationships through meaningful foundational spacing values, native CSS calculations, contextual density and intrinsic adaptation.

- Prefer meaningful configurable spacing tokens and derived relationships over an extensive predetermined numerical spacing scale.
- Support contextual interface density, allowing different design environments to adjust spacing without changing unrelated settings.
- Use relative units, native mathematical functions, intrinsic responsiveness and CSS logical properties where beneficial.
- Preserve readable spacing, content reflow and applicable AAA interaction target sizes. Compact density must not compromise accessibility defaults.
- Preserve context-aware token resolution, ordinary native CSS customization and developer freedom over dimensions.
- Introduce spacing utilities only where a concrete reuse requirement justifies them.

Exact spacing tokens, formulas, density values, attribute identifiers, interaction target implementations and default dimensions remain open. Illustrative CSS and previews are not approved implementation contracts.

### TOK-010 — Context-aware geometry with configurable identity

Status: approved — Option C, 2026-11-24.

Establish coordinated geometry through meaningful foundational tokens, native computational relationships and contextual geometry profiles.

- Support independent configuration of corner geometry, borders and proportions without unnecessarily changing color, typography, spacing or interaction behavior.
- Use intrinsic sizing, logical properties, native aspect ratios and other interoperable CSS capabilities where appropriate.
- Derive related geometry values where a meaningful relationship exists rather than establishing unnecessary fixed scales.
- Allow contextual geometry profiles and local developer overrides while preserving the approved token inheritance and resolution architecture.
- Maintain visible boundaries, focus indicators, readable content, accessible interaction targets and applicable AAA accessibility defaults.
- Evaluate emerging shape capabilities when they meet the approved cross-browser interoperability requirements.

The exact geometry tokens, profile names, attribute identifiers, default values, shape definitions and implementation remain open. Illustrative CSS and previews are not approved implementation contracts.

### TOK-011 — Context-aware surface and depth system

Status: approved — Option C, 2026-11-24.

Establish a coordinated surface and visual depth architecture using meaningful shared tokens and native CSS mechanisms rather than relying exclusively on fixed shadow scales.

- Express visual depth through appropriate combinations of shadows, inset shadows, borders, illumination, transparency, backdrop filters, gradients, color relationships and interaction-driven changes.
- Distinguish surface appearance, perceived elevation and interaction effects, and keep visual elevation independent of actual stacking order and z-index.
- Support light and dark environments and share meaningful surface and depth tokens across configurable effects profiles instead of duplicating implementations.
- **Contextual shadow profile (approved 2026-11-29):** data-shadow selects outer elevation independently of geometry, density, material, theme and stacking. Support none, subtle, default and strong; omission and unrecognized values inherit, default restores the original level. Derive offset, blur and theme-aware OKLCH alpha from a single scale (0, 0.5, 1, 1.75) applied to the original 0.2rem offset and 0.9rem blur; cap dark alpha at 0.55. Reuse the public --shadow token in existing elevated surfaces. Flat panels and matte surfaces remain flat; inset control feedback, material highlights and focus halos are independent. None uses a zero-size, zero-alpha shadow so composition with inset highlights and halos stays valid. Do not treat shadows as necessary boundaries or change hit targets or z-index. Respect ordinary author overrides and user preferences. The optional material and picker engines must carry this contextual setting and avoid filters for invisible shadows.
- Preserve predictable composition, contextual inheritance, ordinary developer overrides and the approved cascade architecture.
- Verify visible boundaries, foreground/background contrast and applicable AAA accessibility requirements, including translucency and changing interaction states.
- Evaluate rendering cost and avoid unnecessary filters, shadows or other effects; preserve useful fallbacks and environmental preferences.

Exact surface profiles, depth tokens, elevation calculations, configuration mechanisms, defaults and implementation remain open. Illustrative CSS and previews are not approved implementation contracts.

### TOK-012 — Context-aware motion language

Status: approved — Option C, 2026-11-24.

Establish a coordinated, recognizable motion language combining meaningful computational relationships, interaction-specific behavior, contextual effects profiles and environmental awareness.

- Use native CSS animations and transitions, with shared foundational values for duration, easing, distance, intensity, scale, delay and opacity where technically justified.
- Distinguish the purposes of feedback, navigation, entrance, exit, transformation, attention, progress, elevation and optional decorative motion. Different purposes may require different timing and easing.
- Reuse underlying motion implementations across effects profiles rather than duplicating styling for each profile.
- Keep motion independent of palette and geometry selection unless an explicitly documented interaction requires coordination.
- Prefer performant motion mechanisms, avoid unnecessary layout recalculation, continuous decorative animation and universal transition: all declarations, and preserve immediate interaction responsiveness.
- Respect reduced-motion preferences automatically and preserve essential visual feedback when non-essential motion is disabled.
- Maintain contextual token resolution, predictable composition, native developer customization and applicable AAA accessibility defaults.

The exact motion token inventory, values, timing curves, effects profiles, behavior contracts and implementation remain open. Illustrative CSS and previews are not approved implementation contracts.

### DAT-001 — Independent contextual and individual feature attributes

Status: approved — Option C, 2026-11-24.

Organize meaningful HTML data attributes into independent contextual configuration dimensions and individual feature requests, rather than combining unrelated settings into a single attribute.

- Contextual attributes establish design environments that apply to descendants through native CSS inheritance and contextual token resolution where appropriate.
- Individual feature attributes request specific functionality on the selected element without automatically activating the same feature on descendants.
- Keep configuration dimensions independent, composable, predictable and easy to discover for humans and coding agents.
- Preserve the strict responsibility separation between classes and data attributes established in ARC-003.
- All attributes are optional; native HTML receives the default UIBMS visual experience without additional configuration.
- Candidate contextual responsibilities include color scheme, palette, effects profile, density, geometry and typography. Individual visual effects are a candidate feature responsibility.

Exact attribute identifiers, supported values, inheritance and reset rules, feature composition, validation, extension contracts and implementation remain open. Illustrative attribute names and markup are not a finalized public API.

### DAT-002 — Selective inheritance with explicit restoration

Status: approved — Option C, 2026-11-24.

Contextual attributes override only their own design dimension. Other dimensions retain their surrounding configuration through the approved native CSS inheritance and token resolution architecture.

- Omitted contextual attributes retain the surrounding configuration, or framework defaults where no surrounding configuration applies.
- Recognized values configure the corresponding dimension without resetting unrelated settings.
- Provide an explicit means to restore the framework default for an individual dimension without resetting other dimensions.
- Support automatic environmental adaptation and explicit disabling where meaningful for the particular dimension or optional functionality.
- Unrecognized values should leave inherited or default configuration unaffected rather than produce unrelated changes.
- Preserve nested-context predictability, developer overrides, accessibility preferences and the distinction between contextual configurations and individual feature requests.

The proposed values default, auto and none are illustrative conventions; not every attribute requires every special value. Exact reserved values, selectors, reset mechanisms and implementation remain open.

### DAT-003 — Composable individual features and interaction contexts

Status: approved — Option C, 2026-11-24.

Support multiple space-separated feature values in meaningful individual feature attributes, with distinct interaction contexts where they provide genuine value.

- Allow compatible visual effects to compose on the same element through a declarative, human-readable and agent-friendly HTML interface.
- Distinguish general visual effects from context-specific requests, such as hover, activation, focus, entrance, exit and scroll-driven effects, wherever appropriate.
- Use native interoperable CSS mechanisms wherever technically possible; evaluate any features requiring additional runtime behavior separately rather than introducing a mandatory runtime.
- Establish predictable composition and documented conflict-resolution behavior for effects that manipulate overlapping CSS properties.
- Preserve native interaction semantics, keyboard focus, environmental preferences, applicable AAA accessibility defaults and developer customization.
- Preserve the distinction between contextual effects profiles and individual feature requests established in DAT-001. Individual requests do not automatically activate those features on descendants.

The attribute names, interaction contexts, supported effect values, composition and conflict-resolution rules, fallback behavior and implementation remain open. Illustrative CSS, markup and previews are not approved public API contracts.

### DAT-004 — Composable effect channels and predictable conflict resolution

Status: approved — Option C, 2026-11-24.

Compose individual effects through independent responsibilities and native CSS mechanisms rather than relying on accidental cascade conflicts or enumerating every possible effect combination.

- Allow compatible effects to contribute independently to shared visual results through native properties and meaningful custom properties where technically justified.
- Use independent native properties, such as translate, rotate and scale, where suitable; otherwise combine contributions through a shared implementation with explicitly defined composition behavior.
- Consider translation, rotation, scale, illumination, elevation, opacity, filters and surface appearance as potential effect channels, not a mandatory inventory.
- Establish documented precedence for incompatible effects and effects that target the same channel. Do not depend on the order of space-separated values in HTML attributes.
- Preserve the approved cascade architecture, contextual token resolution, scoped adoption, developer overrides, native interaction semantics and accessibility preferences.
- Avoid unnecessary combination-specific selectors, redundant properties and implementation complexity.

Exact effect channels, composition functions, precedence rules, supported combinations, internal and public identifiers, and implementation remain open. Illustrative CSS and previews are not approved implementation contracts.

### DAT-005 — Explicit control over default and individual effects

Status: approved — Option C, 2026-11-24.

Allow developers to retain, replace, extend, restore or disable optional default effects for each individual interaction context.

- Omitting an individual feature attribute retains the default behavior supplied by the applicable contextual effects profile.
- Explicit recognized effect requests replace the optional default effects for that interaction context unless the developer explicitly requests extension of the default behavior.
- Provide a means to retain or restore the applicable default effects, combine them with compatible explicit effects, or disable optional effects for the selected context.
- Keep other interaction contexts unaffected and preserve the independent contextual profile configuration and composition rules established in DAT-001 through DAT-004.
- Preserve essential focus indicators, accessibility feedback, native interaction semantics and environmental preferences even when optional effects are disabled.
- Maintain ordinary CSS developer customization and avoid requiring additional CSS merely to select the supported default, replacement, extension or disabling behaviors.

The illustrative individual attribute values default and none, and effect names such as glow, are not finalized public API identifiers. Exact syntax, handling of invalid or contradictory combinations, precedence and implementation remain open.

### DAT-006 — Purpose-driven foundational public attribute catalog

The approved local `data-variant` action appearance (TOK-005, 2026-11-29) is a component-local choice, not a global Appearance profile or an inherited effect channel. Secondary and flat are recognized on native action buttons; omission selects the primary appearance.

Status: approved — Option C, 2026-11-24.

Approve the following 13 public HTML data attribute names and responsibilities as the initial UIBMS CSS API design. The catalog is foundational and extensible, not an obligation to implement all features immediately.

| Contextual configuration attribute | Responsibility |
| --- | --- |
| `data-theme` | Color scheme |
| `data-palette` | Color identity |
| `data-effects` | Effects profile |
| `data-density` | Interface density |
| `data-shape` | Geometry profile |
| `data-typography` | Typography profile |

| Individual feature attribute | Responsibility |
| --- | --- |
| `data-effect` | General visual effects |
| `data-hover` | Hover effects |
| `data-active` | Activation effects |
| `data-focus` | Focus effects |
| `data-entrance` | Entrance animations |
| `data-exit` | Exit animations |
| `data-scroll` | Scroll-driven effects |

- Preserve independent contextual configuration, selective inheritance and explicit restoration under DAT-001 and DAT-002.
- Preserve individual feature composition, interaction-specific responsibilities and explicit control over default effects under DAT-003 through DAT-005.
- Expand the catalog only where a meaningful implementation requirement justifies an additional public attribute.
- Do not introduce attributes that merely reproduce native CSS declarations, such as arbitrary padding, margin, width or background assignments.
- All attributes remain optional, with native HTML defaults, applicable AAA accessibility requirements and ordinary developer customization preserved.

The 13 names and responsibilities are approved. Supported values, reserved keywords, validation and conflict handling, feature availability by distribution, implementation order and technical implementation remain open. Earlier illustrative attribute values and markup do not constitute additional approved API contracts.

### DAT-007 — Shared attribute vocabulary and context-specific applicability

Status: approved — Option C, 2026-11-24.

Establish consistent reserved keywords and value conventions for the public data attribute API, supporting each reserved keyword only where it has a meaningful responsibility.

| Reserved keyword or condition | Meaning |
| --- | --- |
| `default` | Restore applicable default behavior |
| `auto` | Follow environmental conditions |
| `none` | Disable optional functionality |
| Omitted attribute | Preserve inherited or default behavior |

- Contextual configuration attributes accept a single named value. Individual feature attributes accept space-separated feature values.
- Public values are lowercase, descriptive and hyphen-separated where necessary. Multiple feature values are independent of their order.
- Unrecognized contextual values leave inherited or default configuration unaffected.
- Ignore unrecognized individual feature values while applying recognized requests. If there are no recognized requests, preserve default behavior; an empty feature attribute also preserves default behavior.
- Repeated feature values apply only once. Where supported, the reserved value `none` takes precedence over other feature values and disables optional functionality in that interaction context.
- Preserve the explicit extension behavior established in DAT-005: combining `default` with recognized individual effects retains the applicable default effects and adds compatible requests.
- Do not introduce a proprietary expression language or require JavaScript validation for CSS functionality. Preserve native interaction semantics, essential accessibility feedback and user preferences.

The shared keywords and behavioral conventions above are approved. Individual attribute value catalogs, applicability of each reserved keyword, detailed effect precedence and technical implementation remain open. Example palette, profile and effect names are illustrative.

### DAT-008 — Environment-first color scheme configuration

Status: approved — Option C, 2026-11-24.

The public contextual attribute `data-theme` controls the color scheme independently of palette, typography, geometry, density and effects.

| Value or condition | Behavior |
| --- | --- |
| `light` | Select the light color scheme |
| `dark` | Select the dark color scheme |
| `auto` | Follow the user's system color preference |
| Omitted | Inherit the surrounding theme; use automatic behavior in the absence of a surrounding configuration |
| Unrecognized | Preserve inherited or default behavior |

- The initial supported named values are exactly `light`, `dark` and `auto`. A separate `default` value is unnecessary because `auto` explicitly restores the framework's environment-first behavior.
- Support nested color scheme selection and retain independent palette and other contextual settings under TOK-006 and DAT-002.
- Use native interoperable CSS color scheme mechanisms without requiring JavaScript. Respect applicable accessibility preferences, including forced colors, even when a developer explicitly selects light or dark.
- Preserve scoped adoption, low specificity and native developer customization.

The named values and behavioral contract are approved. Selectors, token resolution, scoped-adoption implementation and accessibility verification remain open. Illustrative CSS is not an approved implementation.

### DAT-009 — Natural default palette and optional palette extensions

Status: approved — revised Option C, 2026-11-24.

Provide a natural, neutral and brand-independent default palette in the standard UIBMS CSS distribution. The corporate UIBMS branding does not determine the CSS framework's visual identity.

- Provide additional color identities as independently loadable optional palette extensions, with all official palettes available in the comprehensive distribution.
- Support developer-defined palettes through documented native CSS color token contracts without requiring modifications to the framework.
- Preserve independent light, dark and automatic color schemes, contextual palette inheritance, explicit restoration and the applicable AAA accessibility defaults.
- Avoid duplicating native element styling across palettes. Do not require separate palette extensions for the natural default appearance.
- Treat the palette catalog as extensible, with additions driven by genuine design requirements.

The revised proposed collection consists of Natural (default), Ocean, Gold, Forest, Bordeaux, Slate, Royal and Terracotta. Bordeaux is an optional color identity only, not the framework default. The natural default makes a separate Neutral palette unnecessary. The user's latest approval establishes the natural default and optional/custom palette distribution strategy; exact palette identifiers, optional collection membership, color values, filenames, token contracts and accessibility verification remain open.

Illustrative previews are not approved implementation contracts.

### DAT-010 — Original UIBMS effects profile with optional alternatives

Status: approved — Option C, 2026-11-24.

The public contextual attribute `data-effects` selects a coordinated visual and interaction effects profile independently of the color scheme, palette, geometry, typography and density.

| Approved value | Responsibility |
| --- | --- |
| `default` | Original UIBMS signature effects |
| `minimal` | Restrained, subtle feedback |
| `fluid` | Smooth, expressive transitions |
| `dynamic` | More pronounced interaction effects |
| `none` | Disable optional effects |

- Include the original signature effects and Minimal in the standard distribution. Fluid and Dynamic are independently loadable alternatives and are included in the full distribution.
- Support contextual inheritance and selective overrides; omission retains the surrounding profile or uses Minimal at the adoption root.
- Reuse shared motion, surface, depth and effect-channel implementations instead of duplicating styling for each profile.
- Keep optional effect disabling available without compromising essential focus indicators, state feedback, native functionality or applicable AAA accessibility requirements. Respect environmental preferences, including reduced motion, in every profile.
- Preserve individual effect requests and their context-specific replacement and extension behavior under DAT-003 through DAT-005.

The five profile identifiers and their responsibilities are approved. Exact visual designs, effects, token values, distribution filenames, precedence details, and implementation and verification remain open. Illustrative previews are not approved implementation contracts.

### Framework startup defaults

Approved 2026-11-29. With no appearance attributes, both standard and full distributions use Auto theme, Default palette (Natural), Compact density, Soft shape, Subtle decorative borders, no outer shadow, Minimal effects, and the default material. The website Appearance menu selects those same values on a fresh visit or Restore defaults. Explicit profile values still select their documented presets, including the original balanced geometry, original elevation, and original UIBMS effects.

Minimal is part of core and the standalone Minimal stylesheet remains available for compatibility.

### DAT-011 — Essential density, geometry and typography profiles

Status: approved — Option C, 2026-11-24.

Establish the following initial public profile identifiers and responsibilities, with organic expansion and support for developer-defined profiles.

| `data-density` value | Responsibility |
| --- | --- |
| `default` | Balanced spacing |
| `compact` | Space-efficient interfaces |
| `spacious` | Generous spacing |
| `auto` | Context-aware density |

| `data-shape` value | Responsibility |
| --- | --- |
| `default` | Original UIBMS geometry |
| `sharp` | Angular geometry |
| `soft` | Subtly rounded geometry |
| `rounded` | Pronounced rounded geometry |
| `organic` | Expressive geometry |

| `data-typography` value | Responsibility |
| --- | --- |
| `default` | Native system typography |
| `editorial` | Reading-oriented typography |
| `technical` | Technical content and interfaces |
| `expressive` | Stronger typographic hierarchy |

- Keep all three contextual dimensions independent, optional and inheritable, in accordance with DAT-001, DAT-002 and DAT-007.
- Include original defaults in the core distribution; introduce alternative profiles according to genuine implementation requirements without unnecessary CSS growth.
- Preserve intrinsic spacing, context-aware geometry and accessible computational typography under TOK-008 through TOK-010, including user font preferences, content reflow, visible boundaries and applicable AAA interaction target sizes.
- Support developer-defined profiles through documented native CSS token contracts.

The 13 profile identifiers and their responsibilities across the three attributes are approved. Exact styles, measurements, font stacks, automatic density behavior, distribution details and implementation remain open. Illustrative markup does not approve additional palette identifiers or other API values.

### DAT-012 — Shared effect library with context-specific applicability

Status: approved — Option C, 2026-11-24.

Maintain one shared effects library across the seven approved individual feature attributes, with each effect available only in interaction contexts where it is meaningful and technically appropriate.

- Reuse underlying effect definitions and shared composition mechanisms wherever possible instead of duplicating implementations for each interaction attribute.
- Document each effect's identity, supported contexts, configurable parameters, composition and conflict-resolution rules, accessibility behavior, and technical requirements.
- Preserve the independent contextual profiles, explicit effect requests and default/replacement/extension behavior established in DAT-001 through DAT-011.
- Preserve native interaction semantics, environmental preferences, applicable AAA accessibility defaults and developer customization.
- Evaluate effects requiring unsupported CSS capabilities or additional runtime behavior separately; no mandatory runtime or unsupported behavior is approved.
- Expand the effects library organically and avoid unnecessary CSS growth.

The example effects lift, glow, scale, press, reveal, fade, rotate, shine and parallax and their proposed context mappings are illustrative, not an approved effects inventory. Exact effect identifiers, context support, parameters, distribution and implementation remain open.

### CLS-001 — Intent-oriented reusable classes

Status: approved — Option C, 2026-11-24.

Use CSS classes for meaningful reusable layout and styling intentions that complement native HTML defaults, rather than adopting a utility-first or component-first framework architecture.

- Introduce classes only when they provide useful reusable functionality beyond the native element experience; avoid mechanically reproducing individual CSS declarations as a large utility catalog.
- Avoid requiring predefined component markup, structural wrappers or classes merely to receive default native element styling.
- Preserve the strict responsibility separation approved in ARC-003: HTML provides semantics and structure; classes provide reusable layout and styling; data attributes configure design contexts and effects; custom properties provide design values; native pseudo-classes express interaction states.
- Candidate class responsibilities include layout, structure, surfaces, alignment, typography, accessibility helpers and explicit element variants. These are illustrative categories, not a mandatory inventory.
- Preserve natural, descriptive, unprefixed naming, low specificity, scoped adoption, applicable AAA accessibility defaults and unrestricted native CSS customization.
- Expand the class catalog organically according to genuine reuse requirements and avoid unnecessary CSS growth.

Exact class names, supported variants, composition behavior, distribution and implementation remain open. Illustrative class names and markup are not approved public API contracts.

### CLS-002 — Intrinsic layout patterns

Status: approved — Option C, 2026-11-24.

Provide meaningful reusable layout patterns that adapt intrinsically to available space and content rather than requiring a predetermined column grid or a large collection of individual layout utilities.

- Use native CSS Grid and Flexbox, content-aware dimensions and logical properties wherever appropriate.
- Favor intrinsic responsiveness; use container queries or other interoperable native CSS mechanisms where they provide a concrete benefit.
- Support composition of adaptive grids, flexible arrangements, vertical flow, wrapping clusters, sidebar layouts, split content areas, centered content and content-width management.
- Avoid mandatory twelve-column systems, unnecessary breakpoint-specific classes and imposed structural wrappers.
- Preserve meaningful spacing relationships, contextual density, accessible reflow, native HTML semantics, low specificity and unrestricted developer customization.
- Keep layout classes independent of palette, geometry and effects configuration under the approved class and data attribute responsibility boundaries.

The proposed names grid, flex, stack, cluster, sidebar, split, center and container are illustrative candidates. Exact class identifiers, layout contracts, dimensions, responsive behavior and implementation remain open. Illustrative CSS is not an approved implementation.

### CLS-003 — Foundational public class catalog

Status: approved — Option C, 2026-11-24.

Establish the following 13 public class names and responsibilities as the initial UIBMS CSS class catalog.

| Layout class | Responsibility |
| --- | --- |
| `grid` | Adaptive grid arrangement |
| `flex` | Flexible content arrangement |
| `stack` | Vertical content flow |
| `cluster` | Wrapping content arrangement |
| `sidebar` | Adaptive sidebar layout |
| `split` | Coordinated content areas |
| `center` | Content centering |
| `container` | Content width management |

| Styling class | Responsibility |
| --- | --- |
| `card` | Self-contained content surface |
| `panel` | Structured interface surface |
| `lead` | Introductory text |
| `truncate` | Single-line text truncation |
| `visually-hidden` | Visually hidden but assistive-technology-accessible content |

- Preserve the intent-oriented, intrinsic layout architecture approved in CLS-001 and CLS-002, including optional classes, native HTML defaults, low specificity and unrestricted native CSS customization.
- Keep classes distinct from contextual configuration and individual effects attributes.
- Introduce additional classes only where genuine reusable functionality justifies them, without a speculative utility inventory or imposed component markup.
- Verify accessibility, including reflow, access to meaningful truncated content and appropriate treatment of focusable visually hidden elements.

The 13 identifiers and their responsibilities are approved. Exact class implementations, dimensions, token contracts, supported combinations, distribution and detailed composition behavior remain open. Illustrative markup is not an approved implementation.

### CLS-004 — Minimal component markup and contextual native CSS

Status: approved, 2026-11-27.

Apply the semantic HTML-first, minimal-class approach to the whole framework, its optional extensions, documentation and application demos.

- Identify a reusable component with a meaningful class when native element styling alone is insufficient. Prefer native HTML elements, semantic attributes and structural relationships for its internal content.
- Use native CSS nesting to express component context, with direct-child selectors where the component owns that structure and `:where()` where appropriate to preserve low specificity. Avoid deep or brittle selectors and unintended styling of nested components.
- Eliminate redundant child classes and wrappers; retain meaningful layout/surface composition, accessibility hooks, and explicit distinctions that cannot be represented safely by native semantics. Do not introduce custom HTML elements as a component system.
- Keep shared styles, design tokens, contextual data attributes, cascade layers and responsive behavior authoritative. Do not duplicate declarations or add new utilities merely to remove a class.
- Prefer native HTML and CSS interaction and positioning. Keep JavaScript optional for behavior that native mechanisms cannot adequately provide, including accessible keyboard interactions and dynamic data.
- Preserve existing supported markup during migration where practical; teach the minimal native pattern first and verify behavior, scoping, responsiveness and accessibility before removing compatibility hooks.

The aim is the minimum necessary markup and CSS, not an arbitrary number of classes or mandatory use of nesting when a simple selector is clearer.

### GEO-002 — Mathematically derived contextual geometry

Status: approved, 2026-11-28. Applies to every future UIBMS CSS core module, optional component/engine, documentation example and application demo. Extends TOK-001, TOK-008 through TOK-012 and CLS-004; it does not replace them.

For overlays, GEO-002 supersedes the original GEO-001/IMP-002 three-times-radius approximation: use the smaller of twice the base radius and the base radius plus the actual surface padding and border. The same bound governs native dialogs, popovers, command palettes and enhanced picker surfaces. Sharp stays sharp; docked edges retain their logical boundary treatment.

**Permanent engineering rule:** derive dependent visual dimensions from their actual geometric or typographic relationship whenever CSS can express it clearly. A developer should not have to calculate a second value after changing the first. Prefer native CSS mathematics, intrinsic layout and semantic structural selectors over independent magic numbers, repeated values, manual child classes or JavaScript measurements.

- Start with existing authoritative tokens: `--space`, `--radius`, `--border-width`, `--target-size`, typography, motion and palette roles. Distinguish genuine independent design inputs from dependent dimensions. Do not create a global geometry system or tokenize every constant.
- Compute related quantities at the component that owns the geometry. Use local private properties only where the result is reused, and preserve explicit consumer overrides. Relative units in custom properties resolve where consumed; do not assume they capture a parent's measured dimensions.
- Prefer `lh`, `cap`, `em`, `ch`, logical axes, `aspect-ratio`, `calc()`, `min()`, `max()`, `clamp()`, intrinsic grids and container queries. Use typed arithmetic, mathematical constants or newer geometry features only where they simplify a genuine relationship, with a working fallback. Do not add a class or data attribute solely to activate an automatic sizing formula.
- For a circular concentric inner corner, use max(0, outer radius - intervening padding - outer border), but only when those surfaces share the relevant inset edges and the CSS owns those dimensions. Independently positioned controls retain their own radius; arbitrary author overrides, elliptical and asymmetrically inset corners require separate treatment. Normalize length-valued zero to 0px when subtracting lengths.
- **Shape-safe content rail (approved 2026-11-29).** Text-bearing rounded surfaces and controls must align their content at or inside the tangent where the curved cap joins the straight edge. For a circular corner with outer radius R and border thickness B, the minimum logical inline padding is max(0px, R - B); use max(normal density-dependent padding, R - B) on each relevant side. The distance from the outer border edge to the text/content rail is consequently at least R. Centered dense numeric grids (calendar days, hours and other short scalar options) retain their intrinsic grid sizing; do not make those controls wider merely to imitate a prose rail. Use the larger of the two relevant corner radii per inline side; a docked square edge has no curve contribution. The entire text block, including wrapped lines, shares that rail. Keep block padding and inter-item gaps independently density-aware. A layout-only frame (e.g. a media-only surface or a homogeneous inset tile grid) may retain a concentric structural inset; its text-bearing descendants enforce their own safe rail. For menu/list row groups, the outer inset plus the row's own inset must reach the outer tangent, and the row's text must respect its own radius. Do not shrink every corner to evade this requirement or rely on text alignment alone.
- Use the owner's length-valued radius token and border/padding inputs directly in ordinary CSS, with logical axes. For asymmetric insets, a circular shared inner radius is bounded by the larger intervening inset; truly concentric circular corners require equal insets. Keep native controls and intentional icon-only/circular targets intact. For oversized custom single-line pill controls, bound the rail radius by the nominal half-height derived from line height, vertical padding, border and target size; CSS may further normalize painted radii to fit the used box. This is a conservative layout approximation, not a measurement of glyph outlines or arbitrary author-specified elliptical radii. Respect authored icon dimensions and native form semantics. Align range thumbs using (track thickness - thumb thickness)/2; reserve the space required by embedded controls from their shared geometry; derive a collapsed rail from the actual control target plus its insets.
- Treat text geometry as part of GEO-002: a padded surface owns the common logical text edge, and explicit layout gaps must not duplicate document margins. Apply the shape-safe rail before grouping related label/control and metric label/value spacing using bounded line-height relationships. Align actual line boxes, allow long or multilingual text to wrap, and retain independent semantic type hierarchy, glyph metrics, list indentation and author overrides. Never substitute universal glyph trimming or a fixed baseline grid for native text layout.
- Preserve the minimum accessible hit area, readable content, keyboard and focus behavior, forced colors, reduced motion, RTL, independent density/shape/typography profiles, host isolation and developer freedom. A mathematical formula must never silently reduce an accessible minimum, clip content, or substitute a decorative element for a native control.
- Keep intentional independent values (palette roles, accessible minimums, semantic breakpoints, animation design, data values) explicit. Do not introduce expensive or fragile mathematics just for uniformity. JavaScript remains optional for genuinely dynamic data, browser compatibility, measured geometry or interaction; do not use it to do CSS's job.
- Every new or changed geometry relationship must be documented at its source or in the relevant component contract, illustrated through the existing catalogue when useful, and tested against contextual overrides, small containers, larger type, both writing directions and the applicable browser engines. Regenerate the maintained distributions through the existing packager and verify the actual website before merging.

### HTM-001 — Comprehensive, context-aware native HTML styling

Status: approved — Option C, 2026-11-24.

Establish comprehensive native HTML styling according to each element's semantic responsibility, without mandatory classes, data attributes, predefined layouts or structural wrappers. This decision elaborates ARC-001 and ARC-002.

- Cover relevant typography, links, forms, actions, lists, tables, native interactive elements, indicators, technical and editorial content, media and semantic structure.
- Preserve native element semantics, functionality and browser interaction behavior, including specialized input types, dialogs, popovers and disclosure controls.
- Apply meaningful foundational design tokens, inherited configuration, context-aware dimensions and appropriate interaction feedback.
- Do not automatically turn semantic structural elements such as header, footer, main, nav, article, section and aside into particular layouts or component surfaces.
- Preserve scoped adoption, low specificity, applicable AAA accessibility defaults, user preferences and unrestricted developer customization.

The coverage categories are approved. The exact element and state inventory, visual styles, selectors, browser-specific treatment and implementation remain open. Illustrative previews are not approved implementation contracts.

### HTM-002 — Semantic and context-aware interaction states

Status: approved — Option C, 2026-11-24.

Style interaction states according to the native element's semantic purpose, behavior and surrounding design context rather than applying a universal decorative effect to all controls.

- Use native pseudo-classes and semantic attributes where appropriate, including hover, active, focus-visible, focus-within, disabled, checked, indeterminate, read-only, user-valid, user-invalid, required, open, popover-open and target states. Apply selectors only to elements for which the state is meaningful.
- Avoid simulating native states through unnecessary classes or data attributes. Style legitimate semantic and accessibility attributes where applicable without implying that CSS alone implements their behavior.
- Avoid premature form error presentation before relevant user interaction; preserve native validation and appropriate accessible error communication.
- Preserve keyboard, pointer and touch interactions, browser functionality, visible focus and understandable state feedback without relying solely on color or animation.
- Integrate optional visual effects and contextual profiles without compromising essential feedback, environmental preferences or applicable AAA accessibility requirements.

The semantic state styling architecture is approved. Exact state inventory, selectors, browser compatibility, visual treatments and implementation remain open.

### HTM-003 — Progressive native form control customization

Status: approved — Option C, 2026-11-24.

Customize native form controls where meaningful while preserving their underlying browser functionality, semantic behavior and accessibility.

- Provide coordinated visual styling for text inputs, textareas, selects, checkboxes, radio buttons, range controls, date and time inputs, color pickers, file inputs, password fields, search fields and numerical inputs according to their respective native capabilities.
- Preserve native pickers, selection behavior, numerical controls, validation, autofill and password manager compatibility.
- Use accent-color and other interoperable native CSS styling mechanisms where appropriate. Use appearance: none selectively only when the resulting control retains its functionality and accessible state feedback.
- Preserve keyboard, pointer and touch interaction, visible focus, readable states, accessible target sizes and applicable AAA accessibility defaults.
- Do not require JavaScript or mandatory structural wrappers for native form control styling.
- Introduce advanced native control styling capabilities when they meet the approved interoperability requirements; retain functional native fallbacks where necessary.

The progressive customization approach is approved. Exact control designs, specialized selectors, supported enhancement capabilities, browser-specific treatment and implementation remain open.

### ARC-010 — Global by default with optional scoped distribution

Status: approved — Option C, 2026-11-24.

Provide global and explicitly scoped adoption modes generated from the same maintained native CSS source.

- The global distribution applies the default UIBMS CSS experience without requiring special HTML classes or data attributes.
- The optional scoped distribution applies framework styling within explicitly selected adoption areas, supporting embedded applications, plugins and gradual adoption without applying framework selector rules indiscriminately to the surrounding document.
- Cover reset, defaults, contextual configurations, reusable classes, effects and applicable preference adaptations within the scope.
- Evaluate native @scope and low-specificity scoped selectors against the approved cross-browser interoperability requirements; preserve natural inheritance, native cascade behavior and developer overrides.
- Account explicitly for document-wide definitions, including custom property registrations and animation identifiers, which are not isolated merely by scoping selectors. Scoped adoption is not equivalent to complete isolation from host styles.
- Preserve the single maintained native CSS source, automated packaging, optional extension architecture, applicable AAA accessibility defaults and native HTML functionality.

Exact distribution filenames, scope marker, selectors, treatment of document-wide definitions, integration behavior and verification remain open. Illustrative filenames and markup are not approved implementation contracts.

### ARC-011 — Responsibility-based modular source structure

Status: approved — Option C, 2026-11-24.

Organize maintained native CSS source files by functional responsibility, independently of cascade-layer priority and generated distribution boundaries.

| Approved directory | Responsibility |
| --- | --- |
| `src/reset/` | Native CSS reset |
| `src/tokens/` | Foundational design properties |
| `src/elements/` | Native HTML styling |
| `src/layouts/` | Reusable layout classes |
| `src/styles/` | Reusable styling classes |
| `src/palettes/` | Color identities |
| `src/profiles/` | Contextual design configurations |
| `src/effects/` | Shared visual effects library |
| `src/preferences/` | Environmental and accessibility adaptations |
| `dist/` | Generated distributions |
| `tests/` | Automated verification |
| `examples/` | Demonstrations |
| `docs/` | Architecture and developer documentation |
| `tools/` | Build and validation tooling |

- Maintain repository-level README.md and a LICENSE file; this directory decision does not select licensing terms.
- Preserve the five-layer cascade architecture approved in ARC-007 and LYR-001 through LYR-005; source directories do not establish cascade priority.
- Preserve a single maintained native CSS source with generated global, scoped and modular distributions under ARC-005, ARC-006 and ARC-010.
- Create directories, subdirectories and files only when required. Avoid empty scaffolding, redundant implementations and unnecessary organizational complexity.
- Preserve discoverability and clear responsibilities for human developers and coding agents.

The directory names and responsibilities are approved. Exact source filenames, internal organization, build tooling, distribution filenames and packaging contracts remain open. No source directories or production CSS are created by this documentation decision.

### ARC-012 — Standard and comprehensive distributions with optional extensions

Status: approved — Option C, 2026-11-24.

Generate ready-to-use standard and comprehensive CSS distributions for both global and scoped adoption from the same maintained native CSS source.

| Approved distribution filename | Responsibility |
| --- | --- |
| `dist/uibms.css` | Standard global framework |
| `dist/uibms.min.css` | Minified standard global framework |
| `dist/uibms.full.css` | Comprehensive global framework including official extensions |
| `dist/uibms.full.min.css` | Minified comprehensive global framework |
| `dist/uibms.scoped.css` | Standard scoped framework |
| `dist/uibms.scoped.min.css` | Minified standard scoped framework |
| `dist/uibms.scoped.full.css` | Comprehensive scoped framework including official extensions |
| `dist/uibms.scoped.full.min.css` | Minified comprehensive scoped framework |

Approved extension directories are `dist/extensions/palettes/`, `dist/extensions/profiles/` and `dist/extensions/effects/`.

- The standard distribution must provide a complete default experience through a single stylesheet without requiring a consumer build process, JavaScript or external dependencies.
- Additional official palettes, profiles and effects may be independently loaded as extensions; the comprehensive distribution incorporates all official extensions.
- Extensions must support the corresponding adoption mode, including scoped installations, without inadvertently styling the surrounding document.
- Minified distributions must preserve the behavior of their corresponding unminified distributions.
- Preserve the approved native source architecture, cascade-layer ordering, contextual configuration, applicable AAA accessibility defaults and automated generation.

The eight distribution filenames and extension directory structure are approved. Exact extension filenames, scope marker, generation tooling, dependency resolution, compatibility checks and implementation remain open. No production distribution files are created by this documentation decision.

### ARC-013 — Natural cascade layer identifiers and scoped adoption marker

Status: approved — Option A, 2026-11-24.

Use the following unprefixed, top-level native CSS cascade layer identifiers in ascending order of normal declaration priority:

```css
@layer reset, defaults, configuration, features, preferences;
```

- Preserve the responsibilities and precedence established in LYR-001 through LYR-005. No enclosing framework layer or brand prefix is required.
- Generate distributions and extensions with consistent layer ordering. Respect native cascade behavior, including the reversal of layer precedence for important declarations.
- Use the presence of the HTML attribute `data-uibms` as the scoped adoption marker. Its responsibility is to identify an adoption area, not to select a design configuration or effect.
- Global adoption remains classless and does not require this marker. Scoped distributions and their corresponding extensions must honor the selected adoption areas.
- Preserve the natural naming strategy approved in ARC-008 and ARC-009, low specificity, developer overrides and the scope limitations established in ARC-010.

The five layer identifiers and the `data-uibms` marker are approved. Exact scoping implementation, handling of document-wide definitions, CSS generation tooling and implementation verification remain open.

### ARC-014 — Minimal development tooling and deferred distribution automation

Status: approved — revised approach, 2026-11-24.

Prioritize development of the actual native CSS framework rather than building a CSS build ecosystem. A custom build engine or elaborate build pipeline is not required.

- Author the framework directly in native CSS, without mandatory preprocessors, transpilation or proprietary styling syntax.
- Use native CSS imports and the approved cascade-layer architecture during development where appropriate.
- Do not introduce unnecessary development dependencies or a custom build engine.
- Introduce simple distribution assembly, minification and scoped generation automation only when a concrete need arises. Use established syntax-aware processing if needed to preserve CSS semantics, rather than implementing a general-purpose CSS processor.
- Introduce verification tooling when justified by actual testing and accessibility requirements.
- Preserve the distribution commitments under ARC-005, ARC-010 and ARC-012, including equivalent global, scoped and minified variants from one maintained source and independently loadable extensions. Deferral of tooling does not remove these commitments.
- Production use remains independent of JavaScript, consumer-side build tooling and external runtime dependencies.

The simplified approach is approved in place of the earlier, unapproved build-engine alternatives. Exact release automation, commands, dependencies, scoped generation technique and verification tooling remain open until needed.

### RST-001 — Initial minimal native CSS reset implementation

Status: approved, 2026-11-24.

The starting reset implementation is limited to consistent border-box sizing for elements and their before/after pseudo-elements, and font inheritance for native button, input, select and textarea controls. This implements the minimal reset approach established in LYR-001 using the reset cascade layer approved in ARC-013.

```css
@layer reset {

    *,
    *::before,
    *::after {
        box-sizing: border-box;
    }

    :where(button, input, select, textarea) {
        font: inherit;
    }

}
```

- Preserve native margins, padding, list markers, focus outlines and form control appearances in the reset. Visual styling belongs in subsequent layers.
- Add further reset declarations only when a demonstrated technical need justifies them.
- The initial source is implemented in `src/reset/reset.css` (commit `6a0da9adc6ba6dca21d18b244269b6dc364be0bc`).
- Scoped generation, stylesheet assembly and browser/accessibility verification remain to be implemented or performed. This source file alone is not the scoped distribution or a complete framework.

### IMP-001 — Foundational design tokens

Status: approved and initial global source implemented, 2026-11-24.

The user approved the consolidated foundational token proposal. Implement it under TOK-001 through TOK-012, DAT-008, DAT-009 and the approved cascade architecture.

- `src/tokens/colors.css`: 13 coordinated natural color roles (background, surface, surface-subtle, text, text-muted, accent, on-accent, border, focus, success, warning, danger and info) with the approved exact light/dark values. Use ordinary, unregistered custom properties containing the two-color form of light-dark(), with color-scheme: light dark at the global root. Resolve colors in consuming declarations; do not register these tokens as typed colors or cache context-dependent derived values on an ancestor.
- `src/tokens/typography.css`: system font stacks; font-size 1rem, line-height 1.6, heading-line-height 1.2 and reading-width 65ch.
- `src/tokens/spacing.css`: space 1rem, with derived relationships calculated where consumed.
- `src/tokens/geometry.css`: radius 0.5rem, border-width 1px and target-size max(44px, 2.75rem). The latter is a target-size starting value, not a guarantee of accessible hit areas.
- `src/tokens/depth.css`: a subtle theme-aware shadow. Initial implementation chooses 0 0.25rem 1rem with light-mode rgb(36 37 34 / 0.12) and dark-mode rgb(0 0 0 / 0.35).
- `src/tokens/motion.css`: motion-duration 180ms, motion-easing cubic-bezier(.2, .7, .3, 1) and motion-distance 0.25rem.
- `src/profiles/theme.css`: minimal implementation of the previously approved light, dark and auto data-theme values in the configuration layer. Unknown values have no matching rule.
- `src/uibms.css`: native development entry point, establishing the five approved layers before importing the reset, six token modules and theme selectors. This is not yet a released distribution.

The initial font stacks, shadow expression and development entry point are implementation choices made within the approved proposal. All token declarations remain in the defaults layer; explicit theme selection remains in configuration. No alternative palette, additional profile, default HTML element styling, individual effect implementation or scoped distribution is claimed complete.

Source implementation commits: colors `64c255c2f3d7432c20f17846e885a7eed06a71ca`, typography `5ca26d6b5331a5396b67c4e05ffca986d5ee6838`, spacing `57600fd6fa44e7b995ab22e7d329fe776e7b7801`, geometry `2eb0b5186a1fd7a134703ac69485ad6b1664eeb4`, depth `7adee620163bb44eee07f8d321296525724970b3`, motion `b0306dbad762f20c06858f409335e87b77a99ff8`, theme `766bbef93b96edb15b0003050d33daa82cf0dfa3`, entry point `34ea9789ea49a5975c4d8c9735b93df7a9c1cca0`.

Verification: retrieved all nine source files (including RST-001 reset) from main and matched local validation inputs to their Git blob hashes. Static CSS parsing, import resolution and declared layer-order checks passed. Recalculated contrast from the committed hex values: the minimum across tested text pairs is 7.13:1 in light and 7.87:1 in dark; the minimum across border/focus colors and the three background/surface colors is 3.85:1 in light and 4.62:1 in dark. These are limited pairwise calculations, not full AAA conformance or interaction-state testing. Attempted headless Chromium navigation was blocked by the execution environment; browser behavior, nested theme rendering, forced colors, actual target sizes, scoped adoption and cross-engine compatibility remain unverified. No CI result is claimed.

### CI-001 — Impact-aware regression validation

**Approved 2026-12-01.** Validation must be proportional to dependency impact, never to the desired speed of a merge. The shared classifier and fixtures live in `.github/scripts/`. Both PR workflows classify the actual checked-out merge commit against its first parent, with rename detection disabled. Unrecognized or indeterminate changes fail closed to the full existing matrix; multiple known impacts are combined. Do not path-filter entire validation workflows and leave a required result absent.

- Reviewed non-runtime Markdown: UTF-8, conflict/patch and newly added ordinary relative-link checks; no dependency installation, package or browser jobs. This is not exhaustive link/anchor validation. Markdown in runtime/packaged source is not exempt.
- WordPress-only sources, tests and integration-specific tooling: full existing WordPress package, adapter and installed suites; no unrelated core browser or website jobs. The package still verifies committed independent distributions.
- Reviewed website sources: existing standalone or full website suites as appropriate. Shared website libraries, core CSS/tokens, engines, bundles, common tools, engineering policy, CI and unknown paths select comprehensive core/site/WordPress validation. Finer component-level skipping is deferred until dependency evidence proves it safe.
- Manual, weekly scheduled (Monday 03:17 UTC), and release runs select the full existing matrix. Require full candidate validation **before** promotion; release events are additional checks. Retain existing Chromium full installed regression/lifecycle and Firefox/WebKit representative installed coverage until explicitly broadened. No assertion removed.
- Both workflows expose an always-run gate: selected jobs must report success, unselected jobs skipped. Missing/failed/cancelled classification or selected jobs block acceptance. Verify both gates, exact PR head and relevant job steps before merging. Protection settings require authorized administration; do not assume new gate names are already enforced by branch protection.
- Reuse the same-run checksummed, commit-identified generated WordPress build across browser jobs; validate ZIP contents and rebuild identity once. Cache dependency downloads and exact Playwright browser versions, not test results or installed databases. Always install native browser dependencies. Cancel superseded PR runs. Preserve source/manifest and package reproducibility, native ownership, GEO-002, CLS-004 and all regression assertions.

### CI-002 — Intelligent risk-based regression validation

**Owner approved 2026-12-01.** Refine CI-001 without removing meaningful assertions, changing required check names, trusting previous-head results or bypassing the full gate for shared/uncertain changes. CI-002 supersedes the earlier requirement to repeat every WordPress suite for each isolated theme leaf. The initial focused allowlist is intentionally narrow and is encoded and tested in the shared classifier.

- Retain CI-001 first-parent changed-path classification, conservative union of impacts, both always-run gates, exact-head verification, explicit skips, package reproduction and independent core distributions. Missing/inconsistent WordPress tier or selected job results fail the WordPress gate.
- **Focused WordPress tier:** only explicitly reviewed alternate native header/footer parts, named non-default native template compositions (including home/archive/search), or isolated feature-test modules. Run the package build and integrity checks, actual adapter tests in Chromium/Firefox/WebKit, installed candidate accessibility and cascade in all three engines (including the existing feature checks), full-width/section and recursive geometry in all three engines, and affected Chromium theme, layout and Site Editor suites. Do not repeat the five unrelated full installed scripts or historical ZIP lifecycle suite for these isolated paths. Scope selection is not evidence that an unselected suite ran.
- **Full WordPress tier:** default/shared templates, new/unreviewed paths, executable PHP/JS, shared CSS/tokens, theme settings, packaging, generic test harnesses and CI changes keep all existing assertions. Manual, scheduled and release events continue to select the full matrix. Require full validation before release promotion and at meaningful integration milestones. Broaden the focused allowlist only with explicit dependency evidence and fixtures; do not make a whole directory implicitly safe or classify new shared behavior as a leaf.
- **Shared execution:** each of the three installed WordPress browser runners executes the unchanged standalone adapter test before installing the disposable WordPress site. Produce engine- and commit-specific evidence only after the actual adapter assertions succeed. The existing per-engine adapter check names are retained as lightweight exact-commit evidence verifiers. They depend on successful installed matrix execution. Both selected gates still require package and browser job results; no cached test result substitutes for execution. The package is generated once per run and the existing reproduction check is retained.
- Pin GitHub validation runners to Ubuntu 24.04 and Playwright to the observed passing 1.65.2 version. Cache browser downloads by OS distribution, architecture, exact Playwright version and browser. Continue to install native dependencies on each actual runner; no unsafe OS cache or dependency bypass. Version upgrades require full validation. A prebuilt dependency image may be introduced separately only after verifying image provenance, matching browser versions, installed WordPress/PHP/MySQL compatibility, and equivalent real browser assertions. No prebuilt image is assumed available by this decision.
- For future feature-specific decomposition, separate test setup from individual feature assertions only where dependency and fixture isolation are demonstrated. Keep the current cross-engine candidate safety floor intact until that work has its own full validation. Do not reduce accessibility, GEO-002, CLS-004, TOK-011, native WordPress ownership or browser coverage to achieve a cost target.
- The CI-002 implementation itself must select the full existing assertion matrix. Keep ongoing PRs subject to their own existing exact-head checks. Compare real runner minutes, setup failures and billing after validation; do not promise numerical financial savings without measured evidence.

### CI-003 — Dependency-selected tests and reusable CI environment

**Owner approved 2026-12-02; implementation qualification required before merge.** Supersedes CI-002's repeated browser dependency installation and monolithic focused candidate execution. CI-001 exact-head gates, conservative unknown/shared fallback, independent core distributions, all existing behavioral assertions, and manual release gates remain mandatory.

- **Reusable environment:** build Ubuntu 24.04/Python 3.12/Playwright 1.65.2 (actual Chromium, Firefox, WebKit and their OS dependencies), Node 22.16.0, PHP 8.3 extensions, checksum-pinned WP-CLI 2.12.0 and verified pristine WordPress 6.9 source once per content-addressed dependency recipe. Private CI dependency image `ghcr.io/uibms/ci-wordpress`; only the reserved owner-controlled CI infrastructure branch `ci/ci-003` and main can run its publishing workflow, never an untrusted pull_request or pull_request_target. New dependency recipes require the trusted branch build and real three-engine smoke before use. Registry tags discover the qualified recipe only during trusted image preparation; commit its verified immutable registry digest in the image lock, validate the lock against the source recipe hash, and check the baked recipe ID in every browser job. Routine classification needs no registry login or tag lookup. Browser jobs run in that container; missing image fails clearly rather than reinstalling all dependencies. Base OS/security patch refreshes are deliberate recipe revisions, not per-run mutable upgrades. Keep private package access limited to repository CI; no public theme release. Image transfer/startup still has a measurable cost.
- **Fresh application state:** build and verify the actual changed candidate and its checksums in the current run. Copy only pristine WordPress source, create an isolated clean MySQL service and native fixtures for every installed browser job. No reused installed database, saved content, old candidate package or cached passing test result. Browser jobs do not install Python, browsers, browser OS packages, Node or PHP. Package/source checks run once; reproducibility rebuilds bytes without repeating all static assertions. Pure PHP configuration proof is a mandatory package check. Native dependency image identity and application build identity are separate.
- **Static/no-runtime:** reviewed Markdown continues the existing no-browser path. Every runtime WordPress change still builds the exact package, verifies standalone adapter, and runs shared actual installed cross-engine accessibility/cascade, full-width/sections and recursive geometry safety floor. Core/site paths retain existing CI-001 selection.
- **Targeted and dependency regression:** `.github/ci/wordpress-validation.json` is the explicit reviewed dependency map. Known isolated feature assertions select that feature; alternate native templates select their actual consumers; section recipes also select dependent page compositions; page recipes select the page proof; administrative transfer/history selects affected appearance/persistence/geometry and lifecycle coverage; administration-only presentation selects the shared builder and relevant controls/catalogues. Use the union across all changed paths; a shared or unknown source still selects full validation. Do not wildcard new paths as reviewed. Ordinary feature tests need not run every other feature. Keep existing focused Chromium theme/layout/Site Editor safety floor; selected additional standalone regressions execute exactly once.
- **Comprehensive:** shared core/token/geometry/appearance/runtime/packager/harness/CI and unreviewed paths remain full; manual, scheduled and release events run every registered feature, all eight existing standalone installed regressions and lifecycle, plus comprehensive core/site as applicable. Require comprehensive integration at milestones and before private candidate/public release promotion; no previous-head evidence. CI-003 itself selects the full matrix and additionally qualifies actual focused invocation. No test assertions deleted. Independent feature selection uses the existing real installed fixture, checks shared page/template/part/Global Styles/Reading state before and after each feature, and records requested/executed/unselected features. The two existing required gate names remain unchanged; recompute selection at the actual integration commit and reject inconsistent/unknown/missing plans, failed/cancelled or unexpected skipped jobs. Do not equate unselected with passed.
- **Benchmark and ongoing discipline:** record dependency provisioning separately from routine image resolution/pull/start and actual test execution; compare elapsed and aggregate runner minutes with CI-002 baseline (WP-15 run 46757142730, 34.3 elapsed/55.9 aggregate minutes, WebKit setup 27.6 minutes; WP-16 failed run 46821754930, 7.9 elapsed/15.6 aggregate, not a completed full-suite comparison). No promised fixed speedup before measured actual runs. Review dependency entries when modules become shared. Keep accessibility, browser coverage, GEO-002, CLS-004, TOK-011, native WordPress ownership and release checks intact.

## Architectural consistency audit — 2026-11-24

Status: reviewed during IMP-001 at the user's request. Findings and implementation guardrails below do not constitute new feature approvals or silently change any approved public behavior. The review covers the established principles and approved architecture through IMP-001.

### Reconciled decisions and historical documentation

- ARC-006 versus ARC-014: automation remains a release requirement for distribution generation and validation, not an immediate requirement to build a dedicated engine. ARC-014 controls timing and complexity.
- ARC-008/009 versus ARC-013: natural unprefixed public names remain the rule; data-uibms is the explicitly approved adoption marker, not an additional design configuration dimension. Unprefixed cascade layer names also remain approved. Host styles that use those same names may merge into or pre-establish layer ordering, so scoped selectors alone do not guarantee cascade isolation. Document this limitation and test it; do not rename the approved layers without a new decision.
- ARC-010 versus LYR-001/RST-001: the current reset and token files are global source modules. Generate scoped variants from that source, including reset rules and token initialization at the intended adoption root. Do not allow global reset leakage or unintentionally reset inherited contextual settings at nested scope markers. Document global definitions and external host style interactions.
- Historical decisions that state particular names or values remain open are snapshots of their original approval date. Subsequent explicit approvals govern those details; earlier illustrative examples do not supersede them.

### Implementation guardrails and unresolved contracts

| Related decisions | Risk or ambiguity | Required treatment |
| --- | --- | --- |
| TOK-001/002/006, DAT-001/002/008/009 | Inherited computed color or derived tokens can retain ancestor values across a nested theme or palette boundary. | Keep the two-color tokens unregistered; resolve colors and derived relationships at the consuming element. Native element styling must re-establish inherited text color at recognized theme and palette boundaries, with matching surface treatment where appropriate. Test nested light/dark/auto and independent palette changes. |
| LYR-003/004/005, DAT-011, TOK-009/012 | Higher layer priority does not beat declarations on a descendant solely by inheritance. Reduced-motion and target-size protections can be undermined by local profiles. | Apply preference adaptations at the actual consuming element or property as required, preserve focus/essential feedback, and verify nested profiles, forced colors and reduced motion. Do not use a blanket root override as proof of accessibility. |
| DAT-001/003/004/005/007/010 | Effect custom properties can leak to descendants. Blank/unknown words must preserve defaults; recognized words replace defaults unless default is present; individual none wins. Contextual data-effects=none and an explicit individual request have potentially ambiguous precedence. | Initialize element-local channels without activating descendant effects. Use positive recognized-value selectors and explicit channel precedence, not attribute presence or word order. Resolve contextual none versus explicit requests in the effects checkpoint; preserve essential feedback and environmental preferences regardless. |
| DAT-006/012 and ARC-006 | Generic entrance/exit/scroll attributes do not create lifecycle events or unsupported browser features by themselves. | Limit initial implementations to meaningful, interoperable native CSS triggers and document prerequisites. Any additional runtime or unsupported capability requires a separate decision; do not promise universal exit behavior or hide content when a feature cannot run. |
| CLS-001/002/003, ARC-003 | grid, flex, stack, cluster, sidebar and split may compete for the same layout properties; center and container may overlap with layout patterns; card and panel need clear differentiation. | Define supported combinations and predictable conflict handling in the class checkpoint; avoid redundant APIs and do not invent an arbitrary cascade precedence as an approved contract. |
| P-004, ARC-004, TOK-005/009/011, HTM-003 | Pairwise contrast is not full WCAG conformance, density can shrink real hit areas, and shadows, opacity, focus rings, text resizing and interaction states can change the tested result. | Validate final rendered states and actual target dimensions with applicable exceptions; keep accessible defaults and preserve developer overrides. Test focus rings against adjacent colors, not only background tokens. |
| P-002, ARC-005/012, DAT-009/010/011/012 | Broad feature coverage and optional distributions could encourage CSS duplication or premature APIs. | Keep the standard experience complete but optional additions modular. Share source definitions; do not require all optional extensions for the default distribution. Defer unneeded tooling and additions. |

References for technical verification: https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Values/color_value/light-dark ; https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Cascade/Introduction ; https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Cascade/Inheritance ; https://www.w3.org/TR/WCAG22/ ; https://www.w3.org/WAI/WCAG22/Understanding/target-size-enhanced.html .

Conclusion: no fundamental redesign is required. Several contracts still need implementation-level resolution and verification. Consolidate them within the relevant implementation checkpoints rather than reopening the established architectural decisions.

### Implementation checkpoint review requirement

Status: agreed, 2026-11-24.

Every subsequent implementation checkpoint must include a consistency review against the current approved architecture and prior implementations. Identify conflicting responsibilities, precedence and inheritance problems, accessibility regressions, compatibility limitations and unnecessary duplication where relevant. Resolve matters already governed by approved contracts directly; identify unresolved contract changes for explicit approval within the relevant checkpoint. Record material findings, implementation decisions and actual verification results, distinguishing static checks from rendered browser evidence. Continue with consolidated implementation proposals instead of reopening individual architectural decisions unnecessarily.

### GEO-001 — Coordinated, squircle-inspired geometry

Status: approved, 2026-11-24. Refines TOK-010, DAT-011 and IMP-001; applies to the forthcoming IMP-002 native element styling and IMP-003 reusable classes.

Develop a distinctive, organic UIBMS corner geometry without copying Apple's visual identity. Use interoperable native border-radius as the initial foundation. Derive element-specific radii from the existing --radius token at the point of consumption rather than introducing redundant fixed scales.

| Element or surface | Radius relationship |
| --- | --- |
| Buttons and applicable form controls | var(--radius) |
| Cards and panels | calc(var(--radius) * 2) |
| Dialogs | calc(var(--radius) * 3) |
| Intentionally circular controls | 50%, with suitable equal dimensions |

- Preserve the approved initial --radius value of 0.5rem and the other IMP-001 geometry tokens. The relationships apply to suitable element designs, not indiscriminately to every native control.
- Retain all five approved data-shape profile names: default, sharp, soft, rounded and organic. The default profile expresses UIBMS's own coordinated geometry; the organic profile is intended to explore smoother, continuous, squircle-inspired corners. Exact alternative profile values remain for the configuration checkpoint. Do not treat organic as a newly selected default profile.
- Prefer native CSS corner-shape capabilities, including squircle or superellipse geometry, when they satisfy the approved cross-engine interoperability baseline. Until verified, use border-radius; any earlier optional progressive enhancement must be separately evaluated and approved. Do not claim that ordinary rounded corners reproduce true continuous corners.
- Do not use SVG masking, clipping workarounds, JavaScript or additional dependencies merely to imitate squircle geometry.
- Keep geometry independently configurable, with low specificity and native developer overrides. Preserve native semantics, focus indicators, visible boundaries, readable content, actual accessible hit areas and responsive reflow.

Consistency review: this refinement preserves P-001 interoperability, P-002 minimalism, P-003 meaningful tokenization, P-004 accessibility, ARC-003 responsibility separation, TOK-002 context-local token resolution, TOK-010 geometry and DAT-011 profile independence. It does not change the existing token values, introduce an additional profile, or authorize unsupported CSS as part of the required baseline. Actual rounded and continuous-corner rendering must be verified in the relevant browser tests. IMP-002 is still a proposed implementation checkpoint; no element styling or profile files are created by this approval.

### Future exploration — Material and optical design language (IMP-005)

Status: direction agreed for later exploration, 2026-11-24. Deferred until the visual effects and animations checkpoint. Not an implementation approval.

Explore a distinctive UIBMS material and optical design language integrating corner geometry, light, surface depth, reflections, translucency and motion. Glass should be understood as a material appearance, not merely a blurred backdrop. Investigate solid, frosted, optical-inspired glass, liquid, metallic and matte appearances as candidate concepts, not an approved profile catalog.

- Start with lightweight interoperable native CSS techniques, such as backdrop filtering, translucency, gradients, edge illumination and shadows, subject to the established accessibility, performance and geometry requirements.
- Distinguish visual approximations from optical simulation. Evaluate refraction, dispersion, curved meniscus geometry, Fresnel reflections and caustics as possible advanced techniques; do not assume CSS blur provides physical refraction.
- Consider higher-fidelity optical rendering only as an optional extension if its technical feasibility, rendering cost, browser compatibility and actual backdrop access are established. Do not introduce mandatory JavaScript, SVG displacement, WebGL or WebGPU dependencies.
- Evaluate how materials relate to the existing palette, geometry and effects dimensions. Consider the existing individual effects interface before proposing a dedicated contextual material attribute; neither a new attribute nor specific values have been approved.
- Preserve readable contrast over changing backdrops, visible focus, reduced-motion and forced-color adaptations, native semantics, and usable fallback surfaces. Respect GEO-001 and the approved cross-browser baseline.

This direction is recorded for future design work and does not change IMP-001, GEO-001 or the proposed IMP-002 implementation. No production files, material tokens, public API additions, rendering technology, numerical optical parameters or default material behavior are authorized by this note.

### Future exploration — Signature scrolling experience (IMP-005)

Status: direction agreed for later exploration, 2026-11-24. Deferred until the visual effects and animations checkpoint. Not an implementation approval.

Develop a recognizable UIBMS scrolling experience coordinated with its geometry, material, optical and motion design language. Investigate natural momentum and responsiveness, smooth navigation, theme-aware scrollbars, context-appropriate snapping, sticky transitions, subtle depth and parallax, and material and lighting responses to scroll progress.

- Preserve native wheel, trackpad, touch, keyboard and assistive-technology scrolling by default, including platform-specific momentum, overscroll, nested scroll containers, focus navigation and access to all content. Avoid scroll hijacking and mandatory custom inertia.
- Distinguish scroll navigation, actual input-driven scrolling physics, scroll-driven visual animation and scroll-container layout. Native CSS scroll-behavior provides browser-defined smooth navigation or programmatic scrolling, not custom physics for direct user scrolling.
- Investigate native CSS scrollbar styling, scroll snapping, sticky positioning, scroll offsets, and scroll/view timelines where they meet P-001 interoperability requirements. Preserve ordinary scrolling and visible content when enhancements are unavailable. Avoid forcing snap points, sticky behavior, scroll locking, or decorative effects on ordinary documents.
- Evaluate meaningful use of the already approved data-scroll individual effect interface (DAT-006 and DAT-012). Do not conflate individual scroll-driven effects with the scrolling mechanics of an entire container. A new contextual scrolling attribute, specific values, classes or additional runtime would require separate justification and approval.
- If custom momentum or physically modeled scrolling is desirable, investigate it as an optional extension with an explicit opt-in and independently usable native CSS foundation. Evaluate interaction latency, performance, accessibility, nested scrolling and native input behavior before selecting any implementation. No mandatory JavaScript, custom scroll engine or external library is approved.
- Respect reduced-motion preferences, visible scroll affordances, keyboard navigation, focus visibility, content reflow and applicable AAA accessibility requirements. Ensure that any effects and material response remain consistent with GEO-001, the deferred material and optical design exploration, and the approved effect-channel architecture.

No scrolling physics, specific effect catalog, public API additions, defaults, dependencies or source changes are approved by this note. IMP-002 remains the next implementation checkpoint.

### IMP-002 — Native HTML styling foundation

Status: approved and initial global source implemented, 2026-11-24.

Implement the consolidated native HTML proposal under HTM-001 through HTM-003, IMP-001, GEO-001 and the approved architecture.

- Add twelve source modules under `src/elements/`: document.css, typography.css, links.css, buttons.css, forms.css, lists.css, tables.css, disclosure.css, overlays.css, indicators.css, technical.css and media.css. All contribute to the defaults layer. Add `src/preferences/native-elements.css` for targeted forced-color adaptations in the preferences layer. Integrate all modules into the native development entry point `src/uibms.css`.
- Preserve RST-001, existing foundational tokens, the natural palette, native classless adoption and the five approved layers. Re-establish foreground and background at recognized light/dark/auto theme boundaries; unknown theme values inherit. Resolve two-color tokens at consumption. Apply logical dimensions, relative spacing, intrinsic sizing and low-specificity selectors.
- Use the approved GEO-001 radii: existing --radius for buttons and applicable form controls; three times that radius for overlays. No unsupported continuous-corner property, clipping workaround or additional geometry tokens.
- Preserve browser controls and semantics, including native validation, selection, date/time pickers, details, popovers and dialogs. Style native interaction states and accessible focus without imposing semantic structural layouts. Use a dashed border plus color for recognized invalid states; no blanket premature :invalid styling. ARIA state styling does not supply application behavior. Native list markers remain visible.
- Use native accent-color where appropriate, target-size for applicable controls, and a direct wrapping-label pattern for compact checkbox/radio indicators with a larger associated label target. Do not claim all actual hit areas or browser-internal affordances are independently verified. Inline links, complex tables and scrollable code retain their native behavior; wide data tables may require an explicitly accessible scroll container in the application.
- Add `examples/native-html.html`, a development showcase with no framework classes. Local example-only layout CSS arranges the demonstration; example-only JavaScript handles the theme selector, opening the native modal and demo submission without sending data. The framework itself has no JavaScript runtime. The example media controls have no loaded media. The deliberate invalid example is outside the submitting form.

Implementation choices: initial heading sizes and weights, spacing relationships, focus outline of 2px with a 3px offset, contrast-preserving hover/active states, compact wrapped checkbox/radio indicators, 45% black modal backdrop, and responsive overlay bounds up to 36rem. These are concrete starting styles within the approved implementation, not new mandatory public conventions. Optional signature animations, materials, scrolling, actual squircle geometry, classes and alternative profiles remain for their approved checkpoints. No new public attributes or runtime dependencies are introduced.

Main integration commit: `bfd50b6e62a9c7e327cf7760e834c5bdda234b3f`. Showcase commit: `8986172e2b94a699619b10e88e86d8576d4c8fbf`; form-validation showcase correction: `7588987cd025d5b735c7835ed3aab3ebe70b1ad3`.

#### IMP-002 consistency review

- ARC-003/CLS-003: native styling requires no classes, mandatory wrappers or new data attributes; application-specific layout remains for IMP-003.
- ARC-004/LYR-002/LYR-005: native defaults stay low specificity; targeted forced-color adaptation has the approved higher normal layer priority. A normal unlayered button radius override was tested successfully.
- TOK-002/TOK-006/DAT-008: recognized nested theme boundaries re-establish computed text/background, while inherited unregistered light-dark() tokens resolve for consuming declarations. Tested nested light/dark, unknown inheritance and automatic system scheme changes. Independent alternative palettes remain unimplemented.
- P-004/TOK-009/HTM-003: preserve native control behavior, 44px starting targets and visible focus. Tested actual bounding rectangles for representative controls and wrapping labels; internal picker/slider targets, all semantic exceptions, zoom, assistive technology, and actual rendered contrast across every state require further verification.
- GEO-001: use the approved radius relationships without introducing unverified squircle rendering. Tested 8px button radius and 24px dialog radius with a default 16px root font.
- P-015/DAT-005/TOK-012: present immediate native feedback without introducing optional animation or default-effect precedence prematurely. The material and scrolling exploration remains deferred to IMP-005. Reduced-motion preference verification will accompany motion implementation; no framework animations or transitions are introduced here.
- ARC-010/ARC-012/ARC-014: global development source is integrated, not a released or scoped distribution. Scoped generation, leakage and extension packaging remain open.

#### IMP-002 verification

Retrieved all 21 imported CSS modules and the entry point from main, verified all imports resolved without duplicate paths, and matched the locally assembled whitespace-normalized test CSS to three FNV-1a checksums computed from retrieved source (foundation 5c4eeef5, elements-a 5e7d4eb1, elements-b 6e700e20). The browser fixture uses the assembled stylesheet and representative native markup, not a byte-identical copy of the GitHub showcase. Static parsing found 86 qualified style rules and 236 declarations with no syntax-tree errors; Chromium CSSOM also contained 86 style rules. Chromium 144.0.7559.96 passed 46 of 46 targeted checks: nested theme colors and button accents; auto scheme changes; neutral untouched required field, invalid border and submitted valid form; native disabled/read-only/hidden behavior; 14 representative target bounding rectangles; button/dialog geometry; native modal/popover and Escape; disclosure and checkbox label activation; focus and forced-color behavior; unlayered override; no page horizontal overflow at 320, 375, 768 and 1200 CSS pixels. This supersedes the earlier environment limitation for Chromium testing only.

Separately retrieved the actual showcase HTML and checked its entry-point reference, unique element IDs, referenced label/ARIA/popover targets, invalid example outside submission form and example-only submission prevention. It was not run end-to-end in this browser session. A light-mode screenshot of the representative fixture was visually inspected; dark screenshot visual inspection was unavailable after a tool communication error, although computed dark colors and auto behavior passed. Safari/WebKit, Firefox/Gecko, device-specific input rendering, real media playback, broader reflow and zoom cases, scoped adoption, full accessibility and performance verification remain pending. No automated CI or full WCAG AAA certification is claimed.

### IMP-003 — Reusable layout and styling classes

Status: approved and initial global source implemented, 2026-11-24.

Implement the exact 13-class catalog approved in CLS-003 using native CSS in the features layer. Keep the existing reset, tokens, native element styles, configuration attributes and layer order unchanged.

| Class | Initial implementation and usage contract |
| --- | --- |
| grid | Intrinsic Grid tracks using repeat(auto-fit, minmax(min(100%, 16rem), 1fr)) and --space gaps. |
| flex | Wrapping Flexbox arrangement; direct children grow and shrink from their natural basis. |
| stack | Vertical Flexbox arrangement; --space gap governs the direct children's block rhythm by resetting their block margins. |
| cluster | Wrapping horizontal arrangement with naturally sized, non-growing direct children, centered cross-axis alignment and contextual gaps. |
| sidebar | Two direct content regions in source order. First region starts at 14rem; second receives most remaining space with a 50% starting basis. Regions wrap intrinsically when available width is insufficient. |
| split | Two coordinated equal-basis regions starting at 18rem, wrapping intrinsically. |
| center | Centers content and items using native place-content/place-items. Uses Grid on its own; complements an existing primary layout without replacing its display mode. Native item sizing and margins still apply. |
| container | Fluid inline width, centered with logical margins, a 72rem initial maximum and --space horizontal padding. |
| card | Self-contained surface with --color-surface, --shadow, contextual text/border/padding and twice --radius. |
| panel | Structured surface using --color-panel (Natural shares the card surface), with shared text/border/padding and twice --radius, without adding a shadow. |
| lead | Introductory typography at 1.125em, existing line-height and reading-width tokens; inherits foreground color. |
| truncate | Single-line ellipsis for constrained block or appropriate layout items. Retains full DOM text and restores ordinary wrapping when focus is within the element. Important text must remain available through an accessible alternative such as a disclosure, including on touch devices. |
| visually-hidden | One-pixel clipped content that remains available to assistive technology; the hiding rules stop applying while focus is within the element, supporting focusable skip links and wrappers. Never use this to hide information from assistive technology or to replace the native hidden attribute. |

Composition choices: grid, flex, stack, cluster, sidebar and split are alternative primary layout patterns. A same-element conflict between two or more of them leaves their primary layout declarations unapplied rather than selecting an arbitrary winner. Use nesting or ordinary CSS for more complex arrangements. center and container can complement any one primary pattern. card and panel are alternative surface treatments; specifying both leaves their surface rules unapplied. Other orthogonal classes can still apply. Use layout patterns on content-grouping elements; preserve native semantics and special rendering for controls, table internals and disclosure elements. Layout display rules explicitly avoid hidden elements and closed native dialogs/popovers; ordinary author CSS remains free to override framework declarations. Do not use layout classes as a mechanism to open hidden content.

Files: `src/layouts/patterns.css`, `src/styles/surfaces.css`, `src/styles/text.css`, `src/styles/accessibility.css`, all imported by `src/uibms.css`. Add `examples/classes.html`, a showcase covering the 13 classes, nested light/dark surfaces and accessible text. Its small local style block arranges sample spacing and constraints; its only script switches the demonstrated theme. The CSS runtime remains dependency-free. No new public class, attribute, token, layer or optional extension is introduced. The numerical layout starting sizes and conflict handling above are implementation choices within the approved catalog, not restrictions on application CSS.

Integration commit: `9096a89b2aa4d6c67a79d92294a991ad2ada7492`. Showcase commit: `4d00394dbfb5e3590c03e6de372a64ceab9e0399`. Source commits: `fd026ca7a448b336da53bc939546c2c02edc392f`, `62d5cb373d4d2f3e44db33bfed9bbc3b8e6ab2b3`, `c08cebe8edd3602509eabaa2fa51f7582a2d7819`, `0f697bf766a508d4e5d0de18976bbbcc1ed993ec`.

#### IMP-003 consistency review

- CLS-001/002/003 and ARC-003: implement the approved catalog only, separate layout and styling from configuration and effects, and avoid imposing wrappers or changing classless defaults. Resolve previously open class composition through explicit alternative-pattern guards and orthogonal helpers. No fixed column grid or breakpoint class catalog.
- ARC-004/LYR-004: all new rules use the existing features layer and low-specificity selectors. Native CSS nesting groups the shared visibility guard. Unlayered display and radius overrides pass the targeted tests. No important declarations or new layer.
- TOK-001/002/006/009/011 and GEO-001: consume existing color, spacing, typography, radius and shadow tokens in their local contexts. Both surfaces use twice the approved radius; nested themes and card/panel distinction tested. No new token or continuous-corner implementation. The clip-path in visually-hidden is solely an accessibility technique, not a visual corner-shape workaround.
- P-004/HTM-002/003: source order is preserved, actual control target size is not reset by layout children, native hidden/closed states remain hidden, focusable hidden content reappears, and truncated text remains in the DOM with an explicit visible disclosure example. These safeguards are not complete assistive-technology or WCAG AAA verification.
- P-002/ARC-014: four small source modules (3,659 bytes unminified in total), no extra build or runtime dependency. The global development source now imports 25 unique modules. Scoped generation and cross-engine interoperability remain to be verified.
- IMP-002 and deferred IMP-005: reran the 46 native HTML checks successfully with all new source modules included. No optional effects, glass materials, custom scrolling or additional profiles are introduced.

#### IMP-003 verification

All four new CSS blobs and the showcase HTML were retrieved from main and matched exactly to local tested Git blob hashes. The preceding 21 CSS modules were retrieved again; their three normalized FNV-1a checksums remain 5c4eeef5, 5e7d4eb1 and 6e700e20. The entry point contains all 25 unique, resolved imports in the intended cascade architecture. The initial test stylesheet assembled the prior modules and then the new features (the explicit layer order fixes cascade priority independently of that assembly sequence); the native regression run used the integrated import order with preferences last. No external dependencies were fetched.

Static syntax parsing found 108 qualified rules and 298 declarations without syntax-tree errors; Chromium CSSOM contained 108 style rules. Chromium 144.0.7559.96 passed 59 of 59 class/showcase checks using the exact committed showcase markup with the verified stylesheet embedded and a transient conflict/visibility fixture. Tested intrinsic grid/sidebar/split wrapping, flex vs cluster growth, stack rhythm, center/container, surface geometry and nested colors, automatic theme switching, focus restoration, accessible icon-button name, sampled target size, forced-color borders, ordinary overrides, hidden/closed dialog/popover behavior, reflow at 320/375/600/768/1280 CSS pixels and narrow RTL reflow. The earlier 46 native element regression checks also passed with the integrated CSS. Desktop light/dark and mobile screenshots of the showcase's initial viewport were inspected. Local browser tests are not a committed CI harness, nor a substitute for comprehensive Safari/WebKit, Firefox/Gecko, assistive-technology, accessibility, zoom, scoped and production distribution testing. The first three checkpoints' global source is implemented; next is IMP-004 configuration profiles.

### IMP-004 — Independent configuration profiles

Status: initial global source implemented, 2026-11-24. The user's instruction to proceed was interpreted as authorization to implement the consolidated IMP-004 proposal.

The existing theme API remains unchanged. The initial palette and profile values are implemented using the approved contextual attributes:

| Attribute | Implemented values |
| --- | --- |
| data-theme | auto, light, dark |
| data-palette | natural, ocean, gold, forest, bordeaux, slate, royal, terracotta; default restores natural |
| data-density | default (1rem), compact (0.75rem), spacious (1.5rem), auto (1rem; 1.5rem for primary coarse pointers) |
| data-shape | default (0.5rem), sharp (0), soft (0.25rem), rounded (0.75rem), organic (1rem rounded fallback) |
| data-typography | default, editorial, technical, expressive |

- Include the natural palette restoration in the global development entry point; seven alternative palettes are separate native CSS modules in src/palettes/ and are not imported by src/uibms.css. Load an alternative module after the development entry point to use its palette. Unknown or unloaded palette names establish no new context. All eight definitions provide a complete set of 13 existing color roles so explicit local palettes replace inherited palette colors coherently. Shared semantic role literals and the natural restoration values are repeated intentionally in these small self-contained modules; a future release automation step may remove source maintenance duplication without changing the public behavior. The original natural root token values remain unchanged.
- Include density, shape and typography modules in src/profiles/. Keep default restores and unknown-value inheritance independent in each dimension. Density changes spacing only, not the interaction target-size token. Auto density uses the primary pointer capability, not operating system detection. Shape preserves GEO-001 radius relationships; organic is a rounded fallback, not a claim of true continuous corners.
- Typography uses system fonts, an editorial Georgia/Times New Roman serif stack (1.125rem base, line height 1.75), technical system monospace (1rem base, line height 1.55, reading width 72ch), and expressive system typography (1rem base, line height 1.6, heading line height 1.15, heading weight 750 and heading scale 1.125). Default restores the established values. Editorial heading weight is 600 and heading line height 1.25. Technical and default heading weight is 650, heading scale 1. Two justified optional heading override tokens, --heading-weight and --heading-scale, are consumed by native headings with the previous defaults as fallbacks. Keep rem geometry independent by not setting the root font size from a profile. Reading width is consumed where already appropriate, not imposed on every paragraph.
- Add the justified defaults.contexts sublayer beneath un-nested defaults declarations, with its order declared before imports. Move recognized theme boundary foreground/background rules there. Palette and typography context styles participate in that sublayer; their token declarations remain in configuration. Native control and feature surface rules therefore keep priority even if an extension is loaded later. Remove redundant button font inheritance from defaults (RST-001 already handles it), retaining inheritance for the file-selector pseudo-element. This allows directly configured buttons to receive profile typography while maintaining native styling.
- Add examples/profiles.html, with independent local selectors for the five configuration dimensions, explicit light and dark palette examples and a nested dark Ocean card. Only demonstration controls use script; the framework remains native CSS without a runtime.

Integration commit: fea8f59c96775a872af36eb11e61c18dfc66a9d7. Showcase commit: 7a94f6c3c6bbc00d0d54277ab57c5a496828307a. Alternative effect profiles remain deferred to IMP-005; production/scoped distributions and final packaging remain deferred to IMP-006.

#### IMP-004 consistency review and verification

- ARC-003, DAT-001/002/007/008/009/011: configuration uses the approved independent attributes, recognized-value rules and native inheritance. The natural name and reserved default value restore the natural palette. No new class or attribute was introduced. Palette extension files are independently loadable, while density, geometry and typography are included in the current development entry point; final optional profile distribution boundaries remain subject to release packaging.
- LYR-002/003/004/005 and ARC-004: the five primary layers remain unchanged. The defaults.contexts sublayer resolves a demonstrated local precedence problem; native and feature declarations override contextual surface appearance where appropriate. No important declarations, mandatory wrappers or new runtime dependency.
- TOK-001/002/006/008/009/010, GEO-001: preserve natural values and independent scheme resolution; two heading overrides are narrowly justified for profile hierarchy. Maintain relative sizes and existing geometry and target-size relationships. Profile values are implementation decisions within the approved proposal, not mandatory developer conventions.
- P-004 and HTM-003: calculated 352 text contrast pairs (minimum tested ratio 7.13:1) and 96 border/focus-to-background pairs (minimum 3.85:1) across the eight proposed palettes and both schemes; these are selected token combinations, not exhaustive rendered state or WCAG AAA verification. Retain native focus, semantics and minimum control targets. Check actual interaction states comprehensively at the final checkpoint.
- P-001/002, ARC-005/010/012/014: natural stays default; the seven optional palettes do not load automatically. True corner-shape geometry, glass/material rendering, scrolling and optional animations are not introduced here.

Verified the eleven new profile/palette modules and showcase against their locally tested Git blob hashes. Retrieved the three updated element files and entry point; the latter contains 29 unique imports, only the natural palette among the eight palette modules. Static parsing of the locally assembled full stylesheet found 139 qualified rules and 459 declarations, with no syntax-tree errors. Chromium 144.0.7559.96 passed 88/88 configuration checks including all 16 palette/scheme card surfaces, button backgrounds and foregrounds, unknown and explicit restoration states, independent nested schemes, direct attributes on buttons/inputs/cards, all density and shape values, typography and root rem independence, 320/375/768/1280px reflow, unloaded palettes and emulated coarse-pointer density. The existing 46 native HTML and 59 class regression checks also passed against the updated assembled default source (193 targeted checks total). Inspected desktop light, desktop dark and mobile showcase screenshots. Local browser fixtures embed the assembled source; they do not constitute a test of the published dist files or a committed CI suite. Cross-engine, assistive-technology, actual mobile device, exhaustive contrast/state verification, scoped adoption and release testing remain pending.

### IMP-005 — Signature visual experience

Status: approved and initial global source implemented, 2026-11-24. Implements the consolidated proposal approved by the user, within the existing DAT-001 through DAT-012, TOK-011/TOK-012, GEO-001 and cascade architecture.

| Public attribute | Initial implemented values and responsibilities |
| --- | --- |
| data-effects | default (180ms), minimal (100ms), fluid (280ms), dynamic (220ms), none (disable optional profile defaults). The default time uses the existing --motion-duration token. |
| data-effect | glass (illuminated, high-opacity surface), frosted (diffused backdrop), metallic (directional inset highlights), matte (flat subtle surface). Existing solid surfaces require no effect. |
| data-hover | lift (upward translation), glow (decorative halo). Fine-pointer hover only. |
| data-active | press (small downward translation). |
| data-focus | glow (decorative halo, in addition to essential focus-visible outline). |
| data-entrance | fade (decorative edge-light opacity), rise (small vertical movement), on native dialog and popover opening. |
| data-exit | fade (decorative edge-light opacity), rise (small vertical movement), on native dialog and popover closing when discrete display/overlay transitions are supported. |
| data-scroll | reveal and parallax (small view-timeline movement), progress (decorative document-scroll progress line); feature-detected native scroll timelines on eligible content containers. |

- Default motion is subtle: native button-like controls receive a 1px lift and 1px downward press at a 16px root font; alternative profile measurements and easing use the approved motion foundation. Press translates rather than scales to avoid reducing actual interaction targets. Foreground/background state changes are immediate, avoiding low-contrast interpolation between inverse colors.
- Core contextual default/none are in src/profiles/effects.css. Independently loadable src/profiles/effects-minimal.css, effects-fluid.css and effects-dynamic.css provide the three optional profiles. They are not imported by the standard development entry point. Explicit default restores native signature behavior through CSS fallback values; unknown or unloaded profiles inherit. Contextual none disables default motion and smooth navigation but permits explicitly requested individual effects, including an explicit effect inside a none context.
- Use recognized space-separated values, independently of ordering; individual none wins in that attribute. Unknown words do not suppress a valid request; with no recognized request the default remains. Explicit hover lift or glow replaces the optional hover default unless default is present; explicit lift takes precedence over the default lift. Explicit active press has precedence over the explicit hover translation while active. Explicit feature-layer requests take priority over optional native defaults. Glow composes with the shared local depth channel without replacing the essential outline or native pressed-state inset. Mutually incompatible material requests leave the underlying surface intact. For two competing scroll movement requests, reveal takes precedence over parallax; progress may coexist with either.
- Materials are initially supported on content containers (div, section, article, aside, header, footer, main, nav, figure, dialog) rather than arbitrary native controls. They reuse existing theme/palette foreground, surface, border, geometry and shadow tokens. Glass uses 98% surface tint with a 12px backdrop blur and edge illumination; frosted uses 99% tint and an 18px blur. Use opaque fallbacks when backdrop filtering is unavailable. Metallic uses inset highlights and matte the subtle opaque surface without depth. These are optical-inspired appearances, not physical refraction. No new material attribute, graphics renderer or actual liquid simulation is introduced.
- Fade deliberately animates decorative edge light, not text or overall content opacity. Reserve the overlay before pseudo-element for this decoration when requested. Native opening/closing semantics are preserved; the exit enhancement is guarded by support for overlay and discrete transitions. Unsupported engines retain immediate native dismissal. Ordinary application-defined DOM lifecycle events and generic exit animations are not implemented; no runtime is introduced.
- Default root navigation uses smooth scrolling and theme-aware scrollbar colors, without intercepting wheel, touch, trackpad, keyboard or assistive-technology input. The selected profile can configure a scroll container directly. Scroll effects use guarded view/document scroll timelines, never hide content, and suppress reveal/parallax when focus is within the animated element. Progress is decorative rather than an accessible substitute for a real progress indicator. Proximity snapping is demonstrated with explicit example-only native CSS; not imposed globally and no new snapping API is introduced.
- Preferences-layer overrides suppress framework motion and smooth navigation under reduced motion and provide opaque material fallbacks, restrained lighting and native forced-color scrollbar behavior. These apply on actual effect recipients instead of relying only on inherited root settings. Developer customization remains native and low specificity.
- Add src/effects/channels.css, materials.css, interactions.css, lifecycle.css and scroll.css plus src/preferences/effects.css and four profile files. The existing five primary layers and defaults.contexts sublayer are unchanged. Seven of the new modules are imported by src/uibms.css, now containing 36 unique imports. The three alternative motion profiles remain optional. Example-only controls in examples/effects.html select profiles, palettes and schemes and open a native dialog. No framework JavaScript, new classes or new attributes.
- Implementation choices made under the approved proposal: precise lift/press measurements, high-opacity tints, glow/shadow and edge-light composition, decoration-only fade, scroll movement precedence and native overlay scope. The default solid appearance is the existing native surface, not an additional effect identifier. Liquid, real optical refraction, chromatic dispersion, dynamic caustics, true squircle geometry, custom input-driven scrolling physics and velocity-sensitive material response remain separate research/compatibility items, not implemented or claimed complete. No mandatory runtime or new rendering dependency is authorized.

Integration commit: e00e41dd3cf27ec04262fa38813969e5b059a326. Showcase commit: 9952d2e7db7a217e621a105e1ef2f1328e200362.

#### IMP-005 consistency review and verification

- DAT-001/002/003/004/005/007/010/012 and ARC-003: preserve the approved independent context/individual-effect distinction, including local effect channels, recognized-value selection, default extension and none precedence. Use ordinary native translation, transform, shadow, decorative opacity and scroll timeline properties. Preserve unrelated contexts and native layout/semantics. Avoid typed global custom property registration and unnecessary combination-specific implementations. Document the precise same-channel priorities above.
- TOK-002/005/006/010/011/012 and GEO-001: resolve inherited design values where consumed. Reuse existing palette, radius, shadow and motion tokens; retain the organic rounded fallback. Contextual effect parameters are separate from palette, density and geometry.
- P-004, HTM-002/003 and LYR-005: preserve focus, state feedback, target dimensions and native interactions. Do not fade readable content or interpolate inverse button colors. Calculated 448 text contrast pairs for glass and frosted tint over black and white backdrop extremes, seven foreground roles, eight palettes and both schemes; lowest modeled ratio 7.78:1. This is a limited sRGB compositing calculation, not proof of arbitrary rendered backdrop contrast, optical highlight contrast, accessible behavior or WCAG AAA conformance. Test final rendered states in release verification.
- P-001/002, ARC-005/006/010/012/014: native CSS with capability guards and optional profile extensions. Default source remains independent of external runtime. All previous framework source modules remain unchanged; scoped transformation, global animation identifier treatment, extension packaging, minification and production distributions remain for IMP-006.

Verified all ten new CSS source files and the showcase against their locally tested Git blob hashes after retrieval from main; verified entry-point imports and layer declaration. Static syntax-tree parsing of the new CSS found no errors. Chromium 144.0.7559.96 passed 55 initial checks and nine additional checks (64/64 total) using a representative embedded IMP-004 assembled baseline plus the exact tested new CSS and showcase markup. Checks covered all five loaded profiles, explicit effects in none, default restoration, unknown and unloaded profiles, none precedence, material conflicts, non-leaking material shadow/filter, composed lift/glow/press, press target height, focus outline, light/dark glass, native dialog/popover open/dismissal, actual edge-light entrance and exit duration, exit pointer-inert behavior, actual page-scroll progress changes, focus suppression of reveal, reduced motion, forced colors, enhanced contrast, and reflow at 320/375/768/1280px. Inspected desktop light/dark and mobile initial-viewport screenshots. The test preview embeds full palette/profile source for local evaluation; the committed showcase loads the default entry and the selected optional palette/profile modules separately. The prior 193-test suite was not rerun in its entirety in this checkpoint. Browser verification is local, not committed CI. Firefox/Gecko, Safari/WebKit, unsupported-feature environments, comprehensive accessibility, device behavior, scoped packaging, performance and all previous regression suites still require release verification. No physical optics simulation or full AAA certification is claimed.

Technical references: https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/animation-timeline ; https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/overlay ; https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@starting-style ; https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/corner-shape .

Next checkpoint: IMP-006 — production distributions and quality verification.

### IMP-006 — Production distribution candidates and release verification

Status: initial packaging and Chromium release-candidate verification implemented, 2026-11-24. Public release, licensing selection, comprehensive accessibility and cross-engine verification remain pending. The user's instruction to proceed authorized the approved packaging and verification work, not a public release or license selection.

#### Distribution implementation

- Generate all eight filenames approved in ARC-012 from the same native source, with matching global/scoped and readable/minified variants for seven optional palettes and three optional motion profiles (40 extension stylesheets). The standard distribution excludes these ten optional modules. All generated CSS is self-contained, without imports, a consumer build, or a JavaScript runtime.
- Add tools/build.cjs using PostCSS 8.5.6 and postcss-selector-parser 6.1.2 for native syntax-aware assembly, scope generation and conservative formatting compaction. No transpilation or value optimization is performed. Only two direct development-time dependencies are declared in tools/package.json. Dependency installation/lockfile generation could not be completed against the offline npm registry; locally installed pinned parser versions were used. A clean dependency install and lockfile remain release verification items.
- Use native @scope for the scoped variants. Outermost data-uibms markers initialize the framework; nested markers inherit. Replace document-root/body selectors with scope-root equivalents. Include the root itself explicitly in scoped selectors so its configuration, reset and layout rules apply, while leaving the host document untouched. Keep the five approved cascade layers, including their existing names. Host cascade-layer collisions, inherited styles and unlayered developer CSS are still possible; selector scoping is not complete isolation. Scoped keyframes use separate uibms-scoped-* internal names but remain document-wide. Unsupported @scope engines receive no scoped selector styling; never silently fall back to global CSS. Scoped progress explicitly tracks document scrolling, without hijacking the host.
- Resolve the IMP-005 issue in which explicit hover lift could override independent default pressed feedback across layers. Retain profile press while active unless individual active behavior disables/replaces it; explicit press still takes precedence. Test both full and standard variants.
- Include docs/DISTRIBUTIONS.md, examples/scoped.html, tests/release.py, dist/manifest.json (size, gzip and SHA-256 inventory), and the generated files. Packaging commit 98881f051fc5f26078b543ff953618fed5fd5a00. The 56 changed/new files were transferred after exact Git-blob hash checks; all eight main CSS blobs were fetched again from the committed tree and verified. The prior source snapshot was checked against the corresponding repository modules using whitespace-normalized FNV-1a comparisons. The packager was rerun on this verified local snapshot, reproducing all generated file hashes. Static parser and manifest integrity checks passed for all 48 stylesheets.

| Main distribution | Bytes | Gzip bytes |
| --- | ---: | ---: |
| uibms.css | 35003 | 5238 |
| uibms.min.css | 26604 | 4901 |
| uibms.full.css | 42518 | 5932 |
| uibms.full.min.css | 32651 | 5409 |
| uibms.scoped.css | 44921 | 5410 |
| uibms.scoped.min.css | 32754 | 5023 |
| uibms.scoped.full.css | 54696 | 6147 |
| uibms.scoped.full.min.css | 40246 | 5545 |

#### Verification and release gates

- Chromium 144.0.7559.96 passed 556/556 checks in the new distribution-level suite: all eight principal bundles, all forty extension variants, native control and interaction regressions, nested and explicit default configurations, loaded/unloaded palettes and profiles, layout and surface conflicts, focus-restored truncation and visually hidden content, native validation/disclosure/dialog/popover, explicit and default effect precedence, reduced motion, forced-color material fallback, guarded scroll animations, ordinary CSS overrides, 320/375/768/1280px reflow, RTL, and scoped root/descendant/host isolation. The suite uses actual generated CSS embedded in a browser fixture; navigation to a synthetic test URL was blocked by the environment. The historical 193 + 64 checks were not rerun verbatim; the new suite covers targeted regression areas and does not imply exhaustive coverage.
- A local synthetic 500-card theme-switch and forced-layout workload produced median times of 12.90ms (standard minified), 13.05ms (full minified), 25.15ms (scoped minified), and 25.85ms (scoped full minified). This is a single local browser workload, not a real-device performance benchmark, and does not establish performance targets or guarantees.
- Native @scope and scroll timeline interoperability have advanced, but the project's exact supported browser-version policy and actual Firefox/Gecko and Safari/WebKit verification remain open. Browser binary downloads failed because network/DNS access was unavailable. The release harness accepts separate engine runs; no cross-engine pass, CI pass, older-browser compatibility certification or WCAG AAA certification is claimed.
- Complete assistive-technology and device-level testing, comprehensive accessibility and contrast-state checks, clean tool installation and reproducibility on a fresh checkout, browser version policy, licensing terms and release version approval are gates before public publication. Advanced optics, true squircles, liquid materials and custom input-driven scroll physics remain separately deferred.
- Consistency review: ARC-005/006/010/012/013/014 and LYR-001 through LYR-005 are implemented in the generated candidate architecture, without new public attributes/classes, forced global styles or runtime dependencies. Preserve P-001 and P-004 by treating unavailable engine/accessibility evidence as a release blocker rather than assuming conformance. Native scope and the two justified development parser dependencies are concrete implementation choices under the approved packaging direction, not new consumer requirements.

## Open architectural decisions

1. Remaining framework responsibility boundaries and detailed styling rules, following approved ARC-001 (native HTML-first with optional scoped adoption), ARC-002 (comprehensive, context-aware native HTML styling) ARC-003 (strict separation of classes and data attributes with contextual configuration) CLS-001 (intent-oriented reusable classes) CLS-002 (intrinsic layout patterns) CLS-003 (foundational public class catalog) ARC-010 (global by default with optional scoped distribution) ARC-011 (responsibility-based modular source structure) ARC-012 (standard and comprehensive distributions with optional extensions) ARC-013 (natural cascade layer identifiers and scoped adoption marker) and ARC-014 (minimal development tooling and deferred distribution automation).
2. CSS architecture, layer structure, distribution packaging and extension mechanisms, following approved ARC-004 (native cascade layers and deliberately low specificity) ARC-005 (default distribution with modular extensions and a comprehensive distribution) ARC-006 (native CSS source with automated distribution generation, validation and minification) and ARC-007 (responsibility-based cascade layers) LYR-001 (minimal native reset layer; initial implementation approved in RST-001) LYR-002 (unified defaults layer) LYR-003 (unified configuration layer) LYR-004 (unified features layer) and LYR-005 (hybrid preferences layer; five-layer responsibility and precedence architecture approved; exact identifiers established by ARC-013; implementation in progress).
3. Remaining public identifiers and interface contracts (initial class implementation and composition documented in IMP-003), following approved ARC-008 (natural, unprefixed naming) and ARC-009 (natural, descriptive, native CSS-aligned naming grammar).
4. Remaining token relationships, context resolution and implementation (initial token inventory and global source approved and implemented in IMP-001), following approved TOK-001 (organic, relationship-based token architecture) TOK-002 (context-aware token resolution) TOK-003 (meaningful custom property registration) TOK-004 (foundational tokens with organic expansion) TOK-005 (intelligent hybrid color system) TOK-006 (independent themes and coordinated palettes) TOK-007 (neutral foundation with configurable accent identity) TOK-008 (intrinsic and computational typography) TOK-009 (intrinsic and context-aware spacing) TOK-010 (context-aware geometry with configurable identity) TOK-011 (context-aware surface and depth system) and TOK-012 (context-aware motion language).
5. Remaining native HTML refinements and interaction-state verification (initial global styling implemented in IMP-002), following approved HTM-001 (comprehensive, context-aware native HTML styling) HTM-002 (semantic and context-aware interaction states) and HTM-003 (progressive native form control customization).
6. Remaining data attribute and effects refinements (initial configuration and effect APIs implemented in IMP-004 and IMP-005), following approved DAT-001 (independent contextual and individual feature attributes) DAT-002 (selective inheritance with explicit restoration) DAT-003 (composable individual features and interaction contexts) DAT-004 (composable effect channels and predictable conflict resolution) DAT-005 (explicit control over default and individual effects) DAT-006 (purpose-driven foundational public attribute catalog) DAT-007 (shared attribute vocabulary and context-specific applicability) DAT-008 (environment-first color scheme configuration) DAT-009 (natural default palette and optional palette extensions) DAT-010 (original UIBMS effects profile with optional alternatives) DAT-011 (essential density, geometry and typography profiles) and DAT-012 (shared effect library with context-specific applicability).
7. Remaining visual effects refinement, advanced optical/material and scrolling research, broader environmental adaptation and compatibility verification following IMP-005.
8. Remaining release gates: Safari/WebKit and Firefox/Gecko verification, supported browser-version policy, full accessibility and device testing, clean dependency installation, licensing and release version selection. Initial packaging and Chromium verification are documented in IMP-006.

The ordering is a proposed discussion sequence, not an approved implementation plan. Decide architectural questions individually before implementing the corresponding production CSS. Record subsequent approvals explicitly and distinguish them from illustrative examples.

## Reference authorities

- W3C CSS specifications: https://drafts.csswg.org/
- Web Platform Baseline: https://web.dev/baseline
- Web Platform Status: https://webstatus.dev/
- Web Platform Tests: https://wpt.fyi/
- WCAG 2.2: https://www.w3.org/TR/WCAG22/

Only explicitly approved public contracts and implementations are authorized. Historical examples and unapproved proposals do not establish additional contracts; browser version policy and unresolved implementation details remain open.

### Native-first responsive navigation and behavior

Use CSS media/container queries for responsive layout, CSS transitions for appearance, and native details/summary, popover and dialog commands for navigation. Reuse the optional Drawer component for narrow primary and sidebar navigation. Keep one authored navigation model: server-rendered variants must derive from the same catalogue, and an embedded App Shell may move one live sidebar into an authored dialog when its container becomes compact. Do not implement custom modal focus traps, manually position regular layouts with JavaScript, or recreate native controls solely for visual styling. JavaScript is justified for native compatibility where required, responsive modal lifecycle (closing a modal when its invoker becomes unavailable), explicit application state, persistence, data transformation, and genuinely non-CSS interactions. Prefer browser-owned semantics and progressive enhancement. Keep the core CSS runtime-free and test both CSS/native operation and enhanced behavior.

#### Unified responsive navigation candidate

The three approved layout classes are `.nav-horizontal`, `.nav-vertical` and `.nav-mega`, applied to a native labelled `nav`. Shared optional `navigation.css` owns list, row and disclosure geometry; the existing intrinsic grid and Drawer components own rich menu layout and modal presentation. Plain navigation landmarks and rich content retain their native meaning. The optional controller preserves one live authored list, forwards it into the native drawer only when the CSS-selected launcher is visible, and handles native disclosure dismissal and lifecycle. No child utility classes, new geometry attributes, color-dependent qualification or JavaScript sizing are introduced. GEO-002 applies at every supported inset and structural level; explicit author overrides remain authoritative. This is a development candidate until the browser and site integration acceptance checks pass.
