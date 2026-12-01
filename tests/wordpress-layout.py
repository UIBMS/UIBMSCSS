"""Actual native WordPress layout and GEO-002 reflow proof."""
import os
import re
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from wordpress_native import global_styles_id, read_styles, save_styles

base=os.environ["WP_BASE"]
post=int(os.environ["WP_TEST_PAGE"])
edit=f"{base}/wp-admin/post.php?post={post}&action=edit"
site_editor=base+"/wp-admin/site-editor.php?postId=uibms-reference%2F%2Findex&postType=wp_template&canvas=edit"
appearance_url=base+"/wp-admin/themes.php?page=uibms-reference-appearance"
fixture=(Path(__file__).parent/"wordpress-layout-blocks.js").read_text().strip().removesuffix(";")

METRICS="""e=>{
    const d=e.ownerDocument,c=getComputedStyle(e),r=e.getBoundingClientRect();
    const n=k=>parseFloat(c[k]);
    return {x:r.x,right:r.right,y:r.y,bottom:r.bottom,width:r.width,height:r.height,
        inner:e.clientWidth,scroll:e.scrollWidth,left:n('paddingLeft'),rightPadding:n('paddingRight'),
        top:n('paddingTop'),rowGap:n('rowGap'),columnGap:n('columnGap'),
        direction:c.direction,display:c.display,wrap:c.flexWrap,
        root:parseFloat(getComputedStyle(d.documentElement).fontSize),
        viewport:d.documentElement.clientWidth,window:d.defaultView.innerWidth};
}"""

def near(actual,expected,label,tolerance=1.6):
    assert abs(actual-expected)<=tolerance,(label,actual,expected)

def metrics(locator):
    locator.wait_for(timeout=90000)
    return locator.evaluate(METRICS)

def named(scope,selector,text):
    return scope.locator(selector).filter(has_text=text).first

def block(scope,id,selector,text,is_editor):
    return named(scope,selector,text) if is_editor else scope.locator("#"+id)

def group(scope,id,text,is_editor):
    return block(scope,id,".wp-block-group",text,is_editor)

# Measure relative units with the actual typography owner, not a fixed px
# approximation of a character. This DOM probe is test-only and removed.
def css_width(scope,value,editor=False):
    owner=scope.locator(".editor-styles-wrapper" if editor else "body").first
    return owner.evaluate("""(e,value)=>{
        const probe=e.ownerDocument.createElement('span');
        probe.style.cssText='position:absolute;visibility:hidden;display:block;max-inline-size:none;min-inline-size:0;padding:0;border:0;box-sizing:content-box;font:inherit;';
        probe.style.inlineSize=value;
        e.append(probe);
        const width=probe.getBoundingClientRect().width;
        probe.remove();
        return width;
    }""",value)

def layout_rails(scope,content,wide,gutter,editor=False):
    content=css_width(scope,content,editor) if isinstance(content,str) else content
    wide=css_width(scope,wide,editor) if isinstance(wide,str) else wide
    a=group(scope,"normal-rail","Ordinary editorial rail.",editor)
    b=group(scope,"wide-rail","Wide editorial rail.",editor)
    f=group(scope,"full-rail","Full-width editorial section.",editor)
    ar,br,fr=map(metrics,(a,b,f))
    parent=a.evaluate("e=>{const p=e.parentElement,c=getComputedStyle(p),r=p.getBoundingClientRect();return {width:r.width,x:r.x,right:r.right,inner:p.clientWidth,left:parseFloat(c.paddingLeft),padRight:parseFloat(c.paddingRight)}}")
    available=parent["inner"]-parent["left"]-parent["padRight"]
    # Compare against the actual canvas rail, not the outer admin viewport.
    near(ar["width"],min(content,available),"ordinary content rail")
    near(br["width"],min(wide,available),"wide content rail")
    near(ar["x"]+ar["width"]/2,br["x"]+br["width"]/2,"shared center")
    assert fr["width"]+2>=br["width"],("full block constrained by normal rail",fr,br)
    near(parent["left"],gutter,"root left gutter")
    near(parent["padRight"],gutter,"root right gutter")
    if not editor:
        shell=metrics(scope.locator(".wp-site-blocks"))
        near(fr["x"],shell["x"],"full-width owning shell left edge")
        near(fr["right"],shell["right"],"full-width owning shell right edge")
        title=metrics(scope.locator("main > .wp-block-post-title").first)
        near(title["x"],ar["x"],"native main title shares editorial rail")
        near(title["width"],ar["width"],"native title rail width")
        inner=metrics(f.locator("p",has_text="Full-width editorial section."))
        near(inner["x"],ar["x"],"full section restores inner text rail")
        near(inner["width"],ar["width"],"full section text width")
    return ar,br,fr

