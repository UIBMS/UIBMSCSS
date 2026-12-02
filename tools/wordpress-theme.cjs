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
    // Use source state formulas; the reference theme projects authored
    // solid action fills into this optional owner-level input.
    const stateColor = value => value
        .replace('var(--_uibms-button-fill)', 'var(--_uibms-wp-action-fill, var(--_uibms-button-fill, var(--color-accent)))')
        .replace('var(--_uibms-button-shade)', 'var(--_uibms-button-shade, ' + base['--_uibms-button-shade'] + ')');
    theme.styles.elements.button[':hover'] = { color: { background: stateColor(hover['background-color']) } };
    theme.styles.elements.button[':active'] = { color: { background: stateColor(active['background-color']) } };


    // WordPress global link defaults are unlayered. Project the pagination
    // link appearance into its native block style controls, not into a
    // higher-specificity blanket override of all links.
    const pagination = read(path.join(root, 'extensions/engines/components/pagination.css'));
    const paginationRule = selector => {
        let found;
        pagination.walkRules(rule => { if (rule.selector === selector) found = rule; });
        assert.ok(found, 'Review WordPress pagination theme bridge: ' + selector);
        return Object.fromEntries(found.nodes.filter(n => n.type === 'decl').map(n => [n.prop,n.value]));
    };
    const pageLink = paginationRule('& > :where(ul) > :where(li) > :where(:is(a[href],button,span))');
    const pageItem = paginationRule('& > :where(ul) > :where(li)');
    theme.styles.blocks ??= {};
    for (const name of ['core/query-pagination', 'core/comments-pagination']) {
        const styles = theme.styles.blocks[name] ??= {};
        styles.elements ??= {};
        styles.elements.link = {
            color: { text: pageLink.color },
            typography: { textDecoration: pageLink['text-decoration'] }
        };
    }

    // Gutenberg 6.9's query numbers preview uses href-less anchors and a
    // fixed 2px margin. Native pagination uses one gap on the owning row.
    // These are editor placeholders, not actual links with custom styles.
    // Keep this unlayered adjustment as narrow as the conflicting editor
    // rule and let WordPress load it through its global styles pipeline.
    const preview = '.wp-block-query-pagination-numbers[data-type="core/query-pagination-numbers"]';
    theme.styles.css = (theme.styles.css || '') +
        preview + ' > .page-numbers { margin: ' + pageItem.margin + '; } ' +
        preview + ' > a.page-numbers:not([href]) { text-decoration: ' + pageLink['text-decoration'] + '; }';

    require('./wordpress-typography.cjs')({ src, read, theme });
    const {schema:appearance,contextFiles} = require('./wordpress-appearance.cjs')({ root, src, read });
    const colors = require('./wordpress-colors.cjs')({ src, read, theme, appearance });
    const geometry = require('./wordpress-geometry.cjs')({ src, read, theme, base });
    require('./wordpress-search.cjs')({ src, read, theme });
    const layout = require('./wordpress-layout.cjs')({ root, src, read, serialize, theme, appearance });
    require('./wordpress-components.cjs')({ src, read, theme, geometry });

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
    fs.writeFileSync(path.join(destination, 'geometry.json'), JSON.stringify(geometry, null, 2) + '\n');
    const assets = path.join(destination, 'assets/css');
    fs.mkdirSync(assets, { recursive: true });
    // WP-A01: package the actual optional Split Workspace component once,
    // byte-identical to maintained source. Loaded only in the admin builder.
    const splitSource = path.join(root, 'extensions/engines/dashboard');
    fs.copyFileSync(path.join(splitSource, 'split-workspace.css'), path.join(assets, 'split-workspace.css'));
    fs.copyFileSync(path.join(splitSource, 'split-workspace.mjs'), path.join(destination, 'assets/js/split-workspace.mjs'));
    fs.writeFileSync(path.join(assets, 'uibms.min.css'), core);
    fs.writeFileSync(path.join(assets, 'uibms.wordpress.min.css'), adapter);
    fs.writeFileSync(path.join(assets, 'uibms.editor.min.css'), editorBundle(editorCore));
    fs.writeFileSync(path.join(assets, 'uibms.wordpress.editor.min.css'), editorBundle(editorAdapter));
    // Keep the 25-file candidate boundary and existing network requests.
    // These are already generated from maintained sources by tools/build.cjs.
    // Use the identical scoped extension compiler, not a second selector
    // transform. Explicit local attributes activate these optional rules.
    const contexts = contextFiles.map(file => {
        const name = path.join(root,'dist','extensions',file.replace(/\.css$/,''));
        return {frontend:serialize(read(name+'.min.css'),true),editor:editorBundle(read(name+'.scoped.min.css'))};
    });
    fs.writeFileSync(path.join(assets, 'uibms.wordpress.layout.min.css'), layout.frontend + contexts.map(c=>c.frontend).join(''));
    fs.writeFileSync(path.join(assets, 'uibms.wordpress.layout.editor.min.css'), layout.editor + contexts.map(c=>c.editor).join(''));
    fs.writeFileSync(path.join(destination, 'colors.json'), JSON.stringify(colors, null, 2) + '\n');
    fs.writeFileSync(path.join(destination, 'appearance.json'), JSON.stringify(appearance, null, 2) + '\n');
    // WP-12: project the existing maintained inventory and evidence levels;
    // never maintain a second handwritten block list or infer acceptance.
    const catalogue = JSON.parse(fs.readFileSync(path.join(root,'extensions/wordpress/catalogue.json'),'utf8'));
    const coverage = JSON.parse(fs.readFileSync(path.join(root,'extensions/wordpress/coverage.json'),'utf8'));
    assert.equal(catalogue.wordpress,coverage.wordpress);
    assert.deepEqual(Object.keys(catalogue.blocks).sort(),Object.keys(coverage.blocks).sort());
    const blockCatalogue = {wordpress:catalogue.wordpress,levels:coverage.levels,blocks:Object.fromEntries(
        Object.entries(catalogue.blocks).map(([name,entry])=>[name,{
            mode:entry.mode,detail:entry.detail,level:coverage.blocks[name].level,limits:coverage.blocks[name].limits
        }])
    )};
    fs.writeFileSync(path.join(destination,'block-catalogue.json'),JSON.stringify(blockCatalogue,null,2)+'\n');
    fs.copyFileSync(path.join(root, 'LICENSE'), path.join(destination, 'LICENSE'));
};
