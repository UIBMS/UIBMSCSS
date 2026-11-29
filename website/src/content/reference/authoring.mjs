import {iconGroups, icons} from '../../../../tools/icons/icon-catalogue.mjs';
import {menuIcon} from '../../lib/menu-icon.mjs';
import {staticSparkline} from '../../lib/sparkline.mjs';
import {profiles,configDetails,titleCase} from '../../lib/config.mjs';
import {framework} from '../../lib/contract.mjs';
import {expressivePalettes,oklch,paletteRoles} from '../../lib/expressive-palettes.mjs';
// A single authoritative navigation/content catalog. Trusted authored HTML only.
const section=(title,body,examples=[],extra={})=>({title,body,examples,...extra});
const example=(label,html,extra={})=>({label,html,code:html,lang:'html',...extra});
const snippet=(label,code,lang='html')=>({label,code,lang});
// Shared consumer example: native dialog commands first, optional fallback only.
const drawerFallback=`const invoker = document.createElement('button');
if (!('commandForElement' in invoker && 'command' in invoker &&
      'closedBy' in document.createElement('dialog'))) {
  const {mountDrawers} = await import('./engines/components/drawer.mjs');
  mountDrawers(document);
}`;
const page=(slug,title,description,sections,extra={})=>({slug,title,description,sections:sections.map(section=>({
  ...section,examples:section.examples.map(item=>item.code===undefined?{...item,code:item.html}:item)
})),...extra});
const doc=(slug,title,description,sections,extra={})=>page('docs/'+slug,title,description,sections,extra);
const componentDoc=(slug,title,description,sections,stylesheet=slug)=>doc(slug,title,description,sections,{stylesheets:['components/'+stylesheet+'.css']});
const notice='This is a development release candidate. Browser support and full accessibility conformance have not been certified.';
const table=(heads,rows)=>`<div data-site-table-scroll data-site-reference-table role="region" tabindex="0" aria-label="${heads.join(' / ')}"><table><thead><tr>${heads.map(h=>`<th scope="col">${h}</th>`).join('')}</tr></thead><tbody>${rows.map(row=>`<tr>${row.map((cell,i)=>i===0?`<th scope="row">${cell}</th>`:`<td>${cell}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
const mono=s=>`<code>${s}</code>`;
export {iconGroups,icons,menuIcon,staticSparkline,profiles,configDetails,titleCase,framework,expressivePalettes,oklch,paletteRoles,section,example,snippet,drawerFallback,page,doc,componentDoc,notice,table,mono};
