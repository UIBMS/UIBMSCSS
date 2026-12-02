"""WP-11 installed native single-post editorial composition and related queries."""
from urllib.parse import parse_qs,urlsplit,urlencode
from playwright.sync_api import expect

THEME="uibms-reference"
ARTICLE="main > article.wp-block-group"
INTRO=ARTICLE+" > header.wp-block-group"
RELATED="main .uibms-related-posts"
CARD=RELATED+" .wp-block-post-template > li > article.card"

def verify_single_posts(editor,front,base,post,engine):
    def ready():
        editor.wait_for_function("()=>!!window.wp?.apiFetch&&!!wp?.blocks?.getBlockType('core/post-template')",timeout=90000)
    def reopen():
        editor.goto(f"{base}/wp-admin/post.php?post={post}&action=edit",wait_until="domcontentloaded")
        ready()
    def api(path,method="GET",data=None):
        return editor.evaluate("([path,method,data])=>wp.apiFetch({path,method,...(data===null?{}:{data})})",[path,method,data])
    def ppath(item):
        return "/wp/v2/posts/"+str(item["id"])
    def load(item,width=1680):
        front.set_viewport_size({"width":width,"height":900})
        front.goto(item["link"],wait_until="networkidle")
        expect(front.locator(INTRO+" > h1.wp-block-post-title")).to_have_text(item["title"]["rendered"],timeout=90000)
        expect(front.locator("main h1")).to_have_count(1)
        assert front.evaluate("()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+2"),"single post overflow"
    def bounds(locator):
        return locator.evaluate("e=>{const r=e.getBoundingClientRect();return {x:r.x,right:r.right,w:r.width,h:r.height,y:r.y,bottom:r.bottom}}")
    def near(a,b,label,tol=2):
        assert abs(a-b)<=tol,(label,a,b)
    reopen()
    baseline=api("/wp/v2/pages/"+str(post)+"?context=edit")["content"]["raw"]
    factory=api("/wp/v2/templates/"+THEME+"//single?context=edit")["content"]["raw"]
    category=other_category=tag=media=comment=custom=None
    posts=[]
    try:
        patterns={p["name"]:p for p in api("/wp/v2/block-patterns/patterns") if p["name"].startswith(THEME+"/single-post-")}
        names=("heading","discussion","related")
        assert set(patterns)=={THEME+"/single-post-"+name for name in names},list(patterns)
        for pattern in patterns.values():
            valid=editor.evaluate("""raw=>{const f=bs=>bs.flatMap(b=>[b,...f(b.innerBlocks||[])]);return f(wp.blocks.parse(raw)).every(b=>b.isValid!==false)}""",pattern["content"])
            assert valid,pattern["name"]
        category=api("/wp/v2/categories","POST",{"name":"WP11 shared category","slug":"wp11-shared-category"})
        other_category=api("/wp/v2/categories","POST",{"name":"WP11 other category","slug":"wp11-other-category"})
        tag=api("/wp/v2/tags","POST",{"name":"WP11 article tag","slug":"wp11-article-tag"})
        media=editor.evaluate("""async()=>{
            const c=document.createElement('canvas');c.width=240;c.height=180;
            c.getContext('2d').fillRect(0,0,240,180);
            const blob=await new Promise(r=>c.toBlob(r,'image/png'));
            const body=new FormData();body.append('file',blob,'wp11-original.png');
            return wp.apiFetch({path:'/wp/v2/media',method:'POST',body});
        }""")
        api("/wp/v2/media/"+str(media["id"]),"POST",{"alt_text":"WP11 original ratio image"})
        raw=editor.evaluate("""()=>{
            const b=(name,a={},kids=[])=>wp.blocks.createBlock('core/'+name,a,kids);
            return wp.blocks.serialize([
                b('paragraph',{content:'WP11 ordinary reading content.'}),
                b('group',{align:'wide',anchor:'wp11-wide',layout:{type:'constrained'}},[b('paragraph',{content:'WP11 wide block.'})]),
                b('group',{align:'full',anchor:'wp11-full',layout:{type:'constrained'}},[b('paragraph',{content:'WP11 full block.'})]),
                b('code',{content:'native technical content '+ 'long-token-'.repeat(30)})
            ]);
        }""")
        for i in range(4):
            item=api("/wp/v2/posts","POST",{"title":f"WP11 editorial proof {i+1}","status":"publish",
                "date":f"2025-03-{i+1:02d}T12:00:00","content":raw,
                "categories":[category["id"] if i!=3 else other_category["id"]],
                "tags":[tag["id"]] if i==1 else [],
                "featured_media":media["id"] if i==1 else 0,
                "comment_status":"open" if i==1 else "closed"})
            posts.append(item)
        target=posts[1]
        load(target)
        expect(front.locator(ARTICLE+" .taxonomy-category")).to_contain_text(category["name"])
        expect(front.locator(ARTICLE+" .taxonomy-post_tag")).to_contain_text(tag["name"])
        expect(front.locator(ARTICLE+" .wp-block-post-author-name")).to_be_visible()
        expect(front.locator(ARTICLE+" .wp-block-post-date time")).to_be_visible()
        assert front.locator(ARTICLE+" .wp-block-post-excerpt,"+ARTICLE+" .wp-block-avatar,"+ARTICLE+" .wp-block-post-author-biography").count()==0
        assert front.locator(RELATED).count()==0
        expect(front.get_by_role("navigation",name="Adjacent articles")).to_have_count(1)
        expect(front.locator("main .post-navigation-link-previous a")).to_have_count(1)
        expect(front.locator("main .post-navigation-link-next a")).to_have_count(1)
        expect(front.locator("main .wp-block-post-comments-form form")).to_be_visible()
        image=front.locator(ARTICLE+" > .wp-block-post-featured-image img")
        expect(image).to_have_attribute("alt","WP11 original ratio image")
        actual=image.evaluate("""e=>{const r=e.getBoundingClientRect();return {ratio:r.width/r.height,fit:getComputedStyle(e).objectFit,loaded:e.complete&&e.naturalWidth>0}}""")
        assert actual["loaded"] and abs(actual["ratio"]-4/3)<0.04 and actual["fit"]=="contain",actual
        # Native content, wide and full rails remain independent.
        prose=bounds(front.locator(ARTICLE+" .wp-block-post-content > p").first)
        wide=bounds(front.locator("#wp11-wide"))
        full=bounds(front.locator("#wp11-full"))
        shell=bounds(front.locator(".wp-site-blocks"))
        expected=front.locator("body").evaluate("""e=>{
            const p=e.ownerDocument.createElement('span');
            p.style.cssText='position:absolute;visibility:hidden;inline-size:70ch;box-sizing:content-box;padding:0;border:0;font:inherit;';
            e.append(p);const w=p.getBoundingClientRect().width;p.remove();return w;
        }""")
        near(prose["w"],expected,"native 70ch rail")
        intro=front.locator(INTRO)
        title=intro.locator("h1.wp-block-post-title")
        category_line=intro.locator(".taxonomy-category")
        byline=intro.locator(".wp-block-group.is-layout-flex")
        expect(intro).to_have_count(1)
        near(bounds(intro)["x"],prose["x"],"article heading uses prose rail")
        near(bounds(intro)["w"],prose["w"],"article heading width")
        assert bounds(category_line)["bottom"]<=bounds(title)["y"]+2,"category must precede title"
        assert bounds(title)["bottom"]<=bounds(byline)["y"]+2,"byline must follow title"
        assert bounds(byline)["bottom"]<=bounds(image)["y"]+2,"image must follow article introduction"
        metadata=byline.evaluate("""e=>({actual:parseFloat(getComputedStyle(e).fontSize),
            base:parseFloat(getComputedStyle(e.parentElement).fontSize)})""")
        near(metadata["actual"],metadata["base"]*.875,"shared small-text byline relationship",1)
        near(wide["w"],bounds(front.locator(ARTICLE+" > .wp-block-post-featured-image"))["w"],"shared wide rail")
        near(full["x"],shell["x"],"full logical start")
        near(full["right"],shell["right"],"full logical end")
        assert prose["w"]<wide["w"]<full["w"],(prose,wide,full)
        for width,direction in ((375,"ltr"),(320,"rtl")):
            load(target,width)
            front.evaluate("dir=>{document.documentElement.dir=dir;document.documentElement.style.fontSize='20px'}",direction)
            assert front.evaluate("()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+2")
        load(posts[0])
        assert front.locator(ARTICLE+" > .wp-block-post-featured-image,"+ARTICLE+" .taxonomy-post_tag,main .wp-block-comments").count()==0
        comment=api("/wp/v2/comments","POST",{"post":target["id"],"content":"WP11 existing approved comment","status":"approve"})
        api(ppath(target),"POST",{"comment_status":"closed"})
        load(target)
        expect(front.locator("main .wp-block-comment-content")).to_contain_text("WP11 existing approved comment")
        assert front.locator("main .wp-block-post-comments-form form").count()==0
        saved=api(ppath(target),"POST",{"template":"uibms-post-text"})
        assert saved["template"]=="uibms-post-text",saved
        load(target)
        assert front.locator(ARTICLE+" > .wp-block-post-featured-image").count()==0
        load(posts[0])
        assert api(ppath(posts[0])+"?context=edit")["template"]==posts[0]["template"]
        api(ppath(target),"POST",{"template":""})
        load(target)
        expect(image).to_have_count(1)
        related=patterns[THEME+"/single-post-related"]["content"]
        modified=factory.replace("</main>",related+"\n</main>",1)
        assert modified.count("uibmsRelated")==1
        custom=api("/wp/v2/templates","POST",{"slug":"single-post-"+target["slug"],"title":"WP11 related proof","theme":THEME,"content":modified})
        template_path="/wp/v2/templates/"+THEME+"//"+custom["slug"]
        load(target)
        expect(front.locator(CARD)).to_have_count(2,timeout=90000)
        titles=front.locator(CARD+" .wp-block-post-title").all_text_contents()
        assert titles==[posts[2]["title"]["rendered"],posts[0]["title"]["rendered"]],titles
        assert len(titles)==len(set(titles))
        load(posts[2])
        assert front.locator(RELATED).count()==0
        api(ppath(target),"POST",{"categories":[other_category["id"]]})
        load(target)
        expect(front.locator(CARD)).to_have_count(1)
        assert front.locator(CARD+" .wp-block-post-title").inner_text()==posts[3]["title"]["rendered"]
        api(ppath(posts[3]),"POST",{"categories":[category["id"]]})
        load(target)
        assert front.locator(RELATED).count()==0
        api(ppath(target),"POST",{"categories":[category["id"]]})
        api(ppath(posts[3]),"POST",{"categories":[other_category["id"]]})
        load(target)
        front.emulate_media(media="print")
        expect(front.locator(ARTICLE)).to_be_visible()
        expect(front.locator("header.wp-block-template-part")).to_be_hidden()
        expect(front.locator("footer.wp-block-template-part")).to_be_hidden()
        expect(front.locator(RELATED)).to_be_hidden()
        expect(front.locator("main .wp-block-comments")).to_be_hidden()
        front.emulate_media(media="screen")
        editor.goto(base+"/wp-admin/site-editor.php?"+urlencode({"postId":THEME+"//"+custom["slug"],"postType":"wp_template","canvas":"edit"}),wait_until="domcontentloaded")
        ready()
        editor.evaluate("()=>['welcomeGuide','welcomeGuideStyles','welcomeGuidePage','welcomeGuideTemplate'].forEach(k=>wp.data.dispatch('core/preferences').set('core/edit-site',k,false))")
        canvas=editor.frame_locator('iframe[name="editor-canvas"]')
        expect(canvas.locator("article.wp-block-group").filter(has=canvas.locator(".wp-block-post-content"))).to_be_visible(timeout=90000)
        expect(canvas.locator("article.wp-block-group .wp-block-post-content")).to_be_visible(timeout=90000)
        expect(canvas.locator(".uibms-related-posts .wp-block-post-template")).to_be_visible(timeout=90000)
        editor.wait_for_function("""()=>{const f=document.querySelector('iframe[name="editor-canvas"]'),d=f?.contentDocument;
            return d?.readyState==='complete'&&!!d.querySelector('.editor-styles-wrapper')&&
                !!getComputedStyle(d.querySelector('.editor-styles-wrapper')).getPropertyValue('--color-accent').trim()}""",timeout=90000)
        editor.wait_for_function("()=>wp.data.select('core/block-editor').getBlocks().length>0",timeout=90000)
        invalid=editor.evaluate("""()=>{const f=bs=>bs.flatMap(b=>[b,...f(b.innerBlocks||[])]);return f(wp.data.select('core/block-editor').getBlocks()).filter(b=>b.isValid===false).map(b=>b.name)}""")
        assert not invalid,invalid
        reopen()
        assert api(template_path+"?context=edit")["content"]["raw"]==modified
        assert api("/wp/v2/templates/"+THEME+"//single?context=edit")["content"]["raw"]==factory
        editor.goto(base+"/wp-admin/themes.php?page=uibms-reference-appearance&uibms-panel=single-posts")
        expect(editor.locator("#uibms-builder-single-posts")).to_be_visible()
        for name in names:
            expect(editor.locator('[data-uibms-single-pattern="'+THEME+'/single-post-'+name+'"]')).to_have_count(1)
        for slug in ("single","uibms-post-text",custom["slug"]):
            link=editor.locator('a[data-uibms-single-template="'+slug+'"]')
            expect(link).to_have_count(1)
            q=parse_qs(urlsplit(link.get_attribute("href")).query)
            assert q["postType"]==["wp_template"] and q["postId"]==[THEME+"//"+slug],q
        reopen()
        assert api("/wp/v2/pages/"+str(post)+"?context=edit")["content"]["raw"]==baseline
        for item in posts:
            assert api(ppath(item)+"?context=edit")["content"]["raw"]==raw
        print("PASS WP-11 native editorial, original featured ratio, wide/full rails, comments, adjacent links, optional related exclusion, native assignment, print and editor canvas",engine,flush=True)
    finally:
        front.emulate_media(media="screen")
        reopen()
        if custom: api("/wp/v2/templates/"+THEME+"//"+custom["slug"]+"?force=true","DELETE")
        if comment: api("/wp/v2/comments/"+str(comment["id"])+"?force=true","DELETE")
        for item in posts: api(ppath(item)+"?force=true","DELETE")
        if media: api("/wp/v2/media/"+str(media["id"])+"?force=true","DELETE")
        if tag: api("/wp/v2/tags/"+str(tag["id"])+"?force=true","DELETE")
        if category: api("/wp/v2/categories/"+str(category["id"])+"?force=true","DELETE")
        if other_category: api("/wp/v2/categories/"+str(other_category["id"])+"?force=true","DELETE")
        front.set_viewport_size({"width":1280,"height":900})
        front.goto(base+"/",wait_until="networkidle")
