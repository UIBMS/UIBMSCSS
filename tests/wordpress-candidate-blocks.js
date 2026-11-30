/* Native candidate fixtures; use the installed editor's own save functions. */
async (postId)=>{
    const {createBlock,serialize,parse,getBlockType}=wp.blocks;
    const b=(name,attrs={},children=[])=>{
        if(!getBlockType('core/'+name))throw Error('Missing native block: '+name);
        return createBlock('core/'+name,attrs,children);
    };
    const p=content=>b('paragraph',{content});
    const action=(text,style)=>b('button',{text,url:'#candidate-end',...(style?{style}:{})});
    const border=(radius,width)=>({radius,width,style:'solid',color:'#444444'});
    const blocks=[
        b('heading',{content:'Candidate heading',level:2}),
        p('Candidate ordinary text and <a href="#candidate-end">native inline link</a>.'),
        b('buttons',{},[action('Candidate inherited action'),
            action('Candidate local action',{border:border('20px','2px')}),
            action('Candidate zero radius',{border:border('0px','0px')})]),
        b('group',{anchor:'candidate-frame',layout:{type:'default'},style:{
            color:{background:'#eeeeee'},border:border('32px','2px')
        }},[p('Candidate frame text.')]),
        b('details',{summary:'Candidate disclosure'},[p('Candidate disclosed content.')]),
        b('search',{label:'Candidate search',showLabel:true,buttonText:'Search',
            placeholder:'Find candidate content',buttonPosition:'button-outside'}),
        b('search',{label:'Candidate inside search',showLabel:true,buttonText:'Find',
            placeholder:'Find inside',buttonPosition:'button-inside'}),
        b('accordion',{},[b('accordion-item',{},[
            b('accordion-heading',{title:'Candidate accordion',level:3}),
            b('accordion-panel',{},[p('Candidate accordion content.')])
        ])]),
        b('quote',{citation:'Candidate citation'},[p('Candidate quotation.')]),
        b('pullquote',{value:'Candidate pull quotation.',citation:'Candidate pull citation'}),
        b('verse',{content:'Candidate verse<br>Second line'}),
        b('code',{content:'const candidate = 1;'}),
        b('preformatted',{content:'Candidate preformatted text'}),
        b('separator'),
        b('list',{},[b('list-item',{content:'Candidate list item'})]),
        b('table',{head:[{cells:[{content:'Key',tag:'th'},{content:'Value',tag:'th'}]}],
            body:[{cells:[{content:'Candidate cell',tag:'td'},{content:'One',tag:'td'}]}]}),
        b('image',{url:location.origin+'/uibms-geometry-test.svg',alt:'Candidate native image',width:'100%'}),
        b('archives',{showPostCounts:true}),
        b('categories',{showEmpty:true}),
        b('latest-posts',{postsToShow:2}),
        b('navigation',{overlayMenu:'mobile',openSubmenusOnClick:true,layout:{type:'flex',flexWrap:'wrap'}},[
            b('navigation-link',{label:'Candidate home',url:'#candidate-frame',kind:'custom'}),
            b('navigation-submenu',{label:'Candidate submenu',url:'#candidate-frame',kind:'custom'},[
                b('navigation-link',{label:'Candidate submenu child',url:'#candidate-end',kind:'custom'})
            ])
        ]),
        b('social-links',{},[b('social-link',{url:'https://example.com',service:'wordpress',label:'Candidate social link'})]),
        b('comments',{},[
            b('comments-title',{}),
            b('comment-template',{},[
                b('comment-author-name'),b('comment-date'),b('comment-content'),b('comment-reply-link')
            ]),
            b('comments-pagination',{},[
                b('comments-pagination-previous'),b('comments-pagination-numbers'),b('comments-pagination-next')
            ])
        ]),
        b('paragraph',{anchor:'candidate-end',content:'End of candidate content.'})
    ];
    const saved=serialize(blocks);
    const flat=bs=>bs.flatMap(x=>[x,...flat(x.innerBlocks||[])]);
    const parsed=flat(parse(saved));
    const expected=flat(blocks).map(x=>x.name);
    if(parsed.some(x=>x.isValid===false)||JSON.stringify(parsed.map(x=>x.name))!==JSON.stringify(expected)||
        saved.includes('--_uibms-wp-')) throw Error('Native candidate serialization mismatch: '+JSON.stringify(parsed.filter(x=>x.isValid===false).map(x=>x.name)));
    await wp.apiFetch({path:'/wp/v2/pages/'+postId,method:'POST',data:{content:saved,comment_status:'open'}});
    return {names:[...new Set(expected)].sort(),instances:expected.length,saved};
};
