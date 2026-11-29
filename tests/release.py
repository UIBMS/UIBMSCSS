"""Release smoke and regression tests. Requires Python Playwright and a browser.
Run: python tests/release.py --browser chromium [--executable /usr/bin/chromium]
The test embeds the exact generated distribution files in stylesheet order.
"""
from pathlib import Path
from statistics import median
import argparse, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
parser = argparse.ArgumentParser()
parser.add_argument('--browser', choices=['chromium', 'firefox', 'webkit'], default='chromium')
parser.add_argument('--executable')
parser.add_argument('--report', type=Path)
args = parser.parse_args()
checks = []
perf = {}

def check(name, value, expected=True):
    ok = value == expected
    checks.append(dict(name=name, passed=ok, actual=value, expected=expected))
    if not ok: print('FAIL', name, repr(value), 'expected', repr(expected), flush=True)

FIXTURE = '''<section id="app" {marker} data-theme="dark" data-palette="ocean" data-density="compact" data-shape="organic" data-typography="editorial" data-effects="dynamic">
  <h1 id="heading">Workspace</h1><p class="lead" id="lead">A readable introduction.</p>
  <div class="grid" id="grid"><article class="card stack" id="card"><h2>Projects</h2><button id="button">Continue</button></article><article class="panel stack" id="panel"><h2>Settings</h2><label for="field">Name</label><input id="field" required><button id="lift" data-hover="lift glow">Lift</button></article><article class="card" data-effect="glass" id="glass"><h2>Glass</h2><button id="glass-button">Inside</button></article></div>
  <div id="nested" {marker}><button id="nested-button">Nested</button><p data-theme="light" id="light"><button id="light-button">Light</button></p></div>
  <div id="reset" data-palette="default" data-density="default" data-shape="default" data-typography="default" data-effects="default"><button id="restore">Reset</button></div>
  <div data-palette="unloaded" id="unknown"><button id="unknown-button">Unknown</button></div>
  <div class="flex" id="flex"><button id="flex-a">A</button><button>B</button></div><div class="cluster" id="cluster"><button id="cluster-a">A</button><button>B</button></div>
  <div class="sidebar" id="sidebar"><aside>Sidebar</aside><article>Main content</article></div><div class="split" id="split"><article>First</article><article>Second</article></div>
  <div class="grid flex" id="conflict">Conflicting layout</div><div class="card panel" id="surface-conflict">Conflicting surface</div>
  <div class="container center" id="center">Center</div><p class="truncate" style="inline-size: 10rem" id="truncate" tabindex="0">This long text can be restored by focus.</p>
  <button id="named"><span aria-hidden="true">+</span><span class="visually-hidden">Add item</span></button><a id="skip" class="visually-hidden" href="#heading">Skip to heading</a>
  <form id="form"><label for="email">Email</label><input id="email" type="email" required><button type="submit" id="submit">Save</button></form>
  <label id="check-label"><input type="checkbox" id="check"> Checkbox</label><input id="disabled" disabled><input id="readonly" readonly value="read only"><input id="hidden" hidden>
  <input id="aria-invalid" aria-invalid="true" value="Invalid"><input id="aria-disabled" aria-disabled="true"><label>File <input type="file" id="file-input"></label><label>Category <select id="native-select"><option value="a">Alpha</option><option value="b">Beta</option></select></label><a id="disabled-link" href="#heading" aria-disabled="true">Unavailable</a>
  <details id="details"><summary>More information</summary><p>Content</p></details>
  <button id="open-dialog" onclick="document.getElementById('dialog').showModal()">Dialog</button><dialog id="dialog" class="stack" data-entrance="fade rise" data-exit="fade rise" aria-label="Dialog"><p>Dialog content</p><form method="dialog"><button>Close</button></form></dialog>
  <button id="open-popover" popovertarget="popover">Popover</button><div id="popover" popover class="stack" data-entrance="fade rise" data-exit="fade rise">Popover content<button popovertarget="popover" popovertargetaction="hide">Close</button></div>
  <div data-effects="none"><button id="none-default">No default effects</button><button id="none-explicit" data-hover="lift">Explicit</button></div>
  <button id="none-hover" data-hover="none lift">No lift</button><article class="card" data-effect="glass matte" id="material-conflict">Conflict</article><article class="card" data-effect="glass none" id="material-none">None wins</article><article class="card" data-effect="glass unknown" id="material-unknown">Known effect</article>
  <div data-typography="expressive"><section id="technical-profile" data-typography="technical"><p id="unknown-typography" data-typography="unknown">Inherited</p><p id="default-typography" data-typography="default">Reset</p></section></div>
  <article class="card" data-scroll="reveal progress" id="scroll" style="margin-block-start: 120vh">Scroll linked <a href="#heading">Top</a></article>
</section>'''

