/* Derive the reference theme's native layout defaults from maintained
   source, without a new layout runtime or a second spacing scale. */
const path = require('node:path');
const assert = require('node:assert/strict');

module.exports = ({ root, src, read, serialize, theme, appearance }) => {
    const patterns = read(path.join(src, 'layouts/patterns.css'));
    const decl = (selector, property) => {
        const matches = [];
        patterns.walkRules(rule => {
            if (rule.selector === selector) matches.push(...rule.nodes.filter(n => n.type === 'decl' && n.prop === property));
        });
        assert.equal(matches.length, 1, 'Review source layout: ' + selector + ' ' + property);
        return matches[0].value;
    };
    const grid = decl('&:where(.grid:not(.flex, .stack, .cluster, .sidebar, .split))', 'grid-template-columns');
    const min = grid.match(/^repeat\(auto-fit, minmax\((min\(100%, [0-9.]+rem\)), 1fr\)\)$/);
    assert.ok(min, 'Review maintained intrinsic grid minimum');
    const gutter = decl(':where(.container)', 'padding-inline');
    const gap = decl('&:where(.stack:not(.grid, .flex, .cluster, .sidebar, .split))', 'gap');
    // Content/wide/contained widths are independent WordPress theme inputs,
    // not a redefinition of the framework's standalone container token.
    assert.equal(theme.settings.layout.contentSize, '70ch');
    assert.equal(theme.settings.layout.wideSize, '80rem');
    assert.equal(theme.settings.custom.uibms.siteWidth, '90rem');
    const maximum = 'var(--wp--custom--uibms--site-width, 100%)';
    const modes = { fluid: ['100%', '0px'], contained: [maximum, '0px'], boxed: [maximum, 'var(--space)'] };
    const profile = (selector, [max,gap]) => '@layer configuration{:where(' + selector + '){--_uibms-wp-shell-max:' + max + ';--_uibms-wp-shell-gap:' + gap + ';}}';
    appearance['site-layout'] = { label: 'Website container', default: 'fluid', options: Object.fromEntries(Object.entries(modes).map(([key,value]) => [key, {
        frontend: profile(':root', value),
        editor: profile('.editor-styles-wrapper:not(.editor-styles-wrapper .editor-styles-wrapper)', value)
    }])) };
    theme.styles.spacing.blockGap = gap;
    theme.styles.spacing.padding.left = gutter;
    theme.styles.spacing.padding.right = gutter;
    // Keep editorial content width independent, and let WordPress calculate
    // the root padding-aware full/wide alignment and native layout gap.
    const spacing = theme.settings.spacing;
    spacing.customSpacingSize = true;
    spacing.padding = true;
    spacing.margin = true;

    const layout = read(path.join(root, 'extensions/wordpress/layout.css'));
    // Native equal-width Columns use flex-basis:0 on desktop and a forced
    // nowrap rule. Let their actual available width and native gap determine
    // whether the maintained intrinsic minimum fits. Preserve explicit
    // flex-basis ratios and the author's native no-stack opt-out.
    const owner = '.wp-block-columns:not(.is-not-stacked-on-mobile, [hidden]):not(:has(> .wp-block-column[style*="flex-basis"]))';
    layout.prepend({ selector: owner, nodes: [
        { prop: 'flex-wrap', value: 'wrap', important: true }
    ] });
    layout.append({ selector: owner + ' > .wp-block-column', nodes: [
        { prop: 'min-inline-size', value: min[1] }
    ] });

    // WP-06 maps maintained optional navigation/Drawer geometry to native
    // WordPress markup. The native state and interaction code stay native.
    const drawer = read(path.join(root,'extensions/engines/components/drawer.css'));
    const navigation = read(path.join(root,'extensions/engines/components/navigation.css'));
    const overlays = read(path.join(src,'elements/overlays.css'));
    const sharedRule = (ast,selector) => {
        const matches=[];
        ast.walkRules(rule=>{if(rule.selector===selector)matches.push(rule);});
        assert.equal(matches.length,1,'Review shared header geometry source: '+selector);
        return matches[0];
    };
    const copyDecls = (rule,names) => rule.nodes.filter(n=>n.type==='decl'&&names.includes(n.prop)).map(n=>n.clone());
    const drawerRule=sharedRule(drawer,'dialog.drawer');
    const drawerProps=['--_uibms-drawer-padding','--_uibms-drawer-radius','--_uibms-drawer-side-radius',
        'inline-size','min-inline-size','max-inline-size','block-size','max-block-size','padding','padding-inline-start',
        'overflow','overscroll-behavior','overflow-wrap','border-radius','border-start-start-radius','border-end-start-radius'];
    const projectedDrawer=copyDecls(drawerRule,drawerProps);
    assert.deepEqual([...new Set(projectedDrawer.map(n=>n.prop))].sort(),drawerProps.slice().sort());
    const menu='.uibms-site-header .wp-block-navigation .wp-block-navigation__responsive-container.is-menu-open';
    const findNative = selector => sharedRule(layout,selector);
    findNative(menu).append(...projectedDrawer);
    // Source-derived scrim, not a palette-specific backdrop or arbitrary
    // second elevation. Fixed outside region is separate from the drawer.
    const backdrop=sharedRule(overlays,':where(dialog)::backdrop');
    const scrim=copyDecls(backdrop,['background-color']);
    assert.equal(scrim.length,1);
    findNative(menu+'::before').append(...scrim);
    const rows=[];
    navigation.walkRules(rule=>{
        if(rule.nodes?.some(n=>n.type==='decl'&&n.prop==='--_uibms-nav-row-radius'))rows.push(rule);
    });
    assert.equal(rows.length,1,'Review shared navigation row geometry');
    const rowProps=['--_uibms-nav-row-padding','--_uibms-nav-row-radius','box-sizing','min-block-size','min-inline-size','max-inline-size','padding-block','padding-inline','border','border-radius','overflow-wrap'];
    const row=copyDecls(rows[0],rowProps);
    assert.deepEqual([...new Set(row.map(n=>n.prop))].sort(),rowProps.slice().sort());
    const rowSelector='.uibms-site-header .wp-block-navigation .wp-block-navigation-item > .wp-block-navigation-item__content:not(.wp-element-button)';
    findNative(rowSelector).append(...row);
    // The core overlay sets padding:0 at higher specificity. Keep the
    // shared tangent rail even in that native modal state.
    layout.append({selector:menu+' .wp-block-navigation__responsive-container-content .wp-block-navigation-item > .wp-block-navigation-item__content:not(.wp-element-button)',
        nodes:row.filter(n=>['padding-block','padding-inline','border-radius'].includes(n.prop)).map(n=>n.clone())});
    const mega=layout.nodes.find(n=>n.type==='rule'&&n.selector.includes('is-style-uibms-mega:not(:has(.is-menu-open))')&&n.selector.endsWith('> .wp-block-navigation__submenu-container'));
    assert.ok(mega,'missing native mega panel');
    mega.append({prop:'grid-template-columns',value:grid});

    // WP-08: project the existing intrinsic Sidebar relationship onto
    // native semantic regions. The owning Group remains native flex;
    // a logical aside can be first, last or on both sides. Explicit
    // authored flex sizing and local gap remain the native inputs.
    const sidebar = sharedRule(patterns,'&:where(.sidebar:not(.grid, .flex, .stack, .cluster, .split))');
    const mainRegion = sidebar.nodes.find(n=>n.type==='rule'&&n.selector==='& > *');
    const asideRegion = sidebar.nodes.find(n=>n.type==='rule'&&n.selector==='& > :where(:first-child)');
    assert.ok(mainRegion&&asideRegion,'Review maintained Sidebar flex relationship');
    const region=':where(.uibms-page-regions.is-layout-flex) > :where(.wp-block-group:not([style*="flex-basis"],[style*="flex-grow"]))';
    layout.append({selector:region+':where(:not(aside))',nodes:copyDecls(mainRegion,['flex','max-inline-size'])});
    layout.append({selector:region+':where(aside)',nodes:copyDecls(asideRegion,['flex'])});
    // WP-10: a horizontal article requires two shared intrinsic tracks.
    // The query is evaluated against the actual card content width, not
    // the viewport or a new independently maintained breakpoint.
    const archive = layout.nodes.find(n=>n.type==='atrule'&&n.name==='container'&&n.params==='uibms-archive-card (min-width: 0px)');
    assert.ok(archive,'missing archive card container');
    archive.params='uibms-archive-card (min-width: calc(2 * '+min[1].match(/[0-9.]+rem/)[0]+'))';
    // Acceptance refinement: the semantic native article header owns its
    // metadata hierarchy. Project the maintained small-text relationship,
    // rather than adding a second font scale or restyling all post terms.
    const smallRules=[];
    read(path.join(src,'elements/typography.css')).walkRules(rule=>{
        if(rule.selector===':where(small)')smallRules.push(rule);
    });
    assert.equal(smallRules.length,1,'Review maintained small-text style');
    const small=copyDecls(smallRules[0],['font-size']);
    assert.equal(small.length,1,'Review article metadata typography');
    layout.append({
        selector: ':where(article.wp-block-group > header.wp-block-group:has(> .wp-block-post-title)) > :where(.wp-block-post-terms,.wp-block-group.is-layout-flex)',
        nodes:[...small,{prop:'color',value:'var(--color-text-muted)'}]
    });
    const editor = layout.clone();
    // The iframe's native root container is the corresponding layout owner.
    // Do not impose document-height flex on an ordinary post editing canvas.
    editor.walkRules(rule => {
        if (rule.selector === ':where(body)') rule.selector = ':scope';
        else if (rule.selector === ':where(.wp-site-blocks)') rule.selector = ':where(.wp-site-blocks), .block-editor-block-list__layout.is-root-container:not(.alignwide, .alignleft, .alignright)';
        else if (rule.selector === ':where(body.admin-bar)') rule.remove();
    });
    const registrations = editor.nodes.filter(n => n.type === 'atrule' && n.name === 'property');
    const nodes = editor.nodes.filter(n => !registrations.includes(n));
    editor.removeAll();
    editor.append(...registrations);
    editor.append({ name: 'scope', params: '(:where(.editor-styles-wrapper:not(.editor-styles-wrapper .editor-styles-wrapper)))', nodes });
    return { frontend: serialize(layout, true), editor: serialize(editor, true) };
};
