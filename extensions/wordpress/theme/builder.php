<?php
/** WP-A01: category workspace; existing native renderers and write boundaries. */
defined( 'ABSPATH' ) || exit;

function uibms_reference_builder_basic() {
    return '1' === ( $_GET['uibms-basic'] ?? null );
}

function uibms_reference_builder_categories() {
    $groups = array(
        __( 'Design', 'uibms-reference' ) => array(
            'appearance' => array( __( 'Appearance', 'uibms-reference' ), 'admin-appearance' ),
            'typography' => array( __( 'Typography', 'uibms-reference' ), 'editor-textcolor' ),
            'layout' => array( __( 'Layout', 'uibms-reference' ), 'layout' ),
        ),
    );
    if ( current_user_can( 'edit_theme_options' ) ) {
        $groups[ __( 'Structure', 'uibms-reference' ) ] = array(
            'header' => array( __( 'Header & navigation', 'uibms-reference' ), 'align-wide' ),
            'footer' => array( __( 'Footer', 'uibms-reference' ), 'align-full-width' ),
            'templates' => array( __( 'Page templates', 'uibms-reference' ), 'admin-page' ),
        );
        $groups[ __( 'Content', 'uibms-reference' ) ] = array(
            'post-cards' => array( __( 'Post cards', 'uibms-reference' ), 'screenoptions' ),
            'archives' => array( __( 'Blog archives', 'uibms-reference' ), 'admin-post' ),
            'single-posts' => array( __( 'Single posts', 'uibms-reference' ), 'media-document' ),
            'blocks' => array( __( 'Blocks', 'uibms-reference' ), 'block-default' ),
            'section-library' => array( __( 'Section patterns', 'uibms-reference' ), 'grid-view' ),
            'page-library' => array( __( 'Page starters', 'uibms-reference' ), 'welcome-widgets-menus' ),
        );
    }
    $groups[ __( 'System', 'uibms-reference' ) ] = array(
        'presets' => array( __( 'Custom presets', 'uibms-reference' ), 'star-filled' ),
        'transfers' => array( __( 'Import / Export', 'uibms-reference' ), 'migration' ),
        'history' => array( __( 'History', 'uibms-reference' ), 'backup' ),
        'system' => array( __( 'System information', 'uibms-reference' ), 'admin-settings' ),
    );
    return $groups;
}

function uibms_reference_builder_profile_groups() {
    return array(
        'appearance' => array( 'theme', 'palette', 'density', 'shape', 'border', 'shadow', 'effects' ),
        'typography' => array( 'typography' ),
        'layout' => array( 'site-layout' ),
    );
}

/** Only trusted generated inputs or already validated named definitions. */
function uibms_reference_builder_sample( $axis, $id, $profile, $record ) {
    $custom = $record['_presets'][ $axis ][ $id ] ?? null;
    if ( 'palette' === $axis ) {
        $schema = uibms_reference_color_schema();
        $palette = $custom ? uibms_reference_custom_palette( $custom, $schema ) : ( $schema['profiles'][ $id ] ?? array() );
        $colors = array();
        foreach ( $palette['presets'] ?? array() as $swatch ) {
            if ( in_array( $swatch['slug'], array( 'uibms-light-background', 'uibms-light-surface', 'uibms-light-text', 'uibms-light-accent', 'uibms-light-border-strong' ), true ) &&
                preg_match( '/^#[0-9a-f]{6}$/iD', $swatch['color'] ) ) {
                $colors[] = $swatch['color'];
            }
        }
        return array( 'colors' => $colors );
    }
    $sample = $profile['options'][ $id ]['preview'] ?? array();
    if ( $custom ) {
        foreach ( $profile['customFields'] ?? array() as $key => $field ) {
            if ( isset( $custom['values'][ $key ], $field['token'] ) ) {
                $sample[ $field['token'] ] = (string) $custom['values'][ $key ] . ( $field['suffix'] ?? '' );
            }
        }
    }
    return $sample;
}

