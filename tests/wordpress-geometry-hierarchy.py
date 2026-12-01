"""Installed native block hierarchy proof; no saved private markup or injected CSS."""
import os
import re
from playwright.sync_api import sync_playwright, expect
from wordpress_native import global_styles_id, read_styles, save_styles

BASE=os.environ["WP_BASE"]
ENGINE=os.getenv("WP_TEST_BROWSER","chromium")
ORIGINAL_POST=int(os.environ["WP_TEST_PAGE"])
STYLE="""e=>{
    const c=getComputedStyle(e);
    return {radius:parseFloat(c.borderTopLeftRadius),border:parseFloat(c.borderLeftWidth),
        left:parseFloat(c.paddingLeft),right:parseFloat(c.paddingRight),
        top:parseFloat(c.paddingTop),bottom:parseFloat(c.paddingBottom),
        own:e.style.getPropertyValue('--_uibms-wp-frame-radius')};
}"""
def near(a,b,label):
    assert abs(a-b)<=1,(label,a,b)

def box(loc):
    loc.wait_for(timeout=90000)
    return loc.evaluate(STYLE)

with sync_playwright() as p:
    browser=getattr(p,ENGINE).launch()
    ctx=browser.new_context(viewport={"width":1280,"height":920},reduced_motion="reduce")
    edit=ctx.new_page()
    front=browser.new_page(viewport={"width":1280,"height":920},reduced_motion="reduce")
    edit.set_default_timeout(45000)
    new_post=None
    styles=None
    try:
        edit.goto(BASE+"/wp-login.php")
        edit.locator("#user_login").fill(os.environ["WP_TEST_USER"])
        edit.locator("#user_pass").fill(os.environ["WP_TEST_PASSWORD"])
        edit.locator("#wp-submit").click()
        edit.wait_for_url("**/wp-admin/**")
        def open_edit(pid):
            edit.goto(f"{BASE}/wp-admin/post.php?post={pid}&action=edit",wait_until="domcontentloaded")
            edit.wait_for_function("""()=>!!window.wp?.blocks?.getBlockType('core/column') &&
                !!wp.apiFetch && !!window.UIBMSReferenceGeometryConfig &&
                !!wp.data.select('core/editor')?.getCurrentPostId?.()""",timeout=90000)
            edit.evaluate("""()=>{for(const scope of ['core','core/edit-post','core/editor'])
                wp.data.dispatch('core/preferences').set(scope,'welcomeGuide',false);}""")
            return edit.frame_locator('iframe[name="editor-canvas"]')
        open_edit(ORIGINAL_POST)
        style_id=global_styles_id(edit)
        styles=read_styles(edit,style_id)
        save_styles(edit,style_id,{})
        new_post=edit.evaluate("""async mediaId=>{
            const {createBlock,serialize}=wp.blocks;
            const b=(name,a={},c=[])=>createBlock('core/'+name,a,c);
            const text=t=>b('paragraph',{content:t});
            const group=(a,c)=>b('group',{layout:{type:'default'},...a},c);
            const pad=Object.fromEntries(['top','right','bottom','left'].map(s=>[s,'0px']));
            const columns=b('columns',{},[
                b('column',{},[text('Automatic hierarchy leaf')]),
                b('column',{style:{border:{radius:'0px'},spacing:{padding:pad}}},[text('Manual hierarchy leaf')])
            ]);
            const attachment=await wp.apiFetch({path:'/wp/v2/media/'+mediaId});
            const url=attachment.source_url;
            const mediaBorder={radius:'24px',width:'0px',style:'none'};
            const blocks=[
                group({anchor:'geometry-root',style:{border:{radius:'64px',width:'0px',style:'none'}}},
                    [group({anchor:'geometry-neutral-wrapper'},[columns])]),
                group({anchor:'geometry-default-root'},[
                    b('columns',{},[b('column',{},[text('Default hierarchy leaf')])])
                ]),
                b('cover',{anchor:'hierarchy-cover',id:mediaId,url,dimRatio:30,focalPoint:{x:.25,y:.75},
                    minHeight:200,minHeightUnit:'px',layout:{type:'constrained'},style:{border:mediaBorder}},[text('Contextual Cover content')]),
                b('media-text',{anchor:'hierarchy-media-text',mediaId,mediaType:'image',mediaUrl:url,mediaAlt:'Contextual media image',
                    mediaPosition:'right',mediaWidth:40,isStackedOnMobile:true,style:{border:mediaBorder}},[text('Contextual Media and Text content')])
            ];
            const raw=serialize(blocks);
            if(wp.blocks.parse(raw).some(x=>x.isValid===false))throw Error('Invalid native fixture');
            return (await wp.apiFetch({path:'/wp/v2/pages',method:'POST',
                data:{title:'Native recursive geometry proof',status:'publish',content:raw}})).id;
        }""",int(os.environ["WP_TEST_MEDIA"]))
        url=BASE+"/?page_id="+str(new_post)
        canvas=open_edit(new_post)
        edit.wait_for_function("""()=>wp.data.select('core/block-editor').getBlocks().some(b=>b.attributes.anchor==='geometry-root')""",timeout=90000)
        def locs(scope,editor):
            if editor:
                root=scope.locator('[data-type="core/group"]').filter(has_text="Automatic hierarchy leaf").first
                middle=root.locator('[data-type="core/group"]').filter(has_text="Automatic hierarchy leaf").first
                auto=scope.locator('[data-type="core/column"]').filter(has_text="Automatic hierarchy leaf").first
                manual=scope.locator('[data-type="core/column"]').filter(has_text="Manual hierarchy leaf").first
                default_root=scope.locator('[data-type="core/group"]').filter(has_text="Default hierarchy leaf").first
                default_leaf=scope.locator('[data-type="core/column"]').filter(has_text="Default hierarchy leaf").first
            else:
                root=scope.locator("#geometry-root")
                middle=scope.locator("#geometry-neutral-wrapper")
                auto=scope.locator(".wp-block-column").filter(has_text="Automatic hierarchy leaf").first
                manual=scope.locator(".wp-block-column").filter(has_text="Manual hierarchy leaf").first
                default_root=scope.locator("#geometry-default-root")
                default_leaf=scope.locator(".wp-block-column").filter(has_text="Default hierarchy leaf").first
            return root,middle,auto,manual,default_root,default_leaf
        def verify(scope,editor=False,manual_radius=0,manual_padding=0):
            root,middle,auto,manual,default_root,default_leaf=locs(scope,editor)
            expect(root).to_have_attribute("style",re.compile(r"--_uibms-wp-context-radius-"),timeout=90000)
            expect(auto).to_have_attribute("style",re.compile(r"--_uibms-wp-frame-radius"),timeout=90000)
            r=box(root); a=box(auto); m=box(manual)
            near(r["radius"],64,"authored root radius")
            near(r["left"],r["top"],"structural owner uses uniform inset")
            inner=max(0,r["radius"]-max(r["left"],r["right"],r["top"],r["bottom"])-r["border"])
            near(a["radius"],inner,"ancestor radius through transparent wrappers")
            near(a["left"],max(r["top"],inner-a["border"]),"derived text rail")
            assert not box(middle)["own"],"neutral wrapper must not become an owner"
            near(m["radius"],inner if manual_radius is None else manual_radius,"manual/reset radius")
            near(m["left"],manual_padding,"explicit zero spacing")
            assert not box(default_root)["own"],"unstyled top wrapper must stay native"
            expect(default_leaf).to_have_attribute("style",re.compile(r"--_uibms-wp-frame-radius"),timeout=90000)
            leaf=box(default_leaf)
            assert leaf["radius"]>0 and leaf["left"]>0,("root token fallback",leaf)
            cover=scope.locator(".wp-block-cover").filter(has_text="Contextual Cover content").first
            media=scope.locator(".wp-block-media-text").filter(has_text="Contextual Media and Text content").first
            expect(cover).to_have_attribute("style",re.compile(r"--_uibms-wp-frame-radius"),timeout=90000)
            expect(media).to_have_attribute("style",re.compile(r"--_uibms-wp-media-text-rail"),timeout=90000)
            cv=box(cover); mt=box(media); content=box(media.locator(":scope > .wp-block-media-text__content"))
            near(cv["radius"],24,"Cover authored radius")
            near(cv["left"],max(cv["top"],24-cv["border"]),"Cover contextual content rail")
            near(mt["radius"],24,"Media/Text authored radius")
            near(content["left"],max(content["top"],24-mt["border"]),"Media/Text independent content rail")
            assert media.locator(":scope > .wp-block-media-text__media").count()==1
            assert cover.locator(".wp-block-cover__inner-container").count()==1
            return r,a
        def both(manual_radius=0):
            front.goto(url,wait_until="networkidle")
            f=verify(front,False,manual_radius)
            e=verify(canvas,True,manual_radius)
            for x,y in zip(f,e):
                for key in ("radius","border","left","top"):
                    near(x[key],y[key],"frontend/editor parity "+key)
            return f
        baseline=both()
        # Real native author settings and save/reset, not synthetic DOM styles.
        def change(border,background=None,reset=False):
            edit.evaluate("""async ({border,background,reset})=>{
                const be=wp.data.select('core/block-editor'),d=wp.data.dispatch('core/block-editor');
                const flat=bs=>bs.flatMap(b=>[b,...flat(b.innerBlocks||[])]);
                const blocks=flat(be.getBlocks());
                const root=blocks.find(b=>b.attributes.anchor==='geometry-root');
                const leaf=blocks.find(b=>b.name==='core/column'&&JSON.stringify(b.innerBlocks).includes('Manual hierarchy leaf'));
                if(!root||!leaf)throw Error('Missing native hierarchy blocks');
                const style={...root.attributes.style,border};
                if(background===null)delete style.color;else style.color={background};
                d.updateBlockAttributes(root.clientId,{style});
                if(reset){const s={...leaf.attributes.style};delete s.border;d.updateBlockAttributes(leaf.clientId,{style:s});}
                await wp.data.dispatch('core/editor').savePost();
                if(wp.data.select('core/editor').didPostSaveRequestFail())throw Error('Native save failed');
            }""",{"border":border,"background":background,"reset":reset})
            edit.wait_for_function("()=>!wp.data.select('core/editor').isSavingPost()",timeout=90000)
        change({"radius":"64px","width":"0px","style":"none"},"#eeeeee")
        canvas=open_edit(new_post)
        colored=both()
        for x,y in zip(baseline,colored):
            for key in ("radius","border","left","top"):
                near(x[key],y[key],"decoration independence "+key)
        change({"radius":"64px","width":"2px","style":"solid","color":"#444444"},reset=True)
        canvas=open_edit(new_post)
        bordered=both(None)
        near(baseline[1]["radius"]-bordered[1]["radius"],2,"actual parent border changes inset")
        raw=edit.evaluate("""async id=>(await wp.apiFetch({path:'/wp/v2/pages/'+id+'?context=edit'})).content.raw""",new_post)
        assert "--_uibms-wp-" not in raw and "wp:uibms/" not in raw
        assert edit.evaluate("""raw=>{const flat=bs=>bs.flatMap(b=>[b,...flat(b.innerBlocks||[])]);return flat(wp.blocks.parse(raw)).every(b=>b.isValid!==false)}""",raw)
        front.screenshot(path="wordpress-reference-hierarchy-frontend.png",full_page=True)
        edit.screenshot(path="wordpress-reference-hierarchy-editor.png")
        print("PASS native recursive geometry, unstyled wrappers, color independence, border width, explicit zero and reset",ENGINE,flush=True)
    finally:
        try:
            if new_post or styles is not None:
                open_edit(ORIGINAL_POST)
                if new_post:
                    edit.evaluate("id=>wp.apiFetch({path:'/wp/v2/pages/'+id+'?force=true',method:'DELETE'})",new_post)
                if styles is not None:
                    save_styles(edit,style_id,styles.get("styles",{}))
        finally:
            browser.close()
