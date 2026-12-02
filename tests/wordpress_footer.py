"""WP-07 real installed native footer parts, assignments and geometry."""
from urllib.parse import parse_qs,urlsplit
from playwright.sync_api import expect
from wordpress_header import MEASURE

PRESETS=("footer","footer-centered","footer-columns")

def verify_footer(editor,front,base,post,engine):
    theme="uibms-reference"
    edit=f"{base}/wp-admin/post.php?post={post}&action=edit"
    template_path="/wp/v2/templates/"+theme+"//page"
    part_path="/wp/v2/template-parts/"+theme+"//"
    def ready():
        editor.wait_for_function("()=>!!window.wp?.apiFetch&&!!wp?.blocks?.getBlockType('core/template-part')",timeout=90000)
    def open_editor():
        editor.goto(edit,wait_until="domcontentloaded")
        ready()
    def api(path,method="GET",data=None):
        return editor.evaluate("([path,method,data])=>wp.apiFetch({path,method,...(data===null?{}:{data})})",[path,method,data])
    def assign(slug):
        raw=editor.evaluate("""([raw,slug])=>{
            const bs=wp.blocks.parse(raw), part=bs.find(b=>b.name==='core/template-part'&&b.attributes.tagName==='footer');
            if(!part)throw Error('Missing native footer reference');
            part.attributes={...part.attributes,slug,theme:'uibms-reference',align:'full'};
            return wp.blocks.serialize(bs);
        }""",[original["content"]["raw"],slug])
        api(template_path,"POST",{"content":raw})
    def load(width=1680,rtl=False):
        front.set_viewport_size({"width":width,"height":900})
        front.goto(base+"/",wait_until="networkidle")
        if rtl:
            front.evaluate("()=>document.documentElement.dir='rtl'")
        owner=front.locator("footer.wp-block-template-part > .uibms-site-footer")
        expect(owner).to_have_count(1,timeout=90000)
        return owner
    def overflow():
        assert front.evaluate("()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+2"),"footer document overflow"
    open_editor()
    original=api(template_path+"?context=edit")
    page_path="/wp/v2/pages/"+str(post)
    baseline=api(page_path+"?context=edit")["content"]["raw"]
    custom=None
    changed_page=False
    try:
        for slug in PRESETS:
            data=api(part_path+slug+"?context=edit")
            assert data["area"]=="footer",data
            invalid=editor.evaluate("""raw=>{
                const flat=bs=>bs.flatMap(b=>[b,...flat(b.innerBlocks||[])]);
                return flat(wp.blocks.parse(raw)).filter(b=>b.isValid===false).map(b=>b.name);
            }""",data["content"]["raw"])
            assert not invalid,(slug,invalid)
            assign(slug)
            owner=load()
            shell=front.locator(".wp-site-blocks").evaluate(MEASURE)
            footer=front.locator("footer.wp-block-template-part").evaluate(MEASURE)
            assert abs(footer["width"]-shell["width"])<=2,(slug,footer,shell)
            rows=owner.locator(":scope > .alignwide")
            assert rows.count()==2,(slug,rows.count())
            for row in rows.all():
                m=row.evaluate(MEASURE)
                assert abs(m["width"]-80*m["root"])<=2,(slug,m)
            assert footer["position"]=="static",footer
            assert owner.locator(".wp-block-site-title").count()==1
            expect(owner.get_by_text("© All rights reserved.",exact=True)).to_be_visible()
            overflow()
            for width in (375,320):
                owner=load(width,width==320)
                overflow()
                if slug=="footer-columns":
                    cols=owner.locator(".wp-block-columns > .wp-block-column")
                    assert cols.count()==2
                    assert cols.nth(1).evaluate("e=>e.getBoundingClientRect().top")>=cols.nth(0).evaluate("e=>e.getBoundingClientRect().bottom")-1
            print("PASS native footer preset",slug,engine,flush=True)
        raw=api(part_path+"footer?context=edit")["content"]["raw"]
        raw=editor.evaluate("""raw=>{
            const bs=wp.blocks.parse(raw),owner=bs[0];
            owner.innerBlocks.push(wp.blocks.createBlock('core/group',{align:'wide',layout:{type:'flex'}}));
            owner.innerBlocks.push(wp.blocks.createBlock('core/group',{align:'wide',style:{spacing:{padding:{top:'24px',bottom:'24px'}}},layout:{type:'flex'}}));
            owner.innerBlocks[1].innerBlocks[0].attributes.content='Editable footer proof';
            return wp.blocks.serialize(bs);
        }""",raw)
        custom=api("/wp/v2/template-parts","POST",{"slug":"uibms-footer-proof","title":"Custom footer proof","theme":theme,"area":"footer","content":raw})
        assign(custom["slug"])
        owner=load()
        expect(owner.get_by_text("Editable footer proof",exact=True)).to_be_visible()
        rows=owner.locator(":scope > .alignwide")
        assert rows.count()==4
        assert rows.nth(2).evaluate("e=>getComputedStyle(e).display")=="none"
        assert rows.nth(3).evaluate("e=>e.getBoundingClientRect().height")>=47
        # The existing page fixture is disposable. Restore its exact content.
        api(page_path,"POST",{"content":"<!-- wp:paragraph -->\n<p>Short page proof</p>\n<!-- /wp:paragraph -->"})
        changed_page=True
        owner=load(1680)
        footer=front.locator("footer.wp-block-template-part").evaluate("e=>({bottom:e.getBoundingClientRect().bottom,position:getComputedStyle(e).position})")
        assert footer["position"]=="static" and abs(footer["bottom"]-900)<=2,footer
        api(page_path,"POST",{"content":baseline})
        changed_page=False
        editor.goto(base+"/wp-admin/themes.php?page=uibms-reference-appearance&uibms-panel=footer")
        expect(editor.locator("#uibms-builder-footer")).to_be_visible()
        for slug in (*PRESETS,custom["slug"]):
            link=editor.locator('a[data-uibms-footer-part="'+slug+'"]')
            expect(link).to_have_count(1)
            query=parse_qs(urlsplit(link.get_attribute("href")).query)
            assert query["postType"]==["wp_template_part"] and query["postId"]==[theme+"//"+slug],query
        expect(editor.locator('[data-uibms-footer-assignment="page"]')).to_have_text("Custom footer proof")
        expect(editor.locator('[data-uibms-footer-assignment="uibms-canvas"]')).to_have_text("No footer template part")
        editor.goto(editor.locator('a[data-uibms-footer-part="'+custom["slug"]+'"]').get_attribute("href"),wait_until="domcontentloaded")
        ready()
        editor.evaluate("()=>['welcomeGuide','welcomeGuideStyles','welcomeGuidePage','welcomeGuideTemplate'].forEach(k=>wp.data.dispatch('core/preferences').set('core/edit-site',k,false))")
        canvas=editor.frame_locator('iframe[name="editor-canvas"]')
        expect(canvas.locator(".uibms-site-footer")).to_be_visible(timeout=90000)
        expect(canvas.get_by_text("Editable footer proof",exact=True)).to_be_visible(timeout=90000)
        assert not editor.locator("body").evaluate("e=>!!getComputedStyle(e).getPropertyValue('--color-accent').trim()")
        open_editor()
        assert api(page_path+"?context=edit")["content"]["raw"]==baseline
        print("PASS WP-07 footer catalogue, custom assignment, native canvas, short-page footer, styled/empty rows and responsive columns",engine,flush=True)
    finally:
        open_editor()
        if changed_page:
            api(page_path,"POST",{"content":baseline})
        if original["source"]=="theme":
            api(template_path,"POST",{"source":"theme"})
        else:
            api(template_path,"POST",{"content":original["content"]["raw"]})
        if custom:
            api(part_path+custom["slug"]+"?force=true","DELETE")
        front.set_viewport_size({"width":1280,"height":900})
        front.emulate_media(color_scheme="light")
        front.reload(wait_until="networkidle")
