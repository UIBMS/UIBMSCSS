"""WP-09 actual native repeating post cards and copied user patterns.

Use disposable REST records and actual installed browser canvases. No
synthetic card DOM, custom query or production content modifications.
"""
from urllib.parse import parse_qs,urlsplit
from playwright.sync_api import expect

CLASSIC="uibms-reference/post-card-classic"
COMPACT="uibms-reference/post-card-compact"
CARD="main .wp-block-post-template > li > article.wp-block-group.card"
GEOMETRY=r"""e=>{
    const c=getComputedStyle(e),r=e.getBoundingClientRect();
    const probe=e.ownerDocument.createElement('span');
    probe.style.cssText='position:absolute;visibility:hidden;padding-inline-start:var(--space);';
    e.append(probe);
    const space=parseFloat(getComputedStyle(probe).paddingInlineStart);
    probe.style.boxShadow='var(--shadow)';
    const expectedShadow=getComputedStyle(probe).boxShadow;
    probe.remove();
    // The None profile is a composable transparent, zero-size shadow,
    // not necessarily the keyword "none". Compare the actual shared
    // resolved shadow, its size and its alpha independently.
    const shadow=c.boxShadow;
    const color=shadow.match(/[a-z]+\([^)]*\)/i)?.[0];
    const lengths=(color?shadow.replace(color,''):shadow).match(/-?(?:\d+(?:\.\d+)?|\.\d+)px/g)||[];
    const canvas=e.ownerDocument.createElement('canvas');
    canvas.width=canvas.height=1;
    const ctx=canvas.getContext('2d',{willReadFrequently:true});
    ctx.clearRect(0,0,1,1);
    if(color){ctx.fillStyle=color;ctx.fillRect(0,0,1,1);}
    const shadowAlpha=ctx.getImageData(0,0,1,1).data[3];
    return {radius:parseFloat(c.borderTopLeftRadius),border:parseFloat(c.borderInlineStartWidth),
        rail:parseFloat(c.paddingInlineStart),end:parseFloat(c.paddingInlineEnd),
        space,width:r.width,shadow,expectedShadow,shadowAlpha,
        shadowScale:parseFloat(c.getPropertyValue('--_uibms-shadow-scale')),
        shadowLengths:lengths.map(parseFloat)};
}"""

