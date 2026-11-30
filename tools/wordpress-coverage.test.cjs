/* Coverage claims must match the installed catalogue and named evidence files.
   A plan row is not a pass: exact-revision run logs establish results. */
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const root=path.resolve(__dirname,'..');
const read=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8'));
const c=read('extensions/wordpress/catalogue.json'), m=read('extensions/wordpress/coverage.json');
assert.equal(m.wordpress,c.wordpress);
assert.equal(Object.keys(m.blocks).length,106);
assert.deepEqual(Object.keys(m.blocks).sort(),Object.keys(c.blocks).sort());
const counts={};
for(const [name,row] of Object.entries(m.blocks)) {
    assert.equal(row.mode,c.blocks[name].mode,name);
    assert.deepEqual(row.selectors,c.blocks[name].selectors||[],name);
    assert.equal(row.owner,c.blocks[name].detail,name);
    assert.ok(Object.hasOwn(m.levels,row.level),name);
    assert.ok(row.properties.length&&row.evidence.length&&row.limits&&row.overrideReset&&row.contexts,name);
    for(const file of row.evidence)
        assert.ok(fs.existsSync(path.join(root,file.endsWith('.cjs')?'tools':'tests',file)),name+' '+file);
    if(row.level==='metadata-only'||row.level==='native-exclusion')
        assert.deepEqual(row.evidence,['wordpress-inventory.php','wordpress.test.cjs'],name);
    counts[row.level]=(counts[row.level]||0)+1;
}
console.log('Coverage matrix: all 106 shipped blocks classified; planned evidence levels:',JSON.stringify(counts));
