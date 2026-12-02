/* Assert the generated theme is a reproducible bridge, not a CSS fork. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const postcss = require('postcss');
const root = path.resolve(__dirname, '..');
const dir = path.join(root,'extensions/wordpress/generated/uibms-reference');
const read = file => fs.readFileSync(path.join(dir,file),'utf8');
const theme = JSON.parse(read('theme.json'));
const native = postcss.parse(fs.readFileSync(path.join(root,'src/elements/buttons.css'),'utf8'));
let base;
native.walkRules(rule => {
    if (!base && rule.selector.startsWith(':where(button, input:is(') &&
        rule.nodes.some(n => n.type === 'decl' && n.prop === 'padding')) {
        base = Object.fromEntries(rule.nodes.filter(n => n.type === 'decl').map(n => [n.prop,n.value]));
    }
});
const button = theme.styles.elements.button;
assert.equal(theme.version,3);
const source = name => postcss.parse(fs.readFileSync(path.join(root,'src',name),'utf8'));
const typography = source('elements/typography.css');
const tokens = source('tokens/typography.css');
const profilesSource = source('profiles/typography.css');
const media = source('elements/media.css');
const technical = source('elements/technical.css');
function typeValue(ast, selector, property) {
    const matches=[];
    ast.walkRules(rule => {
        if(rule.selector===selector) matches.push(...rule.nodes.filter(n=>n.type==='decl'&&n.prop===property));
    });
    assert.equal(matches.length,1,selector+' '+property);
    return matches[0].value;
}
for(let n=1;n<=6;n++) {
    assert.equal(theme.styles.elements['h'+n].typography.fontSize,typeValue(typography,':where(h'+n+')','font-size'));
}
assert.equal(theme.styles.elements.heading.typography.lineHeight,typeValue(typography,':where(h1, h2, h3, h4, h5, h6)','line-height'));
assert.equal(theme.styles.elements.heading.typography.fontWeight,typeValue(typography,':where(h1, h2, h3, h4, h5, h6)','font-weight'));
assert.equal(theme.styles.elements.caption.typography.fontSize,typeValue(media,':where(figcaption)','font-size'));
const fontFamilies=Object.fromEntries(theme.settings.typography.fontFamilies.map(f=>[f.slug,f.fontFamily]));
assert.equal(fontFamilies['uibms-system'],typeValue(tokens,':where(:root)','--font-family'));
assert.equal(fontFamilies['uibms-serif'],typeValue(profilesSource,'&:where([data-typography="editorial"])','--font-family'));
assert.equal(fontFamilies['uibms-mono'],typeValue(tokens,':where(:root)','--font-family-mono'));
const fontSizes=Object.fromEntries(theme.settings.typography.fontSizes.map(f=>[f.slug,f]));
assert.equal(fontSizes['uibms-text'].size,typeValue(tokens,':where(:root)','--font-size'));
for(const [slug,heading] of [['uibms-fluid-heading','h2'],['uibms-fluid-display','h1']]) {
    assert.equal('calc('+fontSizes[slug].size+' * var(--heading-scale, 1))',theme.styles.elements[heading].typography.fontSize);
    assert.equal(fontSizes[slug].fluid,false);
}
for(const level of [3,4,5,6]) {
    const preset=fontSizes['uibms-heading-'+level];
    assert.equal('calc('+preset.size+' * var(--heading-scale, 1))',theme.styles.elements['h'+level].typography.fontSize);
    assert.equal(preset.fluid,false);
}
assert.equal(theme.styles.typography.fontWeight,'400');
assert.equal(theme.styles.typography.letterSpacing,'normal');
assert.ok(!theme.styles.elements.heading.typography.fontFamily,'headings inherit the native family unless explicitly authored');
for(const name of ['core/code','core/preformatted']) {
    assert.equal(theme.styles.blocks[name].typography.fontFamily,typeValue(technical,':where(code, pre, kbd, samp)','font-family'));
    assert.equal(theme.styles.blocks[name].typography.fontSize,typeValue(technical,':where(code, pre, kbd, samp)','font-size'));
}
assert.equal(theme.settings.typography.lineHeight,true);
assert.equal(theme.styles.typography.fontSize,'var(--font-size)');
assert.equal(theme.styles.typography.fontFamily,'var(--font-family)');
assert.equal(theme.styles.typography.lineHeight,'var(--line-height)');
assert.equal(theme.settings.layout.contentSize, '70ch');
assert.equal(theme.settings.layout.wideSize, '80rem');
assert.equal(theme.settings.custom.uibms.siteWidth, '90rem');
assert.ok(theme.settings.spacing.units.includes('ch'));
const patterns = source('layouts/patterns.css');
// The independent core container width is not used as the theme's wide rail.
assert.equal(theme.settings.layout.wideSize,JSON.parse(fs.readFileSync(path.join(root,'extensions/wordpress/theme/theme.base.json'),'utf8')).settings.layout.wideSize);
assert.equal(theme.styles.spacing.padding.left,typeValue(patterns,':where(.container)','padding-inline'));
assert.equal(theme.styles.spacing.padding.right,typeValue(patterns,':where(.container)','padding-inline'));
assert.equal(theme.styles.spacing.blockGap,typeValue(patterns,'&:where(.stack:not(.grid, .flex, .cluster, .sidebar, .split))','gap'));
assert.equal(theme.settings.spacing.customSpacingSize,true);
assert.equal(theme.settings.spacing.padding,true);
assert.equal(theme.settings.spacing.margin,true);
const layoutCSS=postcss.parse(read('assets/css/uibms.wordpress.layout.min.css'));
const layoutEditorCSS=postcss.parse(read('assets/css/uibms.wordpress.layout.editor.min.css'));
const normalize=ast=>ast.toString().replace(/\s+/g,'');
// The layout prefix is unchanged; the appended optional profile layers
// must equal the existing distribution's maintained generated extensions.
const layoutNodes=layoutCSS.nodes.filter(n=>n.type!=='comment'&&!(n.type==='atrule'&&n.name==='layer'));
const editorNodes=layoutEditorCSS.nodes.filter(n=>n.type!=='comment'&&!(n.type==='atrule'&&n.name==='layer'));
const contextFiles=[...['ocean','gold','forest','bordeaux','slate','royal','terracotta'].map(n=>'palettes/'+n), 'profiles/effects-fluid','profiles/effects-dynamic'];
const contextLayers=(ast)=>ast.nodes.filter(n=>n.type==='atrule'&&n.name==='layer').map(normalize);
const contexts=(editor)=>contextFiles.flatMap(file=>{
    const ast=postcss.parse(fs.readFileSync(path.join(root,'dist/extensions',file+(editor?'.scoped':'')+'.min.css'),'utf8'));
    if(editor)ast.walkAtRules('scope',rule=>{
        assert.ok(rule.params.includes('[data-uibms]'));
        rule.params='(:where(.editor-styles-wrapper:not(.editor-styles-wrapper .editor-styles-wrapper)))';
    });
    return contextLayers(ast);
});
assert.deepEqual(contextLayers(layoutCSS),contexts(false));
assert.deepEqual(contextLayers(layoutEditorCSS),contexts(true));
const properties=layoutNodes.filter(n=>n.type==='atrule'&&n.name==='property');
assert.equal(properties.length,2);
assert.deepEqual(properties.map(n=>n.params),['--_uibms-wp-content-rail','--_uibms-wp-wide-rail']);
assert.deepEqual(editorNodes.slice(0,2).map(normalize),properties.map(normalize));
assert.equal(editorNodes.length,3);
const editorScope=editorNodes[2];
assert.equal(editorScope.name,'scope');
assert.ok(editorScope.params.includes('.editor-styles-wrapper'));
const expectedLayout=layoutNodes.filter(n=>!properties.includes(n)).filter(n=>n.selector!==':where(body.admin-bar)').map(n=>{
    const c=n.clone();
    if(c.selector===':where(body)')c.selector=':scope';
    else if(c.selector===':where(.wp-site-blocks)')c.selector=':where(.wp-site-blocks), .block-editor-block-list__layout.is-root-container:not(.alignwide, .alignleft, .alignright)';
    return normalize(c);
});
assert.deepEqual(expectedLayout,editorScope.nodes.map(normalize));
const shell=layoutNodes.find(n=>n.selector===':where(.wp-site-blocks)');
assert.ok(shell.nodes.some(n=>n.prop==='max-inline-size'&&n.value.includes('--_uibms-wp-shell-max')&&n.value.includes('--_uibms-wp-shell-gap')));
assert.ok(layoutCSS.toString().includes('100svh'));
assert.ok(!layoutCSS.toString().includes('100vw'));
const columnMinimum=typeValue(patterns,'&:where(.grid:not(.flex, .stack, .cluster, .sidebar, .split))','grid-template-columns').match(/min\(100%, [0-9.]+rem\)/)[0].replace(/\s+/g,'');
let minFound=0,wrapFound=0;
layoutCSS.walkDecls(d=>{
    if(d.important) {
        assert.equal(d.prop,'flex-wrap');
        assert.equal(d.value,'wrap');
        assert.ok(d.parent.selector.includes('.is-not-stacked-on-mobile'));
        assert.ok(d.parent.selector.includes('flex-basis'));
        wrapFound++;
    }
    if(d.prop==='min-inline-size'&&d.parent.selector.includes('flex-basis')){
        assert.equal(d.value.replace(/\s+/g,''),columnMinimum);minFound++;
    }
});
assert.equal(minFound,1);
assert.equal(wrapFound,1);
// WP-06: one native Navigation per reusable header, no duplicated menu
// markup, native alignwide rows and shared geometry projection.
const headerParts=theme.templateParts.filter(p=>p.area==='header');
assert.deepEqual(headerParts.map(p=>p.name),['header','header-centered','header-split','header-multilevel','header-vertical','header-minimal']);
for(const part of headerParts) {
    const file='parts/'+part.name+'.html',markup=read(file);
    assert.equal(markup,fs.readFileSync(path.join(root,'extensions/wordpress/theme',file),'utf8'));
    assert.equal((markup.match(/<!-- wp:navigation /g)||[]).length,1);
    assert.equal((markup.match(/<!-- wp:site-logo(?: |\/)/g)||[]).length,1);
    assert.ok(markup.includes('"className":"uibms-site-header"'));
    assert.ok(markup.includes('"align":"full"'));
    assert.ok(markup.includes('"align":"wide"'));
    assert.ok(!markup.includes('is-style-uibms-header-')&&!markup.includes('wp:navigation-link'));
    assert.ok(markup.includes(part.name==='header-minimal'?'"overlayMenu":"always"':'"overlayMenu":"mobile"'));
}
for(const name of ['index','page','single','uibms-sections']) {
    assert.ok(read('templates/'+name+'.html').includes('"slug":"header","tagName":"header","align":"full"'));
}
assert.ok(!read('templates/uibms-canvas.html').includes('wp:template-part'));
const footerParts=theme.templateParts.filter(p=>p.area==='footer');
assert.deepEqual(footerParts.map(p=>p.name),['footer','footer-centered','footer-columns']);
for(const part of footerParts) {
    const file='parts/'+part.name+'.html',markup=read(file);
    assert.equal(markup,fs.readFileSync(path.join(root,'extensions/wordpress/theme',file),'utf8'));
    assert.ok(markup.includes('"className":"uibms-site-footer"'));
    assert.ok(markup.includes('"align":"full"') && markup.includes('"align":"wide"'));
    assert.equal((markup.match(/<!-- wp:site-title /g)||[]).length,1);
    assert.equal((markup.match(/<!-- wp:paragraph -->/g)||[]).length,1);
    assert.ok(!markup.includes('wp:navigation-link'));
}
for(const name of ['index','page','single','uibms-sections']) {
    assert.ok(read('templates/'+name+'.html').includes('"slug":"footer","tagName":"footer","align":"full"'));
}
// WP-17: the common native catalogue owns discovery, not each view.
const nativeCatalogue=read('templates.php');
assert.ok(nativeCatalogue.includes('function uibms_reference_builder_catalogue()'));
assert.ok(nativeCatalogue.includes("array( 'header', 'footer' )"));
assert.ok(nativeCatalogue.includes("get_block_templates( array( 'area' => $area ), 'wp_template_part' )"));
assert.ok(nativeCatalogue.includes("$area === $item->area && $theme === $item->theme"));
assert.ok(read('footers.php').includes("$catalogue['parts']['footer']"));
assert.ok(read('footers.php').includes("$catalogue['blocks'][ $slug ]"));
assert.ok(!read('footers.php').includes('get_block_templates('));
assert.ok(!/wp_insert_post|update_option|wp_update_post/.test(read('footers.php')));
assert.ok(read('functions.php').includes("'/footers.php'"));
const drawerSource=postcss.parse(fs.readFileSync(path.join(root,'extensions/engines/components/drawer.css'),'utf8'));
const drawer=drawerSource.nodes.find(n=>n.selector==='dialog.drawer');
const nativeDrawer=layoutNodes.find(n=>n.selector==='.uibms-site-header .wp-block-navigation .wp-block-navigation__responsive-container.is-menu-open');
for(const prop of ['--_uibms-drawer-padding','--_uibms-drawer-radius','--_uibms-drawer-side-radius','inline-size','padding-inline-start','border-start-start-radius']) {
    assert.equal(normalize(nativeDrawer.nodes.find(n=>n.prop===prop)),normalize(drawer.nodes.find(n=>n.prop===prop)));
}
assert.ok(read('headers.php').includes("register_block_style( 'core/navigation'"));
assert.ok(read('headers.php').includes("$catalogue['parts']['header']"));
assert.ok(read('headers.php').includes("$catalogue['blocks'][ $slug ]"));
assert.ok(!read('headers.php').includes('get_block_templates('));
assert.ok(!/wp_insert_post|update_option|wp_update_post/.test(read('headers.php')));
assert.ok(read('functions.php').includes("'/headers.php'"));

for(const name of ['page','single']) assert.ok(read('templates/'+name+'.html').includes('wp:post-content {"align":"full","layout":{"type":"constrained"}}'));
assert.equal(theme.settings.useRootPaddingAwareAlignments, true);
assert.equal(theme.styles.spacing.padding.left, 'var(--space)');
assert.equal(theme.styles.spacing.padding.right, 'var(--space)');
const pagination = postcss.parse(fs.readFileSync(path.join(root,'extensions/engines/components/pagination.css'),'utf8'));
let pageLink, pageItem;
pagination.walkRules(rule => {
    const decls = Object.fromEntries(rule.nodes.filter(n => n.type === 'decl').map(n => [n.prop,n.value]));
    if (rule.selector === '& > :where(ul) > :where(li) > :where(:is(a[href],button,span))') pageLink = decls;
    if (rule.selector === '& > :where(ul) > :where(li)') pageItem = decls;
});
assert.ok(pageLink && pageItem);
for (const name of ['core/query-pagination', 'core/comments-pagination']) {
    assert.equal(theme.styles.blocks[name].elements.link.color.text, pageLink.color);
    assert.equal(theme.styles.blocks[name].elements.link.typography.textDecoration, pageLink['text-decoration']);
}
const preview = postcss.parse(theme.styles.css);
preview.walkRules(rule => {
    const componentSelectors = [
        '.wp-block-table :is(td,th)',
        '.wp-block-accordion-heading__toggle:not([hidden])',
        '.wp-block-accordion-heading__toggle:hover .wp-block-accordion-heading__toggle-title'
    ];
    assert.ok(rule.selector.includes('[data-type="core/query-pagination-numbers"]') || rule.selector.includes('.wp-block-search__') || rule.selector.includes('--_uibms-wp-media-radius') || componentSelectors.includes(rule.selector));
});
assert.equal(preview.nodes[0].nodes[0].value, pageItem.margin);
assert.equal(preview.nodes[1].nodes[0].value, pageLink['text-decoration']);
assert.ok(theme.styles.css.includes('min-inline-size:min(100%, var(--target-size))'));
assert.ok(theme.styles.css.includes('.wp-block-search__inside-wrapper:focus-within'));
let compositeRadiusCount=0;
preview.walkDecls(d=>{
    if (!d.important) return;
    assert.equal(d.prop,'border-radius');
    assert.equal(d.parent.selector,'.wp-block-search__button-inside[style*="--_uibms-wp-search-radius:"] .wp-block-search__inside-wrapper');
    assert.ok(d.value.includes('--_uibms-wp-search-radius')&&d.value.includes('--_uibms-wp-search-border'));
    compositeRadiusCount++;
});
assert.equal(compositeRadiusCount,1);
assert.equal(theme.styles.color.background,'var(--color-background)');
assert.equal(theme.styles.spacing.blockGap,'var(--space)');
assert.equal(button.border.radius,base['border-radius']);
const geometry = JSON.parse(read('geometry.json'));
assert.equal(geometry.surfaceRadius,typeValue(source('styles/surfaces.css'),':where(.card:not(.panel), .panel:not(.card))','--_uibms-surface-radius'));
const expectedRail=base['padding-inline']
    .replaceAll('var(--radius)', 'var(--_uibms-wp-button-radius, var(--radius))')
    .replaceAll('var(--border-width)', 'var(--_uibms-wp-button-border, var(--border-width))');
assert.equal(button.spacing.padding.left,expectedRail);
assert.equal(button.spacing.padding.right,expectedRail);
assert.equal(geometry.buttonRail,expectedRail);
assert.equal(geometry.version,1);
assert.ok(geometry.groupRail.includes('--_uibms-wp-frame-radius'));
assert.ok(geometry.imageRadius.includes('--_uibms-wp-frame-inset'));
assert.ok(theme.styles.css.includes(' > .wp-block-video video{border-radius:var(--_uibms-wp-media-radius);}'));
assert.ok(theme.styles.css.includes(' > :where(.wp-block-image,.wp-block-video){margin-block:0;margin-inline:0;}'));
assert.equal(geometry.listRail,'calc('+geometry.groupRail+' + '+typeValue(source('elements/lists.css'),':where(ul, ol)','padding-inline-start')+')');
assert.ok(theme.styles.css.includes('.wp-block-table :is(td,th){padding:'+typeValue(source('elements/tables.css'),':where(th, td)','padding')+';}'));
assert.ok(theme.styles.css.includes('.wp-block-accordion-heading__toggle:not([hidden]){min-block-size:'+typeValue(source('elements/disclosure.css'),':where(summary)','min-block-size')));
assert.ok(theme.styles.css.includes('.wp-block-accordion-heading__toggle:hover .wp-block-accordion-heading__toggle-title{text-decoration:inherit;}'));
assert.deepEqual(theme.styles.blocks['core/button'].variations.outline.spacing.padding,button.spacing.padding);
assert.equal(button.typography.fontWeight,base['font-weight']);
assert.ok(button[':hover'].color.background.includes('--_uibms-hover-strength'));
assert.ok(button[':active'].color.background.includes('--_uibms-press-strength'));
assert.equal(read('assets/css/uibms.min.css'),fs.readFileSync(path.join(root,'dist/uibms.min.css'),'utf8'));
assert.equal(read('assets/css/uibms.wordpress.min.css'),fs.readFileSync(path.join(dir,'../uibms.wordpress.min.css'),'utf8'));
for (const name of ['uibms.editor.min.css','uibms.wordpress.editor.min.css']) {
    const ast = postcss.parse(read('assets/css/'+name));
    let scopes=0;
    ast.walkAtRules('scope',rule => { assert.ok(rule.params.includes('.editor-styles-wrapper')); scopes++; });
    assert.ok(scopes > 0);
    ast.walkRules(rule => {
        if (rule.parent.type === 'atrule' && rule.parent.name === 'keyframes') return;
        let parent=rule.parent, scoped=false;
        while(parent) { if(parent.type==='atrule'&&parent.name==='scope') scoped=true; parent=parent.parent; }
        assert.ok(scoped, 'Editor styling must remain inside canvas: '+rule.selector);
    });
}
for (const file of ['style.css','functions.php','templates/index.html','templates/page.html','templates/single.html','parts/header.html','parts/footer.html','LICENSE']) {
    assert.ok(read(file).length > 0, file);
}
assert.ok(!fs.existsSync(path.join(dir,'theme.base.json')));
assert.match(read('functions.php'),/enqueue_block_assets/);
const schema = JSON.parse(read('appearance.json'));
const {profiles} = require(path.join(root,'website/src/lib/config.mjs'));
assert.equal(Object.keys(schema).length,9);
const siteLayout=schema['site-layout'];
assert.equal(siteLayout.default,'fluid');
assert.deepEqual(Object.keys(siteLayout.options),['fluid','contained','boxed']);
assert.ok(siteLayout.options.contained.frontend.includes('var(--wp--custom--uibms--site-width, 100%)'));
assert.ok(siteLayout.options.boxed.frontend.includes('--_uibms-wp-shell-gap:var(--space)'));
for(const option of Object.values(siteLayout.options)) {
    assert.ok(option.frontend.startsWith('@layer configuration{:where(:root)'));
    assert.ok(option.editor.includes('.editor-styles-wrapper'));
    for(const mode of ['frontend','editor']) postcss.parse(option[mode]).walkDecls(d=>assert.ok(['--_uibms-wp-shell-max','--_uibms-wp-shell-gap'].includes(d.prop)&&!d.important));
}
for (const profile of profiles.filter(p=>p.key!=='material')) {
    const entry = schema[profile.key];
    assert.equal(entry.default, profile.default);
    assert.ok(entry.options[entry.default]);
    for (const [value, css] of Object.entries(entry.options)) {
        assert.ok(profile.values.includes(value));
        for (const mode of ['frontend','editor']) {
            const ast = postcss.parse(css[mode]);
            assert.ok(ast.nodes.every(n=>n.type==='atrule'&&n.name==='layer'&&n.params==='configuration'));
            ast.walkRules(rule => {
                assert.ok(rule.selector.startsWith(mode==='frontend'?':where(:root:':':where(.editor-styles-wrapper'));
                const guard=':not('+Object.keys(entry.options).map(value=>'[data-'+profile.key+'="'+value+'"]').join(',')+')';
                assert.ok(rule.selector.replace(/\s+/g,'').includes(guard),rule.selector);
            });
            ast.walkDecls(d=>assert.ok(!d.important));
        }
    }
}
assert.equal(Object.keys(schema.palette.options).length,9);
const colors=JSON.parse(read('colors.json'));
assert.equal(colors.version,1);
assert.deepEqual(Object.keys(colors.profiles),Object.keys(schema.palette.options));
assert.deepEqual(theme.settings.color.palette,colors.profiles[schema.palette.default].presets);
assert.equal(theme.settings.color.customGradient,true);
const expectedSlugs=colors.roles.flatMap(role=>['uibms-light-'+role,'uibms-dark-'+role]).sort();
for(const [palette,p] of Object.entries(colors.profiles)) {
    assert.deepEqual(p.presets.map(c=>c.slug).sort(),expectedSlugs);
    assert.ok(p.presets.every(c=>/^#[0-9a-f]{6}$/.test(c.color)));
    assert.equal(p.presets.find(c=>c.slug==='uibms-light-background').color,'#ffffff');
    assert.equal(p.presets.find(c=>c.slug==='uibms-light-surface').color,'#ffffff');
    assert.deepEqual(Object.keys(p.expressions),colors.roles);
}
assert.equal(colors.states.hover,button[':hover'].color.background);
assert.equal(colors.states.active,button[':active'].color.background);
assert.ok(colors.states.hover.includes('--_uibms-wp-action-fill'));
assert.ok(colors.states.active.includes('--_uibms-wp-action-fill'));
assert.notEqual(colors.profiles.ocean.presets.find(c=>c.slug==='uibms-light-accent').color,colors.profiles.natural.presets.find(c=>c.slug==='uibms-light-accent').color);
assert.ok(read('colors.php').includes('wp_theme_json_data_theme'));
assert.ok(schema.density.options.auto.frontend.includes('pointer: coarse'));
assert.ok(schema.effects.options.none.editor.includes('--signature-time:0ms'));
assert.ok(schema.typography.options.editorial.frontend.includes('Georgia'));
assert.equal(schema.material,undefined,'optional physical renderer is not falsely advertised as a supported native profile');
assert.deepEqual(Object.keys(schema).filter(k=>schema[k].customFields).sort(),['border','density','palette','shadow','shape']);
assert.deepEqual(Object.values(schema.density.customFields).map(f=>f.token),['--space']);
assert.deepEqual(Object.values(schema.shape.customFields).map(f=>f.token),['--radius']);
assert.deepEqual(Object.values(schema.border.customFields).map(f=>f.token),['--border-intensity','--border-subtle-intensity']);
assert.deepEqual(Object.values(schema.shadow.customFields).map(f=>f.token),['--_uibms-shadow-scale']);
assert.deepEqual(Object.keys(schema.palette.customFields).slice(1).sort(),expectedSlugs);
assert.deepEqual(schema.palette.customFields.base.choices,Object.keys(colors.profiles));
assert.ok(read('presets.php').includes('uibms_reference_preset_library'));
assert.ok(read('appearance.php').includes('Material: Default (native surfaces)'));
assert.ok(!read('functions.php').includes('material.mjs'));
assert.ok(read('appearance.php').includes('register_setting'));
const builderCSS=postcss.parse(read('assets/css/uibms-builder.css'));
builderCSS.walkRules(rule=>assert.ok(rule.selector.split(/,(?![^()]*\))/).every(s=>/^\s*(?:#uibms-theme-builder|\.uibms-builder-)/.test(s)),'admin-only selector: '+rule.selector));
assert.ok(!read('functions.php').includes('uibms-builder'),'no frontend builder asset enqueue');
assert.match(read('appearance.php'),/admin_enqueue_scripts/);
assert.match(read('appearance.php'),/uibms_reference_render_appearance_record/);
assert.match(read('appearance.php'),/wp_verify_nonce/);
assert.match(read('appearance.php'),/DONOTCACHEPAGE/);
assert.match(read('appearance.php'),/sandbox="allow-same-origin"/);
assert.ok(!read('appearance.php').includes('sandbox="allow-same-origin allow-scripts"'));
new (require('node:vm').Script)(read('assets/js/uibms-builder.js'));
for(const file of ['assets/css/uibms-builder.css','assets/js/uibms-builder.js']) {
    assert.equal(read(file),fs.readFileSync(path.join(root,'extensions/wordpress/theme',file),'utf8'));
}
// WP-A01: the installed admin consumes the exact existing optional splitter.
for(const [target,source] of [
    ['assets/css/split-workspace.css','split-workspace.css'],
    ['assets/js/split-workspace.mjs','split-workspace.mjs']
]){
    assert.equal(read(target),fs.readFileSync(path.join(root,'extensions/engines/dashboard',source),'utf8'));
}
for(const axis of ['density','shape','border','shadow','typography','effects']){
    for(const option of Object.values(schema[axis].options)){
        const actual={};
        postcss.parse(option.frontend).walkDecls(decl=>{
            if(!Object.hasOwn(option.preview,decl.prop))return;
            for(let parent=decl.parent;parent;parent=parent.parent)if(parent.type==='atrule'&&parent.name==='media')return;
            actual[decl.prop]=decl.value;
        });
        assert.deepEqual(option.preview,actual);
        assert.ok(Object.keys(actual).length,axis);
    }
}
const modernBuilder=read('builder.php');
assert.ok(modernBuilder.includes("check_ajax_referer( 'uibms_reference_builder'"));
assert.ok(modernBuilder.includes("current_user_can( 'manage_options' )"));
assert.ok(modernBuilder.includes('uibms_reference_appearance_update( $input, $stored,'));
assert.ok(modernBuilder.includes('hash_equals( uibms_reference_appearance_revision'));
assert.ok(modernBuilder.includes('class="split-workspace uibms-builder-split"'));
assert.equal((modernBuilder.match(/uibms_reference_builder_catalogue\(\)/g)||[]).length,1);
assert.ok(read('assets/js/uibms-builder.js').includes('mountSplitWorkspace'));
console.log('Reference theme generation, token parity, editor scope, appearance schema and packaging checks passed.');

/* Native page-building templates keep the ordinary templates untouched.
   One native post-content owner; section alignment and inner width remain
   native, and the zero gap is an editable local page-template choice. */
