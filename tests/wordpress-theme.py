"""Integration smoke test against an isolated, installed WordPress instance.

CI installs and activates the generated reference theme before running this.
The browser checks the real cascade (including WordPress global/block styles),
not a synthetic simulation of the WordPress editor. No production site used.
"""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

base = os.environ["WP_BASE"]
post = os.environ["WP_TEST_PAGE"]
user = os.environ["WP_TEST_USER"]
password = os.environ["WP_TEST_PASSWORD"]
fixture_script = (Path(__file__).parent / "wordpress-blocks.js").read_text().strip().removesuffix(";")

STYLE = """e => {
    const s = getComputedStyle(e);
    const props = ['backgroundColor','color','borderRadius','borderTopWidth',
                   'paddingInlineStart','paddingInlineEnd','paddingBlockStart',
                   'paddingBlockEnd','fontWeight'];
    return Object.fromEntries(props.map(k => [k,s[k]]));
}"""
ADD_NATIVE = """e => {
    const native = document.createElement('button');
    native.type = 'button';
    native.id = 'uibms-reference-native';
    native.textContent = 'Continue';
    e.parentElement.append(native);
}"""

def assert_parity(actual, native, context):
    a, n = actual.evaluate(STYLE), native.evaluate(STYLE)
    assert a == n, (context, a, n)


# Compare rails within each viewport, not absolute screen x-coordinates:
# Gutenberg's editing chrome changes the available canvas width.
RAIL = """e => { const r = e.getBoundingClientRect(); return {x:r.x,width:r.width}; }"""
PAGE_STYLE = """e => {
    const s = getComputedStyle(e);
    const props = ['display','backgroundColor','color','borderRadius','borderTopWidth',
                   'paddingInlineStart','paddingInlineEnd','paddingBlockStart',
                   'paddingBlockEnd','minBlockSize','minInlineSize','fontWeight','textDecorationLine'];
    return Object.fromEntries(props.map(k => [k,s[k]]));
}"""
def assert_rail(reference, element, label):
    a, b = [x.evaluate(RAIL) for x in (reference, element)]
    assert abs(a["x"] - b["x"]) <= 2 and abs(a["width"] - b["width"]) <= 2, (label, a, b)

def assert_custom_heading(heading):
    assert heading.evaluate("e => getComputedStyle(e).textAlign") == "center"
    assert heading.evaluate("e => getComputedStyle(e).fontSize") == "22px"

def assert_target(element):
    assert element.evaluate("e => e.getBoundingClientRect().width >= 44 && e.getBoundingClientRect().height >= 44")


# Real layout measurements. Numeric checks intentionally allow subpixel
# rounding but do not ignore horizontal overflow or missing focus indicators.
SEARCH_STYLE = """e => {
    const s = getComputedStyle(e);
    return Object.fromEntries(['borderRadius','borderTopWidth','paddingInlineStart',
        'paddingInlineEnd','paddingBlockStart','minBlockSize','backgroundColor',
        'color','fontSize','fontWeight'].map(k => [k,s[k]]));
}"""
def search_check(scope, label):
    field = scope.locator(".wp-block-search__button-outside .wp-block-search__input").first
    action = scope.locator(".wp-block-search__button-outside .wp-block-search__button").first
    assert_target(field)
    assert_target(action)
    for control in (field, action):
        assert control.evaluate("""e => {
            const c=getComputedStyle(e);
            const radius=parseFloat(c.borderTopLeftRadius);
            return parseFloat(c.paddingInlineStart)+parseFloat(c.borderLeftWidth)+1 >= radius;
        }"""), (label, control.evaluate(SEARCH_STYLE))
    return field.evaluate(SEARCH_STYLE), action.evaluate(SEARCH_STYLE)

