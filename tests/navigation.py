"""Native navigation component regression on generated global/scoped CSS.
Run: python tests/navigation.py --browser chromium|firefox|webkit
"""
import argparse
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from functools import partial
from playwright.sync_api import sync_playwright, expect

ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument("--browser",choices=["chromium","firefox","webkit"],default="chromium")
parser.add_argument("--executable")
args=parser.parse_args()

FIXTURE="""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="stylesheet" href="/dist/{bundle}">
<link rel="stylesheet" href="/extensions/engines/components/navigation.css">
<link rel="stylesheet" href="/extensions/engines/components/drawer.css">
</head><body>
<main data-uibms data-theme="light" data-density="compact" data-shape="organic"
    data-effects="none" style="padding:var(--space);min-inline-size:0">
<section id="primary-host" style="inline-size:min(100%,56rem)">
  <nav class="nav-horizontal" id="primary" aria-label="Primary">
    <button id="launcher" commandfor="mobile" command="show-modal" aria-haspopup="dialog" type="button" hidden>Menu</button>
    <ul id="primary-list">
      <li><a id="home-link" href="#destination" aria-current="page">Home</a></li>
      <li><details id="products" name="primary-group"><summary>Products</summary>
        <ul id="products-panel">
          <li><a id="first-product" href="#destination">All products</a></li>
          <li><details id="resources"><summary>Resources</summary>
            <ul id="resources-list"><li><details id="deep"><summary>More resources</summary>
              <ul><li><a id="deep-link" href="#destination">Documentation</a></li></ul>
            </details></li></ul>
          </details></li>
          <li><a id="last-product" href="#destination">Contact</a></li>
        </ul>
      </details></li>
      <li><details id="company" name="primary-group"><summary>Company</summary>
        <ul><li><a href="#destination">About</a></li></ul>
      </details></li>
    </ul>
  </nav>
</section>
<dialog id="mobile" class="drawer" aria-label="Mobile menu" closedby="any">
  <form method="dialog"><button type="submit" autofocus>Close</button></form>
  <nav class="nav-vertical" id="drawer-links" aria-label="Mobile links"></nav>
</dialog>
<section style="inline-size:min(100%,18rem)">
  <nav class="nav-vertical" id="sidebar" aria-label="Workspace">
    <ul><li><a href="#destination" aria-current="page">Dashboard</a></li>
      <li><details id="management" open><summary>Management</summary>
        <ul><li><details id="reports" open><summary>Reports</summary>
          <ul><li><a id="report" href="#destination">Monthly reports</a></li></ul>
        </details></li></ul>
      </details></li>
    </ul>
  </nav>
</section>
<section id="mega-host" style="inline-size:min(100%,64rem)">
  <nav class="nav-mega" id="mega" aria-label="Explore">
    <ul><li><a href="#destination">Home</a></li>
      <li><details id="explore"><summary>Explore everything</summary>
        <div class="grid" id="mega-panel">
          <section><h3>Products</h3><ul><li><a href="#destination">Framework</a></li><li><a href="#destination">Studio</a></li></ul></section>
          <section><h3>Resources</h3><ul><li><a href="#destination">Documentation</a></li></ul></section>
          <article class="card" id="mega-card"><h3>Featured</h3><p>Rich native content</p>
            <label>Search <input id="mega-input" type="search"></label><button id="mega-action" type="button">Action</button>
          </article>
        </div>
      </details></li>
    </ul>
  </nav>
</section>
<article class="card" id="comparison-card"><h3>Ordinary card</h3><p>Rich native content</p>
<label>Search <input type="search"></label><button id="comparison-action" type="button">Action</button></article>
<nav id="ordinary" aria-label="Ordinary"><ul><li><a href="#destination">Unstyled landmark</a></li></ul></nav>
<h2 id="destination" tabindex="-1">Destination</h2>
</main>
<script type="module">
import {mountNavigation} from '/extensions/engines/components/navigation.mjs';
window.originalList=document.getElementById('primary-list');
window.originalLink=document.getElementById('home-link');
window.linkActivations=0;
window.originalLink.addEventListener('click',()=>window.linkActivations++);
window.navigationController=await mountNavigation(document);
</script>
</body></html>"""

