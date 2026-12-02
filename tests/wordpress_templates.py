"""WP-08 native page templates, independent assignments and Reading hierarchy.

All writes are to disposable installed WordPress fixtures. No custom resolver.
"""
from urllib.parse import parse_qs,urlsplit
from playwright.sync_api import expect

THEME="uibms-reference"
LAYOUTS=("", "uibms-full-width","uibms-sidebar-start","uibms-sidebar-end",
         "uibms-sidebar-dual","uibms-sections","uibms-canvas")
RECT="e=>{const r=e.getBoundingClientRect();return {x:r.x,right:r.right,top:r.top,bottom:r.bottom,width:r.width,height:r.height}}"

def verify_templates(editor,front,base,post,engine):
    def ready():
        editor.wait_for_function("()=>!!window.wp?.apiFetch&&!!wp?.blocks?.getBlockType('core/group')",timeout=90000)
    def reopen():
        editor.goto(f"{base}/wp-admin/post.php?post={post}&action=edit",wait_until="domcontentloaded")
        ready()
    def api(path,method="GET",data=None):
        return editor.evaluate("([path,method,data])=>wp.apiFetch({path,method,...(data===null?{}:{data})})",[path,method,data])
    def page_path(pid):
        return "/wp/v2/pages/"+str(pid)
    def load(pid,width=1680,rtl=False):
        front.set_viewport_size({"width":width,"height":900})
        front.goto(base+"/?page_id="+str(pid),wait_until="networkidle")
        if rtl:
            front.evaluate("()=>document.documentElement.dir='rtl'")
        expect(front.locator("#wp08-full-proof")).to_have_count(1,timeout=90000)
        assert front.evaluate("()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+2"),"page template overflow"
    def near(a,b,label):
        assert abs(a-b)<=2,(label,a,b)
    def bounds(locator):
        return locator.evaluate(RECT)
    reopen()
    baseline=api(page_path(post)+"?context=edit")
    created=[]
    custom=None
    article=None
    category=None
    original_reading=None
    reading_url=base+"/wp-admin/options-reading.php"
    def set_reading(mode,home,posts):
        editor.goto(reading_url)
        # WordPress 6.9 uses radio name/value, not per-option HTML IDs.
        # Use the real native controls and verify the submitted selection.
        radio='input[type="radio"][name="show_on_front"]'
        page_mode=editor.locator(radio+'[value="page"]')
        page_mode.check()
        editor.locator("#page_on_front").select_option(str(home))
        editor.locator("#page_for_posts").select_option(str(posts))
        target=editor.locator(radio+'[value="'+mode+'"]')
        target.check()
        editor.locator("#submit").click()
        editor.wait_for_load_state("domcontentloaded")
        expect(target).to_be_checked()
        if mode=="page":
            expect(editor.locator("#page_on_front")).to_have_value(str(home))
            expect(editor.locator("#page_for_posts")).to_have_value(str(posts))
    try:
        # Native content is authored once, then independent assignments
        # are made using the native page REST property.
        raw=editor.evaluate("""()=>{
            const b=(name,a={},kids=[])=>wp.blocks.createBlock('core/'+name,a,kids);
            return wp.blocks.serialize([
                b('paragraph',{content:'Ordinary WP-08 reading rail.'}),
                b('group',{align:'full',anchor:'wp08-full-proof',layout:{type:'constrained'}},
                    [b('paragraph',{content:'Full region section proof.'})])
            ]);
        }""")
        for label in ("Page template proof","Independent standard page"):
            data=api("/wp/v2/pages","POST",{"title":label,"status":"publish","content":raw})
            created.append(data["id"])
        target,other=created
        other_before=api(page_path(other)+"?context=edit")
        for slug in LAYOUTS:
            saved=api(page_path(target),"POST",{"template":slug})
            assert saved["template"]==slug,(slug,saved["template"])
            load(target)
            expect(front.locator("main")).to_have_count(1)
            assert front.locator("main h1").count()==(0 if slug in ("uibms-sections","uibms-canvas") else 1),slug
            assert bool(front.locator("header.wp-block-template-part").count())==(slug!="uibms-canvas"),slug
            assert bool(front.locator("footer.wp-block-template-part").count())==(slug!="uibms-canvas"),slug
            assert not front.locator("main .wp-block-post-featured-image").count()
            if slug not in ("uibms-sections","uibms-canvas"):
                spacing=front.locator("main").evaluate("""e=>{
                    const style=getComputedStyle(e),probe=e.ownerDocument.createElement('span');
                    probe.style.cssText='position:absolute;visibility:hidden;display:block;box-sizing:content-box;padding:0;border:0;block-size:calc(var(--space) * 2);';
                    e.append(probe);
                    const expected=probe.getBoundingClientRect().height;
                    probe.remove();
                    return {expected,start:parseFloat(style.paddingBlockStart),end:parseFloat(style.paddingBlockEnd)};
                }""")
                near(spacing["start"],spacing["expected"],slug+" density-derived page opening")
                near(spacing["end"],spacing["expected"],slug+" density-derived page closing")
            section=bounds(front.locator("#wp08-full-proof"))
            if "sidebar" not in slug:
                shell=bounds(front.locator(".wp-site-blocks"))
                near(section["x"],shell["x"],slug+" full start")
                near(section["right"],shell["right"],slug+" full end")
            else:
                region=front.locator(".uibms-page-regions")
                expect(region).to_have_count(1)
                body=region.locator(":scope > .wp-block-group:not(aside)")
                sides=region.locator(":scope > aside.wp-block-group")
                assert sides.count()==(2 if slug.endswith("dual") else 1)
                assert bounds(body)["width"]>bounds(sides.first)["width"],slug
                for direction in ("ltr","rtl"):
                    front.evaluate("dir=>{document.documentElement.dir=dir}",direction)
                    main=bounds(body)
                    sect=bounds(front.locator("#wp08-full-proof"))
                    assert sect["x"]>=main["x"]-2 and sect["right"]<=main["right"]+2,(slug,direction,sect,main)
                    near(sect["width"],main["width"],slug+" local full region")
                    for i,side in enumerate(sides.all()):
                        sidebox=bounds(side)
                        start=slug.endswith("start") or (slug.endswith("dual") and i==0)
                        left=start==(direction=="ltr")
                        assert (sidebox["right"]<=main["x"]+2 if left else sidebox["x"]>=main["right"]-2),(slug,direction,sidebox,main)
                for width in (375,320):
                    load(target,width,width==320)
                    boxes=[bounds(c) for c in region.locator(":scope > .wp-block-group").all()]
                    assert all(b["top"]>=a["bottom"]-2 for a,b in zip(boxes,boxes[1:])),(slug,width,boxes)
            assert api(page_path(target)+"?context=edit")["content"]["raw"]==raw
            print("PASS native page template",slug or "standard",engine,flush=True)
        other_after=api(page_path(other)+"?context=edit")
        assert other_after["template"]==other_before["template"] and other_after["content"]["raw"]==other_before["content"]["raw"]

        # Native user template and actual visual-editor destination.
        standard=api("/wp/v2/templates/"+THEME+"//page?context=edit")
        custom=api("/wp/v2/templates","POST",{"slug":"uibms-page-proof-custom","title":"Custom page proof","theme":THEME,"content":standard["content"]["raw"]})
        api(page_path(target),"POST",{"template":custom["slug"]})
        load(target)
        expect(front.locator("main h1")).to_have_text("Page template proof")
        editor.goto(base+"/wp-admin/themes.php?page=uibms-reference-appearance&uibms-panel=templates")
        expect(editor.locator("#uibms-builder-templates")).to_be_visible()
        for slug in ("page",*LAYOUTS[1:],"home","archive","search","404",custom["slug"]):
            link=editor.locator('a[data-uibms-page-template="'+slug+'"]')
            expect(link).to_have_count(1)
            query=parse_qs(urlsplit(link.get_attribute("href")).query)
            assert query["postType"]==["wp_template"] and query["postId"]==[THEME+"//"+slug],query
        expect(editor.locator("[data-uibms-reading-mode]")).to_have_attribute("data-uibms-reading-mode","page")
        editor.goto(editor.locator('a[data-uibms-page-template="uibms-sidebar-dual"]').get_attribute("href"),wait_until="domcontentloaded")
        ready()
        editor.evaluate("()=>['welcomeGuide','welcomeGuideStyles','welcomeGuidePage','welcomeGuideTemplate'].forEach(k=>wp.data.dispatch('core/preferences').set('core/edit-site',k,false))")
        canvas=editor.frame_locator('iframe[name="editor-canvas"]')
        expect(canvas.locator(".uibms-page-regions")).to_be_visible(timeout=90000)
        expect(canvas.locator(".uibms-page-regions aside")).to_have_count(2,timeout=90000)
        assert not editor.locator("body").evaluate("e=>!!getComputedStyle(e).getPropertyValue('--color-accent').trim()")
        editor.wait_for_function("()=>wp.data.select('core/block-editor').getBlocks().length>0",timeout=90000)
        invalid=editor.evaluate("()=>{const f=bs=>bs.flatMap(b=>[b,...f(b.innerBlocks||[])]);return f(wp.data.select('core/block-editor').getBlocks()).filter(b=>b.isValid===false).map(b=>b.name)}")
        assert not invalid,invalid
        reopen()
        # Real inherited queries: create a native categorized post, verify
        # search, category archive and the 404 response before Reading changes.
        category=api("/wp/v2/categories","POST",{"name":"WP08 proof category","slug":"wp08-proof-category"})
        article=api("/wp/v2/posts","POST",{"title":"WP08 Native Query Proof","status":"publish","content":"<!-- wp:paragraph -->\n<p>Native query content.</p>\n<!-- /wp:paragraph -->","categories":[category["id"]]})
        for path in ("/?s=WP08+Native+Query+Proof","/?cat="+str(category["id"])):
            front.goto(base+path,wait_until="networkidle")
            expect(front.locator("main .wp-block-post-title",has_text="WP08 Native Query Proof")).to_have_count(1,timeout=90000)
            expect(front.locator("main h1")).to_have_count(1)
        missing=front.goto(base+"/?page_id=999999999",wait_until="networkidle")
        assert missing.status==404,missing.status
        expect(front.locator("main h1")).to_have_text("Page not found")

        # Use the real native Reading screen; restore exact original values.
        editor.goto(reading_url)
        original_reading=editor.evaluate("""()=>({
            mode:document.querySelector('[name="show_on_front"]:checked').value,
            front:document.querySelector('#page_on_front').value,
            posts:document.querySelector('#page_for_posts').value
        })""")
        set_reading("posts",original_reading["front"],original_reading["posts"])
        front.goto(base+"/",wait_until="networkidle")
        expect(front.locator("main .wp-block-post-title",has_text="WP08 Native Query Proof")).to_have_count(1,timeout=90000)
        # Native posts page assigned while original static home stays intact.
        set_reading("page",original_reading["front"],other)
        front.goto(base+"/",wait_until="networkidle")
        expect(front.locator("main h1")).to_have_text(baseline["title"]["rendered"])
        front.goto(base+"/?page_id="+str(other),wait_until="networkidle")
        expect(front.locator("main .wp-block-post-title",has_text="WP08 Native Query Proof")).to_have_count(1,timeout=90000)
        set_reading(original_reading["mode"],original_reading["front"],original_reading["posts"])
        original_reading=None
        reopen()
        assert api(page_path(post)+"?context=edit")["content"]["raw"]==baseline["content"]["raw"]
        print("PASS WP-08 page templates, custom assignment, native canvas, independent content, inherited query and Reading settings",engine,flush=True)
    finally:
        if original_reading:
            set_reading(original_reading["mode"],original_reading["front"],original_reading["posts"])
        reopen()
        for pid in created:
            api(page_path(pid)+"?force=true","DELETE")
        if custom:
            api("/wp/v2/templates/"+THEME+"//"+custom["slug"]+"?force=true","DELETE")
        if article:
            api("/wp/v2/posts/"+str(article["id"])+"?force=true","DELETE")
        if category:
            api("/wp/v2/categories/"+str(category["id"])+"?force=true","DELETE")
        front.set_viewport_size({"width":1280,"height":900})
        front.emulate_media(color_scheme="light")
        front.goto(base+"/",wait_until="networkidle")
