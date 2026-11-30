const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname,'..');
const {plan,length}=require(path.join(root,'extensions/wordpress/theme/geometry-editor.js'));
const schema=JSON.parse(fs.readFileSync(path.join(root,'extensions/wordpress/generated/uibms-reference/geometry.json'),'utf8'));
const fixtures=JSON.parse(fs.readFileSync(path.join(root,'tests/wordpress-geometry-fixtures.json'),'utf8'));
for(const f of fixtures) {
    const expected=Object.fromEntries(Object.entries(f.expected).map(([k,v])=>[k,v.startsWith('$')?schema[v.slice(1)]:v]));
    assert.deepEqual(plan(f.block,f.attrs||{},f.children||[],f.global||{},schema),expected,f.name);
}
for (const v of ['-1px','20%','calc(2rem + 4px)',{},null]) assert.equal(length(v),null);
console.log(fixtures.length+' native geometry input cases passed (JS).');
