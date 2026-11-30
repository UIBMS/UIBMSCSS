/* Test data only. Generate saved markup with the installed Gutenberg's own
   block registry and save functions; no handwritten approximations. */
async (postId) => {
    const {createBlock, serialize, parse} = wp.blocks;
    const block = (name, attributes = {}, children = []) => {
        if (!wp.blocks.getBlockType('core/' + name)) throw Error('Missing native block: ' + name);
        return createBlock('core/' + name, attributes, children);
    };
    const paragraph = content => block('paragraph', {content});
    const file = location.origin + '/wp-includes/images/blank.gif';
    const blocks = [
        paragraph('Semantic content and native Gutenberg components.'),
        block('buttons', {}, [
            block('button', {text:'Continue', url:'#details'}),
            block('button', {text:'Custom appearance', url:'#details', style:{
                border:{radius:'3px'}, color:{background:'#2255aa', text:'#ffffff'}
            }})
        ]),
        block('details', {summary:'Details', anchor:'details'}, [
            paragraph('Native details content.')
        ]),
        block('table', {body:[{cells:[
            {content:'Native table',tag:'td'}, {content:'Value',tag:'td'}
        ]}]}),
        block('heading', {content:'WordPress block catalogue', level:2}),
        block('heading', {content:'Custom centered heading', level:3,
            textAlign:'center', style:{typography:{fontSize:'22px'}}}),
        block('search', {label:'Find posts', showLabel:true, buttonText:'Search',
            placeholder:'Search content', buttonPosition:'button-outside'}),
        block('search', {label:'Inside search', showLabel:true, buttonText:'Find',
            placeholder:'Search inside', buttonPosition:'button-inside'}),
        block('file', {href:file, fileId:'wp-block-file--media', fileName:'Sample file',
            textLinkHref:file, showDownloadButton:true, downloadButtonText:'Download sample',
            displayPreview:false}),
        block('columns', {}, [
            block('column', {}, [paragraph('First column.')]),
            block('column', {}, [paragraph('Second column.')])
        ]),
        block('accordion', {}, [
            block('accordion-item', {}, [
                block('accordion-heading', {title:'Block accordion', level:3}),
                block('accordion-panel', {}, [paragraph('Accordion panel content.')])
            ])
        ]),
        block('social-links', {}, [
            block('social-link', {url:'https://example.com', service:'wordpress', label:'Example WordPress'})
        ]),
        block('query', {queryId:8, query:{perPage:1, pages:0, offset:0,
            postType:'post', order:'desc', orderBy:'date', inherit:false}}, [
            block('post-template', {}, [block('post-title', {isLink:true})]),
            block('query-pagination', {}, [
                block('query-pagination-previous'),
                block('query-pagination-numbers'),
                block('query-pagination-next')
            ])
        ])
    ];
    const content = serialize(blocks);
    const flatten = list => list.flatMap(b => [b, ...flatten(b.innerBlocks || [])]);
    const parsed = flatten(parse(content));
    const expected = flatten(blocks).map(b => b.name);
    const actual = parsed.map(b => b.name);
    const invalid = parsed.filter(b => b.isValid === false).map(b => b.name);
    if (invalid.length || JSON.stringify(expected) !== JSON.stringify(actual)) {
        throw Error('Gutenberg fixture serialization mismatch: ' + JSON.stringify({invalid, expected, actual}));
    }
    await wp.apiFetch({path:'/wp/v2/pages/' + postId, method:'POST', data:{content}});
    return {count:parsed.length, names:actual};
};