def html(files, scoped):
    links = ''.join(f'<link rel="stylesheet" href="/dist/{name}">' for name in files)
    # Host properties are deliberately unlayered. They apply only outside the adoption root.
    outside = '<div id="host" style="background:pink;color:purple;font-family:serif"><div class="card grid" id="outside" data-theme="dark" data-palette="ocean"><button id="host-button" data-hover="lift">Host</button></div></div>' if scoped else ''
    return '<!doctype html><html lang="en"><head><meta name="viewport" content="width=device-width, initial-scale=1">'+links+'<style>#app{padding:12px;max-inline-size:100%}#app>#grid{margin-block:1rem}</style></head><body>'+outside+FIXTURE.format(marker='data-uibms' if scoped else '')+'</body></html>'

with sync_playwright() as p:
    launch = {'headless': True}
    if args.executable: launch['executable_path'] = args.executable
    if args.browser == 'chromium': launch['args'] = ['--no-sandbox','--disable-dev-shm-usage']
    browser = getattr(p, args.browser).launch(**launch)
    print('Browser', args.browser, browser.version, flush=True)
    page = browser.new_page(viewport={'width':1280,'height':900}, color_scheme='light', reduced_motion='no-preference')
    def load(files, scoped, body=None):
        markup = body if body is not None else html(files, scoped)
        # This also works in locked-down runners that disallow page navigation.
        for name in files:
            link = f'<link rel="stylesheet" href="/dist/{name}">'
            markup = markup.replace(link, '<style>'+ (DIST / name).read_text() +'</style>')
        page.set_content(markup, wait_until='load')
    def css(selector, prop): return page.locator(selector).first.evaluate('(e,p)=>getComputedStyle(e).getPropertyValue(p)', prop).strip()
    def resolved_color(selector, expression):
        # Resolve light-dark() and color-mix() in the same inherited context as the control.
        return page.locator(selector).first.evaluate('''(e,value)=>{
            const probe=document.createElement('span');
            probe.style.cssText='position:absolute;visibility:hidden;pointer-events:none';
            probe.style.backgroundColor=value;
            e.parentElement.append(probe);
            try{return getComputedStyle(probe).backgroundColor}finally{probe.remove()}
        }''', expression)
    def srgb_color(value):
        # CSSOM can serialize equivalent colors in different color spaces.
        # Compare actual rendered sRGB channels, not a serialization format.
        channels = page.evaluate('''value=>{
            const c=document.createElement('canvas');c.width=c.height=1;
            const ctx=c.getContext('2d',{willReadFrequently:true});
            ctx.fillStyle=value;ctx.fillRect(0,0,1,1);
            return Array.from(ctx.getImageData(0,0,1,1).data);
        }''',value)
        return 'rgb('+', '.join(map(str,channels[:3]))+')' if channels[3]==255 else str(channels)
    def accent_color(selector): return srgb_color(resolved_color(selector, 'var(--color-accent)'))
    def resting_button_color(selector):
        return resolved_color(selector, 'var(--color-accent)')
    def set_attr(selector,key,val): page.locator(selector).first.evaluate('(e,p)=>e.setAttribute(p[0],p[1])',[key,val])
    def hover(selector, expected_translate):
        page.locator(selector).hover()
        page.wait_for_function('([sel,expected])=>getComputedStyle(document.querySelector(sel)).translate===expected', arg=[selector,expected_translate],timeout=3000)

    def rect(selector): return page.locator(selector).bounding_box()
    for scoped in (False, True):
        for full in (False,True):
            for minified in (False,True):
                name='uibms'+('.scoped' if scoped else '')+('.full' if full else '')+('.min' if minified else '')+'.css'
                pre=name+' / '
                page.set_viewport_size({'width':1280,'height':900});page.mouse.move(1279,899);page.emulate_media(reduced_motion='no-preference',forced_colors='none');load([name],scoped)
                check(pre+'actual stylesheet loaded',page.evaluate('document.styleSheets[0].cssRules.length > 20'))
                check(pre+'dark foreground',srgb_color(css('#app','color')),'rgb(245, 245, 245)')
                check(pre+'dark palette accent',accent_color('#button'),'rgb(1, 93, 130)' if full else 'rgb(247, 194, 0)')
                check(pre+'dark palette button surface',css('#button','background-color'),resting_button_color('#button'))
                check(pre+'nested marker inherits',css('#nested-button','background-color'),css('#button','background-color'))
                check(pre+'nested light accent independently',accent_color('#light-button'),'rgb(51, 180, 242)' if full else 'rgb(247, 194, 0)')
                check(pre+'nested light button surface',css('#light-button','background-color'),resting_button_color('#light-button'))
                check(pre+'unknown palette inherits',css('#unknown-button','background-color'),css('#button','background-color'))
                check(pre+'palette accent restore',accent_color('#restore'),'rgb(247, 194, 0)')
                check(pre+'palette restored button surface',css('#restore','background-color'),resting_button_color('#restore'))
                check(pre+'compact token',css('#app','--space'),'0.75rem')
                check(pre+'restore density',css('#restore','--space'),'1rem')
                check(pre+'shape radius',css('#button','border-radius'),'16px')
                check(pre+'card twice radius',css('#card','border-radius'),'32px')
                check(pre+'restore radius',css('#restore','border-radius'),'8px')
                check(pre+'editorial typography','Georgia' in css('#app','font-family'))
                check(pre+'root rem unchanged',css('html','font-size'),'16px')
                check(pre+'restore typography','system-ui' in css('#restore','font-family'))
                check(pre+'native target',rect('#button')['height']>=44)
                check(pre+'native required validation',page.locator('#email').evaluate('e=>e.validity.valueMissing'))
                check(pre+'native hidden',css('#hidden','display'),'none')
                check(pre+'native disabled',page.locator('#disabled').is_disabled())
                check(pre+'native readonly',page.locator('#readonly').evaluate('e=>e.readOnly'))
                check(pre+'ARIA invalid retains non-colour signal',css('#aria-invalid','border-top-style'),'dashed')
                check(pre+'ARIA disabled appearance',css('#aria-disabled','cursor'),'not-allowed')
                check(pre+'ARIA disabled link',css('#disabled-link','text-decoration-style'),'dashed')
                if page.evaluate('CSS.supports("selector(::file-selector-button)")'):
                    check(pre+'native file button retains target',page.locator('#file-input').evaluate('e=>parseFloat(getComputedStyle(e,"::file-selector-button").minBlockSize)>=44'))
                page.locator('#native-select').select_option('b')
                check(pre+'native select value',page.locator('#native-select').input_value(),'b')
                check(pre+'closed dialog',css('#dialog','display'),'none')
                check(pre+'closed popover',css('#popover','display'),'none')
                check(pre+'layout conflict',css('#conflict','display'),'block')
                check(pre+'surface conflict',css('#surface-conflict','background-color'),'rgba(0, 0, 0, 0)')
                check(pre+'grid display',css('#grid','display'),'grid')
                check(pre+'flex growth',css('#flex-a','flex-grow'),'1')
                check(pre+'cluster natural width',css('#cluster-a','flex-grow'),'0')
                check(pre+'center layout',css('#center','display'),'grid')
                check(pre+'card depth',css('#card','box-shadow')!='none')
                check(pre+'panel flat',css('#panel','box-shadow'),'none')
                check(pre+'ellipsis',css('#truncate','text-overflow'),'ellipsis')
                page.locator('#truncate').focus();check(pre+'focus restores text',css('#truncate','white-space'),'normal')
                page.locator('#skip').focus();check(pre+'focus reveals skip link',rect('#skip')['height']>1)
                check(pre+'accessible name',page.get_by_role('button',name='Add item').count(),1)
                page.locator('#check-label').click();check(pre+'native label activation',page.locator('#check').is_checked())
                summary_color=css('#details summary','background-color')
                page.locator('#details summary').hover()
                check(pre+'disclosure stays flat on hover',css('#details summary','background-color'),summary_color)
                page.locator('#details summary').click();check(pre+'native disclosure',page.locator('#details').evaluate('e=>e.open'))
                page.locator('#open-dialog').click();check(pre+'modal opens',page.locator('#dialog').evaluate('e=>e.open'));page.keyboard.press('Escape');page.wait_for_timeout(330);check(pre+'modal closes',css('#dialog','display'),'none')
                page.locator('#open-popover').click();check(pre+'popover opens',page.locator('#popover').evaluate('e=>e.matches(":popover-open")'));page.keyboard.press('Escape');page.wait_for_timeout(330);check(pre+'popover closes',css('#popover','display'),'none')
                if page.evaluate('CSS.supports("backdrop-filter", "blur(12px)")'):
                    check(pre+'glass filter',css('#glass','backdrop-filter')!='none')
                check(pre+'conflicting materials',css('#material-conflict','backdrop-filter'),'none')
                check(pre+'none wins over material',css('#material-none','backdrop-filter'),'none')
                check(pre+'unknown material token does not cancel known effect',css('#material-unknown','backdrop-filter'),css('#glass','backdrop-filter'))
                check(pre+'nested technical resets scale',css('#technical-profile','--heading-scale'),'1')
                check(pre+'nested technical sets reading width',css('#technical-profile','--reading-width'),'72ch')
                check(pre+'unknown typography inherits width',css('#unknown-typography','--reading-width'),'72ch')
                check(pre+'default typography restores width',css('#default-typography','--reading-width'),'65ch')
                check(pre+'profile duration',css('#button','transition-duration'),'0.22s' if full else '0.1s')
                hover('#lift','0px -4px');check(pre+'explicit lift',css('#lift','translate'),'0px -4px')
                # Hit-test the translated button after the hover transition, not its old coordinates.
                hit=rect('#lift');page.mouse.move(hit['x']+hit['width']/2,hit['y']+hit['height']/2)
                page.mouse.down()
                try:
                    check(pre+'press reaches intended button',page.locator('#lift').evaluate('e=>e.matches(":active")'))
                    page.wait_for_function('expected=>getComputedStyle(document.querySelector("#lift")).translate===expected',arg='0px 2px' if full else '0px 0.5px',timeout=3000)
                    check(pre+'independent default press',css('#lift','translate'),'0px 2px' if full else '0px 0.5px')
                finally:page.mouse.up()
                hover('#none-hover','none');check(pre+'individual none wins',css('#none-hover','translate'),'none')
                hover('#none-default','none');check(pre+'context none',css('#none-default','translate'),'none')
                hover('#none-explicit','0px -4px');check(pre+'explicit inside none',css('#none-explicit','translate'),'0px -4px')
                if page.evaluate('CSS.supports("animation-timeline", "view(block)") && CSS.supports("animation-timeline", "scroll(root block)") && CSS.supports("animation-range", "entry 0% cover 35%")'):
                    check(pre+'scroll animation',css('#scroll','animation-name'),('uibms-scoped-' if scoped else 'uibms-')+'scroll-reveal, '+('uibms-scoped-' if scoped else 'uibms-')+'scroll-progress')
                page.emulate_media(reduced_motion='reduce');hover('#lift','none');check(pre+'reduced movement',css('#lift','translate'),'none');check(pre+'reduced transition',css('#lift','transition-duration'),'0s');check(pre+'reduced scroll',css('#scroll','animation-name'),'none')
                if args.browser=='chromium':
                    page.emulate_media(forced_colors='active');check(pre+'forced-color material fallback',css('#glass','backdrop-filter'),'none')
                page.emulate_media(reduced_motion='no-preference',forced_colors='none')
                if scoped:
                    check(pre+'host unaffected layout',css('#outside','display'),'block')
                    check(pre+'host unaffected foreground',css('#outside','color'),'rgb(128, 0, 128)')
                    check(pre+'host unaffected token',css('#outside','--space'),'')
                    check(pre+'host unaffected reset',css('#host','box-sizing'),'content-box')
                    check(pre+'host unaffected scrolling',css('html','scroll-behavior'),'auto')
                    check(pre+'root reset applies',css('#app','box-sizing'),'border-box')
                page.add_style_tag(content='#button {border-radius: 2px}');check(pre+'ordinary override',css('#button','border-radius'),'2px')
                for width in (320,375,768,1280):
                    page.set_viewport_size({'width':width,'height':850});page.wait_for_timeout(40);check(pre+'reflow '+str(width),page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
                set_attr('html','dir','rtl');page.set_viewport_size({'width':320,'height':850});page.wait_for_timeout(40);check(pre+'RTL reflow',page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
                page.set_viewport_size({'width':1280,'height':900});print('Checked',name,flush=True)
                marker='data-uibms' if scoped else ''
                baseline=f'<link rel="stylesheet" href="/dist/{name}"><main {marker}><article class="card"><button id="baseline">Default action</button></article></main>'
                load([name],scoped,baseline)
                check(pre+'baseline spacing',css('#baseline','--space'),'0.75rem')
                check(pre+'baseline soft corners',css('#baseline','border-radius'),'4px')
                check(pre+'baseline subtle borders',css('#baseline','--border-intensity'),'28%')
                check(pre+'baseline no elevation',css('#baseline','--_uibms-shadow-scale'),'0')
                check(pre+'baseline minimal timing',css('#baseline','transition-duration'),'0.1s')
                check(pre+'baseline does not lift',css('#baseline','--signature-lift'),'none')
                check(pre+'baseline natural accent',accent_color('#baseline'),'rgb(247, 194, 0)')
    # Verify contextual elevation in every principal distribution, including
    # zero-alpha composition, unknown inheritance, reset and explicit overrides.
    for scoped in (False,True):
        for full in (False,True):
            for mini in (False,True):
                file='uibms'+('.scoped' if scoped else '')+('.full' if full else '')+('.min' if mini else '')+'.css'
                marker='data-uibms' if scoped else ''
                groups=[]
                for theme in ('light','dark'):
                    for profile in ('none','subtle','default','strong'):
                        groups.append(f'<section data-shadow="{profile}" data-theme="{theme}" data-test-shadow><article class="card" data-test="card">Card</article><article class="panel" data-test="panel">Panel</article><dialog open data-test="dialog">Dialog</dialog><article class="card" data-effect="glass" data-test="glass">Glass</article><article class="card" data-effect="metallic" data-test="metallic">Metal</article><article class="card" data-effect="matte" data-test="matte">Matte</article><div data-shadow="unrecognized"><article class="card" data-test="inherit">Inherited</article></div><div data-shadow="default"><article class="card" data-test="reset">Reset</article></div><article class="card" style="--shadow:0 1px 2px rgb(0 0 0 / .2)" data-test="override">Override</article><input data-test="input"><button data-test="button">Action</button></section>')
                markup='<!doctype html><link rel="stylesheet" href="/dist/'+file+'"><main '+marker+'>'+''.join(groups)+'</main>'
                load([file],scoped,markup)
                result=page.evaluate('''()=>{
                    const failures=[],s=e=>getComputedStyle(e),near=(a,b)=>Math.abs(a-b)<.12;
                    const canvas=document.createElement('canvas');canvas.width=canvas.height=1;
                    const ctx=canvas.getContext('2d',{willReadFrequently:true});
                    const firstShadow=e=>{
                        const raw=s(e).boxShadow;
                        const color=raw.match(/(?:rgba?|hsla?|color|oklch|oklab|lab|lch)\([^)]*\)/)?.[0];
                        if(!color)return null;
                        const lengths=raw.replace(color,'').trim().match(/-?[\d.]+px/g)?.map(parseFloat)||[];
                        ctx.clearRect(0,0,1,1);ctx.fillStyle=color;ctx.fillRect(0,0,1,1);
                        return {lengths,alpha:ctx.getImageData(0,0,1,1).data[3]/255};
                    };
                    const ref={none:0,subtle:.5,default:1,strong:1.75};
                    const baseline={};
                    for(const g of document.querySelectorAll('[data-test-shadow]')){
                        const name=g.dataset.shadow,theme=g.dataset.theme,scale=ref[name];
                        const q=k=>g.querySelector('[data-test="'+k+'"]'),card=q('card'),raw=s(card).boxShadow;
                        const a=firstShadow(card),alpha=theme==='light'?.08*scale:Math.min(.55,.35*scale);
                        const dims=[card.offsetWidth,card.offsetHeight,s(card).padding,s(card).borderRadius,s(q('input')).boxShadow,s(q('button')).boxShadow];
                        if(!baseline[theme])baseline[theme]=JSON.stringify(dims);
                        const ok=a&&near(a.lengths[0],0)&&near(a.lengths[1],3.2*scale)&&near(a.lengths[2],14.4*scale)&&Math.abs(a.alpha-alpha)<.008;
                        const b=firstShadow(q('reset')),over=firstShadow(q('override'));
                        if(!ok||s(q('dialog')).boxShadow!==raw||s(q('inherit')).boxShadow!==raw||!b||!near(b.lengths[2],14.4)||!over||!near(over.lengths[2],2)||s(q('panel')).boxShadow!=='none'||JSON.stringify(dims)!==baseline[theme]||!s(q('glass')).boxShadow.includes('inset')||!s(q('metallic')).boxShadow.includes('inset'))failures.push({name,theme,raw,a,alpha,b,over,dims,glass:s(q('glass')).boxShadow,metallic:s(q('metallic')).boxShadow});
                    }
                    return failures;
                }''')
                check(file+' inherited shadow levels and independent material composition',result,[])
    # Functional Natural foundation: verify actual rendered color pairs and
    # stable geometry through native hover/press in every principal bundle.
    page.emulate_media(reduced_motion='reduce',forced_colors='none')
    for scoped in (False,True):
        for full in (False,True):
            for mini in (False,True):
                file='uibms'+('.scoped' if scoped else '')+('.full' if full else '')+('.min' if mini else '')+'.css'
                marker='data-uibms' if scoped else ''
                for scheme in ('light','dark'):
                    label=file+' Natural '+scheme+' / '
                    markup=f'<!doctype html><link rel="stylesheet" href="/dist/{file}"><main {marker} data-palette="natural" data-theme="{scheme}" data-effects="none" id="natural"><article class="card" id="natural-card">Card</article><section class="panel" id="natural-panel">Panel</section><input id="natural-field" aria-label="Name"><div class="cluster"><button id="primary">Save</button><button id="secondary" data-variant="secondary">Cancel</button><button id="flat" data-variant="flat">More</button><button id="disabled" disabled>Disabled</button><a id="link" href="#natural">Read guide</a></div></main>'
                    page.mouse.move(1279,899)
                    load([file],scoped,markup)
                    surface='rgb(255, 255, 255)' if scheme=='light' else 'rgb(23, 23, 23)'
                    check(label+'page foundation',srgb_color(css('#natural','background-color')),'rgb(255, 255, 255)' if scheme=='light' else 'rgb(13, 13, 13)')
                    for sel in ('#natural-card','#natural-panel','#natural-field','#secondary'):
                        check(label+sel+' neutral surface',srgb_color(css(sel,'background-color')),surface)
                    check(label+'full primary accent',srgb_color(css('#primary','background-color')),'rgb(247, 194, 0)')
                    check(label+'flat resting fill',css('#flat','background-color'),'rgba(0, 0, 0, 0)')
                    state=page.evaluate('''() => {
                      const canvas=document.createElement('canvas');canvas.width=canvas.height=1;
                      const ctx=canvas.getContext('2d',{willReadFrequently:true});
                      const pixel=color=>{ctx.clearRect(0,0,1,1);ctx.fillStyle=color;ctx.fillRect(0,0,1,1);return [...ctx.getImageData(0,0,1,1).data]};
                      const gray=c=>Math.max(...c.slice(0,3))-Math.min(...c.slice(0,3))<=1;
                      const s=e=>getComputedStyle(document.querySelector(e));
                      return ['#natural-card','#natural-panel','#natural-field','#primary','#secondary'].every(e=>gray(pixel(s(e).borderTopColor)))&&gray(pixel(s('#disabled').backgroundColor));
                    }''')
                    check(label+'neutral borders and disabled state',state)
                    contrast='''(selector)=>{
                      const el=document.querySelector(selector),s=getComputedStyle(el),canvas=document.createElement('canvas');canvas.width=canvas.height=1;
                      const ctx=canvas.getContext('2d',{willReadFrequently:true});
                      const pix=color=>{ctx.clearRect(0,0,1,1);ctx.fillStyle=color;ctx.fillRect(0,0,1,1);return [...ctx.getImageData(0,0,1,1).data].slice(0,3)};
                      const lum=v=>v.map(x=>{x/=255;return x<=.04045?x/12.92:((x+.055)/1.055)**2.4}).reduce((a,x,i)=>a+x*[.2126,.7152,.0722][i],0);
                      const background=s.backgroundColor==='rgba(0, 0, 0, 0)'?getComputedStyle(document.querySelector('#natural')).backgroundColor:s.backgroundColor;
                      const bg=lum(pix(background)),fg=lum(pix(s.color));
                      return {contrast:(Math.max(bg,fg)+.05)/(Math.min(bg,fg)+.05),lum:bg,width:el.offsetWidth,height:el.offsetHeight};
                    }'''
                    check(label+'link text contrast',page.evaluate(contrast,'#link')['contrast']>=7)
                    check(label+'neutral link ink',srgb_color(css('#link','color')),'rgb(0, 0, 0)' if scheme=='light' else 'rgb(255, 255, 255)')
                    for selector in ('#primary','#secondary'):
                        page.mouse.move(1279,899)
                        rest=page.evaluate(contrast,selector)
                        page.locator(selector).hover()
                        hover_state=page.evaluate(contrast,selector)
                        page.mouse.down()
                        try: press=page.evaluate(contrast,selector)
                        finally: page.mouse.up()
                        check(label+selector+' AAA label contrast',min(x['contrast'] for x in (rest,hover_state,press))>=7)
                        expected_darker=selector=='#primary' or scheme=='light'
                        check(label+selector+' progressive tonal feedback',(rest['lum']>hover_state['lum']>press['lum']) if expected_darker else (rest['lum']<hover_state['lum']<press['lum']))
                        check(label+selector+' geometry independent of color',len({(x['width'],x['height']) for x in (rest,hover_state,press)})==1)
    page.mouse.move(1279,899)
    page.emulate_media(reduced_motion='no-preference',forced_colors='none')
    # Reference colors: shared neutral foundation plus palette accents; verify each maintained color role,
    # both schemes, scoped/global adoption, and all border opacity profiles.
    palette_baseline=json.loads((ROOT/'tests'/'palette-baseline.json').read_text())
    for scoped in (False,True):
        file='uibms'+('.scoped' if scoped else '')+'.full.min.css'
        marker='data-uibms' if scoped else ''
        cases=''.join(f'<section data-test-palette="{name}" data-palette="{name}" data-theme="{theme}"><span></span><a href="#link-test">Link</a><div data-palette="natural"><a href="#link-test">Nested natural</a><div data-palette="ocean"><a href="#link-test">Nested ocean</a></div></div></section>' for name in (*palette_baseline,'default','root') for theme in ('light','dark'))
        markup=f'<!doctype html><link rel="stylesheet" href="/dist/{file}"><main {marker}>{cases}</main>'
        load([file],scoped,markup)
        result=page.evaluate('''baseline=>{
            const failures=[],c=document.createElement('canvas');c.width=c.height=1;
            const ctx=c.getContext('2d',{willReadFrequently:true});
            const pixel=value=>{ctx.clearRect(0,0,1,1);ctx.fillStyle='#ff00ff';ctx.fillStyle=value;ctx.fillRect(0,0,1,1);return [...ctx.getImageData(0,0,1,1).data]};
            const close=(a,b)=>a.every((x,i)=>Math.abs(x-b[i])<=1);
            const lum=v=>v.slice(0,3).map(x=>{x/=255;return x<=.04045?x/12.92:((x+.055)/1.055)**2.4}).reduce((a,x,i)=>a+x*[.2126,.7152,.0722][i],0);
            const contrast=(a,b)=>(Math.max(lum(a),lum(b))+.05)/(Math.min(lum(a),lum(b))+.05);
            let count=0,maxDelta=0;
            for(const e of document.querySelectorAll('[data-test-palette]')){
                const id=e.dataset.testPalette,theme=e.dataset.theme,i=theme==='dark'?1:0;
                if(id==='root')e.removeAttribute('data-palette');
                const ref=baseline[id]||baseline.natural,probe=e.firstElementChild;
                for(const [role,pair] of Object.entries(ref)){
                    probe.style.color='var(--color-'+role+')';
                    const cs=getComputedStyle(probe),raw=cs.getPropertyValue('--color-'+role),actual=pixel(cs.color),expected=pixel(pair[i]);
                    count++;maxDelta=Math.max(maxDelta,...actual.map((x,j)=>Math.abs(x-expected[j])));
                    if(!raw.includes('oklch(')||!close(actual,expected))failures.push({id,theme,role,actual,expected,raw});
                }
                // Approved action fills are retained exactly; require AA for every
                // button state, AAA for accent ink, and a visible control boundary.
                const resolve=expression=>{probe.style.color=expression;return pixel(getComputedStyle(probe).color)};
                const ink=resolve('var(--color-accent-ink)'),on=resolve('var(--color-on-accent)');
                const neutral=['root','natural','default'].includes(id);
                const link=pixel(getComputedStyle(e.querySelector(':scope > a')).color);
                const neutralInk=pixel(theme==='light'?'#000000':'#ffffff');
                if(!close(link,neutral?neutralInk:ink))failures.push({id,theme,check:'link ink',link});
                const nestedNatural=e.querySelector(':scope > div > a');
                if(!close(pixel(getComputedStyle(nestedNatural).color),neutralInk))failures.push({id,theme,check:'nested natural link'});
                const nestedOcean=e.querySelector(':scope > div > div > a');
                const oceanLink=pixel(getComputedStyle(nestedOcean).color);
                const oceanExpected=pixel(theme==='light'?'oklch(41% 0.08 235)':'oklch(80% 0.11 235)');
                if(!close(oceanLink,oceanExpected))failures.push({id,theme,check:'nested ocean link'});
                const strong=resolve('var(--color-border-strong)');
                for(const role of ['background','surface','surface-subtle']){
                    const surface=resolve('var(--color-'+role+')');
                    if(contrast(strong,surface)<3)failures.push({id,theme,role,check:'control boundary contrast'});
                    if(contrast(ink,surface)<7)failures.push({id,theme,role,check:'accent ink AAA contrast'});
                }
                for(const expression of ['var(--color-accent)','color-mix(in oklab, var(--color-accent), oklch(0% 0 0) 5%)','color-mix(in oklab, var(--color-accent), oklch(0% 0 0) 12%)']){
                    const fill=resolve(expression);
                    if(contrast(fill,on)<4.5)failures.push({id,theme,expression,check:'action label AA contrast'});
                }
                for(const [profile,subtle,normal] of [['default',.22,.5],['subtle',.12,.28],['strong',1,1]]){
                    e.dataset.border=profile;
                    for(const [role,alpha] of [['border-subtle',subtle],['border',normal]]){
                        probe.style.color='var(--color-'+role+')';
                        const actual=pixel(getComputedStyle(probe).color),expected=pixel('color-mix(in srgb, '+ref['border-strong'][i]+' '+(alpha*100)+'%, transparent)');
                        if(!close(actual,expected))failures.push({id,theme,profile,role,actual,expected});
                    }
                }
                probe.style.color='oklch(65% 0.18 250 / 50%)';
                if(Math.abs(pixel(getComputedStyle(probe).color)[3]-128)>1)failures.push({id,theme,alpha:'OKLCH slash alpha'});
            }
            return {count,maxDelta,failures};
        }''',palette_baseline)
        check(file+' palette references match rendered colors and alpha',result['failures'],[])
        check(file+' complete palette comparison',result['count'],260)
        print('Palette maximum rendered channel delta',result['maxDelta'],flush=True)
    # All 40 independent extensions in their actual global/scoped and readable/minified files.
    accent={'ocean':'rgb(51, 180, 242)','forest':'rgb(45, 203, 101)','gold':'rgb(248, 157, 21)','bordeaux':'rgb(174, 4, 64)','royal':'rgb(109, 40, 205)','slate':'rgb(54, 93, 137)','terracotta':'rgb(253, 124, 90)'}
    for scoped in (False,True):
        for mini in (False,True):
            mode=('.scoped' if scoped else '')+('.min' if mini else '')+'.css'
            core='uibms'+mode
            marker='data-uibms' if scoped else ''
            for name,color in accent.items():
                ext='extensions/palettes/'+name+mode
                markup='<!doctype html><link rel="stylesheet" href="/dist/'+core+'"><link rel="stylesheet" href="/dist/'+ext+'"><div '+marker+' data-theme="light" data-palette="'+name+'"><button id="ext">Inside</button></div><div data-palette="'+name+'" id="host">Outside</div>'
                load([core,ext],scoped,markup)
                check(ext+' separate palette accent',accent_color('#ext'),color)
                page.mouse.move(1279,899);page.wait_for_timeout(320)
                check(ext+' separate palette button surface',css('#ext','background-color'),resting_button_color('#ext'))
                if scoped: check(ext+' host unaffected',css('#host','--color-accent'),'')
            for name,t in [('minimal','0.1s'),('fluid','0.28s'),('dynamic','0.22s')]:
                ext='extensions/profiles/effects-'+name+mode
                markup='<!doctype html><link rel="stylesheet" href="/dist/'+ext+'"><link rel="stylesheet" href="/dist/'+core+'"><div '+marker+' data-effects="'+name+'"><button id="ext">Inside</button></div><div data-effects="'+name+'" id="host">Outside</div>'
                load([ext,core],scoped,markup);check(ext+' separate motion, extension first',css('#ext','transition-duration'),t)
                if scoped:check(ext+' host unaffected',css('#host','--signature-time'),'')
    # Optical geometry is calculated from inherited tokens, not fixed pixels.
    # Check every principal distribution in a single document per variant.
    icon='<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10"/></svg>'
    for scoped in (False,True):
        for full in (False,True):
            for mini in (False,True):
                file='uibms'+('.scoped' if scoped else '')+('.full' if full else '')+('.min' if mini else '')+'.css'
                marker='data-uibms' if scoped else ''
                groups=[]
                sized_icon=icon.replace('viewBox=', 'width="20" height="20" viewBox=')
                for density in ('compact','default','spacious'):
                    for direction in ('ltr','rtl'):
                        for size in (12,24):
                            for shape in ('sharp','default','pill'):
                                style=f'font-size:{size}px;line-height:1.6'
                                if shape=='pill':style+=';--radius:calc(var(--target-size) + 1lh + var(--space))'
                                groups.append(f'<section data-density="{density}" dir="{direction}" data-shape="{shape if shape!="pill" else "default"}" data-test-shape="{shape}" style="{style}"><button data-test="leading">{icon}<span>Approve</span></button><button data-test="trailing"><span>Approve</span>{icon}</button><button data-test="only" aria-label="Approve">{icon}</button><button data-test="label"><span>Approve</span></button><button data-test="plain">Approve</button><button data-test="sized">{sized_icon}<span>Approve</span></button></section>')
                load([file],scoped,'<!doctype html><link rel="stylesheet" href="/dist/'+file+'"><main '+marker+'>'+''.join(groups)+'</main>')
                result=page.evaluate('''()=>{
                    const metric=CSS.supports('inline-size','1lh'),near=(a,b)=>Math.abs(a-b)<.8,failures=[];
                    for(const group of document.querySelectorAll('[data-test-shape]')){
                      const get=key=>group.querySelector('[data-test="'+key+'"]'),s=e=>getComputedStyle(e),box=e=>e.getBoundingClientRect();
                      const a=get('leading'),b=get('trailing'),o=get('only'),l=get('label'),p=get('plain'),x=get('sized');
                      const sa=s(a),ia=a.querySelector('svg'),ib=b.querySelector('svg'),label=a.querySelector('span'),border=parseFloat(sa.borderTopWidth),lh=parseFloat(sa.lineHeight);
                      const tangent=e=>Math.min(parseFloat(s(e).borderTopLeftRadius),box(e).height/2,box(e).width/2);
                      const safe=e=>parseFloat(s(e).paddingInlineStart)+parseFloat(s(e).borderInlineStartWidth)>=tangent(e)-.8&&parseFloat(s(e).paddingInlineEnd)+parseFloat(s(e).borderInlineEndWidth)>=tangent(e)-.8;
                      const actual=[near(box(ia).width,metric?lh:parseFloat(sa.fontSize)),near(box(ia).height,box(ia).width),near(box(ib).width,box(ia).width),near(box(o).width,box(o).height),
                        box(a).height>=43.5,safe(a),safe(b),safe(l),safe(p),near(box(x.querySelector('svg')).width,20),
                        near(parseFloat(s(l).paddingInlineStart),parseFloat(s(p).paddingInlineStart))];
                      if(actual.some(x=>!x))failures.push({shape:group.dataset.testShape,density:group.dataset.density,dir:group.dir,size:sa.fontSize,failed:actual.map((ok,i)=>ok?null:i).filter(i=>i!==null)});
                      // The optional material engine appends an aria-hidden span.
                      const original=s(a).paddingInlineStart,decoration=document.createElement('span');decoration.setAttribute('aria-hidden','true');decoration.style.position='absolute';a.append(decoration);
                      if(s(a).paddingInlineStart!==original)failures.push({decoration:'changed icon geometry'});
                    }
                    return failures;
                }''')
                check(file+' tangent button geometry, density, typography, direction, explicit size and decorative layer',result,[])
    # A bounded local workload for comparison, not a real-device performance claim.
    for file in ('uibms.min.css','uibms.full.min.css','uibms.scoped.min.css','uibms.scoped.full.min.css'):
        scoped='scoped' in file; marker='data-uibms' if scoped else ''
        markup='<!doctype html><link rel="stylesheet" href="/dist/'+file+'"><main '+marker+' data-theme="light" id="app"><div class="grid">'+('<article class="card stack"><h2>Workspace</h2><p>Sample content</p><button>Continue</button></article>'*500)+'</div></main>'
        load([file],scoped,markup)
        values=page.evaluate('''()=>{let a=[];let el=document.getElementById('app');for(let i=0;i<12;i++){let t=performance.now();el.dataset.theme=i%2?'light':'dark';document.body.getBoundingClientRect();getComputedStyle(el.lastElementChild.lastElementChild).backgroundColor;a.push(performance.now()-t)}return a.slice(2)}''')
        perf[file]=round(median(values),2)
    browser_version=browser.version;browser.close()
summary={'engine':args.browser,'version':browser_version,'passed':sum(x['passed'] for x in checks),'total':len(checks),'checks':checks,'synthetic_500_cards_median_ms':perf}
print('RESULT',summary['passed'],'/',summary['total'],'synthetic ms',perf,flush=True)
if args.report: args.report.write_text(json.dumps(summary,indent=2)+'\n')
if summary['passed']!=summary['total']: raise SystemExit(1)
