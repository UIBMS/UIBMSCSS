/* Draft WordPress selector adapter. Component declarations remain in src/. */
const path = require('node:path');

module.exports = ({ read, src, postcss, selectors, header }) => {
    // Gutenberg RichText uses editable non-anchor elements in the editor.
    const button = ':is(.wp-block-button__link, .wp-block-file__button, :is(.wp-block-search__button-outside, .wp-block-search__button-inside) .wp-block-search__button):not(button, input)';
    const group = ':is(.wp-block-buttons, .wp-block-social-links, .wp-block-query-pagination, .wp-block-comments-pagination):not(.is-layout-flex, .is-layout-grid, .is-layout-flow, .is-layout-constrained, .is-layout-default, .is-vertical, .no-wrap)';
    const hiddenText = ':where(.wp-block-search, .wp-block-social-links, .wp-block-navigation, .wp-block-calendar, .wp-block-file, .wp-block-comments) .screen-reader-text';
    // Deliberately allowlist source modules. Do not globally substitute tags or
    // rewrite nested component markup; native elements already use core rules.
    const sources = [
        ['reset/reset.css', 'tag', 'button', button],
        ['elements/buttons.css', 'tag', 'button', button],
        ['layouts/patterns.css', 'class', 'cluster', group],
        ['styles/accessibility.css', 'class', 'visually-hidden', hiddenText],
        ['effects/channels.css', 'tag', 'button', button],
        ['effects/interactions.css', 'tag', 'button', button],
        ['preferences/native-elements.css', 'tag', 'button', button],
        ['preferences/effects.css', 'tag', 'button', button]
    ];

    function mapSelector(value, type, name, replacement) {
        const ast = selectors().astSync(value);
        const replacementNodes = selectors().astSync(replacement).first.nodes;
        for (const branch of [...ast.nodes]) {
            let matched = false;
            // Map only positive leading alternatives of direct :where()s.
            // In particular, do not alias tags in :not(), :has() or attribute values.
            for (const pseudo of [...branch.nodes].filter(n => n.type === 'pseudo' && n.value === ':where')) {
                const candidates = pseudo.nodes.filter(n => n.first?.type === type && n.first.value === name);
                if (!candidates.length) continue;
                const mapped = candidates.map(candidate => {
                    const clone = candidate.clone();
                    clone.first.replaceWith(...replacementNodes.map(n => n.clone()));
                    return clone;
                });
                pseudo.removeAll();
                for (const candidate of mapped) pseudo.append(candidate);
                matched = true;
            }
            if (!matched) branch.remove();
        }
        return ast.nodes.length ? ast.toString() : null;
    }

    function project(node, type, name, replacement) {
        if (node.type === 'rule') {
            const alias = mapSelector(node.selector, type, name, replacement);
            // Once the owner selector is mapped, preserve its entire nested
            // component contract, including native media queries and states.
            if (alias) return node.clone({ selector: alias });
        }
        if (!node.nodes) return null;
        const clone = node.clone();
        clone.removeAll();
        for (const child of node.nodes) {
            const mapped = project(child, type, name, replacement);
            if (mapped) clone.append(mapped);
        }
        return clone.nodes.length ? clone : null;
    }

    const result = header();
    for (const [file, type, name, replacement] of sources) {
        const source = read(path.join(src, file));
        let found = false;
        for (const node of source.nodes) {
            const mapped = project(node, type, name, replacement);
            if (mapped) { result.append(mapped); found = true; }
        }
        if (!found) throw Error('Review WordPress selector mapping: ' + file);
    }
    require('./wordpress-pagination.cjs')({ read, src, postcss, result });
    const adapter = read(path.join(src, 'integrations/wordpress.css'));
    for (const node of adapter.nodes) result.append(node.clone());
    return result;
};
