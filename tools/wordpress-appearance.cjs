/* Compile site-wide selections from the authoritative CSS profiles. The
   option catalogue uses the documentation's existing supported-value model,
   filtered to the maintained CSS sources. No copied colors or dimensions. */
const path = require('node:path');
const assert = require('node:assert/strict');

module.exports = ({ root, src, read }) => {
    const { profiles } = require(path.join(root, 'website/src/lib/config.mjs'));
    const schema = {};
    const postcss = require('postcss');
    const previewTokens = {
        density: ['--space'], shape: ['--radius'], border: ['--border-intensity','--border-subtle-intensity'],
        shadow: ['--_uibms-shadow-scale'], typography: ['--font-family','--font-size','--line-height','--heading-weight','--heading-scale'],
        effects: ['--signature-time']
    };
    const contextFiles = new Set();
    const coreImports = new Set(read(path.join(src,'uibms.css')).nodes.filter(n=>n.type==='atrule'&&n.name==='import').map(n=>n.params.match(/^url\("([a-z0-9/-]+\.css)"\)$/)?.[1]).filter(Boolean));
    for (const profile of profiles) {
        const { key, label, default: initial } = profile;
        // Material needs its separate engine; experimental documentation
        // palettes aren't shipped by the core/optional source catalogue.
        if (key === 'material') continue;
        const options = {};
        // Derive the supported vocabulary once. Excluded experimental values
        // are unknown to this package, and must inherit rather than suppress
        // the saved root selection.
        function sourceFile(value) {
            if (key === 'palette') {
                const palette = value === 'default' ? 'natural' : value;
                if (!['natural','ocean','gold','forest','bordeaux','slate','royal','terracotta'].includes(palette)) return null;
                return 'palettes/' + palette + '.css';
            }
            if (key === 'effects' && ['minimal','fluid','dynamic'].includes(value)) return 'profiles/effects-' + value + '.css';
            return 'profiles/' + key + '.css';
        }
        const accepted = profile.values.filter(value => sourceFile(value) !== null);
        const explicit = accepted.map(value => '[data-' + key + '="' + value + '"]').join(',');
        for (const value of accepted) {
            const file = sourceFile(value);
            // The core packager already emits the maintained optional
            // extensions and their scoped counterparts. Reuse them at
            // theme build time so an authored local context also works.
            if (!coreImports.has(file)) contextFiles.add(file);
            const ast = read(path.join(src, file));
            const condition = '[data-' + key + '="' + value + '"]';
            function matches(rule) {
                // Source profiles deliberately use simple :where alternatives.
                return rule.selector.includes(condition);
            }
            function render(rootSelector) {
                const target = ':where(' + rootSelector + ':not(' + explicit + '))';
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
            const frontend = render(':root');
            const preview = {};
            // The miniatures use the actual unconditional source tokens.
            // Device-dependent overrides remain in the real site preview.
            postcss.parse(frontend).walkDecls(decl=>{
                if (!(previewTokens[key] || []).includes(decl.prop)) return;
                for(let parent=decl.parent;parent;parent=parent.parent) if(parent.type==='atrule'&&parent.name==='media') return;
                preview[decl.prop]=decl.value;
            });
            options[value] = {
                frontend,
                editor: render('.editor-styles-wrapper:not(.editor-styles-wrapper .editor-styles-wrapper)'),
                preview
            };
        }
        assert.ok(options[initial], key + ': missing default');
        assert.ok(!Object.hasOwn(options, 'automatic') && !['_version','_form','_revision','mode','reset','reset_profile'].includes(key), key + ': reserved configuration record identifier');
        schema[key] = { label, default: initial, options };
    }
    // WP-05: bounded independent inputs, not geometry formulas or CSS text.
    // The creation form starts from the maintained "default" profile,
    // rather than copying the framework's numerical inputs a second time.
    const initialValue = (axis,token,suffix='') => {
        const values = [];
        postcss.parse(schema[axis].options.default.frontend).walkDecls(token,decl=>values.push(decl.value));
        assert.equal(values.length,1,'Review default input: '+axis+' '+token);
        assert.ok(values[0].endsWith(suffix));
        return suffix ? values[0].slice(0,-suffix.length) : values[0];
    };
    const length = (axis,label,token,rem,px) => ({label,kind:'length',token,default:initialValue(axis,token),maximum:{rem,px}});
    const number = (axis,label,token,maximum,suffix='') => ({label,kind:'number',token,default:initialValue(axis,token,suffix),maximum,suffix});
    schema.density.customFields = {space:length('density','Base spacing','--space',3,48)};
    schema.shape.customFields = {radius:length('shape','Outer radius','--radius',4,64)};
    schema.border.customFields = {
        intensity:number('border','Border intensity (%)','--border-intensity',100,'%'),
        subtle:number('border','Subtle border intensity (%)','--border-subtle-intensity',100,'%')
    };
    schema.shadow.customFields = {scale:number('shadow','Shadow scale','--_uibms-shadow-scale',3)};
    return { schema, contextFiles:[...contextFiles] };
};
