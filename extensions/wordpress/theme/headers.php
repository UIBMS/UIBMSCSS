<?php
/** WP-06: native reusable header parts and template assignments.
 * WordPress owns content, menu references, permissions, revisions and Save.
 * This workspace reads the live catalogue; it does not write any records.
 */
defined( 'ABSPATH' ) || exit;

function uibms_reference_header_styles() {
    // These are opt-in native block style variations. Sticky/transparent
    // are qualified only by the owned outer header Group inside a header
    // template part. A user can remove the additional class to opt out.
    register_block_style( 'core/group', array(
        'name' => 'uibms-header-sticky',
        'label' => __( 'Header — Sticky', 'uibms-reference' ),
    ) );
    register_block_style( 'core/group', array(
        'name' => 'uibms-header-transparent',
        'label' => __( 'Header — Transparent overlay', 'uibms-reference' ),
    ) );
    register_block_style( 'core/navigation', array(
        'name' => 'uibms-mega',
        'label' => __( 'Header — Mega menu links', 'uibms-reference' ),
    ) );
}
add_action( 'init', 'uibms_reference_header_styles' );

/** Native IDs are used unchanged; never invent a second assignment key. */
function uibms_reference_header_editor_url( $template ) {
    return add_query_arg( array(
        'postType' => $template->type,
        'postId' => $template->id,
        'canvas' => 'edit',
    ), admin_url( 'site-editor.php' ) );
}

function uibms_reference_header_catalogue() {
    $parts = array();
    foreach ( get_block_templates( array( 'area' => 'header' ), 'wp_template_part' ) as $part ) {
        if ( 'header' === $part->area && get_stylesheet() === $part->theme ) {
            $parts[ $part->slug ] = $part;
        }
    }
    uasort( $parts, static function ( $a, $b ) {
        if ( 'header' === $a->slug ) {
            return -1;
        }
        if ( 'header' === $b->slug ) {
            return 1;
        }
        return strnatcasecmp( $a->title, $b->title );
    } );
    return $parts;
}

/** Read native template-part references without rendering any content.
 * Include nested refs, but do not traverse unrelated referenced parts or
 * invent a header in a canvas/third-party composition.
 */
function uibms_reference_header_references( $blocks, $parts, $theme, $area = 'header' ) {
    $result = array();
    foreach ( $blocks as $block ) {
        if ( 'core/template-part' === ( $block['blockName'] ?? '' ) ) {
            $attrs = $block['attrs'] ?? array();
            $slug = $attrs['slug'] ?? '';
            if ( $theme === ( $attrs['theme'] ?? $theme ) &&
                is_string( $slug ) && ( isset( $parts[ $slug ] ) || $area === ( $attrs['tagName'] ?? '' ) || $area === ( $attrs['area'] ?? '' ) ) ) {
                $result[] = $slug;
            }
        }
        if ( ! empty( $block['innerBlocks'] ) ) {
            $result = array_merge( $result, uibms_reference_header_references( $block['innerBlocks'], $parts, $theme, $area ) );
        }
    }
    return $result;
}

