/* Reference-theme cascade bridge for WordPress 6.9 search.
   Core block-library styles are unlayered, so extract only the default
   field/row/control declarations that would otherwise lose the cascade.
   Explicit Gutenberg border, color, width and typography settings remain
   native inline/preset values; expandable search keeps WP's native structural and interactive CSS. */
const path = require('node:path');
const assert = require('node:assert/strict');

module.exports = ({ src, read, theme }) => {
    const field = read(path.join(src, 'elements/forms.css'));
    const layout = read(path.join(src, 'integrations/wordpress.css'));
    const document = read(path.join(src, 'elements/document.css'));
    function find(ast, match) {
        let found;
        ast.walkRules(rule => { if (!found && match(rule)) found = rule; });
        assert.ok(found, 'Review search cascade source');
        return found;
    }
    function declarations(rule, props) {
        const decls = rule.nodes.filter(n => n.type === 'decl' && props.includes(n.prop));
        for (const prop of props) assert.ok(decls.some(d => d.prop === prop), 'Missing source ' + prop);
        return decls.map(d => d.prop + ':' + d.value + ';').join('');
    }
    const fieldRule = find(field, r => r.selector.startsWith(':where(input:not([type="hidden"]') && r.nodes.some(n => n.prop === '--_uibms-field-block-padding'));
    const row = find(layout, r => r.selector.includes('.wp-block-search__inside-wrapper:not([hidden])') && r.selector.includes(':not(.wp-block-search__button-inside'));
    const control = find(layout, r => r.selector === '& > :where(.wp-block-search__input)');
    const action = find(layout, r => r.selector === '& > :where(.wp-block-search__button)');
    const composite = find(layout, r => r.selector.includes('.wp-block-search__button-inside .wp-block-search__inside-wrapper:not([hidden])'));
    const compositeInput = composite.nodes.find(n=>n.type==='rule' && n.selector === '& > :where(.wp-block-search__input)');
    const compositeButton = composite.nodes.find(n=>n.type==='rule' && n.selector === '& > :where(.wp-block-search__button)');
    assert.ok(compositeInput && compositeButton);
    const focus = find(document, r => r.selector === ':where(:focus-visible)');
    const fields = ['color','background-color','border','border-radius','--_uibms-field-block-padding','padding','padding-inline','min-block-size','max-inline-size'];
    const root = ':is(.wp-block-search__button-outside,.wp-block-search__no-button)';
    const wrap = root + ' :where(.wp-block-search__inside-wrapper:not([hidden]))';
    const input = wrap + ' > :where(.wp-block-search__input)';
    const button = '.wp-block-search__button-outside :where(.wp-block-search__button)';
    const inside = '.wp-block-search__button-inside .wp-block-search__inside-wrapper';
    const buttonPadding = theme.styles.elements.button.spacing.padding;
    theme.styles.css +=
        wrap + '{' + declarations(row, ['display','flex-wrap','align-items','gap','max-inline-size']) + '}' +
        input + '{' + declarations(fieldRule, fields) + declarations(control, ['min-inline-size','flex']) + '}' +
        button + '{' + declarations(action, ['flex','margin-inline']) + 'border-radius:var(--radius);}' +
        inside + ':where(:not([hidden])){' +
        declarations(composite, ['--_uibms-search-inset','display','flex-wrap','align-items','gap','max-inline-size','padding','border','border-radius','background-color']) + '}' +
        inside + ' > :where(.wp-block-search__input){' +
        declarations(fieldRule, ['color','--_uibms-field-block-padding','min-block-size','max-inline-size']) +
        'padding-block:var(--_uibms-field-block-padding);' +
        declarations(compositeInput, ['flex','min-inline-size','border','border-radius','background-color','padding-inline']) + '}' +
        inside + ' > :where(.wp-block-search__button){' +
        declarations(compositeButton, ['flex','max-inline-size','margin-inline']) +
        'padding-block:' + buttonPadding.top + ';padding-inline:' + buttonPadding.left + ';border-radius:var(--radius);}' +
        // WordPress intentionally suppresses the input outline in this variant.
        // Restore the source focus indication at its owning visible wrapper.
        '.wp-block-search__button-inside :where(.wp-block-search__inside-wrapper:focus-within){' +
        declarations(focus, ['outline','outline-offset']) + '}';
};
