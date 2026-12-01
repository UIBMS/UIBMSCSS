/* Native WordPress swatches are concrete, editable sRGB colors. The
   original OKLCH CSS remains authoritative for unmodified semantic roles.
   This compiler produces picker previews, not a second runtime palette. */
const path = require('node:path');
const assert = require('node:assert/strict');

const roles = {
    background: 'Page background', surface: 'Surface', 'surface-subtle': 'Subtle surface',
    text: 'Text', 'text-muted': 'Muted text', accent: 'Primary action',
    'on-accent': 'Action text', 'accent-ink': 'Accent ink', link: 'Link',
    'border-strong': 'Control border', focus: 'Focus',
    success: 'Success', warning: 'Warning', danger: 'Danger', info: 'Information'
};

function declarations(ast, layer, match) {
    const out = {};
    ast.walkRules(rule => {
        if (rule.parent.type !== 'atrule' || rule.parent.name !== 'layer' ||
            rule.parent.params !== layer || !match(rule.selector)) return;
        for (const n of rule.nodes) if (n.type === 'decl' && n.prop.startsWith('--')) out[n.prop] = n.value;
    });
    return out;
}

// Resolve only the source grammar we own. Fail the build rather than
// silently approximate a newly introduced expression or color format.
function resolve(value, vars, scheme, seen = new Set()) {
    assert.equal(typeof value, 'string', 'Missing maintained color role');
    const variable = value.match(/^var\((--[a-z0-9_-]+)\)$/);
    if (variable) {
        const name = variable[1];
        assert.ok(!seen.has(name), 'Cyclic color source: ' + name);
        return resolve(vars[name], vars, scheme, new Set([...seen,name]));
    }
    if (value.startsWith('light-dark(') && value.endsWith(')')) {
        const args = value.slice(11,-1);
        let depth = 0, separator = -1;
        for (let i=0;i<args.length;i++) {
            if (args[i] === '(') depth++;
            if (args[i] === ')') depth--;
            if (args[i] === ',' && depth === 0) { separator=i; break; }
        }
        assert.ok(separator >= 0, 'Invalid source light-dark pair');
        return resolve((scheme==='light'?args.slice(0,separator):args.slice(separator+1)).trim(), vars, scheme, seen);
    }
    assert.match(value, /^oklch\([0-9.]+% [0-9.]+ [0-9.]+\)$/);
    return value;
}

// CSS Color 4 OKLab -> linear sRGB -> encoded sRGB. Used only for native
// picker swatches (8-bit, clipped to sRGB), never to replace CSS source colors.
function previewHex(value) {
    const m=value.match(/^oklch\(([0-9.]+)% ([0-9.]+) ([0-9.]+)\)$/);
    assert.ok(m, 'Review source color: '+value);
    const L=Number(m[1])/100, C=Number(m[2]), h=Number(m[3])*Math.PI/180;
    const a=C*Math.cos(h), b=C*Math.sin(h);
    const l=(L+0.3963377774*a+0.2158037573*b)**3;
    const mid=(L-0.1055613458*a-0.0638541728*b)**3;
    const s=(L-0.0894841775*a-1.2914855480*b)**3;
    const rgb=[
        4.0767416621*l-3.3077115913*mid+0.2309699292*s,
        -1.2684380046*l+2.6097574011*mid-0.3413193965*s,
        -0.0041960863*l-0.7034186147*mid+1.7076147010*s
    ];
    return '#'+rgb.map(v=>{
        v=Math.min(1,Math.max(0,v));
        const encoded=v<=0.0031308?12.92*v:1.055*v**(1/2.4)-0.055;
        return Math.round(255*encoded).toString(16).padStart(2,'0');
    }).join('');
}

module.exports = ({ src, read, theme, appearance }) => {
    const root=declarations(read(path.join(src,'tokens/colors.css')),'defaults',selector=>selector.includes(':root'));
    const profiles={};
    for (const palette of Object.keys(appearance.palette.options)) {
        const name=palette==='default'?'natural':palette;
        const vars={...root,...declarations(read(path.join(src,'palettes',name+'.css')),'configuration',selector=>selector.includes('[data-palette="'+palette+'"]'))};
        const presets=[];
        const expressions={};
        for (const [role,label] of Object.entries(roles)) {
            const token='--color-'+role;
            expressions[role]=vars[token];
            assert.ok(expressions[role],token);
        }
        for (const scheme of ['light','dark']) {
            for (const [role,label] of Object.entries(roles)) {
                const exact=resolve(vars['--color-'+role],vars,scheme);
                presets.push({slug:'uibms-'+scheme+'-'+role,name:label+' ('+(scheme==='light'?'Light':'Dark')+')',color:previewHex(exact)});
            }
        }
        profiles[palette]={presets,expressions};
    }
    // Custom palettes copy the existing native swatch catalogue.
    appearance.palette.customFields = {
        base:{label:'Copy native palette',kind:'choice',choices:Object.keys(profiles),default:appearance.palette.default},
        ...Object.fromEntries(profiles[appearance.palette.default].presets.map(p=>[p.slug,{label:p.name,kind:'color',default:''}]))
    };
    theme.settings.color.palette=profiles[appearance.palette.default].presets;
    theme.settings.color.customGradient=true;
    const button=theme.styles.elements.button;
    return {
        version:1,
        roles:Object.keys(roles),
        profiles,
        states:{hover:button[':hover'].color.background,active:button[':active'].color.background}
    };
};
module.exports.previewHex=previewHex;
