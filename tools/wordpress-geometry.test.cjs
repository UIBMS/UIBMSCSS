const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname,'..');
const {plan,length,nativeContext,actionPlan}=require(path.join(root,'extensions/wordpress/theme/geometry-editor.js'));
const schema=JSON.parse(fs.readFileSync(path.join(root,'extensions/wordpress/generated/uibms-reference/geometry.json'),'utf8'));
const fixtures=JSON.parse(fs.readFileSync(path.join(root,'tests/wordpress-geometry-fixtures.json'),'utf8'));
for(const f of fixtures) {
    const expected=Object.fromEntries(Object.entries(f.expected).map(([k,v])=>[k,v.startsWith('$')?schema[v.slice(1)]:v]));
    assert.deepEqual(plan(f.block,f.attrs||{},f.children||[],f.global||{},schema),expected,f.name);
}
for (const v of ['-1px','20%','calc(2rem + 4px)',{},null]) assert.equal(length(v),null);
console.log(fixtures.length+' native geometry input cases passed (JS).');

const native={
    schema,
    globals:{button:{border:{radius:'99px',width:'8px'}}},
    colors:{states:{hover:'source-hover',active:'source-active'},presets:{}},
    nativePreview:{
        id:7,
        baseStyles:{elements:{button:{border:{radius:'var(--radius)',width:'var(--border-width)',style:'solid'},spacing:{padding:schema.buttonPadding}}}},
        basePalette:{theme:[{slug:'base',color:'#123456'}],default:[{slug:'black',color:'#000000'}]}
    }
};
assert.equal(nativeContext(native,null).globals.button.border.radius,'99px','saved fallback until native entity resolves');
const edits={styles:{elements:{button:{border:{radius:'18px',width:'2px'}}},blocks:{
    'core/button':{border:{radius:'24px'},color:{background:'var:preset|color|brand'}},
    'core/group':{border:{radius:'32px',width:'2px',style:'solid'},color:{background:'#eeeeee'}},
    'core/image':{border:{radius:'6px'}}
}},settings:{color:{palette:{theme:[{slug:'brand',color:'#245f9e'}]}}}};
const edited=nativeContext(native,edits);
assert.deepEqual(edited.globals.button.border,{radius:'24px',width:'2px',style:'solid'});
assert.deepEqual(plan('core/button',{},[],edited.globals,schema),{'--_uibms-wp-button-radius':'24px','--_uibms-wp-button-border':'2px'});
assert.equal(plan('core/button',{style:{border:{radius:'0px'}}},[],edited.globals,schema)['--_uibms-wp-button-radius'],'0px');
assert.equal(edited.colors.presets.base,undefined,'native palette snapshot replaces base theme slots');
assert.equal(edited.colors.presets.black,'#000000');
assert.equal(actionPlan({},edited.colors)['--_uibms-wp-action-fill'],'var(--wp--preset--color--brand)');
const reset=nativeContext(native,{styles:{},settings:{}});
assert.equal(reset.globals.button.border.radius,'var(--radius)','unsaved reset restores base rather than saved snapshot');
assert.deepEqual(plan('core/button',{},[],reset.globals,schema),{});
assert.equal(reset.colors.presets.base,'#123456');
assert.equal(reset.colors.blockFill,null);
assert.deepEqual(nativeContext(native,{styles:{blocks:{'core/button':{border:{radius:0,width:0}}}},settings:{}}).globals.button.border,{radius:0,width:0,style:'solid'});
assert.deepEqual(nativeContext(native,{styles:{},settings:{}}).globals.image,{});
assert.equal(native.globals.button.border.radius,'99px','saved config remains immutable');
console.log('Native edited Global Styles context, inheritance, preset replacement and reset passed (JS).');
