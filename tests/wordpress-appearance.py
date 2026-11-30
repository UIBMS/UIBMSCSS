"""Exercise the administrator form, saved selections and real public/editor CSS."""
import os
from playwright.sync_api import sync_playwright, expect
base=os.environ["WP_BASE"]
post=os.environ["WP_TEST_PAGE"]
settings=base+"/wp-admin/themes.php?page=uibms-reference-appearance"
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
        assert page.locator("select[id^=uibms-appearance-]").count()==8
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
        print("Appearance settings: eight persisted profile choices, matching canvas/public defaults, local override, reset and admin isolation passed.")
    finally:
        browser.close()