/** One selected category per request; native catalogue is read only when needed. */
function uibms_reference_builder_panel( $panel, $stored ) {
    $groups = uibms_reference_builder_profile_groups();
    $schema = uibms_reference_appearance_schema();
    $record = uibms_reference_appearance_record( $stored, $schema );
    $native = admin_url( 'site-editor.php' );
    if ( isset( $groups[ $panel ] ) || 'presets' === $panel ) {
        if ( null === $record ) {
            echo '<p>' . esc_html__( 'This configuration is preserved by an unsupported theme version. Install a compatible version to edit it.', 'uibms-reference' ) . '</p>';
            return;
        }
        $labels = array(
            'appearance' => __( 'Appearance', 'uibms-reference' ),
            'typography' => __( 'Typography', 'uibms-reference' ),
            'layout' => __( 'Layout', 'uibms-reference' ),
            'presets' => __( 'Custom presets', 'uibms-reference' ),
        );
        ?>
        <section id="uibms-builder-<?php echo esc_attr( $panel ); ?>" aria-labelledby="uibms-builder-<?php echo esc_attr( $panel ); ?>-title">
            <h2 id="uibms-builder-<?php echo esc_attr( $panel ); ?>-title"><?php echo esc_html( $labels[ $panel ] ); ?></h2>
            <?php if ( 'presets' === $panel ) : ?>
                <p><?php esc_html_e( 'Create and manage reusable appearance definitions. These are saved separately from your unpublished profile selections.', 'uibms-reference' ); ?></p>
                <?php foreach ( $schema as $key => $profile ) { uibms_reference_render_preset_library( $key, $profile, $record ); } ?>
            <?php else : ?>
                <?php
                $descriptions = array(
                    'appearance' => __( 'Set your website’s color scheme, palette, spacing, shape, borders and motion.', 'uibms-reference' ),
                    'typography' => __( 'Choose the inherited type profile. Customize individual fonts and heading styles in native Global Styles.', 'uibms-reference' ),
                    'layout' => __( 'Choose the website container. Customize content and wide dimensions in native Global Styles.', 'uibms-reference' ),
                );
                ?>
                <p class="description"><?php echo esc_html( $descriptions[ $panel ] ); ?></p>
                <?php if ( current_user_can( 'edit_theme_options' ) ) : ?>
                    <p><a class="button" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( add_query_arg( 'p', '/styles', $native ) ); ?>"><?php esc_html_e( 'Edit native Global Styles', 'uibms-reference' ); ?></a></p>
                <?php endif; ?>
                <table class="form-table" role="presentation">
                    <?php $values = uibms_reference_appearance_values_from_record( $record, $schema ); ?>
                    <?php foreach ( $groups[ $panel ] as $key ) { if ( isset( $schema[ $key ] ) ) { uibms_reference_render_profile( $key, $schema[ $key ], $record, $values, false ); } } ?>
                </table>
                <?php if ( 'appearance' === $panel ) : ?>
                    <p class="description"><?php esc_html_e( 'Material: Default (native surfaces).', 'uibms-reference' ); ?></p>
                <?php endif; ?>
            <?php endif; ?>
        </section>
        <?php
        return;
    }
    if ( in_array( $panel, array( 'transfers', 'history' ), true ) ) {
        uibms_reference_render_configuration_transfer( $panel );
        return;
    }
    if ( 'system' === $panel ) {
        ?>
        <section id="uibms-builder-system" aria-labelledby="uibms-builder-system-title">
            <h2 id="uibms-builder-system-title"><?php esc_html_e( 'System information', 'uibms-reference' ); ?></h2>
            <p><?php esc_html_e( 'Native WordPress block theme. Configuration schemas 1 and 2. Native Global Styles, templates, patterns, navigation and content retain their own editing and saving workflows. Reload this workspace after saving changes in the Site Editor.', 'uibms-reference' ); ?></p>
            <p><?php esc_html_e( 'No mandatory plugin, external font request or additional material engine by default. Configuration transfer is not a full website backup.', 'uibms-reference' ); ?></p>
            <p><a class="button" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( $native ); ?>"><?php esc_html_e( 'Open native Site Editor', 'uibms-reference' ); ?></a></p>
        </section>
        <?php
        return;
    }
    if ( ! current_user_can( 'edit_theme_options' ) ) {
        return;
    }
    if ( 'blocks' === $panel ) {
        uibms_reference_render_block_builder();
        return;
    }
    $catalogue = uibms_reference_builder_catalogue();
    switch ( $panel ) {
        case 'header': uibms_reference_render_header_builder( $catalogue ); break;
        case 'footer': uibms_reference_render_footer_builder( $catalogue ); break;
        case 'templates': uibms_reference_render_template_builder( $catalogue ); break;
        case 'post-cards': uibms_reference_render_post_card_builder( $catalogue ); break;
        case 'archives': uibms_reference_render_archive_builder( $catalogue ); break;
        case 'single-posts': uibms_reference_render_single_post_builder( $catalogue ); break;
        case 'section-library': uibms_reference_render_section_library( $catalogue ); break;
        case 'page-library': uibms_reference_render_page_library( $catalogue ); break;
    }
}

