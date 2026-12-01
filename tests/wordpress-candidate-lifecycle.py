"""Disposable ZIP upgrade/rollback and native state survival. No production site."""
import json
import os
import pathlib
import subprocess
from playwright.sync_api import sync_playwright
from wordpress_native import global_styles_id, read_styles, save_styles

root=os.environ["WP_ROOT"]
base=os.environ["WP_BASE"]
post=int(os.environ["WP_TEST_PAGE"])
old=os.environ["WP_BASELINE_ZIP"]
new=os.environ["WP_CANDIDATE_ZIP"]
cli=pathlib.Path(os.environ["RUNNER_TEMP"])/"wp-cli.phar"
edit=f"{base}/wp-admin/post.php?post={post}&action=edit"
def wp(*args):
    return subprocess.check_output(["php",str(cli),"--path="+root,*map(str,args)],text=True).strip()
def install(zip_path,version):
    print(wp("theme","install",zip_path,"--force"),flush=True)
    assert wp("theme","get","uibms-reference","--field=version")==version
    wp("theme","activate","uibms-reference")
    wp("cache","flush")
def native_state():
    # Verify exact persisted bytes/records, not only visually similar output.
    return {"page":wp("post","get",post,"--field=post_content"),
        "styles":wp("post","get",record,"--field=post_content"),
        "profile":wp("option","get","uibms_reference_appearance","--format=json"),
        "template":wp("post","get",template_id,"--field=post_content")}