def responsive_check(page, base):
    page.set_viewport_size({"width":320,"height":800})
    page.goto(base + "/", wait_until="networkidle")
    for direction, density, shape, font in (("ltr","compact","soft",16),("rtl","spacious","organic",20)):
        page.evaluate("""([dir,density,shape,font]) => {
            const e=document.documentElement;
            e.dir=dir;e.dataset.density=density;e.dataset.shape=shape;
            e.style.fontSize=font+'px';
        }""", [direction,density,shape,font])
        search_check(page, direction)
        assert page.evaluate("""() => document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2"""), (
            "Responsive page overflow", direction, page.evaluate("() => ({width:document.documentElement.clientWidth,scroll:document.documentElement.scrollWidth})"))
        row=page.locator(".wp-block-search__button-outside .wp-block-search__inside-wrapper").first
        assert row.evaluate("e => e.scrollWidth <= e.clientWidth+2"), ("search overflow", direction)
        page.locator(".wp-block-search__button-outside .wp-block-search__input").first.focus()
        assert page.locator(".wp-block-search__button-outside .wp-block-search__input").first.evaluate(
            "e => getComputedStyle(e).outlineStyle !== 'none'")
        inside=page.locator(".wp-block-search__button-inside .wp-block-search__inside-wrapper")
        inside_action=inside.locator(".wp-block-search__button")
        assert_target(inside_action)
        assert inside_action.evaluate("""e=>{
            const range=document.createRange();range.selectNodeContents(e);
            return Array.from(range.getClientRects()).filter(r=>r.width>0&&r.height>0).length === 1;
        }"""), ("inside search label wraps", direction, inside_action.evaluate(SEARCH_STYLE))
        assert inside.evaluate("e=>e.scrollWidth<=e.clientWidth+2"), ("inside search overflow",direction)
        inside.locator("input").focus()
        assert inside.evaluate("e => getComputedStyle(e).outlineStyle !== 'none'")
        page.screenshot(path="wordpress-reference-mobile-"+direction+".png", full_page=True)
    page.set_viewport_size({"width":1280,"height":900})
    page.goto(base + "/", wait_until="networkidle")

def contrast(element):
    return element.evaluate("""e => {
        const ctx=document.createElement('canvas').getContext('2d',{willReadFrequently:true});
        ctx.canvas.width=1;ctx.canvas.height=1;
        const luminance = value => {
            ctx.clearRect(0,0,1,1);ctx.fillStyle=value;ctx.fillRect(0,0,1,1);
            const p=Array.from(ctx.getImageData(0,0,1,1).data).slice(0,3).map(v=>v/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4);
            return .2126*p[0]+.7152*p[1]+.0722*p[2];
        };
        const c=getComputedStyle(e);
        const a=luminance(c.color),b=luminance(c.backgroundColor);
        return (Math.max(a,b)+.05)/(Math.min(a,b)+.05);
    }""")