function uibms_reference_render_header_builder() {
    if ( ! current_user_can( 'edit_theme_options' ) ) {
        return;
    }
    $parts = uibms_reference_header_catalogue();
    $native = admin_url( 'site-editor.php' );
    ?>
    <section id="uibms-builder-header" aria-labelledby="uibms-builder-header-title">
        <h2 id="uibms-builder-header-title"><?php esc_html_e( 'Header and navigation', 'uibms-reference' ); ?></h2>
        <p><?php esc_html_e( 'Choose a reusable native header, then edit its rows, logo, alignment, spacing, colors and compatible blocks visually in the Site Editor. Changes to a saved header part apply wherever it is assigned. Native Save publishes the native part; the appearance form does not rewrite it.', 'uibms-reference' ); ?></p>
        <p><a class="button" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( add_query_arg( 'path', '/pattern', $native ) ); ?>"><?php esc_html_e( 'Manage or create header template parts', 'uibms-reference' ); ?></a>
           <a class="button" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( add_query_arg( 'path', '/navigation', $native ) ); ?>"><?php esc_html_e( 'Manage navigation menus', 'uibms-reference' ); ?></a></p>
        <h3><?php esc_html_e( 'Reusable headers', 'uibms-reference' ); ?></h3>
        <p class="description"><?php esc_html_e( 'Classic is the initial header. Centered, Split, Multilevel, Vertical and Minimal are additional starting compositions. Create a new Header template part in the native Patterns manager for a custom header, or copy blocks from one of these starting compositions. The catalogue also includes your saved custom header parts.', 'uibms-reference' ); ?></p>
        <ul class="uibms-builder-header-catalogue">
            <?php foreach ( $parts as $slug => $part ) : ?>
                <li>
                    <strong><?php echo esc_html( 'header' === $slug && 'theme' === $part->source ? __( 'Header — Classic', 'uibms-reference' ) : $part->title ); ?></strong>
                    <span class="description"><?php echo esc_html( 'theme' === $part->source ? __( 'Theme starting composition', 'uibms-reference' ) : __( 'Native saved header', 'uibms-reference' ) ); ?></span>
                    <a class="button" data-uibms-header-part="<?php echo esc_attr( $slug ); ?>" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( uibms_reference_header_editor_url( $part ) ); ?>"><?php echo esc_html( sprintf( __( 'Edit %s visually', 'uibms-reference' ), $part->title ) ); ?></a>
                </li>
            <?php endforeach; ?>
        </ul>
        <p><?php esc_html_e( 'For the supplied outer Header Group, its native block Styles panel offers Sticky and Transparent overlay. Both are off by default. Transparent overlay intentionally covers the following content; use it with a suitable hero, readable foreground and enough native content padding. The Navigation block also offers a Mega menu links style. Native Overlay menu and orientation settings remain available. No extra menu list is generated.', 'uibms-reference' ); ?></p>
        <p><?php esc_html_e( 'The starting compositions use WordPress’s native menu fallback until you choose a saved menu. In each header, select the same existing Navigation menu to pin a shared primary list. Mobile uses that very same list and native overlay controls; do not copy links into a second menu.', 'uibms-reference' ); ?></p>
        <h3><?php esc_html_e( 'Header assignments', 'uibms-reference' ); ?></h3>
        <p class="description"><?php esc_html_e( 'Assignments are native Template Part blocks in each template. Open a template, select its Header part, choose Replace in the block options, select an existing header, then Save. A canvas without a header stays untouched. This is the current saved assignment, not a pending appearance-form selection.', 'uibms-reference' ); ?></p>
        <ul class="uibms-builder-header-catalogue">
            <?php foreach ( get_block_templates( array(), 'wp_template' ) as $template ) : ?>
                <?php
                if ( get_stylesheet() !== $template->theme ) {
                    continue;
                }
                $refs = uibms_reference_header_references( parse_blocks( $template->content ), $parts, get_stylesheet() );
                $names = array_map( static function ( $slug ) use ( $parts ) {
                    return isset( $parts[ $slug ] ) ? $parts[ $slug ]->title : sprintf( __( 'Unavailable header: %s', 'uibms-reference' ), $slug );
                }, $refs );
                ?>
                <li>
                    <strong><?php echo esc_html( $template->title ); ?></strong>
                    <span class="description" data-uibms-header-assignment="<?php echo esc_attr( $template->slug ); ?>"><?php echo esc_html( $names ? implode( ', ', $names ) : __( 'No header template part', 'uibms-reference' ) ); ?></span>
                    <a class="button" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( uibms_reference_header_editor_url( $template ) ); ?>"><?php echo esc_html( sprintf( __( 'Edit %s assignment', 'uibms-reference' ), $template->title ) ); ?></a>
                </li>
            <?php endforeach; ?>
        </ul>
    </section>
    <?php
}
