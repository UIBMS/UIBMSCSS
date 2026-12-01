/* Compile geometry expressions from their maintained native owners.
   WordPress authored inputs are normalized, never calculated in PHP/JS. */
const path = require('node:path');
const assert = require('node:assert/strict');

module.exports = ({ src, read, theme, base }) => {
    const button = base['padding-inline'];
    assert.ok(button.includes('var(--radius)') && button.includes('var(--border-width)'));
    const rail = button
        .replaceAll('var(--radius)', 'var(--_uibms-wp-button-radius, var(--radius))')
        .replaceAll('var(--border-width)', 'var(--_uibms-wp-button-border, var(--border-width))');
    theme.styles.elements.button.spacing.padding.left = rail;
    theme.styles.elements.button.spacing.padding.right = rail;
    // Native core/button outline is a registered block style variation.
    // Replace its native default padding through the same theme.json owner,
    // not with a higher-specificity selector. Its own resting color and
    // border declarations (including the native outline width) stay native.
    const block = theme.styles.blocks['core/button'] ??= {};
    const outline = (block.variations ??= {}).outline ??= {};
    outline.spacing = { ...outline.spacing, padding: { ...theme.styles.elements.button.spacing.padding } };

    const surfaces = read(path.join(src, 'styles/surfaces.css'));
    let owner, media;
    surfaces.walkRules(rule => {
        if (rule.selector === ':where(.card:not(.panel), .panel:not(.card))') owner = rule;
        if (rule.selector === '& > :where(:is(img, video):only-child)') media = rule;
    });
    assert.ok(owner && media);
    const decl = (rule, prop) => {
        const node = rule.nodes.find(n=>n.type==='decl' && n.prop===prop);
        assert.ok(node, 'Review source geometry: '+prop);
        return node.value;
    };
    const replace = value => value
        .replaceAll('var(--_uibms-surface-radius)', 'var(--_uibms-wp-frame-radius)')
        .replaceAll('var(--_uibms-surface-inline-padding)', 'var(--_uibms-wp-frame-inset)')
        .replaceAll('var(--_uibms-surface-padding)', 'var(--_uibms-wp-frame-inset)')
        .replaceAll('var(--border-width)', 'var(--_uibms-wp-frame-border)');
    const groupRail = replace(decl(owner,'--_uibms-surface-inline-padding'));
    const imageRadius = replace(decl(media,'border-radius'));
    const lists = read(path.join(src, 'elements/lists.css'));
    let list;
    lists.walkRules(rule => { if (rule.selector === ':where(ul, ol)') list = rule; });
    assert.ok(list, 'Review native list indentation');
    const listRail = 'calc(' + groupRail + ' + ' + decl(list,'padding-inline-start') + ')';
    // Select only a runtime-qualified sole native media frame. The style
    // property is a private generated input, not a saved block attribute.
    // Native image/video dimensions, fit, responsive sources and controls
    // remain untouched. No selector targets Cover backgrounds or Studio.
    const frame = '.wp-block-group[style*="--_uibms-wp-media-radius"]';
    theme.styles.css += frame + ' > :where(.wp-block-image,.wp-block-video){margin-block:0;margin-inline:0;}' +
        frame + ' > .wp-block-image img,' + frame + ' > .wp-block-video video{border-radius:var(--_uibms-wp-media-radius);}';
    return {
        version: 1,
        buttonRail: rail,
        buttonPadding: theme.styles.elements.button.spacing.padding,
        surfaceRadius: decl(owner,'--_uibms-surface-radius'),
        surfaceInset: decl(owner,'--_uibms-surface-padding'),
        groupRail,
        listRail,
        imageRadius
    };
};
