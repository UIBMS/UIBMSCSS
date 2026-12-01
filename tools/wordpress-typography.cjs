/* WordPress owns authored typography. Project maintained UIBMS defaults
   and explicit, stable native presets without introducing a second scale.
   Actual em/lh/cap calculations stay on their CSS component owners. */
const path = require('node:path');
const assert = require('node:assert/strict');

module.exports = ({ src, read, theme }) => {
    const tokens = read(path.join(src, 'tokens/typography.css'));
    const profiles = read(path.join(src, 'profiles/typography.css'));
    const type = read(path.join(src, 'elements/typography.css'));
    const media = read(path.join(src, 'elements/media.css'));
    const technical = read(path.join(src, 'elements/technical.css'));
    function value(ast, selector, prop) {
        const values = [];
        ast.walkRules(rule => {
            if (rule.selector !== selector) return;
            for (const n of rule.nodes) {
                if (n.type === 'decl' && n.prop === prop) values.push(n.value);
            }
        });
        assert.equal(values.length, 1, 'Review typography source: ' + selector + ' ' + prop);
        return values[0];
    }
    const headings = ':where(h1, h2, h3, h4, h5, h6)';
    theme.styles.elements.heading = {
        typography: {
            lineHeight: value(type, headings, 'line-height'),
            fontWeight: value(type, headings, 'font-weight')
        }
    };
    for (let level = 1; level <= 6; level++) {
        const key = 'h' + level;
        theme.styles.elements[key] = {
            typography: { fontSize: value(type, ':where(' + key + ')', 'font-size') }
        };
    }
    theme.styles.elements.caption = {
        typography: { fontSize: value(media, ':where(figcaption)', 'font-size') }
    };

    // Native Code and Preformatted own their authored font and size. Core
    // CSS gives inline code its mono default; Gutenberg's own Code child
    // inherits the block font-family, and the source pre/code rule inherits
    // its size. Project source defaults through the native block style API.
    for (const name of ['core/code','core/preformatted']) {
        const styles = (theme.styles.blocks ??= {})[name] ??= {};
        styles.typography = {
            ...styles.typography,
            fontFamily: value(technical, ':where(code, pre, kbd, samp)', 'font-family'),
            fontSize: value(technical, ':where(code, pre, kbd, samp)', 'font-size')
        };
    }

    // Explicit preset selections are independent of the selected UIBMS
    // profile, whereas theme defaults continue to use contextual tokens.
    const settings = theme.settings.typography;
    settings.fontFamilies = [
        { slug: 'uibms-system', name: 'System Sans', fontFamily: value(tokens, ':where(:root)', '--font-family') },
        { slug: 'uibms-serif', name: 'Editorial Serif', fontFamily: value(profiles, '&:where([data-typography="editorial"])', '--font-family') },
        { slug: 'uibms-mono', name: 'System Monospace', fontFamily: value(tokens, ':where(:root)', '--font-family-mono') }
    ];
    // These are the existing bounded UIBMS fluid expressions, not another
    // WordPress interpolation. Disable re-interpolation for these presets.
    function fluid(level) {
        const size = theme.styles.elements['h' + level].typography.fontSize;
        const match = size.match(/^calc\((clamp\(.+\)) \* var\(--heading-scale, 1\)\)$/);
        assert.ok(match, 'Review maintained fluid heading source: h' + level);
        return match[1];
    }
    settings.fontSizes = [
        { slug: 'uibms-text', name: 'UIBMS Text', size: value(tokens, ':where(:root)', '--font-size'), fluid: false },
        { slug: 'uibms-fluid-heading', name: 'UIBMS Heading (fluid)', size: fluid(2), fluid: false },
        { slug: 'uibms-fluid-display', name: 'UIBMS Display (fluid)', size: fluid(1), fluid: false },
        ...[3,4,5,6].map(level => {
            const size = theme.styles.elements['h'+level].typography.fontSize;
            const match = size.match(/^calc\(([0-9.]+rem) \* var\(--heading-scale, 1\)\)$/);
            assert.ok(match, 'Review maintained heading source: h'+level);
            return {slug:'uibms-heading-'+level,name:'UIBMS H'+level,size:match[1],fluid:false};
        })
    ];
};
