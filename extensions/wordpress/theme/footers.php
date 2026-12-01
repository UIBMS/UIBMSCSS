<?php
/** WP-07: native reusable footer parts and read-only template assignments. */
defined( 'ABSPATH' ) || exit;

function uibms_reference_footer_catalogue() {
    $parts = array();
    foreach ( get_block_templates( array( 'area' => 'footer' ), 'wp_template_part' ) as $part ) {
        if ( 'footer' === $part->area && get_stylesheet() === $part->theme ) {
            $parts[ $part->slug ] = $part;
        }
    }
    uasort( $parts, static function ( $a, $b ) {
        if ( 'footer' === $a->slug ) {
            return 'footer' === $b->slug ? 0 : -1;
        }
        if ( 'footer' === $b->slug ) {
            return 1;
        }
        return strnatcasecmp( $a->title, $b->title );
    } );
    return $parts;
}

function uibms_reference_render_footer_builder() {
    if ( ! current_user_can( 'edit_theme_options' ) ) {
        return;
    }
    $parts = uibms_reference_footer_catalogue();
    ?>
    <section id="uibms-builder-footer" aria-labelledby="uibms-builder-footer-title">
        <h2 id="uibms-builder-footer-title"><?php esc_html_e( 'Footer', 'uibms-reference' ); ?></h2>
        <p><?php esc_html_e( 'Edit reusable native footer parts visually in the Site Editor. Classic starts with two rows: site identity and editable copyright. Add optional navigation, columns, rows and compatible blocks with native spacing, proportions and appearance controls. No mandatory branding or fabricated contact details.', 'uibms-reference' ); ?></p>
        <p><a class="button" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( add_query_arg( 'path', '/pattern', admin_url( 'site-editor.php' ) ) ); ?>"><?php esc_html_e( 'Manage or create footer template parts', 'uibms-reference' ); ?></a></p>
        <h3><?php esc_html_e( 'Reusable footers', 'uibms-reference' ); ?></h3>
        <p class="description"><?php esc_html_e( 'Classic is the initial composition. Centered and Columns are optional starting points. Create a native Footer template part or copy blocks from a starting composition to make a custom footer. Select a saved navigation menu if needed, or remove the Navigation block. Native Save publishes the part wherever it is assigned.', 'uibms-reference' ); ?></p>
        <ul class="uibms-builder-footer-catalogue">
            <?php foreach ( $parts as $slug => $part ) : ?>
                <li>
                    <strong><?php echo esc_html( 'footer' === $slug && 'theme' === $part->source ? __( 'Footer — Classic', 'uibms-reference' ) : $part->title ); ?></strong>
                    <span class="description"><?php echo esc_html( 'theme' === $part->source ? __( 'Theme starting composition', 'uibms-reference' ) : __( 'Native saved footer', 'uibms-reference' ) ); ?></span>
                    <a class="button" data-uibms-footer-part="<?php echo esc_attr( $slug ); ?>" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( uibms_reference_header_editor_url( $part ) ); ?>"><?php echo esc_html( sprintf( __( 'Edit %s visually', 'uibms-reference' ), $part->title ) ); ?></a>
                </li>
            <?php endforeach; ?>
        </ul>
        <h3><?php esc_html_e( 'Footer assignments', 'uibms-reference' ); ?></h3>
        <p class="description"><?php esc_html_e( 'Open a template, select its native Footer Template Part, choose Replace, select an existing footer, then Save. A canvas without a footer remains untouched. The catalogue reports saved native assignments, not a second assignment setting.', 'uibms-reference' ); ?></p>
        <ul class="uibms-builder-footer-catalogue">
            <?php foreach ( get_block_templates( array(), 'wp_template' ) as $template ) : ?>
                <?php
                if ( get_stylesheet() !== $template->theme ) {
                    continue;
                }
                $refs = uibms_reference_header_references( parse_blocks( $template->content ), $parts, get_stylesheet(), 'footer' );
                $names = array_map( static function ( $slug ) use ( $parts ) {
                    return isset( $parts[ $slug ] ) ? $parts[ $slug ]->title : sprintf( __( 'Unavailable footer: %s', 'uibms-reference' ), $slug );
                }, $refs );
                ?>
                <li>
                    <strong><?php echo esc_html( $template->title ); ?></strong>
                    <span class="description" data-uibms-footer-assignment="<?php echo esc_attr( $template->slug ); ?>"><?php echo esc_html( $names ? implode( ', ', $names ) : __( 'No footer template part', 'uibms-reference' ) ); ?></span>
                    <a class="button" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( uibms_reference_header_editor_url( $template ) ); ?>"><?php echo esc_html( sprintf( __( 'Edit %s assignment', 'uibms-reference' ), $template->title ) ); ?></a>
                </li>
            <?php endforeach; ?>
        </ul>
    </section>
    <?php
}
