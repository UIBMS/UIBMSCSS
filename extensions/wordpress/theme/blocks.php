<?php
/** WP-12/13: native block configuration catalogue and local layout profiles.
 *  Native Global Styles, local style attributes and unsynced patterns own
 *  author settings. The existing UIBMS profile schema is the only
 *  vocabulary for the independently inherited contextual axes.
 */
defined( 'ABSPATH' ) || exit;

function uibms_reference_block_context_options() {
    static $profiles = null;
    if ( null === $profiles ) {
        $profiles = array();
        foreach ( uibms_reference_appearance_schema() as $axis => $profile ) {
            // Site-layout owns the document shell, not a content subtree.
            // Material is not present in the maintained native schema.
            if ( 'site-layout' !== $axis ) {
                $profiles[ $axis ] = array(
                    'label' => $profile['label'],
                    'values' => array_keys( $profile['options'] ),
                );
            }
        }
    }
    return $profiles;
}

/** Never turn untrusted attribute values into CSS, classes or arbitrary
 *  HTML attribute names. Absent and unknown inputs keep inheritance.
 */
function uibms_reference_block_context_attributes( $context ) {
    $out = array();
    if ( ! is_array( $context ) ) {
        return $out;
    }
    foreach ( uibms_reference_block_context_options() as $axis => $profile ) {
        $value = $context[ $axis ] ?? null;
        if ( is_string( $value ) && in_array( $value, $profile['values'], true ) ) {
            $out[ 'data-' . $axis ] = $value;
        }
    }
    return $out;
}

/** These existing native layout owners can contain independent appearance
 * subtrees. Grid, Row and Stack are already Group variations. Keep the
 * allowlist authoritative for the editor, rendering and geometry boundary.
 */
function uibms_reference_block_context_classes() {
    return array(
        'core/group'   => 'wp-block-group',
        'core/cover'   => 'wp-block-cover',
        'core/columns' => 'wp-block-columns',
        'core/column'  => 'wp-block-column',
    );
}

function uibms_reference_block_context_schema( $args, $name ) {
    if ( isset( uibms_reference_block_context_classes()[ $name ] ) ) {
        // The server block definition is bootstrapped by WordPress in the
        // post and Site Editors. No custom saved block or save-markup filter.
        $args['attributes']['uibmsContext'] = array( 'type' => 'object' );
    }
    return $args;
}
add_filter( 'register_block_type_args', 'uibms_reference_block_context_schema', 10, 2 );

function uibms_reference_render_block_context( $content, $block ) {
    $class = uibms_reference_block_context_classes()[ $block['blockName'] ?? '' ] ?? null;
    $attributes = uibms_reference_block_context_attributes( $block['attrs']['uibmsContext'] ?? null );
    if ( ! $class || ! $attributes || '' === $content ) {
        return $content;
    }
    $html = new WP_HTML_Tag_Processor( $content );
    // Never apply an owner's context to a nested block if another filter
    // removes or replaces the actual native outer wrapper.
    if ( ! $html->next_tag() || ! $html->has_class( $class ) ) {
        return $content;
    }
    foreach ( $attributes as $name => $value ) {
        // The explicitly authored native layout profile is the local owner.
        // Leave any existing native inline styles and other attributes intact.
        $html->set_attribute( $name, $value );
    }
    return $html->get_updated_html();
}
foreach ( array_keys( uibms_reference_block_context_classes() ) as $uibms_context_block_name ) {
    add_filter( 'render_block_' . $uibms_context_block_name, 'uibms_reference_render_block_context', 10, 2 );
}
unset( $uibms_context_block_name );

/** Use the native registered block metadata and the maintained review
 *  catalogue. A coverage-plan level is not a successful visual test.
 *  New/unavailable core blocks remain visible and explicitly unverified.
 */
