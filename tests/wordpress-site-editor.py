"""Batch 15 native Site Editor live synchronization and permissions.

The disposable installation is seeded with actual native template/page blocks.
The UI performs native radius edits, undo/redo and save. Native core-data edits
exercise color and reset paths without fabricating a second style editor.
"""
import os
import re
from playwright.sync_api import sync_playwright, expect
from wordpress_native import global_styles_id, read_styles, save_styles

base=os.environ["WP_BASE"]
post=int(os.environ["WP_TEST_PAGE"])
edit=f"{base}/wp-admin/post.php?post={post}&action=edit"
site=base+"/wp-admin/site-editor.php?postId=uibms-reference%2F%2Fpage&postType=wp_template&canvas=edit"
appearance=base+"/wp-admin/themes.php?page=uibms-reference-appearance"
STYLE="""e=>{
    const c=getComputedStyle(e),w=e.closest('.wp-block-button');
    return {radius:parseFloat(c.borderTopLeftRadius),border:parseFloat(c.borderLeftWidth),
        rail:parseFloat(c.paddingLeft),right:parseFloat(c.paddingRight),
        fill:c.backgroundColor,input:w?.style.getPropertyValue('--_uibms-wp-button-radius'),
        color:w?.style.getPropertyValue('--_uibms-wp-action-fill'),height:e.getBoundingClientRect().height};
}"""
SETUP="""async post=>{
    const {createBlock,serialize,parse}=wp.blocks;
    const b=(name,attrs={},children=[])=>createBlock('core/'+name,attrs,children);
    const buttons=prefix=>b('buttons',{},[
        b('button',{text:prefix+' inherited action',url:'#end'}),
        b('button',{text:prefix+' local action',url:'#end',
            style:{border:{radius:'8px',width:'2px',style:'solid'}}})
    ]);
    const path='/wp/v2/templates/uibms-reference//page';
    const originalTemplate=await wp.apiFetch({path:path+'?context=edit'});
    const originalPage=await wp.apiFetch({path:'/wp/v2/pages/'+post+'?context=edit'});
    const pageContent=serialize([buttons('Page'),b('paragraph',{content:'Native page content stays editable.'})]);
    const templateContent=serialize([
        b('template-part',{slug:'header',theme:'uibms-reference',tagName:'header'}),
        b('group',{tagName:'main',layout:{type:'constrained'}},[
            buttons('Template'),b('post-content',{align:'full',layout:{type:'constrained'}})
        ]),
        b('template-part',{slug:'footer',theme:'uibms-reference',tagName:'footer'})
    ]);
    const flat=bs=>bs.flatMap(x=>[x,...flat(x.innerBlocks||[])]);
    for (const content of [pageContent,templateContent]) {
        if(flat(parse(content)).some(x=>x.isValid===false)||content.includes('--_uibms-wp-'))
            throw Error('Invalid saved native fixture');
    }
    await wp.apiFetch({path:'/wp/v2/pages/'+post,method:'POST',data:{content:pageContent}});
    await wp.apiFetch({path,method:'POST',data:{content:templateContent}});
    return {originalTemplate,originalPage,pageContent,templateContent};
}"""

def login(page,user,password):
    page.goto(base+"/wp-login.php")
    page.locator("#user_login").fill(user)
    page.locator("#user_pass").fill(password)
    page.locator("#wp-submit").click()
    page.wait_for_url("**/wp-admin/**")

def ready(page):
    page.wait_for_function("()=>!!window.wp?.blocks?.getBlockType('core/button') && !!wp.apiFetch && !!window.UIBMSReferenceGeometryConfig",timeout=90000)

def button(scope,prefix,local=False):
    return scope.locator(".wp-block-button__link",has_text=prefix+(" local action" if local else " inherited action")).first

