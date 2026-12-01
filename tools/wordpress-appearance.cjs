/* Compile site-wide selections from the authoritative CSS profiles. The
   option catalogue uses the documentation's existing supported-value model,
   filtered to the maintained CSS sources. No copied colors or dimensions. */
const path = require('node:path');
const assert = require('node:assert/strict');

module.exports = ({ root, src, read }) => {
    const { profiles } = require(path.join(root, 'website/src/lib/config.mjs'));
    const schema = {};
    for (const profile of profiles) {
        const { key, label, default: initial } = profile;
        // Material needs its separate engine; experimental documentation
        // palettes aren't shipped by the core/optional source catalogue.
        if (key === 'material') continue;
        const options = {};
        for (const value of profile.values) {
            let file = 'profiles/' + key + '.css';
            if (key === 'palette') {
                const palette = value === 'default' ? 'natural' : value;
                if (!['natural','ocean','gold','forest','bordeaux','slate','royal','terracotta'].includes(palette)) continue;
                file = 'palettes/' + palette + '.css';
            } else if (key === 'effects' && ['minimal','fluid','dynamic'].includes(value)) {
                file = 'profiles/effects-' + value + '.css';
            }
            const ast = read(path.join(src, file));
            const condition = '[data-' + key + '="' + value + '"]';
            function matches(rule) {
                // Source profiles deliberately use simple :where alternatives.
                return rule.selector.includes(condition);
            }
            function render(rootSelector) {
                const target = ':where(' + rootSelector + ':not([data-' + key + ']))';
                let rules = 0;
                function visit(node, selected = false) {
                    if (node.type === 'comment') return '';
                    if (node.type === 'rule') {
                        if (!matches(node)) return '';
                        const decls = node.nodes.filter(n => n.type === 'decl');
                        assert.ok(decls.every(n => !n.important), 'Profile unexpectedly uses !important');
                        rules += decls.length;
                        const own = decls.length ? target + '{' + decls.map(n => n.prop + ':' + n.value + ';').join('') + '}' : '';
                        return own + node.nodes.filter(n => n.type !== 'decl').map(n => visit(n, true)).join('');
                    }
                    if (node.type === 'atrule' && node.name === 'media') {
                        const children = node.nodes.map(n => visit(n, selected)).join('');
                        return children ? '@media ' + node.params + '{' + children + '}' : '';
                    }
                    throw Error('Review appearance profile node: ' + node.type);
                }
                const css = ast.nodes.filter(n => n.type === 'atrule' && n.name === 'layer' && n.params === 'configuration')
                    .flatMap(n => n.nodes.map(rule => visit(rule))).join('');
                assert.ok(rules, key + '/' + value + ': missing maintained profile');
                return '@layer configuration{' + css + '}';
            }
            options[value] = {
                frontend: render(':root'),
                editor: render('.editor-styles-wrapper:not(.editor-styles-wrapper .editor-styles-wrapper)')
            };
        }
        assert.ok(options[initial], key + ': missing default');
        assert.ok(!Object.hasOwn(options, 'automatic') && !['_version','_form','_revision','mode','reset','reset_profile'].includes(key), key + ': reserved configuration record identifier');
        schema[key] = { label, default: initial, options };
    }
    return schema;
};