class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
    def do_GET(self):
        if self.path.startswith("/__navigation__/"):
            bundle="uibms.scoped.min.css" if self.path.endswith("scoped") else "uibms.min.css"
            body=FIXTURE.replace("{bundle}",bundle).encode("utf-8")
            self.send_response(200);self.send_header("Content-Type","text/html; charset=utf-8");self.send_header("Content-Length",str(len(body)));self.end_headers();self.wfile.write(body)
        else:
            super().do_GET()

STYLE="""e=>{const c=getComputedStyle(e), n=k=>parseFloat(c[k]);
return {display:c.display,position:c.position,radius:n('borderTopLeftRadius'),
innerEnd:n('borderTopRightRadius'),padding:n('paddingInlineStart'),top:n('paddingTop'),
border:n('borderTopWidth'),background:c.backgroundColor,height:e.getBoundingClientRect().height,
left:e.getBoundingClientRect().left,right:e.getBoundingClientRect().right,
grid:c.gridTemplateColumns,indent:n('paddingInlineStart'),scroll:e.scrollWidth,client:e.clientWidth};}"""
def style(page,selector):
    return page.locator(selector).evaluate(STYLE)
def near(a,b,label):
    assert abs(a-b)<=1,(label,a,b)
def fits(page,selector):
    s=style(page,selector)
    assert s["left"]>=-1 and s["right"]<=page.viewport_size["width"]+1,(selector,s)
def open_group(page,selector):
    page.locator(selector+" > summary").press("Enter")
    expect(page.locator(selector)).to_have_attribute("open","")
def close_group(page,selector):
    page.locator(selector+" > summary").press("Enter")
    expect(page.locator(selector)).not_to_have_attribute("open","")
def geometry(page):
    panel=style(page,"#products-panel")
    edge=style(page,"#first-product")
    near(edge["radius"],max(0,panel["radius"]-panel["padding"]-panel["border"]),"concentric first row")
    assert edge["padding"]+panel["padding"]+panel["border"]>=panel["radius"]-1
    assert edge["height"]>=43.9,(edge,"minimum target")
    return panel,edge

