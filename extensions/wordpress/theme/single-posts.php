<?php
/** WP-11: native editorial template destinations and optional related posts.
 * WordPress owns content, template assignment, comment settings and editing.
 */
defined( 'ABSPATH' ) || exit;

function uibms_reference_single_post_category() {
    register_block_pattern_category( 'uibms-single-posts', array(
        'label' => __( 'UIBMS Single Posts', 'uibms-reference' ),
        'description' => __( 'Native editable editorial template components.', 'uibms-reference' ),
    ) );
}
add_action( 'init', 'uibms_reference_single_post_category', 9 );

function uibms_reference_related_pattern() {
    $registry = WP_Block_Patterns_Registry::get_instance();
    $card = $registry->get_registered( 'uibms-reference/post-card-classic' );
    if ( ! is_array( $card ) ) {
        return;
    }
    // Same native grid and repeating card source as the archive presets.
    $presets = uibms_reference_archive_presets();
    $layout = $presets['grid'][1];
    $attrs = array(
        'align' => 'wide',
        'className' => 'uibms-related-posts',
        'query' => array(
            'inherit' => false, 'postType' => 'post', 'perPage' => 3,
            'order' => 'desc', 'orderBy' => 'date', 'sticky' => 'ignore',
            'uibmsRelated' => true,
        ),
    );
    register_block_pattern( 'uibms-reference/single-post-related', array(
        'title' => __( 'Post — Related articles', 'uibms-reference' ),
        'description' => __( 'Optional native Query Loop using shared categories and excluding the current article on the frontend. The editor uses representative native query results.', 'uibms-reference' ),
        'categories' => array( 'uibms-single-posts' ),
        'content' => '<!-- wp:query ' . serialize_block_attributes( $attrs ) . ' -->' .
            '<div class="wp-block-query alignwide uibms-related-posts">' .
            '<!-- wp:heading {"level":2} --><h2 class="wp-block-heading">' . esc_html__( 'Related articles', 'uibms-reference' ) . '</h2><!-- /wp:heading -->' .
            '<!-- wp:post-template ' . serialize_block_attributes( array( 'layout' => $layout ) ) . " -->\n" .
            $card['content'] . "\n<!-- /wp:post-template --></div><!-- /wp:query -->",
    ) );
}
add_action( 'init', 'uibms_reference_related_pattern', 21 );

/** Only the explicitly opted-in native Query Loop is extended. Do not
 *  change the main query, other collections, saved content or REST queries.
 */
function uibms_reference_related_query( $query, $block ) {
    if ( empty( $block->context['query']['uibmsRelated'] ) || ! empty( $block->context['query']['inherit'] ) ) {
        return $query;
    }
    $id = is_singular( 'post' ) ? get_queried_object_id() : 0;
    $categories = $id && ! post_password_required( $id ) ? wp_get_post_categories( $id ) : array();
    if ( ! $categories ) {
        $query['post__in'] = array( 0 );
        return $query;
    }
    $query['post__not_in'] = array_values( array_unique( array_merge( $query['post__not_in'] ?? array(), array( $id ) ) ) );
    // WP_Query treats positive inclusion as authoritative. Keep the
    // exclusion even if an author selects the native sticky-only option.
    if ( ! empty( $query['post__in'] ) ) {
        $query['post__in'] = array_values( array_diff( $query['post__in'], $query['post__not_in'] ) ) ?: array( 0 );
    }
    $related = array( 'taxonomy' => 'category', 'field' => 'term_id', 'terms' => $categories, 'include_children' => false );
    $query['tax_query'] = empty( $query['tax_query'] )
        ? array( $related )
        : array( 'relation' => 'AND', $query['tax_query'], $related );
    $query['ignore_sticky_posts'] = true;
    return $query;
}
add_filter( 'query_loop_block_query_vars', 'uibms_reference_related_query', 10, 2 );

/** Suppress a wholly empty optional section, but keep native editor blocks
 *  selectable. Query Loop itself remains the sole result/rendering owner.
 */
function uibms_reference_related_empty( $content, $block ) {
    if ( ! empty( $block['attrs']['query']['uibmsRelated'] ) && empty( $block['attrs']['query']['inherit'] ) ) {
        $html = new WP_HTML_Tag_Processor( $content );
        if ( ! $html->next_tag( array( 'tag_name' => 'UL', 'class_name' => 'wp-block-post-template' ) ) ) {
            return '';
        }
    }
    return $content;
}
add_filter( 'render_block_core/query', 'uibms_reference_related_empty', 10, 2 );

