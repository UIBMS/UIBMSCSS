"""Shared installed cross-engine smoke and independently selected native feature proofs."""
import argparse
import json
import os
import pathlib
import re
from playwright.sync_api import sync_playwright, expect, Error
from wordpress_native import global_styles_id, read_styles, save_styles
from wordpress_header import verify_header
from wordpress_footer import verify_footer
from wordpress_templates import verify_templates
from wordpress_post_cards import verify_post_cards
from wordpress_archives import verify_archives
from wordpress_single_posts import verify_single_posts
from wordpress_block_configuration import verify_block_configuration
from wordpress_native_extensions import verify_native_extensions
from wordpress_section_library import verify_section_library
from wordpress_page_library import verify_page_library
from wordpress_configuration_transfer import verify_configuration_transfer

FEATURE_CHECKS={
    "header": (verify_header,"WP-06 real reusable native headers, custom assignment, shared menu, editor canvas and mobile drawer"),
    "footer": (verify_footer,"WP-07 native footer presets, assignment, editor canvas, empty rows and intrinsic reflow"),
    "templates": (verify_templates,"WP-08 native page template layouts, isolated assignments, scoped full width, hierarchy and Reading settings"),
    "post_cards": (verify_post_cards,"WP-09 reusable native post cards, actual post context, missing images, 16:9 cover, native user pattern and shared geometry"),
    "archives": (verify_archives,"WP-10 native archive grid, hierarchy, numbered pagination, native filters, featured layout, editor and frontend"),
    "single_posts": (verify_single_posts,"WP-11 native editorial templates, original image, discussion, adjacent navigation, related posts, print, independent assignment and editor canvas"),
    "block_configuration": (verify_block_configuration,"WP-12 native block catalogue, native global/local/reset, saved Group contexts and native unsynced block presets"),
    "native_extensions": (verify_native_extensions,"WP-13 native Cover, Columns, Column and Group Grid contexts, native ownership, independent geometry, editor save/reset and narrow reflow"),
    "section_library": (verify_section_library,"WP-14 49 native sections, 19 categories, local media, native query and details, responsive inherited geometry, editor and independent patterns"),
    "page_library": (verify_page_library,"WP-15 12 native page compositions, six coordinated starters, real page title and anchors, responsive frontend, actual editor insertion/edit/save, optional blank page and independent content"),
    "configuration_transfer": (verify_configuration_transfer,"WP-16 versioned native supplementary transfer, review, authorization/conflicts, retained history, generated CSS, granular resets and independent native records"),
}
VALIDATION=json.loads((pathlib.Path(__file__).resolve().parents[1]/".github/ci/wordpress-validation.json").read_text())
assert list(FEATURE_CHECKS)==VALIDATION["features"],"candidate feature registry differs from CI selection"
parser=argparse.ArgumentParser()
parser.add_argument("--features",nargs="+",choices=list(FEATURE_CHECKS),help="Run only these feature proofs after the shared installed smoke; default is all.")
args=parser.parse_args()
requested=os.environ.get("WP_CI_FEATURES")
if args.features is not None and requested is not None:
    raise SystemExit("Specify features through the CLI or CI plan, not both")
selected=args.features if args.features is not None else json.loads(requested) if requested is not None else list(FEATURE_CHECKS)
assert isinstance(selected,list) and selected and selected==[key for key in FEATURE_CHECKS if key in selected],("Invalid, duplicated or unordered feature selection",selected)
print("CI-003 requested native feature proofs",json.dumps(selected),flush=True)

