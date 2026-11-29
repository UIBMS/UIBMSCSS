const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const postcss = require('postcss');
const root = path.resolve(__dirname, '..');
const read = file => fs.readFileSync(path.join(root, file), 'utf8');
const dir = 'extensions/wordpress/generated/';
const native = postcss.parse(read('src/elements/buttons.css'));
const mapped = postcss.parse(read(dir + 'uibms.wordpress.css'));
let baseline, alias;
native.walkRules(rule => {
    if (!baseline && rule.selector.startsWith(':where(button, input:is(')) baseline = rule;
});
mapped.walkRules(rule => {
    if (!alias && rule.selector.replace(/\s+/g, '') === ':where(.wp-block-button__link:not(button,input))' &&
        rule.nodes.some(n => n.type === 'decl' && n.prop === '--_uibms-button-fill')) alias = rule;
});
const declarations = rule => rule.nodes.filter(n => n.type === 'decl').map(n => [n.prop,n.value.replace(/\s+/g,' '),!!n.important]);
assert.ok(baseline && alias, 'native and mapped button rules exist');
assert.deepEqual(declarations(alias), declarations(baseline), 'shared button declarations and GEO-002 are authoritative');
for (const name of ['uibms.wordpress.css','uibms.wordpress.min.css','uibms.wordpress.scoped.css','uibms.wordpress.scoped.min.css']) {
    const css = read(dir + name);
    const ast = postcss.parse(css);
    assert.ok(css.includes('.wp-block-button__link') && css.includes('.wp-block-buttons') && css.includes('.wp-block-table'));
    assert.ok(css.includes('prefers-reduced-motion') && css.includes('forced-colors'));
    assert.equal(css.includes('@scope'), name.includes('.scoped'));
    // No emitted outer rule may select ordinary host elements on its own.
    ast.walkRules(rule => {
        if (rule.selector.includes('&')) return;
        if (rule.selector.includes('.wp-block-')) return;
        // Generic source ancestor rules are retained only to own nested aliases.
        assert.ok(!rule.nodes.some(n => n.type === 'decl'), 'unmapped declarations: ' + rule.selector);
    });
}
for (const name of fs.readdirSync(path.join(root,'dist')).filter(n => /^uibms.*\.css$/.test(n))) {
    assert.ok(!read('dist/' + name).includes('.wp-block-'), 'core must not include WordPress: ' + name);
}
console.log('WordPress draft mapping, geometry declaration parity, scope and core isolation checks passed.');
