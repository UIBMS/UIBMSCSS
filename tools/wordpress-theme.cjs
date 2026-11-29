/* Generate the experimental reference theme from maintained framework source.
   WordPress's unlayered element styles need explicit theme.json defaults.
   Extract only the declarations that WordPress can represent, never fork the
   geometry formula or modify the universal CSS distribution. */
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');

module.exports = ({ root, src, read, serialize, output, core, adapter, editorCore, editorAdapter, scope }) => {
    const source = path.join(root, 'extensions/wordpress/theme');
    const destination = path.join(output, 'uibms-reference');
    const theme = JSON.parse(fs.readFileSync(path.join(source, 'theme.base.json'), 'utf8'));
    const native = read(path.join(src, 'elements/buttons.css'));
    let base, hover, active;
    native.walkRules(rule => {
        if (!rule.selector.startsWith(':where(button, input:is(')) return;
        const declarations = Object.fromEntries(rule.nodes.filter(n => n.type === 'decl').map(n => [n.prop,n.value]));
        if (declarations['--_uibms-button-fill'] && declarations.padding) base = declarations;
        if (rule.selector.includes(':hover') && declarations['background-color']) hover = declarations;
        if (rule.selector.includes(':active') && declarations['background-color']) active = declarations;
    });
    assert.ok(base && hover && active, 'Review WordPress native button style mapping');
    const border = base.border.match(/^(\S+) (\S+) (\S+)$/);
    const padding = base.padding.match(/^(calc\(.+?\)) (\S+)$/);
    assert.ok(border && padding && base['padding-inline'], 'Review WordPress button geometry mapping');
    const [ , width, style, color ] = border;
    const blockPadding = padding[1], inlinePadding = base['padding-inline'];
    // WP's element styles also cover other native .wp-element-button controls.
    // Use token fallbacks for elements that do not own a native button rule.
    const fallback = (value, token) => {
        assert.match(value, /^var\(--_uibms-button-[a-z]+\)$/);
        return value.replace(/\)$/, ', var(' + token + '))');
    };
    theme.styles.elements.button = {
        color: {
            background: fallback(base['background-color'], '--color-accent'),
            text: fallback(base.color, '--color-on-accent')
        },
        border: { width, style, color, radius: base['border-radius'] },
        spacing: { padding: { top: blockPadding, bottom: blockPadding, left: inlinePadding, right: inlinePadding } },
        typography: { fontFamily: 'inherit', fontSize: 'inherit', lineHeight: 'inherit', fontWeight: base['font-weight'], textDecoration: 'none' }
    };
    // Default states use the source's native color-mix formulas. Preset and
    // inline block colors still win. A global custom button color should set
    // its own WordPress hover/active colors when customizing the theme.
    const stateColor = value => value
        .replace('var(--_uibms-button-fill)', 'var(--_uibms-button-fill, var(--color-accent))')
        .replace('var(--_uibms-button-shade)', 'var(--_uibms-button-shade, oklch(0% 0 0))');
    theme.styles.elements.button[':hover'] = { color: { background: stateColor(hover['background-color']) } };
    theme.styles.elements.button[':active'] = { color: { background: stateColor(active['background-color']) } };

    // Match the native core scoping implementation exactly, with WordPress's
    // existing editor canvas class as the adoption boundary. No admin-wide reset.
    function editorBundle(ast) {
        const clone = ast.clone();
        let count = 0;
        clone.walkAtRules('scope', rule => {
            if (rule.params !== scope) throw Error('Review editor scope: ' + rule.params);
            rule.params = '(:where(.editor-styles-wrapper:not(.editor-styles-wrapper .editor-styles-wrapper)))';
            count++;
        });
        assert.ok(count, 'Editor CSS must be scoped');
        return serialize(clone, true);
    }
    fs.rmSync(destination, { recursive: true, force: true });
    fs.cpSync(source, destination, { recursive: true, filter: file => path.basename(file) !== 'theme.base.json' });
    fs.writeFileSync(path.join(destination, 'theme.json'), JSON.stringify(theme, null, 2) + '\n');
    const assets = path.join(destination, 'assets/css');
    fs.mkdirSync(assets, { recursive: true });
    fs.writeFileSync(path.join(assets, 'uibms.min.css'), core);
    fs.writeFileSync(path.join(assets, 'uibms.wordpress.min.css'), adapter);
    fs.writeFileSync(path.join(assets, 'uibms.editor.min.css'), editorBundle(editorCore));
    fs.writeFileSync(path.join(assets, 'uibms.wordpress.editor.min.css'), editorBundle(editorAdapter));
    fs.copyFileSync(path.join(root, 'LICENSE'), path.join(destination, 'LICENSE'));
};
