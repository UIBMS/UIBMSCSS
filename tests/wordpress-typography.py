"""Verify native WordPress typography, real Font Library and GEO-002 line boxes."""
import os
import re
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright, expect
from wordpress_native import global_styles_id, read_styles, save_styles

base=os.environ["WP_BASE"]
post=int(os.environ["WP_TEST_PAGE"])
edit=f"{base}/wp-admin/post.php?post={post}&action=edit"
site_editor=base+"/wp-admin/site-editor.php?postId=uibms-reference%2F%2Findex&postType=wp_template&canvas=edit"
fixture=(Path(__file__).parent/"wordpress-typography-blocks.js").read_text().strip().removesuffix(";")
font_path=Path(os.environ["WP_ROOT"])/"wp-content/themes/twentytwentyfive/assets/fonts/manrope/Manrope-VariableFont_wght.woff2"
assert font_path.is_file(), "Expected the OFL Manrope variable font in the bundled WordPress test theme"
STYLE="""e=>{
    const c=getComputedStyle(e), r=e.getBoundingClientRect();
    const num=k=>parseFloat(c[k]);
    return {family:c.fontFamily,size:num('fontSize'),line:num('lineHeight'),weight:c.fontWeight,
        letter:c.letterSpacing,align:c.textAlign,radius:num('borderTopLeftRadius'),
        border:num('borderLeftWidth'),left:num('paddingInlineStart'),right:num('paddingInlineEnd'),
        top:num('paddingBlockStart'),bottom:num('paddingBlockEnd'),target:num('minBlockSize'),
        width:r.width,height:r.height,scroll:e.scrollWidth,client:e.clientWidth,
        root:parseFloat(getComputedStyle(e.ownerDocument.documentElement).fontSize),
        viewport:e.ownerDocument.documentElement.clientWidth,space:c.getPropertyValue('--space').trim()};
}"""

def near(actual,expected,label,tolerance=0.6):
    assert abs(actual-expected)<=tolerance,(label,actual,expected)

def item(scope,text,selector):
    loc=scope.locator(selector,has_text=text).first
    loc.wait_for(timeout=90000)
    return loc

def measure(scope,text,selector):
    return item(scope,text,selector).evaluate(STYLE)

def family_is(style,name):
    assert name.lower() in style["family"].lower(),(name,style)

def rail(style,label):
    # Independent test of the maintained source's bounded single-line pill
    # relation: the owning line box, actual padding, border and target.
    assert style["height"]>=43.9 and style["width"]>=43.9,(label,style)
    expected=max(2*style["top"],min(style["radius"],max(style["line"]/2+style["top"]+style["border"],style["target"]/2))-style["border"])
    near(style["left"],expected,label+" inline start")
    near(style["right"],expected,label+" inline end")
    assert style["scroll"]<=style["client"]+2,(label,"overflow",style)

