<?php
/** WP-15: native page compositions and coordinated starter suggestions.
 * The native pattern files own the recipes; nothing creates or publishes
 * a page, changes settings, assigns a template or imports sample content.
 */
defined( 'ABSPATH' ) || exit;

function uibms_reference_starter_families() {
    return array(
        'business' => array(
            'label' => __( 'Business', 'uibms-reference' ),
            'description' => __( 'A service-led company site with an introduction, service overview, selected work and enquiry page.', 'uibms-reference' ),
            'header' => 'header',
            'footer' => 'footer-columns',
        ),
        'editorial' => array(
            'label' => __( 'Editorial', 'uibms-reference' ),
            'description' => __( 'A journal-led website with recent writing, an author introduction and a native article archive.', 'uibms-reference' ),
            'header' => 'header-minimal',
            'footer' => 'footer-centered',
        ),
        'creative' => array(
            'label' => __( 'Creative', 'uibms-reference' ),
            'description' => __( 'A project-led portfolio using visual studies, independent project cards and a contact page.', 'uibms-reference' ),
            'header' => 'header-centered',
            'footer' => 'footer-centered',
        ),
        'technology' => array(
            'label' => __( 'Technology', 'uibms-reference' ),
            'description' => __( 'A product introduction, feature and pricing pages, practical questions and enquiry details.', 'uibms-reference' ),
            'header' => 'header-split',
            'footer' => 'footer-columns',
        ),
        'hospitality' => array(
            'label' => __( 'Hospitality', 'uibms-reference' ),
            'description' => __( 'A visual venue or visitor-service introduction, image collection and useful contact information. Add actual availability and booking destinations.', 'uibms-reference' ),
            'header' => 'header-centered',
            'footer' => 'footer-columns',
        ),
        'professional' => array(
            'label' => __( 'Professional', 'uibms-reference' ),
            'description' => __( 'A practice-led website with a clear working process, approved testimonials and editorial updates.', 'uibms-reference' ),
            'header' => 'header-minimal',
            'footer' => 'footer',
        ),
    );
}

function uibms_reference_register_page_categories() {
    register_block_pattern_category( 'uibms-page-compositions', array(
        'label' => __( 'UIBMS — Complete pages', 'uibms-reference' ),
    ) );
    foreach ( uibms_reference_starter_families() as $slug => $family ) {
        register_block_pattern_category( 'uibms-starters-' . $slug, array(
            /* translators: %s: starter design family. */
            'label' => sprintf( __( 'UIBMS starter — %s', 'uibms-reference' ), $family['label'] ),
        ) );
    }
}
add_action( 'init', 'uibms_reference_register_page_categories', 9 );

/** Compose from already registered section patterns when WordPress
 * lazily loads the page pattern file. Native blocks remain independent.
 * Only link/anchor content changes; no parallel markup or CSS renderer.
 */
function uibms_reference_compose_page_sections( $page, $sections ) {
    $registry = WP_Block_Patterns_Registry::get_instance();
    $anchors = array();
    foreach ( $sections as $role => $slug ) {
        $anchors[ $role ] = 'uibms-' . $page . '-' . $role;
    }
    $content = array();
    foreach ( $sections as $role => $slug ) {
        $pattern = $registry->get_registered( 'uibms-reference/' . $slug );
        if ( ! is_array( $pattern ) || empty( $pattern['content'] ) ) {
            // Do not emit an incomplete composition when a dependency
            // was intentionally unregistered or cannot be loaded.
            return '';
        }
        $html = new WP_HTML_Tag_Processor( $pattern['content'] );
        if ( ! $html->next_tag( array( 'tag_name' => 'SECTION', 'class_name' => 'wp-block-group' ) ) ) {
            return '';
        }
        $html->set_attribute( 'id', $anchors[ $role ] );
        while ( $html->next_tag( 'A' ) ) {
            $href = $html->get_attribute( 'href' );
            if ( is_string( $href ) && str_starts_with( $href, '#' ) ) {
                $destination = substr( $href, 1 );
                if ( isset( $anchors[ $destination ] ) ) {
                    $html->set_attribute( 'href', '#' . $anchors[ $destination ] );
                }
            }
        }
        $content[] = $html->get_updated_html();
    }
    return implode( "\n", $content );
}

/** Read-only access to the actual native pattern catalogue and existing
 * template parts; recommendations are not automatic assignments.
 */