base=os.environ["WP_BASE"]
post=int(os.environ["WP_TEST_PAGE"])
engine=os.getenv("WP_TEST_BROWSER","chromium")
edit=f"{base}/wp-admin/post.php?post={post}&action=edit"
site=base+"/wp-admin/site-editor.php?postId=uibms-reference%2F%2Fpage&postType=wp_template&canvas=edit"
fixture=(pathlib.Path(__file__).parent/"wordpress-candidate-blocks.js").read_text().strip().removesuffix(";")
STYLE="""e=>{
    const c=getComputedStyle(e),r=e.getBoundingClientRect();
    const n=k=>parseFloat(c[k]);
    return {radius:n('borderTopLeftRadius'),border:n('borderLeftWidth'),rail:n('paddingLeft'),right:n('paddingRight'),
        width:r.width,height:r.height,outline:c.outlineStyle,outlineWidth:n('outlineWidth'),
        color:c.color,fill:c.backgroundColor,font:n('fontSize'),lineHeight:n('lineHeight'),transition:c.transitionDuration,animation:c.animationDuration};
}"""
def near(a,b,label,tol=1.1):
    assert abs(a-b)<=tol,(label,a,b)

def loc(scope,selector,text=None):
    e=scope.locator(selector,has_text=text).first
    e.wait_for(timeout=90000)
    return e

def action(scope,text="Candidate inherited action"):
    return loc(scope,".wp-block-button__link",text)

def button_check(scope,radius,border,rail):
    for text,r,b,pad in [
        ("Candidate inherited action",radius,border,rail),
        ("Candidate local action",20,2,max(12,18)),
        ("Candidate zero radius",0,0,12)
    ]:
        s=action(scope,text).evaluate(STYLE)
        if pad is None:
            # Independent line-box, density, border and accessible target
            # inputs bound an oversized pill; never expect radius-border
            # unconditionally for a single-line control.
            pad=max(12,min(r,max(.5*s["lineHeight"]+6+b,22))-b)
        for k,v in [("radius",r),("border",b),("rail",pad),("right",pad)]:
            near(s[k],v,(text,k,s))
        assert s["height"]>=43.9,(text,s)
    return action(scope).evaluate(STYLE)

def contrast(element):
    return element.evaluate("""e=>{
        const c=getComputedStyle(e),ctx=document.createElement('canvas').getContext('2d',{willReadFrequently:true});
        ctx.canvas.width=ctx.canvas.height=1;
        const L=color=>{
            ctx.clearRect(0,0,1,1);ctx.fillStyle=color;ctx.fillRect(0,0,1,1);
            return Array.from(ctx.getImageData(0,0,1,1).data).slice(0,3).map(v=>v/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4)
                .reduce((a,v,i)=>a+v*[.2126,.7152,.0722][i],0);
        };
        const a=L(c.color),b=L(c.backgroundColor);
        return (Math.max(a,b)+.05)/(Math.min(a,b)+.05);
    }""")

def native_markup(scope):
    for selector,text in [("blockquote","Candidate quotation."),("blockquote","Candidate pull quotation."),
        ("pre","Candidate verse"),("pre code","const candidate = 1;"),("pre","Candidate preformatted text"),
        ("li","Candidate list item"),("td","Candidate cell"),("th","Key")]:
        assert loc(scope,selector,text).evaluate("e=>!!e.getClientRects().length"),(selector,text)
    assert loc(scope,'img[alt="Candidate native image"]').evaluate("e=>e.getAttribute('alt')")== "Candidate native image"
    assert loc(scope,"hr").count()==1
    assert loc(scope,".wp-block-latest-posts a").evaluate("e=>!!e.textContent.trim()")
    assert loc(scope,".wp-block-archives a").evaluate("e=>!!e.textContent.trim()")
    assert loc(scope,".wp-block-categories a").evaluate("e=>!!e.textContent.trim()")

def no_overflow(page):
    assert page.evaluate("()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+2"),page.evaluate("()=>({scroll:document.documentElement.scrollWidth,client:document.documentElement.clientWidth})")

def tab_to(page,selector):
    # Traverse actual tab order from the previous element; do not programmatically
    # focus the target and call it a keyboard-navigation test.
    for _ in range(90):
        page.keyboard.press("Tab")
        if page.evaluate("s=>document.activeElement?.matches(s)",selector):
            return
    raise AssertionError("Keyboard traversal did not reach "+selector)