def vertical_gap(elements,expected,label):
    boxes=[metrics(e) for e in elements]
    assert len(boxes)>=2,label
    for previous,current in zip(boxes,boxes[1:]):
        near(current["y"]-previous["bottom"],expected,label)

def gap_checks(scope,root_gap,editor=False):
    f=group(scope,"flow-gap","Flow first paragraph.",editor)
    vertical_gap([f.locator("p",has_text="Flow first paragraph."),f.locator("h3",has_text="Flow second heading."),f.locator("p",has_text="Flow third paragraph.")],root_gap,"one flow margin gap")
    manual=group(scope,"manual-gap","Manual first paragraph.",editor)
    near(metrics(manual)["left"],8,"manual local padding")
    vertical_gap([manual.locator("p",has_text="Manual first paragraph."),manual.locator("p",has_text="Manual second paragraph.")],0,"explicit zero block gap")
    st=group(scope,"stack-gap","Stack alpha",editor)
    sm=metrics(st)
    near(sm["rowGap"],17,"native stack gap")
    vertical_gap([st.locator("p",has_text="Stack "+word) for word in ("alpha","beta","gamma")],17,"stack has no duplicate text margins")
    row=group(scope,"row-gap","Row alpha",editor)
    rm=metrics(row)
    near(rm["rowGap"],18,"native row gap")
    near(rm["columnGap"],22,"native column gap")
    a,b=map(metrics,(row.locator("p",has_text="Row alpha"),row.locator("p",has_text="Row beta")))
    if abs(a["y"]-b["y"])<2:
        first,second=sorted((a,b),key=lambda x:x["x"])
        near(second["x"]-first["right"],22,"row has no duplicate margins")

def columns(scope,id,text,editor=False):
    owner=block(scope,id,".wp-block-columns",text,editor)
    m=metrics(owner)
    children=owner.locator(":scope > .wp-block-column")
    assert children.count()==2,(id,"expected native direct columns",children.count())
    a,b=metrics(children.nth(0)),metrics(children.nth(1))
    return m,a,b

def columns_check(scope,editor=False):
    auto,a,b=columns(scope,"auto-columns","Automatic first column.",editor)
    near(auto["columnGap"],22,"native Columns horizontal gap")
    near(auto["rowGap"],18,"native Columns vertical gap")
    # Native 782px viewport stack remains. Above that breakpoint, the
    # source-derived 16rem useful minimum plus actual gap owns wrapping.
    should_stack=auto["window"]<782 or auto["inner"]+1 < 32*auto["root"]+auto["columnGap"]
    if should_stack:
        near(b["y"]-a["bottom"],18,"automatic Columns stack gap")
        near(a["width"],b["width"],"stacked equal widths")
    else:
        near(a["y"],b["y"],"automatic Columns share row")
        near(a["width"],b["width"],"equal column distribution")
        first,second=sorted((a,b),key=lambda x:x["x"])
        near(second["x"]-first["right"],22,"actual flex gap")
    nested,n1,n2=columns(scope,"nested-columns","Nested first column.",editor)
    assert nested["width"]<=20*nested["root"]+2,("native local content width",nested)
    near(n2["y"]-n1["bottom"],18,"narrow desktop nested Columns stack")
    no,x,y=columns(scope,"no-stack-columns","No stack A",editor)
    near(x["y"],y["y"],"native no-stack override")
    assert no["wrap"]=="nowrap"
    ratio,r1,r2=columns(scope,"ratio-columns","Ratio first column.",editor)
    if ratio["window"]>=782:
        near(r1["y"],r2["y"],"authored column ratio retained")
        near(r1["width"],.35*ratio["inner"],"explicit 35 percent column",2)
    for m in (auto,nested,no,ratio):
        assert m["scroll"]<=m["inner"]+2,("column overflow",m)

