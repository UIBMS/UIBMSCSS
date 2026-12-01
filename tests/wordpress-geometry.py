"""Live native authored geometry proof on a disposable WordPress site."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from wordpress_native import global_styles_id, read_styles, save_styles

base=os.environ["WP_BASE"]
post=os.environ["WP_TEST_PAGE"]
fixture=(Path(__file__).parent/"wordpress-geometry-blocks.js").read_text().strip().removesuffix(";")
edit=base+"/wp-admin/post.php?post="+post+"&action=edit"
STYLE="""e=>{
    const c=getComputedStyle(e);
    return {radius:parseFloat(c.borderTopLeftRadius),border:parseFloat(c.borderLeftWidth),
        left:parseFloat(c.paddingLeft),right:parseFloat(c.paddingRight),
        top:parseFloat(c.paddingTop),height:e.getBoundingClientRect().height};
}"""
def near(a,b,label):
    assert abs(a-b)<=1,(label,a,b)

def group(scope,id,editor=False):
    if editor:
        text={"text-frame":"Text-bearing rounded surface","global-frame":"Inherited surface geometry",
              "neutral-group":"Ordinary layout group","manual-frame":"Manual surface spacing"}
        if id in text:
            return scope.locator('[data-type="core/group"]').filter(has_text=text[id]).first
        media=scope.locator('[data-type="core/group"]:has(img[alt="Geometry test image"])')
        return media.nth(0 if id=="media-frame" else 1)
    return scope.locator("#"+id)

def check(scope,radius,border,padding,global_frame=False,editor=False):
    for text,r,b,p in [
        ("Inherited action",radius,border,padding),
        ("Local action",22,2,20),
        ("Zero radius action",0,0,12),
        ("Manual action",22,2,5),
        ("Outline local geometry",22,2,20),
        ("Outline inherited geometry",radius,2,max(12,min(radius,22)-2)),
        ("Outline manual geometry",22,2,5),
    ]:
        e=scope.locator(".wp-block-button__link",has_text=text).first
        e.wait_for(timeout=90000)
        s=e.evaluate(STYLE)
        if text=="Outline local geometry":
            print("Outline native owner and computed declarations:",e.evaluate("""e=>{
                const w=e.closest('.wp-block-button');
                const matches=[];
                function walk(rules) {
                    for (const rule of rules) {
                        if(rule.selectorText && rule.style?.paddingInline) {
                            try {if(e.matches(rule.selectorText)) matches.push([rule.selectorText,rule.style.paddingInline]);}catch{}
                        }
                        if(rule.cssRules) walk(rule.cssRules);
                    }
                }
                for(const sheet of e.ownerDocument.styleSheets) {try{walk(sheet.cssRules);}catch{}}
                return {action:e.outerHTML,wrapper:w?.outerHTML,matchingRails:matches};
            }"""),flush=True)
        for k,v in [("radius",r),("border",b),("left",p),("right",p)]:
            near(s[k],v,("editor" if editor else "front",text,k,s))
        assert s["height"]>=43.9,(text,s)
    # The native editor stores the placeholder text in its editable input's
    # value, while the public field uses a placeholder attribute.
    field=scope.locator('.wp-block-search__button-outside .wp-block-search__input').first
    action=scope.locator('.wp-block-search__button',has_text="Geometry search action").first
    for control in (field,action):
        control.wait_for(timeout=90000)
        s=control.evaluate(STYLE)
        for k,v in [("radius",22),("border",2),("left",20),("right",20)]:
            near(s[k],v,("search",editor,k,s))
    inside=scope.locator('.wp-block-search__button-inside .wp-block-search__inside-wrapper').first
    inside.wait_for(timeout=90000)
    outer=inside.evaluate(STYLE)
    for k,v in [("radius",27),("border",2),("left",3),("right",3)]:
        near(outer[k],v,("inside composite",editor,k,outer))
    inner=inside.locator('.wp-block-search__input').evaluate(STYLE)
    for k,v in [("radius",22),("border",0),("left",22),("right",22)]:
        near(inner[k],v,("inside field",editor,k,inner))
    inner_action=inside.locator('.wp-block-search__button').evaluate(STYLE)
    near(inner_action["radius"],22,"inside authored action radius")
    assert inner_action["height"]>=43.9,(editor,inner_action)
    assert inside.evaluate("e=>e.scrollWidth<=e.clientWidth+2"),("inside overflow",editor)
    accordion=scope.locator('.wp-block-accordion').filter(has_text="Geometry accordion heading").first
    s=accordion.evaluate(STYLE)
    for k,v in [("radius",32),("border",2),("left",30),("right",30),("top",12)]:
        near(s[k],v,("accordion",editor,k,s))
    native_list=scope.locator('.wp-block-list').filter(has_text="Geometry list item").first
    s=native_list.evaluate(STYLE)
    near(s["radius"],32,"list radius")
    near(s["border"],2,"list border")
    near(s["left"],48,"list rail plus markers")
    near(s["right"],30,"list trailing rail")
    table=scope.locator(".wp-block-table td",has_text="Geometry table cell").first
    near(table.evaluate("e=>parseFloat(getComputedStyle(e).paddingLeft)"),9,"source cell padding")
    s=group(scope,"text-frame",editor).evaluate(STYLE)
    for k,v in [("radius",32),("border",2),("left",30),("right",30),("top",12)]: near(s[k],v,("text frame",k,s))
    near(group(scope,"manual-frame",editor).evaluate(STYLE)["left"],8,"manual group padding")
    neutral=group(scope,"neutral-group",editor)
    if global_frame:
        near(neutral.evaluate(STYLE)["left"],26,"uncolored group inherits global geometry")
    else:
        assert not neutral.evaluate("e=>!!e.style.getPropertyValue('--_uibms-wp-frame-radius')")
    if global_frame:
        s=group(scope,"global-frame",editor).evaluate(STYLE)
        near(s["radius"],28,"global group radius")
        near(s["left"],26,"global group rail")
    media=group(scope,"media-frame",editor)
    s=media.evaluate(STYLE)
    near(s["left"],8,"media inset")
    near(s["radius"],32,"media outer radius")
    image=media.locator('img[alt="Geometry test image"]')
    near(image.evaluate("e=>parseFloat(getComputedStyle(e).borderTopLeftRadius)"),22,"concentric image radius")
    manual=group(scope,"manual-media",editor).locator('img[alt="Geometry test image"]')
    near(manual.evaluate("e=>parseFloat(getComputedStyle(e).borderTopLeftRadius)"),3,"manual image override")

with sync_playwright() as p:
    browser=p.chromium.launch()
    context=browser.new_context(viewport={"width":1280,"height":900},reduced_motion="reduce")
    editor=context.new_page()
    front=browser.new_page(viewport={"width":1280,"height":900},reduced_motion="reduce")
    editor.set_default_timeout(45000)
    editor.on('pageerror', lambda error: print('Editor page error:', error, flush=True))
    editor.on('console', lambda message: print('Editor console error:', message.text, flush=True) if message.type=='error' else None)
    try:
        editor.goto(base+"/wp-login.php")
        editor.locator("#user_login").fill(os.environ["WP_TEST_USER"])
        editor.locator("#user_pass").fill(os.environ["WP_TEST_PASSWORD"])
        editor.locator("#wp-submit").click()
        editor.wait_for_url("**/wp-admin/**")
        editor.goto(edit,wait_until="domcontentloaded")
        editor.wait_for_function("()=>!!window.wp?.blocks?.getBlockType('core/group') && !!wp.apiFetch && !!window.UIBMSReferenceGeometryConfig",timeout=90000)
        assert editor.evaluate(fixture,int(post))>=15
        global_id=global_styles_id(editor)
        print("Resolved authenticated active-theme Global Styles ID:",global_id,flush=True)
        original=read_styles(editor,global_id)
        def set_styles(styles):
            saved=save_styles(editor,global_id,styles)
            print("Native Global Styles saved:",saved.get("styles"),flush=True)
        def verify(stage,r,b,pad,global_frame=False):
            front.goto(base+"/",wait_until="networkidle")
            check(front,r,b,pad,global_frame)
            editor.goto(edit,wait_until="domcontentloaded")
            canvas=editor.frame_locator('iframe[name="editor-canvas"]')
            # Native editor iframe styles arrive asynchronously after markup.
            # Keep the exact geometry assertion, but wait for its computed CSS.
            expect(canvas.locator(".wp-block-button__link",has_text="Inherited action").first).to_have_css("padding-left",f"{pad}px",timeout=30000)
            assert canvas.get_by_text("This block has encountered an error and cannot be previewed.",exact=False).count()==0
            assert canvas.get_by_text("Block contains unexpected or invalid content.",exact=False).count()==0
            check(canvas,r,b,pad,global_frame,True)
            assert not editor.locator("body").evaluate("e=>!!getComputedStyle(e).getPropertyValue('--color-accent').trim()")
            editor.wait_for_function("()=>wp.data.select('core/block-editor').getBlocks().length>=7")
            assert editor.evaluate("""()=>{
                const flat=bs=>bs.flatMap(b=>[b,...flat(b.innerBlocks||[])]);
                return flat(wp.data.select('core/block-editor').getBlocks()).every(b=>b.isValid!==false);
            }""")
            assert not editor.evaluate("()=>wp.blocks.serialize(wp.data.select('core/block-editor').getBlocks()).includes('--_uibms-wp-')")
            print(stage+" native geometry verified on public page and editor.",flush=True)
        try:
            verify("Default",4,1,12)
            set_styles({"elements":{"button":{"border":{"radius":"18px","width":"2px","style":"solid"}}},
                "blocks":{"core/group":{"border":{"radius":"28px","width":"2px","style":"solid"}}}})
            verify("Native global element override",18,2,16,True)
            set_styles({"elements":{"button":{"border":{"radius":"18px","width":"2px","style":"solid"}}},
                "blocks":{"core/button":{"border":{"radius":"20px","width":"3px","style":"solid"}},
                    "core/group":{"border":{"radius":"28px","width":"2px","style":"solid"}}}})
            verify("Native block-type override",20,3,17,True)
            front.screenshot(path="wordpress-reference-geometry-frontend.png",full_page=True)
            editor.screenshot(path="wordpress-reference-geometry-editor.png")
            editor.evaluate("""async post=>{
                const store=wp.data.select('core/block-editor');
                const flat=bs=>bs.flatMap(b=>[b,...flat(b.innerBlocks||[])]);
                const block=flat(store.getBlocks()).find(b=>b.name==='core/button' && String(b.attributes.text)==='Local action');
                if(!block) throw Error('Local action not found');
                wp.data.dispatch('core/block-editor').updateBlockAttributes(block.clientId,{style:undefined});
                await wp.apiFetch({path:'/wp/v2/pages/'+post,method:'POST',data:{content:wp.blocks.serialize(store.getBlocks())}});
            }""",int(post))
            front.goto(base+"/",wait_until="networkidle")
            s=front.locator(".wp-block-button__link",has_text="Local action").evaluate(STYLE)
            near(s["radius"],20,"local reset radius")
            near(s["left"],17,"local reset rail")
            editor.reload(wait_until="domcontentloaded")
            reset_action=editor.frame_locator('iframe[name="editor-canvas"]').locator(".wp-block-button__link",has_text="Local action")
            expect(reset_action).to_have_css("padding-left","17px",timeout=30000)
            s=reset_action.evaluate(STYLE,timeout=90000)
            near(s["radius"],20,"editor local reset radius")
            near(s["left"],17,"editor local reset rail")
            set_styles({})
            front.goto(base+"/",wait_until="networkidle")
            s=front.locator(".wp-block-button__link",has_text="Inherited action").evaluate(STYLE)
            near(s["radius"],4,"global reset radius")
            near(s["left"],12,"global reset rail")
            editor.reload(wait_until="domcontentloaded")
            reset_action=editor.frame_locator('iframe[name="editor-canvas"]').locator(".wp-block-button__link",has_text="Inherited action")
            expect(reset_action).to_have_css("padding-left","12px",timeout=30000)
            s=reset_action.evaluate(STYLE,timeout=90000)
            near(s["radius"],4,"editor global reset radius")
            near(s["left"],12,"editor global reset rail")
        finally:
            set_styles(original.get("styles",{}))
        print("Native Global Styles, local reset, manual spacing and concentric geometry proofs passed.")
    except Exception:
        editor.screenshot(path="wordpress-reference-geometry-failure-editor.png")
        front.screenshot(path="wordpress-reference-geometry-failure-frontend.png",full_page=True)
        raise
    finally:
        browser.close()
