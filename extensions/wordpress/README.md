# UIBMS CSS — WordPress compatibility draft

Status: experimental, not released or approved for production. No WordPress
selectors are included in the standard or full core distributions. This is
a CSS-only adapter, not a WordPress plugin or a new Gutenberg block library.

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

## Mapping inventory (initial scope)

| Gutenberg block / markup | UIBMS source | Draft status |
| --- | --- | --- |
| core/button — a.wp-block-button__link | Native button declarations, interactions and preferences, generated alias | Implemented for anchor markup; actual button element already uses core |
| core/buttons — .wp-block-buttons | Cluster layout rule projected to the block when no recognized WordPress layout class exists | Implemented as fallback; explicit layouts remain WordPress-owned |
| core/table — .wp-block-table wrapping table | Native table, figure, caption + wrapper overflow | Implemented |
| core/details — details.wp-block-details | Native details / summary | Core, no duplicate mapping |
| core/paragraph, heading, list, quote, image, audio, video, code, separator | Native semantic elements | Core baseline; block-specific variants not yet audited |
| core/columns, group, gallery, cover, media-text | WordPress layout + UIBMS tokens | Deferred; no blind layout aliases |
| core/navigation, search, query, post-template, query-pagination, comments, social-links | Native children plus WordPress-specific behavior/structure | Deferred |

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

Native outline/other block style variants, editor iframe styles, theme.json
token mapping, full block inventory, actual WordPress-generated fixtures and
theme/plugin compatibility remain release gates. The fixture approximates
saved markup only; it is not a live Gutenberg installation. Anchor links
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