def media_check(scope,id,text,editor=False,stacked=True,direction="ltr",density_space=12):
    owner=block(scope,id,".wp-block-media-text",text,editor)
    m=metrics(owner)
    image=metrics(owner.locator(":scope > .wp-block-media-text__media"))
    content=metrics(owner.locator(":scope > .wp-block-media-text__content"))
    if stacked:
        assert content["y"]>=image["bottom"]-2,("Media/Text should stack at its available width",id,m,image,content)
        near(content["width"],m["inner"],id+" stacked text width")
    else:
        assert image["x"]>=content["right"]-2 or content["x"]>=image["right"]-2,("native side by side media layout",id,m,image,content)
    near(content["left"],density_space,id+" inherited content inset")
    near(content["rightPadding"],density_space,id+" inherited opposite inset")
    assert content["direction"]==direction,(id,content)
    assert m["scroll"]<=m["inner"]+2,("media layout overflow",id,m)
    return m,image,content

def layout_checks(scope,content,wide,gutter,gap,editor=False,direction="ltr",density_space=12):
    rails=layout_rails(scope,content,wide,gutter,editor)
    gap_checks(scope,gap,editor)
    columns_check(scope,editor)
    media_check(scope,"nested-media","Nested media content.",editor,True,direction,density_space)
    owner=block(scope,"wide-media",".wp-block-media-text","Wide media content.",editor)
    m=metrics(owner)
    stack=m["window"]<=600 or m["inner"]<=600
    m,media,text=media_check(scope,"wide-media","Wide media content.",editor,stack,direction,density_space)
    if not stack:
        assert media["x"]>=text["right"]-2,("explicit right media placement",media,text)
        near(media["width"],.4*m["inner"],"native 40 percent media ratio",2)
    media_check(scope,"no-stack-media","No stack media.",editor,False,direction,density_space)
    grid=group(scope,"auto-grid","Grid alpha",editor)
    gm=metrics(grid)
    near(gm["columnGap"],14,"native Grid local gap")
    ga,gb=map(metrics,(grid.locator("p",has_text="Grid alpha"),grid.locator("p",has_text="Grid beta")))
    if gm["inner"]<20*gm["root"]+14-1:
        near(gb["y"]-ga["bottom"],14,"native automatic grid reflow")
    else:
        near(ga["y"],gb["y"],"native grid multiple tracks")
    cover=block(scope,"full-cover",".wp-block-cover","Full width cover content.",editor)
    cm=metrics(cover)
    assert cm["height"]>=179 and cm["width"]+2>=rails[1]["width"],("native full Cover",cm)
    assert cover.locator(".wp-block-cover__inner-container").count()==1
    assert scope.locator(".wp-block-post-template").count()>=1
    assert scope.locator(".wp-block-term-template").count()>=1
    if not editor:
        for cls in (".wp-block-post-template",".wp-block-term-template"):
            collection=scope.locator(cls).first
            assert collection.evaluate("e=>e.tagName==='UL' && e.children.length>=2"),cls
            m=metrics(collection)
            near(m["columnGap"],14,cls+" native collection gap")
            assert m["scroll"]<=m["inner"]+2,(cls,m)
        assert scope.evaluate("()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+2"),"document horizontal overflow"
    return rails

def navigation_check(page):
    nav=named(page,".wp-block-navigation","Layout home")
    opener=nav.locator(".wp-block-navigation__responsive-container-open")
    expect(opener).to_be_visible()
    opener.click()
    overlay=nav.locator(".wp-block-navigation__responsive-container")
    expect(overlay).to_have_class(re.compile("is-menu-open"))
    expect(overlay.get_by_role("link",name="Layout home")).to_be_visible()
    close=overlay.locator(".wp-block-navigation__responsive-container-close")
    expect(close).to_be_visible()
    close.focus()
    page.keyboard.press("Escape")
    expect(overlay).not_to_have_class(re.compile("is-menu-open"))
    expect(opener).to_be_visible()

