// Optional native disclosure / responsive drawer lifecycle. CSS owns layout.
// Move the existing authored list, never clone it or recreate its links.
const owner='nav:is(.nav-horizontal,.nav-vertical,.nav-mega)';
const instances=new WeakMap();
const mounted=new WeakMap();
const children=(element,selector)=>Array.from(element.children).filter(e=>e.matches(selector));
const directList=nav=>children(nav,'ul')[0];
const closeGroups=nav=>nav.querySelectorAll('li > details[open]').forEach(group=>group.open=false);
const plainActivation=e=>e.button===0&&!e.metaKey&&!e.ctrlKey&&!e.altKey&&!e.shiftKey&&!e.defaultPrevented;

export async function mountNavigation(root=document) {
    if(instances.has(root))return instances.get(root);
    const task=(async()=>{
        const doc=root.ownerDocument||root,win=doc.defaultView;
        const invoker=doc.createElement('button');
        const native='commandForElement' in invoker&&'command' in invoker;
        const nativeDismiss='closedBy' in doc.createElement('dialog');
        const owners=()=>[...(root.matches?.(owner)?[root]:[]),...root.querySelectorAll(owner)];
        const records=new Map();
        let fallback=null;
        if(!native||!nativeDismiss) {
            const {mountDrawers}=await import('./drawer.mjs'+new URL(import.meta.url).search);
            // Existing drawer adapter owns native compatibility; it is shared
            // with other components and must not be destroyed by navigation.
            fallback=mountDrawers(doc);
        }
        function sync(record) {
            const {nav,list,trigger,dialog,target}=record;
            const compact=trigger.getClientRects().length>0;
            if(compact&&list.parentElement===nav) {
                closeGroups(nav);
                const focused=list.contains(doc.activeElement);
                target.append(list);
                if(focused)trigger.focus();
            } else if(!compact&&list.parentElement===target) {
                const focused=dialog.contains(doc.activeElement)||doc.activeElement===trigger;
                if(dialog.open)dialog.close();
                closeGroups(target);
                nav.insertBefore(list,record.next?.parentElement===nav?record.next:null);
                if(focused)list.querySelector('a[href],summary')?.focus();
            }
        }
        // Moving the list changes block height. Never mutate the observed
        // layout inside ResizeObserver delivery (WebKit reports loop errors).
        // CSS decides compactness; defer the lifecycle to the next frame.
        let pending=0;
        const resize=()=>{
            if(!pending)pending=win.requestAnimationFrame(()=>{
                pending=0;records.forEach(sync);
            });
        };
        const observer=win.ResizeObserver?new win.ResizeObserver(entries=>{
            if(entries.some(entry=>{
                const record=records.get(entry.target);
                if(!record)return false;
                const inline=entry.contentBoxSize?.[0]?.inlineSize??entry.contentRect.width;
                if(record.observedInline===inline)return false;
                record.observedInline=inline;return true;
            }))resize();
        }):null;
        win.addEventListener('resize',resize,{passive:true});
        function closeRecord(record) {
            if(record.dialog.open)record.dialog.close();
            closeGroups(record.target);
            if(record.list.parentElement===record.target)record.nav.insertBefore(record.list,record.next?.parentElement===record.nav?record.next:null);
            record.trigger.hidden=record.hidden;
            observer?.unobserve(record.nav);
            mounted.delete(record.nav);
        }
        function refresh(){
            for(const [nav,record] of records)if(!nav.isConnected||!root.contains(nav)) {
                closeRecord(record);records.delete(nav);
            }
            for(const nav of owners()) {
                if(records.has(nav)||mounted.has(nav))continue;
                const list=directList(nav),trigger=children(nav,'button[commandfor][command="show-modal"]')[0];
                const dialog=trigger&&doc.getElementById(trigger.getAttribute('commandfor'));
                const target=dialog?.querySelector('nav.nav-vertical');
                // A responsive owner has exactly one authored list and an
                // empty, labelled destination nav inside the existing Drawer.
                if(!list||!trigger||!dialog?.matches('dialog.drawer')||!root.contains(dialog)||
                    !target||directList(target)||typeof dialog.showModal!=='function')continue;
                const record={nav,list,trigger,dialog,target,next:list.nextSibling,hidden:trigger.hidden};
                records.set(nav,record);mounted.set(nav,record);
                trigger.hidden=false;
                observer?.observe(nav);sync(record);
            }
        }
        function keydown(event){
            if(event.key!=='Escape'||event.defaultPrevented)return;
            const group=event.target.closest?.('li > details[open]');
            const nav=group?.closest(owner);
            if(!nav||!root.contains(nav))return;
            const summary=children(group,'summary')[0];
            if(!summary)return;
            event.preventDefault();
            group.open=false;summary.focus();
        }
        function pointerdown(event){
            for(const nav of owners()) {
                if(nav.matches('.nav-vertical'))continue;
                for(const group of nav.querySelectorAll('li > details[open]')) {
                    if(group.closest(owner)===nav&&!group.contains(event.target))group.open=false;
                }
            }
        }
        function click(event){
            if(!plainActivation(event))return;
            const link=event.target.closest?.('a[href]');
            if(!link||link.hasAttribute('download')||(link.target&&link.target!=='_self'))return;
            const nav=link.closest(owner);
            if(!nav||!root.contains(nav))return;
            if(!nav.matches('.nav-vertical'))closeGroups(nav);
            for(const record of records.values())if(record.target===nav&&record.dialog.open)record.dialog.close();
        }
        function close(event){
            for(const record of records.values())if(event.target===record.dialog)closeGroups(record.target);
        }
        root.addEventListener('keydown',keydown);
        root.addEventListener('pointerdown',pointerdown);
        root.addEventListener('click',click);
        root.addEventListener('close',close,true);
        refresh();
        return {refresh,destroy(){
            records.forEach(closeRecord);records.clear();
            observer?.disconnect();
            if(pending)win.cancelAnimationFrame(pending);
            pending=0;
            win.removeEventListener('resize',resize);
            root.removeEventListener('keydown',keydown);
            root.removeEventListener('pointerdown',pointerdown);
            root.removeEventListener('click',click);
            root.removeEventListener('close',close,true);
            instances.delete(root);
        }};
    })();
    instances.set(root,task);
    try{return await task;}catch(error){instances.delete(root);throw error;}
}
