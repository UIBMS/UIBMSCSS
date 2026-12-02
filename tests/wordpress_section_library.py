"""WP-14: actual installed native section library, not a separate renderer."""
from collections import Counter
from pathlib import Path
from urllib.parse import parse_qs,urlsplit
from playwright.sync_api import expect
from wordpress_native import global_styles_id,read_styles

PREFIX="uibms-reference/section-"
SOURCE=Path(__file__).resolve().parents[1]/"extensions/wordpress/theme/patterns"

def verify_section_library(editor,front,base,post,engine):
    def ready():
        editor.wait_for_function("()=>!!window.wp?.apiFetch&&!!wp.blocks?.getBlockType('core/gallery')&&!!window.UIBMSReferenceGeometryConfig",timeout=90000)
    def reopen(pid=post):
        editor.goto(f"{base}/wp-admin/post.php?post={pid}&action=edit",wait_until="domcontentloaded")
        ready()
        editor.evaluate("""()=>{for(const scope of ['core','core/edit-post','core/editor'])
            wp.data.dispatch('core/preferences').set(scope,'welcomeGuide',false);}""")
    def api(path,method="GET",data=None):
        return editor.evaluate("([path,method,data])=>wp.apiFetch({path,method,...(data===null?{}:{data})})",[path,method,data])
    def native_content(patterns,local=False):
        return editor.evaluate("""([patterns,local])=>{
            const flat=bs=>bs.flatMap(b=>[b,...flat(b.innerBlocks||[])]);
            const all=[];
            for(const p of patterns){
                const blocks=wp.blocks.parse(p.content),root=blocks[0],nodes=flat(blocks);
                if(blocks.length!==1||root.name!=='core/group'||root.attributes.tagName!=='section'||root.attributes.align!=='full')
                    throw Error('Not a native section: '+p.name);
                const invalid=nodes.filter(b=>b.isValid===false||!b.name.startsWith('core/'));
                if(invalid.length)throw Error(p.name+': '+JSON.stringify(invalid.map(b=>({name:b.name,original:b.originalContent}))));
                if(nodes.some(b=>b.attributes.ref||b.attributes.templateLock))throw Error('Locked or external reference: '+p.name);
                root.attributes.anchor='wp14-'+p.name.split('/section-')[1];
                if(local&&p.name.endsWith('services-grid'))root.attributes.uibmsContext={density:'spacious',shape:'rounded'};
                all.push(root);
            }
            const raw=wp.blocks.serialize(all);
            if(flat(wp.blocks.parse(raw)).some(b=>b.isValid===false))throw Error('Invalid native insertion');
            return raw;
        }""",[patterns,local])
    def load(page,width=1280):
        front.set_viewport_size({"width":width,"height":900})
        front.goto(page["link"],wait_until="networkidle")
    def no_overflow():
        assert front.evaluate("()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+2"),front.evaluate("()=>({scroll:document.documentElement.scrollWidth,client:document.documentElement.clientWidth})")
    reopen()
    baseline=api("/wp/v2/pages/"+str(post)+"?context=edit")["content"]["raw"]
    record=global_styles_id(editor)
    original=read_styles(editor,record)
    reading=api("/wp/v2/settings")
    page=preset=synced=None
    posts=[]
    remote=[]
    origin=urlsplit(base).netloc
    def request(req):
        url=urlsplit(req.url)
        if url.scheme in ("http","https") and url.netloc!=origin:
            remote.append(req.url)
    try:
        registered=api("/wp/v2/block-patterns/patterns")
        patterns={p["name"]:p for p in registered if p["name"].startswith(PREFIX)}
        expected={"uibms-reference/"+p.stem for p in SOURCE.glob("section-*.php")}
        assert len(expected)==49 and set(patterns)==expected,(expected-set(patterns),set(patterns)-expected)
        counts=Counter(c for p in patterns.values() for c in p["categories"])
        assert len(counts)==19 and sum(counts.values())==49,counts
        native_categories={x["name"] for x in api("/wp/v2/block-patterns/categories")}
        assert set(counts)<=native_categories,set(counts)-native_categories
        raw=native_content(list(patterns.values()))
        assert "--_uibms-wp-" not in raw and 'data-density=' not in raw
        for i in range(2):
            posts.append(api("/wp/v2/posts","POST",{"title":f"WP14 article proof {i+1}","status":"publish","content":"<p>Native section query evidence.</p>","comment_status":"closed"}))
        page=api("/wp/v2/pages","POST",{"title":"WP14 native section library proof","status":"publish","template":"uibms-sections","content":raw,"comment_status":"closed"})
        pid=page["id"]
        page_path="/wp/v2/pages/"+str(pid)
        front.on("request",request)
        load(page)
        for name in sorted(patterns):
            selector="#wp14-"+name[len(PREFIX):]
            expect(front.locator(selector)).to_have_count(1)
            assert front.locator(selector).evaluate("e=>e.tagName==='SECTION'&&e.getBoundingClientRect().height>0"),name
        no_overflow()
        for slug in ("blog-cards","blog-editorial"):
            for item in posts:
                expect(front.locator("#wp14-"+slug+" .wp-block-post-title",has_text=item["title"]["rendered"])).to_have_count(1)
        # Original local artwork is actual native media, with nonempty alt
        # and a successfully decoded intrinsic source. No remote asset loads.
        images=front.locator('main img[src*="/assets/patterns/"]')
        assert images.count()>=10,images.count()
        loaded=images.evaluate_all("""async es=>{
            await Promise.all(es.map(async e=>{e.loading='eager';await e.decode();}));
            return es.every(e=>e.naturalWidth===960&&e.naturalHeight===720&&e.alt.length>0&&new URL(e.src).origin===location.origin);
        }""")
        assert loaded,"local native images failed"
        disclosure=front.locator("#wp14-faq-disclosures details").first
        summary=disclosure.locator("summary")
        assert disclosure.get_attribute("open") is None
        summary.focus()
        front.keyboard.press("Enter")
        expect(disclosure).to_have_attribute("open","")
        front.keyboard.press("Enter")
        assert disclosure.get_attribute("open") is None
        for width,direction in ((375,"ltr"),(320,"rtl")):
            front.set_viewport_size({"width":width,"height":900})
            front.evaluate("dir=>{document.documentElement.dir=dir;document.documentElement.style.fontSize='20px'}",direction)
            no_overflow()
        assert not remote,remote
        front.remove_listener("request",request)
        # Actual editor canvas of a representative, independently saved
        # composition. The complete catalogue has already been parsed and
        # rendered on the actual frontend above.
        slugs=("hero-split","services-grid","gallery-native","testimonials-featured","faq-disclosures","cta-surface","blog-cards")
        selected=[patterns[PREFIX+slug] for slug in slugs]
        representative=native_content(selected,local=True)
        api(page_path,"POST",{"content":representative})
        load(page)
        reopen(pid)
        canvas=editor.frame_locator('iframe[name="editor-canvas"]')
        # Native Group anchors are saved HTML identifiers, not guaranteed
        # editor wrapper IDs. Resolve each authored anchor through the
        # actual loaded native block record, as in WP-12 and WP-13.
        editor.wait_for_function("""slugs=>{
            const roots=wp.data.select('core/block-editor').getBlocks();
            return slugs.every(slug=>roots.some(b=>b.name==='core/group'&&b.attributes.anchor==='wp14-'+slug));
        }""",arg=list(slugs),timeout=90000)
        ids=editor.evaluate("""slugs=>{
            const roots=wp.data.select('core/block-editor').getBlocks();
            return Object.fromEntries(slugs.map(slug=>[slug,roots.filter(b=>b.name==='core/group'&&b.attributes.anchor==='wp14-'+slug).map(b=>b.clientId)]));
        }""",list(slugs))
        for slug in slugs:
            assert len(ids[slug])==1,(slug,ids[slug])
        def section_owner(scope,slug):
            return scope.locator("#wp14-"+slug if scope is front else '[data-type="core/group"][data-block="'+ids[slug][0]+'"]')
        for slug in slugs:
            expect(section_owner(canvas,slug)).to_be_visible(timeout=90000)
            expect(section_owner(front,slug)).to_be_visible(timeout=90000)
        editor.wait_for_function("""()=>{const f=document.querySelector('iframe[name="editor-canvas"]'),d=f?.contentDocument;
            return d?.readyState==='complete'&&!!d.querySelector('.editor-styles-wrapper')&&
                !!getComputedStyle(d.querySelector('.editor-styles-wrapper')).getPropertyValue('--color-accent').trim()}""",timeout=90000)
        for scope in (front,canvas):
            owner=section_owner(scope,"services-grid")
            expect(owner).to_have_attribute("data-density","spacious")
            expect(owner).to_have_attribute("data-shape","rounded")
            s=owner.locator(".card").first.evaluate("""e=>{
                const c=getComputedStyle(e),probe=e.ownerDocument.createElement('span');
                probe.style.cssText='position:absolute;visibility:hidden;padding-inline-start:var(--space);';
                e.append(probe);const space=parseFloat(getComputedStyle(probe).paddingInlineStart);probe.remove();
                return {radius:parseFloat(c.borderTopLeftRadius),border:parseFloat(c.borderInlineStartWidth),
                    start:parseFloat(c.paddingInlineStart),end:parseFloat(c.paddingInlineEnd),space};
            }""")
            assert abs(s["start"]-max(s["space"],s["radius"]-s["border"]))<=1.5,s
            assert abs(s["start"]-s["end"])<=1.5,s
        assert editor.evaluate("""()=>{const f=bs=>bs.flatMap(b=>[b,...f(b.innerBlocks||[])]);return f(wp.data.select('core/block-editor').getBlocks()).every(b=>b.isValid!==false)}""")
        # Save an actual native unsynced pattern, copy and edit its heading;
        # the source registered pattern and native user record stay unchanged.
        source=patterns[PREFIX+"hero-centered"]["content"]
        preset=api("/wp/v2/blocks","POST",{"title":"WP14 unsynced proof","status":"publish","content":source,"meta":{"wp_pattern_sync_status":"unsynced"}})
        assert preset["wp_pattern_sync_status"]=="unsynced"
        copied=editor.evaluate("""raw=>{const b=wp.blocks.parse(raw),root=b[0];root.innerBlocks.find(x=>x.name==='core/heading').attributes.content='WP14 independently edited section';return wp.blocks.serialize(b)}""",source)
        api(page_path,"POST",{"content":copied})
        load(page)
        expect(front.get_by_role("heading",name="WP14 independently edited section")).to_be_visible()
        assert api("/wp/v2/blocks/"+str(preset["id"])+"?context=edit")["content"]["raw"]==source
        # The existing native synced-pattern storage is also available.
        synced=api("/wp/v2/blocks","POST",{"title":"WP14 synced proof","status":"publish","content":source})
        api(page_path,"POST",{"content":'<!-- wp:block {"ref":'+str(synced["id"])+'} /-->'})
        load(page)
        expect(front.get_by_role("heading",name="Make room for your next idea")).to_be_visible()
        api("/wp/v2/blocks/"+str(synced["id"]),"POST",{"content":copied})
        load(page)
        expect(front.get_by_role("heading",name="WP14 independently edited section")).to_be_visible()
        # The actual native preview destination uses the current p route
        # and categoryId; it does not duplicate the pattern-management UI.
        editor.goto(base+"/wp-admin/themes.php?page=uibms-reference-appearance&uibms-panel=section-library")
        expect(editor.locator("#uibms-builder-section-library")).to_be_visible()
        for category,count in counts.items():
            row=editor.locator('[data-uibms-section-category="'+category+'"]')
            expect(row).to_have_count(1)
            expect(row).to_have_attribute("data-uibms-section-count",str(count))
            href=row.locator("a").get_attribute("href")
            q=parse_qs(urlsplit(href).query)
            assert q["p"]==["/pattern"] and q["categoryId"]==[category],q
        hero_url=editor.locator('[data-uibms-section-category="uibms-sections-hero"] a').get_attribute("href")
        editor.goto(hero_url,wait_until="domcontentloaded")
        expect(editor.get_by_text(patterns[PREFIX+"hero-centered"]["title"],exact=True).first).to_be_visible(timeout=90000)
        reopen()
        current={p["name"]:p for p in api("/wp/v2/block-patterns/patterns") if p["name"].startswith(PREFIX)}
        assert current[PREFIX+"hero-centered"]["content"]==source
        assert api("/wp/v2/pages/"+str(post)+"?context=edit")["content"]["raw"]==baseline
        after=read_styles(editor,record)
        assert after["styles"]==original["styles"] and after["settings"]==original["settings"]
        assert api("/wp/v2/settings")==reading
        print("PASS WP-14 49 native sections, 19 categories, actual local media and queries, native details, responsive inherited geometry, editor canvas, native preview and independent synced/unsynced patterns",engine,flush=True)
    finally:
        try: front.remove_listener("request",request)
        except Exception: pass
        reopen()
        if page: api("/wp/v2/pages/"+str(page["id"])+"?force=true","DELETE")
        if preset: api("/wp/v2/blocks/"+str(preset["id"])+"?force=true","DELETE")
        if synced: api("/wp/v2/blocks/"+str(synced["id"])+"?force=true","DELETE")
        for item in posts: api("/wp/v2/posts/"+str(item["id"])+"?force=true","DELETE")
        front.set_viewport_size({"width":1280,"height":900})
        front.goto(base+"/",wait_until="networkidle")
