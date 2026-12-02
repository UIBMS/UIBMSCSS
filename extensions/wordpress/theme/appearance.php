<?php
/** Site-level UIBMS appearance settings. CSS is generated at build time. */
defined( 'ABSPATH' ) || exit;
require_once __DIR__ . '/presets.php';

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
    if ( $versioned && ! in_array( $raw['_version'], array( 1, 2 ), true ) ) {
        return null;
    }
    $library = array();
    if ( 2 === ( $raw['_version'] ?? null ) ) {
        $library = uibms_reference_preset_library( $raw['_presets'] ?? null, $schema );
        if ( null === $library || array_diff( array_keys( $raw ), array_merge( array_keys( $schema ), array( '_version', '_presets' ) ) ) ) {
            return null;
        }
    }
    $record = uibms_reference_preset_pack( array( '_version' => 1 ), $library );
    foreach ( $schema as $key => $profile ) {
        $value = $raw[ $key ] ?? null;
        if ( is_string( $value ) && ( uibms_reference_preset_exists( $record, $key, $value, $profile ) || ( $versioned && 'automatic' === $value ) ) ) {
            $record[ $key ] = $value;
        } elseif ( 2 === ( $raw['_version'] ?? null ) && array_key_exists( $key, $raw ) ) {
            return null;
        }
    }
    return $record;
}

function uibms_reference_appearance_resolve( $raw, $schema ) {
    return uibms_reference_appearance_values_from_record( uibms_reference_appearance_record( $raw, $schema ) ?? array(), $schema );
}

