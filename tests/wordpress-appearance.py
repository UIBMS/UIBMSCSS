"""Exercise the administrator form, saved selections and real public/editor CSS."""
import os
import json
import pathlib
import subprocess
from urllib.parse import parse_qs, urlsplit
from playwright.sync_api import sync_playwright, expect
from wordpress_native import global_styles_id, read_styles, save_styles

colors=json.loads((pathlib.Path(__file__).parent.parent/'extensions/wordpress/generated/uibms-reference/colors.json').read_text())
base=os.environ["WP_BASE"]
post=os.environ["WP_TEST_PAGE"]
settings=base+"/wp-admin/themes.php?page=uibms-reference-appearance"
# CI-003: pure PHP configuration assertions execute once in the mandatory
# package job, before any installed browser suite.
cli=pathlib.Path(os.environ["RUNNER_TEMP"])/"wp-cli.phar"
def wp(*args):
    return subprocess.check_output(["php",str(cli),"--path="+os.environ["WP_ROOT"],*map(str,args)],text=True).strip()
def record():
    return json.loads(wp("option","get","uibms_reference_appearance","--format=json"))
def mode(page,key,value):
    page.locator("#uibms-mode-"+key).select_option(value)
    page.locator("#submit").click()
    page.wait_for_url("**/themes.php?page=uibms-reference-appearance**")
STYLE="""e => {
    const c=getComputedStyle(e);
    return Object.fromEntries(['colorScheme','--space','--radius','--font-family','--signature-time',
        '--border-intensity'].map(k=>[k,k.startsWith('--')?c.getPropertyValue(k).trim():c[k]]));
}"""
def pick(page, values):
    for key,value in values.items():
        page.locator("#uibms-appearance-"+key).select_option(value)
    page.locator("#submit").click()
    page.wait_for_url("**/themes.php?page=uibms-reference-appearance**")
    for key,value in values.items():
        expect(page.locator("#uibms-appearance-"+key)).to_have_value(value)

