<?php
/** WP-10: native archive collection presets and visual editing destinations.
 *  Native main-query inheritance, template hierarchy, pagination and Save
 *  remain WordPress-owned. No query hooks, saved settings or frontend JS.
 */
defined( 'ABSPATH' ) || exit;

function uibms_reference_archive_presets() {
    // The width is an independently editable native layout input, not a
    // geometry token. At the factory wide rail (80rem) 24rem fits at most
    // three tracks and reflows automatically; no viewport breakpoint scale.
    $grid = array( 'type' => 'grid', 'minimumColumnWidth' => '24rem' );
    $list = array( 'type' => 'default' );
    return array(
        'grid' => array( __( 'Archive — Card grid', 'uibms-reference' ), $grid, '', 'classic' ),
        'list' => array( __( 'Archive — List', 'uibms-reference' ), $list, '', 'classic' ),
        'horizontal' => array( __( 'Archive — Horizontal', 'uibms-reference' ), $list, 'uibms-archive-horizontal', 'classic' ),
        'alternating' => array( __( 'Archive — Alternating', 'uibms-reference' ), $list, 'uibms-archive-alternating', 'classic' ),
        'editorial' => array( __( 'Archive — Editorial text', 'uibms-reference' ), $list, '', 'compact' ),
        'magazine' => array( __( 'Archive — Magazine', 'uibms-reference' ), $grid, 'uibms-archive-magazine', 'classic' ),
        'featured' => array( __( 'Archive — Featured first', 'uibms-reference' ), $grid, 'uibms-archive-featured', 'classic' ),
    );
}

function uibms_reference_archive_styles() {
    foreach ( uibms_reference_archive_presets() as $preset ) {
        if ( $preset[2] ) {
            register_block_style( 'core/post-template', array( 'name' => $preset[2], 'label' => $preset[0] ) );
        }
    }
}
add_action( 'init', 'uibms_reference_archive_styles' );

function uibms_reference_archive_patterns() {
    register_block_pattern_category( 'uibms-archives', array(
        'label' => __( 'UIBMS Archive Layouts', 'uibms-reference' ),
        'description' => __( 'Native repeating collections and optional archive navigation.', 'uibms-reference' ),
    ) );
    // Reuse the registered WP-09 card source; inserting a pattern creates
    // editable native blocks, never a synchronized card or another query.
    $registry = WP_Block_Patterns_Registry::get_instance();
    foreach ( uibms_reference_archive_presets() as $slug => $preset ) {
        list( $title, $layout, $style, $card ) = $preset;
        $pattern = $registry->get_registered( 'uibms-reference/post-card-' . $card );
        if ( ! is_array( $pattern ) ) {
            continue;
        }
        $attributes = array( 'layout' => $layout );
        if ( $style ) {
            $attributes['className'] = 'is-style-' . $style;
        }
        register_block_pattern( 'uibms-reference/archive-' . $slug, array(
            'title' => $title,
            'description' => __( 'Replace the Post Template inside an existing Query Loop. The existing query and numbered pagination remain unchanged.', 'uibms-reference' ),
            'categories' => array( 'uibms-archives' ),
            'blockTypes' => array( 'core/post-template' ),
            'content' => '<!-- wp:post-template ' . serialize_block_attributes( $attributes ) . " -->\n" . $pattern['content'] . "\n<!-- /wp:post-template -->",
        ) );
    }
    // Optional native links and a real GET search form. Category/tag links
    // select their native archives; there is no parallel faceted-query model.
    $search = serialize_block_attributes( array(
        'label' => __( 'Search posts', 'uibms-reference' ),
        'buttonText' => __( 'Search', 'uibms-reference' ),
        'showLabel' => true,
    ) );
    register_block_pattern( 'uibms-reference/archive-filters', array(
        'title' => __( 'Archive — Browse and search', 'uibms-reference' ),
        'description' => __( 'Optional category and tag links and search form. Insert above the existing Query Loop; every destination is a native shareable URL.', 'uibms-reference' ),
        'categories' => array( 'uibms-archives' ),
        'content' => '<!-- wp:group {"align":"wide","layout":{"type":"default"}} -->' .
            '<div class="wp-block-group alignwide">' .
            '<!-- wp:heading {"level":2} --><h2 class="wp-block-heading">' . esc_html__( 'Browse posts', 'uibms-reference' ) . '</h2><!-- /wp:heading -->' .
            '<!-- wp:search ' . $search . ' /--><!-- wp:categories /--><!-- wp:tag-cloud /-->' .
            '</div><!-- /wp:group -->',
    ) );
}
add_action( 'init', 'uibms_reference_archive_patterns', 20 );

