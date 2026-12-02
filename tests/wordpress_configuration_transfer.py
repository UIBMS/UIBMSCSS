"""WP-16 actual administrator transfer/restore, native preservation and security."""
import base64
import copy
import json
import os
import pathlib
import subprocess
from playwright.sync_api import expect
from wordpress_native import global_styles_id,read_styles

def verify_configuration_transfer(editor,front,base,post,engine):
    settings=base+"/wp-admin/themes.php?page=uibms-reference-appearance&uibms-basic=1"
    endpoint=base+"/wp-admin/admin-post.php"
    cli=pathlib.Path(os.environ["RUNNER_TEMP"])/"wp-cli.phar"
    def wp(*args):
        return subprocess.check_output(["php",str(cli),"--path="+os.environ["WP_ROOT"],*map(str,args)],text=True).strip()
    def raw_state():
        return json.loads(wp("eval","echo wp_json_encode(array('appearance'=>get_option('uibms_reference_appearance',null),'history'=>get_option('uibms_reference_appearance_history',null)));"))
    def reopen():
        editor.goto(f"{base}/wp-admin/post.php?post={post}&action=edit",wait_until="domcontentloaded")
        editor.wait_for_function("()=>!!window.wp?.apiFetch&&!!wp.blocks?.getBlockType('core/group')",timeout=90000)
    def api(path):
        return editor.evaluate("path=>wp.apiFetch({path})",path)
    def builder():
        editor.goto(settings,wait_until="domcontentloaded")
        expect(editor.locator("#uibms-builder-transfers")).to_be_visible(timeout=90000)
    def export(kind="json",nonce=None):
        if nonce is None:
            nonce=editor.locator('#uibms-transfer-export input[name="uibms_export_nonce"]').input_value()
        return editor.request.post(endpoint,form={"action":"uibms_reference_export_configuration","uibms_export_kind":kind,"uibms_export_nonce":nonce},max_redirects=0)
    def bundle():
        r=export()
        assert r.status==200,r.text()[:400]
        assert 'filename="uibms-appearance.json"' in r.headers.get("content-disposition","")
        return r.json()
    def review(data,file=False):
        builder()
        if file:
            editor.locator("#uibms-transfer-file").set_input_files({"name":"uibms-appearance.json","mimeType":"application/json","buffer":json.dumps(data).encode()})
        else:
            editor.locator("#uibms-transfer-json").fill(json.dumps(data))
        editor.locator("#uibms-transfer-review-import").click()
        expect(editor.locator("#uibms-transfer-review")).to_be_visible(timeout=90000)
        return confirmation()
    def confirmation():
        form=editor.locator("#uibms-transfer-confirm")
        return {key:form.locator('[name="'+key+'"]').input_value() for key in ("action","uibms_transfer_revision","uibms_transfer_payload","uibms_apply_nonce")}
    def publish():
        editor.locator("#uibms-transfer-apply").click()
        expect(editor.locator("#uibms-transfer-applied")).to_be_visible(timeout=90000)
    def native_snapshot():
        return {
            "page":api("/wp/v2/pages/"+str(post)+"?context=edit")["content"]["raw"],
            "template":api("/wp/v2/templates/uibms-reference//page?context=edit")["content"]["raw"],
            "header":api("/wp/v2/template-parts/uibms-reference//header?context=edit")["content"]["raw"],
            "footer":api("/wp/v2/template-parts/uibms-reference//footer?context=edit")["content"]["raw"],
            "reading":api("/wp/v2/settings"),
            "styles":read_styles(editor,record),
        }
    before=raw_state()
    reopen()
    record=global_styles_id(editor)
    native_before=native_snapshot()
    page_url=api("/wp/v2/pages/"+str(post))["link"]
    limited=None
    try:
        builder()
        initial=bundle()
        assert initial["format"]=="uibms-appearance" and initial["version"]==1
        assert export("json","invalid").status==403
        assert raw_state()==before,"download changed saved records"
        density="custom-0123456789abcdef"
        shape="custom-fedcba9876543210"
        target={"format":"uibms-appearance","version":1,"appearance":{
            "_version":2,
            "_presets":{
                "density":{density:{"name":"WP16 spacing","values":{"space":"1.25rem"}}},
                "shape":{shape:{"name":"WP16 explicit zero","values":{"radius":"0px"}}}
            },
            "density":density,"shape":shape,"palette":"ocean","theme":"automatic"
        }}
        # Actual temporary file upload, non-mutating review and signed
        # exact target. Tampering with a valid field invalidates the review.
        reviewed=review(target,file=True)
        assert json.loads(reviewed["uibms_transfer_payload"])==target
        assert json.loads(editor.locator("#uibms-transfer-current").input_value())==initial
        assert raw_state()==before
        changed=copy.deepcopy(target)
        changed["appearance"]["palette"]="forest"
        assert editor.request.post(endpoint,form={**reviewed,"uibms_transfer_payload":json.dumps(changed)},max_redirects=0).status==403
        assert editor.request.post(endpoint,form={**reviewed,"uibms_apply_nonce":"invalid"},max_redirects=0).status==403
        # A logged-in non-administrator cannot export or apply, even
        # with an administrator's captured request data.
        limited=editor.context.browser.new_context()
        visitor=limited.new_page()
        visitor.goto(base+"/wp-login.php")
        visitor.locator("#user_login").fill(os.environ["WP_LIMITED_USER"])
        visitor.locator("#user_pass").fill(os.environ["WP_LIMITED_PASSWORD"])
        visitor.locator("#wp-submit").click()
        visitor.wait_for_url("**/wp-admin/**",timeout=90000)
        nonce=editor.locator('#uibms-transfer-export input[name="uibms_export_nonce"]').input_value()
        assert limited.request.post(endpoint,form={"action":"uibms_reference_export_configuration","uibms_export_kind":"json","uibms_export_nonce":nonce},max_redirects=0).status==403
        assert limited.request.post(endpoint,form=reviewed,max_redirects=0).status==403
        assert raw_state()==before
        publish()
        assert bundle()==target
        assert editor.request.post(endpoint,form=reviewed,max_redirects=0).status==409
        assert bundle()==target
        after_import=raw_state()
        entries=after_import["history"]["entries"]
        assert any(e["appearance"]==initial["appearance"] for e in entries),entries
        assert len(entries)<=10 and len({e["id"] for e in entries})==len(entries)
        assert all(e["appearance"]!=target["appearance"] for e in entries)
        # Exact portable CSS bytes and actual frontend projection of the
        # selected definitions. No separate installed CSS file.
        css=export("css")
        assert css.status==200 and 'filename="uibms-custom.css"' in css.headers.get("content-disposition","")
        text=css.text()
        assert text==export("css").text()
        assert "--space:1.25rem;" in text and "--radius:0px;" in text
        assert "body{display:none" not in text and "@import" not in text
        front.goto(page_url,wait_until="networkidle")
        tokens=front.locator("html").evaluate("""e=>{const s=getComputedStyle(e);return ['--space','--radius'].map(k=>s.getPropertyValue(k).trim())}""")
        assert tokens==["1.25rem","0px"],tokens
        inline=front.locator("#uibms-reference-core-inline-css").text_content()
        assert text.split("\n",1)[1].strip() in inline,"CSS download differs from live shared appearance projection"
        assert raw_state()==after_import
        # Existing per-axis reset preserves the named definitions and
        # automatically records the previous selected configuration.
        editor.locator('button[name="uibms_reference_appearance[reset_profile]"][value="density"]').click()
        editor.wait_for_url("**/themes.php?page=uibms-reference-appearance**",timeout=90000)
        reset=bundle()
        assert "density" not in reset["appearance"] and reset["appearance"]["_presets"]==target["appearance"]["_presets"],reset
        prior=raw_state()
        snapshot=next(e for e in prior["history"]["entries"] if e["appearance"]==target["appearance"])
        editor.locator("#uibms-history-id").select_option(snapshot["id"])
        editor.locator("#uibms-transfer-review-restore").click()
        expect(editor.locator("#uibms-transfer-review")).to_be_visible(timeout=90000)
        assert json.loads(confirmation()["uibms_transfer_payload"])==target
        assert raw_state()==prior
        publish()
        assert bundle()==target
        # Invalid versions/unsafe values cannot stage or apply a change.
        invalid=copy.deepcopy(target)
        invalid["appearance"]["_presets"]["shape"][shape]["values"]["radius"]="0px;}body{display:none"
        saved=raw_state()
        editor.locator("#uibms-transfer-json").fill(json.dumps(invalid))
        editor.locator("#uibms-transfer-review-import").click()
        expect(editor.locator("#uibms-transfer-error")).to_be_visible(timeout=90000)
        expect(editor.locator("#uibms-transfer-confirm")).to_have_count(0)
        assert raw_state()==saved and bundle()==target
        # Review pasted valid JSON, cancel without mutation, and verify
        # native content, template parts, styles and Reading settings.
        review(initial)
        # Keep the actual review, upload and history controls inside the
        # owning column at narrow widths; do not hide document overflow.
        try:
            editor.set_viewport_size({"width":390,"height":844})
            editor.locator('#uibms-transfer-json').scroll_into_view_if_needed()
            layout=editor.evaluate("""()=>{
                const root=document.documentElement,section=document.querySelector('#uibms-builder-transfers');
                const bounds=section.getBoundingClientRect();
                const controls=[...section.querySelectorAll('input[type=file],select,textarea:not([hidden]),.button,table')].filter(e=>e.getClientRects().length);
                return {width:root.clientWidth,scroll:root.scrollWidth,overflow:controls.filter(e=>{
                    const r=e.getBoundingClientRect();return r.left<bounds.left-2||r.right>bounds.right+2;
                }).map(e=>({tag:e.tagName,id:e.id,width:e.getBoundingClientRect().width}))};
            }""")
            assert layout["scroll"]<=layout["width"]+2 and not layout["overflow"],layout
        finally:
            editor.set_viewport_size({"width":1280,"height":900})
        # The cancel action must actually leave the POST result via GET,
        # not merely navigate to the already active fragment.
        with editor.expect_request(lambda request: request.method=="GET" and "uibms-transfer=cancelled" in request.url and request.is_navigation_request()):
            editor.locator("#uibms-transfer-confirm a").click()
        expect(editor.locator("#uibms-transfer-review")).to_have_count(0)
        expect(editor.locator("#uibms-transfer-confirm")).to_have_count(0)
        assert raw_state()==saved and bundle()==target
        review(initial)
        publish()
        assert bundle()==initial
        reopen()
        assert native_snapshot()==native_before
        print("PASS WP-16 versioned configuration round trip, temporary upload and paste, review and cancellation, nonce and capability rejection, stale conflict, bounded prior history, granular reset/restoration, derived CSS and untouched native records",engine,flush=True)
    finally:
        if limited is not None:
            limited.close()
        # Isolated installed fixture: restore exact original records,
        # including absence, after the actual HTTP workflow assertions.
        encoded=base64.b64encode(json.dumps(before).encode()).decode()
        wp("eval","$saved=json_decode(base64_decode('"+encoded+"'),true,32,JSON_THROW_ON_ERROR);foreach(array('appearance'=>'uibms_reference_appearance','history'=>'uibms_reference_appearance_history') as $key=>$option){if(null===$saved[$key]){delete_option($option);}else{update_option($option,$saved[$key]);}}")
        reopen()
        front.goto(base+"/",wait_until="networkidle")