def check(scope,prefix,radius,rail,fill=None,timeout=30000):
    action=button(scope,prefix)
    action.wait_for(timeout=90000)
    # Poll the actual painted style, not merely the authored data record.
    action.evaluate("""(e,expected)=>new Promise((resolve,reject)=>{
        const start=performance.now();
        function frame(){
            const c=getComputedStyle(e);
            if(Math.abs(parseFloat(c.borderTopLeftRadius)-expected[0])<=1 &&
                Math.abs(parseFloat(c.paddingLeft)-expected[1])<=1 &&
                (!expected[2]||c.backgroundColor===expected[2])) return resolve();
            if(performance.now()-start>expected[3])
                return reject(Error(JSON.stringify({expected,actual:[c.borderTopLeftRadius,c.paddingLeft,c.backgroundColor],
                    wrapper:e.closest('.wp-block-button')?.outerHTML})));
            requestAnimationFrame(frame);
        }
        frame();
    })""",[radius,rail,fill,timeout])
    s=action.evaluate(STYLE)
    assert abs(s["right"]-rail)<=1 and s["height"]>=43.9,(prefix,s)
    local=button(scope,prefix,True)
    local.wait_for(timeout=90000)
    ls=local.evaluate(STYLE)
    assert abs(ls["radius"]-8)<=1 and abs(ls["rail"]-12)<=1,(prefix,ls)
    return s

