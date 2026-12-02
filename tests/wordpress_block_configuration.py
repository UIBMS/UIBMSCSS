"""WP-12 actual native block catalogue, editor controls and persisted contexts."""
import json
from pathlib import Path
from urllib.parse import parse_qs,urlsplit
from playwright.sync_api import expect
from wordpress_native import global_styles_id,read_styles,save_styles

THEME="uibms-reference"
CATALOGUE=Path(__file__).resolve().parents[1]/"extensions/wordpress/catalogue.json"

def verify_block_configuration(editor,front,base,post,engine):
    def ready():
        editor.wait_for_function("""()=>!!window.wp?.apiFetch&&
            !!wp.blocks?.getBlockType('core/group')&&!!window.UIBMSReferenceGeometryConfig""",timeout=90000)
    def reopen(pid=post):
        editor.goto(f"{base}/wp-admin/post.php?post={pid}&action=edit",wait_until="domcontentloaded")
        ready()
        editor.evaluate("""()=>{for(const scope of ['core','core/edit-post','core/editor'])
            wp.data.dispatch('core/preferences').set(scope,'welcomeGuide',false);}""")
    def api(path,method="GET",data=None):
        return editor.evaluate("([path,method,data])=>wp.apiFetch({path,method,...(data===null?{}:{data})})",[path,method,data])
    def group_locator(scope,selector):
        if scope is front:
            return scope.locator(selector)
        # Native Gutenberg owns the editing wrapper ID (block-CLIENT_ID).
        # Resolve the authored HTML anchor through its block record instead
        # of assuming the saved frontend DOM ID is also the editor ID.
        assert selector.startswith("#wp12-"),selector
        anchor=selector[1:]
        ids=editor.evaluate("""anchor=>{
            const flat=bs=>bs.flatMap(b=>[b,...flat(b.innerBlocks||[])]);
            return flat(wp.data.select('core/block-editor').getBlocks())
                .filter(b=>b.name==='core/group'&&b.attributes.anchor===anchor).map(b=>b.clientId);
        }""",anchor)
        assert len(ids)==1,(anchor,ids)
        return scope.locator('[data-type="core/group"][data-block="'+ids[0]+'"]')
    def snapshot(scope,selector):
        return group_locator(scope,selector).evaluate("""e=>{
            const c=getComputedStyle(e),b=e.querySelector('.wp-block-button__link'),s=b&&getComputedStyle(b);
            return {space:c.getPropertyValue('--space').trim(),radius:c.getPropertyValue('--radius').trim(),
                accent:c.getPropertyValue('--color-accent').trim(),family:c.getPropertyValue('--font-family').trim(),
                density:e.getAttribute('data-density'),shape:e.getAttribute('data-shape'),palette:e.getAttribute('data-palette'),
                buttonRadius:s?parseFloat(s.borderTopLeftRadius):null,buttonPadding:s?parseFloat(s.paddingInlineStart):null,
                buttonHeight:b?b.getBoundingClientRect().height:null};
        }""")
    def front_load():
        front.set_viewport_size({"width":1280,"height":900})
        front.goto(page["link"],wait_until="networkidle")
    def canvas():
        iframe=editor.frame_locator('iframe[name="editor-canvas"]')
        editor.wait_for_function("""()=>wp.data.select('core/block-editor').getBlocks()
            .some(b=>b.name==='core/group'&&b.attributes.anchor==='wp12-context')""",timeout=90000)
        expect(group_locator(iframe,"#wp12-context")).to_be_visible(timeout=90000)
        editor.wait_for_function("""()=>{const f=document.querySelector('iframe[name="editor-canvas"]'),d=f?.contentDocument;
            return d?.readyState==='complete'&&!!d.querySelector('.editor-styles-wrapper')&&
                !!getComputedStyle(d.querySelector('.editor-styles-wrapper')).getPropertyValue('--color-accent').trim()}""",timeout=90000)
        return iframe
    reopen()
    baseline=api("/wp/v2/pages/"+str(post)+"?context=edit")["content"]["raw"]
    record=global_styles_id(editor)
    original=read_styles(editor,record)
    page=preset=None
    try:
        # The complete maintained inventory is visible in the actual native
        # Theme Builder. No assumption that every listed block is supported
        # by a standalone native styling panel.
        editor.goto(base+"/wp-admin/themes.php?page=uibms-reference-appearance&uibms-panel=blocks")
        expect(editor.locator("#uibms-builder-blocks")).to_be_visible()
        known=set(json.loads(CATALOGUE.read_text())["blocks"])
        actual=set(editor.locator("#uibms-builder-blocks [data-uibms-block]").evaluate_all("es=>es.map(e=>e.dataset.uibmsBlock)"))
        assert known<=actual,(known-actual)
        search=editor.get_by_label("Search native blocks")
        expect(search).to_be_visible()
        search.fill("core/button")
        button=editor.locator('[data-uibms-block="core/button"]')
        expect(button).to_be_visible()
        expect(editor.locator('[data-uibms-block="core/paragraph"]')).to_be_hidden()
        href=button.locator("a").get_attribute("href")
        q=parse_qs(urlsplit(href).query)
        assert q["p"]==["/styles"] and q["section"]==["/blocks/core%2Fbutton"] and q["preview"]==["stylebook"],q
        search.fill("")
        assert editor.locator("#uibms-builder-blocks [data-uibms-block][hidden]").count()==0
        # Follow the real per-block URL, not a hand-built replacement UI.
        editor.goto(href,wait_until="domcontentloaded")
        expect(editor.locator(".edit-site-global-styles-header",has_text="Button").first).to_be_visible(timeout=90000)
        landed=parse_qs(urlsplit(editor.url).query)
        assert landed.get("p")==["/styles"] and landed.get("section")==["/blocks/core%2Fbutton"],landed
        reopen()
        assert editor.evaluate("()=>wp.blocks.getBlockType('core/group').attributes.uibmsContext?.type")== "object"
        raw=editor.evaluate("""()=>{
            const b=(name,a={},kids=[])=>wp.blocks.createBlock('core/'+name,a,kids);
            const buttons=(text,radius)=>b('buttons',{},[b('button',{text,url:'#wp12-neutral',...(radius===undefined?{}:{style:{border:{radius}}})})]);
            const group=(anchor,context,kids,style)=>b('group',{anchor,layout:{type:'default'},...(context===undefined?{}:{uibmsContext:context}),...(style?{style}:{})},kids);
            const text=value=>b('paragraph',{content:value});
            const blocks=[
                group('wp12-neutral',undefined,[text('Neutral native Group'),buttons('Neutral action')]),
                group('wp12-context',{density:'spacious',shape:'sharp',palette:'ocean',typography:'technical'},[
                    text('Context content'),buttons('Inherited context action'),
                    group('wp12-child',{density:'compact',shape:'rounded'},[text('Nested context'),buttons('Nested context action')]),
                    group('wp12-zero',undefined,[buttons('Explicit zero action','0px')]),
                    group('wp12-math',undefined,[text('Native mathematical inset')],{spacing:{padding:{top:'calc(1rem + 2px)',bottom:'calc(1rem + 2px)',left:'calc(1rem + 2px)',right:'calc(1rem + 2px)'}}})
                ]),
                group('wp12-invalid',{density:'invalid',shape:['sharp'],palette:'invalid" onclick="invalid',unknown:'value','site-layout':'default'},[text('Invalid profiles inherit'),buttons('Invalid profile action')])
            ];
            const raw=wp.blocks.serialize(blocks);
            const flat=bs=>bs.flatMap(x=>[x,...flat(x.innerBlocks||[])]);
            const parsed=wp.blocks.parse(raw);
            if(flat(parsed).some(x=>x.isValid===false)||parsed[1].attributes.uibmsContext.shape!=='sharp')throw Error('Native saved context invalid');
            return raw;
        }""")
        # No new attributes in the saved Group HTML: only the native block
        # comment carries the theme enhancement.
        assert "uibmsContext" in raw and 'data-density=' not in raw and '--_uibms-wp-' not in raw,raw
        page=api("/wp/v2/pages","POST",{"title":"WP12 native configuration proof","status":"publish","content":raw,"comment_status":"closed"})
        pid=page["id"]
        page_path="/wp/v2/pages/"+str(pid)
        front_load()
        reopen(pid)
        editor_canvas=canvas()
        for scope in (front,editor_canvas):
            parent=snapshot(scope,"#wp12-context")
            child=snapshot(scope,"#wp12-child")
            neutral=snapshot(scope,"#wp12-neutral")
            invalid=snapshot(scope,"#wp12-invalid")
            assert parent["density"]=="spacious" and parent["shape"]=="sharp" and parent["palette"]=="ocean",parent
            assert parent["space"]=="1.5rem" and parent["radius"]=="0px" and "monospace" in parent["family"],parent
            assert child["density"]=="compact" and child["shape"]=="rounded" and child["palette"] is None,child
            assert child["space"]=="0.75rem" and child["radius"]=="0.75rem" and child["accent"]==parent["accent"],child
            assert abs(parent["buttonRadius"])<=1 and abs(child["buttonRadius"]-12)<=1,(parent,child)
            assert all(invalid[k] is None for k in ("density","shape","palette")),invalid
            assert invalid["space"]==neutral["space"] and invalid["radius"]==neutral["radius"],(invalid,neutral)
            assert snapshot(scope,"#wp12-zero")["buttonRadius"]==0
            assert not group_locator(scope,"#wp12-neutral").evaluate("e=>e.classList.contains('card')||e.classList.contains('panel')")
            math=group_locator(scope,"#wp12-math").evaluate("""e=>{
                const c=getComputedStyle(e),d=e.ownerDocument,p=d.createElement('span');
                p.style.cssText='display:block;position:absolute;visibility:hidden;padding:calc(1rem + 2px)';
                e.append(p);const expected=parseFloat(getComputedStyle(p).paddingTop);p.remove();
                return [parseFloat(c.paddingTop),parseFloat(c.paddingInlineStart),expected];
            }""")
            assert abs(math[0]-math[2])<=1 and abs(math[1]-math[2])<=1,math
        a=snapshot(front,"#wp12-context"); b=snapshot(editor_canvas,"#wp12-context")
        for key in ("space","radius","accent","family","density","shape","palette"):
            assert a[key]==b[key],(key,a,b)
        for key in ("buttonRadius","buttonPadding","buttonHeight"):
            assert abs(a[key]-b[key])<=1,(key,a,b)
        # Native global block styles override framework defaults; local zero
        # remains independent. Removing the native global record restores the
        # local contextual profile, without editing the saved post.
        reopen()
        save_styles(editor,record,{"blocks":{"core/button":{"border":{"radius":"18px","width":"2px","style":"solid"}}}}, {})
        front_load()
        reopen(pid)
        editor_canvas=canvas()
        for scope in (front,editor_canvas):
            assert snapshot(scope,"#wp12-context")["buttonRadius"]==18
            assert snapshot(scope,"#wp12-child")["buttonRadius"]==18
            assert snapshot(scope,"#wp12-zero")["buttonRadius"]==0
        reopen()
        save_styles(editor,record,{}, {})
        front_load()
        reopen(pid)
        editor_canvas=canvas()
        for scope in (front,editor_canvas):
            assert snapshot(scope,"#wp12-context")["buttonRadius"]==0
            assert abs(snapshot(scope,"#wp12-child")["buttonRadius"]-12)<=1
        # Actual native Group inspector and editor save. Select the owner,
        # use its native sidebar, and change only one independent axis.
        editor.evaluate("""()=>{
            const block=wp.data.select('core/block-editor').getBlocks().find(b=>b.attributes.anchor==='wp12-context');
            wp.data.dispatch('core/block-editor').selectBlock(block.clientId);
            wp.data.dispatch('core/edit-post').openGeneralSidebar('edit-post/block');
        }""")
        panel=editor.get_by_role("button",name="UIBMS appearance context",exact=True)
        expect(panel).to_be_visible(timeout=90000)
        if panel.get_attribute("aria-expanded")!="true":
            panel.click()
        density=editor.get_by_label("Density",exact=True)
        expect(density).to_have_value("spacious")
        density.select_option("compact")
        expect(density).to_have_value("compact")
        expect(group_locator(editor_canvas,"#wp12-context")).to_have_attribute("data-density","compact")
        expect(front.locator("#wp12-context")).to_have_attribute("data-density","spacious")
        assert api(page_path+"?context=edit")["content"]["raw"]==raw
        editor.evaluate("async()=>{await wp.data.dispatch('core/editor').savePost()}")
        editor.wait_for_function("()=>!wp.data.select('core/editor').isSavingPost()",timeout=90000)
        updated=api(page_path+"?context=edit")["content"]["raw"]
        assert updated!=raw and 'data-density=' not in updated
        front_load()
        expect(front.locator("#wp12-context")).to_have_attribute("data-density","compact")
        expect(front.locator("#wp12-context")).to_have_attribute("data-shape","sharp")
        # Preserve native unsynced block presets; inserting a copy and
        # changing it must not alter the original pattern record.
        single=editor.evaluate("""raw=>wp.blocks.serialize([wp.blocks.parse(raw)[1]])""",updated)
        preset=api("/wp/v2/blocks","POST",{"title":"WP12 reusable native block proof","status":"publish","content":single,"meta":{"wp_pattern_sync_status":"unsynced"}})
        assert preset["wp_pattern_sync_status"]=="unsynced"
        copied=editor.evaluate("""raw=>{
            const blocks=wp.blocks.parse(raw);
            blocks[0].attributes={...blocks[0].attributes,anchor:'wp12-copy',uibmsContext:{...blocks[0].attributes.uibmsContext,density:'spacious'}};
            return wp.blocks.serialize(blocks);
        }""",single)
        api(page_path,"POST",{"content":copied})
        front_load()
        expect(front.locator("#wp12-copy")).to_have_attribute("data-density","spacious")
        assert api("/wp/v2/blocks/"+str(preset["id"])+"?context=edit")["content"]["raw"]==single
        # Invalid profile values do not produce arbitrary data attributes;
        # normal native HTML remains portable, and removing the local
        # selection restores the actual site's inherited density.
        reset=editor.evaluate("""raw=>{
            const blocks=wp.blocks.parse(raw);delete blocks[0].attributes.uibmsContext;
            return wp.blocks.serialize(blocks);
        }""",copied)
        api(page_path,"POST",{"content":reset})
        front_load()
        assert front.locator("#wp12-copy").get_attribute("data-density") is None
        reopen()
        assert api("/wp/v2/pages/"+str(post)+"?context=edit")["content"]["raw"]==baseline
        print("PASS WP-12 native registry catalogue, Style Book route, native Global Styles and local zero/reset, saved contextual Group controls, safe native math and independent unsynced pattern",engine,flush=True)
    finally:
        reopen()
        save_styles(editor,record,original.get("styles",{}),original.get("settings",{}))
        if page: api("/wp/v2/pages/"+str(page["id"])+"?force=true","DELETE")
        if preset: api("/wp/v2/blocks/"+str(preset["id"])+"?force=true","DELETE")
        front.set_viewport_size({"width":1280,"height":900})
        front.goto(base+"/",wait_until="networkidle")