def check(scope,body_size,body_family,body_lh,h2=None,caption_ratio=.875,stage=""):
    body=measure(scope,"Inherited body typography sample.","p")
    near(body["size"],body_size,stage+" body size")
    near(body["line"],body_size*body_lh,stage+" body line-height")
    family_is(body,body_family)
    assert body["weight"]=="400" and body["letter"]=="normal",(stage,body)
    inline=measure(scope,"inline monospace sample","code")
    family_is(inline,"monospace")
    default_code=measure(scope,"default code sample",".wp-block-code")
    family_is(default_code,"monospace")
    near(default_code["size"],body_size*.9375,stage+" source-relative code")
    code_child=measure(scope,"default code sample",".wp-block-code code")
    near(code_child["size"],default_code["size"],stage+" no double relative code size")
    family_is(code_child,"monospace")
    formatted=measure(scope,"preformatted sample",".wp-block-preformatted")
    family_is(formatted,"monospace")
    near(formatted["size"],body_size*.9375,stage+" source-relative preformatted")
    authored=measure(scope,"authored code sample",".wp-block-code code")
    family_is(authored,"Georgia")
    near(authored["size"],21,stage+" authored code size")
    near(authored["line"],21*1.4,stage+" authored code line box")
    fixed_h3=measure(scope,"Independent H3 size preset.","p")
    near(fixed_h3["size"],1.375*fixed_h3["root"],stage+" independent H3 preset")
    headings=[measure(scope,f"Typography heading {i}",f"h{i}") for i in range(1,7)]
    if h2 is not None:
        near(headings[1]["size"],h2,stage+" H2 independent size")
        assert headings[1]["weight"]=="700",(stage,headings[1])
        near(headings[1]["line"],h2*1.25,stage+" H2 line height")
        near(float(headings[1]["letter"].removesuffix("px")),h2*.02,stage+" H2 letter spacing")
    local=measure(scope,"Local H2 override","h2")
    near(local["size"],26,stage+" explicit H2 size")
    near(local["line"],26*1.4,stage+" explicit H2 line height")
    assert local["weight"]=="700" and local["align"]=="center",(stage,local)
    family_is(local,"monospace")
    fixed=measure(scope,"Fixed preset text.","p")
    near(fixed["size"],fixed["root"],stage+" fixed root-relative preset")
    fluid=measure(scope,"Fluid preset text.","p")
    # H2 clamp is source-derived. Compare bounded fluid preset against its
    # own viewport, rather than assuming equal editor and frontend widths.
    assert 1.5*fluid["root"]-.6<=fluid["size"]<=2*fluid["root"]+.6,(stage,fluid)
    caption=measure(scope,"Native image caption.","figcaption")
    near(caption["size"],body_size*caption_ratio,stage+" relative caption")
    action=measure(scope,"Responsive typography action",".wp-block-button__link")
    near(action["size"],body_size,stage+" inherited button type")
    near(action["line"],body_size*body_lh,stage+" inherited button line height")
    family_is(action,body_family)
    rail(action,stage+" inherited button")
    local_action=measure(scope,"Local typography action",".wp-block-button__link")
    near(local_action["size"],14,stage+" local button type")
    near(local_action["line"],21,stage+" local button line height")
    rail(local_action,stage+" local button")
    # Search uses native input/submit semantics and inherited type.
    field=scope.locator(".wp-block-search__input").first.evaluate(STYLE)
    near(field["size"],body_size,stage+" field type")
    assert field["height"]>=43.9,(stage,field)
    return {"body":body,"headings":headings,"fluid":fluid,"action":action,"local_action":local_action}

def headings_independent(before,after,stage):
    for i in (0,2,3,4,5):
        near(after["headings"][i]["size"],before["headings"][i]["size"],stage+f" H{i+1} size unchanged")
    near(after["body"]["root"],before["body"]["root"],stage+" HTML root unaffected")
    assert after["body"]["space"]==before["body"]["space"],(stage,"density changed")

def font_loaded(scope):
    result=scope.locator("body").evaluate("""async e=>{
        const d=e.ownerDocument;
        await d.fonts.load('500 20px Manrope','Typography');
        await d.fonts.ready;
        return [...d.fonts].filter(f=>f.family.toLowerCase().includes('manrope')).map(f=>({status:f.status,weight:f.weight}));
    }""")
    assert any(f["status"]=="loaded" and f["weight"]=="200 800" for f in result),("variable font was not loaded",result)

