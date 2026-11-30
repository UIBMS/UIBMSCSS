/* Actual WordPress block layout: build native markup with installed Gutenberg. */
async (postId) => {
    const {createBlock,serialize,parse}=wp.blocks;
    const b=(name,attrs={},children=[])=>{
        if(!wp.blocks.getBlockType('core/'+name)) throw Error('Missing native layout block: '+name);
        return createBlock('core/'+name,attrs,children);
    };
    const p=(content,attrs={})=>b('paragraph',{content,...attrs});
    const group=(id,attrs,children)=>b('group',{anchor:id,layout:{type:'constrained'},...attrs},children);
    const col=(text,attrs={})=>b('column',attrs,[p(text)]);
    const gap=(top,left=top)=>({spacing:{blockGap:{top,left}}});
    const image=location.origin+'/uibms-geometry-test.svg';
    const media=(id,text,attrs={})=>b('media-text',{anchor:id,mediaType:'image',mediaUrl:image,
        mediaAlt:'Layout image',...attrs},[p(text)]);
    const long='Donaudampfschifffahrtsgesellschaftskapitän'.repeat(3)+' ქართული ტექსტი العربية Ελληνικά';
    const blocks=[
        group('normal-rail',{},[p('Ordinary editorial rail.')]),
        group('wide-rail',{align:'wide'},[p('Wide editorial rail.')]),
        group('full-rail',{align:'full',backgroundColor:'uibms-light-surface-subtle'},[
            p('Full-width editorial section.')
        ]),
        group('flow-gap',{layout:{type:'default'}},[
            p('Flow first paragraph.'),b('heading',{level:3,content:'Flow second heading.'}),p('Flow third paragraph.')
        ]),
        group('manual-gap',{layout:{type:'default'},style:{spacing:{padding:{top:'8px',bottom:'8px',left:'8px',right:'8px'},blockGap:'0px'}}},[
            p('Manual first paragraph.'),p('Manual second paragraph.')
        ]),
        group('row-gap',{align:'wide',layout:{type:'flex',flexWrap:'wrap'},style:gap('18px','22px')},[
            p('Row alpha'),p('Row beta'),p('Row gamma')
        ]),
        group('stack-gap',{layout:{type:'flex',orientation:'vertical'},style:{spacing:{blockGap:'17px'}}},[
            p('Stack alpha'),p('Stack beta'),p('Stack gamma')
        ]),
        group('auto-grid',{align:'wide',layout:{type:'grid',minimumColumnWidth:'10rem'},style:{spacing:{blockGap:'14px'}}},[
            p('Grid alpha'),p('Grid beta'),p('Grid gamma'),p('Grid delta')
        ]),
        b('columns',{anchor:'auto-columns',align:'wide',style:gap('18px','22px')},[
            col('Automatic first column. '+long),col('Automatic second column.')
        ]),
        group('nested-layout',{align:'wide',layout:{type:'constrained',contentSize:'20rem',wideSize:'24rem'}},[
            b('columns',{anchor:'nested-columns',style:gap('18px','22px')},[
                col('Nested first column. '+long),col('Nested second column.')
            ]),
            media('nested-media','Nested media content. '+long)
        ]),
        b('columns',{anchor:'ratio-columns',align:'wide',style:gap('18px','22px')},[
            col('Ratio first column.',{width:'35%'}),col('Ratio second column.')
        ]),
        b('columns',{anchor:'no-stack-columns',isStackedOnMobile:false},[
            col('No stack A'),col('No stack B')
        ]),
        media('wide-media','Wide media content.',{align:'wide',mediaPosition:'right',mediaWidth:40}),
        media('no-stack-media','No stack media.',{isStackedOnMobile:false}),
        b('cover',{anchor:'full-cover',align:'full',url:image,alt:'Layout cover image',dimRatio:30,
            minHeight:180,minHeightUnit:'px',layout:{type:'constrained'}},[
            p('Full width cover content.')
        ]),
        b('query',{align:'wide',queryId:12,query:{perPage:2,pages:0,offset:0,postType:'post',order:'desc',orderBy:'date',inherit:false}},[
            b('post-template',{layout:{type:'grid',columnCount:2},style:{spacing:{blockGap:'14px'}}},[
                b('post-title',{isLink:true,level:3}),b('post-excerpt')
            ])
        ]),
        b('terms-query',{align:'wide',termQuery:{taxonomy:'category',perPage:3,order:'asc',orderBy:'name',hideEmpty:false,showNested:false,inherit:false}},[
            b('term-template',{layout:{type:'grid',minimumColumnWidth:'10rem'},style:{spacing:{blockGap:'14px'}}},[b('term-name',{isLink:true})])
        ]),
        b('navigation',{overlayMenu:'mobile',layout:{type:'flex',flexWrap:'wrap'}},[
            b('navigation-link',{label:'Layout home',url:'#normal-rail',kind:'custom'}),
            b('navigation-link',{label:'Layout grid',url:'#auto-grid',kind:'custom'})
        ]),
        p('End of layout fixture.')
    ];
    const saved=serialize(blocks);
    const flat=list=>list.flatMap(x=>[x,...flat(x.innerBlocks||[])]);
    const invalid=flat(parse(saved)).filter(x=>x.isValid===false).map(x=>x.name);
    if(invalid.length||saved.includes('uibms-wp-media-text')||saved.includes('--_uibms-wp-')) throw Error('Invalid or mutated native layout fixture: '+invalid.join(', '));
    await wp.apiFetch({path:'/wp/v2/pages/'+postId,method:'POST',data:{content:saved}});
    return flat(blocks).length;
};
