"""Integration smoke test against an isolated, installed WordPress instance.

CI installs and activates the generated reference theme before running this.
The browser checks the real cascade (including WordPress global/block styles),
not a synthetic simulation of the WordPress editor. No production site used.
"""
import os
from playwright.sync_api import sync_playwright

base = os.environ["WP_BASE"]
post = os.environ["WP_TEST_PAGE"]
user = os.environ["WP_TEST_USER"]
password = os.environ["WP_TEST_PASSWORD"]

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
    page = browser.new_page(viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    page.set_default_timeout(45000)
    try:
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
        page.screenshot(path="wordpress-reference-frontend.png", full_page=True)

        page.goto(base + "/wp-login.php", wait_until="domcontentloaded")
        page.locator("#user_login").fill(user)
        page.locator("#user_pass").fill(password)
        page.locator("#wp-submit").click()
        page.wait_for_url("**/wp-admin/**")
        page.goto(base + "/wp-admin/post.php?post=" + post + "&action=edit", wait_until="domcontentloaded")
        # The core-block-only 6.9 post editor should use an iframe; do not
        # silently substitute the outer admin DOM for the actual editor.
        canvas = page.frame_locator('iframe[name="editor-canvas"]')
        editable = canvas.locator(".wp-block-button__link", has_text="Continue").first
        editable.wait_for(timeout=90000)
        assert editable.evaluate("e => !!getComputedStyle(e).getPropertyValue('--color-accent').trim()")
        # The admin shell must not inherit the core tokens.
        assert not page.locator("body").evaluate("e => !!getComputedStyle(e).getPropertyValue('--color-accent').trim()")
        editable.evaluate(ADD_NATIVE)
        editor_native = canvas.locator("#uibms-reference-native")
        assert_parity(editable, editor_native, "Gutenberg editor default")
        page.screenshot(path="wordpress-reference-editor.png")
        print("Installed WordPress theme: frontend, user overrides, button states, editor parity and admin isolation passed.")
    except Exception:
        page.screenshot(path="wordpress-reference-failure.png", full_page=True)
        raise
    finally:
        browser.close()
