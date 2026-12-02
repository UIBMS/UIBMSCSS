"""WP-15 installed native page starters and voluntary editing workflows."""
import re
from pathlib import Path
from urllib.parse import parse_qs,urlsplit
from playwright.sync_api import expect
from wordpress_native import global_styles_id,read_styles

SOURCE=Path(__file__).resolve().parents[1]/"extensions/wordpress/theme/patterns"
PREFIX="uibms-reference/page-"

def verify_page_library(editor,front,base,post,engine):
    def ready():
        editor.wait_for_function("()=>!!window.wp?.apiFetch&&!!wp.blocks?.getBlockType('core/group')&&!!window.UIBMSReferenceGeometryConfig",timeout=90000)
    def reopen(pid=post):
        editor.goto(f"{base}/wp-admin/post.php?post={pid}&action=edit",wait_until="domcontentloaded")
        ready()
        editor.evaluate("""()=>{for(const scope of ['core','core/edit-post','core/editor'])
            wp.data.dispatch('core/preferences').set(scope,'welcomeGuide',false);}""")
    def api(path,method="GET",data=None):
        return editor.evaluate("([path,method,data])=>wp.apiFetch({path,method,...(data===null?{}:{data})})",[path,method,data])
    def ppath(page):
        return "/wp/v2/pages/"+str(page["id"])
    def load(page,width=1280):
        front.set_viewport_size({"width":width,"height":900})
        front.goto(page["link"],wait_until="networkidle")
    def overflow():
        assert front.evaluate("()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+2"),front.evaluate("()=>({scroll:document.documentElement.scrollWidth,client:document.documentElement.clientWidth})")
    reopen()
    baseline=api("/wp/v2/pages/"+str(post)+"?context=edit")["content"]["raw"]
    record=global_styles_id(editor)
    original=read_styles(editor,record)
    reading=api("/wp/v2/settings")
    template_before=api("/wp/v2/templates/uibms-reference//page?context=edit")["content"]["raw"]
    expected={}
    for file in SOURCE.glob("page-*.php"):
        source=file.read_text()
        slug=file.stem.removeprefix("page-")
        roles=re.findall(r"'([a-z]+)' => 'section-[a-z0-9-]+'",source)
        categories=re.search(r"Categories: (.+)",source).group(1).split(", ")
        expected[PREFIX+slug]={"anchors":["uibms-"+slug+"-"+role for role in roles],"categories":categories}
    assert len(expected)==12
    families={c for spec in expected.values() for c in spec["categories"] if c.startswith("uibms-starters-")}
    assert len(families)==6
    pages=[]
    remote=[]
    origin=urlsplit(base).netloc
    def request(req):
        url=urlsplit(req.url)
        if url.scheme in ("http","https") and url.netloc!=origin:
            remote.append(req.url)
    try:
        registered=api("/wp/v2/block-patterns/patterns")
        patterns={p["name"]:p for p in registered if p["name"].startswith(PREFIX)}
        sections={p["name"]:p["content"] for p in registered if p["name"].startswith("uibms-reference/section-")}
        assert set(patterns)==set(expected),(set(patterns),set(expected))
        native_categories={x["name"] for x in api("/wp/v2/block-patterns/categories")}
        assert families|{"uibms-page-compositions"}<=native_categories
        raw={}
        for name,p in patterns.items():
            assert set(p["categories"])==set(expected[name]["categories"]),name
            assert p["block_types"]==["core/post-content"] and p["post_types"]==["page"],p
            raw[name]=editor.evaluate("""([name,raw,anchors])=>{
                const flat=bs=>bs.flatMap(b=>[b,...flat(b.innerBlocks||[])]);
                // A page must not duplicate the Page template's Post Title.
                // The shared WP-09 card legitimately owns a linked article
                // title inside a native, independent posts Query/Post Template.
                const inspect=(bs,inPostsQuery=false,inPostTemplate=false)=>bs.flatMap(b=>{
                    const attrs=b.attributes||{};
                    const query=b.name==='core/query' ? attrs.query?.inherit===false&&attrs.query?.postType==='post' : inPostsQuery;
                    const repeated=b.name==='core/query' ? false : b.name==='core/post-template' ? inPostsQuery : inPostTemplate;
                    const title=b.name==='core/post-title';
                    const problems=[];
                    if(b.isValid===false)problems.push('invalid saved markup');
                    if(!b.name.startsWith('core/')||b.name==='core/pattern'||b.name==='core/block'||attrs.ref||attrs.templateLock)problems.push('dependent or locked content');
                    if(b.name==='core/heading'&&attrs.level===1)problems.push('duplicate H1');
                    if(title&&(!inPostsQuery||!inPostTemplate||attrs.isLink!==true||![2,3].includes(attrs.level)))problems.push('unexpected page title or invalid repeating article heading');
                    return [
                        ...problems.map(reason=>({name:b.name,reason,level:attrs.level,query:inPostsQuery,repeating:inPostTemplate})),
                        ...inspect(b.innerBlocks||[],query,repeated)
                    ];
                });
                const blocks=wp.blocks.parse(raw);
                if(blocks.length!==anchors.length||blocks.some((b,i)=>b.name!=='core/group'||b.attributes.tagName!=='section'||b.attributes.anchor!==anchors[i]))
                    throw Error(name+': native section anchors do not match '+JSON.stringify(blocks.map(b=>b.attributes)));
                const problems=inspect(blocks);
                if(problems.length)throw Error(name+': invalid, dependent or duplicate title content '+JSON.stringify(problems));
                const saved=wp.blocks.serialize(blocks);
                const reparsed=wp.blocks.parse(saved),after=inspect(reparsed);
                if(after.length||flat(reparsed).length!==flat(blocks).length)throw Error(name+': invalid native serialization '+JSON.stringify(after));
                return saved;
            }""",[name,p["content"],expected[name]["anchors"]])
        # Every complete page is saved and rendered with the ordinary Page
        # template: no automatic template assignment or duplicate H1.
        front.on("request",request)
        for name in sorted(patterns):
            title="WP15 "+patterns[name]["title"]
            page=api("/wp/v2/pages","POST",{"title":title,"status":"publish","content":raw[name],"comment_status":"closed"})
            pages.append(page)
            assert page["template"] in ("","default"),page["template"]
            load(page)
            expect(front.locator("main h1")).to_have_count(1)
            expect(front.locator("main h1")).to_have_text(title)
            anchors=expected[name]["anchors"]
            for anchor in anchors:
                expect(front.locator("#"+anchor)).to_have_count(1)
                assert front.locator("#"+anchor).evaluate("e=>e.tagName==='SECTION'&&e.getBoundingClientRect().height>0"),anchor
            links=front.locator('main a[href^="#"]').evaluate_all("es=>es.map(e=>e.getAttribute('href'))")
            for link in links:
                # The newsletter destination is explicitly unconfigured.
                assert link=="#subscribe" or link[1:] in anchors,(name,link,anchors)
                if link!="#subscribe": expect(front.locator(link)).to_have_count(1)
            overflow()
            for width,direction in ((375,"ltr"),(320,"rtl")):
                front.set_viewport_size({"width":width,"height":900})
                front.evaluate("dir=>{document.documentElement.dir=dir;document.documentElement.style.fontSize='20px'}",direction)
                overflow()
            assert api(ppath(page)+"?context=edit")["content"]["raw"]==raw[name],name
        assert not remote,remote
        front.remove_listener("request",request)
        # Native blank creation remains independent and empty until the
        # author explicitly selects/inserts a pattern.
        blank=api("/wp/v2/pages","POST",{"title":"WP15 independent blank page","status":"draft"})
        pages.append(blank)
        assert blank["content"]["raw"]==""
        reopen(blank["id"])
        editor.wait_for_function("""()=>!!wp.data.select('core/editor').getCurrentPostId()&&
            wp.data.select('core/editor').getEditedPostAttribute('content')!==undefined""",timeout=90000)
        assert editor.evaluate("""()=>{const blocks=wp.data.select('core/block-editor').getBlocks();
            return !blocks.length||blocks.every(b=>b.name==='core/paragraph'&&!String(b.attributes.content||'').trim());}""")
        chosen=PREFIX+"home-business"
        # Confirm actual page-eligible pattern metadata, and use the native
        # inserter's allowed pattern and insertBlocks path (not a theme
        # content setter). Preview selection itself is exercised below.
        editor.wait_for_function("""name=>wp.data.select('core/block-editor').__experimentalGetAllowedPatterns().some(p=>p.name===name)""",arg=chosen,timeout=90000)
        inserted=editor.evaluate("""name=>{
            const store=wp.data.select('core/block-editor'),d=wp.data.dispatch('core/block-editor');
            const pattern=store.__experimentalGetAllowedPatterns().find(p=>p.name===name);
            const blocks=pattern.blocks ? pattern.blocks.map(b=>wp.blocks.cloneBlock(b)) : wp.blocks.parse(pattern.content);
            const previous=store.getBlocks().map(b=>b.clientId);
            d.insertBlocks(blocks,store.getBlocks().length,'',true);
            const actual=store.getBlocks().filter(b=>!previous.includes(b.clientId));
            return actual.map(b=>({id:b.clientId,anchor:b.attributes.anchor}));
        }""",chosen)
        assert [x["anchor"] for x in inserted]==expected[chosen]["anchors"],inserted
        canvas=editor.frame_locator('iframe[name="editor-canvas"]')
        for b in inserted:
            expect(canvas.locator('[data-type="core/group"][data-block="'+b["id"]+'"]')).to_be_visible(timeout=90000)
        editor.wait_for_function("""()=>{const f=document.querySelector('iframe[name="editor-canvas"]'),d=f?.contentDocument;
            return d?.readyState==='complete'&&!!d.querySelector('.editor-styles-wrapper')&&
                !!getComputedStyle(d.querySelector('.editor-styles-wrapper')).getPropertyValue('--color-accent').trim()}""",timeout=90000)
        assert editor.evaluate("""()=>{const flat=bs=>bs.flatMap(b=>[b,...flat(b.innerBlocks||[])]);
            return flat(wp.data.select('core/block-editor').getBlocks()).every(b=>b.isValid!==false)}""")
        # Edit a real native section and local appearance in the unsaved
        # page; the REST record must remain empty before explicit Save.
        editor.evaluate("""id=>{
            const store=wp.data.select('core/block-editor'),d=wp.data.dispatch('core/block-editor');
            const flat=bs=>bs.flatMap(b=>[b,...flat(b.innerBlocks||[])]);
            const hero=store.getBlock(id),heading=flat(hero.innerBlocks).find(b=>b.name==='core/heading');
            d.updateBlockAttributes(heading.clientId,{content:'WP15 independently edited heading'});
            d.updateBlockAttributes(id,{uibmsContext:{density:'spacious',shape:'rounded'}});
        }""",inserted[0]["id"])
        owner=canvas.locator('[data-block="'+inserted[0]["id"]+'"]')
        expect(owner).to_have_attribute("data-density","spacious")
        assert api(ppath(blank)+"?context=edit")["content"]["raw"]==""
        editor.evaluate("async()=>{await wp.data.dispatch('core/editor').savePost()}")
        editor.wait_for_function("()=>!wp.data.select('core/editor').isSavingPost()",timeout=90000)
        changed=api(ppath(blank)+"?context=edit")["content"]["raw"]
        assert "WP15 independently edited heading" in changed and "uibmsContext" in changed,changed
        assert "data-density=" not in changed
        published=api(ppath(blank),"POST",{"status":"publish"})
        load(published)
        expect(front.get_by_role("heading",name="WP15 independently edited heading")).to_be_visible()
        expect(front.locator("#"+expected[chosen]["anchors"][0])).to_have_attribute("data-density","spacious")
        # Real starter family navigation and existing native part links.
        editor.goto(base+"/wp-admin/themes.php?page=uibms-reference-appearance&uibms-panel=page-library")
        expect(editor.locator("#uibms-builder-page-library")).to_be_visible()
        for category in sorted(families):
            family=category.removeprefix("uibms-starters-")
            row=editor.locator('[data-uibms-starter-family="'+family+'"]')
            expect(row).to_have_count(1)
            members={name for name,spec in expected.items() if category in spec["categories"]}
            actual=set(row.locator("[data-uibms-starter-page]").evaluate_all("es=>es.map(e=>e.dataset.uibmsStarterPage)"))
            assert members==actual and len(members)==4,(family,members,actual)
            q=parse_qs(urlsplit(row.locator("a[data-uibms-starter-preview]").get_attribute("href")).query)
            assert q["p"]==["/pattern"] and q["categoryId"]==[category],q
            for part in ("header","footer"):
                link=row.locator("a[data-uibms-starter-"+part+"]")
                expect(link).to_have_count(1)
                slug=link.get_attribute("data-uibms-starter-"+part)
                q=parse_qs(urlsplit(link.get_attribute("href")).query)
                assert q["postType"]==["wp_template_part"] and q["postId"]==["uibms-reference//"+slug],q
        preview=editor.locator('[data-uibms-starter-family="business"] a[data-uibms-starter-preview]').get_attribute("href")
        editor.goto(preview,wait_until="domcontentloaded")
        expect(editor.get_by_text(patterns[chosen]["title"],exact=True).first).to_be_visible(timeout=90000)
        reopen()
        final=api("/wp/v2/block-patterns/patterns")
        assert {p["name"]:p["content"] for p in final if p["name"].startswith("uibms-reference/section-")}==sections
        assert {p["name"]:p["content"] for p in final if p["name"].startswith(PREFIX)}=={name:p["content"] for name,p in patterns.items()}
        assert api("/wp/v2/pages/"+str(post)+"?context=edit")["content"]["raw"]==baseline
        assert api("/wp/v2/templates/uibms-reference//page?context=edit")["content"]["raw"]==template_before
        after=read_styles(editor,record)
        assert after["styles"]==original["styles"] and after["settings"]==original["settings"]
        assert api("/wp/v2/settings")==reading
        print("PASS WP-15 12 native pages, six starter families, native title and linked sections, responsive frontend, optional blank page, native allowed-pattern insertion, actual editor save and previews, independent content/settings",engine,flush=True)
    finally:
        try: front.remove_listener("request",request)
        except Exception: pass
        reopen()
        for page in pages: api(ppath(page)+"?force=true","DELETE")
        front.set_viewport_size({"width":1280,"height":900})
        front.goto(base+"/",wait_until="networkidle")
