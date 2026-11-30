<?php
/** Site-level UIBMS appearance settings. CSS is generated at build time. */
defined( 'ABSPATH' ) || exit;

function uibms_reference_appearance_schema() {
    static $schema = null;
    if ( null === $schema ) {
        $path = get_template_directory() . '/appearance.json';
        $schema = is_readable( $path ) ? json_decode( file_get_contents( $path ), true ) : array();
        if ( ! is_array( $schema ) ) {
            $schema = array();
        }
    }
    return $schema;
}

function uibms_reference_sanitize_appearance( $input ) {
    $input = is_array( $input ) ? $input : array();
    $reset = isset( $input['reset'] );
    $reset_profile = is_string( $input['reset_profile'] ?? null ) ? $input['reset_profile'] : '';
    $result = array();
    foreach ( uibms_reference_appearance_schema() as $key => $profile ) {
        $value = $input[ $key ] ?? null;
        $result[ $key ] = ! $reset && $key !== $reset_profile && is_string( $value ) && isset( $profile['options'][ $value ] )
            ? $value : $profile['default'];
    }
    return $result;
}

function uibms_reference_appearance_values() {
    return uibms_reference_sanitize_appearance( get_option( 'uibms_reference_appearance', array() ) );
}

/** Only trusted generated CSS strings are emitted; option values are enum keys. */
function uibms_reference_appearance_css( $editor ) {
    $schema = uibms_reference_appearance_schema();
    $css = '';
    foreach ( uibms_reference_appearance_values() as $key => $value ) {
        $css .= $schema[ $key ]['options'][ $value ][ $editor ? 'editor' : 'frontend' ];
    }
    return $css;
}

function uibms_reference_register_appearance() {
    register_setting( 'uibms_reference_appearance', 'uibms_reference_appearance', array(
        'type' => 'array',
        'sanitize_callback' => 'uibms_reference_sanitize_appearance',
        'default' => array(),
    ) );
}
add_action( 'admin_init', 'uibms_reference_register_appearance' );

// Theme-origin palette swatches depend on these profile choices. Use the
// native cache invalidation API; no second Global Styles record is written.
function uibms_reference_appearance_changed() {
    if ( function_exists( 'wp_clean_theme_json_cache' ) ) {
        wp_clean_theme_json_cache();
    }
}
add_action( 'add_option_uibms_reference_appearance', 'uibms_reference_appearance_changed', 10, 0 );
add_action( 'update_option_uibms_reference_appearance', 'uibms_reference_appearance_changed', 10, 0 );
add_action( 'delete_option_uibms_reference_appearance', 'uibms_reference_appearance_changed', 10, 0 );

function uibms_reference_add_appearance_page() {
    add_theme_page( __( 'UIBMS Appearance', 'uibms-reference' ), __( 'UIBMS Appearance', 'uibms-reference' ),
        'manage_options', 'uibms-reference-appearance', 'uibms_reference_render_appearance' );
}
add_action( 'admin_menu', 'uibms_reference_add_appearance_page' );

function uibms_reference_render_appearance() {
    if ( ! current_user_can( 'manage_options' ) ) {
        return;
    }
    $values = uibms_reference_appearance_values();
    ?>
    <div class="wrap">
        <h1><?php esc_html_e( 'UIBMS Appearance', 'uibms-reference' ); ?></h1>
        <p><?php esc_html_e( 'These UIBMS profiles supply inherited defaults only. Use Appearance > Editor > Styles for native colors, fonts, typography, spacing, layout and individual block styles. Save profile changes here, then reload open editors. Explicit WordPress styles and local UIBMS attributes remain authoritative.', 'uibms-reference' ); ?></p>
        <p><a class="button button-primary" href="<?php echo esc_url( admin_url( 'site-editor.php' ) ); ?>"><?php esc_html_e( 'Open Site Editor', 'uibms-reference' ); ?></a></p>
        <form method="post" action="options.php">
            <?php settings_fields( 'uibms_reference_appearance' ); ?>
            <table class="form-table" role="presentation">
                <?php foreach ( uibms_reference_appearance_schema() as $key => $profile ) : ?>
                    <tr>
                        <th scope="row"><label for="<?php echo esc_attr( 'uibms-appearance-' . $key ); ?>"><?php echo esc_html( $profile['label'] ); ?></label></th>
                        <td>
                            <select id="<?php echo esc_attr( 'uibms-appearance-' . $key ); ?>" name="<?php echo esc_attr( 'uibms_reference_appearance[' . $key . ']' ); ?>">
                                <?php foreach ( array_keys( $profile['options'] ) as $value ) : ?>
                                    <option value="<?php echo esc_attr( $value ); ?>" <?php selected( $values[ $key ], $value ); ?>><?php echo esc_html( ucfirst( $value ) ); ?></option>
                                <?php endforeach; ?>
                            </select>
                            <button type="submit" class="button" name="uibms_reference_appearance[reset_profile]" value="<?php echo esc_attr( $key ); ?>" aria-label="<?php echo esc_attr( sprintf( __( 'Reset %s profile', 'uibms-reference' ), $profile['label'] ) ); ?>"><?php esc_html_e( 'Reset profile', 'uibms-reference' ); ?></button>
                            <p class="description"><?php echo esc_html( sprintf( __( 'Default: %s. This is a baseline preference, not a native block style override.', 'uibms-reference' ), ucfirst( $profile['default'] ) ) ); ?></p>
                        </td>
                    </tr>
                <?php endforeach; ?>
            </table>
            <?php submit_button(); ?>
            <button type="submit" class="button" name="uibms_reference_appearance[reset]" value="1"><?php esc_html_e( 'Restore defaults', 'uibms-reference' ); ?></button>
            <a class="button" href="<?php echo esc_url( home_url( '/' ) ); ?>"><?php esc_html_e( 'View website', 'uibms-reference' ); ?></a>
        </form>
        <p><?php esc_html_e( 'The typography and palette profiles supply inherited defaults; they do not replace WordPress font and color editing. Use Appearance > Editor > Styles > Typography for body, headings, captions and block-level font settings; use the native Font Library to manage fonts. Explicit Global Styles and block settings take priority. Reset an individual WordPress setting to return to the profile baseline. Use Styles > Colors > Edit palette to customize the native Light and Dark semantic color slots. The native palette editor saves the edited theme palette as a whole; reset its theme colors to restore the current UIBMS palette. Additional custom swatches and individual styles remain WordPress-owned. Choose readable foreground/background pairs and review the native contrast warnings. The optional Liquid Silicone engine and experimental documentation palettes are not included in this reference theme.', 'uibms-reference' ); ?></p>
    </div>
    <?php
}
