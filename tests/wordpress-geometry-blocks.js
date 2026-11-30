/* Actual Gutenberg native serialization; never save derived variables. */
async (postId) => {
    const {createBlock,serialize,parse}=wp.blocks;
    const b=(name,attrs={},children=[])=>createBlock('core/'+name,attrs,children);
    const paragraph=content=>b('paragraph',{content});
    const border=(radius,width='2px')=>({radius,width,style:'solid',color:'#444444'});
    const pad=n=>Object.fromEntries(['top','right','bottom','left'].map(k=>[k,n]));
    const group=(id,style,children,layout='flow')=>b('group',{anchor:id,style,layout:{type:layout}},children);
    const fill={background:'#eeeeee'};
    const image=(extra={})=>b('image',{url:location.origin+'/wp-includes/images/blank.gif',alt:'Geometry test image',width:'100%',...extra});
    const blocks=[
        b('buttons',{},[
            b('button',{text:'Inherited action',url:'#end'}),
            b('button',{text:'Local action',url:'#end',style:{border:border('22px')}}),
            b('button',{text:'Zero radius action',url:'#end',style:{border:border('0px','0px')}}),
            b('button',{text:'Manual action',url:'#end',style:{border:border('22px'),spacing:{padding:pad('5px')}}})
        ]),
        group('text-frame',{color:fill,border:border('32px')},[paragraph('Text-bearing rounded surface')]),
        group('global-frame',{color:fill},[paragraph('Inherited surface geometry')]),
        group('neutral-group',{},[paragraph('Ordinary layout group')]),
        group('manual-frame',{color:fill,border:border('32px'),spacing:{padding:pad('8px')}},[paragraph('Manual surface spacing')]),
        group('media-frame',{color:fill,border:border('32px'),spacing:{padding:pad('8px')}},[image()]),
        group('manual-media',{color:fill,border:border('32px'),spacing:{padding:pad('8px')}},[image({style:{border:{radius:'3px'}}})]),
        paragraph('End of geometry fixture')
    ];
    const saved=serialize(blocks);
    const flat=list=>list.flatMap(x=>[x,...flat(x.innerBlocks||[])]);
    if(flat(parse(saved)).some(x=>x.isValid===false)||saved.includes('--_uibms-wp-')) throw Error('Invalid or mutated saved geometry markup');
    await wp.apiFetch({path:'/wp/v2/pages/'+postId,method:'POST',data:{content:saved}});
    return flat(blocks).length;
};
