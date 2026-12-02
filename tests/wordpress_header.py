"""WP-06 installed native header catalogue, real assignments and drawer.

The caller supplies disposable authenticated editor and public page. No
production content, secondary settings record or direct DOM menu insertion.
All authored fixtures use native WordPress REST records and are restored.
"""
import json
from urllib.parse import parse_qs,urlsplit
from playwright.sync_api import expect

PRESETS=("header","header-centered","header-split","header-multilevel","header-vertical","header-minimal")
MEASURE="""e=>{
    const r=e.getBoundingClientRect(),c=getComputedStyle(e);
    return {x:r.x,right:r.right,width:r.width,height:r.height,
        root:parseFloat(getComputedStyle(e.ownerDocument.documentElement).fontSize),
        radius:parseFloat(c.borderTopLeftRadius),endRadius:parseFloat(c.borderTopRightRadius),
        padding:parseFloat(c.paddingInlineStart),border:parseFloat(c.borderInlineStartWidth),
        position:c.position,background:c.backgroundColor,shadow:c.boxShadow};
}"""

def verify_header(editor,front,base,post,engine):
    theme="uibms-reference"
    edit=f"{base}/wp-admin/post.php?post={post}&action=edit"
    template_path="/wp/v2/templates/"+theme+"//page"
    header_path="/wp/v2/template-parts/"
    appearance=base+"/wp-admin/themes.php?page=uibms-reference-appearance&uibms-panel=header"
    def ready():
        editor.wait_for_function("()=>!!window.wp?.apiFetch&&!!wp?.blocks?.getBlockType('core/template-part')",timeout=90000)
    def api(path,method="GET",data=None):
        return editor.evaluate("""([path,method,data])=>wp.apiFetch({path,method,...(data===null?{}:{data})})""",[path,method,data])
    def open_editor():
        editor.goto(edit,wait_until="domcontentloaded")
        ready()
    def assign(slug):
        content=editor.evaluate("""([raw,slug])=>{
            const blocks=wp.blocks.parse(raw), part=blocks.find(b=>b.name==='core/template-part'&&b.attributes.tagName==='header');
            if(!part)throw Error('Missing native header reference');
            part.attributes={...part.attributes,slug,theme:'uibms-reference',align:'full'};
            return wp.blocks.serialize(blocks);
        }""",[original["content"]["raw"],slug])
        saved=api(template_path,"POST",{"content":content})
        assert slug in saved["content"]["raw"],saved["content"]["raw"]
        return saved["content"]["raw"]
    def load(width=1680,scheme="light"):
        front.set_viewport_size({"width":width,"height":900})
        front.emulate_media(color_scheme=scheme)
        front.goto(base+"/",wait_until="networkidle")
        owner=front.locator("header.wp-block-template-part > .uibms-site-header")
        expect(owner).to_have_count(1,timeout=90000)
        return owner
    def overflow():
        assert front.evaluate("()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+2"),"header document overflow"
    open_editor()
    original=api(template_path+"?context=edit")
    original_header=api(header_path+theme+"//header?context=edit")
    baseline_page=api("/wp/v2/pages/"+str(post)+"?context=edit")["content"]["raw"]
    original_parts={}
    menu_id=None
    custom=None
    touched=set()
    try:
        # Native Navigation record with a submenu; no desktop/mobile copy.
        # Save exactly one list and pin that same ref in multiple headers.
        content=editor.evaluate("""()=>{
            const b=(name,a={},kids=[])=>wp.blocks.createBlock('core/'+name,a,kids);
            const link=(label,url)=>b('navigation-link',{label,url,kind:'custom',type:'custom'});
            return wp.blocks.serialize([
                link('Header proof home','/'),
                b('navigation-submenu',{label:'Header proof services',url:'#services',kind:'custom',type:'custom'},[
                    link('Header proof first','#first'),link('Header proof second','#second')
                ]),
                link('Header proof contact','#contact')
            ]);
        }""")
        menu=api("/wp/v2/navigation","POST",{"title":"UIBMS shared header proof","status":"publish","content":content})
        menu_id=menu["id"]
        # Built-in native parts are actually parsed and registered, not
        # catalogue-only promises. Pin one saved native menu in each.
        for slug in PRESETS:
            data=api(header_path+theme+"//"+slug+"?context=edit")
            assert data["area"]=="header",data
            original_parts[slug]=data
            built=editor.evaluate("""([raw,id])=>{
                const bs=wp.blocks.parse(raw),flat=b=>b.flatMap(x=>[x,...flat(x.innerBlocks||[])]);
                const all=flat(bs),nav=all.filter(b=>b.name==='core/navigation');
                if(all.some(b=>b.isValid===false)||nav.length!==1)throw Error('Invalid header preset '+raw);
                nav[0].attributes={...nav[0].attributes,ref:id};
                return wp.blocks.serialize(bs);
            }""",[data["content"]["raw"],menu_id])
            api(header_path+theme+"//"+slug,"POST",{"content":built})
            touched.add(slug)
            assign(slug)
            owner=load()
            shell=front.locator(".wp-site-blocks").evaluate(MEASURE)
            head=front.locator("header.wp-block-template-part").evaluate(MEASURE)
            assert abs(head["width"]-shell["width"])<=2,(slug,head,shell)
            rows=owner.locator(":scope > .wp-block-group.alignwide")
            assert rows.count()==(2 if slug in ("header-centered","header-multilevel") else 1),slug
            for row in rows.all():
                m=row.evaluate(MEASURE)
                assert abs(m["width"]-80*m["root"])<=2,(slug,"native wide rail",m)
            assert head["position"]=="static",head
            assert owner.locator("nav.wp-block-navigation").count()==1
            assert owner.locator("nav a",has_text="Header proof home").count()==1
            assert owner.locator("nav a",has_text="Header proof contact").count()==1
            if slug=="header-minimal":
                expect(owner.locator(".wp-block-navigation__responsive-container-open")).to_be_visible()
            else:
                expect(owner.locator(".wp-block-navigation__responsive-container-open")).to_be_hidden()
            overflow()
            print("PASS native header preset",slug,engine,flush=True)
        # Actual custom native header part; reuse a saved native menu and
        # assign only one template, not the global appearance option.
        custom=api("/wp/v2/template-parts","POST",{"slug":"uibms-header-proof","title":"Custom header proof","theme":theme,
            "area":"header","content":api(header_path+theme+"//header?context=edit")["content"]["raw"]})
        assert custom["area"]=="header"
        assign(custom["slug"])
        owner=load()
        assert owner.locator("nav a",has_text="Header proof home").count()==1
        editor.goto(appearance)
        expect(editor.locator("#uibms-builder-header")).to_be_visible()
        for slug in (*PRESETS,custom["slug"]):
            link=editor.locator('a[data-uibms-header-part="'+slug+'"]')
            expect(link).to_have_count(1)
            query=parse_qs(urlsplit(link.get_attribute("href")).query)
            assert query["postType"]==["wp_template_part"] and query["postId"]==[theme+"//"+slug],query
        expect(editor.locator('[data-uibms-header-assignment="page"]')).to_have_text("Custom header proof")
        expect(editor.locator('[data-uibms-header-assignment="uibms-canvas"]')).to_have_text("No header template part")
        # Follow the real native visual-edit destination, not a synthetic
        # preview. Verify actual scoped Group and menu in native canvas.
        editor.goto(editor.locator('a[data-uibms-header-part="'+custom["slug"]+'"]').get_attribute("href"),wait_until="domcontentloaded")
        ready()
        editor.evaluate("""()=>['welcomeGuide','welcomeGuideStyles','welcomeGuidePage','welcomeGuideTemplate'].forEach(k=>wp.data.dispatch('core/preferences').set('core/edit-site',k,false))""")
        canvas=editor.frame_locator('iframe[name="editor-canvas"]')
        expect(canvas.locator(".uibms-site-header")).to_be_visible(timeout=90000)
        expect(canvas.locator(".uibms-site-header .wp-block-navigation")).to_have_count(1,timeout=90000)
        assert not editor.locator("body").evaluate("e=>!!getComputedStyle(e).getPropertyValue('--color-accent').trim()")
        editor.wait_for_function("""()=>wp.data.select('core/block-editor').getBlocks().length>0""",timeout=90000)
        invalid=editor.evaluate("""()=>{const f=bs=>bs.flatMap(b=>[b,...f(b.innerBlocks||[])]);return f(wp.data.select('core/block-editor').getBlocks()).filter(b=>b.isValid===false).map(b=>b.name);}""")
        assert not invalid,invalid
        open_editor()
        # Edit a single native menu record. Both independent header parts
        # see it, including the native responsive menu.
        menu_content=menu["content"]["raw"].replace("Header proof contact","Updated shared contact")
        api("/wp/v2/navigation/"+str(menu_id),"POST",{"content":menu_content})
        for slug in ("header",custom["slug"]):
            assign(slug)
            owner=load()
            assert owner.locator("nav a",has_text="Updated shared contact").count()==1
        assign("header")
        # Real keyboard and pointer in the same live list on phone. Keep
        # native focus restoration and modal state; no custom event handler.
        for width,direction,scheme in ((375,"ltr","light"),(320,"rtl","dark")):
            owner=load(width,scheme)
            front.evaluate("dir=>{document.documentElement.dir=dir}",direction)
            opener=owner.locator(".wp-block-navigation__responsive-container-open")
            expect(opener).to_be_visible()
            target=opener.evaluate(MEASURE)
            assert target["width"]>=43.9 and target["height"]>=43.9,target
            # Verify real traversal to the native menu button, then activation.
            front.evaluate("()=>document.activeElement?.blur()")
            for _ in range(50):
                front.keyboard.press("Tab")
                if opener.evaluate("e=>e===document.activeElement"):
                    break
            else:
                raise AssertionError("Native header launcher not keyboard reachable")
            front.keyboard.press("Enter")
            drawer=owner.locator(".wp-block-navigation__responsive-container.is-menu-open")
            expect(drawer).to_be_visible(timeout=30000)
            expect(drawer.get_by_role("dialog")).to_have_attribute("aria-modal","true")
            rect=drawer.evaluate(MEASURE)
            viewport=front.evaluate("()=>({width:innerWidth,height:innerHeight})")
            assert abs(rect["width"]-min(28*rect["root"],viewport["width"]))<=2,rect
            assert abs((rect["right"] if direction=="ltr" else rect["x"])-(viewport["width"] if direction=="ltr" else 0))<=2,rect
            assert rect["padding"]+rect["border"]+1>=max(rect["radius"],rect["endRadius"]),rect
            assert owner.locator("nav a",has_text="Updated shared contact").count()==1
            # Core expands the same submenu links in mobile mode and hides
            # the redundant desktop submenu icons. Do not change visibility.
            expect(drawer.locator("a",has_text="Header proof first")).to_be_visible()
            for icon in drawer.locator(".wp-block-navigation__submenu-icon").all():
                expect(icon).to_be_hidden()
            close=drawer.locator(".wp-block-navigation__responsive-container-close")
            expect(close).to_be_visible()
            size=close.evaluate(MEASURE)
            assert size["height"]>=43.9 and size["width"]>=43.9,size
            for _ in range(12):
                front.keyboard.press("Tab")
                assert drawer.evaluate("e=>e.contains(document.activeElement)"),"focus escaped native modal"
            front.keyboard.press("Escape")
            expect(drawer).to_have_count(0,timeout=30000)
            expect(opener).to_be_focused()
            opener.click()
            expect(drawer).to_be_visible()
            close.click()
            expect(drawer).to_have_count(0,timeout=30000)
            overflow()
            front.screenshot(path="wordpress-reference-header-"+direction+"-"+engine+".png",full_page=True)
        # At a wide viewport Minimal keeps the same list in a genuinely
        # docked 28rem drawer, not an always-full-screen overlay.
        assign("header-minimal")
        owner=load(1280)
        owner.locator(".wp-block-navigation__responsive-container-open").click()
        drawer=owner.locator(".wp-block-navigation__responsive-container.is-menu-open")
        expect(drawer).to_be_visible()
        d=drawer.evaluate(MEASURE)
        assert abs(d["width"]-28*d["root"])<=2 and abs(d["right"]-1280)<=2,d
        assert d["radius"]>0 and d["endRadius"]==0 and d["padding"]+d["border"]+1>=d["radius"],d
        front.keyboard.press("Escape")
        expect(drawer).to_have_count(0)
        # Optional placements are stored as ordinary native Group style
        # classes. Neither is active on any shipped preset.
        assign(custom["slug"])
        raw=api(header_path+theme+"//"+custom["slug"]+"?context=edit")["content"]["raw"]
        def style_header(style):
            updated=editor.evaluate("""([raw,style])=>{
                const bs=wp.blocks.parse(raw);
                bs[0].attributes.className='uibms-site-header '+style;
                return wp.blocks.serialize(bs);
            }""",[raw,style])
            api(header_path+theme+"//"+custom["slug"],"POST",{"content":updated})
        for style,expected in (("is-style-uibms-header-sticky","sticky"),("is-style-uibms-header-transparent","absolute")):
            style_header(style)
            owner=load(1280)
            header=front.locator("header.wp-block-template-part")
            assert header.evaluate(MEASURE)["position"]==expected
            overflow()
        # Native menu mega style only rearranges visible native submenu.
        mega=editor.evaluate("""raw=>{
            const bs=wp.blocks.parse(raw);
            const f=bs=>bs.flatMap(b=>[b,...f(b.innerBlocks||[])]);
            f(bs).find(b=>b.name==='core/navigation').attributes.className='is-style-uibms-mega';
            return wp.blocks.serialize(bs);
        }""",raw)
        api(header_path+theme+"//"+custom["slug"],"POST",{"content":mega})
        owner=load(1280)
        trigger=owner.locator(".wp-block-navigation-item",has_text="Header proof services").first
        trigger.hover()
        panel=trigger.locator(":scope > .wp-block-navigation__submenu-container")
        expect(panel).to_be_visible(timeout=30000)
        assert panel.evaluate("e=>getComputedStyle(e).display")=="grid"
        assert owner.locator("nav a",has_text="Header proof first").count()==1
        overflow()
        assert api("/wp/v2/pages/"+str(post)+"?context=edit")["content"]["raw"]==baseline_page
        print("PASS WP-06 native header catalogue, custom assignment, shared menu, editor canvas, docked drawer, keyboard focus, sticky/transparent/mega",engine,flush=True)
    finally:
        open_editor()
        # Restore the actual native source/custom state, not just appearance.
        def restore(path,old):
            if old["source"]=="theme":
                api(path,"POST",{"source":"theme"})
            else:
                api(path,"POST",{"content":old["content"]["raw"]})
        restore(template_path,original)
        for slug in touched:
            restore(header_path+theme+"//"+slug,original_parts[slug])
        if custom:
            api(header_path+theme+"//"+custom["slug"]+"?force=true","DELETE")
        if menu_id:
            api("/wp/v2/navigation/"+str(menu_id)+"?force=true","DELETE")
        front.set_viewport_size({"width":1280,"height":900})
        front.emulate_media(color_scheme="light")
        front.reload(wait_until="networkidle")
