/* Editor-only counterpart to geometry.php. Normalize authored inputs, not
   measurements. Shared fixture tests compare both implementations. */
(function (root) {
    'use strict';
    function length(value, tokens = []) {
        if (tokens.includes(value)) return value;
        if (typeof value === 'number' && Number.isFinite(value)) value=String(value);
        if (typeof value !== 'string') return null;
        value=value.trim();
        if (/^(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)$/.test(value)) return Number(value)===0?'0px':value+'px';
        return /^(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)(?:px|rem)$/.test(value)?value:null;
    }
    function uniformRadius(value,tokens) {
        if (!recordObject(value)) return length(value,tokens);
        const values=['topLeft','topRight','bottomLeft','bottomRight'].map(c=>length(value[c],tokens));
        return Object.keys(value).length===4&&!values.includes(null)&&new Set(values).size===1?values[0]:null;
    }
    function borderInput(b) {
        const sides=['top','right','bottom','left'];
        if (!recordObject(b)||!sides.every(k=>recordObject(b[k]))) return b;
        const widths=[],kinds=[];
        for (const side of sides) {
            const entry=b[side],kind=entry.style;
            if (!['none','hidden','solid','dotted','dashed','double'].includes(kind)) return b;
            const width=['none','hidden'].includes(kind)?'0px':length(entry.width,['var(--border-width)']);
            if (width===null) return b;
            widths.push(width); kinds.push(kind);
        }
        if (new Set(widths).size!==1||new Set(kinds).size!==1||
            (b.width!=null&&length(b.width,['var(--border-width)'])!==widths[0])||
            (b.style!=null&&b.style!==kinds[0])) return b;
        const out={...b,width:widths[0],style:kinds[0]};
        for (const side of sides) delete out[side];
        return out;
    }
    function merge(...styles) {
        const out={};
        for (const style of styles) for (const key of ['border','spacing','color']) {
            if (style?.[key] && typeof style[key]==='object') out[key]={...out[key],...(key==='border'?borderInput(style[key]):style[key])};
        }
        return out;
    }
    function border(style, button) {
        const b=borderInput(style.border||{});
        if (['left','right','top','bottom'].some(k=>b[k]!=null)) return null;
        const radius=uniformRadius(b.radius??(button?'var(--radius)':null),button?['var(--radius)']:[]);
        const kind=b.style??(button?'solid':'none');
        if (!['none','hidden','solid','dotted','dashed','double'].includes(kind)) return null;
        const width=['none','hidden'].includes(kind)?'0px':length(b.width??(button?'var(--border-width)':null),button?['var(--border-width)']:[]);
        return radius!==null&&width!==null?[radius,width]:null;
    }
    function mediaInset(padding) {
        if (!padding||typeof padding!=='object') return length(padding);
        const values=['top','right','bottom','left'].map(k=>length(padding[k]));
        if (values.includes(null)) return null;
        const unique=[...new Set(values)];
        return unique.length===1?unique[0]:'max('+unique.join(', ')+')';
    }
    function mediaEligible(child,globals) {
        const name=child.name, a=child.attrs||{};
        if (!['core/image','core/video'].includes(name)||!ordinary(a)||
            String(a.caption||'').trim()||a.href||a.lightbox?.enabled) return false;
        const style=merge(globals[name==='core/image'?'image':'video'],a.style);
        if (Object.keys(style.border||{}).length||Object.keys(style.spacing?.margin||{}).length||
            Object.keys(style.spacing?.padding||{}).length||
            typeof style.spacing?.margin==='number'&&style.spacing.margin!==0||
            typeof style.spacing?.padding==='number'&&style.spacing.padding!==0) return false;
        if (name==='core/image') return a.width==='100%'&&!a.height&&['','none'].includes(a.linkDestination??'');
        return !a.gasVideoScrollEnabled&&!a.gmsVideoScrollEnabled&&
            !Object.keys(a.gasVideoScroll||{}).length&&!Object.keys(a.gmsVideoScroll||{}).length;
    }
    function ordinary(a) {
        return !a.className&&!a.align&&!(a.metadata?.bindings&&Object.keys(a.metadata.bindings).length);
    }
    function localAction(local) {
        const b=local.border||{};
        if (b.radius==null||b.width==null) return {};
        const values=border(local,true);
        if (!values||values.includes('var(--radius)')||values.includes('var(--border-width)')) return {};
        return {'--_uibms-wp-button-radius':values[0],'--_uibms-wp-button-border':values[1]};
    }
    function textSurface(style,attrs,schema,list,layout=false) {
        const b=border(style,false);
        if (!b||style.spacing?.padding!=null||(!layout&&!attrs.backgroundColor&&!style.color?.background&&b[1]==='0px')) return {};
        return {
            '--_uibms-wp-frame-radius':b[0],
            '--_uibms-wp-frame-border':b[1],
            '--_uibms-wp-frame-inset':schema.surfaceInset,
            'padding-block':schema.surfaceInset,
            'padding-inline-start':list?schema.listRail:schema.groupRail,
            'padding-inline-end':schema.groupRail
        };
    }
    function plan(name, attrs, children, globals, schema) {
        const outline=name==='core/button'&&typeof attrs.className==='string'&&/^is-style-outline(?: is-style-outline--[0-9]+)?$/.test(attrs.className);
        // Same known native Group surface and validated native inputs as PHP.
        if (name==='core/group'&&attrs.className==='card'&&
            !Object.keys(attrs.metadata?.bindings||{}).length&&schema.surfaceRadius) {
            const style=merge(globals.group,attrs.style);
            const native=style.border||{};
            if (!Object.keys(native).length||style.spacing?.padding!=null) return {};
            const b=border(style,true);
            if (!b) return {};
            const radius=native.radius!=null?b[0]:schema.surfaceRadius;
            return {
                '--_uibms-wp-frame-radius':radius,
                '--_uibms-wp-frame-border':b[1],
                '--_uibms-wp-frame-inset':schema.surfaceInset,
                '--_uibms-surface-radius':radius,
                '--_uibms-surface-inline-padding':schema.groupRail
            };
        }
        if (!schema.version||!ordinary(outline?{...attrs,className:undefined}:attrs)) return {};
        const local=attrs.style||{};
        if (name==='core/search') {
            const position=attrs.buttonPosition??'button-outside';
            if (!['button-outside','no-button','button-inside'].includes(position)) return {};
            if (typeof local.border?.radius!=='string'||typeof local.border?.width!=='string'||
                !/(px|rem)$/.test(local.border.radius)||!/(px|rem)$/.test(local.border.width)) return {};
            const actionPlan=localAction(local);
            if (!Object.keys(actionPlan).length||position!=='button-inside') return actionPlan;
            const out={
                '--_uibms-wp-search-radius':actionPlan['--_uibms-wp-button-radius'],
                '--_uibms-wp-search-border':actionPlan['--_uibms-wp-button-border']
            };
            const action=globals.searchAction||{}, b=border(action,true), p=action.spacing?.padding||{};
            if (!b||typeof p!=='object'||Object.entries(schema.buttonPadding).some(([side,v])=>p[side]!=null&&p[side]!==v)) return out;
            out['--_uibms-wp-button-radius']=actionPlan['--_uibms-wp-button-radius'];
            if (b[1]!=='var(--border-width)') out['--_uibms-wp-button-border']=b[1];
            return out;
        }
        if (name==='core/accordion'||name==='core/list') {
            const list=name==='core/list';
            if (list&&(local.border?.radius==null||local.border?.width==null||local.border?.style==null)) return {};
            return textSurface(merge(globals[list?'list':'accordion'],local),attrs,schema,list);
        }
        if (name==='core/button') {
            const style=merge(outline?(globals.outline??globals.button):globals.button,local), b=border(style,true);
            if (!b||local.spacing?.padding!=null) return {};
            const p=style.spacing?.padding||{};
            if (Object.entries(schema.buttonPadding).some(([side,v])=>p[side]!=null&&p[side]!==v)) return {};
            const out={};
            if (b[0]!=='var(--radius)') out['--_uibms-wp-button-radius']=b[0];
            if (b[1]!=='var(--border-width)') out['--_uibms-wp-button-border']=b[1];
            return out;
        }
        const layout=attrs.layout?.type??'default';
        if (['core/columns','core/column'].includes(name)||(name==='core/group'&&['flex','grid'].includes(layout))) {
            return textSurface(merge(globals[name.slice(5)],local),attrs,schema,false,true);
        }
        if (name!=='core/group'||!['default','constrained'].includes(layout)) return {};
        const style=merge(globals.group,local), b=border(style,false);
        if (!b||!children.length) return {};
        const p=style.spacing?.padding??null;
        const inset=p===null?schema.surfaceInset:mediaInset(p);
        const frame={'--_uibms-wp-frame-radius':b[0],'--_uibms-wp-frame-border':b[1],'--_uibms-wp-frame-inset':inset};
        if (children.every(c=>['core/paragraph','core/heading','core/list','core/quote'].includes(c.name))&&p===null) {
            return {...frame,'padding-top':inset,'padding-bottom':inset,'padding-left':schema.groupRail,'padding-right':schema.groupRail};
        }
        // Layout-only native groups use the structural inset, not the text rail.
        if (p===null&&children.length&&children.every(c=>['core/group','core/columns','core/column'].includes(c.name))) return {...frame,'padding-block':inset,'padding-inline':inset};
        if (p===null&&children.some(c=>['core/paragraph','core/heading','core/list','core/quote'].includes(c.name))) return textSurface(style,attrs,schema,false,true);
        if (children.length!==1||inset===null||layout!=='default'||!mediaEligible(children[0],globals)) return {};
        frame['--_uibms-wp-media-radius']=schema.imageRadius;
        if (p===null) for (const side of ['top','right','bottom','left']) frame['padding-'+side]=inset;
        return frame;
    }

    // The editor resolves native block ancestry, never DOM measurements.
    // The PHP render-data pass implements the identical top-down contract.
    function hierarchy(name,attrs,children,globals,schema,context=null) {
        const plan0=plan(name,attrs,children,globals,schema);
        const layouts=['core/group','core/columns','core/column','core/cover','core/media-text'],local=attrs.style||{},mediaText=name==='core/media-text';
        if (!layouts.includes(name)) {
            const safe=!attrs.className&&!Object.keys(attrs.metadata?.bindings||{}).length&&
                !Object.keys(local.border||{}).length&&local.spacing?.padding==null;
            return {plan:plan0,next:safe?context:null};
        }
        if (!ordinary({...attrs,align:undefined})||!schema.surfaceRadius||
            (name==='core/group'&&!['default','constrained','flex','grid'].includes(attrs.layout?.type??'default'))) return {plan:plan0,next:null};
        const style=merge(globals[name.slice(5)],local);
        let b=border(style,false);
        const authored=style.border?.radius!=null,padding=style.spacing?.padding??null;
        const names=children.map(c=>c.name);
        const text=names.some(n=>['core/paragraph','core/heading','core/list','core/quote'].includes(n));
        const structural=names.length>0&&names.every(n=>layouts.includes(n));
        const media=children.length===1&&name==='core/group'&&(attrs.layout?.type??'default')==='default'&&mediaEligible(children[0],globals);
        const fallback=context??{radius:schema.surfaceRadius,depth:0};
        if (authored&&!b) return {plan:plan0,next:null};
        if (!authored) {
            if (Object.keys(style.border||{}).length) {
                b=border({...style,border:{...style.border,radius:'0px'}},false);
                if (!b) return {plan:plan0,next:null};
            } else b=['0px','0px'];
            if (padding===null&&b[1]==='0px'&&
                (structural||attrs.align||(context===null&&name!=='core/column'))) return {plan:plan0,next:fallback};
            b=[fallback.radius,b[1]];
        }
        if (!text&&!structural&&!media) return {plan:plan0,next:null};
        const inset=padding===null?schema.surfaceInset:mediaInset(padding);
        if (inset===null) return {plan:plan0,next:null};
        const out={...plan0,'--_uibms-wp-frame-radius':b[0],'--_uibms-wp-frame-border':b[1],'--_uibms-wp-frame-inset':inset};
        if (!authored) out['border-radius']=b[0];
        if (padding===null) {
            if (mediaText) {
                out['--_uibms-wp-media-text-rail']=structural?inset:schema.groupRail;
                out['--_uibms-wp-media-text-block-inset']=inset;
            } else if (structural||media) {
                for (const key of ['padding-top','padding-bottom','padding-left','padding-right','padding-block','padding-inline-start','padding-inline-end','padding-inline']) delete out[key];
                out['padding-block']=inset;
                out['padding-inline']=inset;
            } else if (text&&(out['padding-top']==null||out['padding-left']==null)) {
                out['padding-block']=inset;
                out['padding-inline-start']=schema.groupRail;
                out['padding-inline-end']=schema.groupRail;
            }
        }
        if (media) out['--_uibms-wp-media-radius']=schema.imageRadius;
        const depth=context?.depth??0, property='--_uibms-wp-context-radius-'+depth;
        let formula=schema.imageRadius;
        if (text&&!structural&&!media&&padding===null) formula=formula.replaceAll('var(--_uibms-wp-frame-inset)','max(var(--_uibms-wp-frame-inset), '+schema.groupRail+')');
        if (mediaText&&padding!==null) formula=formula.replaceAll('var(--_uibms-wp-frame-inset)','calc(var(--_uibms-wp-frame-inset) + '+schema.surfaceInset+')');
        out[property]=formula;
        return {plan:out,next:{radius:'var('+property+')',depth:depth+1}};
    }
    // Native color inputs, not computed DOM colors. Keep parity with the
    // PHP adapter via shared fixtures; no browser-side color arithmetic.
    function colorLiteral(value, opaque=false) {
        if (typeof value!=='string') return null;
        value=value.trim().toLowerCase();
        if (/^#(?:[0-9a-f]{3}|[0-9a-f]{6})$/.test(value)) return value;
        if (/^#(?:[0-9a-f]{4}|[0-9a-f]{8})$/.test(value))
            return !opaque || (value.length===5?value.endsWith('f'):value.endsWith('ff')) ? value : null;
        if (!opaque&&value==='transparent') return value;
        const m=value.match(/^(rgb|rgba|hsl|hsla|oklch|oklab|lch|lab)\(([-+0-9.e%,/ ]+)\)$/);
        if (!m) return null;
        if (opaque&&(['rgba','hsla'].includes(m[1])||m[2].includes('/')||(m[2].match(/,/g)||[]).length>2)) return null;
        return value;
    }
    function colorValue(value,presets,opaque=false) {
        const m=typeof value==='string'&&value.trim().match(/^(?:var\(--wp--preset--color--([a-z0-9-]+)\)|var:preset\|color\|([a-z0-9-]+))$/);
        if (m) {
            const slug=m[1]||m[2];
            return colorLiteral(presets[slug],opaque)===null?null:'var(--wp--preset--color--'+slug+')';
        }
        return colorLiteral(value,opaque);
    }
    function actionPlan(attrs,config={}) {
        if (attrs.className||Object.keys(attrs.metadata?.bindings||{}).length||
            attrs.gradient||attrs.style?.color?.gradient||config.elementGradient||config.blockGradient) return {};
        const presets=config.presets||{};
        const slug=attrs.backgroundColor;
        let value=attrs.style?.color?.background??config.blockFill??null;
        if (slug!=null) {
            if (typeof slug!=='string'||!(/^[a-z0-9-]+$/.test(slug))) return {};
            value='var(--wp--preset--color--'+slug+')';
        }
        const fill=colorValue(value,presets,true);
        if (fill===null) return {};
        const out={'--_uibms-wp-action-fill':fill};
        for (const state of ['hover','active']) {
            const explicit=config.explicitStates?.[state]??null;
            const v=explicit===null?config.states?.[state]:colorValue(explicit,presets);
            if (v!=null) out['--_uibms-wp-local-'+state]=v;
        }
        return out;
    }
    // Resolve only the inputs consumed by the existing bridges. Native core
    // data remains the sole state owner; these functions do not dispatch,
    // persist, compute CSS dimensions, modify global styles or style the shell.
    function recordObject(value) {
        return value!==null&&typeof value==='object'&&!Array.isArray(value);
    }
    function mergeNative(base,user) {
        const out=recordObject(base)?{...base}:{};
        if (!recordObject(user)) return out;
        for (const [k,v] of Object.entries(user)) {
            if (['__proto__','constructor','prototype'].includes(k)) continue;
            out[k]=recordObject(v)?mergeNative(out[k],v):v;
        }
        return out;
    }
    function nativeContext(config,record) {
        if (!config.nativePreview||!recordObject(record)||!Object.hasOwn(record,'styles')||
            !Object.hasOwn(record,'settings')) return {globals:config.globals,colors:config.colors};
        const user=record.styles||{};
        // Arrays in the native theme.json data are replacement values, not
        // merged by index. Zero, empty native records and removal are distinct.
        const styles=mergeNative(config.nativePreview.baseStyles,user);
        const element=styles.elements?.button, blocks=styles.blocks||{}, button=blocks['core/button'];
        const globals={
            button:merge(element,button),group:merge(blocks['core/group']),
            columns:merge(blocks['core/columns']),column:merge(blocks['core/column']),
            cover:merge(blocks['core/cover']),'media-text':merge(blocks['core/media-text']),
            image:merge(blocks['core/image']),video:merge(blocks['core/video']),
            outline:merge(element,button,button?.variations?.outline),
            accordion:merge(blocks['core/accordion']),list:merge(blocks['core/list']),
            searchAction:merge(element)
        };
        const palette=mergeNative(config.nativePreview.basePalette,record.settings?.color?.palette);
        const presets=Object.create(null);
        for (const origin of ['default','blocks','theme','custom']) {
            if (!Array.isArray(palette[origin])) continue;
            for (const item of palette[origin]) {
                if (typeof item?.slug==='string'&&/^[a-z0-9-]+$/.test(item.slug)&&typeof item.color==='string')
                    presets[item.slug]=item.color;
            }
        }
        const ue=user.elements?.button||{}, ub=user.blocks?.['core/button']||{}, be=ub.elements?.button||{};
        const explicitStates={};
        for (const state of ['hover','active']) {
            const k=':'+state;
            explicitStates[state]=be[k]?.color?.background??ub[k]?.color?.background??ue[k]?.color?.background??null;
            if ([be,ub,ue].some(style=>style[k]?.color?.gradient!=null)) explicitStates[state]=false;
        }
        const colors={
            presets,elementFill:ue.color?.background??null,elementGradient:!!ue.color?.gradient,
            blockFill:be.color?.background??ub.color?.background??null,
            blockGradient:!!(ub.color?.gradient||be.color?.gradient),
            explicitStates,states:config.colors.states
        };
        return {globals,colors};
    }
    // The native post-only canvas generates literal max-width rules for its
    // top-level block list. A literal ch value resolves separately on every
    // heading and paragraph. Normalize inherited rails to the same CSS
    // value resolved at the canvas typography owner. Never measure widths,
    // modify block attributes, write native settings or replace local layout.
    function nativePostRail(attrs={}, layout={}, wrapperStyle={}) {
        if (layout.type!=='constrained' && !layout.inherit) return null;
        if (layout.contentSize!=null || layout.wideSize!=null) return null;
        if (attrs.align && !['none','center','wide'].includes(attrs.align)) return null;
        const dimensions=attrs.style?.dimensions||{};
        const localLayout=attrs.style?.layout||{};
        if (attrs.width!=null || dimensions.width!=null || dimensions.maxWidth!=null ||
            dimensions.minWidth!=null || localLayout.selfStretch!=null ||
            wrapperStyle.maxWidth!=null || wrapperStyle.maxInlineSize!=null ||
            wrapperStyle.width!=null || wrapperStyle.inlineSize!=null) return null;
        return attrs.align==='wide'?'var(--_uibms-wp-wide-rail)':'var(--_uibms-wp-content-rail)';
    }
    function nativePostContent(blocks) {
        for (const block of blocks||[]) {
            if (block.name==='core/post-content') return block.attributes||{};
            const inner=nativePostContent(block.innerBlocks);
            if (inner) return inner;
        }
        return null;
    }
    function nativePostLayout(attributes, rootPostContent=false) {
        const layout=attributes?.layout||{};
        // Gutenberg uses the global constrained fallback if the template
        // does not expose a root-level flow Post Content. Explicit local
        // widths are always owned by the native template.
        if (layout.contentSize!=null || layout.wideSize!=null || layout.inherit ||
            layout.type==='constrained') return {...layout,type:'constrained'};
        if (rootPostContent && attributes) return null;
        return {type:'constrained'};
    }
    // A native layout owner stores only selected values. The actual data-* API
    // remains the framework's existing allowlisted contextual vocabulary.
    function contextAttributes(context,profiles={}) {
        const attrs={};
        if (!recordObject(context)) return attrs;
        for (const [axis,profile] of Object.entries(profiles)) {
            if (typeof context[axis]==='string'&&profile.values.includes(context[axis])) attrs['data-'+axis]=context[axis];
        }
        return attrs;
    }
    if (typeof module!=='undefined'&&module.exports) {
        module.exports={length,plan,hierarchy,colorLiteral,colorValue,actionPlan,nativeContext,nativePostRail,nativePostLayout,nativePostContent,contextAttributes};
        return;
    }
    const config=root.UIBMSReferenceGeometryConfig;
    if (!config||!root.wp?.hooks||!root.wp?.data||!root.wp?.element) return;
    const contextOwners=new Set(config.contextBlocks||[]);
    const {createElement,useMemo}=root.wp.element;
    const {useSelect}=root.wp.data;
    root.wp.hooks.addFilter('editor.BlockListBlock','uibms/reference-geometry',BlockListBlock=>{
        function GeometryBlock(props) {
            const {blocks,ancestors,record}=useSelect(select=>{
                const id=config.nativePreview?.id;
                const core=id?select('core'):null;
                const store=select('core/block-editor');
                const layout=['core/group','core/columns','core/column','core/cover','core/media-text'].includes(props.name);
                return {
                    blocks:layout?store.getBlocks(props.clientId):null,
                    ancestors:layout?(store.getBlockParents(props.clientId)||[]).map(id=>store.getBlock(id)).filter(Boolean):[],
                    record:core?.getEditedEntityRecord?.('root','globalStyles',id)||null
                };
            },[props.name,props.clientId]);
            const context=useMemo(()=>nativeContext(config,record),[record]);
            const children=(blocks||[]).map(b=>({name:b.name,attrs:b.attributes}));
            const localContext=contextOwners.has(props.name)?contextAttributes(props.attributes?.uibmsContext,config.contextProfiles):{};
            let inherited=null;
            for (const a of ancestors) {
                if (contextOwners.has(a.name)&&contextAttributes(a.attributes?.uibmsContext,config.contextProfiles)['data-shape']) inherited=null;
                inherited=hierarchy(a.name,a.attributes||{},(a.innerBlocks||[]).map(c=>({name:c.name,attrs:c.attributes})),context.globals,config.schema,inherited).next;
            }
            if (localContext['data-shape']) inherited=null;
            const derived=hierarchy(props.name,props.attributes||{},children,context.globals,config.schema,inherited).plan;
            if (props.name==='core/button') Object.assign(derived,actionPlan(props.attributes||{},context.colors));
            const style={...props.wrapperProps?.style};
            for (const [key,value] of Object.entries(derived)) {
                const prop=key.startsWith('--')?key:key.replace(/-([a-z])/g,(_,c)=>c.toUpperCase());
                style[prop]=value;
            }
            return createElement(BlockListBlock,{...props,wrapperProps:{...props.wrapperProps,...localContext,style}});
        }
        return function UIBMSGeometry(props) {
            if (!['core/button','core/group','core/columns','core/column','core/cover','core/media-text','core/search','core/accordion','core/list'].includes(props.name)) return createElement(BlockListBlock,props);
            return createElement(GeometryBlock,props);
        };
    });
    // Native editor controls only. Saved HTML remains Gutenberg's original
    // block serialization; all selected axes live in its block comment.
    const profiles=config.contextProfiles||{};
    const {InspectorControls}=root.wp.blockEditor||{};
    const {PanelBody,SelectControl}=root.wp.components||{};
    const translate=root.wp.i18n?.__;
    if (InspectorControls&&PanelBody&&SelectControl&&translate&&Object.keys(profiles).length) {
        root.wp.hooks.addFilter('editor.BlockEdit','uibms/reference-block-context',BlockEdit=>function ContextEdit(props) {
            const block=createElement(BlockEdit,props);
            if (!contextOwners.has(props.name)||!props.isSelected) return block;
            const selected=contextAttributes(props.attributes?.uibmsContext,profiles);
            const set=(axis,value)=>{
                const next=Object.fromEntries(Object.entries(selected).map(([key,v])=>[key.slice(5),v]));
                if (profiles[axis].values.includes(value)) next[axis]=value;
                else delete next[axis];
                props.setAttributes({uibmsContext:Object.keys(next).length?next:undefined});
            };
            return createElement(root.wp.element.Fragment,null,block,
                createElement(InspectorControls,null,createElement(PanelBody,{
                    title:translate('UIBMS appearance context','uibms-reference'),initialOpen:false
                },...Object.entries(profiles).map(([axis,profile])=>createElement(SelectControl,{
                    key:axis,label:profile.label,value:selected['data-'+axis]||'',
                    options:[{label:translate('Inherit','uibms-reference'),value:''},...profile.values.map(value=>({
                        value,label:value.replace(/-/g,' ').replace(/^./,c=>c.toUpperCase())
                    }))],onChange:value=>set(axis,value)
                })))));
        });
    }
    // Keep this projection inside the existing editor-only integration.
    // Public native selectors supply the active template; local width/flow
    // choices win. The wrapper style is ephemeral, not serialized content.
    root.wp.hooks.addFilter('editor.BlockListBlock','uibms/reference-post-rail',BlockListBlock=>{
        function PostRailBlock(props) {
            const layout=useSelect(select=>{
                const blockStore=select('core/block-editor');
                if (blockStore.getBlockRootClientId(props.clientId)!=='') return null;
                const post=select('core/editor');
                if (post?.getRenderingMode?.()!=='post-only' ||
                    ['wp_template','wp_template_part','wp_block','wp_navigation'].includes(post.getCurrentPostType?.())) return null;
                const blockSettings=blockStore.getSettings();
                if (!blockSettings.supportsLayout || blockSettings.disableLayoutStyles) return null;
                const settings=post.getEditorSettings?.()||{};
                const templateId=post.getCurrentTemplateId?.();
                const template=templateId?select('core').getEditedEntityRecord('postType','wp_template',templateId):null;
                let attributes=settings.postContentAttributes||null;
                let rootPostContent=false;
                if (templateId && settings.supportsTemplateMode) {
                    if (!template) return null; // wait for the native template
                    const blocks=Array.isArray(template.blocks)?template.blocks:
                        typeof template.content==='string'&&root.wp.blocks?.parse?root.wp.blocks.parse(template.content):null;
                    if (!blocks) return null;
                    attributes=nativePostContent(blocks)||attributes;
                    rootPostContent=blocks.some(block=>block.name==='core/post-content');
                }
                return nativePostLayout(attributes,rootPostContent);
            },[props.clientId]);
            const value=layout?nativePostRail(props.attributes,layout,props.wrapperProps?.style):null;
            if (!value) return createElement(BlockListBlock,props);
            return createElement(BlockListBlock,{...props,wrapperProps:{...props.wrapperProps,
                style:{...props.wrapperProps?.style,maxWidth:value}}});
        }
        return function UIBMSPostRail(props) {
            // Native rootClientId is empty at the root. Nested blocks keep
            // their native layout, including local constrained Group widths.
            if (props.rootClientId) return createElement(BlockListBlock,props);
            return createElement(PostRailBlock,props);
        };
    });
})(typeof window!=='undefined'?window:globalThis);