with sync_playwright() as p:
    browser = p.chromium.launch()
    context = browser.new_context(viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    page = context.new_page()
    page.set_default_timeout(45000)
    try:
        page.goto(base + "/wp-login.php", wait_until="domcontentloaded")
        page.locator("#user_login").fill(user)
        page.locator("#user_pass").fill(password)
        page.locator("#wp-submit").click()
        page.wait_for_url("**/wp-admin/**")
        page.goto(base + "/wp-admin/post.php?post=" + post + "&action=edit", wait_until="domcontentloaded")
        page.wait_for_function("""() => !!window.wp?.blocks?.getBlockType('core/accordion-heading') &&
            !!window.wp?.blocks?.getBlockType('core/query-pagination') &&
            !!window.wp?.apiFetch && !!window.wp?.data?.select('core/editor')?.getCurrentPostId?.()""", timeout=90000)
        # Disable the welcome overlay in the disposable test account. This is
        # an editor preference, not a change to the reference theme.
        page.evaluate("""() => wp.data.dispatch('core/preferences').set('core/edit-post', 'welcomeGuide', false)""")
        generated = page.evaluate(fixture_script, int(post))
        assert generated["count"] >= 25, generated
        print("Gutenberg serialized and parsed", generated["count"], "native block instances without invalid markup.")
        editor_page = page
        frontend_context = browser.new_context(viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
        page = frontend_context.new_page()
        page.set_default_timeout(45000)
        page.goto(base + "/", wait_until="networkidle")
        assert page.title()
        assert page.locator("main").count() == 1
        assert page.locator("link[href*='uibms.min.css']").count() >= 1
        assert page.locator("link[href*='uibms.wordpress.min.css']").count() >= 1
        actual = page.locator(".wp-block-button__link", has_text="Continue").first
        actual.wait_for()
        assert actual.evaluate("e => !!getComputedStyle(e).getPropertyValue('--color-accent').trim()"), (
            "Frontend UIBMS tokens missing",
            page.locator("link[rel=stylesheet]").evaluate_all("links => links.map(l => ({href:l.href,loaded:!!l.sheet}))")
        )
        actual.evaluate(ADD_NATIVE)
        native = page.locator("#uibms-reference-native")
        assert_parity(actual, native, "WordPress frontend default")
        native.evaluate("e => e.remove()")
        # Check actual WordPress inline color and radius override the defaults.
        custom = page.locator(".wp-block-button__link", has_text="Custom appearance")
        assert custom.evaluate("e => getComputedStyle(e).borderRadius") == "3px"
        assert custom.evaluate("e => getComputedStyle(e).backgroundColor") == "rgb(34, 85, 170)"
        assert contrast(actual) >= 4.5, ("Default button text contrast", contrast(actual))
        resting = actual.evaluate("e => getComputedStyle(e).backgroundColor")
        actual.hover()
        hover = actual.evaluate("e => getComputedStyle(e).backgroundColor")
        assert hover != resting, ("WordPress hover", resting, hover)
        page.mouse.down()
        active = actual.evaluate("e => getComputedStyle(e).backgroundColor")
        page.mouse.up()
        assert active != hover, ("WordPress press", hover, active)
        page.mouse.move(0, 0)
        page.locator(".wp-block-details summary").click()
        assert page.locator(".wp-block-details").evaluate("e => e.open")
        # Real server-rendered blocks, not synthetic DOM: search, posts,
        # WordPress-generated pagination, a file block and the 6.9 accordion.
        search = page.locator("form.wp-block-search").first
        assert search.locator("input[type=search][name=s]").count() == 1
        assert search.locator("button[type=submit]").count() == 1
        search_input = search.locator("input[type=search]")
        assert search_input.evaluate("e => !!document.querySelector('label[for='+CSS.escape(e.id)+']')")
        frontend_search = search_check(page, "Frontend search")
        download = page.locator(".wp-block-file__button[download]")
        assert download.count() == 1
        assert download.evaluate("e => !!getComputedStyle(e).getPropertyValue('--_uibms-button-fill').trim()")
        assert page.locator(".wp-block-columns > .wp-block-column").count() == 2
        social = page.locator(".wp-block-social-links a[href]").first
        assert_target(social)
        prose = page.get_by_text("Semantic content and native Gutenberg components.", exact=True)
        for selector in ("main > .wp-block-post-title", ".wp-block-heading", ".wp-block-social-links"):
            assert_rail(prose, page.locator(selector).first, "Frontend " + selector)
        assert_custom_heading(page.get_by_role("heading", name="Custom centered heading"))
        pagination = page.locator(".wp-block-query-pagination").first
        current = pagination.locator(".page-numbers[aria-current=page]")
        assert current.inner_text().strip() == "1"
        assert current.evaluate("e => getComputedStyle(e).display") == "grid"
        assert current.evaluate("e => e.getBoundingClientRect().height >= 44")
        assert page.locator(".wp-block-post-template").evaluate("e => getComputedStyle(e).listStyleType") == "none"
        numbered_link = pagination.locator("a.page-numbers").first
        front_current = current.evaluate(PAGE_STYLE)
        front_number = numbered_link.evaluate(PAGE_STYLE)
        assert front_number["textDecorationLine"] == "none", front_number
        assert_target(numbered_link)
        next_link = pagination.locator("a.wp-block-query-pagination-next")
        assert next_link.count() == 1
        page2 = page.context.new_page()
        page2.goto(next_link.evaluate("e => e.href"), wait_until="networkidle")
        assert page2.locator(".wp-block-query-pagination .page-numbers[aria-current=page]").inner_text().strip() == "2"
        page2.close()
        accordion = page.locator(".wp-block-accordion-heading__toggle")
        panel = page.locator(".wp-block-accordion-panel")
        assert accordion.count() == 1 and panel.count() == 1
        assert accordion.get_attribute("aria-controls") == panel.get_attribute("id")
        assert accordion.get_attribute("aria-expanded") == "false"
        accordion.click()
        expect(accordion).to_have_attribute("aria-expanded", "true", timeout=10000)
        expect(panel).to_be_visible(timeout=10000)
        accordion.click()
        expect(accordion).to_have_attribute("aria-expanded", "false", timeout=10000)
        page.mouse.move(0, 0)
        # Reclose the details block so the visual samples represent the same
        # default content state (and avoid an artificial focus outline).
        page.locator(".wp-block-details summary").click()
        page.locator(".wp-block-details summary").evaluate("e => e.blur()")
        page.mouse.move(0, 0)
        page.screenshot(path="wordpress-reference-frontend.png", full_page=True)
        responsive_check(page, base)
        frontend_context.close()
        page = editor_page

        page.goto(base + "/wp-admin/post.php?post=" + post + "&action=edit", wait_until="domcontentloaded")
        # The core-block-only 6.9 post editor should use an iframe; do not
        # silently substitute the outer admin DOM for the actual editor.
        canvas = page.frame_locator('iframe[name="editor-canvas"]')
        editable = canvas.locator(".wp-block-button__link", has_text="Continue").first
        editable.wait_for(timeout=90000)
        page.wait_for_function("""() => {
            const list = window.wp?.data?.select('core/block-editor')?.getBlocks();
            return list && list.length >= 11;
        }""", timeout=90000)
        invalid = page.evaluate("""() => {
            const flatten = list => list.flatMap(b => [b, ...flatten(b.innerBlocks || [])]);
            return flatten(wp.data.select('core/block-editor').getBlocks()).filter(b => b.isValid === false).map(b => b.name);
        }""")
        assert not invalid, ("Gutenberg invalid saved content", invalid)
        page.evaluate("""() => wp.data.dispatch('core/preferences').set('core/edit-post', 'welcomeGuide', false)""")
        assert editable.evaluate("e => !!getComputedStyle(e).getPropertyValue('--color-accent').trim()")
        # The admin shell must not inherit the core tokens.
        assert not page.locator("body").evaluate("e => !!getComputedStyle(e).getPropertyValue('--color-accent').trim()")
        editable.evaluate(ADD_NATIVE)
        editor_native = canvas.locator("#uibms-reference-native")
        assert_parity(editable, editor_native, "Gutenberg editor default")
        editor_native.evaluate("e => e.remove()")
        assert canvas.locator(".wp-block-search").count() >= 1
        assert canvas.locator(".wp-block-columns").count() >= 1
        assert canvas.get_by_text("Block contains unexpected or invalid content.", exact=False).count() == 0
        editor_prose = canvas.get_by_text("Semantic content and native Gutenberg components.", exact=True)
        for selector in (".wp-block-heading", ".wp-block-social-links"):
            assert_rail(editor_prose, canvas.locator(selector).first, "Editor " + selector)
        assert_custom_heading(canvas.get_by_text("Custom centered heading", exact=True))
        editor_search = search_check(canvas, "Editor search")
        assert editor_search == frontend_search, ("Search visual parity", editor_search, frontend_search)
        editor_social = canvas.locator(".wp-block-social-links button.wp-block-social-link-anchor").first
        assert_target(editor_social)
        numbers = canvas.locator(".wp-block-query-pagination-numbers")
        preview_current = numbers.locator(".page-numbers.current")
        preview_number = numbers.locator("a.page-numbers").first
        assert_target(preview_current)
        assert_target(preview_number)
        assert preview_number.evaluate(PAGE_STYLE) == front_number, ("Pagination number parity", preview_number.evaluate(PAGE_STYLE), front_number)
        assert preview_current.evaluate(PAGE_STYLE) == front_current, ("Current page parity", preview_current.evaluate(PAGE_STYLE), front_current)
        assert preview_number.evaluate("e => getComputedStyle(e).marginInlineEnd") == "0px"
        print("Frontend/editor content rails, author heading overrides, social targets and pagination preview parity passed.")

        page.screenshot(path="wordpress-reference-editor.png")
        print("Responsive search geometry, 320px reflow, RTL, enlarged type, keyboard focus and default button contrast passed.")
        print("Installed WordPress theme: native actions, user overrides, search, download, columns, social links, query pagination, interactive accordion, editor parity and admin isolation passed.")
    except Exception:
        page.screenshot(path="wordpress-reference-failure.png", full_page=True)
        raise
    finally:
        browser.close()
