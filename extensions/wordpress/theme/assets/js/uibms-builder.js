// WP-04: administration status only. Native form submission and CSS
// provide preview/publish/device behavior even without this enhancement.
(function () {
    'use strict';
    if (document.querySelector('#uibms-theme-builder.uibms-builder-app')) return;
    // Progressive enhancement of the read-only native block catalogue.
    const catalogue=document.getElementById('uibms-block-catalogue-search');
    const search=document.getElementById('uibms-block-search');
    const count=document.getElementById('uibms-block-search-count');
    if (catalogue&&search&&count) {
        const groups=[...document.querySelectorAll('#uibms-builder-blocks .uibms-block-catalogue-category')];
        catalogue.hidden=false;
        search.addEventListener('input',()=>{
            const query=search.value.trim().toLocaleLowerCase();
            let matches=0;
            for (const group of groups) {
                let found=0;
                for (const row of group.querySelectorAll('[data-uibms-block]')) {
                    const visible=!query||row.textContent.toLocaleLowerCase().includes(query);
                    row.hidden=!visible;
                    if (visible) found++;
                }
                group.hidden=!found;
                if (query&&found) group.open=true;
                matches+=found;
            }
            count.textContent=String(matches);
        });
    }
    const form = document.getElementById('uibms-builder-form');
    const frame = document.getElementById('uibms-builder-preview-frame');
    const draftStatus = document.getElementById('uibms-builder-draft-status');
    const previewStatus = document.getElementById('uibms-builder-preview-status');
    if (!form || !draftStatus) return;
    const snapshot = () => JSON.stringify([...new FormData(form)].filter(([name]) =>
        name.startsWith('uibms_reference_appearance[') && !name.startsWith('uibms_reference_appearance[_preset_fields]')));
    const initial = snapshot();
    let previewDraft = null;
    let loading = false;
    const display = (node,key) => {
        if (node && node.dataset[key]) node.textContent = node.dataset[key];
    };
    function frameMode() {
        try {
            return frame?.contentDocument?.querySelector('meta[name="uibms-builder-preview"]')?.content;
        } catch {
            return null;
        }
    }
    function refresh() {
        const current = snapshot();
        display(draftStatus,current===initial?'clean':'dirty');
        if (!frame || !previewStatus || loading) return;
        const mode = frameMode();
        display(previewStatus,mode==='draft'?(current===previewDraft?'draft':'stale'):mode==='published'?'published':'other');
    }
    form.addEventListener('change',refresh);
    form.addEventListener('reset',()=>requestAnimationFrame(refresh));
    if (frame && previewStatus) {
        form.addEventListener('submit',event=>{
            const button=event.submitter;
            if (button?.formTarget!==frame.name) return;
            previewDraft=button.value==='draft'?snapshot():null;
            loading=true;
            display(previewStatus,'loading');
        });
        frame.addEventListener('load',()=>{
            loading=false;
            refresh();
        });
    }
})();


