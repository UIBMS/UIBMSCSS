/* Adapt the maintained optional pagination component to Gutenberg's
   direct prev/next links and div.page-number groups, without duplicating
   its geometry, interaction declarations or accessibility preferences. */
const path = require('node:path');

module.exports = ({ read, src, postcss, result }) => {
    const source = read(path.resolve(src, '../extensions/engines/components/pagination.css'));
    const roots = ':where(.wp-block-query-pagination, .wp-block-comments-pagination):where(:not([hidden]))';
    const numbers = ':where(.wp-block-query-pagination-numbers, .wp-block-comments-pagination-numbers):where(:not([hidden]))';
    const links = ':where(a.wp-block-query-pagination-next[href], a.wp-block-query-pagination-previous[href], a.wp-block-comments-pagination-next[href], a.wp-block-comments-pagination-previous[href]):where(:not([hidden]))';
    const items = (predicate = '') => '& > ' + links + predicate + ', & > ' + numbers + ' > :where(.page-numbers:not([hidden]))' + predicate;
    let owner = null, forced = null;
    source.walkRules(rule => {
        if (rule.selector === ':where(nav.pagination)') owner = rule;
        if (rule.selector === ':where(nav.pagination [aria-current="page"])') forced = rule;
    });
    if (!owner || !forced) throw Error('Review WordPress pagination source');
    const mapped = owner.clone({ selector: roots });
    function adapt(container) {
        for (const node of [...container.nodes]) {
            if (node.type === 'comment') continue;
            if (node.type === 'atrule' && node.nodes) { adapt(node); continue; }
            if (node.type !== 'rule') throw Error('Review pagination node: ' + node.type);
            const selector = node.selector;
            if (selector === '& > :where(ul)') node.selector = '& > ' + numbers;
            else if (selector === '& > :where(ul) > :where(li)') node.remove();
            else if (selector.startsWith('& > :where(ul) > :where(li) > :where(')) {
                // Gutenberg query number previews use anchors without href.
                // They share appearance, not link interaction or focus.
                node.selector = items(selector.slice('& > :where(ul) > :where(li) > '.length).replace(':is(a[href],button,span)', ':is(a,button,span)'));
            } else if (selector.startsWith('& :where(')) {
                node.selector = items(selector.slice(2).replace(':where([aria-current="page"])', ':where([aria-current="page"], .page-numbers.current)'));
            } else throw Error('Review WordPress pagination selector: ' + selector);
        }
    }
    adapt(mapped);
    const defaults = postcss.atRule({ name: 'layer', params: 'defaults', nodes: [] });
    defaults.append(mapped);
    result.append(defaults);
    const preferences = postcss.atRule({ name: 'layer', params: 'preferences', nodes: [] });
    const media = forced.parent.clone();
    media.removeAll();
    const local = postcss.rule({ selector: roots, nodes: [] });
    local.append(forced.clone({ selector: items(':where([aria-current="page"], .page-numbers.current)') }));
    media.append(local);
    preferences.append(media);
    result.append(preferences);
};
