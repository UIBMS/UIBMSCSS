<?php
/**
 * WP-09: native unsynced starting patterns and visual editing destinations.
 * WordPress owns post context, queries, authored patterns and publication.
 */
defined( 'ABSPATH' ) || exit;

function uibms_reference_post_card_category() {
    register_block_pattern_category( 'uibms-post-cards', array(
        'label' => __( 'UIBMS Post Cards', 'uibms-reference' ),
        'description' => __( 'Reusable article compositions for native Post Template blocks.', 'uibms-reference' ),
    ) );
}
add_action( 'init', 'uibms_reference_post_card_category', 9 );

function uibms_reference_render_post_card_builder() {
    if ( ! current_user_can( 'edit_theme_options' ) ) {
        return;
    }
    $registry = WP_Block_Patterns_Registry::get_instance();
    $native = admin_url( 'site-editor.php' );
    ?>
    <section id="uibms-builder-post-cards" aria-labelledby="uibms-builder-post-cards-title">
        <h2 id="uibms-builder-post-cards-title"><?php esc_html_e( 'Post cards', 'uibms-reference' ); ?></h2>
        <p><?php esc_html_e( 'A card is one editable native article Group inside a Query Loop’s Post Template. The same composition repeats for every result. The Query Loop owns which posts appear; the Post Template owns collection layout; the card owns only its content and appearance.', 'uibms-reference' ); ?></p>
        <p><?php esc_html_e( 'Classic is the factory card. It uses a 16:9 cover image when available, category, linked title, author, publication date, excerpt and an ordinary Read More link. Tags are optional native Post Terms blocks. No dummy image, copied post fields, click-anywhere script or extra query is added. Compact is a text-first alternative.', 'uibms-reference' ); ?></p>
        <h3><?php esc_html_e( 'Native card starting patterns', 'uibms-reference' ); ?></h3>
        <ul>
            <?php foreach ( array( 'uibms-reference/post-card-classic', 'uibms-reference/post-card-compact' ) as $slug ) : ?>
                <?php $pattern = $registry->get_registered( $slug ); ?>
                <?php if ( is_array( $pattern ) ) : ?>
                    <li data-uibms-card-pattern="<?php echo esc_attr( $slug ); ?>">
                        <strong><?php echo esc_html( $pattern['title'] ); ?></strong>
                        <span class="description"><?php echo esc_html( $pattern['description'] ?? '' ); ?></span>
                    </li>
                <?php endif; ?>
            <?php endforeach; ?>
        </ul>
        <p><?php esc_html_e( 'Open a template below, select its Post Template in List View, and insert a card from the UIBMS Post Cards pattern category inside it. Remove the old card Group if replacing it. Reorder, add or remove the native child blocks, and use the Group’s native Styles and Dimensions controls to edit the card. Save the template explicitly in the Site Editor. To reuse an edited composition, select its Group and create a native unsynced pattern; insert it in another Post Template. The copied composition remains independently editable, including for a future related-articles query.', 'uibms-reference' ); ?></p>
        <p><a class="button" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( add_query_arg( 'path', '/pattern', $native ) ); ?>"><?php esc_html_e( 'Browse or manage native card patterns', 'uibms-reference' ); ?></a></p>
        <h3><?php esc_html_e( 'Edit a card in its actual template', 'uibms-reference' ); ?></h3>
        <ul class="uibms-builder-template-catalogue">
            <?php foreach ( array( 'home', 'archive', 'search', 'index' ) as $slug ) : ?>
                <?php $template = get_block_template( get_stylesheet() . '//' . $slug, 'wp_template' ); ?>
                <?php if ( $template ) : ?>
                    <li>
                        <strong><?php echo esc_html( $template->title ); ?></strong>
                        <a class="button" data-uibms-card-template="<?php echo esc_attr( $slug ); ?>" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( uibms_reference_header_editor_url( $template ) ); ?>"><?php echo esc_html( sprintf( __( 'Edit %s visually', 'uibms-reference' ), $template->title ) ); ?></a>
                    </li>
                <?php endif; ?>
            <?php endforeach; ?>
        </ul>
        <p class="description"><?php esc_html_e( 'The native template and pattern records are authoritative. Changes to a saved template apply wherever it is resolved; copying a card pattern does not change other saved cards. Collection layouts are edited in Blog archives; related-articles queries belong to the separate single-post batch.', 'uibms-reference' ); ?></p>
    </section>
    <?php
}
