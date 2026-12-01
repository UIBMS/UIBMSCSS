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

/**
 * The existing option is the sole supplementary profile record.
 * Missing axis = inherit; 'automatic' = current factory profile;
 * a supported profile ID = explicit selection (including the factory ID).
 * Keep flat enum keys so earlier experimental themes still render them.
 * Native Global Styles, content, templates and derived CSS do not live here.
 */
function uibms_reference_appearance_record( $raw, $schema ) {
    $raw = is_array( $raw ) ? $raw : array();
    $versioned = array_key_exists( '_version', $raw );
    if ( $versioned && 1 !== $raw['_version'] ) {
        return null;
    }
    $record = array( '_version' => 1 );
    foreach ( $schema as $key => $profile ) {
        $value = $raw[ $key ] ?? null;
        if ( is_string( $value ) && ( isset( $profile['options'][ $value ] ) || ( $versioned && 'automatic' === $value ) ) ) {
            $record[ $key ] = $value;
        }
    }
    return $record;
}

function uibms_reference_appearance_resolve( $raw, $schema ) {
    $record = uibms_reference_appearance_record( $raw, $schema ) ?? array();
    $values = array();
    foreach ( $schema as $key => $profile ) {
        $value = $record[ $key ] ?? null;
        $values[ $key ] = is_string( $value ) && isset( $profile['options'][ $value ] )
            ? $value : $profile['default'];
    }
    return $values;
}

function uibms_reference_appearance_mode( $record, $key ) {
    if ( ! is_array( $record ) || ! array_key_exists( $key, $record ) ) {
        return 'inherit';
    }
    return 'automatic' === $record[ $key ] ? 'automatic' : 'custom';
}

/** Stale-form guard, not authorization or a database transaction. */
function uibms_reference_appearance_revision( $raw ) {
    return hash( 'sha256', serialize( $raw ) );
}

/** Pure write boundary: null rejects the entire write.
 * Canonical writes are idempotent (Settings API can sanitize twice).
 */
function uibms_reference_appearance_update( $input, $stored, $schema ) {
    $record = uibms_reference_appearance_record( $stored, $schema );
    if ( null === $record || ! is_array( $input ) ) {
        return null;
    }
    if ( array_key_exists( '_form', $input ) ) {
        $allowed = array_merge( array_keys( $schema ), array( '_form', '_revision', 'mode', 'reset', 'reset_profile' ) );
        if ( '1' !== $input['_form'] || array_diff( array_keys( $input ), $allowed ) ||
            ! is_string( $input['_revision'] ?? null ) ||
            ! hash_equals( uibms_reference_appearance_revision( $stored ), $input['_revision'] ) ) {
            return null;
        }
        // Reset is a distinct command; ignore unrelated posted selections.
        if ( array_key_exists( 'reset', $input ) ) {
            return '1' === $input['reset'] && ! array_key_exists( 'reset_profile', $input )
                ? array( '_version' => 1 ) : null;
        }
        if ( array_key_exists( 'reset_profile', $input ) ) {
            $key = $input['reset_profile'];
            if ( ! is_string( $key ) || ! isset( $schema[ $key ] ) ) {
                return null;
            }
            unset( $record[ $key ] );
            return $record;
        }
        $modes = $input['mode'] ?? array();
        if ( ! is_array( $modes ) || array_diff( array_keys( $modes ), array_keys( $schema ) ) ) {
            return null;
        }
        $current = uibms_reference_appearance_resolve( $record, $schema );
        foreach ( $schema as $key => $profile ) {
            $mode = $modes[ $key ] ?? 'keep';
            if ( ! in_array( $mode, array( 'keep', 'inherit', 'automatic', 'custom' ), true ) ) {
                return null;
            }
            $has_value = array_key_exists( $key, $input );
            $value = $has_value ? $input[ $key ] : $current[ $key ];
            if ( ! is_string( $value ) || ! isset( $profile['options'][ $value ] ) ) {
                return null;
            }
            if ( 'inherit' === $mode ) {
                unset( $record[ $key ] );
            } elseif ( 'automatic' === $mode ) {
                $record[ $key ] = 'automatic';
            } elseif ( 'custom' === $mode || ( $has_value && $value !== $current[ $key ] ) ) {
                $record[ $key ] = $value;
            }
        }
        return uibms_reference_appearance_record( $record, $schema );
    }

    // Legacy flat enum writes and canonical v1 records use the same option.
    // Unknown keys cannot smuggle native colors, dimensions or CSS into it.
    $versioned = array_key_exists( '_version', $input );
    if ( ( $versioned && 1 !== $input['_version'] ) ||
        array_diff( array_keys( $input ), array_merge( array_keys( $schema ), array( '_version' ) ) ) ) {
        return null;
    }
    foreach ( $schema as $key => $profile ) {
        if ( ! array_key_exists( $key, $input ) ) {
            continue;
        }
        $value = $input[ $key ];
        if ( ! is_string( $value ) ||
            ( ! isset( $profile['options'][ $value ] ) && ! ( $versioned && 'automatic' === $value ) ) ) {
            return null;
        }
    }
    return uibms_reference_appearance_record( $input, $schema );
}