function uibms_reference_builder_ajax_authorize() {
    if ( 'POST' !== ( $_SERVER['REQUEST_METHOD'] ?? '' ) || ! current_user_can( 'manage_options' ) ||
        ! check_ajax_referer( 'uibms_reference_builder', 'uibms_builder_nonce', false ) ) {
        wp_send_json_error( array( 'message' => __( 'This request is not authorized. Reload the Theme Builder.', 'uibms-reference' ) ), 403 );
    }
    nocache_headers();
}

function uibms_reference_builder_ajax_panel() {
    uibms_reference_builder_ajax_authorize();
    $panel = is_string( $_POST['panel'] ?? null ) ? wp_unslash( $_POST['panel'] ) : '';
    $allowed = array_merge( ...array_values( uibms_reference_builder_categories() ) );
    if ( ! isset( $allowed[ $panel ] ) ) {
        wp_send_json_error( array( 'message' => __( 'Unknown settings category.', 'uibms-reference' ) ), 400 );
    }
    $stored = get_option( 'uibms_reference_appearance', array() );
    $revision = is_string( $_POST['revision'] ?? null ) ? wp_unslash( $_POST['revision'] ) : '';
    if ( ! hash_equals( uibms_reference_appearance_revision( $stored ), $revision ) ) {
        wp_send_json_error( array( 'message' => __( 'The published configuration changed. Reload before continuing.', 'uibms-reference' ) ), 409 );
    }
    ob_start();
    uibms_reference_builder_panel( $panel, $stored );
    wp_send_json_success( array( 'panel' => $panel, 'html' => ob_get_clean() ) );
}
add_action( 'wp_ajax_uibms_reference_builder_panel', 'uibms_reference_builder_ajax_panel' );

function uibms_reference_builder_ajax_save() {
    uibms_reference_builder_ajax_authorize();
    $stored = get_option( 'uibms_reference_appearance', array() );
    $input = is_array( $_POST['uibms_reference_appearance'] ?? null ) ? wp_unslash( $_POST['uibms_reference_appearance'] ) : null;
    $result = is_array( $input ) && '1' === ( $input['_form'] ?? null )
        ? uibms_reference_appearance_update( $input, $stored, uibms_reference_appearance_schema() ) : null;
    if ( null === $result ) {
        wp_send_json_error( array( 'message' => __( 'Settings were not changed. Check the values or reload if the configuration changed.', 'uibms-reference' ) ), 409 );
    }
    update_option( 'uibms_reference_appearance', $result );
    if ( get_option( 'uibms_reference_appearance', array() ) !== $result ) {
        wp_send_json_error( array( 'message' => __( 'The saved configuration could not be verified. Reload before retrying.', 'uibms-reference' ) ), 500 );
    }
    wp_send_json_success( array( 'revision' => uibms_reference_appearance_revision( $result ) ) );
}
add_action( 'wp_ajax_uibms_reference_builder_save', 'uibms_reference_builder_ajax_save' );

