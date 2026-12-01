# UIBMS CSS contributor instructions

Read [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) before changing any framework, engine, example or website code. The approved decisions are authoritative, especially CLS-004 and GEO-002.

## Required approach for every CSS change

- Native, semantic HTML first; reuse existing meaningful component classes and contextual nesting. Do not introduce custom HTML elements, redundant wrappers, child utility classes or geometry-specific data attributes.
- Use the existing design tokens and native CSS mathematics. Derive dependent dimensions from their shared geometric or typographic input instead of hardcoding several independent values. Compute at the owning component, prefer logical properties and intrinsic sizing, and use private local properties only for genuinely reused relationships.
- Enforce the GEO-002 tangent text rail in every rounded text-bearing surface and control. Compact density must not move text into the curved cap. Account for the owner's actual border, logical corners and padding overrides; preserve structural-only concentric frames and icon-only targets.
- Keep mathematical geometry readable and bounded. Concentric radii apply only to shared inset corners; oversized custom pill radii use a bounded single-line approximation. Preserve explicit developer overrides, accessible target sizes, focus, native control behavior, RTL, contextual profiles, responsive sizing and browser fallbacks. Keep independent design decisions independent. Do not add a new sizing or geometry runtime.
- Author palette roles and root color defaults in OKLCH (TOK-005). Natural uses pure white structural surfaces in light mode, neutral grayscale structure and a functional yellow action accent. Do not prescribe a 60/30/10 ratio or tint structural surfaces with the accent. Derive button hover/press from the resting color; use local secondary/flat appearances and contrast-appropriate accent ink. Derive transparency through native alpha or color-mix(), preserve semantic roles and test actual rendered contrast and color equivalence rather than CSS serialization.
- Keep outer elevation independent of geometry, focus and material edge lighting (TOK-011). Reuse the contextual `--shadow` token and `data-shadow` profile; do not create per-component shadow scales or make flat panels elevated by default.
- Prefer CSS to JavaScript for appearance and layout. Optional JS may own dynamic data, accessibility behavior, interaction or genuinely necessary measured geometry.
- Change maintained source, not generated bundles by hand. Rebuild with the existing packager; keep the manifest synchronized. Reuse the documentation catalogue and Component Showcase instead of copying component implementations.
- Add meaningful regression tests for new relationships (including density, shape, typography, direction, scoped adoption and narrow containers). Follow CI-001: automatic conservative impact selection; inspect selected exact-head jobs and both validation gates before merging. Never waive a selected check, weaken an assertion or use old-head evidence. Unknown/shared/CI changes and manual/scheduled/release validation select the full existing matrix. Distinguish confirmed checks from deliberately unselected checks and unverified devices or accessibility claims.

For detailed engineering contracts and rationale, see [GEO-002](docs/ARCHITECTURE.md#geo-002--mathematically-derived-contextual-geometry).

For SVG icons, scroll-driven wordmarks, and the generator in `tools/icons`, also read [the icon engine instructions](extensions/engines/icons/AGENTS.md).