function uibms_reference_render_page_library() {
    if ( ! current_user_can( 'edit_theme_options' ) ) {
        return;
    }
    $families = uibms_reference_starter_families();
    $patterns = array_filter( WP_Block_Patterns_Registry::get_instance()->get_all_registered(), static function ( $pattern ) {
        return str_starts_with( $pattern['name'], 'uibms-reference/page-' );
    } );
    $headers = uibms_reference_header_catalogue();
    $footers = uibms_reference_footer_catalogue();
    $native = admin_url( 'site-editor.php' );
    ?>
    <section id="uibms-builder-page-library" aria-labelledby="uibms-builder-page-library-title">
        <h2 id="uibms-builder-page-library-title"><?php esc_html_e( 'Page compositions and website starters', 'uibms-reference' ); ?></h2>
        <p><?php echo esc_html( sprintf( __( '%d complete native page compositions and six coordinated starter suggestions. Create a blank page normally, then choose a complete page pattern from the native inserter or build from individual sections. Use the ordinary Page template and give the page a descriptive title; its native Post Title supplies the H1. Nothing is imported or published automatically.', 'uibms-reference' ), count( $patterns ) ) ); ?></p>
        <p><?php esc_html_e( 'Preview the matching home and companion pages. Create only the pages you need, edit the actual page content, and use the native Navigation, template parts and Reading settings to connect the website. Suggested header and footer parts are optional: edit them and assign the parts through the actual native template editor. Existing pages, menu assignments, global styles and homepage settings stay unchanged until you explicitly edit and Save them.', 'uibms-reference' ); ?></p>
        <p><?php esc_html_e( 'Insert one complete composition per page to retain unique section anchors. The included page-level links connect matching sections; replace example service destinations, email addresses, newsletter links, prices and illustrative media before publishing. If you choose a template without a native Post Title, add an appropriate H1 in the page editor. The starter families reuse the same appearance controls; they are not separate themes or forced color presets.', 'uibms-reference' ); ?></p>
        <p><a class="button" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( add_query_arg( array( 'p' => '/pattern', 'categoryId' => 'uibms-page-compositions' ), $native ) ); ?>"><?php esc_html_e( 'Preview all complete pages', 'uibms-reference' ); ?></a>
           <?php if ( current_user_can( 'edit_pages' ) ) : ?>
            <a class="button" href="<?php echo esc_url( admin_url( 'post-new.php?post_type=page' ) ); ?>"><?php esc_html_e( 'Create a blank page', 'uibms-reference' ); ?></a>
           <?php endif; ?>
        </p>
        <ul class="uibms-builder-template-catalogue">
            <?php foreach ( $families as $slug => $family ) : ?>
                <li data-uibms-starter-family="<?php echo esc_attr( $slug ); ?>">
                    <strong><?php echo esc_html( $family['label'] ); ?></strong>
                    <span class="description"><?php echo esc_html( $family['description'] ); ?></span>
                    <ul>
                        <?php foreach ( $patterns as $pattern ) : ?>
                            <?php if ( in_array( 'uibms-starters-' . $slug, $pattern['categories'] ?? array(), true ) ) : ?>
                                <li data-uibms-starter-page="<?php echo esc_attr( $pattern['name'] ); ?>"><?php echo esc_html( $pattern['title'] ); ?></li>
                            <?php endif; ?>
                        <?php endforeach; ?>
                    </ul>
                    <a class="button" data-uibms-starter-preview target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( add_query_arg( array( 'p' => '/pattern', 'categoryId' => 'uibms-starters-' . $slug ), $native ) ); ?>"><?php esc_html_e( 'Browse matching page previews', 'uibms-reference' ); ?></a>
                    <?php if ( isset( $headers[ $family['header'] ] ) ) : ?>
                        <a class="button" data-uibms-starter-header="<?php echo esc_attr( $family['header'] ); ?>" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( uibms_reference_header_editor_url( $headers[ $family['header'] ] ) ); ?>"><?php echo esc_html( sprintf( __( 'Suggested header: %s', 'uibms-reference' ), $headers[ $family['header'] ]->title ) ); ?></a>
                    <?php endif; ?>
                    <?php if ( isset( $footers[ $family['footer'] ] ) ) : ?>
                        <a class="button" data-uibms-starter-footer="<?php echo esc_attr( $family['footer'] ); ?>" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( uibms_reference_header_editor_url( $footers[ $family['footer'] ] ) ); ?>"><?php echo esc_html( sprintf( __( 'Suggested footer: %s', 'uibms-reference' ), $footers[ $family['footer'] ]->title ) ); ?></a>
                    <?php endif; ?>
                </li>
            <?php endforeach; ?>
        </ul>
    </section>
    <?php
}
