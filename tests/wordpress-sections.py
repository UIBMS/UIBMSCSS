"""Native section insertion and full alignment through the real Gutenberg UI.

Run in disposable WP only, in each installed browser/PHP matrix job.
Create a separate page; leave the preceding fixture and saved Global Styles
intact for lifecycle regression. No synthetic CSS or altered saved markup.
"""
import os
from playwright.sync_api import sync_playwright, expect
from wordpress_native import global_styles_id, read_styles

base=os.environ["WP_BASE"]
engine=os.getenv("WP_TEST_BROWSER","chromium")
post=int(os.environ["WP_TEST_PAGE"])
GEOMETRY="""e=>{
    const d=e.ownerDocument,r=e.getBoundingClientRect(),c=getComputedStyle(e);
    const p=e.parentElement,pr=p.getBoundingClientRect(),pc=getComputedStyle(p);
    return {x:r.x,right:r.right,width:r.width,top:r.top,bottom:r.bottom,
        viewport:d.documentElement.clientWidth,parentWidth:pr.width,parentX:pr.x,parentRight:pr.right,
        parentPaddingLeft:parseFloat(pc.paddingLeft),parentPaddingRight:parseFloat(pc.paddingRight),
        paddingLeft:parseFloat(c.paddingLeft),paddingRight:parseFloat(c.paddingRight),
        scroll:d.documentElement.scrollWidth};
}"""
def near(a,b,label,tol=2):
    assert abs(a-b)<=tol,(label,a,b)

def box(loc):
    loc.wait_for(timeout=90000)
    return loc.evaluate(GEOMETRY)

def content_width(page):
    return page.locator("body").evaluate("""e=>{
        const probe=e.ownerDocument.createElement('span');
        probe.style.cssText='position:absolute;visibility:hidden;display:block;inline-size:70ch;max-inline-size:none;min-inline-size:0;padding:0;border:0;box-sizing:content-box;font:inherit;';
        e.append(probe);
        const width=probe.getBoundingClientRect().width;
        probe.remove();
        return width;
    }""")
def full(loc,label):
    m=box(loc)
    near(m["x"],0,label+" start")
    near(m["right"],m["viewport"],label+" end")
    assert m["scroll"]<=m["viewport"]+2,(label,m)
    return m