function uibms_reference_render_archive_builder() {
    if ( ! current_user_can( 'edit_theme_options' ) ) {
        return;
    }
    $native = admin_url( 'site-editor.php' );
    $registry = WP_Block_Patterns_Registry::get_instance();
    $templates = array();
    // List the actual native hierarchy records, including owner-created
    // taxonomy/author/category/post-type-specific archive assignments.
    foreach ( get_block_templates( array(), 'wp_template' ) as $template ) {
        if ( get_stylesheet() === $template->theme && preg_match( '/^(?:home|index|search|archive(?:-.+)?|category(?:-.+)?|tag(?:-.+)?|author(?:-.+)?|date|taxonomy(?:-.+)?)$/D', $template->slug ) ) {
            $templates[ $template->slug ] = $template;
        }
    }
    uasort( $templates, static function ( $a, $b ) {
        return strnatcasecmp( $a->title, $b->title );
    } );
    ?>
    <section id="uibms-builder-archives" aria-labelledby="uibms-builder-archives-title">
        <h2 id="uibms-builder-archives-title"><?php esc_html_e( 'Blog archives', 'uibms-reference' ); ?></h2>
        <p><?php esc_html_e( 'The native Query Loop owns the result set. Keep Inherit query from template enabled on archives, the posts page and search. WordPress Reading settings own posts per page; numbered pagination uses ordinary links. The factory collection is a responsive card grid on the native wide rail, with no sidebar or visitor filters by default.', 'uibms-reference' ); ?></p>
        <p><?php esc_html_e( 'In List View select the Post Template, change its native layout or insert a collection pattern inside the existing Query Loop and remove the previous Post Template. The Post cards workspace owns the repeating card composition. Featured and magazine layouts emphasize the first result of the same page, including native sticky ordering where applicable. They never add a competing query. Horizontal and alternating layouts use the existing featured image when present.', 'uibms-reference' ); ?></p>
        <h3><?php esc_html_e( 'Native archive starting patterns', 'uibms-reference' ); ?></h3>
        <ul>
            <?php foreach ( $registry->get_all_registered() as $pattern ) : ?>
                <?php if ( in_array( 'uibms-archives', $pattern['categories'] ?? array(), true ) ) : ?>
                    <li data-uibms-archive-pattern="<?php echo esc_attr( $pattern['name'] ); ?>">
                        <strong><?php echo esc_html( $pattern['title'] ); ?></strong>
                        <span class="description"><?php echo esc_html( $pattern['description'] ?? '' ); ?></span>
                    </li>
                <?php endif; ?>
            <?php endforeach; ?>
        </ul>
        <p><?php esc_html_e( 'To reuse a custom layout, save a native unsynced pattern. The optional Browse and search pattern adds native search, category and tag navigation. Insert it above the Query Loop; it does not combine independent filters into a new search engine.', 'uibms-reference' ); ?></p>
        <p><a class="button" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( add_query_arg( 'path', '/pattern', $native ) ); ?>"><?php esc_html_e( 'Manage native patterns', 'uibms-reference' ); ?></a>
           <a class="button" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( add_query_arg( 'path', '/template', $native ) ); ?>"><?php esc_html_e( 'Manage or create archive templates', 'uibms-reference' ); ?></a>
           <?php if ( current_user_can( 'manage_options' ) ) : ?>
               <a class="button" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( admin_url( 'options-reading.php' ) ); ?>"><?php esc_html_e( 'Reading settings', 'uibms-reference' ); ?></a>
           <?php endif; ?>
        </p>
        <h3><?php esc_html_e( 'Edit an actual archive template', 'uibms-reference' ); ?></h3>
        <ul class="uibms-builder-template-catalogue">
            <?php foreach ( $templates as $slug => $template ) : ?>
                <li>
                    <strong><?php echo esc_html( $template->title ); ?></strong>
                    <span class="description"><?php echo esc_html( 'theme' === $template->source ? __( 'Theme starting template', 'uibms-reference' ) : __( 'Native saved template', 'uibms-reference' ) ); ?></span>
                    <a class="button" data-uibms-archive-template="<?php echo esc_attr( $slug ); ?>" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( uibms_reference_header_editor_url( $template ) ); ?>"><?php echo esc_html( sprintf( __( 'Edit %s visually', 'uibms-reference' ), $template->title ) ); ?></a>
                </li>
            <?php endforeach; ?>
        </ul>
        <p class="description"><?php esc_html_e( 'Use the Site Editor’s native template creation and hierarchy to assign a different category, tag, author or post-type archive. Save explicitly. A shared template edit affects its native fallback destinations; no other saved template or content is rewritten.', 'uibms-reference' ); ?></p>
    </section>
    <?php
}