with sync_playwright() as p:
    browser=p.chromium.launch()
    context=browser.new_context(viewport={"width":1440,"height":900},reduced_motion="reduce")
    editor=context.new_page()
    front=browser.new_page(viewport={"width":1440,"height":900},reduced_motion="reduce")
    editor.set_default_timeout(45000)
    editor.on("pageerror",lambda e: print("Layout editor error:",e,flush=True))
    def choose_density(density):
        editor.goto(appearance_url)
        editor.locator("#uibms-appearance-density").select_option(density)
        editor.locator("#submit").click()
        editor.wait_for_url("**/themes.php?page=uibms-reference-appearance**")
        expect(editor.locator("#uibms-appearance-density")).to_have_value(density)
    def choose_site_layout(value):
        editor.goto(appearance_url)
        editor.locator("#uibms-appearance-site-layout").select_option(value)
        editor.locator("#submit").click()
        editor.wait_for_url("**/themes.php?page=uibms-reference-appearance**")
        expect(editor.locator("#uibms-appearance-site-layout")).to_have_value(value)
    def reload_views():
        front.goto(base+"/",wait_until="networkidle")
        editor.goto(edit,wait_until="domcontentloaded")
        canvas=editor.frame_locator('iframe[name="editor-canvas"]')
        named(canvas,"p","Ordinary editorial rail.").wait_for(timeout=90000)
        assert canvas.get_by_text("This block has encountered an error and cannot be previewed.",exact=False).count()==0
        assert not editor.locator("body").evaluate("e=>!!getComputedStyle(e).getPropertyValue('--color-accent').trim()")
        return canvas
    def verify(content,wide,gutter,gap,stage,density_space=12):
        front.set_viewport_size({"width":1440,"height":900})
        canvas=reload_views()
        layout_checks(front,content,wide,gutter,gap,False,"ltr",density_space)
        layout_checks(canvas,content,wide,gutter,gap,True,"ltr",density_space)
        print(stage+" actual native rails, spacing, nested responsive layout and editor parity passed.",flush=True)
        return canvas
    try:
        editor.goto(base+"/wp-login.php")
        editor.locator("#user_login").fill(os.environ["WP_TEST_USER"])
        editor.locator("#user_pass").fill(os.environ["WP_TEST_PASSWORD"])
        editor.locator("#wp-submit").click()
        editor.wait_for_url("**/wp-admin/**")
        editor.goto(edit,wait_until="domcontentloaded")
        editor.wait_for_function("()=>!!window.wp?.blocks?.getBlockType('core/terms-query')&&!!wp.apiFetch",timeout=90000)
        assert editor.evaluate(fixture,post)>=40
        record=global_styles_id(editor)
        original=read_styles(editor,record)
        try:
            verify("70ch","80rem",12,12,"Inherited compact layout")
            # Keep all native content untouched while switching the shell.
            # Prove an owning region, not a viewport-based breakout, at large
            # and mobile widths. The post canvas must use the same max width.
            editor.set_viewport_size({"width":1920,"height":900})
            for value in ("fluid","contained","boxed"):
                choose_site_layout(value)
                for width in (1800,375):
                    front.set_viewport_size({"width":width,"height":900})
                    canvas=reload_views()
                    shell=metrics(front.locator(".wp-site-blocks"))
                    viewport=shell["viewport"]
                    gap=12 if value=="boxed" else 0
                    maximum=viewport if value=="fluid" else 90*shell["root"]
                    expected=min(maximum,viewport-2*gap)
                    near(shell["width"],expected,value+" native website shell width")
                    near(shell["x"],(viewport-expected)/2,value+" centered website shell")
                    layout_rails(front,"70ch","80rem",12)
                    assert front.evaluate("()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+2"),value
                    root=canvas.locator(".is-root-container").first
                    rm=metrics(root)
                    parent_width=root.evaluate("e=>{const p=e.parentElement,c=getComputedStyle(p);return p.clientWidth-parseFloat(c.paddingLeft)-parseFloat(c.paddingRight)}")
                    editor_expected=min(parent_width if value=="fluid" else 90*rm["root"],parent_width-2*gap)
                    near(rm["width"],editor_expected,value+" native editor shell")
                    layout_rails(canvas,"70ch","80rem",12,True)
                print("PASS",value,"shell, full alignment in owning region, native editor and mobile",flush=True)
            # A native custom setting can change the outer width without
            # copying native Global Styles into the supplementary option.
            editor.goto(edit,wait_until="domcontentloaded")
            editor.wait_for_function("()=>!!wp?.apiFetch",timeout=90000)
            custom_settings={**original.get("settings",{}),"custom":{"uibms":{"siteWidth":"76rem"}}}
            save_styles(editor,record,original.get("styles",{}),custom_settings)
            front.set_viewport_size({"width":1800,"height":900})
            front.goto(base+"/",wait_until="networkidle")
            near(metrics(front.locator(".wp-site-blocks"))["width"],76*16,"native custom site width")
            layout_rails(front,"70ch","80rem",12)
            save_styles(editor,record,original.get("styles",{}),original.get("settings",{}))
            # A short native page has a footer at the shell's bottom, without
            # a fixed/sticky footer or an imposed height on long sections.
            short=editor.evaluate("""async ()=>wp.apiFetch({path:'/wp/v2/pages',method:'POST',
                data:{title:'Short layout proof',status:'publish',content:wp.blocks.serialize([wp.blocks.createBlock('core/paragraph',{content:'Short native page.'})])}})""")
            try:
                for value in ("fluid","contained","boxed"):
                    choose_site_layout(value)
                    front.set_viewport_size({"width":1800,"height":900})
                    front.goto(base+"/?page_id="+str(short["id"]),wait_until="networkidle")
                    shell=metrics(front.locator(".wp-site-blocks"))
                    footer=metrics(front.locator(".wp-site-blocks > footer"))
                    near(shell["bottom"],900-(12 if value=="boxed" else 0),value+" short page shell bottom")
                    near(footer["bottom"],shell["bottom"],value+" short-page footer bottom")
                    assert front.locator("footer").first.evaluate("e=>!['fixed','sticky'].includes(getComputedStyle(e).position)")
            finally:
                editor.goto(edit,wait_until="domcontentloaded")
                editor.wait_for_function("()=>!!wp?.apiFetch",timeout=90000)
                editor.evaluate("id=>wp.apiFetch({path:'/wp/v2/pages/'+id+'?force=true',method:'DELETE'})",short["id"])
                choose_site_layout("fluid")
            editor.set_viewport_size({"width":1440,"height":900})
            # Seed a non-default native rem value, then prove the ordinary
            # Site Editor controls actually change it. 70ch is not a rem.
            editor.goto(edit,wait_until="domcontentloaded")
            editor.wait_for_function("()=>!!wp?.apiFetch",timeout=90000)
            save_styles(editor,record,original.get("styles",{}),{**original.get("settings",{}),"layout":{"contentSize":"37rem","wideSize":"63rem"}})
            # Exercise the native Site Editor controls, not a separate form.
            editor.goto(site_editor,wait_until="domcontentloaded")
            editor.wait_for_function("()=>!!wp?.data?.select('core/preferences')&&!!wp?.apiFetch",timeout=90000)
            editor.evaluate("""()=>['welcomeGuide','welcomeGuideStyles','welcomeGuidePage','welcomeGuideTemplate'].forEach(k=>wp.data.dispatch('core/preferences').set('core/edit-site',k,false))""")
            top=editor.get_by_role("region",name="Editor top bar")
            top.get_by_role("button",name="Styles",exact=True).click(timeout=90000)
            editor.get_by_role("button",name="Layout",exact=True).click()
            content_input=editor.get_by_label("Content width",exact=True)
            wide_input=editor.get_by_label("Wide width",exact=True)
            expect(content_input).to_be_visible()
            expect(wide_input).to_be_visible()
            expect(editor.get_by_text("Padding",exact=True).first).to_be_visible()
            expect(editor.get_by_text("Block spacing",exact=True).first).to_be_visible()
            content_input.fill("38")
            content_input.press("Tab")
            wide_input.fill("64")
            wide_input.press("Tab")
            editor.wait_for_function("""id=>{
                const v=wp.data.select('core').getEditedEntityRecord('root','globalStyles',id)?.settings?.layout;
                return v?.contentSize==='38rem'&&v?.wideSize==='64rem';
            }""",arg=record,timeout=15000)
            editor.screenshot(path="wordpress-reference-layout-native-settings.png")
            top.get_by_role("button",name="Save",exact=True).click()
            panel=editor.get_by_role("region",name=re.compile("Editor publish|Save panel"))
            panel.get_by_role("button",name="Save",exact=True).click()
            expect(top.get_by_role("button",name="Save",exact=True)).to_be_disabled(timeout=90000)
            saved=read_styles(editor,record)
            assert saved["settings"]["layout"]["contentSize"]=="38rem",saved
            assert saved["settings"]["layout"]["wideSize"]=="64rem",saved
            print("Native Site Editor content and wide width controls saved.",flush=True)
            verify(608,1024,12,12,"Native custom widths")
            styles={"spacing":{"blockGap":"20px","padding":{"left":"24px","right":"24px","top":"0px","bottom":"0px"}}}
            save_styles(editor,record,styles,saved["settings"])
            verify(608,1024,24,20,"Native custom gutter and gap")
            front.screenshot(path="wordpress-reference-layout-desktop.png",full_page=True)
            editor.screenshot(path="wordpress-reference-layout-editor.png")
            # Explicit native widths/gutters/gap remain independent of density.
            choose_density("spacious")
            verify(608,1024,24,20,"Explicit settings over spacious profile",24)
            # Authored large text and all target front-end widths. Direction
            # is changed on the test document to exercise logical geometry.
            styles["typography"]={"fontSize":"2rem","lineHeight":"1.6"}
            save_styles(editor,record,styles,saved["settings"])
            for width in (320,375,768,1024,1440):
                front.set_viewport_size({"width":width,"height":900})
                for direction in ("ltr","rtl"):
                    front.goto(base+"/",wait_until="networkidle")
                    front.evaluate("d=>document.documentElement.dir=d",direction)
                    layout_checks(front,608,1024,24,20,False,direction,24)
                    if width in (320,375):
                        navigation_check(front)
                    if width in (320,1440):
                        front.screenshot(path=f"wordpress-reference-layout-{width}-{direction}.png",full_page=True)
                print(f"{width}px frontend, enlarged text, LTR/RTL passed.",flush=True)
            # Explicit values reset to the CURRENT profile, not a copied
            # historical value. Test saved global reset and native local gaps.
            save_styles(editor,record,{},original.get("settings",{}))
            verify("70ch","80rem",24,24,"Native reset to spacious profile",24)
            choose_density("compact")
            canvas=verify("70ch","80rem",12,12,"Native reset to compact profile")
            assert editor.evaluate("""()=>{
                const flat=bs=>bs.flatMap(b=>[b,...flat(b.innerBlocks||[])]);
                const blocks=wp.data.select('core/block-editor').getBlocks();
                const saved=wp.blocks.serialize(blocks);
                return flat(blocks).every(b=>b.isValid!==false)&&!saved.includes('uibms-wp-media-text')&&!saved.includes('--_uibms-wp-');
            }""")
            print("Native layout settings, one gap owner, responsive nesting, editable markup and reset passed.",flush=True)
        finally:
            editor.goto(edit,wait_until="domcontentloaded")
            editor.wait_for_function("()=>!!wp?.apiFetch",timeout=90000)
            save_styles(editor,record,original.get("styles",{}),original.get("settings",{}))
            choose_density("compact")
            choose_site_layout("fluid")
    except Exception:
        editor.screenshot(path="wordpress-reference-layout-failure-editor.png")
        front.screenshot(path="wordpress-reference-layout-failure-frontend.png",full_page=True)
        raise
    finally:
        browser.close()
