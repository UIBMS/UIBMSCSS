"""Exercise the administrator form, saved selections and real public/editor CSS."""
import os
import json
import pathlib
import subprocess
from playwright.sync_api import sync_playwright, expect

colors=json.loads((pathlib.Path(__file__).parent.parent/'extensions/wordpress/generated/uibms-reference/colors.json').read_text())
base=os.environ["WP_BASE"]
post=os.environ["WP_TEST_PAGE"]
settings=base+"/wp-admin/themes.php?page=uibms-reference-appearance"
subprocess.run(["php",str(pathlib.Path(__file__).with_name("wordpress-configuration.php"))],check=True)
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
    finally:
        browser.close()
