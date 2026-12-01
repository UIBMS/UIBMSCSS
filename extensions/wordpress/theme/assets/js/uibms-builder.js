// WP-04: administration status only. Native form submission and CSS
// provide preview/publish/device behavior even without this enhancement.
(function () {
    'use strict';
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