// WP-A01: actual native category fragments, a single in-memory form draft,
// and the existing server-validated homepage preview. No frontend runtime.
(function () {
    'use strict';
    const root=document.querySelector('#uibms-theme-builder.uibms-builder-app');
    if(!root)return;
    const find=id=>document.getElementById(id);
    const form=find('uibms-builder-form'), drafts=find('uibms-builder-draft-panels');
    const native=find('uibms-builder-native-panel'), pane=find('uibms-builder-settings-pane');
    const nav=root.querySelector('.uibms-builder-navigation'), toggle=nav.querySelector('.uibms-builder-nav-toggle');
    const status=find('uibms-builder-panel-status'), error=find('uibms-builder-error');
    const draftStatus=find('uibms-builder-draft-status'), previewStatus=find('uibms-builder-preview-status');
    const frame=find('uibms-builder-preview-frame'), resetArea=find('uibms-builder-reset-area');
    const revision=form.elements.namedItem('uibms_reference_appearance[_revision]');
    const links=[...nav.querySelectorAll('a[data-panel]')], allowed=new Set(links.map(a=>a.dataset.panel));
    const formPanels=new Set(['appearance','typography','layout','presets']);
    const cache=new Map(), baseline=new Map();
    const prefix='uibms_reference_appearance[';
    let active=null, generation=0, controller=null, saving=false, splitter=null;
    let previewTimer=0, previewBusy=false, queuedPreview=null, previewSnapshot=null, previewSubmission=null;
    const fields=()=>[...form.querySelectorAll('select[id^="uibms-appearance-"],select[id^="uibms-mode-"]')];
    const changed=()=>fields().filter(e=>baseline.get(e.name)!==e.value);
    const snapshot=()=>JSON.stringify(changed().map(e=>[e.name,e.value]).sort((a,b)=>a[0].localeCompare(b[0])));
    const dirty=()=>changed().length>0;
    const say=(node,key)=>{if(node?.dataset[key])node.textContent=node.dataset[key];};
    function alert(message=''){
        error.textContent=message;
        error.hidden=!message;
    }
    function refresh(){
        if(!saving)say(draftStatus,dirty()?'dirty':'clean');
    }
    function mode(){
        try{return frame?.contentDocument?.querySelector('meta[name="uibms-builder-preview"]')?.content;}
        catch{return null;}
    }
    function previewState(){
        if(previewBusy)return;
        const actual=mode();
        say(previewStatus,actual==='draft'?(snapshot()===previewSnapshot?'draft':'stale'):actual==='published'?'published':'other');
    }
    function requestPreview(kind='draft'){
        clearTimeout(previewTimer);
        const button=find(kind==='draft'?'uibms-builder-preview-draft':'uibms-builder-preview-published');
        if(!frame||!button)return;
        if(previewBusy||saving){queuedPreview=kind;return;}
        previewBusy=true;
        previewSnapshot=kind==='draft'?snapshot():null;
        say(previewStatus,'loading');
        // Submit only the actual selected profile controls and the existing
        // preview nonce/revision. Large unsaved preset forms are not sent.
        const submission=document.createElement('form');
        submission.hidden=true;submission.method='POST';
        submission.action=button.formAction;submission.target=frame.name;
        const pairs=[
            ['uibms_builder_preview',kind],
            ['uibms_builder_preview_nonce',form.elements.namedItem('uibms_builder_preview_nonce').value],
            [prefix+'_form]','1'],[prefix+'_revision]',revision.value],
            ...fields().map(e=>[e.name,e.value])
        ];
        for(const [name,value] of pairs){
            const input=document.createElement('input');input.type='hidden';input.name=name;input.value=value;
            submission.append(input);
        }
        // Keep the native form connected until navigation finishes. Removing
        // it in the submission task can cancel the browser's targeted POST.
        root.append(submission);previewSubmission=submission;
        try{submission.submit();}
        catch{previewBusy=false;previewSubmission.remove();previewSubmission=null;say(previewStatus,'other');}
    }
    function autoPreview(){
        clearTimeout(previewTimer);
        if(!frame)return;
        previewTimer=setTimeout(()=>requestPreview('draft'),350);
    }
    frame?.addEventListener('load',()=>{
        previewSubmission?.remove();previewSubmission=null;
        previewBusy=false;previewState();
        if(queuedPreview&&!saving){const next=queuedPreview;queuedPreview=null;requestPreview(next);}
    });
    function updateChoices(container){
        for(const select of container.querySelectorAll('select[id^="uibms-appearance-"]')){
            const choices=select.parentElement.querySelector('.uibms-builder-choices');
            if(choices)for(const radio of choices.querySelectorAll('input[type=radio]'))radio.checked=radio.value===select.value;
        }
    }
    function visualSample(axis,option){
        let data={};
        try{data=JSON.parse(option.dataset.preview||'{}');}catch{}
        const sample=document.createElement('span');
        sample.className='uibms-builder-sample';
        sample.dataset.axis=axis;sample.dataset.value=option.value;
        sample.setAttribute('aria-hidden','true');
        const measure=document.createElement('small');
        const value=(key,pattern)=>typeof data[key]==='string'&&pattern.test(data[key])?data[key]:null;
        const length=/^(?:0|(?:\d+(?:\.\d+)?|\.\d+)(?:px|rem))$/;
        const percentage=/^(?:\d+(?:\.\d+)?|\.\d+)%$/;
        if(axis==='palette'){
            for(const color of data.colors||[]){
                if(!/^#[0-9a-f]{6}$/i.test(color))continue;
                const chip=document.createElement('i');chip.style.backgroundColor=color;sample.append(chip);
            }
        }else if(axis==='density'){
            const space=value('--space',length);
            if(space){sample.style.setProperty('--uibms-sample-space',space);measure.textContent=space;}
            for(let i=0;i<3;i++)sample.append(document.createElement('i'));
        }else if(axis==='shape'){
            const radius=value('--radius',length);
            if(radius){sample.style.setProperty('--uibms-sample-radius',radius);measure.textContent=radius;}
            sample.append(document.createElement('i'));
        }else if(axis==='border'){
            const strength=value('--border-intensity',percentage);
            if(strength){sample.style.setProperty('--uibms-sample-border',strength);measure.textContent=strength;}
            sample.append(document.createElement('i'));
        }else if(axis==='shadow'){
            const scale=value('--_uibms-shadow-scale',/^(?:\d+(?:\.\d+)?|\.\d+)$/);
            if(scale){sample.style.setProperty('--uibms-sample-shadow',scale);measure.textContent=scale+'×';}
            sample.append(document.createElement('i'));
        }else if(axis==='typography'){
            sample.textContent='Aa';
            // Generated font stacks only; custom CSS is not accepted.
            if(typeof data['--font-family']==='string')sample.style.fontFamily=data['--font-family']==='var(--font-family-mono)'?'var(--font-family-mono, monospace)':data['--font-family'];
            if(data['--heading-weight'])sample.style.fontWeight=data['--heading-weight'];
            if(data['--font-size'])measure.textContent=data['--font-size'];
        }else if(axis==='site-layout'){
            sample.append(document.createElement('i'));
        }else if(axis==='theme'){
            const icon=document.createElement('span');
            icon.className='dashicons dashicons-'+({auto:'desktop',light:'lightbulb',dark:'cloud'}[option.value]||'admin-appearance');
            sample.append(icon);
        }else if(axis==='effects'){
            const duration=value('--signature-time',/^\d+(?:\.\d+)?ms$/);
            if(duration)measure.textContent=duration;
            sample.append(document.createElement('i'));
        }
        return [sample,measure];
    }
    function enhanceProfile(container){
        for(const row of container.querySelectorAll('.uibms-builder-setting[data-axis]')){
            const axis=row.dataset.axis,select=row.querySelector('select[id^="uibms-appearance-"]');
            if(!select)continue;
            const label=row.querySelector('th label');
            const choices=document.createElement('fieldset');
            choices.className='uibms-builder-choices';
            const legend=document.createElement('legend');legend.className='screen-reader-text';
            legend.textContent=label.textContent;choices.append(legend);
            const title=document.createElement('span');title.textContent=label.textContent;label.replaceWith(title);
            for(const option of select.options){
                const card=document.createElement('label');
                card.className='uibms-builder-choice';
                const radio=document.createElement('input');
                radio.type='radio';radio.name='uibms-choice-'+axis;radio.value=option.value;
                radio.checked=option.selected;radio.defaultChecked=option.defaultSelected;
                const [sample,measure]=visualSample(axis,option);
                const name=document.createElement('span');name.className='uibms-builder-choice-name';name.textContent=option.textContent;
                card.append(radio,sample,name);
                if(measure.textContent)card.append(measure);
                choices.append(card);
                radio.addEventListener('change',()=>{
                    if(!radio.checked)return;
                    select.value=radio.value;
                    select.dispatchEvent(new Event('change',{bubbles:true}));
                });
            }
            select.hidden=true;select.setAttribute('aria-hidden','true');
            select.after(choices);
        }
        for(const field of fields())if(!baseline.has(field.name))baseline.set(field.name,field.value);
    }
    function enhanceCatalogue(container){
        const searchForm=container.querySelector('#uibms-block-catalogue-search');
        const search=container.querySelector('#uibms-block-search');
        const count=container.querySelector('#uibms-block-search-count');
        if(!searchForm||!search||!count)return;
        searchForm.hidden=false;
        const groups=[...container.querySelectorAll('.uibms-block-catalogue-category')];
        search.addEventListener('input',()=>{
            const query=search.value.trim().toLocaleLowerCase();let matches=0;
            for(const group of groups){
                let found=0;
                for(const row of group.querySelectorAll('[data-uibms-block]')){
                    const visible=!query||row.textContent.toLocaleLowerCase().includes(query);
                    row.hidden=!visible;if(visible)found++;
                }
                group.hidden=!found;if(query&&found)group.open=true;matches+=found;
            }
            count.textContent=String(matches);
        });
    }
    // Preserve the actual text input as the authoritative custom value.
    // The range is only a convenient control for the already validated
    // number grammar; it neither changes limits nor creates a new setting.
    function enhancePresets(container){
        for(const field of container.querySelectorAll('input[inputmode=decimal]')){
            const match=field.name.match(/\[_preset_fields\]\[(border|shadow)\]\[[^\]]+\]\[values\]\[(intensity|subtle|scale)\]$/);
            if(!match)continue;
            const label=field.parentElement.querySelector('label');
            const range=document.createElement('input');
            range.type='range';range.min='0';range.max=match[1]==='border'?'100':'3';
            range.step=match[1]==='border'?'1':'0.01';range.defaultValue=field.value;range.value=field.value;
            range.setAttribute('aria-label',label?.textContent||'');
            range.addEventListener('input',()=>{field.value=range.value;});
            field.addEventListener('input',()=>{if(field.value.trim()!==''&&Number.isFinite(Number(field.value)))range.value=field.value;});
            field.after(range);
        }
        for(const field of container.querySelectorAll('input[placeholder="#rrggbb"]')){
            const color=document.createElement('input');color.type='color';
            const label=field.parentElement.querySelector('label');
            color.setAttribute('aria-label',label?.textContent||'');
            // Blank still means inherit base; the picker does not set it
            // until the user actually chooses a color.
            if(/^#[0-9a-f]{6}$/i.test(field.value)){color.defaultValue=field.value;color.value=field.value;}
            color.addEventListener('input',()=>{field.value=color.value;});
            field.addEventListener('input',()=>{if(/^#[0-9a-f]{6}$/i.test(field.value))color.value=field.value;});
            field.after(color);
        }
    }
    async function ajax(action,data=new FormData(),signal){
        data.set('action','uibms_reference_builder_'+action);
        data.set('uibms_builder_nonce',root.dataset.nonce);
        const response=await fetch(root.dataset.ajax,{method:'POST',body:data,credentials:'same-origin',cache:'no-store',signal});
        let result;
        try{result=await response.json();}catch{throw new Error(action==='save'?root.dataset.saveError:root.dataset.loadError);}
        if(!response.ok||!result.success)throw new Error(result?.data?.message||(action==='save'?root.dataset.saveError:root.dataset.loadError));
        return result.data;
    }
    function updateURL(panel,push){
        const url=new URL(location.href);
        url.searchParams.set('uibms-panel',panel);url.searchParams.delete('uibms-transfer');url.hash='';
        if(push&&url.href!==location.href)history.pushState(null,'',url);
        else if(url.href!==location.href)history.replaceState(null,'',url);
    }
    function show(panel,node,{push=true,focus=true}={}){
        for(const item of cache.values())item.hidden=item!==node;
        if(formPanels.has(panel))native.replaceChildren();
        node.hidden=false;
        if(resetArea)resetArea.hidden=panel!=='appearance';
        active=panel;root.dataset.panel=panel;
        for(const link of links){
            if(link.dataset.panel===panel)link.setAttribute('aria-current','page');
            else link.removeAttribute('aria-current');
        }
        status.textContent='';pane.removeAttribute('aria-busy');
        updateURL(panel,push);refresh();splitter?.refresh();
        if(focus){
            pane.scrollTop=0;
            const heading=node.querySelector('h2')||node;
            heading.tabIndex=-1;heading.focus({preventScroll:true});
        }
    }
    async function navigate(panel,{push=true,focus=true,force=false,data=null}={}){
        if(!allowed.has(panel)||(saving&&!force))return false;
        const ticket=++generation;
        controller?.abort();controller=new AbortController();
        alert();
        if(formPanels.has(panel)&&cache.has(panel)&&!force){
            show(panel,cache.get(panel),{push,focus});return true;
        }
        pane.setAttribute('aria-busy','true');status.textContent=root.dataset.loading;
        try{
            const payload=data||new FormData();
            payload.set('panel',panel);payload.set('revision',revision.value);
            const result=await ajax('panel',payload,controller.signal);
            if(ticket!==generation)return false;
            if(result.panel!==panel||typeof result.html!=='string')throw new Error(root.dataset.loadError);
            // Only escaped HTML from our authenticated, allowlisted native
            // renderer. Inert script nodes are not evaluated.
            const node=document.createElement('div');node.dataset.builderPanel=panel;
            const template=document.createElement('template');template.innerHTML=result.html;
            node.append(template.content);
            if(formPanels.has(panel)){
                cache.get(panel)?.remove();cache.set(panel,node);drafts.append(node);
                enhanceProfile(node);if(panel==='presets')enhancePresets(node);
            }else{
                native.replaceChildren(node);enhanceCatalogue(node);
            }
            show(panel,node,{push,focus});return true;
        }catch(e){
            if(ticket!==generation||e.name==='AbortError')return false;
            pane.removeAttribute('aria-busy');status.textContent='';
            alert(e.message||root.dataset.loadError);
            const retry=document.createElement('button');retry.type='button';retry.className='button';retry.textContent=root.dataset.retry;
            retry.addEventListener('click',()=>navigate(panel,{push,focus,force,data}));
            status.append(retry);return false;
        }
    }
    function busy(value){
        saving=value;
        // The serialized request was captured before disabling controls.
        // Prevent a second write or a category switch during confirmation.
        for(const button of root.querySelectorAll('#uibms-builder-toolbar-actions button,#uibms-builder-preview-published'))button.disabled=value;
        nav.inert=value;pane.inert=value;
        if(value)draftStatus.textContent=root.dataset.saving;
        else refresh();
    }
    function resetCache(nextRevision){
        if(!/^[a-f0-9]{64}$/.test(nextRevision))throw new Error(root.dataset.saveError);
        generation++;controller?.abort();
        revision.value=nextRevision;revision.defaultValue=nextRevision;
        cache.clear();baseline.clear();drafts.replaceChildren();native.replaceChildren();
    }
    async function afterSave(result,panel){
        resetCache(result.revision);
        await navigate(panel,{push:false,focus:false,force:true});
        queuedPreview='published';
    }
    function savePayload(button){
        const data=new FormData();
        const preset=button?.name===prefix+'_preset_action]'?button.value.split(':'):null;
        const fieldPrefix=preset&&preset.length===3?prefix+'_preset_fields]['+preset[1]+']['+preset[2]+']':null;
        for(const [name,value] of new FormData(form)){
            if(!name.startsWith(prefix))continue;
            if(name.startsWith(prefix+'_preset_fields]')&&(!fieldPrefix||!name.startsWith(fieldPrefix+'[')))continue;
            data.append(name,value);
        }
        if(button?.name)data.set(button.name,button.value);
        return data;
    }
    async function save(button){
        if(saving)return;
        const separate=button?.name?.startsWith(prefix);
        if(separate&&dirty()&&!window.confirm(root.dataset.dirtyConfirm))return;
        const panel=active||'appearance',data=savePayload(button);
        clearTimeout(previewTimer);queuedPreview=null;alert();busy(true);
        try{
            const result=await ajax('save',data);
            await afterSave(result,panel);
        }catch(e){alert(e.message||root.dataset.saveError);}
        finally{
            busy(false);
            if(queuedPreview&&!previewBusy){const next=queuedPreview;queuedPreview=null;requestPreview(next);}
        }
    }
    form.addEventListener('submit',event=>{
        event.preventDefault();
        const button=event.submitter;
        if(frame&&button&&button.formTarget===frame.name)requestPreview(button.value);
        else save(button);
    });
    form.addEventListener('change',event=>{
        if(!fields().includes(event.target))return;
        updateChoices(form);refresh();autoPreview();
    });
    form.addEventListener('reset',()=>{
        requestAnimationFrame(()=>{updateChoices(form);refresh();requestPreview('published');});
    });
    native.addEventListener('submit',async event=>{
        const target=event.target;
        if(target.id==='uibms-transfer-import'||target.id==='uibms-transfer-history'){
            event.preventDefault();
            const data=new FormData(target);
            if(event.submitter?.name)data.set(event.submitter.name,event.submitter.value);
            await navigate(active,{push:false,force:true,data});return;
        }
        if(target.id!=='uibms-transfer-confirm')return; // ordinary file downloads remain native.
        event.preventDefault();
        if(saving||(dirty()&&!window.confirm(root.dataset.dirtyConfirm)))return;
        const data=new FormData(target),panel=active;
        data.set('uibms_builder_ajax','1');
        clearTimeout(previewTimer);queuedPreview=null;alert();busy(true);
        try{
            // A hidden input named action shadows HTMLFormElement.action.
            // Read the native form attribute, not its named DOM property.
            const endpoint=target.getAttribute('action');
            if(!endpoint)throw new Error(root.dataset.saveError);
            const response=await fetch(endpoint,{method:'POST',body:data,credentials:'same-origin',cache:'no-store'});
            const result=await response.json();
            if(!response.ok||!result.success)throw new Error(root.dataset.saveError);
            await afterSave(result.data,panel);
        }catch(e){alert(root.dataset.saveError);}
        finally{
            busy(false);
            if(queuedPreview&&!previewBusy){const next=queuedPreview;queuedPreview=null;requestPreview(next);}
        }
    });
    native.addEventListener('click',event=>{
        if(event.target.closest('[data-uibms-cancel-review]')){
            event.preventDefault();navigate(active,{push:false,force:true});
        }
    });
    nav.addEventListener('click',event=>{
        const link=event.target.closest('a[data-panel]');
        if(!link||event.button!==0||event.ctrlKey||event.metaKey||event.shiftKey||event.altKey)return;
        event.preventDefault();
        navigate(link.dataset.panel).then(ok=>{
            if(ok&&toggle.getClientRects().length)toggle.setAttribute('aria-expanded','false');
        });
    });
    toggle.addEventListener('click',()=>toggle.setAttribute('aria-expanded',String(toggle.getAttribute('aria-expanded')!=='true')));
    window.addEventListener('popstate',()=>{
        const panel=new URL(location.href).searchParams.get('uibms-panel')||'appearance';
        navigate(panel,{push:false});
    });
    window.addEventListener('beforeunload',event=>{
        if(dirty()){event.preventDefault();event.returnValue='';}
    });
    import(root.dataset.splitModule).then(({mountSplitWorkspace})=>{
        splitter=mountSplitWorkspace(root.querySelector('.uibms-builder-split'),{minStart:260,minEnd:280});
    }).catch(()=>{ /* CSS retains both panes and the native responsive fallback. */ });
    const oldAnchor=location.hash.match(/^#uibms-builder-([a-z-]+)$/)?.[1];
    navigate(allowed.has(oldAnchor)?oldAnchor:root.dataset.panel,{push:false,focus:false});
})();
