import {expressivePalettes} from './expressive-palettes.mjs';
export const configDetails={
 material:{description:'Choose an optional physical material independently of layout and effects.',values:[['default','Restore native/core surface styling.'],['liquid-silicone','Opt-in translucent silicone, elastic contour and optional custom pickers.']],note:'The optional Material Engine is required for deformation. Explicit default opts a subtree out. See the Liquid silicone and Form Engine reference for supported elements and limitations.'},
 theme:{description:'Control the light, dark or operating-system color scheme.',values:[['auto','Follow the browser/system color scheme.'],['light','Force the light scheme in this context.'],['dark','Force the dark scheme in this context.']],note:'Theme and palette are independent. Explicit nested themes establish their own color context.'},
 palette:{description:'Choose coordinated semantic colors, independently of the color scheme.',values:[['natural','Pure white light surfaces, near-black neutral dark surfaces and golden yellow action accent; included in standard.'],['default','Restore the natural palette.'],...['ocean','gold','forest','bordeaux','slate','royal','terracotta'].map(v=>[v,'Optional palette; included in full or load its extension.']),...expressivePalettes.map(p=>[p.id,p.description+'; experimental OKLCH palette.'])],note:'All palettes use the same pure white light backgrounds and near-black neutral dark backgrounds. Default and Gold keep their accent in both schemes; the other maintained palettes use deeper dark-mode accents. All maintained palette colors use OKLCH. No mandatory color-area proportions. The standard distribution includes natural. The five expressive palettes are experimental documentation extensions, not yet part of the released bundles. Unknown or unloaded palettes inherit.'},
 density:{description:'Adjust contextual spacing without reducing native target sizes.',values:[['default','1rem spacing.'],['auto','1rem; 1.5rem for coarse pointers.'],['compact','0.75rem spacing.'],['spacious','1.5rem spacing.']],note:'The --target-size token does not shrink with density. Actual touch device behavior should be verified.'},
 shape:{description:'Control the shared geometry radius.',values:[['default','0.5rem'],['sharp','0px'],['soft','0.25rem'],['rounded','0.75rem'],['organic','1rem']],note:'Controls consume the base radius; standalone cards and panels use twice the radius. Nested shared corners and overlay shapes are bounded by their actual insets. Organic uses ordinary rounded corners, not physical squircles. Inset components derive related corner radii from the owner padding and border (GEO-002).'},
 border:{description:'Adjust decorative border intensity independently of theme and palette.',values:[['default','Soft separators and moderate structural boundaries.'],['subtle','Reduced decorative contrast.'],['strong','Original full-strength boundaries.']],note:'Form controls, focus and validation retain their required contrast. Increased-contrast preferences override decorative intensity.'},
 shadow:{description:'Adjust outer surface shadow and perceived elevation independently of geometry, palette and effects.',values:[['none','No visible outer shadow.'],['subtle','Half the default offset, blur and opacity.'],['default','Original UIBMS elevation preset.'],['strong','1.75 times the default offset and blur; stronger theme-aware opacity.']],note:'Applies to existing shadow-bearing surfaces (cards, dialogs, popovers, menus, tooltips, toasts and enhanced pickers). Panels remain intentionally flat. Inherited settings and unknown values retain context; explicit default restores the original shadow. Inset control styling, material edge lighting, focus indicators, layout and z-index remain independent. Override --shadow with ordinary CSS if needed.'},
 typography:{description:'Configure text, headings and reading width.',values:[['default','System sans-serif; 1rem, 1.6 line height.'],['editorial','Georgia/Times; 1.125rem, 1.75 line height.'],['technical','System monospace; 1rem, 1.55 line height.'],['expressive','System sans-serif; stronger and larger headings.']],note:'Profiles change inherited tokens, not the root rem scale. Native semantic headings remain headings.'},
 effects:{description:'Control the optional default signature interaction behavior.',values:[['default','180ms via the motion token; subtle lift/press.'],['none','Suppress optional default motion and smooth scrolling; explicit effects remain available.'],['minimal','100ms; no default lift; framework baseline.'],['fluid','280ms; optional extension.'],['dynamic','220ms; optional extension.']],note:'Full loads all five values. Reduced-motion preferences remain effective. A contextual none does not prohibit explicit individual effects.'}
};
const profileDefinitions=[
  {
    "key": "theme",
    "label": "Theme",
    "default": "auto"
  },
  {
    "key": "palette",
    "label": "Palette",
    "default": "default"
  },
  {
    "key": "density",
    "label": "Density",
    "default": "compact"
  },
  {
    "key": "shape",
    "label": "Shape",
    "default": "soft"
  },
  {
    "key": "border",
    "label": "Border intensity",
    "default": "subtle"
  },
  {
    "key": "shadow",
    "label": "Shadow",
    "default": "none"
  },
  {
    "key": "typography",
    "label": "Typography",
    "default": "default"
  },
  {
    "key": "effects",
    "label": "Effects",
    "default": "minimal"
  },
  {
    "key": "material",
    "label": "Material (experimental)",
    "default": "default"
  }
];
export const profiles=profileDefinitions.map(p=>({...p,values:configDetails[p.key].values.map(([value])=>value)}));
export const basePath = (base='/') => '/' + base.split('/').filter(Boolean).join('/') + (base.split('/').filter(Boolean).length ? '/' : '');
export const href = (base,slug='') => basePath(base) + (slug ? slug.replace(/^\/+|\/+$/g,'')+'/' : '');
export const asset = (base,path) => basePath(base)+path.replace(/^\/+/, '');
export const esc = v => String(v).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'",'&#39;');
export const initialAttributes = Object.fromEntries(profiles.map(p=>['data-'+p.key,p.default]));
export const titleCase = s => s.split('-').map(word=>word.charAt(0).toUpperCase()+word.slice(1)).join(' ');
export const appearanceOptions = profile => profile.values.map(value => {
  const label = profile.key === 'palette' && value === 'natural'
    ? 'Natural (yellow accent)'
    : titleCase(value);
  return `<option value="${esc(value)}"${value === profile.default ? ' selected' : ''}>${esc(label)}</option>`;
}).join('');
export const jsonScript = x => JSON.stringify(x).replaceAll('<','\\u003c').replaceAll('>','\\u003e').replaceAll('&','\\u0026');