with sync_playwright() as p:
    browser=getattr(p,engine).launch()
    ctx=browser.new_context(viewport={"width":1440,"height":920},reduced_motion="reduce")
    editor=ctx.new_page()
    front=browser.new_page(viewport={"width":1440,"height":920},reduced_motion="reduce")
    editor.set_default_timeout(45000)
    new_post=None
    try:
        editor.goto(base+"/wp-login.php")
        editor.locator("#user_login").fill(os.environ["WP_TEST_USER"])
        editor.locator("#user_pass").fill(os.environ["WP_TEST_PASSWORD"])
        editor.locator("#wp-submit").click()
        editor.wait_for_url("**/wp-admin/**")
        def open_edit(pid):
            editor.goto(f"{base}/wp-admin/post.php?post={pid}&action=edit",wait_until="domcontentloaded")
            editor.wait_for_function("""()=>!!window.wp?.blocks?.getBlockType('core/group')&&
                !!wp.apiFetch&&!!window.UIBMSReferenceGeometryConfig&&!!wp.data.select('core/editor')?.getCurrentPostId?.()""",timeout=90000)
            editor.evaluate("""()=>{
                for(const scope of ['core','core/edit-post','core/editor']){
                    wp.data.dispatch('core/preferences').set(scope,'welcomeGuide',false);
                }
                wp.data.dispatch('core/preferences').set('core','fixedToolbar',true);
            }""")
            return editor.frame_locator('iframe[name="editor-canvas"]')
        open_edit(post)
        record=global_styles_id(editor)
        before_styles=read_styles(editor,record)
        variants=editor.evaluate("""()=>wp.blocks.getBlockVariations('core/group','inserter').filter(v=>v.name.startsWith('uibms-'))""")
        assert {v["name"] for v in variants}=={"uibms-section","uibms-full-width-container"},variants
        assert all(v["attributes"]["align"]=="full" and "inserter" in v["scope"] for v in variants)
        initial=editor.evaluate("""async ()=>{
            const {createBlock,serialize}=wp.blocks;
            const blocks=[
                createBlock('core/group',{layout:{type:'constrained'},anchor:'native-width-proof'},
                    [createBlock('core/paragraph',{content:'Ordinary native Group width proof.'})]),
                createBlock('core/paragraph',{content:'Section insertion anchor.'})
            ];
            return wp.apiFetch({path:'/wp/v2/pages',method:'POST',
                data:{title:'Section layout test page',status:'publish',content:serialize(blocks)}});
        }""")
        new_post=initial["id"]
        url=base+"/?page_id="+str(new_post)
        canvas=open_edit(new_post)
        ordinary=canvas.locator('[data-type="core/group"]').filter(has_text="Ordinary native Group width proof.").first
        ordinary.wait_for(timeout=90000)
        front.goto(url,wait_until="networkidle")
        initial_rect=box(front.locator("#native-width-proof"))
        near(initial_rect["width"],min(content_width(front),initial_rect["parentWidth"]-initial_rect["parentPaddingLeft"]-initial_rect["parentPaddingRight"]),"ordinary native content width")
        def select_root(needle):
            return editor.evaluate("""text=>{
                const b=wp.data.select('core/block-editor').getBlocks().find(b=>JSON.stringify(b).includes(text));
                if(!b)throw Error('Missing root block '+text);
                wp.data.dispatch('core/block-editor').selectBlock(b.clientId);
                return b.clientId;
            }""",needle)
        ordinary_id=select_root("native-width-proof")
        def choose_alignment(name,value):
            # Real native toolbar and menu; fixed toolbar is only a disposable
            # test user's ordinary editor preference, not theme behavior.
            control=editor.get_by_role("button",name="Align",exact=True)
            control.first.wait_for(timeout=30000)
            control.first.click()
            editor.get_by_role("menuitemradio",name=name,exact=False).first.click()
            editor.wait_for_function("""([id,value])=>
                wp.data.select('core/block-editor').getBlock(id)?.attributes?.align===value
            """,arg=[ordinary_id,value],timeout=30000)
        choose_alignment("Wide width","wide")
        choose_alignment("Full width","full")
        native=canvas.locator('[data-block="'+ordinary_id+'"]')
        n=box(native)
        assert n["width"]>=n["parentWidth"]-n["parentPaddingLeft"]-n["parentPaddingRight"]-2,n
        def save():
            editor.evaluate("""async ()=>{
                await wp.data.dispatch('core/editor').savePost();
                if(wp.data.select('core/editor').didPostSaveRequestFail())throw Error('Native save failed');
            }""")
        save()
        front.reload(wait_until="networkidle")
        full(front.locator("#native-width-proof"),"native toolbar full alignment")
        print("PASS real native Group wide/full toolbar and saved full-bleed output",flush=True)
        def insertion_state():
            # Read-only diagnostics from public native stores. Never repair
            # the block tree by inserting/moving a failed UI insertion.
            return editor.evaluate("""()=>{
                const be=wp.data.select('core/block-editor');
                const flat=(blocks,parent='')=>blocks.flatMap(b=>[
                    {id:b.clientId,name:b.name,parent,align:b.attributes?.align,
                     anchor:b.attributes?.anchor,content:String(b.attributes?.content||'').slice(0,160)},
                    ...flat(b.innerBlocks||[],b.clientId)
                ]);
                const active=document.activeElement;
                return {selected:be.getSelectedBlockClientId(),
                    point:be.getBlockInsertionPoint(),
                    roots:be.getBlocks().map(b=>b.clientId),
                    blocks:flat(be.getBlocks()),
                    notices:(wp.data.select('core/notices')?.getNotices?.()||[]).map(n=>({status:n.status,content:n.content})),
                    focus:{tag:active?.tagName,label:active?.getAttribute('aria-label')},
                    options:[...document.querySelectorAll('.editor-inserter-sidebar [role="option"]')].map(e=>({label:e.getAttribute('aria-label')||e.textContent?.trim(),disabled:e.getAttribute('aria-disabled')}))
                };
            }""")
        def insert(title,marker):
            toggle=editor.locator(".editor-document-tools__inserter-toggle")
            sidebar=editor.locator(".editor-inserter-sidebar")
            search=sidebar.locator(".block-editor-inserter__search input")
            stage="close previous inserter"
            try:
                # Close and observe the previous UI before choosing a new
                # anchor. A focused inner block or stale insertion cue must
                # not silently redirect the next insertion into a Group.
                if toggle.get_attribute("aria-expanded")=="true":
                    toggle.click()
                expect(search).to_be_hidden(timeout=30000)
                stage="focus native root paragraph"
                anchor_id=editor.evaluate("""()=>{
                    const b=wp.data.select('core/block-editor').getBlocks().find(b=>
                        b.name==='core/paragraph'&&String(b.attributes.content).includes('Section insertion anchor.'));
                    if(!b)throw Error('Missing native root paragraph');
                    return b.clientId;
                }""")
                anchor=canvas.locator('[data-block="'+anchor_id+'"]')
                expect(anchor).to_be_visible(timeout=30000)
                # Select using real canvas focus, not just a store dispatch.
                anchor.click(timeout=30000)
                editor.wait_for_function("""id=>{
                    const be=wp.data.select('core/block-editor'),point=be.getBlockInsertionPoint();
                    return be.getSelectedBlockClientId()===id &&
                        be.getBlockRootClientId(id)==='' &&
                        !point.rootClientId && point.index===be.getBlockIndex(id)+1 &&
                        be.canInsertBlockType('core/group','');
                }""",arg=anchor_id,timeout=30000)
                before=insertion_state()
                stage="open native inserter and settle search"
                toggle.click()
                expect(toggle).to_have_attribute("aria-expanded","true",timeout=30000)
                expect(search).to_be_visible(timeout=30000)
                search.fill(title)
                expect(search).to_have_value(title,timeout=30000)
                # Search results and hover preview use native asynchronous
                # rendering. Complete the hover separately before the click,
                # then resolve the exact accessible option again.
                option=sidebar.get_by_role("option",name=title,exact=True)
                expect(option).to_have_count(1,timeout=30000)
                expect(option).to_be_visible(timeout=30000)
                expect(option).to_be_enabled(timeout=30000)
                option.hover(timeout=30000)
                expect(option).to_have_count(1,timeout=30000)
                expect(option).to_be_enabled(timeout=30000)
                stage="verify root insertion context"
                editor.wait_for_function("""id=>{
                    const be=wp.data.select('core/block-editor'),point=be.getBlockInsertionPoint();
                    return be.getSelectedBlockClientId()===id &&
                        !point.rootClientId && be.canInsertBlockType('core/group','');
                }""",arg=anchor_id,timeout=30000)
                stage="click actual native variation"
                print("INSERT before",title, insertion_state(),flush=True)
                option.click(timeout=30000)
                stage="verify newly inserted root block"
                editor.wait_for_function("""([marker,previous])=>wp.data.select('core/block-editor').getBlocks().some(b=>
                    !previous.includes(b.clientId)&&b.name==='core/group'&&JSON.stringify(b.innerBlocks).includes(marker))""",
                    arg=[marker,before["roots"]],timeout=30000)
                inserted=editor.evaluate("""([marker,previous])=>wp.data.select('core/block-editor').getBlocks().filter(b=>
                    !previous.includes(b.clientId)&&b.name==='core/group'&&JSON.stringify(b.innerBlocks).includes(marker)).map(b=>b.clientId)""",
                    [marker,before["roots"]])
                assert len(inserted)==1,(title,inserted,insertion_state())
                print("PASS native variation inserted",title,inserted[0],engine,flush=True)
                if toggle.get_attribute("aria-expanded")=="true":
                    toggle.click()
                expect(search).to_be_hidden(timeout=30000)
                return inserted[0]
            except Exception:
                print("FAIL native variation",title,"stage",stage,engine,flush=True)
                try:
                    print("INSERT failure state",insertion_state(),flush=True)
                except Exception as diagnostic_error:
                    print("Unable to read insertion diagnostic state:",diagnostic_error,flush=True)
                raise
        section_id=insert("UIBMS Section","Section heading")
        container_id=insert("UIBMS Full-width Container","Add your full-width content here.")
        # Put measurable authored content into the inserted native Groups;
        # never calculate a width or inject geometry via JS.
        result=editor.evaluate("""([section,container])=>{
            const be=wp.data.select('core/block-editor'),d=wp.data.dispatch('core/block-editor');
            const a=be.getBlock(section),b=be.getBlock(container);
            if(a.name!=='core/group'||a.attributes.align!=='full'||a.attributes.tagName!=='section'||a.attributes.layout.type!=='constrained'||
               b.name!=='core/group'||b.attributes.align!=='full'||b.attributes.layout.type!=='default')
                throw Error('Native variation attributes not retained');
            d.updateBlockAttributes(section,{anchor:'section-proof',style:{color:{background:'#eeeeee'}}});
            d.updateBlockAttributes(container,{anchor:'container-proof'});
            d.replaceInnerBlocks(container,[wp.blocks.createBlock('core/image',{
                url:location.origin+'/uibms-geometry-test.svg',alt:'Full-width native media',width:'100%'
            })],false);
            // Put both user-inserted native sections adjacent; preserve their
            // actual identity, no replacement with handwritten markup.
            d.moveBlocksToPosition([container],'','',be.getBlockIndex(section)+1);
            return [a.name,b.name];
        }""",[section_id,container_id])
        assert result==["core/group","core/group"]
        save()
        def verify_saved():
            raw=editor.evaluate("""async id=>(await wp.apiFetch({path:'/wp/v2/pages/'+id+'?context=edit'})).content.raw""",new_post)
            assert "wp:uibms/" not in raw and "--_uibms-wp-" not in raw and "uibms-section" not in raw
            valid=editor.evaluate("""raw=>{
                const blocks=wp.blocks.parse(raw),flat=bs=>bs.flatMap(b=>[b,...flat(b.innerBlocks||[])]);
                return flat(blocks).every(b=>b.isValid!==false)&&
                    blocks.filter(b=>b.name==='core/group'&&b.attributes.align==='full').length===3;
            }""",raw)
            assert valid,raw
            return raw
        saved=verify_saved()
        def check_front(title_expected,template_parts,zero_gap=False):
            front.goto(url,wait_until="networkidle")
            expect(front.locator("main")).to_have_count(1)
            assert bool(front.locator("main > .wp-block-post-title").count())==title_expected
            assert bool(front.locator("header.wp-block-template-part").count())==template_parts
            assert bool(front.locator("footer.wp-block-template-part").count())==template_parts
            outer=full(front.locator("#section-proof"),"section outer")
            text=box(front.locator("#section-proof > p"))
            assert front.locator("#section-proof").evaluate("e=>e.tagName==='SECTION'")
            near(text["width"],min(content_width(front),outer["width"]-outer["paddingLeft"]-outer["paddingRight"]),"section inner editorial width")
            edge=full(front.locator("#container-proof"),"unconstrained container")
            img=full(front.locator('#container-proof img[alt="Full-width native media"]'),"native full-width media")
            near(img["width"],edge["width"],"media fills its native container")
            if zero_gap:
                a,b=sorted([outer,edge],key=lambda v:v["top"])
                near(b["top"],a["bottom"],"adjacent sections use native zero template gap")
            return outer,text,edge
        check_front(True,True)
        for template,parts in [("uibms-sections",True),("uibms-canvas",False)]:
            editor.evaluate("""([id,template])=>wp.apiFetch({path:'/wp/v2/pages/'+id,method:'POST',data:{template}})""",[new_post,template])
            canvas=open_edit(new_post)
            expect(canvas.locator('[data-type="core/group"]').filter(has_text="Section heading").first).to_be_visible(timeout=90000)
            assert verify_saved()==saved
            assert editor.evaluate("()=>wp.data.select('core/editor').getEditedPostAttribute('template')")==template
            front.set_viewport_size({"width":1440,"height":920})
            check_front(False,parts,True)
            for width in (320,375,768):
                front.set_viewport_size({"width":width,"height":800})
                for direction in ("ltr","rtl"):
                    front.goto(url,wait_until="networkidle")
                    front.evaluate("d=>document.documentElement.dir=d",direction)
                    # Verify the actual canvas edge and native inset at this
                    # viewport; no overflow hacks or fixed desktop widths.
                    a=full(front.locator("#section-proof"),template+" "+direction)
                    full(front.locator("#container-proof"),template+" media "+direction)
                    full(front.locator("#container-proof img"),template+" image "+direction)
                    t=box(front.locator("#section-proof > p"))
                    assert t["width"]<=a["width"]+2 and t["width"]>0
                    if width==320:
                        front.screenshot(path=f"wordpress-reference-sections-{template}-{direction}.png",full_page=True)
            front.set_viewport_size({"width":1440,"height":920})
            front.goto(url,wait_until="networkidle")
            front.screenshot(path=f"wordpress-reference-sections-{template}.png",full_page=True)
            editor.screenshot(path=f"wordpress-reference-sections-{template}-editor.png")
            print("PASS native template",template,"full width, inner rail, media, zero gap, no overflow and unchanged saved blocks",flush=True)
        assert read_styles(editor,record)==before_styles
        assert not editor.locator("body").evaluate("e=>!!getComputedStyle(e).getPropertyValue('--color-accent').trim()")
        print("PASS native section inserter, independent template selection, default page preserved and no custom saved block dependency",engine,browser.version,flush=True)
    except Exception:
        front.screenshot(path="wordpress-reference-sections-failure-frontend.png",full_page=True)
        editor.screenshot(path="wordpress-reference-sections-failure-editor.png")
        raise
    finally:
        try:
            if new_post:
                editor.goto(f"{base}/wp-admin/post.php?post={post}&action=edit",wait_until="domcontentloaded")
                editor.wait_for_function("()=>!!window.wp?.apiFetch",timeout=90000)
                editor.evaluate("id=>wp.apiFetch({path:'/wp/v2/pages/'+id+'?force=true',method:'DELETE'})",new_post)
        finally:
            browser.close()
