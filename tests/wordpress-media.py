"""Installed native WordPress media geometry, media-library sources and reset."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
from wordpress_native import global_styles_id, read_styles, save_styles

base=os.environ["WP_BASE"]
post=int(os.environ["WP_TEST_PAGE"])
media=int(os.environ["WP_TEST_MEDIA"])
edit=f"{base}/wp-admin/post.php?post={post}&action=edit"
fixture=(Path(__file__).parent/"wordpress-media-blocks.js").read_text().strip().removesuffix(";")
STYLE="""e=>{
    const c=getComputedStyle(e), r=e.getBoundingClientRect();
    const n=k=>parseFloat(c[k]);
    return {radius:n('borderTopLeftRadius'),border:n('borderLeftWidth'),
        left:n('paddingLeft'),right:n('paddingRight'),top:n('paddingTop'),bottom:n('paddingBottom'),
        width:r.width,height:r.height,x:r.x,y:r.y,fit:c.objectFit,position:c.objectPosition,
        ratio:c.aspectRatio,align:c.textAlign,srcset:e.getAttribute('srcset'),sizes:e.getAttribute('sizes'),
        naturalWidth:e.naturalWidth||e.videoWidth||0,naturalHeight:e.naturalHeight||e.videoHeight||0,
        controls:e.controls,caption:!!e.closest('figure')?.querySelector('figcaption')};
}"""
def near(a,b,label,tolerance=1.1):
    assert abs(a-b)<=tolerance,(label,a,b)

def loc(scope,selector):
    e=scope.locator(selector).first
    e.wait_for(timeout=90000)
    return e

def image(scope,alt):
    e=loc(scope,'img[alt="'+alt+'"]')
    e.scroll_into_view_if_needed()
    e.evaluate("e=>e.decode().catch(()=>{})")
    assert e.evaluate("e=>e.naturalWidth>0"),alt
    return e

def frame_for(scope,alt,editor):
    # Use the nearest native Group owner, not the outer editorial rail.
    # An ancestor Group can contain every fixture image but has no frame border.
    img=image(scope,alt)
    frame=img.locator('xpath=ancestor::*[@data-type="core/group"][1]' if editor else
        'xpath=ancestor::*[contains(concat(" ",normalize-space(@class)," ")," wp-block-group ")][1]')
    frame.wait_for(timeout=90000)
    return frame

def check_frame(scope,alt,inset,expected,editor):
    frame=frame_for(scope,alt,editor)
    img=image(scope,alt)
    s=frame.evaluate(STYLE)
    m=img.evaluate(STYLE)
    near(s["radius"],32,alt+" outer radius")
    near(s["border"],2,alt+" border")
    near(m["radius"],expected,alt+" inner radius")
    # Compare horizontal inset edges using the actual frame, not the viewport.
    near(m["x"]-s["x"],s["left"]+s["border"],alt+" left shared edge")
    near(s["x"]+s["width"]-m["x"]-m["width"],s["right"]+s["border"],alt+" right shared edge")
    assert max(s[k] for k in ("left","right","top","bottom"))==inset,(alt,s)
    if not editor:
        near(m["y"]-s["y"],s["top"]+s["border"],alt+" top shared edge")
        near(s["y"]+s["height"]-m["y"]-m["height"],s["bottom"]+s["border"],alt+" bottom shared edge")
    return m

def check(scope,editor=False):
    check_frame(scope,"Equal frame image",8,22,editor)
    check_frame(scope,"Asymmetric frame image",16,14,editor)
    ratio=check_frame(scope,"Ratio frame image",8,22,editor)
    near(ratio["width"]/ratio["height"],16/9,"native frame ratio",.03)
    assert ratio["fit"]=="cover",ratio
    manual=image(scope,"Manual radius image").evaluate(STYLE)
    near(manual["radius"],3,"explicit media radius")
    for alt in ["Manual radius image","Caption frame image","Fixed dimension frame image"]:
        assert not frame_for(scope,alt,editor).evaluate("e=>!!e.style.getPropertyValue('--_uibms-wp-media-radius')"),alt
    assert loc(scope,"figcaption").evaluate("e=>e.textContent").strip().startswith("Native image caption")
    natural=image(scope,"Intrinsic media image").evaluate(STYLE)
    near(natural["width"]/natural["height"],1200/800,"intrinsic image ratio",.03)
    width=image(scope,"Width-only media image").evaluate(STYLE)
    near(width["width"],240,"width-only image")
    near(width["height"],160,"automatic intrinsic height")
    square=image(scope,"Width and ratio image").evaluate(STYLE)
    near(square["width"],240,"authored width")
    near(square["height"],240,"automatic aspect-ratio height")
    assert square["fit"]=="cover",square
    both=image(scope,"Both dimensions image").evaluate(STYLE)
    near(both["width"],240,"both dimensions width")
    near(both["height"],120,"both dimensions height")
    assert both["fit"]=="contain",both
    gallery=loc(scope,'.wp-block-gallery:has(img[alt="Gallery image one"])')
    assert gallery.locator('img').count()==2
    assert gallery.evaluate("e=>e.scrollWidth<=e.clientWidth+2"),"gallery overflow"
    cover=loc(scope,'.wp-block-cover:has-text("Native cover content.")')
    assert cover.evaluate("e=>e.getBoundingClientRect().height>=199")
    cover_img=loc(cover,'img.wp-block-cover__image-background').evaluate(STYLE)
    assert cover_img["position"]=="25% 75%",cover_img
    media_text=loc(scope,'.wp-block-media-text:has-text("Native Media and Text content.")')
    assert media_text.locator('.wp-block-media-text__media').count()==1
    assert media_text.locator('.wp-block-media-text__content').count()==1
    featured=loc(scope,'.wp-block-post-featured-image img').evaluate(STYLE)
    near(featured["width"]/featured["height"],16/9,"featured image ratio",.04)
    video=loc(scope,'[data-type="core/group"]:has(> .wp-block-video) video' if editor else '#media-video-frame video')
    video.scroll_into_view_if_needed()
    video.evaluate("e=>{e.preload='auto';e.load()}")
    video.evaluate("""e=>new Promise((resolve,reject)=>{
        if(e.readyState>=1) return resolve();
        e.addEventListener('loadedmetadata',resolve,{once:true});
        e.addEventListener('error',()=>reject(Error('Video could not load')),{once:true});
        setTimeout(()=>reject(Error('Timed out loading video metadata')),15000);
    })""")
    v=video.evaluate(STYLE)
    near(v["radius"],22,"native video shared radius")
    near(v["width"]/v["height"],16/9,"native video intrinsic ratio",.04)
    assert v["controls"],v
    independent=loc(scope,'.wp-block-video:has-text("Independent native video caption.") video')
    assert independent.evaluate("e=>e.controls"),"native playback controls"
    if not editor:
        for alt in ["Intrinsic media image","Width-only media image","Equal frame image"]:
            src=image(scope,alt).evaluate(STYLE)
            assert src["srcset"] and src["sizes"],(alt,src)
    print(("Editor" if editor else "Public")+" native media dimensions, frame geometry and controls passed.",flush=True)

with sync_playwright() as p:
    browser=p.chromium.launch()
    context=browser.new_context(viewport={"width":1280,"height":900},reduced_motion="reduce")
    editor=context.new_page()
    front=browser.new_page(viewport={"width":1280,"height":900},reduced_motion="reduce")
    try:
        editor.goto(base+"/wp-login.php")
        editor.locator("#user_login").fill(os.environ["WP_TEST_USER"])
        editor.locator("#user_pass").fill(os.environ["WP_TEST_PASSWORD"])
        editor.locator("#wp-submit").click()
        editor.wait_for_url("**/wp-admin/**")
        editor.goto(edit,wait_until="domcontentloaded")
        editor.wait_for_function("()=>!!window.wp?.blocks?.getBlockType('core/gallery') && !!wp.apiFetch && !!window.UIBMSReferenceGeometryConfig",timeout=90000)
        assert editor.evaluate(fixture,[post,media])>=20
        record=global_styles_id(editor)
        original=read_styles(editor,record)
        def reload():
            front.goto(base+"/",wait_until="networkidle")
            editor.goto(edit,wait_until="domcontentloaded")
            canvas=editor.frame_locator('iframe[name="editor-canvas"]')
            loc(canvas,'img[alt="Equal frame image"]')
            assert canvas.get_by_text("Block contains unexpected or invalid content.",exact=False).count()==0
            return canvas
        canvas=reload()
        check(front)
        check(canvas,True)
        front.screenshot(path="wordpress-reference-media-frontend.png",full_page=True)
        editor.screenshot(path="wordpress-reference-media-editor.png")
        try:
            save_styles(editor,record,{"blocks":{"core/image":{"border":{"radius":"6px"}}}})
            canvas=reload()
            for scope in (front,canvas):
                near(image(scope,"Equal frame image").evaluate(STYLE)["radius"],6,"native global image radius wins")
                near(image(scope,"Manual radius image").evaluate(STYLE)["radius"],3,"explicit local radius wins")
            save_styles(editor,record,{})
            canvas=reload()
            for scope in (front,canvas):
                near(image(scope,"Equal frame image").evaluate(STYLE)["radius"],22,"global reset restores derived radius")
            editor.evaluate("""async post=>{
                const store=wp.data.select('core/block-editor'), dispatch=wp.data.dispatch('core/block-editor');
                const flat=bs=>bs.flatMap(b=>[b,...flat(b.innerBlocks||[])]);
                const block=flat(store.getBlocks()).find(b=>b.name==='core/image'&&b.attributes.alt==='Both dimensions image');
                if(!block) throw Error('Missing native image');
                dispatch.updateBlockAttributes(block.clientId,{width:undefined,height:undefined,aspectRatio:undefined,scale:undefined});
                await wp.apiFetch({path:'/wp/v2/pages/'+post,method:'POST',data:{content:wp.blocks.serialize(store.getBlocks())}});
            }""",post)
            canvas=reload()
            for scope in (front,canvas):
                s=image(scope,"Both dimensions image").evaluate(STYLE)
                near(s["width"]/s["height"],1200/800,"native reset restores intrinsic ratio",.03)
            for width in (320,375,768):
                front.set_viewport_size({"width":width,"height":800})
                for direction in ("ltr","rtl"):
                    front.evaluate("dir=>document.documentElement.dir=dir",direction)
                    assert front.evaluate("()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+2"),(width,direction)
                    for alt in ["Equal frame image","Asymmetric frame image","Intrinsic media image"]:
                        s=image(front,alt).evaluate(STYLE)
                        assert s["width"]<=width,(width,direction,alt,s)
            print("Native media global/local/reset, responsive sources and narrow LTR/RTL passed.",flush=True)
        finally:
            save_styles(editor,record,original.get("styles",{}))
    except Exception:
        front.screenshot(path="wordpress-reference-media-failure-frontend.png",full_page=True)
        editor.screenshot(path="wordpress-reference-media-failure-editor.png")
        raise
    finally:
        browser.close()