function uibms_reference_render_builder() {
    if ( ! current_user_can( 'manage_options' ) ) {
        return;
    }
    // Preserve the established native Settings API fallback for no-script
    // administration and for already bookmarked transfer review POSTs.
    if ( uibms_reference_builder_basic() || isset( $_POST['uibms_transfer_review'] ) ) {
        uibms_reference_render_appearance();
        return;
    }
    $stored = get_option( 'uibms_reference_appearance', array() );
    $record = uibms_reference_appearance_record( $stored, uibms_reference_appearance_schema() );
    $groups = uibms_reference_builder_categories();
    $allowed = array_merge( ...array_values( $groups ) );
    $panel = is_string( $_GET['uibms-panel'] ?? null ) ? wp_unslash( $_GET['uibms-panel'] ) : 'appearance';
    $panel = isset( $allowed[ $panel ] ) ? $panel : 'appearance';
    $url = admin_url( 'themes.php?page=uibms-reference-appearance' );
    $module = 'assets/js/split-workspace.mjs';
    $preview = uibms_reference_builder_same_origin( home_url( '/' ), admin_url( 'themes.php' ) );
    $preview_url = add_query_arg( 'uibms_builder_preview', '1', home_url( '/' ) );
    ?>
    <div class="wrap uibms-builder-app" id="uibms-theme-builder"
        data-panel="<?php echo esc_attr( $panel ); ?>"
        data-ajax="<?php echo esc_url( admin_url( 'admin-ajax.php' ) ); ?>"
        data-nonce="<?php echo esc_attr( wp_create_nonce( 'uibms_reference_builder' ) ); ?>"
        data-split-module="<?php echo esc_url( add_query_arg( 'ver', (string) filemtime( get_theme_file_path( $module ) ), get_theme_file_uri( $module ) ) ); ?>"
        data-load-error="<?php esc_attr_e( 'Unable to load this category. Try again or reload the workspace.', 'uibms-reference' ); ?>"
        data-save-error="<?php esc_attr_e( 'Unable to verify saving. Reload before retrying.', 'uibms-reference' ); ?>"
        data-saving="<?php esc_attr_e( 'Saving settings…', 'uibms-reference' ); ?>"
        data-saved="<?php esc_attr_e( 'All changes saved.', 'uibms-reference' ); ?>"
        data-dirty-confirm="<?php esc_attr_e( 'This separate operation will discard unpublished profile selections. Continue?', 'uibms-reference' ); ?>"
        data-leave="<?php esc_attr_e( 'Unpublished changes will be lost if you leave this workspace.', 'uibms-reference' ); ?>"
        data-loading="<?php esc_attr_e( 'Loading category…', 'uibms-reference' ); ?>"
        data-retry="<?php esc_attr_e( 'Retry', 'uibms-reference' ); ?>">
        <header class="uibms-builder-toolbar">
            <h1><?php esc_html_e( 'UIBMS Theme Builder', 'uibms-reference' ); ?></h1>
            <p role="status" id="uibms-builder-draft-status" data-clean="<?php esc_attr_e( 'All changes saved.', 'uibms-reference' ); ?>" data-dirty="<?php esc_attr_e( 'Unpublished changes', 'uibms-reference' ); ?>"><?php esc_html_e( 'All changes saved.', 'uibms-reference' ); ?></p>
            <div class="uibms-builder-actions" id="uibms-builder-toolbar-actions">
                <?php if ( null !== $record ) : ?>
                    <button class="button" type="reset" form="uibms-builder-form"><?php esc_html_e( 'Discard draft', 'uibms-reference' ); ?></button>
                    <?php if ( $preview ) : ?>
                        <button class="button" type="submit" form="uibms-builder-form" id="uibms-builder-preview-draft" name="uibms_builder_preview" value="draft" formaction="<?php echo esc_url( $preview_url ); ?>" formtarget="uibms-builder-preview"><?php esc_html_e( 'Preview', 'uibms-reference' ); ?></button>
                    <?php endif; ?>
                    <button class="button button-primary" type="submit" form="uibms-builder-form" id="submit"><?php esc_html_e( 'Publish', 'uibms-reference' ); ?></button>
                <?php endif; ?>
            </div>
        </header>
        <p role="alert" id="uibms-builder-error" hidden></p>
        <noscript><p><?php esc_html_e( 'JavaScript is required for the dynamic workspace. The native form remains available.', 'uibms-reference' ); ?> <a href="<?php echo esc_url( add_query_arg( 'uibms-basic', '1', $url ) ); ?>"><?php esc_html_e( 'Open basic settings', 'uibms-reference' ); ?></a></p></noscript>
        <div class="uibms-builder-app-layout">
            <nav class="uibms-builder-navigation" aria-label="<?php esc_attr_e( 'Theme Builder sections', 'uibms-reference' ); ?>">
                <button type="button" class="button uibms-builder-nav-toggle" aria-expanded="true" aria-controls="uibms-builder-category-list"><?php esc_html_e( 'Settings categories', 'uibms-reference' ); ?></button>
                <div id="uibms-builder-category-list">
                    <?php foreach ( $groups as $label => $items ) : ?>
                        <h2><?php echo esc_html( $label ); ?></h2>
                        <ul>
                            <?php foreach ( $items as $key => $item ) : ?>
                                <li><a href="<?php echo esc_url( add_query_arg( 'uibms-panel', $key, $url ) ); ?>" data-panel="<?php echo esc_attr( $key ); ?>"<?php if ( $key === $panel ) : ?> aria-current="page"<?php endif; ?>><span class="dashicons dashicons-<?php echo esc_attr( $item[1] ); ?>" aria-hidden="true"></span><span><?php echo esc_html( $item[0] ); ?></span></a></li>
                            <?php endforeach; ?>
                        </ul>
                    <?php endforeach; ?>
                    <a class="uibms-builder-native-link" href="<?php echo esc_url( admin_url( 'site-editor.php' ) ); ?>" target="_blank" rel="noopener noreferrer"><?php esc_html_e( 'Native Site Editor ↗', 'uibms-reference' ); ?></a>
                </div>
            </nav>
            <div class="split-workspace uibms-builder-split">
                <div id="uibms-builder-settings-pane" class="uibms-builder-controls">
                    <p role="status" id="uibms-builder-panel-status"><?php esc_html_e( 'Loading category…', 'uibms-reference' ); ?></p>
                    <form id="uibms-builder-form" method="post" action="options.php">
                        <?php settings_fields( 'uibms_reference_appearance' ); ?>
                        <input type="hidden" name="uibms_reference_appearance[_form]" value="1">
                        <input type="hidden" name="uibms_reference_appearance[_revision]" value="<?php echo esc_attr( uibms_reference_appearance_revision( $stored ) ); ?>">
                        <?php if ( $preview ) { wp_nonce_field( 'uibms_reference_builder_preview', 'uibms_builder_preview_nonce', false ); } ?>
                        <div id="uibms-builder-draft-panels"></div>
                    </form>
                    <div id="uibms-builder-native-panel"></div>
                    <?php if ( null !== $record ) : ?>
                        <p id="uibms-builder-reset-area" hidden><button class="button" type="submit" form="uibms-builder-form" name="uibms_reference_appearance[reset]" value="1"><?php esc_html_e( 'Restore defaults', 'uibms-reference' ); ?></button></p>
                    <?php endif; ?>
                </div>
                <div role="separator" aria-controls="uibms-builder-settings-pane" aria-label="<?php esc_attr_e( 'Resize settings and website preview', 'uibms-reference' ); ?>"></div>
                <section class="uibms-builder-preview" aria-labelledby="uibms-builder-preview-title">
                    <div class="uibms-builder-preview-header">
                        <h2 id="uibms-builder-preview-title"><?php esc_html_e( 'Website preview', 'uibms-reference' ); ?></h2>
                        <?php if ( $preview ) : ?>
                            <fieldset>
                                <legend class="screen-reader-text"><?php esc_html_e( 'Preview viewport', 'uibms-reference' ); ?></legend>
                                <?php foreach ( array( 'desktop' => array( 'desktop', __( 'Desktop', 'uibms-reference' ) ), 'tablet' => array( 'tablet', __( 'Tablet (768px)', 'uibms-reference' ) ), 'phone' => array( 'smartphone', __( 'Phone (375px)', 'uibms-reference' ) ) ) as $device => $item ) : ?>
                                    <label><input type="radio" name="uibms-builder-device" value="<?php echo esc_attr( $device ); ?>" <?php checked( 'desktop', $device ); ?>><span class="dashicons dashicons-<?php echo esc_attr( $item[0] ); ?>" aria-hidden="true"></span><span class="screen-reader-text"><?php echo esc_html( $item[1] ); ?></span></label>
                                <?php endforeach; ?>
                            </fieldset>
                        <?php endif; ?>
                    </div>
                    <?php if ( $preview ) : ?>
                        <p id="uibms-builder-preview-status" role="status"
                            data-draft="<?php esc_attr_e( 'Draft preview — not published.', 'uibms-reference' ); ?>"
                            data-stale="<?php esc_attr_e( 'Updating draft preview…', 'uibms-reference' ); ?>"
                            data-published="<?php esc_attr_e( 'Published homepage preview.', 'uibms-reference' ); ?>"
                            data-other="<?php esc_attr_e( 'Preview unavailable or published page. Select Preview to refresh.', 'uibms-reference' ); ?>"
                            data-loading="<?php esc_attr_e( 'Loading website preview…', 'uibms-reference' ); ?>"><?php esc_html_e( 'Published homepage preview.', 'uibms-reference' ); ?></p>
                        <div class="uibms-builder-viewport"><iframe id="uibms-builder-preview-frame" name="uibms-builder-preview" title="<?php esc_attr_e( 'Visual website preview', 'uibms-reference' ); ?>" src="<?php echo esc_url( home_url( '/' ) ); ?>" sandbox="allow-same-origin" referrerpolicy="no-referrer"></iframe></div>
                        <?php if ( null !== $record ) : ?><p><button class="button" id="uibms-builder-preview-published" type="submit" form="uibms-builder-form" name="uibms_builder_preview" value="published" formaction="<?php echo esc_url( $preview_url ); ?>" formtarget="uibms-builder-preview"><?php esc_html_e( 'Preview published', 'uibms-reference' ); ?></button></p><?php endif; ?>
                        <p class="description"><?php esc_html_e( 'Visual preview of your actual homepage. Scripts and form submissions are disabled. The fixed device viewports can scroll inside the preview.', 'uibms-reference' ); ?></p>
                    <?php else : ?>
                        <p><?php esc_html_e( 'Embedded preview requires the website and administration to share an origin.', 'uibms-reference' ); ?></p>
                    <?php endif; ?>
                    <p><a class="button" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( home_url( '/' ) ); ?>"><?php esc_html_e( 'View website', 'uibms-reference' ); ?></a></p>
                </section>
            </div>
        </div>
    </div>
    <?php
}
