/* Native Gutenberg blocks only; geometry and font metrics are CSS-owned. */
async (postId) => {
    const {createBlock,serialize,parse}=wp.blocks;
    const b=(name,attrs={},children=[])=>createBlock('core/'+name,attrs,children);
    const blocks=[
        b('paragraph',{content:'Inherited body typography sample.'}),
        ...Array.from({length:6},(_,i)=>b('heading',{level:i+1,content:'Typography heading '+(i+1)})),
        b('heading',{level:2,content:'Local H2 override',fontFamily:'uibms-mono',style:{typography:{fontSize:'26px',fontWeight:'700',lineHeight:'1.4'}},textAlign:'center'}),
        b('paragraph',{content:'Fixed preset text.',fontSize:'uibms-text'}),
        b('paragraph',{content:'Inline <code>inline monospace sample</code> text.'}),
        b('code',{content:'default code sample'}),
        b('preformatted',{content:'preformatted sample'}),
        b('code',{content:'authored code sample',fontFamily:'uibms-serif',style:{typography:{fontSize:'21px',lineHeight:'1.4'}}}),
        b('paragraph',{content:'Independent H3 size preset.',fontSize:'uibms-heading-3'}),
        b('paragraph',{content:'Fluid preset text.',fontSize:'uibms-fluid-heading'}),
        b('image',{url:location.origin+'/uibms-geometry-test.svg',alt:'Typography fixture image',caption:'Native image caption.'}),
        b('buttons',{},[
            b('button',{text:'Responsive typography action',url:'#end',
                style:{border:{radius:'128px',width:'2px',style:'solid',color:'#444444'}}}),
            b('button',{text:'Local typography action',url:'#end',
                style:{border:{radius:'128px',width:'2px',style:'solid'},typography:{fontSize:'14px',lineHeight:'1.5'}}})
        ]),
        b('search',{label:'Find',showLabel:true,buttonText:'Search',buttonPosition:'button-outside'}),
        b('paragraph',{content:'End of typography fixture.',anchor:'end'})
    ];
    const saved=serialize(blocks);
    const flat=list=>list.flatMap(x=>[x,...flat(x.innerBlocks||[])]);
    if(flat(parse(saved)).some(x=>x.isValid===false)||saved.includes('--_uibms-wp-')) throw Error('Invalid native typography fixture');
    await wp.apiFetch({path:'/wp/v2/pages/'+postId,method:'POST',data:{content:saved}});
    return flat(blocks).length;
};
