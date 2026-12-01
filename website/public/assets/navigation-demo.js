const revision=new URL(import.meta.url).search;
const [{mountNavigation},{setupDemoAppearance}]=await Promise.all([
    import('../engines/components/navigation.mjs'+revision),
    import('./appearance-engines.js'+revision)
]);
// Appearance is shared with the documentation and the other full-page demos.
setupDemoAppearance(revision);
await mountNavigation(document);

// Application-owned location state. The original list is moved, not copied,
// so there is only one set of current-location links in either layout.
const links=[...document.querySelectorAll('#navigation-demo-list a[href^="#"]')];
function syncLocation(){
    const current=location.hash||'#overview';
    for(const link of links){
        if(link.getAttribute('href')===current)link.setAttribute('aria-current','location');
        else link.removeAttribute('aria-current');
    }
}
syncLocation();
window.addEventListener('hashchange',syncLocation);