with sync_playwright() as p:
    browser=getattr(p,engine).launch()
    print("Candidate installed browser:",engine,browser.version,flush=True)
    evidence={"browser":engine,"browserVersion":browser.version,"checks":[],"limitations":[],"selectedFeatures":selected,"executedFeatures":[],"unselectedFeatures":[key for key in FEATURE_CHECKS if key not in selected]}
    context=browser.new_context(viewport={"width":1280,"height":900},reduced_motion="reduce")
    editor=context.new_page()
    front=browser.new_page(viewport={"width":1280,"height":900},reduced_motion="reduce")
    original=None
    record=None
    try:
        editor.goto(base+"/wp-login.php")
        editor.locator("#user_login").fill(os.environ["WP_TEST_USER"])
        editor.locator("#user_pass").fill(os.environ["WP_TEST_PASSWORD"])
        editor.locator("#wp-submit").click()
        # Require the authenticated admin redirect, without waiting on
        # unrelated dashboard subresources. Editor readiness below still
        # checks the actual authenticated native block APIs.
        editor.wait_for_url("**/wp-admin/**",wait_until="domcontentloaded",timeout=90000)
        def reopen():
            editor.goto(edit,wait_until="domcontentloaded")
            editor.wait_for_function("()=>!!window.wp?.blocks?.getBlockType('core/comments-pagination') && !!wp.apiFetch && !!window.UIBMSReferenceGeometryConfig",timeout=90000)
        reopen()
        record=global_styles_id(editor)
        original=read_styles(editor,record)
        save_styles(editor,record,{},{})
        result=editor.evaluate(fixture,post)
        evidence["nativeFixture"]=result["names"]
        evidence["blockInstances"]=result["instances"]
        def reload():
            front.goto(base+"/",wait_until="networkidle")
            reopen()
            canvas=editor.frame_locator('iframe[name="editor-canvas"]')
            action(canvas)
            editor.wait_for_function("""()=>{const f=document.querySelector('iframe[name="editor-canvas"]'),d=f?.contentDocument;
                return d?.readyState==='complete'&&!!d.querySelector('.editor-styles-wrapper')&&
                    !!getComputedStyle(d.querySelector('.editor-styles-wrapper')).getPropertyValue('--color-accent').trim()}""",timeout=90000)
            assert not editor.locator("body").evaluate("e=>!!getComputedStyle(e).getPropertyValue('--color-accent').trim()")
            assert editor.evaluate("""()=>{const flat=bs=>bs.flatMap(b=>[b,...flat(b.innerBlocks||[])]);
                return flat(wp.data.select('core/block-editor').getBlocks()).every(b=>b.isValid!==false)}""")
            return canvas
        canvas=reload()
        a=button_check(front,4,1,12)
        b=button_check(canvas,4,1,12)
        assert a["fill"]==b["fill"] and a["color"]==b["color"]
        native_markup(front)
        # Editor serialization/validity is checked for the whole fixture;
        # dynamic server previews need not show identical query results.
        for selector,text in [("blockquote","Candidate quotation."),("pre","Candidate verse"),("li","Candidate list item")]:
            loc(canvas,selector,text)
        assert front.locator(".wp-block-navigation-submenu").count()>=1
        assert front.locator(".wp-block-navigation-submenu a",has_text="Candidate submenu child").count()==1
        comments=loc(front,".wp-block-comment-template")
        assert "Candidate comment" in comments.inner_text()
        nums=loc(front,".wp-block-comments-pagination-numbers")
        current=loc(nums,".page-numbers[aria-current=page]")
        assert current.evaluate("e=>e.getBoundingClientRect().height>=43.9")
        assert nums.locator("a.page-numbers").count()>=1
        assert loc(front,".wp-block-comments-pagination-next").evaluate("e=>!!e.href")
        evidence["checks"].append("native serialization, semantic markup, comments pagination and submenu hierarchy")
        for scope in (front,canvas):
            frame=loc(scope,'.wp-block-group',"Candidate frame text.")
            # Find exact nearest surface owner, not surrounding template group.
            paragraph=loc(scope,"p","Candidate frame text.")
            frame=paragraph.locator('xpath=ancestor::*[contains(concat(" ",normalize-space(@class)," ")," wp-block-group ")][1]')
            m=frame.evaluate(STYLE)
            near(m["radius"],32,"frame radius")
            near(m["rail"],30,"frame tangent rail")
        save_styles(editor,record,{"elements":{"button":{"border":{"radius":"48px","width":"3px","style":"solid"}}}}, {})
        canvas=reload()
        button_check(front,48,3,None)
        button_check(canvas,48,3,None)
        # An independent native global reset restores the UIBMS baseline.
        save_styles(editor,record,{},{})
        canvas=reload()
        button_check(front,4,1,12)
        button_check(canvas,4,1,12)
        evidence["checks"].append("native global/local/zero/reset geometry and editor/frontend parity")
        # Actual keyboard traversal, native disclosure and native accordion.
        front.evaluate("()=>document.activeElement?.blur()")
        tab_to(front,'.wp-block-button__link')
        focused=front.locator(":focus")
        fs=focused.evaluate(STYLE)
        assert fs["outline"]!="none" and fs["outlineWidth"]>0,fs
        field=loc(front,"form.wp-block-search input[type=search]")
        assert field.evaluate("e=>!!document.querySelector('label[for='+CSS.escape(e.id)+']')")
        for target in (action(front),field,loc(front,".wp-block-search__button"),
                       loc(front,".wp-block-social-link a"),loc(front,".wp-block-accordion-heading__toggle")):
            s=target.evaluate(STYLE)
            assert s["height"]>=43.9 and s["width"]>=43.9,(target,s)
        tab_to(front,".wp-block-details summary")
        front.keyboard.press("Space")
        expect(front.locator(".wp-block-details")).to_have_attribute("open","")
        front.keyboard.press("Space")
        expect(front.locator(".wp-block-details")).not_to_have_attribute("open","")
        tab_to(front,".wp-block-accordion-heading__toggle")
        toggle=front.locator(":focus")
        front.keyboard.press("Enter")
        expect(toggle).to_have_attribute("aria-expanded","true",timeout=15000)
        front.keyboard.press("Enter")
        expect(toggle).to_have_attribute("aria-expanded","false",timeout=15000)
        evidence["checks"].append("real keyboard tab traversal, visible focus, native details and accordion, selected 44px targets")
        ratios={}
        for scheme in ("light","dark"):
            front.emulate_media(color_scheme=scheme)
            front.reload(wait_until="networkidle")
            ratio=contrast(action(front))
            assert ratio>=4.5,(scheme,ratio)
            ratios[scheme]=ratio
        evidence["contrastDefaultButton"]=ratios
        evidence["checks"].append("default button resting contrast >=4.5 in both schemes")
        assert front.evaluate("()=>matchMedia('(prefers-reduced-motion: reduce)').matches")
        evidence["checks"].append("reduced motion preference active; full runtime covered in separate suites")
        try:
            front.emulate_media(forced_colors="active")
        except Error as exc:
            evidence["limitations"].append("forced-colors emulation unavailable: "+str(exc).splitlines()[0])
        else:
            if front.evaluate("()=>matchMedia('(forced-colors: active)').matches"):
                front.reload(wait_until="networkidle")
                tab_to(front,'.wp-block-button__link')
                s=front.locator(":focus").evaluate(STYLE)
                assert s["outline"]!="none" and s["outlineWidth"]>0,s
                evidence["checks"].append("emulated forced-colors focus visibility")
                front.screenshot(path="wordpress-reference-candidate-forced-colors.png")
            else:
                evidence["limitations"].append("forced-colors media query not supported by this engine/emulation")
            front.emulate_media(forced_colors="none")
        front.emulate_media(color_scheme="light")
        # Independent profile and typography changes, plus representative
        # combined narrow RTL/large text case; this is emulation, not real zoom.
        for width,direction,density,shape,font in [(1280,"ltr","compact","soft",16),
            (375,"ltr","spacious","soft",16),(375,"ltr","compact","organic",16),
            (320,"rtl","compact","soft",20),(320,"rtl","spacious","organic",20)]:
            front.set_viewport_size({"width":width,"height":800})
            front.reload(wait_until="networkidle")
            front.evaluate("""([dir,density,shape,font])=>{
                const e=document.documentElement;
                e.dir=dir;e.dataset.density=density;e.dataset.shape=shape;e.style.fontSize=font+'px';
            }""",[direction,density,shape,font])
            no_overflow(front)
            for x in (action(front),loc(front,"form.wp-block-search input[type=search]")):
                s=x.evaluate(STYLE)
                assert s["height"]>=43.9 and s["rail"]+s["border"]+1>=min(s["radius"],s["height"]/2),(width,direction,s)
            if width==320:
                front.screenshot(path=f"wordpress-reference-candidate-{direction}-{density}-{shape}.png",full_page=True)
        evidence["checks"].append("responsive 320/375/1280, independent density/shape/type, RTL, no document overflow")
        front.set_viewport_size({"width":1280,"height":900})
        front.reload(wait_until="networkidle")
        front.screenshot(path="wordpress-reference-candidate-frontend.png",full_page=True)
        editor.screenshot(path="wordpress-reference-candidate-editor.png")
        actual=editor.evaluate("""async post=>(await wp.apiFetch({path:'/wp/v2/pages/'+post+'?context=edit'})).content.raw""",post)
        assert actual==result["saved"] and "--_uibms-wp-" not in actual
        evidence["checks"].append("saved native content unchanged; editor shell isolated")
        # All feature functions explicitly create their own native fixtures
        # and clean them up in finally. Verify the shared state boundary
        # around each selected invocation; no earlier feature is a prerequisite.
        def feature_state():
            reopen()
            return editor.evaluate("""async ([post,record])=>{
                const paths=['/wp/v2/pages/'+post+'?context=edit',
                    '/wp/v2/global-styles/'+record+'?context=edit',
                    '/wp/v2/settings',
                    '/wp/v2/templates/uibms-reference//page?context=edit',
                    '/wp/v2/template-parts/uibms-reference//header?context=edit',
                    '/wp/v2/template-parts/uibms-reference//footer?context=edit'];
                const [page,styles,reading,...parts]=await Promise.all(paths.map(path=>wp.apiFetch({path})));
                return {page:{raw:page.content.raw,template:page.template},styles:styles.styles,settings:styles.settings,reading,
                    parts:parts.map(p=>({source:p.source,raw:p.content.raw}))};
            }""",[post,record])
        shared=feature_state()
        for key in selected:
            # The prior boundary snapshot is the next starting state;
            # avoid a second identical editor reload between features.
            proof,label=FEATURE_CHECKS[key]
            proof(editor,front,base,post,engine)
            assert feature_state()==shared,("Feature leaked shared native state",key)
            evidence["checks"].append(label)
            evidence["executedFeatures"].append(key)
            print("PASS CI-003 isolated feature",key,engine,flush=True)
        assert evidence["executedFeatures"]==selected
        print("CI-003 feature coverage",json.dumps({"selected":selected,"executed":evidence["executedFeatures"],"unselected":evidence["unselectedFeatures"]}),flush=True)
        evidence["limitations"]+=["No real-device, screen reader or human accessibility certification.",
            "Selected resting contrast and controls only; custom author palettes and all states not certified.",
            "Standalone regression/lifecycle coverage is selected separately and runs in Chromium/PHP 8.3. Unselected features are not certified. Browser viewport and root font emulation are not OS/browser zoom."]
        print("PASS candidate installed",engine,json.dumps(evidence,ensure_ascii=True),flush=True)
    except Exception:
        front.screenshot(path="wordpress-reference-candidate-failure-frontend.png",full_page=True)
        editor.screenshot(path="wordpress-reference-candidate-failure-editor.png")
        raise
    finally:
        pathlib.Path("wordpress-candidate-evidence.json").write_text(json.dumps(evidence,indent=2)+"\n")
        try:
            if original is not None:
                reopen()
                save_styles(editor,record,original.get("styles",{}),original.get("settings",{}))
        finally:
            browser.close()
