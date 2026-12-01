<?php
/** WP-14: native independently editable section patterns.
 * Core registers pattern files and owns all preview, search, insertion,
 * pattern management and persistence. No second catalogue store.
 */
defined( 'ABSPATH' ) || exit;

function uibms_reference_section_library_categories() {
    return array(
        'uibms-sections-hero' => __( 'UIBMS — Heroes', 'uibms-reference' ),
        'uibms-sections-about' => __( 'UIBMS — About', 'uibms-reference' ),
        'uibms-sections-services' => __( 'UIBMS — Services', 'uibms-reference' ),
        'uibms-sections-features' => __( 'UIBMS — Features', 'uibms-reference' ),
        'uibms-sections-team' => __( 'UIBMS — Team', 'uibms-reference' ),
        'uibms-sections-testimonials' => __( 'UIBMS — Testimonials', 'uibms-reference' ),
        'uibms-sections-pricing' => __( 'UIBMS — Pricing', 'uibms-reference' ),
        'uibms-sections-portfolio' => __( 'UIBMS — Portfolio', 'uibms-reference' ),
        'uibms-sections-gallery' => __( 'UIBMS — Galleries', 'uibms-reference' ),
        'uibms-sections-blog' => __( 'UIBMS — Blog', 'uibms-reference' ),
        'uibms-sections-statistics' => __( 'UIBMS — Statistics', 'uibms-reference' ),
        'uibms-sections-faq' => __( 'UIBMS — FAQs', 'uibms-reference' ),
        'uibms-sections-contact' => __( 'UIBMS — Contact', 'uibms-reference' ),
        'uibms-sections-cta' => __( 'UIBMS — Calls to action', 'uibms-reference' ),
        'uibms-sections-partners' => __( 'UIBMS — Partners', 'uibms-reference' ),
        'uibms-sections-timeline' => __( 'UIBMS — Timelines', 'uibms-reference' ),
        'uibms-sections-newsletter' => __( 'UIBMS — Newsletters', 'uibms-reference' ),
        'uibms-sections-text' => __( 'UIBMS — Legal and text', 'uibms-reference' ),
        'uibms-sections-navigation' => __( 'UIBMS — Navigation', 'uibms-reference' ),
    );
}

function uibms_reference_register_section_categories() {
    foreach ( uibms_reference_section_library_categories() as $slug => $label ) {
        register_block_pattern_category( $slug, array( 'label' => $label ) );
    }
}
add_action( 'init', 'uibms_reference_register_section_categories', 9 );

function uibms_reference_render_section_library() {
    if ( ! current_user_can( 'edit_theme_options' ) ) {
        return;
    }
    $categories = uibms_reference_section_library_categories();
    $counts = array_fill_keys( array_keys( $categories ), 0 );
    $total = 0;
    foreach ( WP_Block_Patterns_Registry::get_instance()->get_all_registered() as $pattern ) {
        if ( ! str_starts_with( $pattern['name'], 'uibms-reference/section-' ) ) {
            continue;
        }
        ++$total;
        foreach ( $pattern['categories'] ?? array() as $slug ) {
            if ( isset( $counts[ $slug ] ) ) {
                ++$counts[ $slug ];
            }
        }
    }
    $native = admin_url( 'site-editor.php' );
    ?>
    <section id="uibms-builder-section-library" aria-labelledby="uibms-builder-section-library-title">
        <h2 id="uibms-builder-section-library-title"><?php esc_html_e( 'Section pattern library', 'uibms-reference' ); ?></h2>
        <p><?php echo esc_html( sprintf( __( '%d independently editable native section patterns. Insert only the sections you choose, through the ordinary block inserter. Search and preview the actual native patterns in the Site Editor.', 'uibms-reference' ), $total ) ); ?></p>
        <p><?php esc_html_e( 'Patterns inherit the website appearance. Use native block settings or the existing local UIBMS appearance context to customise an inserted section. Sample text, prices, quotations, links and illustrations are starting content, not published claims or configured services. Replace them before publishing. Newsletter patterns require your own subscription destination; contact links require your own address. Bundled illustrations are local original abstract studies, not portraits or client work.', 'uibms-reference' ); ?></p>
        <p><?php esc_html_e( 'Create or manage your own synced or unsynced patterns using the native pattern manager. Supported content overrides, import and export remain WordPress-owned. Nothing is imported or published automatically. Blank pages and existing content remain untouched.', 'uibms-reference' ); ?></p>
        <p><a class="button" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( add_query_arg( 'p', '/pattern', $native ) ); ?>"><?php esc_html_e( 'Open native pattern library', 'uibms-reference' ); ?></a></p>
        <ul class="uibms-builder-template-catalogue">
            <?php foreach ( $categories as $slug => $label ) : ?>
                <li data-uibms-section-category="<?php echo esc_attr( $slug ); ?>" data-uibms-section-count="<?php echo esc_attr( (string) $counts[ $slug ] ); ?>">
                    <strong><?php echo esc_html( $label ); ?></strong>
                    <span class="description"><?php echo esc_html( sprintf( _n( '%d section', '%d sections', $counts[ $slug ], 'uibms-reference' ), $counts[ $slug ] ) ); ?></span>
                    <a class="button" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( add_query_arg( array( 'p' => '/pattern', 'categoryId' => $slug ), $native ) ); ?>"><?php esc_html_e( 'Browse native previews', 'uibms-reference' ); ?></a>
                </li>
            <?php endforeach; ?>
        </ul>
    </section>
    <?php
}
