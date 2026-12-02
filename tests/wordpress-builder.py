"""WP-A01 actual AJAX workspace, shared splitter, draft/save and native ownership."""
import base64
import json
import os
import pathlib
import subprocess
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, expect
from wordpress_native import login_native

BASE = os.environ["WP_BASE"]
ENGINE = os.environ.get("WP_TEST_BROWSER", "chromium")
SETTINGS = BASE + "/wp-admin/themes.php?page=uibms-reference-appearance"
CLI = pathlib.Path(os.environ["RUNNER_TEMP"]) / "wp-cli.phar"
PREFIX = "uibms_reference_appearance"
ROOT = pathlib.Path(__file__).resolve().parents[1]
COLORS = json.loads((ROOT / "extensions/wordpress/generated/uibms-reference/colors.json").read_text())


def wp(*args):
    return subprocess.check_output(["php", str(CLI), "--path=" + os.environ["WP_ROOT"], *map(str, args)], text=True).strip()


def raw():
    return json.loads(wp("eval", "echo wp_json_encode(array('appearance'=>get_option('uibms_reference_appearance',null),'history'=>get_option('uibms_reference_appearance_history',null)));"))


def native():
    return wp("post", "list", "--post_type=wp_global_styles,wp_template,wp_template_part,wp_navigation,wp_block,page,post",
              "--post_status=publish", "--fields=ID,post_content", "--orderby=ID", "--order=ASC", "--format=json")