function uibms_reference_render_single_post_builder() {
    if ( ! current_user_can( 'edit_theme_options' ) ) {
        return;
    }
    $native = admin_url( 'site-editor.php' );
    $registry = WP_Block_Patterns_Registry::get_instance();
    $templates = array();
    foreach ( get_block_templates( array( 'post_type' => 'post' ), 'wp_template' ) as $template ) {
        if ( get_stylesheet() === $template->theme ) {
            $templates[ $template->slug ] = $template;
        }
    }
    foreach ( get_block_templates( array(), 'wp_template' ) as $template ) {
        if ( get_stylesheet() === $template->theme && preg_match( '/^(?:single|single-post(?:-.+)?|singular)$/D', $template->slug ) ) {
            $templates[ $template->slug ] = $template;
        }
    }
    uasort( $templates, static function ( $a, $b ) {
        return strnatcasecmp( $a->title, $b->title );
    } );
    ?>
    <section id="uibms-builder-single-posts" aria-labelledby="uibms-builder-single-posts-title">
        <h2 id="uibms-builder-single-posts-title"><?php esc_html_e( 'Single posts', 'uibms-reference' ); ?></h2>
        <p><?php esc_html_e( 'Classic editorial inherits the global header and footer, with native H1, category, author and publication date, original uncropped wide featured image when present, constrained article content and tags. Native adjacent links and comments follow WordPress settings. Text first is an assignable alternative without the hero image.', 'uibms-reference' ); ?></p>
        <p><?php esc_html_e( 'Edit the actual template in the Site Editor. Reorder or remove native components in List View, add an optional Post Excerpt, Author Biography, Avatar or Modified Date block, and Save explicitly. Use the individual post editor’s Template control to assign an alternative to one post without changing its article content or the default single template.', 'uibms-reference' ); ?></p>
        <h3><?php esc_html_e( 'Native editorial starting patterns', 'uibms-reference' ); ?></h3>
        <ul>
            <?php foreach ( $registry->get_all_registered() as $pattern ) : ?>
                <?php if ( in_array( 'uibms-single-posts', $pattern['categories'] ?? array(), true ) ) : ?>
                    <li data-uibms-single-pattern="<?php echo esc_attr( $pattern['name'] ); ?>">
                        <strong><?php echo esc_html( $pattern['title'] ); ?></strong>
                        <span class="description"><?php echo esc_html( $pattern['description'] ?? '' ); ?></span>
                    </li>
                <?php endif; ?>
            <?php endforeach; ?>
        </ul>
        <p><?php esc_html_e( 'Related articles are disabled by default. Insert the optional native Related articles pattern once outside the article content. Its shared category query excludes the current post, and its repeating card remains editable. The Site Editor shows native representative posts; the actual current-post category context is applied on the frontend. Remove the pattern to disable it. Save reusable custom components as native unsynced patterns.', 'uibms-reference' ); ?></p>
        <p><a class="button" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( add_query_arg( 'path', '/pattern', $native ) ); ?>"><?php esc_html_e( 'Manage native patterns', 'uibms-reference' ); ?></a>
           <a class="button" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( add_query_arg( 'path', '/template', $native ) ); ?>"><?php esc_html_e( 'Manage or create templates', 'uibms-reference' ); ?></a>
           <?php if ( current_user_can( 'edit_posts' ) ) : ?><a class="button" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( admin_url( 'edit.php' ) ); ?>"><?php esc_html_e( 'Manage individual posts', 'uibms-reference' ); ?></a><?php endif; ?>
           <?php if ( current_user_can( 'manage_options' ) ) : ?><a class="button" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( admin_url( 'options-discussion.php' ) ); ?>"><?php esc_html_e( 'Discussion settings', 'uibms-reference' ); ?></a><?php endif; ?>
        </p>
        <h3><?php esc_html_e( 'Edit an actual post template', 'uibms-reference' ); ?></h3>
        <ul class="uibms-builder-template-catalogue">
            <?php foreach ( $templates as $slug => $template ) : ?>
                <li>
                    <strong><?php echo esc_html( $template->title ); ?></strong>
                    <span class="description"><?php echo esc_html( 'theme' === $template->source ? __( 'Theme starting template', 'uibms-reference' ) : __( 'Native saved template', 'uibms-reference' ) ); ?></span>
                    <a class="button" data-uibms-single-template="<?php echo esc_attr( $slug ); ?>" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( uibms_reference_header_editor_url( $template ) ); ?>"><?php echo esc_html( sprintf( __( 'Edit %s visually', 'uibms-reference' ), $template->title ) ); ?></a>
                </li>
            <?php endforeach; ?>
        </ul>
        <p class="description"><?php esc_html_e( 'WordPress stores and publishes the actual templates, article content, metadata and discussion. No second editor or article settings store is introduced. Print styling removes site chrome from the factory article layout. Optional table of contents, reading time/progress, sharing and breadcrumbs are not provided as new blocks in this batch.', 'uibms-reference' ); ?></p>
    </section>
    <?php
}