assert.deepEqual(theme.customTemplates.map(t=>[t.name,t.postTypes]),[
    ['uibms-sections',['page']],['uibms-canvas',['page']],
    ['uibms-full-width',['page']],['uibms-sidebar-start',['page']],['uibms-sidebar-end',['page']],['uibms-sidebar-dual',['page']],
    ['uibms-post-text',['post']]
]);
for(const slug of ['uibms-sections','uibms-canvas']){
    const markup=read('templates/'+slug+'.html');
    const matches=[...markup.matchAll(/<!-- wp:post-content (\{[^\n]+\}) \/-->/g)];
    assert.equal(matches.length,1,slug);
    const attrs=JSON.parse(matches[0][1]);
    assert.deepEqual(attrs,{tagName:'main',align:'full',style:{spacing:{blockGap:'0px'}},layout:{type:'constrained'}});
    assert.ok(!markup.includes('wp:post-title'),slug);
    assert.equal((markup.match(/wp:template-part /g)||[]).length,slug==='uibms-sections'?2:0);
}
assert.ok(read('templates/page.html').includes('wp:post-title'),'ordinary page title is unchanged');
assert.ok(read('sections.php').includes("add_filter( 'get_block_type_variations'"));
assert.ok(!read('sections.php').includes('register_block_type('),'native variations must not require a separate saved block');
console.log('Native full-width page templates and Group variation boundaries passed.');

