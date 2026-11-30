"""Actual WordPress color palette, interaction states and native ownership proof."""
import json
import os
import re
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from wordpress_native import global_styles_id, read_styles, save_styles

base=os.environ["WP_BASE"]
post=int(os.environ["WP_TEST_PAGE"])
edit=f"{base}/wp-admin/post.php?post={post}&action=edit"
appearance_url=base+"/wp-admin/themes.php?page=uibms-reference-appearance"
site_editor=base+"/wp-admin/site-editor.php?postId=uibms-reference%2F%2Findex&postType=wp_template&canvas=edit"
root=Path(__file__).resolve().parents[1]
schema=json.loads((root/"extensions/wordpress/generated/uibms-reference/colors.json").read_text())
fixture=(Path(__file__).parent/"wordpress-colors-blocks.js").read_text().strip().removesuffix(";")

# Compare actual sRGB rendered pixels, never CSS serialization of OKLCH.
COLORS="""(e,roles)=>{
    const d=e.ownerDocument,ctx=d.createElement('canvas').getContext('2d',{willReadFrequently:true});
    ctx.canvas.width=ctx.canvas.height=1;
    const pixel=value=>{
        ctx.clearRect(0,0,1,1);ctx.fillStyle='#ff00ff';ctx.fillStyle=value;ctx.fillRect(0,0,1,1);
        return Array.from(ctx.getImageData(0,0,1,1).data);
    };
    const c=getComputedStyle(e);
    const probe=d.createElement('span');
    probe.style.position='absolute';probe.style.visibility='hidden';
    e.append(probe);
    const out={};
    for(const role of roles) {
        probe.style.color='var(--color-'+role+')';
        out[role]=pixel(getComputedStyle(probe).color);
    }
    const presets={};
    for(const role of roles) for(const scheme of ['light','dark']) {
        const slug='uibms-'+scheme+'-'+role;
        probe.style.color='var(--wp--preset--color--'+slug+')';
        presets[slug]=pixel(getComputedStyle(probe).color);
    }
    probe.remove();
    return {roles:out,presets,scheme:c.colorScheme,space:c.getPropertyValue('--space').trim(),radius:c.getPropertyValue('--radius').trim()};
}"""
STYLE="""e=>{
    const d=e.ownerDocument,c=getComputedStyle(e),ctx=d.createElement('canvas').getContext('2d',{willReadFrequently:true});
    ctx.canvas.width=ctx.canvas.height=1;
    const pixel=v=>{ctx.clearRect(0,0,1,1);ctx.fillStyle=v;ctx.fillRect(0,0,1,1);return Array.from(ctx.getImageData(0,0,1,1).data)};
    const r=e.getBoundingClientRect();
    return {fill:pixel(c.backgroundColor),ink:pixel(c.color),borderColor:pixel(c.borderTopColor),
        image:c.backgroundImage,radius:parseFloat(c.borderTopLeftRadius),border:parseFloat(c.borderLeftWidth),
        rail:parseFloat(c.paddingInlineStart),height:r.height,width:r.width,
        outline:c.outlineStyle,style:e.parentElement.getAttribute('style')||''};
}"""
# Use CSS to calculate the expected state in the owning color scheme.
# Exact formula is generated from native buttons.css, checked in the build.
STATE_PIXEL="""(e,[formula,rest])=>{
    const d=e.ownerDocument,ctx=d.createElement('canvas').getContext('2d',{willReadFrequently:true});
    ctx.canvas.width=ctx.canvas.height=1;
    const probe=d.createElement('span');
    probe.style.position='absolute';probe.style.visibility='hidden';
    probe.style.setProperty('--_uibms-wp-action-fill','rgb('+rest.slice(0,3).join(' ')+')');
    probe.style.color=formula;
    e.append(probe);const value=getComputedStyle(probe).color;probe.remove();
    ctx.fillStyle=value;ctx.fillRect(0,0,1,1);
    return Array.from(ctx.getImageData(0,0,1,1).data);
}"""
def rgba(hexcolor):
    h=hexcolor.removeprefix("#")
    assert len(h)==6
    return [int(h[i:i+2],16) for i in (0,2,4)]+[255]

def close(a,b,label,tolerance=2):
    assert len(a)==len(b) and max(abs(x-y) for x,y in zip(a,b))<=tolerance,(label,a,b)

def loc(scope,text,selector="p"):
    item=scope.locator(selector,has_text=text).first
    item.wait_for(timeout=90000)
    return item

def action(scope,text):
    return loc(scope,text,".wp-block-button__link")

