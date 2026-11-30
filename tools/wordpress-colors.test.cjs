const assert = require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const root=path.resolve(__dirname,'..');
const {actionPlan,colorLiteral,colorValue}=require(path.join(root,'extensions/wordpress/theme/geometry-editor.js'));
const schema=JSON.parse(fs.readFileSync(path.join(root,'extensions/wordpress/generated/uibms-reference/colors.json'),'utf8'));
const fixtures=JSON.parse(fs.readFileSync(path.join(root,'tests/wordpress-colors-fixtures.json'),'utf8'));
for(const f of fixtures) {
    const expected=Object.fromEntries(Object.entries(f.expected).map(([k,v])=>[k,v.startsWith('$')?schema.states[v.slice(1)]:v]));
    const config={presets:f.presets||{},states:schema.states,...f.config};
    assert.deepEqual(actionPlan(f.attrs||{},config),expected,f.name);
}
assert.equal(colorLiteral('#AbC'),'#abc');
assert.equal(colorLiteral('#aabbccff',true),'#aabbccff');
assert.equal(colorLiteral('#aabbcc80',true),null);
assert.equal(colorLiteral('transparent',true),null);
assert.equal(colorLiteral('transparent'),'transparent');
assert.equal(colorValue('var:preset|color|custom-blue',{'custom-blue':'#123456'},true),'var(--wp--preset--color--custom-blue)');
for(const v of ['red; color:blue','url(https://example.invalid)','var(--other)','rgb(1 2 3);}',{},null]) assert.equal(colorLiteral(v),null);
console.log(fixtures.length+' native action color input cases passed (JS).');
