/* Native Gutenberg serialization: no generated geometry or media wrappers. */
async ([postId,mediaId])=>{
    const {createBlock,serialize,parse}=wp.blocks;
    const b=(name,attrs={},children=[])=>createBlock('core/'+name,attrs,children);
    const p=content=>b('paragraph',{content});
    const attachment=await wp.apiFetch({path:'/wp/v2/media/'+mediaId});
    const url=attachment.source_url;
    const video=location.origin+'/uibms-media-test.mp4';
    const img=(alt,attrs={})=>b('image',{id:mediaId,url,alt,sizeSlug:'full',...attrs});
    const border={radius:'32px',width:'2px',style:'solid',color:'#444444'};
    const pad=n=>({top:n,right:n,bottom:n,left:n});
    const frame=(id,children,padding=pad('8px'),extra={})=>b('group',{anchor:id,layout:{type:'default'},style:{
        color:{background:'#eeeeee'},border,spacing:{padding},...extra
    }},children);
    const blocks=[
        frame('media-equal',[img('Equal frame image',{width:'100%'})]),
        frame('media-asymmetric',[img('Asymmetric frame image',{width:'100%'})],{top:'8px',right:'12px',bottom:'4px',left:'16px'}),
        frame('media-ratio-frame',[img('Ratio frame image',{width:'100%',aspectRatio:'16/9',scale:'cover'})]),
        frame('media-video-frame',[b('video',{src:video,controls:true,preload:'metadata',playsInline:true})]),
        frame('media-manual',[img('Manual radius image',{width:'100%',style:{border:{radius:'3px'}}})]),
        frame('media-caption',[img('Caption frame image',{width:'100%',caption:'Native image caption, separate text rail.'})]),
        frame('media-fixed-frame',[img('Fixed dimension frame image',{width:'100%',height:'120px',aspectRatio:'16/9',scale:'contain'})]),
        img('Intrinsic media image'),
        img('Width-only media image',{width:'240px'}),
        img('Width and ratio image',{width:'240px',aspectRatio:'1/1',scale:'cover'}),
        img('Both dimensions image',{width:'240px',height:'120px',scale:'contain'}),
        b('gallery',{anchor:'native-media-gallery',columns:2,imageCrop:true,style:{spacing:{blockGap:{top:'10px',left:'14px'}}}},[
            img('Gallery image one'),img('Gallery image two')
        ]),
        b('cover',{anchor:'native-media-cover',id:mediaId,url,alt:'Native cover image',dimRatio:30,focalPoint:{x:.25,y:.75},
            minHeight:200,minHeightUnit:'px',layout:{type:'constrained'}},[p('Native cover content.')]),
        b('media-text',{anchor:'native-media-text',mediaId,mediaType:'image',mediaUrl:url,mediaAlt:'Native media text image',
            mediaWidth:40,imageFill:true,focalPoint:{x:.25,y:.75}},[p('Native Media and Text content.')]),
        b('post-featured-image',{aspectRatio:'16/9',width:'100%',scale:'cover'}),
        b('video',{src:video,controls:true,preload:'metadata',playsInline:true,caption:'Independent native video caption.'}),
        p('End of native media fixture.')
    ];
    const saved=serialize(blocks);
    const flat=bs=>bs.flatMap(x=>[x,...flat(x.innerBlocks||[])]);
    const invalid=flat(parse(saved)).filter(x=>x.isValid===false).map(x=>x.name);
    if(invalid.length||saved.includes('--_uibms-wp-')) throw Error('Invalid or mutated native media fixture: '+invalid.join(', '));
    await wp.apiFetch({path:'/wp/v2/pages/'+postId,method:'POST',data:{content:saved,featured_media:mediaId}});
    return flat(blocks).length;
};