with sync_playwright() as p:
    browser=p.chromium.launch()
    editor=browser.new_context(viewport={"width":1280,"height":900},reduced_motion="reduce")
    public=browser.new_context(viewport={"width":1280,"height":900},reduced_motion="reduce")
    page=editor.new_page()
    front=public.new_page()
    try:
        page.goto(base+"/wp-login.php")
        page.locator("#user_login").fill(os.environ["WP_TEST_USER"])
        page.locator("#user_pass").fill(os.environ["WP_TEST_PASSWORD"])
        page.locator("#wp-submit").click()
        page.wait_for_url("**/wp-admin/**")
        page.goto(settings)
        assert page.locator("select[id^=uibms-appearance-]").count()==9
        expect(page.locator("#uibms-appearance-site-layout")).to_have_value("fluid")
        values={"theme":"dark","palette":"ocean","density":"spacious","shape":"organic","border":"strong","shadow":"subtle","typography":"editorial","effects":"none"}
        pick(page,values)
        page.screenshot(path="wordpress-reference-appearance.png",full_page=True)
        front.goto(base+"/",wait_until="networkidle")
        root=front.locator("html")
        a=root.evaluate(STYLE)
        assert a["colorScheme"]=="dark" and a["--space"]=="1.5rem" and a["--radius"]=="1rem",a
        assert "Georgia" in a["--font-family"] and a["--signature-time"]=="0ms" and a["--border-intensity"]=="100%",a
        front_button=front.locator(".wp-block-button__link",has_text="Continue").first
        front_fill=front_button.evaluate("e=>getComputedStyle(e).backgroundColor")
        inside=front.locator(".wp-block-search__button-inside .wp-block-search__inside-wrapper")
        outside=front.locator(".wp-block-search__button-outside .wp-block-search__input").first
        assert inside.evaluate("e=>getComputedStyle(e).backgroundColor")==outside.evaluate("e=>getComputedStyle(e).backgroundColor"), "Inside search must inherit the same dark field surface"
        page.goto(base+"/wp-admin/post.php?post="+post+"&action=edit",wait_until="domcontentloaded")
        canvas=page.frame_locator('iframe[name="editor-canvas"]')
        button=canvas.locator(".wp-block-button__link",has_text="Continue").first
        button.wait_for(timeout=90000)
        b=canvas.locator(".editor-styles-wrapper").evaluate(STYLE)
        assert a==b,(a,b)
        assert button.evaluate("e=>getComputedStyle(e).backgroundColor")==front_fill
        assert not page.locator("body").evaluate("e=>!!getComputedStyle(e).getPropertyValue('--color-accent').trim()")
        # Existing authored contextual attributes, not new saved block
        # controls. Test on both actual documents; remove every probe.
        # The source profile expression is resolved by CSS in its own
        # color scheme rather than comparing serialized OKLCH strings.
        probe="""(owner,profiles)=>{
            const d=owner.ownerDocument;
            const baseline=getComputedStyle(owner);
            const parent=d.createElement('section');
            parent.setAttribute('data-density','compact');
            parent.setAttribute('data-shape','sharp');
            parent.setAttribute('data-typography','technical');
            owner.append(parent);
            const child=d.createElement('div'), expected=d.createElement('span');
            parent.append(child,expected);
            const c=()=>getComputedStyle(child);
            const token=(name)=>c().getPropertyValue(name).trim();
            const cases=[];
            try {
                for(const [palette,p] of Object.entries(profiles)) {
                    child.setAttribute('data-palette',palette);
                    child.style.backgroundColor='var(--color-accent)';
                    expected.style.backgroundColor=p.expressions.accent;
                    const equal=c().backgroundColor===getComputedStyle(expected).backgroundColor;
                    cases.push({palette,equal,space:token('--space'),radius:token('--radius'),family:token('--font-family')});
                }
                child.removeAttribute('data-palette');
                child.setAttribute('data-effects','fluid');
                const fluid=token('--signature-time');
                child.setAttribute('data-effects','dynamic');
                const dynamic=token('--signature-time');
                child.setAttribute('data-effects','none');
                const none=token('--signature-time');
                child.setAttribute('data-effects','not-a-supported-effect');
                const unknown=token('--signature-time');
                const accent=token('--color-accent');
                child.setAttribute('data-palette','not-a-supported-palette');
                const unknownPalette=token('--color-accent')===accent;
                return {cases,fluid,dynamic,none,unknown,unknownPalette};
            } finally {parent.remove();}
        }"""
        for owner in (front.locator("body"),canvas.locator(".editor-styles-wrapper")):
            result=owner.evaluate(probe,colors["profiles"])
            assert all(c["equal"] and c["space"]=="0.75rem" and c["radius"]=="0px" and "monospace" in c["family"] for c in result["cases"]),result
            assert result["fluid"]=="280ms" and result["dynamic"]=="220ms" and result["none"]=="0ms" and result["unknown"]=="0ms" and result["unknownPalette"],result
        # Unknown values on the actual root must inherit the saved profiles
        # just like unknown values on a nested context.
        for owner in (root,canvas.locator(".editor-styles-wrapper")):
            before=owner.evaluate(STYLE)
            owner.evaluate("e=>{e.dataset.palette='unknown';e.dataset.shape='unknown';e.dataset.typography='unknown';e.dataset.effects='unknown';}")
            assert owner.evaluate(STYLE)==before,(before,owner.evaluate(STYLE))
            owner.evaluate("e=>{delete e.dataset.palette;delete e.dataset.shape;delete e.dataset.typography;delete e.dataset.effects;}")
        print("Maintained optional local palettes/effects, independent density/shape/typography and unknown-root inheritance passed.",flush=True)
        # A local data attribute still takes priority over the site preset.
        root.evaluate("e=>e.dataset.shape='sharp'")
        assert root.evaluate("e=>getComputedStyle(e).getPropertyValue('--radius').trim()")=="0px"
        page.goto(settings)
        page.locator("button[name='uibms_reference_appearance[reset_profile]'][value='density']").click()
        page.wait_for_url("**/themes.php?page=uibms-reference-appearance**")
        expect(page.locator("#uibms-appearance-density")).to_have_value("compact")
        for key,value in values.items():
            if key!="density":
                expect(page.locator("#uibms-appearance-"+key)).to_have_value(value)
        front.goto(base+"/",wait_until="networkidle")
        assert root.evaluate(STYLE)["--space"]=="0.75rem"
        assert root.evaluate(STYLE)["--radius"]=="1rem"
        page.locator("button[name='uibms_reference_appearance[reset]']").click()
        page.wait_for_url("**/themes.php?page=uibms-reference-appearance**")
        for key,value in {"theme":"auto","palette":"default","density":"compact","shape":"soft","border":"subtle","shadow":"none","typography":"default","effects":"minimal"}.items():
            expect(page.locator("#uibms-appearance-"+key)).to_have_value(value)
        front.goto(base+"/",wait_until="networkidle")
        assert front.locator("html").evaluate("e=>getComputedStyle(e).getPropertyValue('--radius').trim()")=="0.25rem"
        assert record()=={"_version":1},record()
        expect(page.locator("#uibms-mode-current-density")).to_contain_text("Inherit")
        mode(page,"density","automatic")
        assert record()=={"_version":1,"density":"automatic"},record()
        expect(page.locator("#uibms-mode-current-density")).to_contain_text("Automatic")
        expect(page.locator("#uibms-appearance-density")).to_have_value("compact")
        mode(page,"shape","custom")
        assert record()=={"_version":1,"density":"automatic","shape":"soft"},record()
        expect(page.locator("#uibms-mode-current-shape")).to_contain_text("Custom")
        page.locator("#submit").click()
        page.wait_for_url("**/themes.php?page=uibms-reference-appearance**")
        saved=record()
        assert saved=={"_version":1,"density":"automatic","shape":"soft"},saved
        nonce=page.locator('input[name="_wpnonce"]').input_value()
        revision=page.locator('input[name="uibms_reference_appearance[_revision]"]').input_value()
        form={"option_page":"uibms_reference_appearance","action":"update","_wpnonce":nonce,
              "uibms_reference_appearance[_form]":"1","uibms_reference_appearance[_revision]":revision,
              "uibms_reference_appearance[density]":"0"}
        response=editor.request.post(base+"/wp-admin/options.php",form=form)
        assert response.status<400 and record()==saved,(response.status,record())
        page.goto(settings)
        mode(page,"shape","inherit")
        assert record()=={"_version":1,"density":"automatic"},record()
        response=editor.request.post(base+"/wp-admin/options.php",form={**form,"uibms_reference_appearance[density]":"spacious"})
        assert response.status<400 and record()=={"_version":1,"density":"automatic"},record()
        page.goto(settings)
        page.locator("button[name='uibms_reference_appearance[reset]']").click()
        page.wait_for_url("**/themes.php?page=uibms-reference-appearance**")
        assert record()=={"_version":1}
        front.goto(base+"/",wait_until="networkidle")
        assert front.locator("html").evaluate(STYLE)["--space"]=="0.75rem"
        print("Appearance settings: eight persisted profile choices, matching canvas/public defaults, local override, reset and admin isolation passed.")
        print("WP-01 installed configuration: sparse persistence, automatic and explicit defaults, removal, invalid input and stale form rejection passed.",flush=True)
        # WP-04: one actual native settings workspace and real homepage,
        # not a reconstructed mock. Draft input and preview requests do not
        # modify the supplementary option or any native authored records.
        def native_records():
            return wp("post","list","--post_type=wp_global_styles,wp_template,wp_template_part,wp_navigation,wp_block,page","--post_status=publish","--fields=ID,post_content","--orderby=ID","--order=ASC","--format=json")
        page.goto(settings)
        expect(page.get_by_role("heading",name="UIBMS Theme Builder",exact=True)).to_be_visible()
        expect(page.get_by_role("navigation",name="Theme Builder sections")).to_be_visible()
        expect(page.locator("form#uibms-builder-form")).to_have_count(1)
        # Shared admin safety floor: all section navigation anchors must
        # resolve to an actual visible section without exercising unrelated
        # native feature editing workflows.
        sections=page.get_by_role("navigation",name="Theme Builder sections").locator('a[href^="#"]').evaluate_all("es=>es.map(e=>e.getAttribute('href'))")
        assert sections,sections
        for href in sections:
            expect(page.locator(href)).to_have_count(1)
            expect(page.locator(href)).to_be_visible()
        assert page.locator('link[id="uibms-reference-builder-css"]').count()==1
        assert page.locator('script[id="uibms-reference-builder-js"]').count()==1
        assert not page.locator("body").evaluate("e=>!!getComputedStyle(e).getPropertyValue('--color-accent').trim()")
        # WP-17: every general Site Editor route uses the native WP 6.9 p
        # parameter; legacy path links silently land on the Design home.
        for selector,label,route in (
            ('#uibms-builder-header','Manage or create header template parts','/pattern'),
            ('#uibms-builder-header','Manage navigation menus','/navigation'),
            ('#uibms-builder-footer','Manage or create footer template parts','/pattern'),
            ('#uibms-builder-templates','Manage or create templates','/template'),
            ('#uibms-builder-post-cards','Browse or manage native card patterns','/pattern'),
            ('#uibms-builder-archives','Manage native patterns','/pattern'),
            ('#uibms-builder-archives','Manage or create archive templates','/template'),
            ('#uibms-builder-single-posts','Manage native patterns','/pattern'),
            ('#uibms-builder-single-posts','Manage or create templates','/template'),
        ):
            link=page.locator(selector).get_by_role('link',name=label,exact=True)
            expect(link).to_have_count(1)
            q=parse_qs(urlsplit(link.get_attribute('href')).query)
            assert q.get('p')==[route] and 'path' not in q,(selector,label,q)
        print('PASS WP-17 native Theme Builder route destinations',flush=True)
        native_before=native_records()
        stored=record()
        published_before=root.evaluate(STYLE)
        frame=page.frame_locator("#uibms-builder-preview-frame")
        frame_node=page.locator("#uibms-builder-preview-frame")
        expect(frame_node).to_have_attribute("sandbox","allow-same-origin")
        draft=page.locator("#uibms-builder-preview-draft")
        preview_url=draft.get_attribute("formaction")
        draft_nonce=page.locator('input[name="uibms_builder_preview_nonce"]').input_value()
        revision=page.locator('input[name="uibms_reference_appearance[_revision]"]').input_value()
        assert draft_nonce
        def preview(button,kind):
            with page.expect_response(lambda r:r.request.method=="POST" and "uibms_builder_preview=1" in r.url) as received:
                button.click()
            response=received.value
            assert response.status==200,response.status
            headers=response.headers
            assert "no-store" in headers.get("cache-control",""),headers
            assert "noindex" in headers.get("x-robots-tag",""),headers
            assert headers.get("x-frame-options","").upper()=="SAMEORIGIN",headers
            expect(frame.locator('meta[name="uibms-builder-preview"][content="'+kind+'"]')).to_have_count(1,timeout=90000)
            expect(frame.locator(".wp-site-blocks")).to_be_visible(timeout=90000)
            page.wait_for_function("""kind=>{
                const d=document.getElementById('uibms-builder-preview-frame').contentDocument;
                return d?.readyState==='complete'&&d.querySelector('meta[name="uibms-builder-preview"]')?.content===kind;
            }""",arg=kind,timeout=90000)
            return frame.locator("html").evaluate(STYLE)
        page.locator("#uibms-appearance-density").select_option("spacious")
        page.locator("#uibms-appearance-shape").select_option("organic")
        page.locator("#uibms-appearance-theme").select_option("dark")
        page.locator("#uibms-appearance-palette").select_option("ocean")
        page.locator("#uibms-appearance-typography").select_option("editorial")
        expect(page.locator("#uibms-builder-draft-status")).to_contain_text("Unpublished")
        draft_style=preview(draft,"draft")
        assert draft_style["--space"]=="1.5rem" and draft_style["--radius"]=="1rem" and draft_style["colorScheme"]=="dark" and "Georgia" in draft_style["--font-family"],draft_style
        expect(page.locator("#uibms-builder-preview-status")).to_contain_text("not published")
        expect(frame.locator(".wp-block-button__link",has_text="Continue").first).to_be_visible(timeout=90000)
        for device,width in (("tablet",768),("phone",375)):
            page.locator('input[name="uibms-builder-device"][value="'+device+'"]').check()
            page.wait_for_function("""width=>Math.abs(document.getElementById('uibms-builder-preview-frame').getBoundingClientRect().width-width)<1""",arg=width)
            assert frame.locator("html").evaluate("e=>e.ownerDocument.defaultView.innerWidth")==width
            assert frame.locator("html").evaluate("e=>e.scrollWidth<=e.clientWidth+2"),device
        page.locator('input[name="uibms-builder-device"][value="desktop"]').check()
        assert record()==stored and native_records()==native_before
        front.reload(wait_until="networkidle")
        assert root.evaluate(STYLE)==published_before
        assert not front.locator('meta[name="uibms-builder-preview"]').count()
        assert not front.locator('link[id="uibms-reference-builder-css"]').count()
        assert not front.locator('script[id="uibms-reference-builder-js"]').count()
        # A draft record, even from an authorized administrator, is validated
        # and tied to the same live revision. No partial preview or write.
        request_form={"uibms_builder_preview":"draft","uibms_builder_preview_nonce":draft_nonce,
                      "uibms_reference_appearance[_form]":"1","uibms_reference_appearance[_revision]":revision,
                      "uibms_reference_appearance[density]":"spacious"}
        assert public.request.post(preview_url,form=request_form).status==403
        assert editor.request.get(preview_url).status==403
        assert editor.request.post(preview_url,form={**request_form,"uibms_builder_preview_nonce":"invalid"}).status==403
        assert editor.request.post(preview_url,form={**request_form,"uibms_reference_appearance[_revision]":"stale"}).status==409
        assert editor.request.post(preview_url,form={**request_form,"uibms_reference_appearance[density]":"invalid"}).status==409
        assert record()==stored and native_records()==native_before
        assert preview(page.locator("#uibms-builder-preview-published"),"published")==published_before
        expect(page.locator("#uibms-appearance-density")).to_have_value("spacious")
        page.get_by_role("button",name="Discard draft",exact=True).click()
        expect(page.locator("#uibms-appearance-density")).to_have_value("compact")
        expect(page.locator("#uibms-builder-draft-status")).to_contain_text("No unpublished")
        assert record()==stored and native_records()==native_before
        # The same draft is now explicitly published through native options.php.
        for key,value in {"density":"spacious","shape":"organic","theme":"dark","palette":"ocean","typography":"editorial"}.items():
            page.locator("#uibms-appearance-"+key).select_option(value)
        draft_style=preview(page.locator("#uibms-builder-preview-draft"),"draft")
        page.locator("#submit").click()
        page.wait_for_url("**/themes.php?page=uibms-reference-appearance**")
        front.reload(wait_until="networkidle")
        assert root.evaluate(STYLE)==draft_style
        assert native_records()==native_before
        assert record()["density"]=="spacious"
        expect(page.locator("#uibms-appearance-shape")).to_have_value("organic")
        page.screenshot(path="wordpress-reference-builder-desktop.png",full_page=True)
        page.set_viewport_size({"width":390,"height":844})
        page.locator('input[name="uibms-builder-device"][value="phone"]').check()
        assert page.evaluate("()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+2"),page.evaluate("""()=>{
            const root=document.documentElement;
            return {message:'builder overflow',width:root.clientWidth,scroll:root.scrollWidth,
                elements:[...document.querySelectorAll('#uibms-theme-builder *')].filter(e=>{
                    if(e.closest('.uibms-builder-viewport'))return false;
                    const r=e.getBoundingClientRect();return r.width>0&&r.right>root.clientWidth+2;
                }).slice(0,20).map(e=>({tag:e.tagName,id:e.id,width:e.getBoundingClientRect().width,right:e.getBoundingClientRect().right}))};
        }""")
        page.screenshot(path="wordpress-reference-builder-phone.png",full_page=True)
        page.set_viewport_size({"width":1280,"height":900})
        page.locator("button[name='uibms_reference_appearance[reset]']").click()
        page.wait_for_url("**/themes.php?page=uibms-reference-appearance**")
        assert record()=={"_version":1} and native_records()==native_before
        print("WP-04 real draft and published homepage, viewport selection, validation, no writes, discard, native publish/reopen/reset and scoped assets passed.",flush=True)
        # WP-05: real native named-preset management and keyboard-native
        # order controls, draft application and the real native editor.
        def open_preset(axis,ident):
            for selector in ("#uibms-presets-"+axis,"#uibms-preset-details-"+axis+"-"+ident):
                details=page.locator(selector)
                if details.get_attribute("open") is None:
                    details.locator(":scope > summary").press("Enter")
                expect(details).to_have_attribute("open","")
        def preset_command(action,axis,ident):
            open_preset(axis,ident)
            button=page.locator('button[name="uibms_reference_appearance[_preset_action]"][value="'+action+':'+axis+':'+ident+'"]')
            button.press("Enter")
            page.wait_for_url("**/themes.php?page=uibms-reference-appearance**")
        def create(axis,name,values):
            prefix="#uibms-preset-"+axis+"-new"
            open_preset(axis,"new")
            page.locator(prefix+"-name").fill(name)
            for key,value in values.items():
                field=page.locator(prefix+"-"+key)
                if field.evaluate("e=>e.tagName")=="SELECT":
                    field.select_option(value)
                else:
                    field.fill(value)
            preset_command("create",axis,"new")
            library=record()["_presets"][axis]
            return next(k for k,v in library.items() if v["name"]==name)
        baseline_native=native_records()
        selections={}
        for axis,name,values in (
            ("density","Roomy studio",{"space":"1.2rem"}),
            ("shape","Square studio",{"radius":"0"}),
            ("border","Studio borders",{"intensity":"65","subtle":"20"}),
            ("shadow","Studio shadows",{"scale":"0.75"}),
            ("palette","Studio blue",{"base":"ocean","uibms-light-accent":"#245f9e","uibms-light-on-accent":"#ffffff","uibms-dark-accent":"#245f9e","uibms-dark-on-accent":"#ffffff"})
        ):
            selections[axis]=create(axis,name,values)
            assert axis not in record(),"creation must not publish assignment"
        assert record()["_version"]==2
        second=create("density","Second density",{"space":"20px"})
        preset_command("up","density",second)
        expect(page.locator("#uibms-appearance-density option[value^='custom-']").first).to_have_attribute("value",second)
        assert record()["_presets"]["shape"][selections["shape"]]["values"]["radius"]=="0px"
        for axis,ident in selections.items():
            page.locator("#uibms-appearance-"+axis).select_option(ident)
        before=record()
        draft=page.locator("#uibms-builder-preview-draft")
        frame=page.frame_locator("#uibms-builder-preview-frame")
        s=preview(draft,"draft")
        assert s["--space"]=="1.2rem" and s["--radius"]=="0px" and s["--border-intensity"]=="65%",s
        extra="""e=>{const c=getComputedStyle(e);const d=e.ownerDocument;
            const sample=d.createElement('span');sample.style.color='var(--color-accent)';e.append(sample);
            const accent=getComputedStyle(sample).color;sample.remove();
            return {shadow:c.getPropertyValue('--_uibms-shadow-scale').trim(),accent};}"""
        actual=frame.locator("html").evaluate(extra)
        assert actual=={"shadow":"0.75","accent":"rgb(36, 95, 158)"},actual
        assert record()==before and native_records()==baseline_native
        front.reload(wait_until="networkidle")
        assert root.evaluate(STYLE)["--space"]=="0.75rem"
        page.locator("#submit").click()
        page.wait_for_url("**/themes.php?page=uibms-reference-appearance**")
        front.reload(wait_until="networkidle")
        assert root.evaluate(STYLE)==s and root.evaluate(extra)==actual
        for axis,ident in selections.items():
            expect(page.locator("#uibms-appearance-"+axis)).to_have_value(ident)
        assert native_records()==baseline_native
        page.goto(base+"/wp-admin/post.php?post="+post+"&action=edit",wait_until="domcontentloaded")
        canvas=page.frame_locator('iframe[name="editor-canvas"]')
        owner=canvas.locator(".editor-styles-wrapper")
        expect(owner).to_be_visible(timeout=90000)
        expect(canvas.locator(".wp-block-button__link",has_text="Continue").first).to_be_visible(timeout=90000)
        assert owner.evaluate(STYLE)==s,(owner.evaluate(STYLE),s)
        assert owner.evaluate(extra)==actual
        swatch=owner.evaluate("e=>getComputedStyle(e).getPropertyValue('--wp--preset--color--uibms-light-accent').trim().toLowerCase()")
        assert swatch=="#245f9e",swatch
        # The saved input is not the geometry: measure real native controls,
        # then a nested built-in context, including unchanged hit targets.
        relationship="""e=>{
            const d=e.ownerDocument;
            const group=d.createElement('div'),action=d.createElement('button');
            action.textContent='Preset geometry proof';
            group.append(action);
            e.append(group);
            const read=()=>{const c=getComputedStyle(action),r=action.getBoundingClientRect();
                return {radius:parseFloat(c.borderTopLeftRadius),border:parseFloat(c.borderLeftWidth),
                    rail:parseFloat(c.paddingInlineStart),height:r.height,width:r.width,
                    density:c.getPropertyValue('--space').trim(),
                    shadow:c.getPropertyValue('--_uibms-shadow-scale').trim()};};
            try {
                const inherited=read();
                group.dataset.shape='rounded';
                group.dataset.density='compact';
                const local=read();
                return {inherited,local};
            } finally {group.remove();}
        }"""
        for region in (front.locator("body"),owner):
            measured=region.evaluate(relationship)
            inherited=measured["inherited"]
            local=measured["local"]
            assert inherited["radius"]==0 and inherited["density"]=="1.2rem" and inherited["shadow"]=="0.75",measured
            assert local["radius"]>0 and local["density"]=="0.75rem" and local["shadow"]=="0.75",measured
            for geometry in (inherited,local):
                assert geometry["height"]>=44 and geometry["width"]>=44 and geometry["rail"]+geometry["border"]+1>=geometry["radius"],geometry
        # WordPress's native saved semantic swatch remains authoritative
        # over a selected user-defined theme-origin palette.
        page.wait_for_function("()=>!!wp?.apiFetch",timeout=90000)
        gs=global_styles_id(page)
        original=read_styles(page,gs)
        active=record()
        baseline_slots=colors["profiles"]["ocean"]["presets"]
        slots=[dict(item) for item in baseline_slots]
        for item in slots:
            if item["slug"] in ("uibms-light-accent","uibms-dark-accent"):
                item["color"]="#225577"
            elif item["slug"] in ("uibms-light-on-accent","uibms-dark-on-accent"):
                item["color"]="#ffffff"
        settings_override={**original.get("settings",{}),"color":{
            **original.get("settings",{}).get("color",{}),"palette":{
                **original.get("settings",{}).get("color",{}).get("palette",{}),"theme":slots}}}
        try:
            save_styles(page,gs,original.get("styles",{}),settings_override)
            front.reload(wait_until="networkidle")
            assert root.evaluate(extra)["accent"]=="rgb(34, 85, 119)"
            assert record()==active
            page.reload(wait_until="domcontentloaded")
            canvas=page.frame_locator('iframe[name="editor-canvas"]')
            owner=canvas.locator(".editor-styles-wrapper")
            expect(canvas.locator(".wp-block-button__link",has_text="Continue").first).to_be_visible(timeout=90000)
            assert owner.evaluate(extra)["accent"]=="rgb(34, 85, 119)"
        finally:
            page.wait_for_function("()=>!!wp?.apiFetch",timeout=90000)
            save_styles(page,gs,original.get("styles",{}),original.get("settings",{}))
        front.reload(wait_until="networkidle")
        assert root.evaluate(extra)==actual and record()==active
        # The explicit native REST round trip may normalize its own JSON.
        # Subsequent theme-only commands must preserve these actual bytes.
        baseline_native=native_records()
        print("WP-05 custom native control geometry, nested profiles and native semantic swatch precedence passed.",flush=True)
        page.goto(settings)
        page.locator("#uibms-appearance-theme").select_option("dark")
        prefix="#uibms-preset-density-"+selections["density"]
        open_preset("density",selections["density"])
        page.locator(prefix+"-name").fill("Renamed studio")
        page.locator(prefix+"-space").fill("1.4rem")
        preset_command("edit","density",selections["density"])
        assert record()["density"]==selections["density"] and "theme" not in record()
        assert record()["_presets"]["density"][selections["density"]]["name"]=="Renamed studio"
        front.reload(wait_until="networkidle")
        assert root.evaluate(STYLE)["--space"]=="1.4rem"
        nonce=page.locator('input[name="_wpnonce"]').input_value()
        rev=page.locator('input[name="uibms_reference_appearance[_revision]"]').input_value()
        live=record()
        forged={"option_page":"uibms_reference_appearance","action":"update","_wpnonce":nonce,
                "uibms_reference_appearance[_form]":"1","uibms_reference_appearance[_revision]":rev,
                "uibms_reference_appearance[_preset_action]":"create:shape:new",
                "uibms_reference_appearance[_preset_fields][shape][new][name]":"Unsafe",
                "uibms_reference_appearance[_preset_fields][shape][new][values][radius]":"0px;}body{display:none"}
        assert editor.request.post(base+"/wp-admin/options.php",form=forged).status<400
        assert record()==live
        page.goto(settings)
        preset_command("delete","density",selections["density"])
        assert "density" not in record() and record()["shape"]==selections["shape"]
        page.locator("button[name='uibms_reference_appearance[reset]']").click()
        page.wait_for_url("**/themes.php?page=uibms-reference-appearance**")
        assert set(record())=={"_version","_presets"} and record()["_version"]==2
        assert native_records()==baseline_native
        for axis,ident in [("density",second)]+[(k,v) for k,v in selections.items() if k!="density"]:
            preset_command("delete",axis,ident)
        assert record()=={"_version":1}
        front.reload(wait_until="networkidle")
        assert root.evaluate(STYLE)==published_before
        assert native_records()==baseline_native
        print("WP-05 actual named presets, native picker, editor/public draft parity, order, stable edit, invalid rejection, assignment and library-preserving reset passed.",flush=True)
    finally:
        browser.close()