def style(item):
    return item.evaluate(STYLE)

def contrast(a,b):
    def lum(rgb):
        values=[x/255 for x in rgb[:3]]
        vals=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in values]
        return sum(x*y for x,y in zip(vals,[.2126,.7152,.0722]))
    l1,l2=sorted([lum(a),lum(b)])
    return (l2+.05)/(l1+.05)

def state_check(scope,page,text,expected,ink=None,explicit_hover=None,explicit_active=None,min_contrast=None):
    item=action(scope,text)
    page.mouse.move(0,0)
    if scope is not page:
        # A previous press selects a Gutenberg block and opens its floating
        # toolbar. Clear selection using the native store before the next
        # real pointer interaction; never force through editor chrome.
        page.evaluate("()=>wp.data.dispatch('core/block-editor').clearSelectedBlock()")
        expect(page.locator('.block-editor-block-popover').first).to_be_hidden(timeout=15000)
    item.scroll_into_view_if_needed()
    rest=style(item)
    close(rest["fill"],expected,text+" resting fill")
    if ink is not None:
        close(rest["ink"],ink,text+" foreground")
    item.hover()
    hover=style(item)
    target=explicit_hover or item.evaluate(STATE_PIXEL,[schema["states"]["hover"],rest["fill"]])
    close(hover["fill"],target,text+" source-derived hover",3)
    page.mouse.down()
    try:
        pressed=style(item)
        target=explicit_active or item.evaluate(STATE_PIXEL,[schema["states"]["active"],rest["fill"]])
        close(pressed["fill"],target,text+" source-derived press",3)
    finally:
        # Move off before release to avoid activating the anchor.
        page.mouse.move(0,0)
        page.mouse.up()
    for current in (hover,pressed):
        assert current["radius"]==rest["radius"] and current["rail"]==rest["rail"],(text,"color changed geometry",rest,current)
        assert abs(current["height"]-rest["height"])<1
        close(current["borderColor"],rest["borderColor"],text+" border independence")
        close(current["ink"],rest["ink"],text+" ink unchanged")
    if min_contrast is not None:
        for state,s in [("rest",rest),("hover",hover),("press",pressed)]:
            assert contrast(s["ink"],s["fill"])>=min_contrast,(text,state,contrast(s["ink"],s["fill"]),s)
    return rest

def scheme_roles(scope,editor=False):
    return scope.locator(".editor-styles-wrapper" if editor else "html").evaluate(COLORS,schema["roles"])

def palette_check(scope,palette,scheme,editor=False):
    actual=scheme_roles(scope,editor)
    profile=schema["profiles"][palette]
    for entry in profile["presets"]:
        slug=entry["slug"]
        close(actual["presets"][slug],rgba(entry["color"]),"native swatch "+palette+" "+slug,1)
        if slug.startswith("uibms-"+scheme+"-"):
            role=slug.removeprefix("uibms-"+scheme+"-")
            # Clipped 8-bit picker previews, not the exact OKLCH CSS.
            close(actual["roles"][role],rgba(entry["color"]),palette+" "+scheme+" "+role,4)
    if scheme=="light":
        for role in ("background","surface"):
            close(actual["roles"][role],[255,255,255,255],palette+" white "+role,0)
    for role in ("background","surface","surface-subtle","text","text-muted","border-strong"):
        a=actual["roles"][role]
        assert max(a[:3])-min(a[:3])<=1,(palette,scheme,role,a)
    return actual