with sync_playwright() as p:
    browser=p.chromium.launch()
    context=browser.new_context(viewport={"width":1280,"height":900},reduced_motion="reduce")
    editor=context.new_page()
    front=browser.new_page(viewport={"width":1280,"height":900},reduced_motion="reduce")
    editor.set_default_timeout(45000)
    editor.on("pageerror",lambda e: print("Typography editor error:",e,flush=True))
    font_requests=[]
    front.on("request",lambda r:font_requests.append(r.url) if r.resource_type=="font" else None)
    def reload_views():
        front.goto(base+"/",wait_until="networkidle")
        editor.goto(edit,wait_until="domcontentloaded")
        canvas=editor.frame_locator('iframe[name="editor-canvas"]')
        item(canvas,"Inherited body typography sample.","p")
        assert canvas.get_by_text("This block has encountered an error and cannot be previewed.",exact=False).count()==0
        assert not editor.locator("body").evaluate("e=>!!getComputedStyle(e).getPropertyValue('--color-accent').trim()")
        return canvas
    def verify(size,family,line,h2=None,caption=.875,stage=""):
        canvas=reload_views()
        a=check(front,size,family,line,h2,caption,stage+" frontend")
        b=check(canvas,size,family,line,h2,caption,stage+" editor")
        near(a["action"]["left"],b["action"]["left"],stage+" editor/frontend rail")
        near(a["action"]["height"],b["action"]["height"],stage+" editor/frontend target")
        print(stage+" actual WordPress typography and GEO-002 geometry passed.",flush=True)
        return a,b,canvas
    try:
        editor.goto(base+"/wp-login.php")
        editor.locator("#user_login").fill(os.environ["WP_TEST_USER"])
        editor.locator("#user_pass").fill(os.environ["WP_TEST_PASSWORD"])
        editor.locator("#wp-submit").click()
        editor.wait_for_url("**/wp-admin/**")
        editor.goto(edit,wait_until="domcontentloaded")
        editor.wait_for_function("()=>!!window.wp?.blocks?.getBlockType('core/heading')&&!!wp.apiFetch",timeout=90000)
        assert editor.evaluate(fixture,post)>=15
        record=global_styles_id(editor)
        original=read_styles(editor,record)
        try:
            a0,b0,_=verify(16,"system-ui",1.6,stage="Profile defaults")
            for scope in (front, editor.frame_locator('iframe[name="editor-canvas"]')):
                for level in range(1,7):
                    heading=measure(scope,f"Typography heading {level}",f"h{level}")
                    family_is(heading,"system-ui")
                    assert heading["weight"]=="650" and heading["letter"]=="normal",heading
                    near(heading["line"],heading["size"]*1.2,"factory heading line-height")
            assert not font_requests,("factory system fonts made network requests",font_requests)
            default_fluid=a0["fluid"]["size"]
            # Native preset is independent of root profile; test fluid response.
            front.set_viewport_size({"width":320,"height":850})
            front.reload(wait_until="networkidle")
            narrow=measure(front,"Fluid preset text.","p")
            assert narrow["size"]<default_fluid,(narrow,default_fluid)
            near(narrow["size"],1.5*narrow["root"],"fluid lower bound")
            front.set_viewport_size({"width":1280,"height":900})
            styles={
                "typography":{"fontFamily":"var(--wp--preset--font-family--uibms-serif)","fontSize":"1.25rem","lineHeight":"1.8"},
                "elements":{"h2":{"typography":{"fontSize":"30px","fontWeight":"700","lineHeight":"1.25","letterSpacing":"0.02em"}},
                            "caption":{"typography":{"fontSize":"0.75em"}}}
            }
            save_styles(editor,record,styles)
            a1,b1,_=verify(20,"Georgia",1.8,30,.75,"Global body and independent H2")
            headings_independent(a0,a1,"frontend")
            headings_independent(b0,b1,"editor")
            assert a1["action"]["left"]>a0["action"]["left"],("line-height must change automatic pill rail",a0["action"],a1["action"])
            # Native Site Editor: upload a real local variable font through the
            # stock Font Library and choose it from the stock text font picker.
            editor.goto(site_editor,wait_until="domcontentloaded")
            editor.wait_for_function("()=>!!wp?.data?.select('core/preferences')&&!!wp?.apiFetch",timeout=90000)
            editor.evaluate("""()=>['welcomeGuide','welcomeGuideStyles','welcomeGuidePage','welcomeGuideTemplate'].forEach(k=>wp.data.dispatch('core/preferences').set('core/edit-site',k,false))""")
            top=editor.get_by_role("region",name="Editor top bar")
            top.get_by_role("button",name="Styles",exact=True).click(timeout=90000)
            editor.get_by_role("button",name="Typography",exact=True).click()
            editor.get_by_role("button",name="Manage fonts",exact=True).click()
            expect(editor.get_by_role("dialog")).to_be_visible(timeout=45000)
            editor.get_by_role("tab",name="Upload",exact=True).click()
            with editor.expect_file_chooser(timeout=45000) as choice:
                editor.get_by_role("button",name="Upload font",exact=True).click()
            choice.value.set_files(str(font_path))
            expect(editor.get_by_text("Fonts were installed successfully.",exact=True)).to_be_visible(timeout=90000)
            editor.get_by_role("tab",name="Library",exact=True).click()
            editor.get_by_role("button",name=re.compile("Manrope",re.I)).first.wait_for(timeout=45000)
            editor.screenshot(path="wordpress-reference-typography-font-library.png")
            editor.get_by_role("dialog").get_by_role("button",name="Close",exact=True).click()
            editor.get_by_role("button",name="Text",exact=True).click()
            editor.get_by_role("combobox",name="Font",exact=True).click()
            editor.get_by_role("option",name="Manrope",exact=True).click()
            top.get_by_role("button",name="Save",exact=True).click()
            save_panel=editor.get_by_role("region",name=re.compile("Editor publish|Save panel"))
            save_panel.get_by_role("button",name="Save",exact=True).click()
            expect(top.get_by_role("button",name="Save",exact=True)).to_be_disabled(timeout=90000)
            saved=read_styles(editor,record)
            assert "manrope" in saved["styles"]["typography"]["fontFamily"].lower(),saved["styles"]
            print("Native Font Library upload and native Site Editor selection saved.",flush=True)
            a2,b2,canvas=verify(20,"Manrope",1.8,30,.75,"Locally installed variable font")
            font_loaded(front)
            font_loaded(canvas)
            assert any(".woff2" in u and urlparse(u).netloc==urlparse(base).netloc for u in font_requests),font_requests
            assert all(urlparse(u).netloc==urlparse(base).netloc for u in font_requests),font_requests
            headings_independent(a1,a2,"native font frontend")
            headings_independent(b1,b2,"native font editor")
            front.screenshot(path="wordpress-reference-typography-frontend.png",full_page=True)
            editor.screenshot(path="wordpress-reference-typography-editor.png")

            # 200% authored body type, without rescaling root-based density.
            large=saved["styles"]
            large["typography"]["fontSize"]="2rem"
            large["typography"]["lineHeight"]="1.6"
            save_styles(editor,record,large)
            a3,b3,_=verify(32,"Manrope",1.6,30,.75,"200 percent body text")
            headings_independent(a2,a3,"larger type frontend")
            headings_independent(b2,b3,"larger type editor")
            assert a3["action"]["left"]>a2["action"]["left"],(a2["action"],a3["action"])
            front.set_viewport_size({"width":320,"height":850})
            for direction in ("ltr","rtl"):
                front.reload(wait_until="networkidle")
                front.evaluate("d=>document.documentElement.dir=d",direction)
                action=measure(front,"Responsive typography action",".wp-block-button__link")
                rail(action,"320px "+direction)
                assert front.evaluate("()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+2"),direction
                front.screenshot(path=f"wordpress-reference-typography-320-{direction}.png",full_page=True)
            front.set_viewport_size({"width":1280,"height":900})

            # Remove individual H2 custom typography using the native block
            # store and serialize again. The author-selected global H2 wins.
            editor.evaluate("""async post=>{
                const store=wp.data.select('core/block-editor');
                const b=store.getBlocks().find(b=>b.name==='core/heading'&&String(b.attributes.content)==='Local H2 override');
                if(!b) throw Error('Local heading not found');
                wp.data.dispatch('core/block-editor').updateBlockAttributes(b.clientId,{style:undefined,fontFamily:undefined,textAlign:undefined});
                await wp.apiFetch({path:'/wp/v2/pages/'+post,method:'POST',data:{content:wp.blocks.serialize(store.getBlocks())}});
            }""",post)
            canvas=reload_views()
            for scope in (front,canvas):
                local=measure(scope,"Local H2 override","h2")
                near(local["size"],30,"local heading reset")
                family_is(local,"Manrope")
            # Reset native typography values, preserving the Font Library's
            # settings until cleanup. Reset returns to the current profile.
            save_styles(editor,record,{})
            canvas=reload_views()
            for scope in (front,canvas):
                s=measure(scope,"Inherited body typography sample.","p")
                near(s["size"],16,"global typography reset")
                family_is(s,"system-ui")
                near(measure(scope,"Local H2 override","h2")["size"],measure(scope,"Typography heading 2","h2")["size"],"H2 default restored")
            assert editor.evaluate("()=>wp.data.select('core/block-editor').getBlocks().every(b=>b.isValid!==false)")
            # Change the inherited profile through the existing native settings
            # page, then check it without a duplicated typography store.
            editor.goto(base+"/wp-admin/themes.php?page=uibms-reference-appearance")
            editor.locator("#uibms-appearance-typography").select_option("editorial")
            editor.locator("#submit").click()
            editor.wait_for_url("**/themes.php?page=uibms-reference-appearance**")
            canvas=reload_views()
            for scope in (front,canvas):
                s=measure(scope,"Inherited body typography sample.","p")
                near(s["size"],18,"editorial profile body")
                family_is(s,"Georgia")
                near(s["line"],31.5,"editorial profile line height")
            save_styles(editor,record,{"typography":{"fontFamily":"var(--wp--preset--font-family--uibms-mono)","fontSize":"1rem"}})
            canvas=reload_views()
            for scope in (front,canvas):
                s=measure(scope,"Inherited body typography sample.","p")
                near(s["size"],16,"native settings override profile")
                family_is(s,"monospace")
            # All four inherited profiles, with the native body overrides
            # removed. Explicit local code and root-relative size presets
            # remain independent of profile selection.
            save_styles(editor,record,{})
            for profile,size,family,line,weight,heading_line in (
                ("technical",16,"monospace",1.55,"650",1.2),
                ("expressive",16,"system-ui",1.6,"750",1.15),
                ("default",16,"system-ui",1.6,"650",1.2)
            ):
                editor.goto(base+"/wp-admin/themes.php?page=uibms-reference-appearance")
                editor.locator("#uibms-appearance-typography").select_option(profile)
                editor.locator("#submit").click()
                editor.wait_for_url("**/themes.php?page=uibms-reference-appearance**")
                canvas=reload_views()
                for scope in (front,canvas):
                    body=measure(scope,"Inherited body typography sample.","p")
                    near(body["size"],size,profile+" body")
                    family_is(body,family)
                    near(body["line"],size*line,profile+" body line")
                    assert body["root"]==a0["body"]["root"] and body["space"]==a0["body"]["space"],body
                    heading=measure(scope,"Typography heading 3","h3")
                    family_is(heading,family)
                    assert heading["weight"]==weight,heading
                    near(heading["size"],1.375*heading["root"]*(1.125 if profile=="expressive" else 1),profile+" H3 source scale")
                    near(heading["line"],heading["size"]*heading_line,profile+" heading line")
                    fixed=measure(scope,"Independent H3 size preset.","p")
                    near(fixed["size"],fixed["root"]*1.375,profile+" independent preset")
                    authored=measure(scope,"authored code sample",".wp-block-code code")
                    family_is(authored,"Georgia")
                    near(authored["size"],21,profile+" independent authored code")
            print("Typography reset, all four profiles, independent code and size presets, font loading, 200% text and 320px LTR/RTL passed.",flush=True)
        finally:
            # The entire site is disposable; restore its native Global Styles
            # and appearance choices for other integration fixtures.
            editor.goto(edit,wait_until="domcontentloaded")
            editor.wait_for_function("()=>!!wp?.apiFetch",timeout=90000)
            save_styles(editor,record,original.get("styles",{}),original.get("settings",{}))
            editor.goto(base+"/wp-admin/themes.php?page=uibms-reference-appearance")
            editor.locator("#uibms-appearance-typography").select_option("default")
            editor.locator("#submit").click()
            editor.wait_for_url("**/themes.php?page=uibms-reference-appearance**")
    except Exception:
        editor.screenshot(path="wordpress-reference-typography-failure-editor.png")
        front.screenshot(path="wordpress-reference-typography-failure-frontend.png",full_page=True)
        raise
    finally:
        browser.close()