/* WP-08: retain native resolution and the native page-content owner. */
for(const name of ['uibms-full-width','uibms-sidebar-start','uibms-sidebar-end','uibms-sidebar-dual','home','archive','search','404']){
    const file='templates/'+name+'.html',markup=read(file);
    assert.equal(markup,fs.readFileSync(path.join(root,'extensions/wordpress/theme',file),'utf8'));
    assert.equal((markup.match(/wp:template-part /g)||[]).length,2,name);
    assert.equal((markup.match(/<main /g)||[]).length,1,name);
    if(name.startsWith('uibms-')){
        assert.equal((markup.match(/wp:post-content /g)||[]).length,1,name);
        assert.equal((markup.match(/wp:post-title /g)||[]).length,1,name);
        assert.equal((markup.match(/<aside /g)||[]).length,name.endsWith('dual')?2:name.includes('sidebar')?1:0,name);
    }
    if(['home','archive','search'].includes(name))assert.ok(markup.includes('"inherit":true'),name);
}
assert.ok(!fs.existsSync(path.join(dir,'templates/front-page.html')),'native Reading selection must not be overridden');
assert.ok(read('templates.php').includes("get_block_templates( array(), 'wp_template' )"));
assert.ok(!/wp_insert_post|update_option|wp_update_post|template_include/.test(read('templates.php')));
assert.ok(read('functions.php').includes("'/templates.php'"));
const sidebarSource=source('layouts/patterns.css');
const sidebarPatterns=[];
sidebarSource.walkRules(rule=>{
    if(rule.selector==='&:where(.sidebar:not(.grid, .flex, .stack, .cluster, .split))') sidebarPatterns.push(rule);
});
assert.equal(sidebarPatterns.length,1,'one maintained Sidebar geometry owner');
const sidebarPattern=sidebarPatterns[0];
const projectedRegion=layoutNodes.find(n=>n.type==='rule'&&n.selector.includes('.uibms-page-regions.is-layout-flex')&&n.selector.endsWith(':where(:not(aside))'));
const projectedAside=layoutNodes.find(n=>n.type==='rule'&&n.selector.includes('.uibms-page-regions.is-layout-flex')&&n.selector.endsWith(':where(aside)'));
assert.ok(projectedRegion&&projectedAside,'native semantic Sidebar geometry projections');
assert.equal(projectedRegion.nodes.find(n=>n.prop==='flex').value,sidebarPattern.nodes.find(n=>n.selector==='& > *').nodes.find(n=>n.prop==='flex').value);
assert.equal(projectedAside.nodes.find(n=>n.prop==='flex').value,sidebarPattern.nodes.find(n=>n.selector==='& > :where(:first-child)').nodes.find(n=>n.prop==='flex').value);

