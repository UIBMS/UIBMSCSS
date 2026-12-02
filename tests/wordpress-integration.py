"""WP-18: native synced instance overrides and actual native Site Editor export.

Run only on disposable installed candidates in the full qualification tier.
No application plugin, custom import format, or production source changes.
"""
import base64
import hashlib
import io
import json
import os
import pathlib
import zipfile
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, expect
from wordpress_native import global_styles_id, read_styles, save_styles

BASE = os.environ["WP_BASE"]
POST = int(os.environ["WP_TEST_PAGE"])
ENGINE = os.environ.get("WP_TEST_BROWSER", "chromium")
THEME = "uibms-reference"
EDIT = f"{BASE}/wp-admin/post.php?post={POST}&action=edit"
EVIDENCE = {"browser": ENGINE, "checks": [], "limitations": [
    "Native binding and REST interoperability, not a human override-control or native pattern JSON import/export UI test.",
    "Native Site Editor theme ZIP export is not a style-only cross-site import or a complete database backup.",
    "No physical devices, actual Safari, screen readers, zoom or AAA certification."
]}

with sync_playwright() as p:
    browser = getattr(p, ENGINE).launch()
    EVIDENCE["browserVersion"] = browser.version
    editor = browser.new_page(viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    front = browser.new_page(viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    created = []
    record = None
    original = None
    remote = []

    def reopen():
        editor.goto(EDIT, wait_until="domcontentloaded")
        editor.wait_for_function(
            "()=>!!window.wp?.apiFetch&&!!wp.blocks?.getBlockType('core/block')&&!!window.UIBMSReferenceGeometryConfig",
            timeout=90000
        )

    def api(path, method="GET", data=None):
        return editor.evaluate(
            "([path,method,data])=>wp.apiFetch({path,method,...(data===null?{}:{data})})",
            [path, method, data]
        )

    def create(path, data, identity):
        entity = api(path, "POST", data)
        created.append(path + "/" + str(entity[identity]))
        return entity

    def raw(path):
        return api(path + "?context=edit")["content"]["raw"]

    def serialized_pattern(default, shared, shape):
        return editor.evaluate("""([fallback,shared,shape])=>{
            const b=(name,attrs={},children=[])=>wp.blocks.createBlock('core/'+name,attrs,children);
            const binding={name:'WP18 headline',bindings:{__default:{source:'core/pattern-overrides'}}};
            const group=b('group',{layout:{type:'constrained'},uibmsContext:{density:'spacious',shape}},
                [b('heading',{level:2,content:fallback,metadata:binding}),b('paragraph',{content:shared})]);
            const serialized=wp.blocks.serialize([group]);
            const parsed=wp.blocks.parse(serialized);
            const flat=bs=>bs.flatMap(x=>[x,...flat(x.innerBlocks||[])]);
            if(flat(parsed).some(x=>x.isValid===false))throw Error('Invalid native pattern fixture');
            if(parsed[0].attributes.uibmsContext.shape!==shape)throw Error('Missing native context attribute');
            return serialized;
        }""", [default, shared, shape])

    def ref(pattern_id, override=None):
        attrs = {"ref": pattern_id}
        if override is not None:
            attrs["content"] = {"WP18 headline": {"content": override}}
        return "<!-- wp:block " + json.dumps(attrs, separators=(",", ":")) + " /-->"

    def request(req):
        url = urlsplit(req.url)
        if url.scheme in ("http", "https") and url.netloc != urlsplit(BASE).netloc:
            remote.append(req.url)

    def verify_instances(page, fallback, shared, shape):
        front.goto(page["link"], wait_until="networkidle")
        expect(front.get_by_role("heading", name="WP18 instance override", exact=True)).to_have_count(1)
        expect(front.get_by_role("heading", name=fallback, exact=True)).to_have_count(1)
        expect(front.get_by_text(shared, exact=True)).to_have_count(2)
        groups = front.locator("main .wp-block-group[data-density='spacious'][data-shape='" + shape + "']")
        expect(groups).to_have_count(2)
        for group in groups.all():
            assert group.evaluate("e=>!!e.getClientRects().length")
        for width in (1280, 320):
            front.set_viewport_size({"width": width, "height": 900})
            assert front.evaluate("()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+2"), width
        front.set_viewport_size({"width": 1280, "height": 900})
        assert not front.locator("script[src*='geometry-editor.js'], script[src*='uibms-builder.js'], link[href*='uibms-builder.css']").count()
        assert not remote, remote

    try:
        editor.goto(BASE + "/wp-login.php")
        editor.locator("#user_login").fill(os.environ["WP_TEST_USER"])
        editor.locator("#user_pass").fill(os.environ["WP_TEST_PASSWORD"])
        editor.locator("#wp-submit").click()
        editor.wait_for_url("**/wp-admin/**", wait_until="domcontentloaded", timeout=90000)
        reopen()
        record = global_styles_id(editor)
        original = read_styles(editor, record)
        baseline = raw("/wp/v2/pages/" + str(POST))
        reading = api("/wp/v2/settings")
        source = serialized_pattern("WP18 pattern default", "WP18 shared copy", "rounded")
        assert "uibmsContext" in source and "core/pattern-overrides" in source
        assert "data-density=" not in source and "--_uibms-wp-" not in source
        pattern = create("/wp/v2/blocks", {
            "title": "WP18 native synced pattern", "status": "publish", "content": source
        }, "id")
        assert pattern.get("wp_pattern_sync_status") != "unsynced", pattern
        pattern_path = "/wp/v2/blocks/" + str(pattern["id"])
        page_source = ref(pattern["id"], "WP18 instance override") + "\n\n" + ref(pattern["id"])
        page = create("/wp/v2/pages", {
            "title": "WP18 native portability proof", "status": "publish",
            "template": "uibms-sections", "comment_status": "closed", "content": page_source
        }, "id")
        page_path = "/wp/v2/pages/" + str(page["id"])
        saved_page = raw(page_path)
        saved_pattern = raw(pattern_path)
        assert "WP18 instance override" in saved_page and "pattern-overrides" in saved_pattern
        front.on("request", request)
        verify_instances(page, "WP18 pattern default", "WP18 shared copy", "rounded")
        updated = serialized_pattern("WP18 changed default", "WP18 changed shared copy", "sharp")
        api(pattern_path, "POST", {"content": updated})
        verify_instances(page, "WP18 changed default", "WP18 changed shared copy", "sharp")
        expect(front.get_by_role("heading", name="WP18 pattern default", exact=True)).to_have_count(0)
        assert raw(page_path) == saved_page
        assert raw(pattern_path) == updated
        EVIDENCE["checks"].append("Two real native synced instances preserve independent content override and share updated context/design; native source and page bytes remain separate.")
        EVIDENCE["checks"].append("Local-only frontend requests, no builder/editor frontend assets, narrow reflow and native context attributes.")
        front.remove_listener("request", request)
        front.screenshot(path="wordpress-reference-integration-patterns.png", full_page=True)

        # Real WordPress REST Site Editor export. The same native endpoint is
        # used by the Site Editor, and the archive is inspected, never installed
        # as an assumed complete website backup.
        template = create("/wp/v2/templates", {
            "slug": "wp18-export-template", "theme": THEME,
            "title": "WP18 export template", "content": updated
        }, "id")
        part = create("/wp/v2/template-parts", {
            "slug": "wp18-export-header", "theme": THEME, "area": "header",
            "title": "WP18 export header", "content": "<!-- wp:paragraph --><p>WP18 exported header marker.</p><!-- /wp:paragraph -->"
        }, "id")
        template_path = "/wp/v2/templates/" + template["id"]
        part_path = "/wp/v2/template-parts/" + part["id"]
        template_raw = raw(template_path)
        part_raw = raw(part_path)
        save_styles(editor, record, {"elements": {"button": {"border": {
            "radius": "18px", "width": "2px", "style": "solid"
        }}}}, {})
        native_styles = read_styles(editor, record)
        denied = front.request.get(BASE + "/?rest_route=/wp-block-editor/v1/export")
        assert denied.status in (401, 403), denied.status
        export = editor.evaluate("""async ()=>{
            const response=await wp.apiFetch({path:'/wp-block-editor/v1/export',parse:false});
            const data=new Uint8Array(await response.arrayBuffer());
            let binary='';
            for(let i=0;i<data.length;i+=8192)binary+=String.fromCharCode(...data.subarray(i,i+8192));
            return {type:response.headers.get('content-type'),body:btoa(binary)};
        }""")
        assert "application/zip" in export["type"], export["type"]
        payload = base64.b64decode(export["body"], validate=True)
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            assert archive.testzip() is None
            names = archive.namelist()
            assert len(names) == len(set(names))
            assert all(not pathlib.PurePosixPath(n).is_absolute() and ".." not in pathlib.PurePosixPath(n).parts for n in names)
            assert "WP18 changed default" in archive.read("templates/wp18-export-template.html").decode()
            assert "uibmsContext" in archive.read("templates/wp18-export-template.html").decode()
            assert "WP18 exported header marker." in archive.read("parts/wp18-export-header.html").decode()
            theme_json = json.loads(archive.read("theme.json"))
            assert theme_json["styles"]["elements"]["button"]["border"]["radius"] == "18px"
            assert "functions.php" in names and "assets/css/uibms.min.css" in names
        EVIDENCE["nativeExport"] = {"sha256": hashlib.sha256(payload).hexdigest(), "entries": len(names)}
        assert raw(template_path) == template_raw and raw(part_path) == part_raw
        assert raw(pattern_path) == updated and raw(page_path) == saved_page
        assert raw("/wp/v2/pages/" + str(POST)) == baseline and api("/wp/v2/settings") == reading
        after_styles = read_styles(editor, record)
        assert after_styles["styles"] == native_styles["styles"] and after_styles["settings"] == native_styles["settings"]
        EVIDENCE["checks"].append("Actual native authenticated theme ZIP export includes authored template, part, Global Styles and theme assets; unauthenticated export denied; native records unchanged.")
        print("PASS WP-18 native interoperability", ENGINE, json.dumps(EVIDENCE, ensure_ascii=True), flush=True)
    except Exception:
        front.screenshot(path="wordpress-reference-integration-failure.png", full_page=True)
        editor.screenshot(path="wordpress-reference-integration-failure-editor.png")
        raise
    finally:
        try:
            if original is not None:
                reopen()
                save_styles(editor, record, original.get("styles", {}), original.get("settings", {}))
                for path in reversed(created):
                    api(path + "?force=true", "DELETE")
        finally:
            pathlib.Path("wordpress-integration-evidence.json").write_text(json.dumps(EVIDENCE, indent=2) + "\n")
            browser.close()
