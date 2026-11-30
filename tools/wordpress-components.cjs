/* Reference-only cascade projection. Keep the native block support
   attributes authoritative; derive only owned, source-backed defaults.
   Explicit custom variants and unsupported native geometry stay native. */
const path = require('node:path');
const assert = require('node:assert/strict');

module.exports = ({ src, read, theme, geometry }) => {
    function rule(file, selector) {
        let found;
        read(path.join(src,file)).walkRules(r => { if (r.selector === selector) found = r; });
        assert.ok(found, 'Review native component source: ' + selector);
        return found;
    }
    function value(rule, prop) {
        const values = rule.nodes.filter(n => n.type === 'decl' && n.prop === prop);
        assert.ok(values.length, 'Review native component property: ' + prop);
        return values.at(-1).value;
    }
    const field = rule('elements/forms.css', ':where(input:not([type="hidden"], [type="button"], [type="submit"], [type="reset"],\n        [type="checkbox"], [type="radio"], [type="range"], [type="color"], [type="file"], [type="image"]),\n        select, textarea)');
    const fieldRail = value(field,'padding-inline')
        .replaceAll('var(--radius)', 'var(--_uibms-wp-button-radius, var(--radius))')
        .replaceAll('var(--border-width)', 'var(--_uibms-wp-button-border, var(--border-width))');
    const composite = rule('integrations/wordpress.css', ':where(.wp-block-search__button-inside .wp-block-search__inside-wrapper:not([hidden]))');
    const compositeInput = composite.nodes.find(n=>n.type==='rule' && n.selector==='& > :where(.wp-block-search__input)');
    assert.ok(compositeInput);
    const outerRadius = value(composite,'border-radius')
        .replaceAll('var(--radius)','var(--_uibms-wp-search-radius)')
        .replaceAll('var(--border-width)','var(--_uibms-wp-search-border)');
    const innerRail = value(compositeInput,'padding-inline')
        .replaceAll('var(--radius)','var(--_uibms-wp-search-radius)');
    const cells = rule('elements/tables.css', ':where(th, td)');
    const summary = rule('elements/disclosure.css', ':where(summary)');
    const toggle = rule('integrations/wordpress.css', ':where(button.wp-block-accordion-heading__toggle:not([hidden]))');
    // Qualified local geometry is attached to the native owning wrapper by
    // the existing PHP/editor input adapter, not saved in block content.
    const marker = '[style*="--_uibms-wp-button-radius:"]';
    // Gutenberg may add an editor wrapper; the native search descendants
    // remain the actual field/action owners in both canvases.
    const search = ':is(.wp-block-search__button-outside,.wp-block-search__no-button)' + marker;
    const inside = '.wp-block-search__button-inside[style*="--_uibms-wp-search-radius:"] .wp-block-search__inside-wrapper';
    theme.styles.css +=
        search + ' .wp-block-search__input{padding-inline:' + fieldRail + ';}' +
        // Native search serializes an outer radius as inner radius + 4px.
        // Only its qualified computed wrapper radius is replaced; authored
        // child radii, actual borders and all unsupported variants are native.
        inside + '{border-radius:' + outerRadius + ' !important;}' +
        inside + ' > :where(.wp-block-search__input){border-radius:var(--_uibms-wp-search-radius);padding-inline:' + innerRail + ';}' +
        inside + ' > :where(.wp-block-search__button){border-radius:var(--_uibms-wp-search-radius);}' +
        search + ' .wp-block-search__button:not(.has-icon){padding-inline:' + geometry.buttonRail + ';}' +
        // Table cell spacing and figure padding are distinct native owners.
        // Retain WordPress borders, alignment, stripe/fixed-layout variants.
        '.wp-block-table :is(td,th){padding:' + value(cells,'padding') + ';}' +
        // Preserve actual native button state, aria-controls and focus.
        '.wp-block-accordion-heading__toggle:not([hidden]){min-block-size:' +
        value(summary,'min-block-size') + ';gap:' + value(toggle,'gap') + ';}' +
        // Native 6.9 adds an underline only on hover. Inherit any authored
        // decoration instead, without suppressing keyboard focus.
        '.wp-block-accordion-heading__toggle:hover .wp-block-accordion-heading__toggle-title{text-decoration:inherit;}';
};