with sync_playwright() as p:
    browser=p.chromium.launch()
    context=browser.new_context(viewport={"width":1280,"height":900},reduced_motion="reduce")
    editor=context.new_page()
    front=browser.new_page(viewport={"width":1280,"height":900},reduced_motion="reduce")
    editor.set_default_timeout(45000)
    editor.on("pageerror",lambda e: print("Color editor error:",e,flush=True))
    def choose_profile(palette,theme):
        editor.goto(appearance_url)
        editor.locator("#uibms-appearance-palette").select_option(palette)
        editor.locator("#uibms-appearance-theme").select_option(theme)
        editor.locator("#submit").click()
        editor.wait_for_url("**/themes.php?page=uibms-reference-appearance**")
        expect(editor.locator("#uibms-appearance-palette")).to_have_value(palette)
        expect(editor.locator("#uibms-appearance-theme")).to_have_value(theme)
    def reload_views():
        front.goto(base+"/",wait_until="networkidle")
        editor.goto(edit,wait_until="domcontentloaded")
        canvas=editor.frame_locator('iframe[name="editor-canvas"]')
        loc(canvas,"Inherited semantic text.")
        # Gutenberg mounts the block before the iframe's theme assets have
        # necessarily finished loading. Synchronize on the independent core
        # token and stylesheet readiness, not any expected palette color.
        frame=editor.locator('iframe[name="editor-canvas"]').element_handle().content_frame()
        frame.wait_for_function("""()=>{
            const root=document.querySelector('.editor-styles-wrapper');
            if(!root || document.readyState!=='complete') return false;
            const core=getComputedStyle(root);
            return !!core.getPropertyValue('--_uibms-neutral-page').trim() &&
                   !!core.getPropertyValue('--color-background').trim() &&
                   !!core.getPropertyValue('--space').trim();
        }""",timeout=90000)
        frame.evaluate("()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))")
        assert canvas.get_by_text("This block has encountered an error and cannot be previewed.",exact=False).count()==0
        assert not editor.locator("body").evaluate("e=>!!getComputedStyle(e).getPropertyValue('--color-accent').trim()")
        return canvas
    def native_actions(scope,page,roles,stage,editor_view=False):
        inherited=state_check(scope,page,"Inherited color action",roles["accent"],roles["on-accent"],
                              min_contrast=4.5 if stage=="natural light" else None)
        assert inherited["height"]>=43.9
        state_check(scope,page,"Custom color action",rgba("#245f9e"),rgba("#ffffff"),min_contrast=4.5)
        for label in ("Gradient action","Alpha action","Outline action"):
            s=style(action(scope,label))
            assert "--_uibms-wp-local-hover" not in s["style"],(label,s)
        assert style(action(scope,"Gradient action"))["image"]!="none"
        # Native field follows the independent surface role.
        close(style(scope.locator(".wp-block-search__input").first)["fill"],roles["surface"],stage+" field surface")
        return inherited
    def open_palette():
        editor.goto(site_editor,wait_until="domcontentloaded")
        editor.wait_for_function("()=>!!wp?.data?.select('core/preferences')&&!!wp?.apiFetch",timeout=90000)
        editor.evaluate("""()=>['welcomeGuide','welcomeGuideStyles','welcomeGuidePage','welcomeGuideTemplate'].forEach(k=>wp.data.dispatch('core/preferences').set('core/edit-site',k,false))""")
        top=editor.get_by_role("region",name="Editor top bar")
        top.get_by_role("button",name="Styles",exact=True).click(timeout=90000)
        editor.get_by_role("button",name="Colors",exact=True).click()
        editor.get_by_role("button",name="Edit palette",exact=True).click()
        return top
    def save_ui(top):
        top.get_by_role("button",name="Save",exact=True).click()
        panel=editor.get_by_role("region",name=re.compile("Editor publish|Save panel"))
        panel.get_by_role("button",name="Save",exact=True).click()
        expect(top.get_by_role("button",name="Save",exact=True)).to_be_disabled(timeout=90000)
    try:
        editor.goto(base+"/wp-login.php")
        editor.locator("#user_login").fill(os.environ["WP_TEST_USER"])
        editor.locator("#user_pass").fill(os.environ["WP_TEST_PASSWORD"])
        editor.locator("#wp-submit").click()
        editor.wait_for_url("**/wp-admin/**")
        editor.goto(edit,wait_until="domcontentloaded")
        editor.wait_for_function("()=>!!window.wp?.blocks?.getBlockType('core/button')&&!!wp.apiFetch",timeout=90000)
        assert editor.evaluate(fixture,post)>=15
        record=global_styles_id(editor)
        original=read_styles(editor,record)
        try:
            # All maintained profiles in both fixed schemes, with real
            # WordPress-generated preset variables and exact native CSS.
            for palette in schema["profiles"]:
                for scheme in ("light","dark"):
                    choose_profile(palette,scheme)
                    canvas=reload_views()
                    a=palette_check(front,palette,scheme)
                    b=palette_check(canvas,palette,scheme,True)
                    assert a["roles"]==b["roles"],(palette,scheme,a,b)
                    assert a["presets"]==b["presets"]
                    # Color roles remain independent of density/shape.
                    assert a["space"]==b["space"]=="0.75rem" and a["radius"]==b["radius"]=="0.25rem"
                    close(style(action(front,"Inherited color action"))["fill"],a["roles"]["accent"],palette+" "+scheme+" action")
            print("All maintained native palette swatches, light/dark roles and editor parity passed.",flush=True)
            choose_profile("default","auto")
            for scheme in ("light","dark"):
                editor.emulate_media(color_scheme=scheme)
                front.emulate_media(color_scheme=scheme)
                canvas=reload_views()
                a=palette_check(front,"default",scheme)
                b=palette_check(canvas,"default",scheme,True)
                assert a["roles"]==b["roles"]
                # Selecting a fixed light preset is intentionally fixed,
                # even when the native adaptive default resolves dark.
                close(style(action(front,"Preset color action"))["fill"],a["presets"]["uibms-light-accent"],"fixed native preset")
            editor.emulate_media(color_scheme="light")
            front.emulate_media(color_scheme="light")
            canvas=reload_views()
            natural=scheme_roles(front)
            native_actions(front,front,natural["roles"],"natural light")
            native_actions(canvas,editor,natural["roles"],"natural light",True)
            state_check(front,front,"Preset color action",natural["presets"]["uibms-light-accent"],natural["presets"]["uibms-light-on-accent"],min_contrast=4.5)
            state_check(canvas,editor,"Preset color action",natural["presets"]["uibms-light-accent"],natural["presets"]["uibms-light-on-accent"],min_contrast=4.5)

            # Native editor UI: change a theme palette swatch, not a UIBMS
            # setting. Use the existing native palette list and color picker.
            top=open_palette()
            editor.get_by_role("button",name="Color options",exact=True).first.click()
            editor.get_by_text("Show details",exact=True).click()
            def edit_swatch(label,slug,hex_value):
                editor.get_by_role("button",name="Edit: "+label,exact=True).click()
                picker=editor.get_by_label("Hex color",exact=True)
                picker.fill(hex_value)
                # The stock ColorPicker and PaletteEdit debounce changes.
                # Wait for the native edited entity, while the picker is
                # mounted, instead of closing it and cancelling the edit.
                editor.wait_for_function("""([id,slug,hex])=>{
                    const record=wp.data.select('core').getEditedEntityRecord('root','globalStyles',id);
                    const slot=record?.settings?.color?.palette?.theme?.find(c=>c.slug===slug);
                    return slot?.color?.toLowerCase()==='#'+hex.toLowerCase();
                }""",arg=[record,slug,hex_value],timeout=15000)
                picker.press("Escape")
                expect(picker).to_be_hidden(timeout=10000)
            edit_swatch("Primary action (Light)","uibms-light-accent","245F9E")
            edit_swatch("Action text (Light)","uibms-light-on-accent","FFFFFF")
            editor.get_by_role("button",name="Done",exact=True).click()
            expect(top.get_by_role("button",name="Save",exact=True)).to_be_enabled(timeout=15000)
            editor.screenshot(path="wordpress-reference-colors-native-palette.png")
            save_ui(top)
            saved=read_styles(editor,record)
            slots=saved["settings"]["color"]["palette"]["theme"]
            values={x["slug"]:x["color"].lower() for x in slots}
            assert values["uibms-light-accent"]=="#245f9e",values
            assert values["uibms-light-on-accent"]=="#ffffff",values
            assert len(slots)==len(schema["profiles"]["default"]["presets"])
            canvas=reload_views()
            a=scheme_roles(front)
            b=scheme_roles(canvas,True)
            close(a["roles"]["accent"],rgba("#245f9e"),"native saved accent")
            close(a["roles"]["on-accent"],rgba("#ffffff"),"native saved action ink")
            assert a["roles"]==b["roles"]
            for scope,page in ((front,front),(canvas,editor)):
                state_check(scope,page,"Inherited color action",rgba("#245f9e"),rgba("#ffffff"),min_contrast=4.5)
                state_check(scope,page,"Preset color action",rgba("#245f9e"),rgba("#ffffff"),min_contrast=4.5)
            close(a["roles"]["background"],[255,255,255,255],"custom accent does not tint page",0)
            close(a["roles"]["surface"],[255,255,255,255],"custom accent does not tint surface",0)
            close(a["roles"]["border-strong"],natural["roles"]["border-strong"],"custom accent does not tint border")
            front.screenshot(path="wordpress-reference-colors-frontend.png",full_page=True)
            editor.screenshot(path="wordpress-reference-colors-editor.png")

            # Keep the native saved palette snapshot across profile changes.
            choose_profile("forest","light")
            canvas=reload_views()
            for scope,is_editor in ((front,False),(canvas,True)):
                close(scheme_roles(scope,is_editor)["roles"]["accent"],rgba("#245f9e"),"profile switch preserves authored light accent")
            choose_profile("forest","dark")
            canvas=reload_views()
            for scope,is_editor in ((front,False),(canvas,True)):
                close(scheme_roles(scope,is_editor)["roles"]["accent"],rgba(values["uibms-dark-accent"]),"profile switch preserves authored dark accent")
            # Additional native custom swatches must not silently become
            # framework semantic roles. Use one as a direct global link color.
            settings=saved["settings"]
            settings["color"]["palette"]["custom"]=[{"slug":"custom-independent","name":"Independent custom","color":"#193b55"}]
            editor.emulate_media(color_scheme="light")
            front.emulate_media(color_scheme="light")
            choose_profile("default","light")
            editor.goto(edit,wait_until="domcontentloaded")
            editor.wait_for_function("()=>!!wp?.apiFetch",timeout=90000)
            styles={
                "color":{"background":"#fdfdfd","text":"#242424"},
                "elements":{"link":{"color":{"text":"var(--wp--preset--color--custom-independent)"}},
                            "button":{"color":{"background":"#345b85","text":"#ffffff"}}}
            }
            save_styles(editor,record,styles,settings)
            canvas=reload_views()
            for scope,page,ed in ((front,front,False),(canvas,editor,True)):
                a=scheme_roles(scope,ed)["roles"]
                close(a["background"],rgba("#fdfdfd"),"native global background")
                close(a["text"],rgba("#242424"),"native global text")
                close(a["link"],rgba("#193b55"),"native global link")
                close(a["accent"],rgba("#245f9e"),"button style is independent of semantic accent")
                close(style(loc(scope,"semantic link","a"))["ink"],rgba("#193b55"),"rendered native link")
                state_check(scope,page,"Inherited color action",rgba("#345b85"),rgba("#ffffff"),min_contrast=4.5)
                state_check(scope,page,"Custom color action",rgba("#245f9e"),rgba("#ffffff"),min_contrast=4.5)
            # Block-type action default outranks the global element default;
            # local solid fills still own their own state derivation.
            styles["blocks"]={"core/button":{"color":{"background":"#224466","text":"#ffffff"}}}
            save_styles(editor,record,styles,settings)
            canvas=reload_views()
            for scope,page in ((front,front),(canvas,editor)):
                state_check(scope,page,"Inherited color action",rgba("#224466"),rgba("#ffffff"),min_contrast=4.5)
                state_check(scope,page,"Custom color action",rgba("#245f9e"),rgba("#ffffff"),min_contrast=4.5)
            # Native state override is independent: don't derive over it.
            styles["elements"]["button"][":hover"]={"color":{"background":"#172e46"}}
            styles["elements"]["button"][":active"]={"color":{"background":"#0e2031"}}
            save_styles(editor,record,styles,settings)
            canvas=reload_views()
            for scope,page in ((front,front),(canvas,editor)):
                state_check(scope,page,"Custom color action",rgba("#245f9e"),rgba("#ffffff"),rgba("#172e46"),rgba("#0e2031"),4.5)
            print("Native palette edits, independent role overrides, custom swatches, global/block/local action and explicit states passed.",flush=True)
            # Native reset removes theme palette snapshot and direct styles.
            save_styles(editor,record,{},original.get("settings",{}))
            choose_profile("ocean","light")
            canvas=reload_views()
            a=palette_check(front,"ocean","light")
            b=palette_check(canvas,"ocean","light",True)
            assert a["roles"]==b["roles"]
            # Forced colors and disabled controls must not receive the
            # custom author-state important rule.
            front.emulate_media(forced_colors="active")
            item=action(front,"Custom color action")
            item.focus()
            assert style(item)["outline"]!="none"
            item.hover()
            assert item.evaluate("""e=>matchMedia('(forced-colors: active)').matches""")
            front.emulate_media(forced_colors="none")
            # Native authored markup retains its original colors/classes.
            assert editor.evaluate("""()=>{
                const flat=bs=>bs.flatMap(b=>[b,...flat(b.innerBlocks||[])]);
                const blocks=wp.data.select('core/block-editor').getBlocks();
                return flat(blocks).every(b=>b.isValid!==false)&&!wp.blocks.serialize(blocks).includes('--_uibms-wp-');
            }""")
            print("Native reset, forced-colors focus, valid native serialization and scope passed.",flush=True)
        finally:
            editor.goto(edit,wait_until="domcontentloaded")
            editor.wait_for_function("()=>!!wp?.apiFetch",timeout=90000)
            save_styles(editor,record,original.get("styles",{}),original.get("settings",{}))
            choose_profile("default","auto")
    except Exception:
        editor.screenshot(path="wordpress-reference-colors-failure-editor.png")
        front.screenshot(path="wordpress-reference-colors-failure-frontend.png",full_page=True)
        raise
    finally:
        browser.close()