function uibms_reference_sanitize_appearance( $input ) {
    $stored = get_option( 'uibms_reference_appearance', array() );
    $result = uibms_reference_appearance_update( $input, $stored, uibms_reference_appearance_schema() );
    if ( null === $result ) {
        if ( function_exists( 'add_settings_error' ) ) {
            add_settings_error( 'uibms_reference_appearance', 'uibms_configuration_rejected',
                __( 'Appearance settings were not changed. Reload the page and check the values or configuration version.', 'uibms-reference' ) );
        }
        return $stored;
    }
    return $result;
}

function uibms_reference_appearance_values() {
    // Reading never migrates or writes; migrate only on explicit save.
    return uibms_reference_appearance_resolve( get_option( 'uibms_reference_appearance', array() ), uibms_reference_appearance_schema() );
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
    $stored = get_option( 'uibms_reference_appearance', array() );
    $schema = uibms_reference_appearance_schema();
    $record = uibms_reference_appearance_record( $stored, $schema );
    $values = uibms_reference_appearance_resolve( $stored, $schema );
    ?>
    <div class="wrap">
        <h1><?php esc_html_e( 'UIBMS Appearance', 'uibms-reference' ); ?></h1>
        <p><?php esc_html_e( 'These UIBMS profiles supply inherited defaults only. Use Appearance > Editor > Styles for native colors, fonts, typography, spacing, layout and individual block styles. Save profile changes here, then reload open editors. Explicit WordPress styles and local UIBMS attributes remain authoritative.', 'uibms-reference' ); ?></p>
        <?php settings_errors( 'uibms_reference_appearance' ); ?>
        <p><?php esc_html_e( 'Material: Default (native surfaces). The optional physical Material Engine is not loaded by this reference theme. Native typography, colors and geometry do not depend on it.', 'uibms-reference' ); ?></p>
        <p><a class="button button-primary" href="<?php echo esc_url( admin_url( 'site-editor.php' ) ); ?>"><?php esc_html_e( 'Open Site Editor', 'uibms-reference' ); ?></a></p>
        <?php if ( null === $record ) : ?>
            <p><?php esc_html_e( 'This configuration was saved by an unsupported theme version. It is preserved; install a compatible version to edit it.', 'uibms-reference' ); ?></p>
        <?php else : ?>
        <form method="post" action="options.php">
            <?php settings_fields( 'uibms_reference_appearance' ); ?>
            <input type="hidden" name="uibms_reference_appearance[_form]" value="1">
            <input type="hidden" name="uibms_reference_appearance[_revision]" value="<?php echo esc_attr( uibms_reference_appearance_revision( $stored ) ); ?>">
            <table class="form-table" role="presentation">
                <?php foreach ( $schema as $key => $profile ) : ?>
                    <tr>
                        <th scope="row"><label for="<?php echo esc_attr( 'uibms-appearance-' . $key ); ?>"><?php echo esc_html( $profile['label'] ); ?></label></th>
                        <td>
                            <select id="<?php echo esc_attr( 'uibms-appearance-' . $key ); ?>" name="<?php echo esc_attr( 'uibms_reference_appearance[' . $key . ']' ); ?>">
                                <?php foreach ( array_keys( $profile['options'] ) as $value ) : ?>
                                    <option value="<?php echo esc_attr( $value ); ?>" <?php selected( $values[ $key ], $value ); ?>><?php echo esc_html( ucfirst( $value ) ); ?></option>
                                <?php endforeach; ?>
                            </select>
                            <label for="<?php echo esc_attr( 'uibms-mode-' . $key ); ?>"><?php esc_html_e( 'Mode', 'uibms-reference' ); ?></label>
                            <select id="<?php echo esc_attr( 'uibms-mode-' . $key ); ?>" name="<?php echo esc_attr( 'uibms_reference_appearance[mode][' . $key . ']' ); ?>">
                                <option value="keep"><?php esc_html_e( 'Keep mode / use changed preset', 'uibms-reference' ); ?></option>
                                <option value="inherit"><?php esc_html_e( 'Inherit', 'uibms-reference' ); ?></option>
                                <option value="automatic"><?php esc_html_e( 'Automatic', 'uibms-reference' ); ?></option>
                                <option value="custom"><?php esc_html_e( 'Use selected preset', 'uibms-reference' ); ?></option>
                            </select>
                            <button type="submit" class="button" name="uibms_reference_appearance[reset_profile]" value="<?php echo esc_attr( $key ); ?>" aria-label="<?php echo esc_attr( sprintf( __( 'Reset %s profile', 'uibms-reference' ), $profile['label'] ) ); ?>"><?php esc_html_e( 'Reset profile', 'uibms-reference' ); ?></button>
                            <p class="description" id="<?php echo esc_attr( 'uibms-mode-current-' . $key ); ?>"><?php
                                $mode = uibms_reference_appearance_mode( $record, $key );
                                $labels = array(
                                    'inherit' => __( 'Inherit', 'uibms-reference' ),
                                    'automatic' => __( 'Automatic', 'uibms-reference' ),
                                    'custom' => __( 'Custom (preset)', 'uibms-reference' ),
                                );
                                printf( esc_html__( 'Current mode: %1$s. Factory preset: %2$s.', 'uibms-reference' ), esc_html( $labels[ $mode ] ), esc_html( ucfirst( $profile['default'] ) ) );
                            ?></p>
                        </td>
                    </tr>
                <?php endforeach; ?>
            </table>
            <?php submit_button(); ?>
            <button type="submit" class="button" name="uibms_reference_appearance[reset]" value="1"><?php esc_html_e( 'Restore defaults', 'uibms-reference' ); ?></button>
            <a class="button" href="<?php echo esc_url( home_url( '/' ) ); ?>"><?php esc_html_e( 'View website', 'uibms-reference' ); ?></a>
        </form>
        <p><?php esc_html_e( 'Inherit removes the profile selection; Automatic follows the current factory profile; Use selected preset pins a supported profile, even when it matches the factory default. Changing a preset with Keep mode selects that preset. Reset removes only the chosen profile. Native Global Styles remain independent.', 'uibms-reference' ); ?></p>
        <?php endif; ?>
        <p><?php esc_html_e( 'The typography and palette profiles supply inherited defaults; they do not replace WordPress font and color editing. Use Appearance > Editor > Styles > Typography for body, headings, captions and block-level font settings; use the native Font Library to manage fonts. Explicit Global Styles and block settings take priority. Reset an individual WordPress setting to return to the profile baseline. Use Styles > Colors > Edit palette to customize the native Light and Dark semantic color slots. The native palette editor saves the edited theme palette as a whole; reset its theme colors to restore the current UIBMS palette. Additional custom swatches and individual styles remain WordPress-owned. Choose readable foreground/background pairs and review the native contrast warnings. The optional Liquid Silicone engine and experimental documentation palettes are not included in this reference theme.', 'uibms-reference' ); ?></p>
    </div>
    <?php
}