before = raw()
native_before = native()
with sync_playwright() as p:
    browser = getattr(p, ENGINE).launch()
    context = browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce")
    page = context.new_page()
    front = browser.new_page(viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    limited = None
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    try:
        login_native(page, BASE)
        page.goto(SETTINGS, wait_until="domcontentloaded")
        root = page.locator("#uibms-theme-builder.uibms-builder-app")
        expect(root).to_be_visible(timeout=90000)
        expect(page.locator("#uibms-builder-appearance")).to_be_visible(timeout=90000)
        expect(page.locator(".uibms-builder-split")).to_have_attribute("data-uibms-split-ready", "", timeout=90000)
        page.evaluate("()=>window.__uibmsBuilderDocument=1")
        frame = page.frame_locator("#uibms-builder-preview-frame")
        expect(page.locator("#uibms-builder-preview-frame")).to_have_attribute("sandbox", "allow-same-origin")
        assert page.locator("#uibms-builder-typography,#uibms-builder-layout,#uibms-builder-header,#uibms-builder-transfers").count() == 0
        assert page.locator('select[id^="uibms-appearance-"]').count() == 7
        assert page.locator('form#uibms-builder-form').count() == 1
        assert not page.locator("body").evaluate("e=>!!getComputedStyle(e).getPropertyValue('--color-accent').trim()")
        assert raw() == before and native() == native_before
        # The displayed swatches are the compiled palette, not a mockup.
        palette = page.locator('.uibms-builder-choice:has(input[name="uibms-choice-palette"][value="ocean"])')
        swatches = palette.locator('.uibms-builder-sample i').evaluate_all("es=>es.map(e=>e.style.backgroundColor)")
        expected = [entry["color"] for entry in COLORS["profiles"]["ocean"]["presets"] if entry["slug"] in
                    {"uibms-light-background","uibms-light-surface","uibms-light-text","uibms-light-accent","uibms-light-border-strong"}]
        assert swatches == page.evaluate("colors=>colors.map(c=>{const e=document.createElement('i');e.style.backgroundColor=c;return e.style.backgroundColor})", expected)
        assert len(swatches) >= 4
        shape = page.locator('.uibms-builder-sample[data-axis="shape"][data-value="soft"]')
        assert shape.evaluate("e=>e.style.getPropertyValue('--uibms-sample-radius')") == "0.25rem"

        def same_document():
            assert page.evaluate("()=>window.__uibmsBuilderDocument===1"), "Unexpected full administration navigation"

        def selected(panel):
            expect(page.locator("#uibms-builder-" + panel)).to_be_visible(timeout=90000)
            expect(page.locator('nav a[data-panel="' + panel + '"]')).to_have_attribute("aria-current", "page")
            assert page.locator("[data-builder-panel]:visible").count() == 1
            same_document()

        def nav(panel, network=False):
            toggle = page.locator(".uibms-builder-nav-toggle")
            if toggle.is_visible() and toggle.get_attribute("aria-expanded") == "false":
                toggle.click()
            link = page.locator('nav a[data-panel="' + panel + '"]')
            if network:
                with page.expect_response(lambda r: "admin-ajax.php" in r.url and r.request.method == "POST"
                                          and "uibms_reference_builder_panel" in (r.request.post_data or ""), timeout=90000) as event:
                    link.click()
                response = event.value
                assert response.ok and response.json()["data"]["panel"] == panel
            else:
                link.click()
            selected(panel)

        def choice(axis, value):
            card = page.locator('.uibms-builder-choice:has(input[name="uibms-choice-' + axis + '"][value="' + value + '"])')
            card.click()
            expect(card.locator("input")).to_be_checked()
            expect(page.locator("#uibms-appearance-" + axis)).to_have_value(value)

        def wait_preview(kind, space=None):
            expect(frame.locator('meta[name="uibms-builder-preview"][content="' + kind + '"]')).to_have_count(1, timeout=90000)
            if space:
                page.wait_for_function("""space=>{
                    const d=document.getElementById('uibms-builder-preview-frame').contentDocument;
                    return d?.readyState==='complete'&&d.querySelector('meta[name="uibms-builder-preview"]')?.content==='draft'&&
                        d.defaultView.getComputedStyle(d.documentElement).getPropertyValue('--space').trim()===space;
                }""", arg=space, timeout=90000)
            expect(frame.locator(".wp-site-blocks")).to_be_visible(timeout=90000)

        def save_click(button, action="uibms_reference_builder_save"):
            with page.expect_response(lambda r: r.request.method == "POST" and action in (r.request.post_data or ""), timeout=90000) as event:
                button.click()
            response = event.value
            endpoint = "admin-post.php" if action == "uibms_reference_apply_configuration" else "admin-ajax.php"
            assert urlsplit(response.url).path.endswith("/wp-admin/" + endpoint), ("Wrong save endpoint", urlsplit(response.url).path)
            assert response.ok, (response.status, response.text()[:1000])
            assert "application/json" in response.headers.get("content-type", ""), ("Save did not return JSON", response.status, response.text()[:1000])
            assert response.json()["success"], (response.status, response.text()[:1000])
            expect(page.locator("#submit")).to_be_enabled(timeout=90000)
            same_document()

        # Actual keyboard and pointer resizing through the shared engine.
        separator = page.get_by_role("separator", name="Resize settings and website preview")
        expect(separator).to_be_visible()
        pane = page.locator("#uibms-builder-settings-pane")
        width = pane.evaluate("e=>e.getBoundingClientRect().width")
        separator.press("ArrowRight")
        page.wait_for_function("w=>document.getElementById('uibms-builder-settings-pane').getBoundingClientRect().width>w+1", arg=width)
        width = pane.evaluate("e=>e.getBoundingClientRect().width")
        grip = separator.bounding_box()
        page.mouse.move(grip["x"] + grip["width"]/2, grip["y"] + grip["height"]/2)
        page.mouse.down()
        page.mouse.move(grip["x"] + grip["width"]/2 - 60, grip["y"] + grip["height"]/2, steps=6)
        page.mouse.up()
        page.wait_for_function("w=>document.getElementById('uibms-builder-settings-pane').getBoundingClientRect().width<w-1", arg=width)
        separator.press("Home")
        expect(separator).to_have_attribute("aria-valuenow", separator.get_attribute("aria-valuemin"))
        separator.press("End")
        expect(separator).to_have_attribute("aria-valuenow", separator.get_attribute("aria-valuemax"))
        separator.press("ArrowLeft")
        page.evaluate("()=>document.documentElement.dir='rtl'")
        width = pane.evaluate("e=>e.getBoundingClientRect().width")
        separator.press("ArrowLeft")
        page.wait_for_function("w=>document.getElementById('uibms-builder-settings-pane').getBoundingClientRect().width>w+1", arg=width)
        page.evaluate("()=>document.documentElement.removeAttribute('dir')")
        separator.press("Home")
        for _ in range(3):
            separator.press("ArrowRight")
        page.screenshot(path="wordpress-reference-builder-modern-" + ENGINE + ".png", full_page=True)

        original_density = page.locator("#uibms-appearance-density").input_value()
        density = "spacious" if original_density != "spacious" else "compact"
        space = "1.5rem" if density == "spacious" else "0.75rem"
        choice("density", density)
        expect(page.locator("#uibms-builder-draft-status")).to_contain_text("Unpublished")
        nav("typography", network=True)
        assert page.locator("#uibms-builder-appearance").is_hidden()
        typography = "editorial" if page.locator("#uibms-appearance-typography").input_value() != "editorial" else "technical"
        choice("typography", typography)
        nav("layout", network=True)
        choice("site-layout", "contained")
        nav("appearance")
        expect(page.locator("#uibms-appearance-density")).to_have_value(density)
        wait_preview("draft", space)
        expect(page.locator("#uibms-builder-preview-status")).to_contain_text("not published", timeout=90000)
        assert raw() == before and native() == native_before
        # Every native category is independently loadable; no accumulating
        # inactive native catalogues or duplicated controls.
        for panel in ("header","footer","templates","post-cards","archives","single-posts","blocks","section-library","page-library","presets","transfers","history","system"):
            nav(panel, network=True)
        nav("appearance")
        assert page.locator('select[id^="uibms-appearance-"]').count() == 9
        assert page.locator('form#uibms-builder-form').count() == 1
        expect(page.locator("#uibms-appearance-density")).to_have_value(density)
        # Back/forward within the workspace is still the same document.
        page.go_back()
        selected("system")
        page.go_forward()
        selected("appearance")
        save_click(page.locator("#submit"))
        selected("appearance")
        published = raw()
        assert published["appearance"]["density"] == density
        assert published["appearance"]["typography"] == typography
        assert published["appearance"]["site-layout"] == "contained"
        assert native() == native_before
        front.goto(BASE + "/", wait_until="networkidle")
        assert front.locator("html").evaluate("e=>getComputedStyle(e).getPropertyValue('--space').trim()") == space
        assert not front.locator('link[id="uibms-reference-builder-split-css"],script[id="uibms-reference-builder-js"]').count()
        choice("density", original_density)
        nav("typography")
        choice("typography", "default")
        nav("appearance")
        page.get_by_role("button", name="Discard draft", exact=True).click()
        expect(page.locator("#uibms-appearance-density")).to_have_value(density)
        expect(page.locator("#uibms-builder-draft-status")).to_have_text("All changes saved.")
        assert raw() == published

        # Create a named value with the actual separate preset command.
        nav("presets", network=True)
        page.locator("#uibms-presets-border > summary").click()
        page.locator("#uibms-preset-details-border-new > summary").click()
        page.locator("#uibms-preset-border-new-name").fill("Workspace test border")
        page.locator("#uibms-preset-border-new-intensity").fill("65")
        expect(page.locator("#uibms-preset-border-new-intensity + input[type=range]")).to_have_value("65")
        page.locator("#uibms-preset-border-new-subtle").fill("20")
        save_click(page.locator('button[name="'+PREFIX+'[_preset_action]"][value="create:border:new"]'))
        selected("presets")
        library = raw()["appearance"]["_presets"]["border"]
        ident = next(k for k,v in library.items() if v["name"] == "Workspace test border")
        assert library[ident]["values"]["intensity"] == "65"
        nav("appearance", network=True)
        expect(page.locator('input[name="uibms-choice-border"][value="' + ident + '"]')).to_have_count(1)
        # Review and cancel a real import without page navigation or writes.
        nav("transfers", network=True)
        prior = raw()
        target = {"format":"uibms-appearance","version":1,"appearance":{"_version":1,"density":"compact"}}
        page.locator("#uibms-transfer-json").fill(json.dumps(target))
        page.locator("#uibms-transfer-review-import").click()
        expect(page.locator("#uibms-transfer-review")).to_be_visible(timeout=90000)
        assert raw() == prior
        same_document()
        page.locator("[data-uibms-cancel-review]").click()
        expect(page.locator("#uibms-transfer-review")).to_have_count(0,timeout=90000)
        assert raw() == prior
        page.locator("#uibms-transfer-json").fill(json.dumps(target))
        page.locator("#uibms-transfer-review-import").click()
        expect(page.locator("#uibms-transfer-review")).to_be_visible(timeout=90000)
        save_click(page.locator("#uibms-transfer-apply"), "uibms_reference_apply_configuration")
        selected("transfers")
        assert raw()["appearance"] == target["appearance"]
        nav("history", network=True)
        expect(page.locator("#uibms-history-id")).to_be_visible()
        expect(page.locator("#uibms-transfer-json")).to_have_count(0)
        page.locator("#uibms-transfer-review-restore").click()
        expect(page.locator("#uibms-transfer-review")).to_be_visible(timeout=90000)
        assert raw()["appearance"] == target["appearance"]
        page.locator("[data-uibms-cancel-review]").click()
        expect(page.locator("#uibms-transfer-review")).to_have_count(0,timeout=90000)
        same_document()

        # Exercise the actual restoration confirmation too, not only review
        # and cancellation. The native form contains a hidden action field,
        # so the browser must not confuse it with the form action URL.
        page.locator("#uibms-transfer-review-restore").click()
        expect(page.locator("#uibms-transfer-review")).to_be_visible(timeout=90000)
        confirmed = page.locator("#uibms-transfer-confirm")
        assert urlsplit(confirmed.get_attribute("action")).path.endswith("/wp-admin/admin-post.php")
        assert confirmed.locator('input[name="action"]').input_value() == "uibms_reference_apply_configuration"
        save_click(page.locator("#uibms-transfer-apply"), "uibms_reference_apply_configuration")
        selected("history")
        assert raw()["appearance"] == prior["appearance"]
        assert native() == native_before

        # Unauthorized, unknown, and stale requests never write.
        ajax = root.get_attribute("data-ajax")
        nonce = root.get_attribute("data-nonce")
        revision = page.locator('input[name="'+PREFIX+'[_revision]"]').input_value()
        request = {"action":"uibms_reference_builder_panel","uibms_builder_nonce":nonce,"panel":"appearance","revision":revision}
        saved = raw()
        assert page.request.post(ajax,form={**request,"uibms_builder_nonce":"invalid"}).status == 403
        assert page.request.post(ajax,form={**request,"panel":"../appearance.php"}).status == 400
        assert page.request.post(ajax,form={**request,"revision":"stale"}).status == 409
        invalid = {"action":"uibms_reference_builder_save","uibms_builder_nonce":nonce,
                   PREFIX+"[_form]":"1",PREFIX+"[_revision]":revision,PREFIX+"[density]":"invalid"}
        assert page.request.post(ajax,form=invalid).status == 409
        assert page.request.post(ajax,form={**invalid,PREFIX+"[_revision]":"stale",PREFIX+"[density]":"spacious"}).status == 409
        limited = browser.new_context()
        visitor = limited.new_page()
        login_native(visitor, BASE, os.environ["WP_LIMITED_USER"], os.environ["WP_LIMITED_PASSWORD"])
        assert limited.request.post(ajax,form=request).status == 403
        assert limited.request.post(ajax,form={**invalid,PREFIX+"[density]":"spacious"}).status == 403
        assert raw() == saved and native() == native_before

        # Genuine narrow layout; the fixed viewport scrolls locally.
        nav("appearance", network=True)
        for width in (390, 320):
            page.set_viewport_size({"width":width,"height":844})
            expect(separator).to_be_hidden()
            expect(page.locator(".uibms-builder-nav-toggle")).to_be_visible()
            assert page.evaluate("()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+2"), page.evaluate("()=>({scroll:document.documentElement.scrollWidth,width:document.documentElement.clientWidth})")
        page.locator('.uibms-builder-preview label:has(input[value="phone"])').click()
        page.wait_for_function("()=>Math.abs(document.getElementById('uibms-builder-preview-frame').getBoundingClientRect().width-375)<1",timeout=90000)
        page.screenshot(path="wordpress-reference-builder-modern-phone-" + ENGINE + ".png", full_page=True)
        nav("typography", network=True)
        expect(page.locator(".uibms-builder-nav-toggle")).to_have_attribute("aria-expanded","false")
        assert page.evaluate("()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+2")
        same_document()
        assert not errors, errors
        print("PASS WP-A01 authenticated lazy categories, same-document navigation, source samples, shared pointer/keyboard/RTL splitter, retained draft, actual preview and AJAX publish/discard, presets, transfer/history, authorization and 320/390 reflow", ENGINE, flush=True)
    finally:
        if limited:
            limited.close()
        browser.close()
        encoded = base64.b64encode(json.dumps(before).encode()).decode()
        wp("eval", "$saved=json_decode(base64_decode('"+encoded+"'),true,32,JSON_THROW_ON_ERROR);foreach(array('appearance'=>'uibms_reference_appearance','history'=>'uibms_reference_appearance_history') as $key=>$option){if(null===$saved[$key]){delete_option($option);}else{update_option($option,$saved[$key]);}}")
        assert raw() == before and native() == native_before
