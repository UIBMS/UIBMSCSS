<?php
/** WP-08: native template catalogue and Reading settings destinations.
 * No custom template resolver, duplicate assignment storage or content writes.
 */
defined( 'ABSPATH' ) || exit;

/** Read-only snapshot for one authorized Theme Builder render. The native
 * registries remain authoritative; no option, cache or second assignment
 * store. Keep the post-type-filtered query separate for native semantics.
 */
function uibms_reference_builder_catalogue() {
    $theme = get_stylesheet();
    $templates = array();
    $blocks = array();
    foreach ( get_block_templates( array(), 'wp_template' ) as $template ) {
        if ( $theme === $template->theme ) {
            $templates[ $template->slug ] = $template;
            $blocks[ $template->slug ] = parse_blocks( $template->content );
        }
    }
    $parts = array();
    foreach ( array( 'header', 'footer' ) as $area ) {
        $parts[ $area ] = array();
        foreach ( get_block_templates( array( 'area' => $area ), 'wp_template_part' ) as $item ) {
            if ( $area === $item->area && $theme === $item->theme ) {
                $parts[ $area ][ $item->slug ] = $item;
            }
        }
        uasort( $parts[ $area ], static function ( $a, $b ) use ( $area ) {
            if ( $area === $a->slug ) {
                return $area === $b->slug ? 0 : -1;
            }
            if ( $area === $b->slug ) {
                return 1;
            }
            return strnatcasecmp( $a->title, $b->title );
        } );
    }
    $post_templates = array();
    foreach ( get_block_templates( array( 'post_type' => 'post' ), 'wp_template' ) as $template ) {
        if ( $theme === $template->theme ) {
            $post_templates[ $template->slug ] = $template;
        }
    }
    return array( 'theme' => $theme, 'templates' => $templates, 'blocks' => $blocks,
        'parts' => $parts, 'post_templates' => $post_templates,
        'patterns' => WP_Block_Patterns_Registry::get_instance()->get_all_registered() );
}

function uibms_reference_render_template_builder( $catalogue ) {
    if ( ! current_user_can( 'edit_theme_options' ) ) {
        return;
    }
    $native = admin_url( 'site-editor.php' );
    $templates = $catalogue['templates'];
    uasort( $templates, static function ( $a, $b ) {
        if ( 'page' === $a->slug ) {
            return 'page' === $b->slug ? 0 : -1;
        }
        if ( 'page' === $b->slug ) {
            return 1;
        }
        return strnatcasecmp( $a->title, $b->title );
    } );
    ?>
    <section id="uibms-builder-templates" aria-labelledby="uibms-builder-templates-title">
        <h2 id="uibms-builder-templates-title"><?php esc_html_e( 'Page templates', 'uibms-reference' ); ?></h2>
        <p><?php esc_html_e( 'Standard is the default page: one native H1, a constrained reading rail, wide/full blocks, and the shared header and footer. Full-width Page uses the available region; use a constrained Group for readable long-form text. Start, End and Both sidebars use logical placement and native editable blocks. Full-width Sections is the title-free content canvas; Blank Full-width Canvas has no header, footer or automatic title. Add an appropriate H1 to title-free content.', 'uibms-reference' ); ?></p>
        <p><?php esc_html_e( 'Create or edit templates visually in the native Site Editor. In the individual Page editor, open Template and choose the desired existing template, then Save. A shared template edit affects its assigned pages; assigning another template to one page does not rewrite the page content or other assignments.', 'uibms-reference' ); ?></p>
        <p><a class="button" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( add_query_arg( 'p', '/template', $native ) ); ?>"><?php esc_html_e( 'Manage or create templates', 'uibms-reference' ); ?></a>
           <a class="button" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( admin_url( 'edit.php?post_type=page' ) ); ?>"><?php esc_html_e( 'Manage individual page assignments', 'uibms-reference' ); ?></a></p>
        <?php if ( current_user_can( 'manage_options' ) ) : ?>
            <h3><?php esc_html_e( 'Native Reading settings', 'uibms-reference' ); ?></h3>
            <p data-uibms-reading-mode="<?php echo esc_attr( 'page' === get_option( 'show_on_front' ) ? 'page' : 'posts' ); ?>"><?php echo esc_html( 'page' === get_option( 'show_on_front' ) ? __( 'A static page is selected as the homepage.', 'uibms-reference' ) : __( 'The latest posts are selected as the homepage.', 'uibms-reference' ) ); ?></p>
            <?php if ( 'page' === get_option( 'show_on_front' ) ) : ?>
                <p><?php echo esc_html( sprintf( __( 'Homepage: %s', 'uibms-reference' ), get_option( 'page_on_front' ) ? get_the_title( (int) get_option( 'page_on_front' ) ) : __( 'Not selected', 'uibms-reference' ) ) ); ?>
                   <?php echo esc_html( sprintf( __( 'Posts page: %s', 'uibms-reference' ), get_option( 'page_for_posts' ) ? get_the_title( (int) get_option( 'page_for_posts' ) ) : __( 'Not selected', 'uibms-reference' ) ) ); ?></p>
            <?php endif; ?>
            <p><a class="button" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( admin_url( 'options-reading.php' ) ); ?>"><?php esc_html_e( 'Edit Reading settings', 'uibms-reference' ); ?></a></p>
        <?php endif; ?>
        <h3><?php esc_html_e( 'Available native templates', 'uibms-reference' ); ?></h3>
        <p class="description"><?php esc_html_e( 'This is the saved native catalogue, including your custom templates. WordPress resolves front page, posts page, single, taxonomy, archive, search and not-found templates using its own hierarchy; absent specialized templates inherit their native fallback. No parallel assignment table is stored.', 'uibms-reference' ); ?></p>
        <ul class="uibms-builder-template-catalogue">
            <?php foreach ( $templates as $slug => $template ) : ?>
                <li>
                    <strong><?php echo esc_html( 'page' === $slug && 'theme' === $template->source ? __( 'Page — Standard', 'uibms-reference' ) : $template->title ); ?></strong>
                    <span class="description"><?php echo esc_html( 'theme' === $template->source ? __( 'Theme starting template', 'uibms-reference' ) : __( 'Native saved template', 'uibms-reference' ) ); ?></span>
                    <a class="button" data-uibms-page-template="<?php echo esc_attr( $slug ); ?>" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( uibms_reference_header_editor_url( $template ) ); ?>"><?php echo esc_html( sprintf( __( 'Edit %s visually', 'uibms-reference' ), $template->title ) ); ?></a>
                </li>
            <?php endforeach; ?>
        </ul>
    </section>
    <?php
}