function uibms_reference_block_catalogue() {
    $source = get_theme_file_path( 'block-catalogue.json' );
    $review = is_readable( $source ) ? json_decode( file_get_contents( $source ), true ) : array();
    $known = is_array( $review['blocks'] ?? null ) ? $review['blocks'] : array();
    $registry = WP_Block_Type_Registry::get_instance()->get_all_registered();
    $native = array_filter( $registry, static function ( $name ) {
        return str_starts_with( $name, 'core/' );
    }, ARRAY_FILTER_USE_KEY );
    $categories = array();
    foreach ( get_block_categories( new WP_Block_Editor_Context( array( 'name' => 'core/edit-site' ) ) ) as $category ) {
        $categories[ $category['slug'] ] = $category['title'];
    }
    $categories['other'] = __( 'Other native blocks', 'uibms-reference' );
    $groups = array();
    foreach ( array_unique( array_merge( array_keys( $known ), array_keys( $native ) ) ) as $name ) {
        $block = $native[ $name ] ?? null;
        $entry = $known[ $name ] ?? array();
        $category = $block->category ?? 'other';
        if ( ! isset( $categories[ $category ] ) ) {
            $category = 'other';
        }
        $groups[ $category ][ $name ] = array(
            'title' => $block->title ?? $name,
            'registered' => null !== $block,
            'level' => $entry['level'] ?? 'unreviewed',
            'mode' => $entry['mode'] ?? 'unreviewed',
            'detail' => $entry['detail'] ?? __( 'Not classified in the maintained baseline. Native behavior is retained; no UIBMS acceptance claim.', 'uibms-reference' ),
            'limits' => $entry['limits'] ?? '',
        );
    }
    foreach ( $groups as &$entries ) {
        uasort( $entries, static function ( $a, $b ) {
            return strnatcasecmp( $a['title'], $b['title'] );
        } );
    }
    unset( $entries );
    return array(
        'baseline' => $review['wordpress'] ?? '',
        'classified' => count( $known ),
        'registered' => count( $native ),
        'categories' => $categories,
        'groups' => $groups,
        'levels' => $review['levels'] ?? array(),
    );
}

function uibms_reference_block_styles_url( $name = '' ) {
    // WordPress 6.8+ Site Editor uses p for the native route. An encoded
    // block name in the section path must survive query decoding.
    $section = $name ? '/blocks/' . rawurlencode( $name ) : '/blocks';
    return admin_url( 'site-editor.php' ) . '?' . http_build_query(
        array( 'p' => '/styles', 'section' => $section, 'preview' => 'stylebook' ), '', '&', PHP_QUERY_RFC3986
    );
}

