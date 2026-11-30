/* Create genuine native color attributes using the installed block registry. */
async (postId) => {
    const {createBlock,serialize,parse}=wp.blocks;
    const b=(name,attrs={},children=[])=>createBlock('core/'+name,attrs,children);
    const button=(text,attrs={})=>b('button',{text,url:'#end',...attrs});
    const blocks=[
        b('paragraph',{content:'Inherited semantic text.'}),
        b('paragraph',{content:'A <a href="#end">semantic link</a> in native content.'}),
        b('paragraph',{content:'Fixed light accent swatch.',backgroundColor:'uibms-light-accent',textColor:'uibms-light-on-accent'}),
        b('paragraph',{content:'Fixed dark accent swatch.',backgroundColor:'uibms-dark-accent',textColor:'uibms-dark-on-accent'}),
        b('group',{style:{border:{radius:'32px',width:'2px',style:'solid'}},backgroundColor:'uibms-light-surface',layout:{type:'default'}},[
            b('paragraph',{content:'Rounded native text surface.'})
        ]),
        b('buttons',{},[button('Inherited color action')]),
        b('buttons',{},[button('Preset color action',{backgroundColor:'uibms-light-accent',textColor:'uibms-light-on-accent'})]),
        b('buttons',{},[button('Custom color action',{style:{color:{background:'#245f9e',text:'#ffffff'},border:{radius:'24px',width:'2px',style:'solid'}}})]),
        b('buttons',{},[button('Gradient action',{style:{color:{gradient:'linear-gradient(135deg,#203050 0%,#405080 100%)',text:'#ffffff'}}})]),
        b('buttons',{},[button('Alpha action',{style:{color:{background:'#22334480',text:'#ffffff'}}})]),
        b('buttons',{},[button('Outline action',{className:'is-style-outline',style:{color:{text:'#245f9e'}}})]),
        b('search',{label:'Find',showLabel:true,buttonText:'Search',buttonPosition:'button-outside'}),
        b('paragraph',{content:'End of color fixture.',anchor:'end'})
    ];
    const saved=serialize(blocks);
    const flat=list=>list.flatMap(x=>[x,...flat(x.innerBlocks||[])]);
    if(flat(parse(saved)).some(x=>x.isValid===false)||saved.includes('--_uibms-wp-')) throw Error('Invalid native color fixture');
    await wp.apiFetch({path:'/wp/v2/pages/'+postId,method:'POST',data:{content:saved}});
    return flat(blocks).length;
};