with sync_playwright() as p:
    browser=p.chromium.launch()
    editor=browser.new_page()
    front=browser.new_page(viewport={"width":1280,"height":900},reduced_motion="reduce")
    try:
        # Seed the prior experimental version via its exact validated ZIP.
        install(old,"0.0.2")
        editor.goto(base+"/wp-login.php")
        editor.locator("#user_login").fill(os.environ["WP_TEST_USER"])
        editor.locator("#user_pass").fill(os.environ["WP_TEST_PASSWORD"])
        editor.locator("#wp-submit").click()
        editor.wait_for_url("**/wp-admin/**")
        editor.goto(edit,wait_until="domcontentloaded")
        editor.wait_for_function("()=>!!wp?.apiFetch&&!!wp?.blocks?.getBlockType('core/button')",timeout=90000)
        record=global_styles_id(editor)
        save_styles(editor,record,{"elements":{"button":{"border":{"radius":"18px","width":"2px","style":"solid"}}}}, {})
        template=editor.evaluate("""async ()=>{
            const path='/wp/v2/templates/uibms-reference//page';
            const original=await wp.apiFetch({path:path+'?context=edit'});
            const custom=original.content.raw+String.fromCharCode(10)+'<!-- wp:paragraph --><p>Lifecycle native template marker.</p><!-- /wp:paragraph -->';
            return wp.apiFetch({path,method:'POST',data:{content:custom}});
        }""")
        template_id=template["wp_id"]
        # Use the actual registered settings form and native persistence.
        editor.goto(base+"/wp-admin/themes.php?page=uibms-reference-appearance")
        editor.locator("#uibms-appearance-density").select_option("spacious")
        editor.locator("#submit").click()
        editor.wait_for_url("**/themes.php?page=uibms-reference-appearance**")
        saved=native_state()
        assert "Candidate inherited action" in saved["page"]
        assert "Lifecycle native template marker." in saved["template"]
        def verify(stage):
            assert native_state()==saved,stage+" changed authored content, styles or profile"
            front.goto(base+"/",wait_until="networkidle")
            a=front.locator(".wp-block-button__link",has_text="Candidate inherited action").first
            a.wait_for(timeout=90000)
            s=a.evaluate("""e=>{const c=getComputedStyle(e);return {r:parseFloat(c.borderTopLeftRadius),
                b:parseFloat(c.borderLeftWidth),rail:parseFloat(c.paddingLeft),space:c.getPropertyValue('--space').trim()}}""")
            assert abs(s["r"]-18)<=1 and abs(s["b"]-2)<=1 and abs(s["rail"]-24)<=1 and s["space"]=="1.5rem",(stage,s)
            assert front.get_by_text("Lifecycle native template marker.",exact=True).count()==1
            assert front.locator("script[src*='geometry-editor.js']").count()==0
            front.screenshot(path="wordpress-reference-lifecycle-"+stage+".png",full_page=True)
            print("PASS",stage,s,flush=True)
        verify("baseline")
        install(new,"0.0.4")
        verify("upgrade")
        alternate=next(x for x in wp("theme","list","--status=inactive","--field=name").splitlines() if x!="uibms-reference")
        wp("theme","activate",alternate)
        front.goto(base+"/",wait_until="networkidle")
        assert front.locator("link[href*='/uibms-reference/']").count()==0
        assert not front.locator("html").evaluate("e=>!!getComputedStyle(e).getPropertyValue('--color-accent').trim()")
        assert native_state()==saved
        wp("theme","activate","uibms-reference")
        verify("switch-back")
        install(old,"0.0.2")
        verify("rollback")
        install(new,"0.0.4")
        verify("reupgrade")
        # Upgrades and reads preserve legacy bytes. Explicit save migrates in
        # place while leaving native styles, content and templates unchanged.
        assert "_version" not in json.loads(saved["profile"]),saved["profile"]
        editor.goto(base+"/wp-admin/themes.php?page=uibms-reference-appearance")
        editor.locator("#uibms-mode-effects").select_option("automatic")
        editor.locator("#submit").click()
        editor.wait_for_url("**/themes.php?page=uibms-reference-appearance**")
        migrated=native_state()
        assert all(migrated[key]==saved[key] for key in ("styles","page","template")),migrated
        profile=json.loads(migrated["profile"])
        assert profile["_version"]==1 and profile["density"]=="spacious" and profile["effects"]=="automatic",profile
        saved=migrated
        verify("versioned-save")
        install(old,"0.0.2")
        verify("versioned-rollback-read")
        install(new,"0.0.4")
        verify("versioned-reupgrade")
        # WP-05 adds definitions without replacing the existing built-in
        # selection. Verify saved v2 bytes through theme switch and old ZIP
        # rollback; old versions cannot edit the new definition format.
        editor.goto(base+"/wp-admin/themes.php?page=uibms-reference-appearance")
        editor.locator("#uibms-presets-density > summary").press("Enter")
        editor.locator("#uibms-preset-details-density-new > summary").press("Enter")
        editor.locator("#uibms-preset-density-new-name").fill("Lifecycle spacing")
        editor.locator("#uibms-preset-density-new-space").fill("1.5rem")
        editor.locator('button[name="uibms_reference_appearance[_preset_action]"][value="create:density:new"]').press("Enter")
        editor.wait_for_url("**/themes.php?page=uibms-reference-appearance**")
        v2=native_state()
        assert all(v2[key]==saved[key] for key in ("styles","page","template")),v2
        v2_profile=json.loads(v2["profile"])
        assert v2_profile["_version"]==2 and v2_profile["density"]=="spacious"
        ident=next(iter(v2_profile["_presets"]["density"]))
        assert v2_profile["_presets"]["density"][ident]["values"]["space"]=="1.5rem"
        saved=v2
        verify("named-library-save")
        wp("theme","activate",alternate)
        front.goto(base+"/",wait_until="networkidle")
        assert native_state()==saved
        wp("theme","activate","uibms-reference")
        verify("named-library-switch-back")
        install(old,"0.0.2")
        verify("named-library-old-zip-read")
        install(new,"0.0.4")
        verify("named-library-reupgrade")
        editor.goto(base+"/wp-admin/themes.php?page=uibms-reference-appearance")
        editor.locator("#uibms-appearance-density").select_option(ident)
        editor.locator("#submit").click()
        editor.wait_for_url("**/themes.php?page=uibms-reference-appearance**")
        assigned=native_state()
        assert json.loads(assigned["profile"])["density"]==ident
        assert all(assigned[key]==saved[key] for key in ("styles","page","template"))
        saved=assigned
        verify("named-library-selected")
        # Return to the existing built-in profile before removing the
        # definition, so every original v1/reset assertion still runs.
        editor.locator("#uibms-appearance-density").select_option("spacious")
        editor.locator("#submit").click()
        editor.wait_for_url("**/themes.php?page=uibms-reference-appearance**")
        editor.locator("#uibms-presets-density > summary").press("Enter")
        editor.locator("#uibms-preset-details-density-"+ident+" > summary").press("Enter")
        editor.locator('button[name="uibms_reference_appearance[_preset_action]"][value="delete:density:'+ident+'"]').press("Enter")
        editor.wait_for_url("**/themes.php?page=uibms-reference-appearance**")
        saved=native_state()
        assert json.loads(saved["profile"])==profile
        assert all(saved[key]==v2[key] for key in ("styles","page","template"))
        verify("named-library-removed")
        # Restore the profile through the native settings UI; keep native
        # Global Styles and template/page settings independent.
        editor.goto(base+"/wp-admin/themes.php?page=uibms-reference-appearance")
        editor.locator("button[name='uibms_reference_appearance[reset_profile]'][value='density']").click()
        editor.wait_for_url("**/themes.php?page=uibms-reference-appearance**")
        assert wp("post","get",record,"--field=post_content")==saved["styles"]
        assert wp("post","get",post,"--field=post_content")==saved["page"]
        after_reset=json.loads(wp("option","get","uibms_reference_appearance","--format=json"))
        expected=dict(profile)
        del expected["density"]
        assert after_reset==expected,after_reset
        assert editor.locator("#uibms-appearance-density").input_value()=="compact"
        front.goto(base+"/",wait_until="networkidle")
        assert front.locator("html").evaluate("e=>getComputedStyle(e).getPropertyValue('--space').trim()")=="0.75rem"
        assert wp("post","get",template_id,"--field=post_content")==saved["template"]
        print("PASS clean ZIP install, prior ZIP upgrade, native theme switch, rollback, reupgrade, independent reset",flush=True)
    except Exception:
        front.screenshot(path="wordpress-reference-lifecycle-failure.png",full_page=True)
        editor.screenshot(path="wordpress-reference-lifecycle-failure-editor.png")
        raise
    finally:
        browser.close()