function uibms_reference_render_block_builder() {
    if ( ! current_user_can( 'edit_theme_options' ) ) {
        return;
    }
    $catalogue = uibms_reference_block_catalogue();
    $labels = array(
        'measured' => __( 'Measured in named suites', 'uibms-reference' ),
        'composition' => __( 'Composition evidence', 'uibms-reference' ),
        'metadata-only' => __( 'Metadata only', 'uibms-reference' ),
        'native-exclusion' => __( 'Native or external boundary', 'uibms-reference' ),
        'unreviewed' => __( 'Unreviewed', 'uibms-reference' ),
    );
    ?>
    <section id="uibms-builder-blocks" aria-labelledby="uibms-builder-blocks-title">
        <h2 id="uibms-builder-blocks-title"><?php esc_html_e( 'Global block configuration', 'uibms-reference' ); ?></h2>
        <p><?php esc_html_e( 'Native Styles owns each block type’s global appearance. Open its Style Book preview, change the available native controls and Save there. The individual block editor owns local overrides; removing an authored value restores inheritance and automatic geometry. Explicit zero remains a real value.', 'uibms-reference' ); ?></p>
        <p><?php esc_html_e( 'Use native typography, colors, dimensions, spacing and supported units. Mathematical values are limited to what the native property and WordPress validation support; the automatic geometry adapter does not reinterpret arbitrary CSS. A Group stays neutral until styled. Use the existing Section and Full-width Container variations for layouts.', 'uibms-reference' ); ?></p>
        <p><?php esc_html_e( 'Select a native Group (including Row, Stack and Grid), Cover, Columns or individual Column in the editor and open UIBMS appearance context in its block settings to choose independent built-in profiles. Inherit removes a local choice. Descendants inherit those profiles unless overridden; explicit native styles remain authoritative. Site-layout and named custom site presets stay in the global appearance workspace.', 'uibms-reference' ); ?></p>
        <p><?php esc_html_e( 'For a reusable custom block preset, configure the native block and use Create pattern with Synced turned off. The saved pattern can be inserted as independently editable blocks. Native pattern management remains the only preset store for these compositions.', 'uibms-reference' ); ?></p>
        <p><a class="button" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( uibms_reference_block_styles_url() ); ?>"><?php esc_html_e( 'Open native block styles and Style Book', 'uibms-reference' ); ?></a>
           <a class="button" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( add_query_arg( 'p', '/pattern', admin_url( 'site-editor.php' ) ) ); ?>"><?php esc_html_e( 'Manage native block presets', 'uibms-reference' ); ?></a>
        </p>
        <h3><?php esc_html_e( 'Native block catalogue', 'uibms-reference' ); ?></h3>
        <p class="description"><?php echo esc_html( sprintf(
            /* translators: 1: baseline version, 2: classified count, 3: installed core count. */
            __( 'WordPress %1$s baseline: %2$d classified metadata entries; %3$d native core blocks currently registered. These are review classifications, not a blanket compatibility or accessibility certification.', 'uibms-reference' ),
            $catalogue['baseline'], $catalogue['classified'], $catalogue['registered']
        ) ); ?></p>
        <p class="description"><?php esc_html_e( 'Native Styles decides which controls a block supports. Specialized, internal, external and unavailable blocks are shown without promising independent styling controls.', 'uibms-reference' ); ?></p>
        <div id="uibms-block-catalogue-search" hidden>
            <label for="uibms-block-search"><?php esc_html_e( 'Search native blocks', 'uibms-reference' ); ?></label>
            <input id="uibms-block-search" type="search" class="regular-text" autocomplete="off">
            <p role="status"><?php esc_html_e( 'Matching blocks:', 'uibms-reference' ); ?> <output id="uibms-block-search-count"><?php echo esc_html( (string) array_sum( array_map( 'count', $catalogue['groups'] ) ) ); ?></output></p>
        </div>
        <?php foreach ( $catalogue['categories'] as $category => $title ) : ?>
            <?php if ( ! empty( $catalogue['groups'][ $category ] ) ) : ?>
                <details class="uibms-block-catalogue-category">
                    <summary><?php echo esc_html( $title . ' (' . count( $catalogue['groups'][ $category ] ) . ')' ); ?></summary>
                    <ul class="uibms-builder-template-catalogue">
                        <?php foreach ( $catalogue['groups'][ $category ] as $name => $entry ) : ?>
                            <li data-uibms-block="<?php echo esc_attr( $name ); ?>" data-uibms-block-level="<?php echo esc_attr( $entry['level'] ); ?>" data-uibms-block-registered="<?php echo $entry['registered'] ? 'yes' : 'no'; ?>">
                                <strong><?php echo esc_html( $entry['title'] ); ?></strong>
                                <code><?php echo esc_html( $name ); ?></code>
                                <span class="description"><?php echo esc_html( $labels[ $entry['level'] ] ?? $labels['unreviewed'] ); ?> — <?php echo esc_html( $entry['detail'] ); ?>
                                    <?php echo esc_html( $entry['limits'] ); ?></span>
                                <?php if ( ! $entry['registered'] ) : ?>
                                    <span><?php esc_html_e( 'Not currently registered', 'uibms-reference' ); ?></span>
                                <?php elseif ( ! in_array( $entry['level'], array( 'native-exclusion', 'unreviewed' ), true ) ) : ?>
                                    <a class="button" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( uibms_reference_block_styles_url( $name ) ); ?>"><?php echo esc_html( sprintf( __( 'Inspect %s styles', 'uibms-reference' ), $entry['title'] ) ); ?></a>
                                <?php else : ?>
                                    <span><?php esc_html_e( 'Native or provider controls', 'uibms-reference' ); ?></span>
                                <?php endif; ?>
                            </li>
                        <?php endforeach; ?>
                    </ul>
                </details>
            <?php endif; ?>
        <?php endforeach; ?>
    </section>
    <?php
}