with sync_playwright() as p:
    browser=p.chromium.launch()
    context=browser.new_context(viewport={"width":1440,"height":960},reduced_motion="reduce")
    editor=context.new_page()
    front=browser.new_page(viewport={"width":1440,"height":960},reduced_motion="reduce")
    limited_context=browser.new_context(viewport={"width":1280,"height":900})
    limited=limited_context.new_page()
    editor.set_default_timeout(45000)
    record=None
    original=None
    fixture=None
    try:
        login(editor,os.environ["WP_TEST_USER"],os.environ["WP_TEST_PASSWORD"])
        editor.goto(edit,wait_until="domcontentloaded")
        ready(editor)
        record=global_styles_id(editor)
        original=read_styles(editor,record)
        fixture=editor.evaluate(SETUP,post)
        # Native stored starting point, with a known explicit border owner.
        first={"blocks":{"core/button":{"border":{"radius":"18px","width":"2px","style":"solid"}}}}
        save_styles(editor,record,first,{})
        def open_site():
            editor.goto(site,wait_until="domcontentloaded")
            ready(editor)
            editor.evaluate("""()=>['welcomeGuide','welcomeGuideStyles','welcomeGuidePage','welcomeGuideTemplate'].forEach(k=>wp.data.dispatch('core/preferences').set('core/edit-site',k,false))""")
            editor.wait_for_function("""id=>{
                const record=wp.data.select('core').getEditedEntityRecord('root','globalStyles',id);
                return record&&record.styles&&record.settings;
            }""",arg=record,timeout=90000)
            cfg=editor.evaluate("()=>window.UIBMSReferenceGeometryConfig.nativePreview")
            assert cfg and cfg["id"]==record,("native preview authorization and ID",cfg)
            canvas=editor.frame_locator('iframe[name="editor-canvas"]')
            button(canvas,"Template").wait_for(timeout=90000)
            assert not editor.locator("body").evaluate("e=>!!getComputedStyle(e).getPropertyValue('--color-accent').trim()")
            return canvas
        def top():
            return editor.get_by_role("region",name="Editor top bar")
        def save_ui():
            top().get_by_role("button",name="Save",exact=True).click()
            panel=editor.get_by_role("region",name=re.compile("Editor publish|Save panel"))
            panel.get_by_role("button",name="Save",exact=True).click()
            expect(top().get_by_role("button",name="Save",exact=True)).to_be_disabled(timeout=90000)
        def native_radius():
            return editor.evaluate("""id=>{
                const r=wp.data.select('core').getEditedEntityRecord('root','globalStyles',id)?.styles?.blocks?.['core/button']?.border?.radius;
                return typeof r==='object'?r?.topLeft:r;
            }""",record)
        def wait_radius(value):
            editor.wait_for_function("""([id,value])=>{
                const r=wp.data.select('core').getEditedEntityRecord('root','globalStyles',id)?.styles?.blocks?.['core/button']?.border?.radius;
                return (typeof r==='object'?r?.topLeft:r)===value;
            }""",arg=[record,value],timeout=30000)
        def open_button_styles():
            top().get_by_role("button",name="Styles",exact=True).click(timeout=90000)
            editor.get_by_role("button",name="Blocks",exact=True).click()
            editor.get_by_role("button",name="Button",exact=True).click()
        def edit_radius(value):
            custom=editor.get_by_role("button",name="Set custom border radius",exact=True)
            if custom.count() and custom.first.is_visible():
                custom.first.click()
            field=editor.locator(".components-border-radius-control input:not([type=range])").first
            field.wait_for(timeout=30000)
            field.fill(str(value))
            field.press("Tab")
            wait_radius(str(value)+"px")
        canvas=open_site()
        front.goto(base+"/",wait_until="networkidle")
        check(front,"Template",18,16)
        check(front,"Page",18,16)
        check(canvas,"Template",18,16)
        open_button_styles()
        edit_radius(22)
        check(canvas,"Template",22,20)
        assert button(canvas,"Template").evaluate(STYLE)["input"]=="22px"
        # Native UI changed an unsaved style; public HTML and REST stay saved.
        assert read_styles(editor,record)["styles"]["blocks"]["core/button"]["border"]["radius"]=="18px"
        front.reload(wait_until="networkidle")
        check(front,"Template",18,16)
        editor.screenshot(path="wordpress-reference-site-editor-live-radius.png")
        # Undo and redo through Gutenberg's existing top bar.
        top().get_by_role("button",name="Undo",exact=True).click()
        wait_radius("18px")
        check(canvas,"Template",18,16)
        top().get_by_role("button",name="Redo",exact=True).click()
        wait_radius("22px")
        check(canvas,"Template",22,20)
        save_ui()
        front.reload(wait_until="networkidle")
        check(front,"Template",22,20)
        check(front,"Page",22,20)
        # A second native edit creates a distinct revision.
        edit_radius(20)
        check(canvas,"Template",20,18)
        save_ui()
        front.reload(wait_until="networkidle")
        check(front,"Template",20,18)
        print("Native Site Editor radius input, unsaved CSS rail, unchanged public page, undo/redo and save passed.",flush=True)
        # Native revision endpoint is the only revision store. Apply a stored
        # revision through the core-data entity, exactly the state used by
        # Gutenberg's native revision Apply control; save through native UI.
        revisions=editor.evaluate("""id=>wp.apiFetch({path:'/wp/v2/global-styles/'+id+'/revisions?per_page=100&context=edit'})""",record)
        def revision_radius(item):
            v=item.get("styles",{}).get("blocks",{}).get("core/button",{}).get("border",{}).get("radius")
            return v.get("topLeft") if isinstance(v,dict) else v
        revision=next((v for v in revisions if revision_radius(v)=="22px"),None)
        assert revision,("Native saved 22px revision not found",[(v.get("id"),revision_radius(v)) for v in revisions])
        editor.evaluate("""([id,r])=>wp.data.dispatch('core').editEntityRecord('root','globalStyles',id,{styles:r.styles,settings:r.settings})""",[record,revision])
        wait_radius("22px")
        check(canvas,"Template",22,20)
        check(front,"Template",20,18)
        save_ui()
        front.reload(wait_until="networkidle")
        check(front,"Template",22,20)
        print("Stored native revision restored into native entity and saved via native UI.",flush=True)
        # Read-only subscription also follows edited action inputs; no second
        # settings store, extra save request or mutation of native content.
        editor.evaluate("""id=>{
            const core=wp.data.select('core'),r=core.getEditedEntityRecord('root','globalStyles',id);
            const styles=structuredClone(r.styles);
            styles.blocks['core/button'].color={background:'#245f9e',text:'#ffffff'};
            wp.data.dispatch('core').editEntityRecord('root','globalStyles',id,{styles});
        }""",record)
        s=check(canvas,"Template",22,20,"rgb(36, 95, 158)")
        assert s["color"]=="#245f9e",s
        # Individual native reset, retaining the color override.
        editor.evaluate("""id=>{
            const r=wp.data.select('core').getEditedEntityRecord('root','globalStyles',id);
            const styles=structuredClone(r.styles);
            delete styles.blocks['core/button'].border.radius;
            wp.data.dispatch('core').editEntityRecord('root','globalStyles',id,{styles});
        }""",record)
        check(canvas,"Template",4,12,"rgb(36, 95, 158)")
        assert button(canvas,"Template").evaluate(STYLE)["input"]==""
        save_ui()
        front.reload(wait_until="networkidle")
        check(front,"Template",4,12,"rgb(36, 95, 158)")
        check(front,"Page",4,12,"rgb(36, 95, 158)")
        canvas=open_site()
        check(canvas,"Template",4,12,"rgb(36, 95, 158)")
        editor.goto(edit,wait_until="domcontentloaded")
        ready(editor)
        pc=editor.frame_locator('iframe[name="editor-canvas"]')
        check(pc,"Page",4,12,"rgb(36, 95, 158)")
        assert editor.evaluate("()=>window.UIBMSReferenceGeometryConfig.nativePreview===null")
        assert pc.get_by_text("Native page content stays editable.",exact=True).count()==1
        assert editor.evaluate("""()=>wp.blocks.serialize(wp.data.select('core/block-editor').getBlocks()).includes('--_uibms-wp-')===false""")
        saved_content=editor.evaluate("""async post=>(await wp.apiFetch({path:'/wp/v2/pages/'+post+'?context=edit'})).content.raw""",post)
        assert saved_content==fixture["pageContent"],"Global Styles changed authored page content"
        saved_template=editor.evaluate("""async ()=>(await wp.apiFetch({path:'/wp/v2/templates/uibms-reference//page?context=edit'})).content.raw""")
        assert saved_template==fixture["templateContent"],"Global Styles changed authored template"
        print("Unsaved solid action fill, individual native radius reset, persisted Site/Post Editor and frontend parity passed.",flush=True)
        # Native authorization and nonce checks against actual wp-admin.
        editor.goto(appearance)
        nonce=editor.locator('input[name="_wpnonce"]').input_value()
        assert nonce
        preview_nonce=editor.locator('input[name="uibms_builder_preview_nonce"]').input_value()
        preview_url=editor.locator("#uibms-builder-preview-draft").get_attribute("formaction")
        preview_revision=editor.locator('input[name="uibms_reference_appearance[_revision]"]').input_value()
        preview_form={"uibms_builder_preview":"draft","uibms_builder_preview_nonce":preview_nonce,
                      "uibms_reference_appearance[_form]":"1","uibms_reference_appearance[_revision]":preview_revision,
                      "uibms_reference_appearance[density]":"spacious"}
        form={"option_page":"uibms_reference_appearance","action":"update","_wpnonce":"invalid",
              "uibms_reference_appearance[density]":"spacious"}
        assert context.request.post(base+"/wp-admin/options.php",form=form).status==403
        expect(editor.get_by_label("Reset Density profile",exact=True)).to_be_visible()
        login(limited,os.environ["WP_LIMITED_USER"],os.environ["WP_LIMITED_PASSWORD"])
        denial=limited.goto(appearance)
        assert denial and denial.status==403
        assert limited_context.request.post(base+"/wp-admin/options.php",form={**form,"_wpnonce":nonce}).status==403
        assert limited_context.request.post(preview_url,form=preview_form).status==403
        limited.goto(edit,wait_until="domcontentloaded")
        ready(limited)
        assert not limited.locator('link[id="uibms-reference-builder-css"]').count()
        assert not limited.locator('script[id="uibms-reference-builder-js"]').count()
        assert limited.evaluate("()=>window.UIBMSReferenceGeometryConfig.nativePreview===null")
        rejected=limited.evaluate("""async id=>{
            try {await wp.apiFetch({path:'/wp/v2/global-styles/'+id,method:'POST',data:{styles:{}}});return false;}
            catch(e){return [401,403].includes(e.data?.status);}
        }""",record)
        assert rejected,"Unauthorized editor changed native Global Styles"
        editor.goto(appearance)
        expect(editor.locator("#uibms-appearance-density")).to_have_value("compact")
        print("Native permissions, denied forged nonce, denied editor style writes, isolated admin shell passed.",flush=True)
    except Exception:
        editor.screenshot(path="wordpress-reference-site-editor-failure.png")
        front.screenshot(path="wordpress-reference-site-editor-failure-frontend.png",full_page=True)
        raise
    finally:
        try:
            if original is not None:
                editor.goto(edit,wait_until="domcontentloaded")
                ready(editor)
                save_styles(editor,record,original.get("styles",{}),original.get("settings",{}))
                if fixture:
                    editor.evaluate("""async ([post,f])=>{
                        await wp.apiFetch({path:'/wp/v2/pages/'+post,method:'POST',data:{content:f.originalPage.content.raw}});
                        await wp.apiFetch({path:'/wp/v2/templates/uibms-reference//page',method:'POST',data:
                            f.originalTemplate.source==='theme'?{source:'theme'}:{content:f.originalTemplate.content.raw}});
                    }""",[post,fixture])
        finally:
            browser.close()
