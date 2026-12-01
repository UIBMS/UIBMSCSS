const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname,'..');
const {plan,length,nativeContext,actionPlan,hierarchy,nativePostRail,nativePostLayout,nativePostContent,contextAttributes}=require(path.join(root,'extensions/wordpress/theme/geometry-editor.js'));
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

const layoutText=[{name:'core/paragraph'}], layoutChild=[{name:'core/group'}];
const frameAttrs={style:{border:{radius:'64px',width:'2px',style:'solid'}}};
const frame=hierarchy('core/group',frameAttrs,layoutChild,{},schema);
assert.equal(frame.plan['padding-inline'],schema.surfaceInset);
assert.equal(frame.plan['--_uibms-wp-context-radius-0'],schema.imageRadius);
assert.deepEqual(frame.next,{radius:'var(--_uibms-wp-context-radius-0)',depth:1});
let context=frame.next;
for(let i=0;i<32;i++){
    const wrapper=hierarchy('core/group',{},layoutChild,{},schema,context);
    assert.deepEqual(wrapper.plan,{},'transparent wrappers do not own an inset');
    assert.deepEqual(wrapper.next,context,'transparent wrappers preserve the nearest owner');
    context=wrapper.next;
}
const leaf=hierarchy('core/column',{},layoutText,{},schema,context);
assert.equal(leaf.plan['border-radius'],context.radius);
assert.equal(leaf.plan['padding-inline-start'],schema.groupRail);
assert.equal(leaf.next.depth,2);
assert.equal(hierarchy('core/column',{style:{border:{radius:0}}},layoutText,{},schema,context).plan['--_uibms-wp-frame-radius'],'0px');
const zero=hierarchy('core/column',{style:{spacing:{padding:0}}},layoutText,{},schema,context);
assert.equal(zero.plan['--_uibms-wp-frame-inset'],'0px');
assert.equal(zero.plan['padding-inline-start'],undefined,'manual zero remains native');
const transparent=hierarchy('core/group',{...frameAttrs,style:{...frameAttrs.style,color:{background:'transparent'}}},layoutChild,{},schema);
assert.deepEqual(transparent,frame,'decoration cannot change the layout context');
assert.deepEqual(hierarchy('core/group',{},layoutChild,{},schema).next,{radius:schema.surfaceRadius,depth:0});
console.log('Recursive geometry: native owners, transparent wrappers, zero overrides and default context passed (JS).');

let deep=frame.next;
for(let i=0;i<32;i++){
    const owner=hierarchy('core/group',frameAttrs,layoutChild,{},schema,deep);
    assert.equal(owner.next.depth,deep.depth+1);
    assert.equal(owner.plan['--_uibms-wp-context-radius-'+deep.depth],schema.imageRadius);
    deep=owner.next;
}
const cover=hierarchy('core/cover',frameAttrs,layoutText,{},schema,frame.next);
assert.equal(cover.plan['padding-inline-start'],schema.groupRail);
const mediaText=hierarchy('core/media-text',frameAttrs,layoutText,{},schema,frame.next);
assert.equal(mediaText.plan['--_uibms-wp-media-text-rail'],schema.groupRail);
assert.equal(mediaText.plan['padding-inline-start'],undefined,'Media/Text grid does not own the text rail');
const mediaManual=hierarchy('core/media-text',{style:{...frameAttrs.style,spacing:{padding:0}}},layoutText,{},schema,frame.next);
assert.equal(mediaManual.plan['--_uibms-wp-media-text-rail'],undefined,'native manual root spacing remains authoritative');
console.log('Recursive owner depth, Cover and Media/Text content rails passed (JS).');

const inheritedRail={type:'constrained'};
assert.equal(nativePostRail({},inheritedRail),'var(--_uibms-wp-content-rail)');
assert.equal(nativePostRail({align:'wide'},inheritedRail),'var(--_uibms-wp-wide-rail)');
assert.equal(nativePostRail({style:{typography:{fontSize:'2rem'}}},inheritedRail),'var(--_uibms-wp-content-rail)');
for(const attrs of [{align:'full'},{align:'left'},{align:'right'},{width:'40%'},{style:{dimensions:{width:'0px'}}},{style:{dimensions:{maxWidth:'30rem'}}},{style:{layout:{selfStretch:'fixed'}}}]) {
    assert.equal(nativePostRail(attrs,inheritedRail),null);
}
for(const layout of [{type:'default'},{type:'constrained',contentSize:'20rem'},{type:'constrained',wideSize:'0px'}]) {
    assert.equal(nativePostRail({},layout),null);
}
assert.equal(nativePostRail({},inheritedRail,{maxWidth:'22rem'}),null);
assert.equal(nativePostRail({},inheritedRail,{maxInlineSize:'0px'}),null);
assert.deepEqual(nativePostLayout(null),inheritedRail);
assert.equal(nativePostLayout({layout:{type:'default'}},true),null);
assert.deepEqual(nativePostLayout({layout:{type:'constrained',contentSize:'24rem'}},true),{type:'constrained',contentSize:'24rem'});
assert.deepEqual(nativePostContent([{name:'core/group',innerBlocks:[{name:'core/post-content',attributes:{layout:{contentSize:'30ch'}}}]}]),{layout:{contentSize:'30ch'}});
console.log('Native post-only inherited rail, local width/flow and explicit author overrides passed (JS).');

const contextSource=JSON.parse(fs.readFileSync(path.join(root,'extensions/wordpress/generated/uibms-reference/appearance.json'),'utf8'));
const contextProfiles=Object.fromEntries(Object.entries(contextSource).filter(([axis])=>axis!=='site-layout').map(([axis,profile])=>[axis,{values:Object.keys(profile.options)}]));
assert.deepEqual(contextAttributes({density:'spacious',shape:'sharp',palette:'ocean',typography:'technical'},contextProfiles),
    {'data-density':'spacious','data-shape':'sharp','data-palette':'ocean','data-typography':'technical'});
assert.deepEqual(contextAttributes({density:'invalid',shape:['sharp'],palette:'ocean" onclick="alert(1)',material:'default','site-layout':'default',unknown:'value'},contextProfiles),{});
assert.deepEqual(contextAttributes(null,contextProfiles),{});
assert.deepEqual(contextAttributes({},contextProfiles),{});
for (const [axis,profile] of Object.entries(contextProfiles)) for (const value of profile.values)
    assert.deepEqual(contextAttributes({[axis]:value},contextProfiles),{['data-'+axis]:value});
console.log('Independent contextual profile allowlist and invalid-value inheritance passed (JS).');
