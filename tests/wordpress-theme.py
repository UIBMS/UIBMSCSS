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
        download = page.locator(".wp-block-file__button[download]")
        assert download.count() == 1
        assert download.evaluate("e => !!getComputedStyle(e).getPropertyValue('--_uibms-button-fill').trim()")
        assert page.locator(".wp-block-columns > .wp-block-column").count() == 2
        social = page.locator(".wp-block-social-links a[href]").first
        assert social.evaluate("e => e.getBoundingClientRect().width >= 44 && e.getBoundingClientRect().height >= 44")
        pagination = page.locator(".wp-block-query-pagination").first
        current = pagination.locator(".page-numbers[aria-current=page]")
        assert current.inner_text().strip() == "1"
        assert current.evaluate("e => getComputedStyle(e).display") == "grid"
        assert current.evaluate("e => e.getBoundingClientRect().height >= 44")
        assert page.locator(".wp-block-post-template").evaluate("e => getComputedStyle(e).listStyleType") == "none"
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
        page.screenshot(path="wordpress-reference-frontend.png", full_page=True)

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
        page.screenshot(path="wordpress-reference-editor.png")
        print("Installed WordPress theme: native actions, user overrides, search, download, columns, social links, query pagination, interactive accordion, editor parity and admin isolation passed.")
    except Exception:
        page.screenshot(path="wordpress-reference-failure.png", full_page=True)
        raise
    finally:
        context.close()
        browser.close()
