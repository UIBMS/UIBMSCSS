"""WP-10: installed native archive hierarchy, layout and pagination.

Use actual native templates, REST records and URL navigation; no parallel
query implementation or synthetic layout fixture.
"""
import re
from urllib.parse import parse_qs, urlsplit, urlencode
from playwright.sync_api import expect

THEME="uibms-reference"
CARD="main .wp-block-post-template > li > article.wp-block-group.card"
GRID="main .wp-block-post-template"
PREFIX=THEME+"/archive-"

def verify_archives(editor,front,base,post,engine):
    def ready():
        editor.wait_for_function("()=>!!window.wp?.apiFetch&&!!wp?.blocks?.getBlockType('core/post-template')",timeout=90000)
    def reopen():
        editor.goto(f"{base}/wp-admin/post.php?post={post}&action=edit",wait_until="domcontentloaded")
        ready()
    def api(path,method="GET",data=None):
        return editor.evaluate("([path,method,data])=>wp.apiFetch({path,method,...(data===null?{}:{data})})",[path,method,data])
    def href(path,params):
        return base+path+"?"+urlencode(params)
    def titles(page):
        return page.locator(CARD+" h2.wp-block-post-title").all_text_contents()
    def load(url,width=1440,page=front):
        page.set_viewport_size({"width":width,"height":900})
        page.goto(url,wait_until="networkidle")
        assert page.evaluate("()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+2"),"archive overflow"
    def collection_bounds(scope,selector=GRID):
        return scope.locator(selector).evaluate("""e=>{
            const c=getComputedStyle(e),r=e.getBoundingClientRect();
            const items=[...e.children].filter(x=>x.matches('li')&&getComputedStyle(x).display!=='none');
            return {display:c.display,tracks:c.gridTemplateColumns.trim().split(/\\s+/),
                width:r.width,items:items.map(x=>{const b=x.getBoundingClientRect();return {x:b.x,y:b.y,w:b.width}})};
        }""")
    def check_grid(page,n):
        s=collection_bounds(page)
        assert s["display"]=="grid" and len(s["tracks"])==n,s
        assert all(x["w"]<=s["width"]+1 for x in s["items"]),s
    def check_titles(page,expected):
        expect(page.locator(CARD)).to_have_count(len(expected),timeout=90000)
        assert titles(page)==expected,(titles(page),expected)
    def create_template(slug,raw):
        return api("/wp/v2/templates","POST",{"slug":slug,"title":"WP10 native archive proof","theme":THEME,"content":raw})
    def save_template(raw):
        result=api(template_path,"POST",{"content":raw})
        assert result["content"]["raw"]==raw,result
    def get_pattern(name):
        return patterns[PREFIX+name]["content"]
    reopen()
    baseline=api("/wp/v2/pages/"+str(post)+"?context=edit")["content"]["raw"]
    original_settings=api("/wp/v2/settings")
    original_size=original_settings["posts_per_page"]
    original_archive=api("/wp/v2/templates/"+THEME+"//archive?context=edit")["content"]["raw"]
    category=tag=empty=custom=media=None
    posts=[]
    plain=None
    try:
        # A single unique native result set, independent of other fixtures.
        patterns={p["name"]:p for p in api("/wp/v2/block-patterns/patterns") if p["name"].startswith(PREFIX)}
        variants=("grid","list","horizontal","alternating","editorial","magazine","featured","filters")
        assert set(patterns)=={PREFIX+x for x in variants},list(patterns)
        for name in variants:
            result=editor.evaluate("""raw=>{
                const bs=wp.blocks.parse(raw),flat=x=>x.flatMap(b=>[b,...flat(b.innerBlocks||[])]);
                return {valid:flat(bs).every(b=>b.isValid!==false),names:flat(bs).map(b=>b.name),owner:bs[0]?.name};
            }""",get_pattern(name))
            assert result["valid"],(name,result)
            assert "core/query" not in result["names"],(name,result)
            if name!="filters":
                assert result["owner"]=="core/post-template" and result["names"].count("core/post-template")==1,(name,result)
                assert "core/post-title" in result["names"],(name,result)
            else:
                assert all(x in result["names"] for x in ("core/search","core/categories","core/tag-cloud")),result
        category=api("/wp/v2/categories","POST",{"name":"WP10 Archive proof","slug":"wp10-archive-proof","description":"WP10 native taxonomy description"})
        empty=api("/wp/v2/categories","POST",{"name":"WP10 empty archive","slug":"wp10-empty-archive"})
        tag=api("/wp/v2/tags","POST",{"name":"WP10 archive tag","slug":"wp10-archive-tag"})
        media=editor.evaluate("""async()=>{
            const canvas=document.createElement('canvas');canvas.width=240;canvas.height=180;
            const ctx=canvas.getContext('2d');ctx.fillStyle='#445566';ctx.fillRect(0,0,240,180);
            const blob=await new Promise(r=>canvas.toBlob(r,'image/png'));
            const body=new FormData();body.append('file',blob,'wp10-archive-proof.png');
            return wp.apiFetch({path:'/wp/v2/media',method:'POST',body});
        }""")
        for i in range(5):
            item=api("/wp/v2/posts","POST",{"title":f"WP10 collection proof {i+1}","status":"publish",
                "date":f"2025-02-{i+1:02d}T12:00:00",
                "content":"<!-- wp:paragraph --><p>WP10 native archive content.</p><!-- /wp:paragraph -->",
                "categories":[category["id"]],"tags":[tag["id"]],"featured_media":media["id"] if i!=2 else 0})
            posts.append(item)
        expected=[p["title"]["rendered"] for p in reversed(posts)]
        category_url=href("/",{"cat":category["id"]})
        tag_url=href("/",{"tag":tag["slug"]})
        api("/wp/v2/settings","POST",{"posts_per_page":2})
        assert api("/wp/v2/settings")["posts_per_page"]==2
        # Native numbered links work without frontend JS, preserving the
        # actual taxonomy constraints on every page and every post exactly once.
        plain=front.context.browser.new_context(java_script_enabled=False)
        visitor=plain.new_page()
        load(category_url,page=visitor)
        seen=[]
        for number in (1,2,3):
            batch=expected[2*(number-1):2*number]
            check_titles(visitor,batch)
            seen+=titles(visitor)
            expect(visitor.locator("main .wp-block-query-pagination .page-numbers[aria-current=page]")).to_have_text(str(number))
            if number<3:
                next_link=visitor.locator("main a.wp-block-query-pagination-next")
                expect(next_link).to_be_visible()
                next_link.click()
                visitor.wait_for_load_state("domcontentloaded")
            else:
                assert visitor.locator("main a.wp-block-query-pagination-next").count()==0
        assert seen==expected and len(seen)==len(set(seen)),seen
        plain.close();plain=None
        api("/wp/v2/settings","POST",{"posts_per_page":5})
        for url in (category_url,tag_url,href("/",{"m":"202502"})):
            load(url)
            check_titles(front,expected)
        load(href("/",{"s":"WP10 collection proof"}))
        check_titles(front,expected)
        load(href("/",{"author":posts[0]["author"],"cat":category["id"]}))
        check_titles(front,expected)
        load(href("/",{"cat":empty["id"]}))
        assert front.locator(CARD).count()==0
        expect(front.locator("main")).to_contain_text("No matching posts were found.")
        # Actual default grid and wide rail, in the native frontend.
        for width,columns in ((1440,3),(900,2),(375,1)):
            load(category_url,width)
            check_titles(front,expected)
            check_grid(front,columns)
            expect(front.locator("main h1")).to_contain_text(category["name"])
            expect(front.locator("main .wp-block-term-description")).to_contain_text("WP10 native taxonomy description")
            assert front.locator("main .wp-block-search,main .wp-block-categories,main .wp-block-tag-cloud").count()==0
        load(category_url,320)
        front.evaluate("""()=>{document.documentElement.dir='rtl';document.documentElement.dataset.density='spacious';document.documentElement.style.fontSize='20px'}""")
        check_grid(front,1)
        assert front.evaluate("()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+2")
        # Save a native category-specific archive template with an unsynced
        # collection preset and optional browsing pattern. The native hierarchy
        # selects it; the original fallback remains unchanged.
        def composition(name,filters=False):
            raw,count=re.subn(r"<!-- wp:post-template\b.*?<!-- /wp:post-template -->",lambda m:get_pattern(name),original_archive,flags=re.S)
            assert count==1,count
            if filters:
                raw=raw.replace('<!-- wp:query {"align":"wide","query":{"inherit":true}} -->',get_pattern("filters")+'\n<!-- wp:query {"align":"wide","query":{"inherit":true}} -->')
            return raw
        custom=create_template("category-"+category["slug"],composition("featured",True))
        template_path="/wp/v2/templates/"+THEME+"//"+custom["slug"]
        load(category_url)
        check_titles(front,expected)
        expect(front.locator("main .is-style-uibms-archive-featured")).to_have_count(1)
        s=collection_bounds(front)
        assert abs(s["items"][0]["w"]-s["width"])<=2 and s["items"][1]["w"]<s["width"],s
        expect(front.locator("main .wp-block-categories a",has_text=category["name"])).to_be_visible()
        expect(front.locator("main .wp-block-tag-cloud a",has_text=tag["name"])).to_be_visible()
        # A real no-script category link, then a real native search form.
        plain=front.context.browser.new_context(java_script_enabled=False)
        visitor=plain.new_page()
        load(category_url,page=visitor)
        visitor.locator("main .wp-block-tag-cloud a",has_text=tag["name"]).click()
        visitor.wait_for_load_state("domcontentloaded")
        check_titles(visitor,expected)
        load(category_url,page=visitor)
        visitor.locator("main .wp-block-search input[type=search]").fill("WP10 collection proof")
        visitor.locator("main .wp-block-search button[type=submit]").click()
        visitor.wait_for_load_state("domcontentloaded")
        check_titles(visitor,expected)
        plain.close();plain=None
        # All starting collections preserve exactly the inherited result set.
        for name in ("list","horizontal","alternating","editorial","magazine","grid"):
            save_template(composition(name))
            load(category_url)
            check_titles(front,expected)
            if name in ("grid","magazine"):
                check_grid(front,3)
            else:
                assert collection_bounds(front)["display"]!="grid",name
            if name=="editorial":
                assert front.locator(CARD+" .wp-block-post-featured-image").count()==0
            if name in ("horizontal","alternating"):
                assert front.locator(CARD+" .wp-block-post-featured-image").count()==4
                assert front.locator(CARD+" .wp-block-post-featured-image").first.evaluate("e=>getComputedStyle(e).cssFloat") in ("left","inline-start")
                load(category_url,375)
                assert front.locator(CARD+" .wp-block-post-featured-image").first.evaluate("e=>getComputedStyle(e).cssFloat")=="none"
        # Restore featured for real Site Editor canvas proof and confirm
        # its native saved source and the independent fallback.
        saved=composition("featured",True)
        save_template(saved)
        editor.goto(base+"/wp-admin/site-editor.php?"+urlencode({"postId":THEME+"//"+custom["slug"],"postType":"wp_template","canvas":"edit"}),wait_until="domcontentloaded")
        ready()
        canvas=editor.frame_locator('iframe[name="editor-canvas"]')
        preview=canvas.locator(".wp-block-post-template.is-style-uibms-archive-featured")
        expect(preview).to_be_visible(timeout=90000)
        editor.wait_for_function("""()=>{const f=document.querySelector('iframe[name="editor-canvas"]'),d=f?.contentDocument;
            return d?.readyState==='complete'&&!!d.querySelector('.editor-styles-wrapper')&&
                !!getComputedStyle(d.querySelector('.editor-styles-wrapper')).getPropertyValue('--color-accent').trim()}""",timeout=90000)
        assert preview.evaluate("e=>getComputedStyle(e).display")=="grid"
        editor.wait_for_function("()=>wp.data.select('core/block-editor').getBlocks().length>0",timeout=90000)
        invalid=editor.evaluate("""()=>{const f=bs=>bs.flatMap(b=>[b,...f(b.innerBlocks||[])]);return f(wp.data.select('core/block-editor').getBlocks()).filter(b=>b.isValid===false).map(b=>b.name)}""")
        assert not invalid,invalid
        reopen()
        assert api(template_path+"?context=edit")["content"]["raw"]==saved
        assert api("/wp/v2/templates/"+THEME+"//archive?context=edit")["content"]["raw"]==original_archive
        editor.goto(base+"/wp-admin/themes.php?page=uibms-reference-appearance&uibms-panel=archives")
        expect(editor.locator("#uibms-builder-archives")).to_be_visible()
        for name in variants:
            expect(editor.locator('[data-uibms-archive-pattern="'+PREFIX+name+'"]')).to_have_count(1)
        template_routes={}
        for slug in ("home","index","archive","search",custom["slug"]):
            link=editor.locator('a[data-uibms-archive-template="'+slug+'"]')
            expect(link).to_have_count(1)
            q=parse_qs(urlsplit(link.get_attribute("href")).query)
            assert q["postType"]==["wp_template"] and q["postId"]==[THEME+"//"+slug],q
            template_routes[slug]=q
        # The two catalogues now live in separate lazy-loaded panels.
        # Prove the same actual native routes across a real AJAX navigation.
        editor.evaluate("()=>window.__wp10CatalogueDocument=true")
        editor.locator('nav a[data-panel="post-cards"]').click()
        expect(editor.locator("#uibms-builder-post-cards")).to_be_visible(timeout=90000)
        expect(editor.locator("#uibms-builder-archives")).to_have_count(0)
        assert editor.evaluate("()=>window.__wp10CatalogueDocument===true")
        for slug,q in template_routes.items():
            card=editor.locator('a[data-uibms-card-template="'+slug+'"]')
            expect(card).to_have_count(1)
            assert parse_qs(urlsplit(card.get_attribute('href')).query)==q,(slug,q)
        reopen()
        assert api("/wp/v2/pages/"+str(post)+"?context=edit")["content"]["raw"]==baseline
        for item in posts:
            assert api("/wp/v2/posts/"+str(item["id"])+"?context=edit")["content"]["raw"]==item["content"]["raw"]
        print("PASS WP-10 native archive hierarchy, numbered no-script pagination, intrinsic grid, seven collections, same-query featured, native filters, editor canvas and independent content",engine,flush=True)
    finally:
        if plain: plain.close()
        reopen()
        api("/wp/v2/settings","POST",{"posts_per_page":original_size})
        if custom: api("/wp/v2/templates/"+THEME+"//"+custom["slug"]+"?force=true","DELETE")
        for item in posts: api("/wp/v2/posts/"+str(item["id"])+"?force=true","DELETE")
        if media: api("/wp/v2/media/"+str(media["id"])+"?force=true","DELETE")
        if tag: api("/wp/v2/tags/"+str(tag["id"])+"?force=true","DELETE")
        if category: api("/wp/v2/categories/"+str(category["id"])+"?force=true","DELETE")
        if empty: api("/wp/v2/categories/"+str(empty["id"])+"?force=true","DELETE")
        front.set_viewport_size({"width":1280,"height":900})
        front.goto(base+"/",wait_until="networkidle")
