"""WP-13: native layout context extensions in the installed editor and frontend."""
import os
from playwright.sync_api import expect
from wordpress_native import global_styles_id, read_styles, save_styles

OWNERS = ("core/group", "core/cover", "core/columns", "core/column")

def verify_native_extensions(editor, front, base, post, engine):
    def reopen(pid=post):
        editor.goto(f"{base}/wp-admin/post.php?post={pid}&action=edit", wait_until="domcontentloaded")
        editor.wait_for_function("""()=>!!wp?.apiFetch&&!!wp.blocks?.getBlockType('core/column')&&
            !!window.UIBMSReferenceGeometryConfig&&!!wp.data.select('core/editor')?.getCurrentPostId?.()""", timeout=90000)
        editor.evaluate("""()=>{for(const scope of ['core','core/edit-post','core/editor'])
            wp.data.dispatch('core/preferences').set(scope,'welcomeGuide',false);}""")

    def api(path, method="GET", data=None):
        return editor.evaluate("([path,method,data])=>wp.apiFetch({path,method,...(data===null?{}:{data})})", [path,method,data])

    def block_id(anchor):
        ids=editor.evaluate("""anchor=>{
            const flat=bs=>bs.flatMap(b=>[b,...flat(b.innerBlocks||[])]);
            return flat(wp.data.select('core/block-editor').getBlocks())
                .filter(b=>b.attributes.anchor===anchor).map(b=>b.clientId);
        }""", anchor)
        assert len(ids)==1,(anchor,ids)
        return ids[0]

    def canvas():
        iframe=editor.frame_locator('iframe[name="editor-canvas"]')
        editor.wait_for_function("""()=>wp.data.select('core/block-editor').getBlocks()
            .some(b=>b.attributes.anchor==='wp13-cover')""",timeout=90000)
        expect(iframe.locator('[data-block="'+block_id("wp13-cover")+'"]')).to_be_visible(timeout=90000)
        editor.wait_for_function("""()=>{
            const f=document.querySelector('iframe[name="editor-canvas"]'),d=f?.contentDocument;
            return d?.readyState==='complete'&&!!d.querySelector('.editor-styles-wrapper')&&
                !!getComputedStyle(d.querySelector('.editor-styles-wrapper')).getPropertyValue('--color-accent').trim();
        }""",timeout=90000)
        return iframe

    def owner(scope, anchor):
        return scope.locator("#"+anchor if scope is front else '[data-block="'+block_id(anchor)+'"]')

    def snapshot(scope, anchor):
        return owner(scope,anchor).evaluate("""e=>{
            const c=getComputedStyle(e),b=e.querySelector('.wp-block-button__link'),s=b&&getComputedStyle(b);
            const probe=e.ownerDocument.createElement('span');
            probe.style.cssText='position:absolute;visibility:hidden;inline-size:calc(var(--radius) * 2);';
            e.append(probe);
            const surface=probe.getBoundingClientRect().width;
            probe.remove();
            return {space:c.getPropertyValue('--space').trim(),radiusToken:c.getPropertyValue('--radius').trim(),
                accent:c.getPropertyValue('--color-accent').trim(),
                density:e.getAttribute('data-density'),shape:e.getAttribute('data-shape'),palette:e.getAttribute('data-palette'),
                radius:parseFloat(c.borderTopLeftRadius),rail:parseFloat(c.paddingInlineStart),border:parseFloat(c.borderInlineStartWidth),
                surface,buttonRadius:s?parseFloat(s.borderTopLeftRadius):null,
                buttonHeight:b?b.getBoundingClientRect().height:null};
        }""")

    def near(a,b,label):
        assert abs(a-b)<=1,(label,a,b)

    def verify(scope,reset=False,cover_density="spacious"):
        cv=snapshot(scope,"wp13-cover")
        columns=snapshot(scope,"wp13-columns")
        first=snapshot(scope,"wp13-first")
        second=snapshot(scope,"wp13-second")
        invalid=snapshot(scope,"wp13-invalid")
        grid=snapshot(scope,"wp13-grid")
        assert cv["density"]==cover_density and cv["shape"]=="sharp" and cv["palette"]=="ocean",cv
        assert cv["space"]==("1.5rem" if cover_density=="spacious" else "0.75rem"),cv
        near(cv["radius"],24,"Cover authored radius wins")
        assert cv["rail"]+cv["border"]+1>=cv["radius"],cv
        near(cv["buttonRadius"],0,"Cover descendant shape")
        assert columns["density"]=="spacious" and columns["shape"]=="sharp",columns
        assert first["density"] is None and first["shape"] is None,first
        assert first["space"]==columns["space"]=="1.5rem" and first["radiusToken"]=="0px",first
        near(first["radius"],0,"local Columns shape starts independent hierarchy")
        near(first["buttonRadius"],0,"inherited first action shape")
        assert second["density"]=="compact" and second["space"]=="0.75rem",second
        assert second["shape"]==(None if reset else "rounded"),second
        assert second["radiusToken"]==("0px" if reset else "0.75rem"),second
        near(second["radius"],second["surface"],"independent Column geometry")
        assert second["rail"]+second["border"]+1>=second["radius"],second
        near(second["buttonRadius"],0 if reset else second["surface"]/2,"independent action shape")
        assert all(invalid[k] is None for k in ("density","shape","palette")),invalid
        assert invalid["space"]==first["space"] and invalid["radiusToken"]==first["radiusToken"],invalid
        near(invalid["radius"],0,"explicit zero remains native")
        assert grid["density"]=="compact" and grid["shape"]=="rounded",grid
        near(grid["buttonRadius"],0,"Grid local native action zero remains")
        for value in (cv,first,second,invalid,grid):
            assert value["buttonHeight"]>=43.9,value
        assert not owner(scope,"wp13-columns").evaluate("e=>e.classList.contains('card')||e.classList.contains('panel')")
        assert owner(scope,"wp13-cover").locator(".wp-block-cover__inner-container").count()==1
        return (cv,columns,first,second,invalid,grid)

    def show_inspector(anchor):
        editor.evaluate("""id=>{
            wp.data.dispatch('core/block-editor').selectBlock(id);
            wp.data.dispatch('core/edit-post').openGeneralSidebar('edit-post/block');
        }""",block_id(anchor))
        panel=editor.get_by_role("button",name="UIBMS appearance context",exact=True)
        expect(panel).to_be_visible(timeout=90000)
        if panel.get_attribute("aria-expanded")!="true":
            panel.click()

    reopen()
    baseline=api("/wp/v2/pages/"+str(post)+"?context=edit")["content"]["raw"]
    record=global_styles_id(editor)
    original=read_styles(editor,record)
    page=None
    try:
        save_styles(editor,record,{}, {})
        reopen()
        native=editor.evaluate("""()=>({
            owners:window.UIBMSReferenceGeometryConfig.contextBlocks,
            schemas:Object.fromEntries(['core/group','core/cover','core/columns','core/column','core/button','core/image','core/media-text','core/paragraph']
                .map(n=>[n,wp.blocks.getBlockType(n).attributes.uibmsContext?.type||null])),
            grid:wp.blocks.getBlockVariations('core/group').some(v=>v.attributes?.layout?.type==='grid'),
            readingTime:!!wp.blocks.getBlockType('core/post-time-to-read')
        })""")
        assert set(native["owners"])==set(OWNERS),native
        assert all(native["schemas"][n]=="object" for n in OWNERS),native
        assert all(v is None for n,v in native["schemas"].items() if n not in OWNERS),native
        assert native["grid"] and native["readingTime"],native
        raw=editor.evaluate("""async mediaId=>{
            const b=(name,a={},kids=[])=>wp.blocks.createBlock('core/'+name,a,kids);
            const text=value=>b('paragraph',{content:value});
            const action=(value,radius)=>b('buttons',{},[b('button',{text:value,url:'#wp13-grid',
                ...(radius===undefined?{}:{style:{border:{radius}}})})]);
            const column=(anchor,context,label,style)=>b('column',{anchor,...(context===undefined?{}:{uibmsContext:context}),
                ...(style?{style}:{})},[text(label),action(label+' action')]);
            const attachment=await wp.apiFetch({path:'/wp/v2/media/'+mediaId});
            const grid=wp.blocks.getBlockVariations('core/group').find(v=>v.attributes?.layout?.type==='grid');
            const blocks=[
                b('cover',{anchor:'wp13-cover',id:mediaId,url:attachment.source_url,dimRatio:30,
                    focalPoint:{x:.25,y:.75},minHeight:200,minHeightUnit:'px',layout:{type:'constrained'},
                    style:{border:{radius:'24px',width:'0px',style:'none'}},
                    uibmsContext:{density:'spacious',shape:'sharp',palette:'ocean'}},
                    [text('Native cover'),action('Cover action')]),
                b('group',{anchor:'wp13-frame',layout:{type:'default'},style:{border:{radius:'64px',width:'2px',style:'solid',color:'#444444'}}},[
                    b('columns',{anchor:'wp13-columns',isStackedOnMobile:true,uibmsContext:{density:'spacious',shape:'sharp'}},[
                        column('wp13-first',undefined,'First'),
                        column('wp13-second',{density:'compact',shape:'rounded'},'Second'),
                        column('wp13-invalid',{density:'invalid',shape:['sharp'],palette:'invalid" onclick="invalid',unknown:'value'},'Third',
                            {border:{radius:'0px',width:'0px',style:'none'}})
                    ])
                ]),
                b('group',{...grid.attributes,anchor:'wp13-grid',uibmsContext:{density:'compact',shape:'rounded'}},
                    [b('group',{layout:{type:'default'}},[text('Native Grid'),action('Grid action','0px')])])
            ];
            const raw=wp.blocks.serialize(blocks);
            const flat=bs=>bs.flatMap(x=>[x,...flat(x.innerBlocks||[])]);
            if(flat(wp.blocks.parse(raw)).some(x=>x.isValid===false))throw Error('Invalid native fixture');
            return raw;
        }""",int(os.environ["WP_TEST_MEDIA"]))
        assert 'uibmsContext' in raw and 'data-density=' not in raw and 'data-shape=' not in raw and '--_uibms-wp-' not in raw
        page=api("/wp/v2/pages","POST",{"title":"WP13 native extension proof","status":"publish","content":raw,"comment_status":"closed"})
        pid=page["id"]
        path="/wp/v2/pages/"+str(pid)
        front.set_viewport_size({"width":1280,"height":900})
        front.goto(page["link"],wait_until="networkidle")
        reopen(pid)
        cv=canvas()
        first=verify(front)
        second=verify(cv)
        for a,b in zip(first,second):
            for key in ("space","radiusToken","accent","density","shape","palette"):
                assert a[key]==b[key],(key,a,b)
            for key in ("radius","rail","buttonRadius","buttonHeight"):
                if a[key] is not None:
                    near(a[key],b[key],"editor/frontend "+key)
        cover_image=front.locator("#wp13-cover img.wp-block-cover__image-background")
        expect(cover_image).to_be_visible()
        cover_image.evaluate("e=>e.decode()")
        assert cover_image.evaluate("e=>e.complete&&e.naturalWidth>0")
        assert front.locator("script[src*='geometry-editor.js']").count()==0
        # The extension preserves native link semantics and focus order.
        cover_action=front.locator("#wp13-cover .wp-block-button__link")
        assert cover_action.get_attribute("href")=="#wp13-grid"
        cover_action.focus()
        expect(cover_action).to_be_focused()
        front.keyboard.press("Tab")
        expect(front.locator("#wp13-first .wp-block-button__link")).to_be_focused()
        # Real sidebar choices modify the native block comment, not saved
        # HTML or public output before the user saves the post.
        show_inspector("wp13-cover")
        density=editor.get_by_label("Density",exact=True)
        expect(density).to_have_value("spacious")
        density.select_option("compact")
        expect(owner(cv,"wp13-cover")).to_have_attribute("data-density","compact")
        expect(owner(front,"wp13-cover")).to_have_attribute("data-density","spacious")
        show_inspector("wp13-second")
        shape=editor.get_by_label("Shape",exact=True)
        expect(shape).to_have_value("rounded")
        shape.select_option("")
        expect(shape).to_have_value("")
        assert api(path+"?context=edit")["content"]["raw"]==raw
        editor.evaluate("async()=>{await wp.data.dispatch('core/editor').savePost()}")
        editor.wait_for_function("()=>!wp.data.select('core/editor').isSavingPost()",timeout=90000)
        saved=api(path+"?context=edit")["content"]["raw"]
        assert saved!=raw and 'data-density=' not in saved and 'data-shape=' not in saved and '--_uibms-wp-' not in saved
        # Native Cover media attributes, native layout and block identity
        # remain unchanged; only the two authored profile fields changed.
        assert editor.evaluate("""([before,after])=>{
            const flat=bs=>bs.flatMap(b=>[b,...flat(b.innerBlocks||[])]);
            const a=flat(wp.blocks.parse(before)),b=flat(wp.blocks.parse(after));
            if(a.length!==b.length||b.some(x=>x.isValid===false))return false;
            const clean=x=>{
                const {uibmsContext,...attributes}=x.attributes;
                return {name:x.name,attributes};
            };
            return JSON.stringify(a.map(clean))===JSON.stringify(b.map(clean));
        }""",[raw,saved])
        front.reload(wait_until="networkidle")
        reopen(pid)
        cv=canvas()
        verify(front,reset=True,cover_density="compact")
        verify(cv,reset=True,cover_density="compact")
        # Narrow physical CSS viewport and enlarged root type (not actual
        # device/zoom evidence). The authored native stacking stays active.
        for direction in ("ltr","rtl"):
            front.set_viewport_size({"width":320,"height":800})
            front.reload(wait_until="networkidle")
            front.evaluate("dir=>{document.documentElement.dir=dir;document.documentElement.style.fontSize='20px'}",direction)
            assert front.evaluate("()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+2"),direction
            assert front.locator("#wp13-columns").evaluate("""e=>{
                const c=e.querySelectorAll(':scope > .wp-block-column');
                return c.length===3&&c[1].getBoundingClientRect().top>=c[0].getBoundingClientRect().bottom-1;
            }"""),direction
            for anchor in ("wp13-cover","wp13-first","wp13-second","wp13-invalid","wp13-grid"):
                assert snapshot(front,anchor)["buttonHeight"]>=43.9,anchor
        reopen()
        assert api("/wp/v2/pages/"+str(post)+"?context=edit")["content"]["raw"]==baseline
        print("PASS WP-13 native Cover, Columns, Column and Grid contexts, independent shape hierarchy, native media, inspector save/reset, portable native content and narrow reflow",engine,flush=True)
    finally:
        reopen()
        save_styles(editor,record,original.get("styles",{}),original.get("settings",{}))
        if page:
            api("/wp/v2/pages/"+str(page["id"])+"?force=true","DELETE")
        front.set_viewport_size({"width":1280,"height":900})
        front.goto(base+"/",wait_until="networkidle")
