# WP-08 — Native Page Template Builder

Owner authorized after WP-07 merged in [PR #59](https://github.com/UIBMS/UIBMSCSS/pull/59), exact prior merge `053433a28987b0fa2479e1ad8ec94a562e456f40`. Both prior gates passed at `90c2319c1326afd12d11af3a9a428b8a0aa5d1d4`: [core](https://github.com/UIBMS/UIBMSCSS/actions/runs/46647883170), [WordPress, all nine jobs and actual footer logs](https://github.com/UIBMS/UIBMSCSS/actions/runs/46647883124). Prior candidate package 37 files SHA-256 `b09d98bbdaca5c7fe52a2becf33d2103a196a53f3da6000490ad91d9b1ecc989`. No public release. HANDOVER P5 remains authoritative.

## Native template selection

- Standard (existing page): native H1 at logical start, inherited 70ch content rail, wide and full native block alignment, no sidebar or automatic featured image, hero or breadcrumbs; shared header/footer.
- Full-width Page: native H1 and unconstrained full Post Content region; add a native constrained Group for readable prose.
- Sidebar Start, End and Both: native Group layout, editable native aside blocks and one Post Content in its own region. Start holds native Page List; End native Search. No fabricated links, duplicate content tree or custom sidebar store. All layouts use existing inherited wide rail and native gap.
- Full-width Sections (content canvas) and Blank Full-width Canvas retain their established slugs and native zero-gap compositions; title-free authors supply an appropriate H1. Blank canvas retains no header or footer.

The single theme-owned page-region Group class qualifies the existing Sidebar flex relationship projected from maintained shared layout source. The actual native aside semantics identify side regions, main content grows using the source flex relationship, and native wrap responds to available space. Logical DOM order is preserved in RTL and mobile. Native explicit sizing and gap overrides retain authority. Full alignment in a sidebar template belongs to its content region, not the entire viewport. No JS layout engine, new geometry inputs or device breakpoint.

Appearance > UIBMS Theme Builder > Page templates shows the real native template catalogue (including custom templates), direct visual Site Editor links, individual page assignment destination and native Reading settings. The workspace is read-only; the Site Editor owns create/edit/publish and the individual Page editor owns native template assignment. Native template records, revisions and page content survive theme updates. No secondary assignment record.

## Native hierarchy

Home, archive, search and 404 provide minimal native structure; Home keeps the inherited index composition. Category/tag/author/date/custom taxonomy use native archive fallback; individual posts/types and attachments use native single/singular resolution as available. No forced front-page template or custom resolver: WordPress Reading settings decide static front page versus latest posts and the posts page. Existing page/single/index and canvas sources are retained. The final card/archive/single compositions and richer blog metadata are WP-09–11, not claimed here.

## Candidate gates

Static source and actual ZIP allowlist tests; native real installed cross-engine tests for all seven page layouts, local full bounds, narrow stacking and RTL, user-created template, saved page identity/other page assignments, Site Editor canvas, native category/search/404 and Reading changes restored. Assignment uses native REST, not every native visual interaction. Tests must pass on exact candidate; manual real Safari, device and assistive-technology evidence remains open. No public promotion; WP-09 requires separate authorization.