/** Internal projection of an already normalized record; never a write validator. */
function uibms_reference_appearance_values_from_record( $record, $schema ) {
    $values = array();
    foreach ( $schema as $key => $profile ) {
        $value = $record[ $key ] ?? null;
        $values[ $key ] = uibms_reference_preset_exists( $record, $key, $value, $profile )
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
        $allowed = array_merge( array_keys( $schema ), array( '_form', '_revision', 'mode', 'reset', 'reset_profile', '_preset_fields', '_preset_action' ) );
        if ( '1' !== $input['_form'] || array_diff( array_keys( $input ), $allowed ) ||
            ! is_string( $input['_revision'] ?? null ) ||
            ! hash_equals( uibms_reference_appearance_revision( $stored ), $input['_revision'] ) ) {
            return null;
        }
        // Library commands and resets publish only the named operation.
        if ( array_key_exists( '_preset_action', $input ) ) {
            if ( array_key_exists( 'reset', $input ) || array_key_exists( 'reset_profile', $input ) ) {
                return null;
            }
            $next = uibms_reference_preset_command( $input, $record, $schema );
            // Return the same canonical key order as the Settings API sanitizer.
            // Keep the strict save verification and revision digest byte-stable,
            // including when named presets coexist with selected profiles.
            return null === $next ? null : uibms_reference_appearance_record( $next, $schema );
        }
        // Reset is a distinct command; ignore unrelated posted selections.
        if ( array_key_exists( 'reset', $input ) ) {
            return '1' === $input['reset'] && ! array_key_exists( 'reset_profile', $input )
                ? uibms_reference_preset_pack( array( '_version' => 1 ), $record['_presets'] ?? array() ) : null;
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
        $current = uibms_reference_appearance_values_from_record( $record, $schema );
        foreach ( $schema as $key => $profile ) {
            $mode = $modes[ $key ] ?? 'keep';
            if ( ! in_array( $mode, array( 'keep', 'inherit', 'automatic', 'custom' ), true ) ) {
                return null;
            }
            $has_value = array_key_exists( $key, $input );
            $value = $has_value ? $input[ $key ] : $current[ $key ];
            if ( ! uibms_reference_preset_exists( $record, $key, $value, $profile ) ) {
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
    if ( 2 === ( $input['_version'] ?? null ) ) {
        return uibms_reference_appearance_record( $input, $schema );
    }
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

function uibms_reference_render_record() {
    // Reading never migrates or writes; migrate only on explicit save.
    $stored = get_option( 'uibms_reference_appearance', array() );
    // Only the rendering projection may be overridden by an authorized
    // preview request. The actual option and its write boundary stay live.
    $render_record = apply_filters( 'uibms_reference_render_appearance_record', $stored );
    // Reuse only an identical request-local input. Still read the native
    // option and run the preview filter on every call; never cache live state
    // across a write, changed filter result, or another request.
    static $last = array();
    if ( ! isset( $last['record'] ) || $last['input'] !== $render_record ) {
        $last = array( 'input' => $render_record, 'record' => uibms_reference_appearance_record( $render_record, uibms_reference_appearance_schema() ) ?? array() );
    }
    return $last['record'];
}

function uibms_reference_appearance_values() {
    return uibms_reference_appearance_values_from_record( uibms_reference_render_record(), uibms_reference_appearance_schema() );
}

/** Only trusted generated rules and validated allowlisted token values. */
function uibms_reference_appearance_css( $editor, $record = null ) {
    $schema = uibms_reference_appearance_schema();
    $css = '';
    // A transfer supplies its already validated saved record; ordinary
    // rendering keeps the existing authorized request-local preview.
    $record = null === $record ? uibms_reference_render_record() : ( uibms_reference_appearance_record( $record, $schema ) ?? array() );
    foreach ( uibms_reference_appearance_values_from_record( $record, $schema ) as $key => $value ) {
        $definition = $record['_presets'][ $key ][ $value ] ?? null;
        if ( $definition ) {
            // Append to the maintained factory profile, retaining ordinary
            // contextual overrides and later preference layers.
            $base = 'palette' === $key ? $definition['values']['base'] : $schema[ $key ]['default'];
            $css .= $schema[ $key ]['options'][ $base ][ $editor ? 'editor' : 'frontend' ];
            $css .= uibms_reference_preset_css( $key, $definition, $schema[ $key ], $editor,
                'palette' === $key ? uibms_reference_color_schema() : array() );
        } else {
            $css .= $schema[ $key ]['options'][ $value ][ $editor ? 'editor' : 'frontend' ];
        }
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

/**
 * WP-04: one native administration workspace and the real home template.
 * A preview is an authorized POST, using the existing pure write validator,
 * but only projecting its result into this request's theme rendering.
 * Neither get_option() nor native Global Styles/post records are replaced.
 */
function uibms_reference_builder_preview() {
    if ( is_admin() || ( ! isset( $_GET['uibms_builder_preview'] ) && ! isset( $_POST['uibms_builder_preview'] ) ) ) {
        return;
    }
    if ( ! defined( 'DONOTCACHEPAGE' ) ) {
        define( 'DONOTCACHEPAGE', true );
    }
    nocache_headers();
    $mode = $_POST['uibms_builder_preview'] ?? null;
    $nonce = $_POST['uibms_builder_preview_nonce'] ?? null;
    if ( 'POST' !== ( $_SERVER['REQUEST_METHOD'] ?? '' ) ||
        ! current_user_can( 'manage_options' ) ||
        ! is_string( $nonce ) || ! wp_verify_nonce( wp_unslash( $nonce ), 'uibms_reference_builder_preview' ) ||
        ! in_array( $mode, array( 'draft', 'published' ), true ) ) {
        wp_die( esc_html__( 'You are not allowed to preview these settings.' ), '', array( 'response' => 403 ) );
    }
    $stored = get_option( 'uibms_reference_appearance', array() );
    if ( 'draft' === $mode ) {
        $input = $_POST['uibms_reference_appearance'] ?? null;
        $input = is_array( $input ) ? wp_unslash( $input ) : null;
        $record = is_array( $input ) && ! isset( $input['_preset_action'] ) && '1' === ( $input['_form'] ?? null )
            ? uibms_reference_appearance_update( $input, $stored, uibms_reference_appearance_schema() ) : null;
        if ( null === $record ) {
            wp_die( esc_html__( 'The preview draft is invalid or out of date. Reload the Theme Builder before trying again.' ), '', array( 'response' => 409 ) );
        }
        // No update_option, user meta, transient, changeset or CSS string
        // from the request. Palette and geometry read the same resolved IDs.
        add_filter( 'uibms_reference_render_appearance_record', static function () use ( $record ) {
            return $record;
        } );
    }
    // Core's theme_json cache group is explicitly request-local (including
    // on supported persistent-cache implementations). Reset its in-request
    // merged settings and resolver before rendering the selected baseline.
    wp_clean_theme_json_cache();
    add_filter( 'show_admin_bar', '__return_false' );
    add_filter( 'wp_headers', static function ( $headers ) {
        $headers = array_merge( $headers, wp_get_nocache_headers(), array(
            'Cache-Control' => 'no-store, private, max-age=0, must-revalidate',
            'X-Frame-Options' => 'SAMEORIGIN',
            'X-Robots-Tag' => 'noindex, nofollow',
            'Referrer-Policy' => 'no-referrer',
        ) );
        unset( $headers['Last-Modified'] );
        return $headers;
    }, PHP_INT_MAX );
    add_action( 'wp_head', static function () use ( $mode ) {
        printf( '<meta name="uibms-builder-preview" content="%s">' . "\n", esc_attr( $mode ) );
    }, 0 );
}
add_action( 'after_setup_theme', 'uibms_reference_builder_preview', -100 );

/** Only same-origin admin/site previews can report their real frame state. */
function uibms_reference_builder_same_origin( $first, $second ) {
    $origin = static function ( $url ) {
        $parts = wp_parse_url( $url );
        if ( ! is_array( $parts ) || empty( $parts['host'] ) ||
            ! in_array( $parts['scheme'] ?? '', array( 'http', 'https' ), true ) ) {
            return null;
        }
        return array( $parts['scheme'], strtolower( $parts['host'] ),
            $parts['port'] ?? ( 'https' === $parts['scheme'] ? 443 : 80 ) );
    };
    $a = $origin( $first );
    return null !== $a && $a === $origin( $second );
}

function uibms_reference_add_appearance_page() {
    // Preserve the established URL, option, Settings API and capability.
    $hook = add_theme_page( __( 'UIBMS Theme Builder', 'uibms-reference' ), __( 'UIBMS Theme Builder', 'uibms-reference' ),
        'manage_options', 'uibms-reference-appearance', 'uibms_reference_render_builder' );
    if ( $hook ) {
        add_action( 'admin_enqueue_scripts', static function ( $current ) use ( $hook ) {
            if ( $current !== $hook ) {
                return;
            }
            $css = 'assets/css/uibms-builder.css';
            $js = 'assets/js/uibms-builder.js';
            wp_enqueue_style( 'uibms-reference-builder', get_theme_file_uri( $css ), array(), (string) filemtime( get_theme_file_path( $css ) ) );
            wp_enqueue_script( 'uibms-reference-builder', get_theme_file_uri( $js ), array(), (string) filemtime( get_theme_file_path( $js ) ), true );
            if ( ! uibms_reference_builder_basic() ) {
                $split = 'assets/css/split-workspace.css';
                wp_enqueue_style( 'uibms-reference-builder-split', get_theme_file_uri( $split ), array(), (string) filemtime( get_theme_file_path( $split ) ) );
                wp_enqueue_style( 'dashicons' );
            }
        } );
    }
}
add_action( 'admin_menu', 'uibms_reference_add_appearance_page' );

/** Shared native form row: one control implementation and one record owner. */
function uibms_reference_render_profile( $key, $profile, $record, $values, $basic = true ) {
    ?>
    <tr<?php if ( ! $basic ) : ?> class="uibms-builder-setting" data-axis="<?php echo esc_attr( $key ); ?>"<?php endif; ?>>
        <th scope="row"><label for="<?php echo esc_attr( 'uibms-appearance-' . $key ); ?>"><?php echo esc_html( $profile['label'] ); ?></label></th>
        <td>
            <select id="<?php echo esc_attr( 'uibms-appearance-' . $key ); ?>" name="<?php echo esc_attr( 'uibms_reference_appearance[' . $key . ']' ); ?>">
                <?php foreach ( array_keys( $profile['options'] ) as $value ) : ?>
                    <option value="<?php echo esc_attr( $value ); ?>" <?php selected( $values[ $key ], $value ); ?><?php if ( ! $basic ) : ?> data-preview="<?php echo esc_attr( wp_json_encode( uibms_reference_builder_sample( $key, $value, $profile, $record ) ) ); ?>"<?php endif; ?>><?php echo esc_html( ucfirst( $value ) ); ?></option>
                <?php endforeach; ?>
                <?php foreach ( $record['_presets'][ $key ] ?? array() as $id => $entry ) : ?>
                    <option value="<?php echo esc_attr( $id ); ?>" <?php selected( $values[ $key ], $id ); ?><?php if ( ! $basic ) : ?> data-preview="<?php echo esc_attr( wp_json_encode( uibms_reference_builder_sample( $key, $id, $profile, $record ) ) ); ?>"<?php endif; ?>><?php echo esc_html( $entry['name'] ); ?></option>
                <?php endforeach; ?>
            </select>
            <?php if ( ! $basic ) : ?><details class="uibms-builder-advanced"><summary><?php esc_html_e( 'Advanced settings', 'uibms-reference' ); ?></summary><?php endif; ?>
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
            <?php if ( $basic ) { uibms_reference_render_preset_library( $key, $profile, $record ); } else { echo '</details>'; } ?>
        </td>
    </tr>
    <?php
}

function uibms_reference_render_appearance() {
    if ( ! current_user_can( 'manage_options' ) ) {
        return;
    }
    $stored = get_option( 'uibms_reference_appearance', array() );
    $schema = uibms_reference_appearance_schema();
    $record = uibms_reference_appearance_record( $stored, $schema );
    $values = uibms_reference_appearance_values_from_record( $record ?? array(), $schema );
    $groups = array(
        'appearance' => array( 'label' => __( 'Appearance', 'uibms-reference' ), 'keys' => array( 'theme', 'palette', 'density', 'shape', 'border', 'shadow', 'effects' ) ),
        'typography' => array( 'label' => __( 'Typography', 'uibms-reference' ), 'keys' => array( 'typography' ) ),
        'layout' => array( 'label' => __( 'Layout', 'uibms-reference' ), 'keys' => array( 'site-layout' ) ),
    );
    // Keep unsaved profile form fields in this tab when editing native data.
    $native = array(
        __( 'Navigation', 'uibms-reference' ) => '/navigation',
        __( 'Blog archives', 'uibms-reference' ) => '/template',
        __( 'Single posts', 'uibms-reference' ) => '/template',
        __( 'Blocks', 'uibms-reference' ) => '/styles',
        __( 'Patterns', 'uibms-reference' ) => '/pattern',
    );
    $site_editor = admin_url( 'site-editor.php' );
    $can_native = current_user_can( 'edit_theme_options' );
    $catalogue = $can_native ? uibms_reference_builder_catalogue() : array();
    $can_preview = uibms_reference_builder_same_origin( home_url( '/' ), admin_url( 'themes.php' ) );
    $preview_url = add_query_arg( 'uibms_builder_preview', '1', home_url( '/' ) );
    ?>
    <div class="wrap" id="uibms-theme-builder">
        <h1><?php esc_html_e( 'UIBMS Theme Builder', 'uibms-reference' ); ?></h1>
        <p><?php esc_html_e( 'Configure the inherited theme baseline here. Native WordPress styles, templates, patterns and content retain their own editing and saving workflows.', 'uibms-reference' ); ?></p>
        <?php settings_errors( 'uibms_reference_appearance' ); ?>
        <div class="uibms-builder-workspace">
            <nav class="uibms-builder-navigation" aria-label="<?php esc_attr_e( 'Theme Builder sections', 'uibms-reference' ); ?>">
                <h2><?php esc_html_e( 'Configuration', 'uibms-reference' ); ?></h2>
                <ul>
                    <li><a href="#uibms-builder-overview"><?php esc_html_e( 'Overview', 'uibms-reference' ); ?></a></li>
                    <?php foreach ( $groups as $group => $definition ) : ?>
                        <li><a href="#uibms-builder-<?php echo esc_attr( $group ); ?>"><?php echo esc_html( $definition['label'] ); ?></a></li>
                    <?php endforeach; ?>
                </ul>
                <?php if ( $can_native ) : ?>
                    <p><a href="#uibms-builder-header"><?php esc_html_e( 'Header and navigation', 'uibms-reference' ); ?></a></p>
                    <p><a href="#uibms-builder-footer"><?php esc_html_e( 'Footer', 'uibms-reference' ); ?></a></p>
                    <p><a href="#uibms-builder-templates"><?php esc_html_e( 'Page templates', 'uibms-reference' ); ?></a></p>
                    <p><a href="#uibms-builder-post-cards"><?php esc_html_e( 'Post cards', 'uibms-reference' ); ?></a></p>
                    <p><a href="#uibms-builder-archives"><?php esc_html_e( 'Blog archives', 'uibms-reference' ); ?></a></p>
                    <p><a href="#uibms-builder-single-posts"><?php esc_html_e( 'Single posts', 'uibms-reference' ); ?></a></p>
                    <p><a href="#uibms-builder-blocks"><?php esc_html_e( 'Blocks', 'uibms-reference' ); ?></a></p>
                    <p><a href="#uibms-builder-section-library"><?php esc_html_e( 'Section patterns', 'uibms-reference' ); ?></a></p>
                    <p><a href="#uibms-builder-page-library"><?php esc_html_e( 'Page starters', 'uibms-reference' ); ?></a></p>
                    <h2><?php esc_html_e( 'Native Site Editor', 'uibms-reference' ); ?></h2>
                    <p class="description"><?php esc_html_e( 'Opens the corresponding native editor in a separate tab.', 'uibms-reference' ); ?></p>
                    <ul>
                        <?php foreach ( $native as $label => $route ) : ?>
                            <li><a target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( add_query_arg( 'p', $route, $site_editor ) ); ?>"><?php echo esc_html( $label ); ?></a></li>
                        <?php endforeach; ?>
                    </ul>
                <?php endif; ?>
                <h2><?php esc_html_e( 'Configuration management', 'uibms-reference' ); ?></h2>
                <p><a href="#uibms-builder-transfers"><?php esc_html_e( 'History, import and export', 'uibms-reference' ); ?></a></p>
                <a href="#uibms-builder-system"><?php esc_html_e( 'System', 'uibms-reference' ); ?></a>
            </nav>
            <div class="uibms-builder-controls">
                <section id="uibms-builder-overview" aria-labelledby="uibms-builder-overview-title">
                    <h2 id="uibms-builder-overview-title"><?php esc_html_e( 'Overview', 'uibms-reference' ); ?></h2>
                    <p><?php esc_html_e( 'Changes to the controls are an unpublished draft until you publish. Preview draft shows the actual homepage rendered with those profile choices and the existing saved native WordPress settings.', 'uibms-reference' ); ?></p>
                    <p><?php esc_html_e( 'Material: Default (native surfaces). No additional material engine is required.', 'uibms-reference' ); ?></p>
                    <?php if ( $can_native ) : ?>
                        <p><a class="button" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( $site_editor ); ?>"><?php esc_html_e( 'Open Site Editor', 'uibms-reference' ); ?></a></p>
                    <?php endif; ?>
                </section>
                <?php if ( null === $record ) : ?>
                    <p><?php esc_html_e( 'This configuration was saved by an unsupported theme version. It is preserved; install a compatible version to edit it.', 'uibms-reference' ); ?></p>
                <?php else : ?>
                    <form id="uibms-builder-form" method="post" action="options.php">
                        <?php settings_fields( 'uibms_reference_appearance' ); ?>
                        <input type="hidden" name="uibms_reference_appearance[_form]" value="1">
                        <input type="hidden" name="uibms_reference_appearance[_revision]" value="<?php echo esc_attr( uibms_reference_appearance_revision( $stored ) ); ?>">
                        <?php if ( $can_preview ) : ?>
                            <?php wp_nonce_field( 'uibms_reference_builder_preview', 'uibms_builder_preview_nonce', false ); ?>
                        <?php endif; ?>
                        <div class="uibms-builder-actions">
                            <?php if ( $can_preview ) : ?>
                                <button type="submit" class="button" id="uibms-builder-preview-draft" name="uibms_builder_preview" value="draft" formaction="<?php echo esc_url( $preview_url ); ?>" formtarget="uibms-builder-preview"><?php esc_html_e( 'Preview draft', 'uibms-reference' ); ?></button>
                            <?php endif; ?>
                            <?php submit_button( __( 'Publish settings', 'uibms-reference' ), 'primary', 'submit', false ); ?>
                            <button type="reset" class="button"><?php esc_html_e( 'Discard draft', 'uibms-reference' ); ?></button>
                        </div>
                        <p role="status" id="uibms-builder-draft-status" data-clean="<?php esc_attr_e( 'No unpublished profile changes.', 'uibms-reference' ); ?>" data-dirty="<?php esc_attr_e( 'Unpublished profile changes. Preview or publish when ready.', 'uibms-reference' ); ?>"><?php esc_html_e( 'No unpublished profile changes.', 'uibms-reference' ); ?></p>
                        <?php foreach ( $groups as $group => $definition ) : ?>
                            <section id="uibms-builder-<?php echo esc_attr( $group ); ?>" aria-labelledby="uibms-builder-<?php echo esc_attr( $group ); ?>-title">
                                <h2 id="uibms-builder-<?php echo esc_attr( $group ); ?>-title"><?php echo esc_html( $definition['label'] ); ?></h2>
                                <?php if ( $can_native && in_array( $group, array( 'appearance', 'typography', 'layout' ), true ) ) : ?>
                                    <p><a target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( add_query_arg( 'p', '/styles', $site_editor ) ); ?>"><?php esc_html_e( 'Edit native Global Styles', 'uibms-reference' ); ?></a></p>
                                <?php endif; ?>
                                <table class="form-table" role="presentation">
                                    <?php foreach ( $definition['keys'] as $key ) : ?>
                                        <?php if ( isset( $schema[ $key ] ) ) { uibms_reference_render_profile( $key, $schema[ $key ], $record, $values ); } ?>
                                    <?php endforeach; ?>
                                </table>
                            </section>
                        <?php endforeach; ?>
                        <p><?php esc_html_e( 'Inherit removes the profile selection; Automatic follows the factory profile; Use selected preset pins a supported profile. Changing a preset with Keep mode selects that preset. Reset profile and Restore defaults publish only the corresponding supplementary reset, not unrelated draft edits. Native Global Styles and saved preset definitions are not reset.', 'uibms-reference' ); ?></p>
                        <button type="submit" class="button" name="uibms_reference_appearance[reset]" value="1"><?php esc_html_e( 'Restore defaults', 'uibms-reference' ); ?></button>
                    </form>
                <?php endif; ?>
                <?php uibms_reference_render_header_builder( $catalogue ); ?>
                <?php uibms_reference_render_footer_builder( $catalogue ); ?>
                <?php uibms_reference_render_template_builder( $catalogue ); ?>
                <?php uibms_reference_render_post_card_builder( $catalogue ); ?>
                <?php uibms_reference_render_archive_builder( $catalogue ); ?>
                <?php uibms_reference_render_single_post_builder( $catalogue ); ?>
                <?php uibms_reference_render_block_builder(); ?>
                <?php uibms_reference_render_section_library( $catalogue ); ?>
                <?php uibms_reference_render_page_library( $catalogue ); ?>
                <?php uibms_reference_render_configuration_transfer(); ?>
                <section id="uibms-builder-system" aria-labelledby="uibms-builder-system-title">
                    <h2 id="uibms-builder-system-title"><?php esc_html_e( 'System', 'uibms-reference' ); ?></h2>
                    <p><?php esc_html_e( 'Configuration schemas: 1 (built-in profiles) and 2 (named presets). Native WordPress block theme. No mandatory plugin or external font request by default.', 'uibms-reference' ); ?></p>
                    <p><?php esc_html_e( 'Native Styles owns authored colors, typography, fonts, spacing and layout dimensions. Header and footer are native template parts; archives and posts are native templates. Each native editor has its own Save action. Reload this workspace after saving there.', 'uibms-reference' ); ?></p>
                    <p><?php esc_html_e( 'The native palette editor saves the edited theme palette as a whole; reset its theme colors to restore the current UIBMS palette. Additional custom swatches and individual styles remain WordPress-owned. Review the native contrast warnings.', 'uibms-reference' ); ?></p>
                </section>
            </div>
            <section class="uibms-builder-preview" aria-labelledby="uibms-builder-preview-title">
                <h2 id="uibms-builder-preview-title"><?php esc_html_e( 'Website preview', 'uibms-reference' ); ?></h2>
                <?php if ( $can_preview ) : ?>
                    <fieldset>
                        <legend><?php esc_html_e( 'Preview viewport', 'uibms-reference' ); ?></legend>
                        <label><input type="radio" name="uibms-builder-device" value="desktop" checked> <?php esc_html_e( 'Desktop (available width)', 'uibms-reference' ); ?></label>
                        <label><input type="radio" name="uibms-builder-device" value="tablet"> <?php esc_html_e( 'Tablet (768px)', 'uibms-reference' ); ?></label>
                        <label><input type="radio" name="uibms-builder-device" value="phone"> <?php esc_html_e( 'Phone (375px)', 'uibms-reference' ); ?></label>
                    </fieldset>
                    <?php if ( null !== $record ) : ?>
                        <p><button type="submit" form="uibms-builder-form" class="button" id="uibms-builder-preview-published" name="uibms_builder_preview" value="published" formaction="<?php echo esc_url( $preview_url ); ?>" formtarget="uibms-builder-preview"><?php esc_html_e( 'Preview published', 'uibms-reference' ); ?></button></p>
                    <?php endif; ?>
                    <p id="uibms-builder-preview-status" role="status"
                       data-draft="<?php esc_attr_e( 'Draft preview — not published.', 'uibms-reference' ); ?>"
                       data-stale="<?php esc_attr_e( 'Draft preview is out of date. Choose Preview draft again.', 'uibms-reference' ); ?>"
                       data-published="<?php esc_attr_e( 'Published homepage preview.', 'uibms-reference' ); ?>"
                       data-other="<?php esc_attr_e( 'Published page or preview unavailable. Choose a preview action to refresh.', 'uibms-reference' ); ?>"
                       data-loading="<?php esc_attr_e( 'Loading website preview…', 'uibms-reference' ); ?>"><?php esc_html_e( 'Published homepage preview.', 'uibms-reference' ); ?></p>
                    <div class="uibms-builder-viewport">
                        <iframe id="uibms-builder-preview-frame" name="uibms-builder-preview" title="<?php esc_attr_e( 'Visual website preview', 'uibms-reference' ); ?>" src="<?php echo esc_url( home_url( '/' ) ); ?>" loading="lazy" sandbox="allow-same-origin" referrerpolicy="no-referrer"></iframe>
                    </div>
                    <p class="description"><?php esc_html_e( 'Visual preview only: scripts and form submissions are disabled in this frame. Fixed viewport sizes may scroll horizontally inside the preview. Navigating links can leave the draft preview. Use the actual website or Site Editor for interactive testing.', 'uibms-reference' ); ?></p>
                <?php else : ?>
                    <p><?php esc_html_e( 'Embedded preview requires the website and administration to share an origin. Use the website and native Site Editor links instead.', 'uibms-reference' ); ?></p>
                <?php endif; ?>
                <p><a class="button" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( home_url( '/' ) ); ?>"><?php esc_html_e( 'View website', 'uibms-reference' ); ?></a></p>
            </section>
        </div>
    </div>
    <?php
}

require_once __DIR__ . '/builder.php';