/* WP-09: one native repeating card composition, not a second query model. */
for(const name of ['index','home','archive','search']){
    const markup=read('templates/'+name+'.html');
    assert.ok(markup.includes('"inherit":true'),name);
    assert.equal((markup.match(/<!-- wp:post-template(?: | -->)/g)||[]).length,1,name);
    assert.equal((markup.match(/<!-- wp:pattern \{"slug":"uibms-reference\/post-card-classic"\} \/-->/g)||[]).length,1,name);
}
for(const slug of ['post-card-classic','post-card-compact']){
    const file='patterns/'+slug+'.php',markup=read(file);
    assert.equal(markup,fs.readFileSync(path.join(root,'extensions/wordpress/theme',file),'utf8'));
    assert.ok(markup.includes('Slug: uibms-reference/'+slug));
    assert.ok(markup.includes('Categories: uibms-post-cards'));
    assert.ok(markup.includes('"tagName":"article","className":"card"'));
    assert.equal((markup.match(/<article /g)||[]).length,1);
    assert.equal((markup.match(/<!-- wp:post-title /g)||[]).length,1);
    for(const block of ['post-terms','post-author-name','post-date','read-more'])assert.ok(markup.includes('<!-- wp:'+block),slug+' '+block);
    assert.ok(!markup.includes('wp:query ')&&!markup.includes('wp:post-template')&&!markup.includes('wp:button')&&!markup.includes('"term":"post_tag"'));
    if(slug==='post-card-classic'){
        assert.ok(markup.includes('"aspectRatio":"16/9","scale":"cover"'));
        assert.ok(markup.includes('wp:post-excerpt'));
    } else assert.ok(!markup.includes('wp:post-featured-image')&&!markup.includes('wp:post-excerpt'));
}
assert.ok(read('functions.php').includes("'/post-cards.php'"));
assert.ok(nativeCatalogue.includes('WP_Block_Patterns_Registry::get_instance()->get_all_registered()'));
assert.ok(read('post-cards.php').includes("$catalogue['patterns']"));
assert.ok(read('post-cards.php').includes("in_array( 'uibms-post-cards',"));
assert.ok(read('post-cards.php').includes("uibms_reference_archive_templates( $catalogue['templates'] )"));
assert.ok(!/get_block_templates?\(|WP_Block_Patterns_Registry::get_instance\(/.test(read('post-cards.php')));
assert.ok(!/wp_insert_post|update_option|wp_update_post|WP_Query|register_block_type\(/.test(read('post-cards.php')));
console.log('Native Post Card patterns and unchanged inherited query ownership passed.');

/* WP-10: native independent archive collection inputs, same inherited query. */
for(const name of ['index','home','archive','search']){
    const markup=read('templates/'+name+'.html');
    assert.equal((markup.match(/<!-- wp:query /g)||[]).length,1,name);
    assert.ok(markup.includes('"align":"wide","query":{"inherit":true}'),name);
    assert.ok(markup.includes('"type":"grid","minimumColumnWidth":"24rem"'),name);
    for(const block of ['query-no-results','query-pagination-previous','query-pagination-numbers','query-pagination-next'])assert.ok(markup.includes('<!-- wp:'+block),name+' '+block);
    assert.ok(!markup.includes('wp:search '),name+' optional filters off by default');
}
assert.ok(read('templates/archive.html').includes('<!-- wp:term-description {"align":"wide"} /-->'));
assert.ok(read('functions.php').includes("'/archives.php'"));
const archives=read('archives.php');
assert.ok(archives.includes('WP_Block_Patterns_Registry::get_instance()')); // Native pattern composition, not the admin catalogue.
assert.ok(archives.includes("uibms_reference_archive_templates( $catalogue['templates'] )"));
assert.ok(archives.includes("$catalogue['patterns']"));
assert.ok(!archives.includes('get_block_templates('));
assert.ok(archives.includes('register_block_pattern(')&&archives.includes('register_block_style('));
assert.ok(!/wp_insert_post|update_option|wp_update_post|new WP_Query|pre_get_posts|template_include|register_block_type\(/.test(archives));
const archiveContainer=layoutNodes.find(n=>n.type==='atrule'&&n.name==='container'&&n.params.startsWith('uibms-archive-card '));
assert.ok(archiveContainer,'archive container derived in maintained layout');
const archiveGrid=typeValue(sidebarSource,'&:where(.grid:not(.flex, .stack, .cluster, .sidebar, .split))','grid-template-columns');
assert.equal(archiveContainer.params,'uibms-archive-card (min-width: calc(2 * '+archiveGrid.match(/[0-9.]+rem/)[0]+'))');
console.log('Native archive ownership, optional patterns, intrinsic grid and shared horizontal relationship passed.');

/* WP-11: shared native editable components, not rewritten article content. */
for(const name of ['single','uibms-post-text']){
    const markup=read('templates/'+name+'.html');
    assert.equal((markup.match(/<!-- wp:post-content /g)||[]).length,1,name);
    assert.ok(markup.includes('"align":"full","layout":{"type":"constrained"}'));
    assert.equal((markup.match(/<article /g)||[]).length,1,name);
    assert.equal((markup.match(/wp:template-part /g)||[]).length,2,name);
    for(const pattern of ['single-post-heading','single-post-discussion'])assert.ok(markup.includes('"slug":"uibms-reference/'+pattern+'"'));
    assert.equal(markup.includes('wp:post-featured-image'),name==='single');
    assert.ok(!markup.includes('single-post-related'));
}
assert.ok(read('templates/single.html').includes('<!-- wp:post-featured-image {"align":"wide","sizeSlug":"full","scale":"contain"} /-->'));
for(const name of ['single-post-heading','single-post-discussion']){
    const file='patterns/'+name+'.php';
    assert.equal(read(file),fs.readFileSync(path.join(root,'extensions/wordpress/theme',file),'utf8'));
}
const editorialHeading=read('patterns/single-post-heading.php');
assert.ok(editorialHeading.includes('wp:post-title {"level":1}')&&editorialHeading.includes('wp:post-terms {"term":"category"}'));
assert.ok(editorialHeading.includes('wp:post-author-name')&&editorialHeading.includes('wp:post-date'));
assert.ok(editorialHeading.includes('<header class="wp-block-group">')&&editorialHeading.includes('Article introduction')&&editorialHeading.includes('Article byline'));
assert.ok(editorialHeading.indexOf('wp:post-terms')<editorialHeading.indexOf('wp:post-title')&&editorialHeading.indexOf('wp:post-title')<editorialHeading.indexOf('wp:post-author-name'));
for(const name of ['page','uibms-full-width','uibms-sidebar-start','uibms-sidebar-end','uibms-sidebar-dual','single','uibms-post-text']){
    const markup=read('templates/'+name+'.html');
    const main=JSON.parse(markup.match(/<!-- wp:group (\{"tagName":"main"[^\n]+\}) -->/)[1]);
    assert.ok(main.metadata.name,name);
    assert.deepEqual(main.style.spacing.padding,{top:'calc(var(--space) * 2)',bottom:'calc(var(--space) * 2)'},name);
}
assert.ok(!read('templates/uibms-sections.html').includes('padding-top:')&&!read('templates/uibms-canvas.html').includes('padding-top:'),'untouched edge-to-edge canvas');
const byline=layoutNodes.find(n=>n.type==='rule'&&n.selector.replace(/\s+/g,'').includes('header.wp-block-group:has(>.wp-block-post-title)'));
assert.ok(byline&&byline.nodes.some(n=>n.prop==='font-size'&&n.value==='0.875em'),'shared metadata typography');
const editorialDiscussion=read('patterns/single-post-discussion.php');
for(const block of ['post-navigation-link','comments-title','comment-template','comment-author-name','comment-date','comment-content','comment-reply-link','comments-pagination-numbers','post-comments-form'])assert.ok(editorialDiscussion.includes('<!-- wp:'+block),block);
assert.ok(read('functions.php').includes("'/single-posts.php'"));
const singlePosts=read('single-posts.php');
assert.ok(singlePosts.includes('query_loop_block_query_vars')&&singlePosts.includes("get_registered( 'uibms-reference/post-card-classic' )"));
assert.ok(!/wp_insert_post|update_option|wp_update_post|new WP_Query|pre_get_posts|template_include|register_block_type\(/.test(singlePosts));
assert.ok(layoutNodes.some(n=>n.type==='atrule'&&n.name==='media'&&n.params==='print'&&n.toString().includes('body.single-post')));
console.log('Native single-post template, reusable editorial components, related-query and print boundaries passed.');

/* WP-12: exact maintained inventory, independent native styling ownership. */
const blockCatalogue=JSON.parse(read('block-catalogue.json'));
const inventorySource=JSON.parse(fs.readFileSync(path.join(root,'extensions/wordpress/catalogue.json'),'utf8'));
const coverageSource=JSON.parse(fs.readFileSync(path.join(root,'extensions/wordpress/coverage.json'),'utf8'));
assert.equal(blockCatalogue.wordpress,inventorySource.wordpress);
assert.deepEqual(Object.keys(blockCatalogue.blocks).sort(),Object.keys(inventorySource.blocks).sort());
assert.deepEqual(blockCatalogue.levels,coverageSource.levels);
for(const [name,entry] of Object.entries(blockCatalogue.blocks)) {
    assert.equal(entry.mode,inventorySource.blocks[name].mode,name);
    assert.equal(entry.detail,inventorySource.blocks[name].detail,name);
    assert.equal(entry.level,coverageSource.blocks[name].level,name);
    assert.equal(entry.limits,coverageSource.blocks[name].limits,name);
}
assert.ok(read('functions.php').includes("'/blocks.php'"));
const nativeBlocks=read('blocks.php');
assert.ok(nativeBlocks.includes('WP_Block_Type_Registry::get_instance()')&&nativeBlocks.includes('get_block_categories('));
assert.ok(nativeBlocks.includes('register_block_type_args')&&nativeBlocks.includes('WP_HTML_Tag_Processor'));
assert.ok(!/wp_insert_post|update_option|wp_update_post|register_block_type\(/.test(nativeBlocks));
assert.ok(!read('geometry-editor.js').includes('blocks.getSaveContent.extraProps'));
console.log('Native block configuration catalogue and source-derived context boundaries passed.');

/* WP-13: no duplicate editor-side owner registry or saved content filter. */
assert.ok(nativeBlocks.includes("function uibms_reference_block_context_classes()"));
assert.ok(nativeBlocks.includes("add_filter( 'render_block_' . $uibms_context_block_name"));
assert.ok(nativeBlocks.includes("$html->has_class( $class )"));
assert.ok(read('geometry.php').includes("'contextBlocks' => array_keys( uibms_reference_block_context_classes() )"));
assert.ok(read('geometry-editor.js').includes('new Set(config.contextBlocks||[])'));
assert.ok(!read('geometry-editor.js').includes('blocks.registerBlockType'));
console.log('Native layout context source and editor ownership boundaries passed.');

/* WP-14: independently editable native pattern files; exact source and
   asset boundaries. No new CSS, scripts, remote media or content model. */
const sectionSource=path.join(root,'extensions/wordpress/theme/patterns');
const sectionFiles=fs.readdirSync(sectionSource).filter(n=>/^section-.*\.php$/.test(n)).sort();
assert.equal(sectionFiles.length,49);
const sectionCategories=new Set(), sectionSlugs=new Set(), sectionBodies=new Set();
for(const file of sectionFiles) {
    const source=fs.readFileSync(path.join(sectionSource,file),'utf8');
    assert.equal(read('patterns/'+file),source,file);
    const slug=source.match(/^\s*\* Slug: (uibms-reference\/section-[a-z0-9-]+)$/m)?.[1];
    const cat=source.match(/^\s*\* Categories: (uibms-sections-[a-z]+)$/m)?.[1];
    assert.equal(slug,'uibms-reference/'+file.replace(/\.php$/,''));
    assert.ok(cat&&!sectionSlugs.has(slug),file);
    sectionSlugs.add(slug);sectionCategories.add(cat);
    const body=source.split('?>').slice(1).join('?>');
    assert.ok(body.includes('<!-- wp:group ')&&body.includes('<section class="wp-block-group alignfull"'),file);
    assert.ok(!sectionBodies.has(body),'duplicate section composition '+file);sectionBodies.add(body);
    assert.ok(!/https?:\/\/|<script\b|<style\b|<iframe\b|<form\b|wp:uibms\/|data-uibms-|templateLock|<!-- wp:block\s/.test(body),file);
    assert.ok(source.includes("defined( 'ABSPATH' ) || exit;"),file);
}
assert.equal(sectionCategories.size,19);
const library=read('section-library.php');
for(const category of sectionCategories) assert.ok(library.includes("'"+category+"'"),category);
assert.ok(library.includes("$catalogue['patterns']")&&library.includes('register_block_pattern_category'));
assert.ok(!library.includes('WP_Block_Patterns_Registry::get_instance()'));
assert.ok(!/wp_insert_post|update_option|wp_update_post|register_block_type\(|wp_enqueue_script|wp_enqueue_style/.test(library));
assert.ok(read('functions.php').includes("'/section-library.php'"));
for(const name of ['arch','orbit','horizon','grid']) {
    const file='assets/patterns/study-'+name+'.svg';
    const asset=read(file);
    assert.equal(asset,fs.readFileSync(path.join(root,'extensions/wordpress/theme',file),'utf8'));
    assert.match(asset,/<svg xmlns="http:\/\/www\.w3\.org\/2000\/svg" width="960" height="720" viewBox="0 0 960 720">/);
    assert.ok(!/<script\b|<foreignObject\b|\son[a-z]+=|href=|url\(/i.test(asset),file);
}
assert.ok(read('patterns/section-blog-cards.php').includes("'/post-card-classic.php'"));
assert.ok(read('patterns/section-blog-editorial.php').includes("'/post-card-compact.php'"));
console.log('Native section pattern inventory, shared article composition and local asset boundaries passed.');

/* WP-15: native page recipes refer to actual existing section files. */
const pageFiles=fs.readdirSync(sectionSource).filter(n=>/^page-.*\.php$/.test(n)).sort();
assert.equal(pageFiles.length,12);
const starterFamilies=new Set();
for(const file of pageFiles) {
    const source=fs.readFileSync(path.join(sectionSource,file),'utf8');
    assert.equal(read('patterns/'+file),source,file);
    assert.ok(source.includes('Slug: uibms-reference/'+file.replace(/\.php$/,'')));
    assert.ok(source.includes('Block Types: core/post-content')&&source.includes('Post Types: page'));
    assert.ok(source.includes('Categories: uibms-page-compositions, '));
    for(const category of source.matchAll(/uibms-starters-([a-z]+)/g)) starterFamilies.add(category[1]);
    const sections=[...source.matchAll(/'([a-z]+)' => '(section-[a-z0-9-]+)'/g)];
    assert.ok(sections.length>=3&&new Set(sections.map(x=>x[1])).size===sections.length,file);
    for(const match of sections) assert.ok(sectionFiles.includes(match[2]+'.php'),file+' '+match[2]);
    assert.ok(source.includes('uibms_reference_compose_page_sections('));
    assert.ok(!/https?:\/\/|<!-- wp:|<script\b|<style\b|wp_insert_post|update_option/.test(source),file);
}
assert.equal(starterFamilies.size,6);
const pageLibrary=read('page-library.php');
assert.ok(read('functions.php').includes("'/page-library.php'"));
assert.ok(pageLibrary.includes('WP_Block_Patterns_Registry::get_instance()')&&pageLibrary.includes('WP_HTML_Tag_Processor'));
assert.ok(pageLibrary.includes("$catalogue['patterns']"));
assert.ok(pageLibrary.includes("$catalogue['parts']['header']")&&pageLibrary.includes("$catalogue['parts']['footer']"));
assert.ok(!/wp_insert_post|update_option|wp_update_post|register_block_type\(|wp_enqueue_script|wp_enqueue_style|template_include|after_switch_theme/.test(pageLibrary));
console.log('Native page recipes, starter family and non-mutating composition boundaries passed.');


/* WP-16: transfer only the supplementary option. Native records, CSS
   generation and explicit review stay in their established owners. */
const transferSource=read('configuration-transfer.php');
assert.ok(read('functions.php').includes("'/configuration-transfer.php'"));
assert.ok(transferSource.includes('uibms_reference_appearance_update( $raw, array(), $schema )'));
assert.ok(transferSource.includes('uibms_reference_appearance_css( false, $record )'));
assert.ok(transferSource.includes('uibms_reference_transfer_review_action')&&transferSource.includes('hash_equals('));
assert.ok(transferSource.includes('current_user_can( \'manage_options\' )')&&transferSource.includes('wp_verify_nonce('));
assert.ok(transferSource.includes('array_slice( $entries, 0, 10 )'));
assert.ok(transferSource.includes("update_option( 'uibms_reference_appearance_history', $next, false )"));
assert.ok(!/wp_insert_post|wp_update_post|wp_delete_post|wp_remote_|wp_enqueue_script|wp_enqueue_style|wp_handle_upload|file_put_contents|\$wpdb/.test(transferSource));
const transferUpdates=[...transferSource.matchAll(/update_option\(\s*'([^']+)'/g)].map(x=>x[1]).sort();
assert.deepEqual(transferUpdates,['uibms_reference_appearance','uibms_reference_appearance_history']);
console.log('Versioned transfer, bounded previous records, reviewed write and shared CSS ownership passed.');

// WP-17: one explicit, read-only catalogue per authorized builder render.
// The pure PHP fixtures exercise actual call counts, scope, sort order and
// freshness; keep the installed native feature and security tests as well.
assert.equal((nativeCatalogue.match(/get_block_templates\( array\(\), 'wp_template' \)/g)||[]).length,1);
assert.ok(nativeCatalogue.includes("get_block_templates( array( 'post_type' => 'post' ), 'wp_template' )"));
assert.equal((nativeCatalogue.match(/parse_blocks\( \$template->content \)/g)||[]).length,1);
assert.equal((nativeCatalogue.match(/get_all_registered\(\)/g)||[]).length,1);
assert.ok(nativeCatalogue.includes("$theme === $template->theme"));
assert.ok(!/wp_insert_post|update_option|wp_update_post|wp_delete_post|set_transient|wp_cache_set|\$wpdb/.test(nativeCatalogue));
const builderSource=read('appearance.php');
assert.ok(builderSource.includes("$catalogue = $can_native ? uibms_reference_builder_catalogue() : array();"));
assert.equal((builderSource.match(/uibms_reference_builder_catalogue\(\)/g)||[]).length,1);
for(const [file,view] of [
    ['headers.php','header_builder'],['footers.php','footer_builder'],
    ['templates.php','template_builder'],['post-cards.php','post_card_builder'],
    ['archives.php','archive_builder'],['single-posts.php','single_post_builder'],
    ['section-library.php','section_library'],['page-library.php','page_library']
]){
    const source=read(file);
    const render=source.slice(source.indexOf('function uibms_reference_render_'+view+'( $catalogue )'));
    assert.ok(source.includes('function uibms_reference_render_'+view+'( $catalogue )'),file);
    assert.ok(builderSource.includes('uibms_reference_render_'+view+'( $catalogue );'),file);
    assert.ok(render.includes("current_user_can( 'edit_theme_options' )"),file);
    assert.ok(!/get_block_templates?\(|get_all_registered\(|parse_blocks\(/.test(render),file+' redundant native catalogue read');
    assert.ok(!render.includes("add_query_arg( 'path',"),file+' legacy Site Editor route');
}
assert.ok(read('single-posts.php').includes("$catalogue['post_templates']"));
assert.ok(read('single-posts.php').includes("$catalogue['templates']"));
assert.ok(builderSource.includes('uibms_reference_appearance_values_from_record'));
console.log('WP-17 shared native catalogue, capability, source ownership and route boundaries passed.');