server=ThreadingHTTPServer(("127.0.0.1",0),partial(Handler,directory=str(ROOT)))
Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_address[1]}/__navigation__/"
try:
    with sync_playwright() as p:
        browser=getattr(p,args.browser).launch(**({"executable_path":args.executable} if args.executable else {}))
        for mode in ("global","scoped"):
            context=browser.new_context(viewport={"width":1280,"height":920},reduced_motion="reduce")
            page=context.new_page()
            errors=[]
            page.on("pageerror",lambda e: errors.append(str(e)))
            response=page.goto(base+mode,wait_until="load")
            assert response and response.ok,("navigation fixture HTTP response",mode)
            page.wait_for_function("()=>!!window.navigationController")
            # The controller's promise can resolve before the first container
            # query layout settles. Require every real stylesheet and the
            # exact desktop computed value, rather than a first-frame sample.
            assert page.evaluate("""()=>[...document.querySelectorAll('link[rel=stylesheet]')]
                .every(link=>!!link.sheet)"""),("navigation stylesheets not loaded",mode)
            try:
                expect(page.locator("#launcher")).to_be_hidden()
                expect(page.locator("#primary-list")).to_have_css("display","flex",timeout=10000)
            except Exception:
                print("Navigation initial layout diagnostics",mode,args.browser,page.evaluate("""()=>{
                    const nav=document.getElementById('primary'),list=document.getElementById('primary-list'),
                        trigger=document.getElementById('launcher'),css=getComputedStyle(nav);
                    return {width:nav.getBoundingClientRect().width,container:css.containerType,
                        containerName:css.containerName,listOwner:list.parentElement.id,
                        listDisplay:getComputedStyle(list).display,launcher:getComputedStyle(trigger).display,
                        sheets:[...document.querySelectorAll('link[rel=stylesheet]')].map(e=>({path:new URL(e.href).pathname,loaded:!!e.sheet}))};
                }"""),flush=True)
                raise
            assert style(page,"#primary-list")["display"]=="flex"
            assert page.evaluate("()=>document.querySelector('#primary > #primary-list')===window.originalList")
            assert style(page,"#sidebar > ul")["display"]=="grid"
            assert style(page,"#ordinary > ul")["display"]!="grid","plain nav must remain independent"
            expect(page.locator("#products-panel")).to_be_hidden()
            open_group(page,"#products")
            expect(page.locator("#first-product")).to_be_visible()
            assert style(page,"#products-panel")["position"]=="absolute"
            fits(page,"#products-panel")
            panel,edge=geometry(page)
            # Changing decoration alone must never change dependent geometry.
            page.locator("#products-panel").evaluate("e=>{e.style.background='transparent';e.style.boxShadow='none';e.style.borderColor='transparent'}")
            after,after_edge=geometry(page)
            for key in ("radius","padding","border","height"): near(panel[key],after[key],"decoration independence "+key)
            for key in ("radius","padding","height"): near(edge[key],after_edge[key],"row decoration independence "+key)
            # Actual zero-width border is a valid geometric input.
            page.locator("#products-panel").evaluate("e=>e.style.setProperty('--border-width','0px')")
            zero,_=geometry(page)
            near(zero["border"],0,"zero border")
            open_group(page,"#resources")
            open_group(page,"#deep")
            expect(page.locator("#deep-link")).to_be_visible()
            assert style(page,"#resources-list")["position"]!="absolute"
            page.locator("#deep-link").press("Escape")
            expect(page.locator("#deep")).not_to_have_attribute("open","")
            expect(page.locator("#deep > summary")).to_be_focused()
            expect(page.locator("#resources")).to_have_attribute("open","")
            page.locator("#resources > summary").press("Escape")
            expect(page.locator("#resources")).not_to_have_attribute("open","")
            page.locator("#products > summary").press("Escape")
            expect(page.locator("#products")).not_to_have_attribute("open","")
            expect(page.locator("#products > summary")).to_be_focused()
            # Pointer hit testing must remain possible while the adjacent
            # dropdown is open; keyboard activation alone misses overlap.
            page.locator("#products > summary").click()
            expect(page.locator("#products")).to_have_attribute("open","")
            assert page.locator("#products-panel").evaluate("e=>e.getBoundingClientRect().top>=e.closest('nav').getBoundingClientRect().bottom-1")
            page.locator("#company > summary").click()
            expect(page.locator("#products")).not_to_have_attribute("open","")
            expect(page.locator("#company")).to_have_attribute("open","")
            page.locator("#destination").click()
            expect(page.locator("#company")).not_to_have_attribute("open","")
            expect(page.locator("#reports")).to_have_attribute("open","")
            # Align a long dropdown to the trailing edge in both directions.
            # Its logical anchor and max width must share a single bound.
            page.locator("#primary-list").evaluate("e=>e.style.justifyContent='flex-end'")
            page.locator("#last-product").evaluate("e=>e.textContent='A long navigation destination with enough words to reach the readable menu width'")
            for direction in ("ltr","rtl"):
                page.locator("#primary").evaluate("(e,d)=>e.dir=d",direction)
                page.locator("#products > summary").click()
                expect(page.locator("#products-panel")).to_be_visible()
                fits(page,"#products-panel")
                assert page.locator("#products-panel").evaluate("""e=>{const r=e.getBoundingClientRect(),n=e.closest('nav').getBoundingClientRect();return r.left>=n.left-1&&r.right<=n.right+1&&r.top>=n.bottom-1}""")
                page.locator("#company > summary").click()
                expect(page.locator("#products")).not_to_have_attribute("open","")
                page.locator("#company > summary").click()
            page.locator("#primary").evaluate("e=>e.removeAttribute('dir')")
            page.locator("#primary-list").evaluate("e=>e.style.removeProperty('justify-content')")
            # Explicit author styling wins over the low-specificity layer.
            page.locator("#home-link").evaluate("e=>{e.style.paddingInline='7px';e.style.borderRadius='3px'}")
            near(style(page,"#home-link")["radius"],3,"author radius")
            near(style(page,"#home-link")["padding"],7,"author rail")
            page.locator("#home-link").evaluate("e=>e.removeAttribute('style')")
            assert style(page,"#home-link")["height"]>=43.9
            assert style(page,"#home-link")["background"]!="rgba(0, 0, 0, 0)"
            # Mega content shares the existing grid and leaves other controls alone.
            open_group(page,"#explore")
            expect(page.locator("#mega-action")).to_be_visible()
            mega=style(page,"#mega-panel")
            assert mega["display"]=="grid" and mega["position"]=="absolute",mega
            assert len(mega["grid"].split())>=2,mega
            near(style(page,"#mega-card")["padding"],style(page,"#comparison-card")["padding"],"existing card owner")
            assert style(page,"#mega-action")["background"]==style(page,"#comparison-action")["background"]
            page.locator("#mega-input").fill("Native content")
            close_group(page,"#explore")
            open_group(page,"#explore")
            expect(page.locator("#mega-input")).to_have_value("Native content")
            fits(page,"#mega-panel")
            close_group(page,"#explore")
            # The available container width, rather than viewport width, selects
            # the compact form. Move the original list into the native drawer.
            page.locator("#primary-host").evaluate("e=>e.style.inlineSize='18rem'")
            expect(page.locator("#launcher")).to_be_visible()
            page.wait_for_function("()=>document.querySelector('#drawer-links > #primary-list')===window.originalList")
            assert page.evaluate("()=>document.querySelectorAll('#primary-list').length===1 && document.getElementById('home-link')===window.originalLink")
            page.locator("#launcher").click()
            expect(page.locator("#mobile")).to_be_visible()
            assert page.locator("#mobile").evaluate("e=>e.matches(':modal')")
            open_group(page,"#products")
            page.locator("#first-product").press("Escape")
            expect(page.locator("#products")).not_to_have_attribute("open","")
            expect(page.locator("#mobile")).to_be_visible()
            page.keyboard.press("Escape")
            expect(page.locator("#mobile")).to_be_hidden()
            expect(page.locator("#launcher")).to_be_focused()
            page.locator("#launcher").click()
            page.locator("#home-link").click()
            expect(page.locator("#mobile")).to_be_hidden()
            assert page.evaluate("()=>location.hash==='#destination' && window.linkActivations===1")
            page.locator("#launcher").click()
            page.locator("#primary-host").evaluate("e=>e.style.inlineSize='min(100%,56rem)'")
            expect(page.locator("#mobile")).to_be_hidden()
            expect(page.locator("#launcher")).to_be_hidden()
            page.wait_for_function("()=>document.querySelector('#primary > #primary-list')===window.originalList")
            expect(page.locator("#home-link")).to_be_focused()
            # Compact mega reflow, independent RTL and larger type/profile.
            page.locator("main").evaluate("e=>{e.dir='rtl';e.dataset.density='spacious';e.dataset.typography='editorial'}")
            page.locator("#mega-host").evaluate("e=>e.style.inlineSize='18rem'")
            open_group(page,"#explore")
            m=style(page,"#mega-panel")
            assert m["position"]!="absolute" and len(m["grid"].split())==1,m
            fits(page,"#mega-panel")
            assert m["scroll"]<=m["client"]+2,m
            close_group(page,"#explore")
            page.locator("#primary-host").evaluate("e=>e.style.inlineSize='18rem'")
            expect(page.locator("#launcher")).to_be_visible()
            page.wait_for_function("()=>!!document.querySelector('#drawer-links > #primary-list')")
            page.evaluate("()=>window.navigationController.destroy()")
            expect(page.locator("#launcher")).to_be_hidden()
            assert page.evaluate("()=>document.querySelector('#primary > #primary-list')===window.originalList")
            assert not errors,errors
            context.close()
            # Real no-script fallback: a native disclosure is still usable in
            # a narrow viewport and never requires the hidden launcher.
            static=browser.new_context(java_script_enabled=False,viewport={"width":320,"height":844},reduced_motion="reduce")
            page=static.new_page();page.goto(base+mode,wait_until="load")
            expect(page.locator("#launcher")).to_be_hidden()
            expect(page.locator("#home-link")).to_be_visible()
            open_group(page,"#products")
            expect(page.locator("#first-product")).to_be_visible()
            assert style(page,"#products-panel")["position"]!="absolute"
            fits(page,"#products-panel")
            static.close()
            print("PASS native navigation, geometry, rich content, responsive drawer and no-script fallback",mode,args.browser,flush=True)
        browser.close()
finally:
    server.shutdown()
