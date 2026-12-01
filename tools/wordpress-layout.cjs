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