def verify_post_cards(editor,front,base,post,engine):
    edit=f"{base}/wp-admin/post.php?post={post}&action=edit"
    def ready():
        editor.wait_for_function("()=>!!window.wp?.apiFetch&&!!wp?.blocks?.getBlockType('core/post-template')",timeout=90000)
    def reopen():
        editor.goto(edit,wait_until="domcontentloaded")
        ready()
    def api(path,method="GET",data=None):
        return editor.evaluate("([path,method,data])=>wp.apiFetch({path,method,...(data===null?{}:{data})})",[path,method,data])
    def near(a,b,label):
        assert abs(a-b)<=1.5,(label,a,b)
    def card_geometry(card,radius=None,border=None):
        s=card.evaluate(GEOMETRY)
        if radius is not None: near(s["radius"],radius,"native card radius")
        if border is not None: near(s["border"],border,"native card border")
        near(s["rail"],max(s["space"],s["radius"]-s["border"]),"shared tangent rail")
        near(s["end"],s["rail"],"logical rails")
        return s
    def overflow():
        assert front.evaluate("()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+2"),"card document overflow"
    def card_for(label):
        c=front.locator(CARD).filter(has=front.locator("h2.wp-block-post-title",has_text=label))
        expect(c).to_have_count(1,timeout=90000)
        return c
    def check_fields(c,label,link):
        expect(c.locator("h2.wp-block-post-title > a")).to_have_text(label)
        expect(c.locator("h2.wp-block-post-title > a")).to_have_attribute("href",link)
        expect(c.locator(".taxonomy-category")).to_contain_text("WP09 proof category")
        expect(c.locator(".wp-block-post-author-name")).to_be_visible()
        expect(c.locator(".wp-block-post-date time")).to_be_visible()
        more=c.locator("a.wp-block-read-more")
        expect(more).to_have_attribute("href",link)
        assert not more.evaluate("e=>e.classList.contains('wp-element-button')||e.getAttribute('role')==='button'")
        assert c.locator("a a").count()==0
    reopen()
    baseline=api("/wp/v2/pages/"+str(post)+"?context=edit")["content"]["raw"]
    category=tag=media=custom=page=None
    posts=[]
    try:
        # Native REST exposes the actual registered theme patterns. Parse
        # through Gutenberg, not a test-specific HTML template generator.
        registered=api("/wp/v2/block-patterns/patterns")
        patterns={p["name"]:p for p in registered if p["name"] in (CLASSIC,COMPACT)}
        assert set(patterns)=={CLASSIC,COMPACT},list(patterns)
        for slug in (CLASSIC,COMPACT):
            checked=editor.evaluate("""raw=>{
                const bs=wp.blocks.parse(raw),flat=x=>x.flatMap(b=>[b,...flat(b.innerBlocks||[])]);
                return {valid:flat(bs).every(b=>b.isValid!==false),count:bs.length,
                    owner:bs[0]?.name,attrs:bs[0]?.attributes,names:flat(bs).map(b=>b.name)};
            }""",patterns[slug]["content"])
            assert checked["valid"] and checked["count"]==1 and checked["owner"]=="core/group",checked
            assert checked["attrs"]["className"]=="card" and checked["attrs"]["tagName"]=="article"
            assert "core/query" not in checked["names"] and "core/post-template" not in checked["names"]
        category=api("/wp/v2/categories","POST",{"name":"WP09 proof category","slug":"wp09-proof-category"})
        tag=api("/wp/v2/tags","POST",{"name":"WP09 optional tag","slug":"wp09-optional-tag"})
        # Local PNG fixture via the native media REST route. No external
        # assets or production records; original image is not 16:9.
        media=editor.evaluate("""async()=>{
            const canvas=document.createElement('canvas');
            canvas.width=240;canvas.height=180;
            const ctx=canvas.getContext('2d');
            ctx.fillStyle='#445566';ctx.fillRect(0,0,240,180);
            ctx.fillStyle='#ddeeff';ctx.fillRect(0,0,120,180);
            const blob=await new Promise(r=>canvas.toBlob(r,'image/png'));
            const body=new FormData();body.append('file',blob,'wp09-card-proof.png');
            return wp.apiFetch({path:'/wp/v2/media',method:'POST',body});
        }""")
        api("/wp/v2/media/"+str(media["id"]),"POST",{"alt_text":"WP09 native featured image"})
        for image in (True,False):
            label="WP09 Card proof "+("with image" if image else "without image")
            item=api("/wp/v2/posts","POST",{"title":label,"status":"publish",
                "content":"<!-- wp:paragraph -->\n<p>Native WP09 post body.</p>\n<!-- /wp:paragraph -->",
                "excerpt":"Native WP09 excerpt "+("with image" if image else "without image"),
                "categories":[category["id"]],"tags":[tag["id"]] if image else [],
                "featured_media":media["id"] if image else 0})
            posts.append(item)
        category_url=base+"/?cat="+str(category["id"])
        front.set_viewport_size({"width":1280,"height":900})
        for url in (category_url,base+"/?s=WP09+Card+proof"):
            front.goto(url,wait_until="networkidle")
            expect(front.locator(CARD)).to_have_count(2,timeout=90000)
            for item in posts:
                label=item["title"]["rendered"]
                c=card_for(label)
                check_fields(c,label,item["link"])
                expect(c.locator(".wp-block-post-excerpt")).to_contain_text("Native WP09 excerpt")
                assert not c.locator(".taxonomy-post_tag").count()
                s=card_geometry(c)
                assert s["shadowScale"]==0 and s["shadow"]==s["expectedShadow"],s
                assert s["shadowAlpha"]==0 and all(v==0 for v in s["shadowLengths"]),s
                assert s["shadow"]=="none" or len(s["shadowLengths"])>=3,s
            pictured=card_for(posts[0]["title"]["rendered"])
            absent=card_for(posts[1]["title"]["rendered"])
            # Positive control: elevation remains an independent contextual
            # profile, not a hardcoded none or geometry change.
            before=card_geometry(pictured)
            pictured.evaluate("e=>e.dataset.shadow='strong'")
            lifted=card_geometry(pictured)
            assert lifted["shadowScale"]>0 and lifted["shadow"]==lifted["expectedShadow"],lifted
            assert lifted["shadowAlpha"]>0 and any(v>0 for v in lifted["shadowLengths"]),lifted
            for key in ("radius","border","rail","end","width"):
                near(lifted[key],before[key],"shadow-independent "+key)
            pictured.evaluate("e=>delete e.dataset.shadow")
            img=pictured.locator(".wp-block-post-featured-image img")
            expect(img).to_have_count(1)
            expect(img).to_have_attribute("alt","WP09 native featured image")
            actual=img.evaluate("""e=>{const r=e.getBoundingClientRect();return {
                ratio:r.width/r.height,fit:getComputedStyle(e).objectFit,loaded:e.complete&&e.naturalWidth>0}}""")
            assert actual["loaded"] and abs(actual["ratio"]-16/9)<0.04 and actual["fit"]=="cover",actual
            assert absent.locator(".wp-block-post-featured-image").count()==0
            overflow()
        # Real profile contexts on the unchanged native archive, including
        # narrow large-text RTL. These are emulations, not actual devices.
        for width,direction,density,shape,font in ((375,"ltr","compact","soft",16),(320,"rtl","spacious","organic",20)):
            front.set_viewport_size({"width":width,"height":900})
            front.goto(category_url,wait_until="networkidle")
            front.evaluate("""([direction,density,shape,font])=>{
                const e=document.documentElement;
                e.dir=direction;e.dataset.density=density;e.dataset.shape=shape;e.style.fontSize=font+'px';
            }""",[direction,density,shape,font])
            for c in front.locator(CARD).all():
                card_geometry(c)
            overflow()

        # Author reorders native fields, removes image/excerpt, adds optional
        # tags and chooses a local radius/width. Save as a native user
        # unsynced pattern, then insert a copy into another native Query Loop.
        edited=editor.evaluate("""raw=>{
            const bs=wp.blocks.parse(raw),g=bs[0],kids=g.innerBlocks;
            const title=kids.find(b=>b.name==='core/post-title');
            g.innerBlocks=[title,...kids.filter(b=>!['core/post-title','core/post-featured-image','core/post-excerpt'].includes(b.name)),
                wp.blocks.createBlock('core/post-terms',{term:'post_tag'})];
            g.attributes={...g.attributes,style:{border:{radius:'40px',width:'3px',style:'solid'}}};
            return wp.blocks.serialize(bs);
        }""",patterns[CLASSIC]["content"])
        custom=api("/wp/v2/blocks","POST",{"title":"WP09 user post card proof","status":"publish",
            "content":edited,"meta":{"wp_pattern_sync_status":"unsynced"}})
        assert custom["wp_pattern_sync_status"]=="unsynced",custom
        native_pattern=api("/wp/v2/blocks/"+str(custom["id"])+"?context=edit")
        assert native_pattern["content"]["raw"]==edited
        def collection(raw):
            return editor.evaluate("""([raw,cat])=>{
                const b=(name,a={},kids=[])=>wp.blocks.createBlock('core/'+name,a,kids);
                return wp.blocks.serialize([b('query',{queryId:9,query:{inherit:false,postType:'post',
                    perPage:2,offset:0,order:'desc',orderBy:'date',taxQuery:{category:[cat]}}},
                    [b('post-template',{},wp.blocks.parse(raw))])]);
            }""",[raw,category["id"]])
        saved=collection(native_pattern["content"]["raw"])
        page=api("/wp/v2/pages","POST",{"title":"WP09 copied card collection","status":"publish","content":saved})
        page_path="/wp/v2/pages/"+str(page["id"])
        page_url=base+"/?page_id="+str(page["id"])
        front.set_viewport_size({"width":1280,"height":900})
        front.goto(page_url,wait_until="networkidle")
        expect(front.locator(CARD)).to_have_count(2,timeout=90000)
        for item in posts:
            c=card_for(item["title"]["rendered"])
            check_fields(c,item["title"]["rendered"],item["link"])
            assert c.locator(":scope > :first-child").evaluate("e=>e.matches('h2.wp-block-post-title')")
            assert c.locator(".wp-block-post-featured-image,.wp-block-post-excerpt").count()==0
            card_geometry(c,40,3)
        expect(card_for(posts[0]["title"]["rendered"]).locator(".taxonomy-post_tag")).to_contain_text("WP09 optional tag")
        assert card_for(posts[1]["title"]["rendered"]).locator(".taxonomy-post_tag").count()==0
        # Real editor canvas uses the same native card markup and geometry.
        editor.goto(f"{base}/wp-admin/post.php?post={page['id']}&action=edit",wait_until="domcontentloaded")
        ready()
        editor.evaluate("""()=>['core','core/edit-post','core/editor'].forEach(s=>wp.data.dispatch('core/preferences').set(s,'welcomeGuide',false))""")
        canvas=editor.frame_locator('iframe[name="editor-canvas"]')
        preview=canvas.locator(".wp-block-group.card").first
        expect(preview).to_be_visible(timeout=90000)
        editor.wait_for_function("""()=>{const f=document.querySelector('iframe[name="editor-canvas"]'),d=f?.contentDocument;
            return d?.readyState==='complete'&&!!d.querySelector('.editor-styles-wrapper')&&
                !!getComputedStyle(d.querySelector('.editor-styles-wrapper')).getPropertyValue('--color-accent').trim()}""",timeout=90000)
        card_geometry(preview,40,3)
        assert not editor.locator("body").evaluate("e=>!!getComputedStyle(e).getPropertyValue('--color-accent').trim()")
        editor.wait_for_function("()=>wp.data.select('core/block-editor').getBlocks().length>0",timeout=90000)
        invalid=editor.evaluate("""()=>{const f=bs=>bs.flatMap(b=>[b,...f(b.innerBlocks||[])]);
            return f(wp.data.select('core/block-editor').getBlocks()).filter(b=>b.isValid===false).map(b=>b.name)}""")
        assert not invalid,invalid
        reopen()
        # Explicit zero is an independent native padding choice; a copied
        # composition can reset without mutating its source pattern.
        zero=editor.evaluate("""raw=>{
            const bs=wp.blocks.parse(raw),g=bs[0];
            g.attributes.style={...g.attributes.style,spacing:{padding:{top:'0px',bottom:'0px',left:'0px',right:'0px'}}};
            return wp.blocks.serialize(bs);
        }""",edited)
        api(page_path,"POST",{"content":collection(zero)})
        front.goto(page_url,wait_until="networkidle")
        for c in front.locator(CARD).all():
            s=c.evaluate(GEOMETRY)
            near(s["rail"],0,"explicit zero remains native")
            near(s["end"],0,"explicit zero end remains native")
        api(page_path,"POST",{"content":saved})
        assert api(page_path+"?context=edit")["content"]["raw"]==saved
        assert api("/wp/v2/blocks/"+str(custom["id"])+"?context=edit")["content"]["raw"]==edited
        editor.goto(base+"/wp-admin/themes.php?page=uibms-reference-appearance&uibms-panel=post-cards")
        expect(editor.locator("#uibms-builder-post-cards")).to_be_visible()
        for slug in (CLASSIC,COMPACT):
            expect(editor.locator('[data-uibms-card-pattern="'+slug+'"]')).to_have_count(1)
        for slug in ("home","archive","search","index"):
            link=editor.locator('a[data-uibms-card-template="'+slug+'"]')
            expect(link).to_have_count(1)
            q=parse_qs(urlsplit(link.get_attribute("href")).query)
            assert q["postType"]==["wp_template"] and q["postId"]==["uibms-reference//"+slug],q
        reopen()
        assert api("/wp/v2/pages/"+str(post)+"?context=edit")["content"]["raw"]==baseline
        for item in posts:
            assert api("/wp/v2/posts/"+str(item["id"])+"?context=edit")["content"]["raw"]==item["content"]["raw"]
        print("PASS WP-09 native repeating cards, featured/missing image, 16:9 cover, dynamic fields, shared rail, custom native pattern, actual editor canvas and independent content",engine,flush=True)
    finally:
        reopen()
        if page: api("/wp/v2/pages/"+str(page["id"])+"?force=true","DELETE")
        if custom: api("/wp/v2/blocks/"+str(custom["id"])+"?force=true","DELETE")
        for item in posts: api("/wp/v2/posts/"+str(item["id"])+"?force=true","DELETE")
        if media: api("/wp/v2/media/"+str(media["id"])+"?force=true","DELETE")
        if tag: api("/wp/v2/tags/"+str(tag["id"])+"?force=true","DELETE")
        if category: api("/wp/v2/categories/"+str(category["id"])+"?force=true","DELETE")
        front.set_viewport_size({"width":1280,"height":900})
        front.emulate_media(color_scheme="light")
        front.goto(base+"/",wait_until="networkidle")
