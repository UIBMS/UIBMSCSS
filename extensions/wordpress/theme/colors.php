<?php
/** Native WordPress color settings are authoritative; no duplicate store. */
defined( 'ABSPATH' ) || exit;

function uibms_reference_color_schema() {
    static $schema;
    if ( null === $schema ) {
        $path = get_template_directory() . '/colors.json';
        $schema = is_readable( $path ) ? json_decode( file_get_contents( $path ), true ) : array();
        if ( ! is_array( $schema ) ) {
            $schema = array();
        }
    }
    return $schema;
}

function uibms_reference_color_profile() {
    $schema = uibms_reference_color_schema();
    $record = uibms_reference_render_record();
    $palette = uibms_reference_appearance_values_from_record( $record, uibms_reference_appearance_schema() )['palette'] ?? 'default';
    $custom = $record['_presets']['palette'][ $palette ] ?? null;
    if ( $custom ) {
        return uibms_reference_custom_palette( $custom, $schema );
    }
    return $schema['profiles'][ $palette ] ?? $schema['profiles']['default'] ?? array();
}

/** The stock palette editor needs literal swatches, not unresolved CSS vars. */
function uibms_reference_color_theme_data( $data ) {
    $profile = uibms_reference_color_profile();
    if ( ! empty( $profile['presets'] ) && get_stylesheet() === get_template() ) {
        $data->update_with( array( 'version' => 3, 'settings' => array(
            'color' => array( 'palette' => $profile['presets'] ),
        ) ) );
    }
    return $data;
}
add_filter( 'wp_theme_json_data_theme', 'uibms_reference_color_theme_data' );

/** Strict concrete input grammar, not a general CSS parser. Unsupported
 *  author values remain in WordPress's native styles without projection. */
function uibms_reference_color_literal( $value, $opaque = false ) {
    if ( ! is_string( $value ) ) {
        return null;
    }
    $value = strtolower( trim( $value ) );
    if ( preg_match( '/^#(?:[0-9a-f]{3}|[0-9a-f]{6})$/D', $value ) ) {
        return $value;
    }
    if ( preg_match( '/^#(?:[0-9a-f]{4}|[0-9a-f]{8})$/D', $value ) ) {
        return ! $opaque || ( 5 === strlen( $value ) ? 'f' === substr( $value, -1 ) : 'ff' === substr( $value, -2 ) ) ? $value : null;
    }
    if ( ! $opaque && 'transparent' === $value ) {
        return $value;
    }
    if ( preg_match( '/^(rgb|rgba|hsl|hsla|oklch|oklab|lch|lab)\(([-+0-9.e%,\/ ]+)\)$/D', $value, $m ) ) {
        if ( $opaque && ( in_array( $m[1], array( 'rgba', 'hsla' ), true ) || false !== strpos( $m[2], '/' ) || substr_count( $m[2], ',' ) > 2 ) ) {
            return null;
        }
        return $value;
    }
    return null;
}

function uibms_reference_color_value( $value, $presets, $opaque = false ) {
    if ( is_string( $value ) && preg_match( '/^(?:var\(--wp--preset--color--([a-z0-9-]+)\)|var:preset\|color\|([a-z0-9-]+))$/D', trim( $value ), $m ) ) {
        $slug = ! empty( $m[1] ) ? $m[1] : $m[2];
        if ( null !== uibms_reference_color_literal( $presets[ $slug ] ?? null, $opaque ) ) {
            return 'var(--wp--preset--color--' . $slug . ')';
        }
        return null;
    }
    return uibms_reference_color_literal( $value, $opaque );
}

function uibms_reference_color_presets( $palette ) {
    $out = array();
    // WordPress merges origins in this order; block-level private palettes
    // are not inferred by this site-level projection.
    foreach ( array( 'default', 'blocks', 'theme', 'custom' ) as $origin ) {
        foreach ( $palette[ $origin ] ?? array() as $item ) {
            if ( isset( $item['slug'], $item['color'] ) && is_string( $item['slug'] ) ) {
                $out[ $item['slug'] ] = $item['color'];
            }
        }
    }
    return $out;
}

/** One read of native saved data per request. Never create a style record. */
function uibms_reference_color_context() {
    static $context;
    if ( null === $context ) {
        $user = WP_Theme_JSON_Resolver::get_user_data()->get_raw_data();
        $styles = wp_get_global_styles();
        $context = array(
            'presets' => uibms_reference_color_presets( wp_get_global_settings( array( 'color', 'palette' ) ) ),
            'palette' => $user['settings']['color']['palette']['theme'] ?? array(),
            'styles' => $styles,
            'userStyles' => $user['styles'] ?? array(),
            'states' => uibms_reference_color_schema()['states'] ?? array(),
        );
    }
    return $context;
}

/** Project explicit semantic palette inputs at the adoption boundary. The
 *  source expressions remain the fallback for either unmodified scheme. */
function uibms_reference_color_roles( $profile, $context ) {
    $values = array();
    $known = array_column( $profile['presets'] ?? array(), 'slug' );
    foreach ( $context['palette'] ?? array() as $item ) {
        if ( ! isset( $item['slug'] ) || ! in_array( $item['slug'], $known, true ) ) {
            continue;
        }
        $literal = uibms_reference_color_literal( $item['color'] ?? null );
        if ( null !== $literal ) {
            $values[ $item['slug'] ] = $literal;
        }
    }
    $out = array();
    foreach ( $profile['expressions'] ?? array() as $role => $source ) {
        $light = $values[ 'uibms-light-' . $role ] ?? null;
        $dark = $values[ 'uibms-dark-' . $role ] ?? null;
        if ( null !== $light || null !== $dark ) {
            $out[ '--color-' . $role ] = 'light-dark(' . ( $light ?? $source ) . ',' . ( $dark ?? $source ) . ')';
        }
    }
    $user = $context['userStyles'] ?? array();
    foreach ( array(
        'background' => $user['color']['background'] ?? null,
        'text' => $user['color']['text'] ?? null,
        'link' => $user['elements']['link']['color']['text'] ?? null,
    ) as $role => $value ) {
        $color = uibms_reference_color_value( $value, $context['presets'] ?? array() );
        if ( null !== $color ) {
            $out[ '--color-' . $role ] = $color;
        }
    }
    return $out;
}

function uibms_reference_color_action_context( $context ) {
    $user = $context['userStyles'] ?? array();
    $element = $user['elements']['button'] ?? array();
    $block = $user['blocks']['core/button'] ?? array();
    $block_element = $block['elements']['button'] ?? array();
    $states = array();
    foreach ( array( 'hover', 'active' ) as $state ) {
        $key = ':' . $state;
        $states[ $state ] = $block_element[ $key ]['color']['background'] ??
            $block[ $key ]['color']['background'] ?? $element[ $key ]['color']['background'] ?? null;
        // A gradient state cannot be represented by a background-color mix.
        if ( isset( $block_element[ $key ]['color']['gradient'] ) || isset( $block[ $key ]['color']['gradient'] ) || isset( $element[ $key ]['color']['gradient'] ) ) {
            $states[ $state ] = false;
        }
    }
    return array(
        'presets' => $context['presets'] ?? array(),
        'elementFill' => $element['color']['background'] ?? null,
        'elementGradient' => ! empty( $element['color']['gradient'] ),
        'blockFill' => $block_element['color']['background'] ?? $block['color']['background'] ?? null,
        'blockGradient' => ! empty( $block['color']['gradient'] ) || ! empty( $block_element['color']['gradient'] ),
        'explicitStates' => $states,
        'states' => $context['states'] ?? array(),
    );
}

/** Independent of geometry's padding/radius qualification. This only
 *  supplements ordinary solid native Button actions; no saved mutation. */
function uibms_reference_color_action_plan( $attrs, $config ) {
    if ( ! empty( $attrs['className'] ) || ! empty( $attrs['metadata']['bindings'] ) ||
        ! empty( $attrs['gradient'] ) || ! empty( $attrs['style']['color']['gradient'] ) ||
        ! empty( $config['elementGradient'] ) || ! empty( $config['blockGradient'] ) ) {
        return array();
    }
    $presets = $config['presets'] ?? array();
    $slug = $attrs['backgroundColor'] ?? null;
    $value = $attrs['style']['color']['background'] ?? $config['blockFill'] ?? null;
    if ( null !== $slug ) {
        if ( ! is_string( $slug ) || ! preg_match( '/^[a-z0-9-]+$/D', $slug ) ) {
            return array();
        }
        $value = 'var(--wp--preset--color--' . $slug . ')';
    }
    // Ordinary inherited element styles already have native theme.json
    // hover/press rules. Only a local or block-type fill needs this bridge.
    $fill = uibms_reference_color_value( $value, $presets, true );
    if ( null === $fill ) {
        return array();
    }
    $out = array( '--_uibms-wp-action-fill' => $fill );
    foreach ( array( 'hover', 'active' ) as $state ) {
        $explicit = $config['explicitStates'][ $state ] ?? null;
        $v = null === $explicit ? ( $config['states'][ $state ] ?? null ) :
            uibms_reference_color_value( $explicit, $presets );
        if ( null !== $v ) {
            $out[ '--_uibms-wp-local-' . $state ] = $v;
        }
    }
    return $out;
}

function uibms_reference_color_css( $editor ) {
    $context = uibms_reference_color_context();
    $roles = uibms_reference_color_roles( uibms_reference_color_profile(), $context );
    $action = uibms_reference_color_action_context( $context );
    $fill = empty( $action['elementGradient'] ) ? uibms_reference_color_value( $action['elementFill'], $action['presets'], true ) : null;
    if ( null !== $fill ) {
        $roles['--_uibms-wp-action-fill'] = $fill;
    }
    $root = $editor ? '.editor-styles-wrapper:not(.editor-styles-wrapper .editor-styles-wrapper)' : ':root';
    $css = '';
    if ( $roles ) {
        // Only a supported explicit palette opts out of this site baseline.
        // Unknown attributes keep inheritance, matching the source profiles.
        $selectors = array();
        foreach ( array_keys( uibms_reference_appearance_schema()['palette']['options'] ?? array() ) as $value ) {
            $selectors[] = '[data-palette="' . $value . '"]';
        }
        $guard = $selectors ? ':not(' . implode( ',', $selectors ) . ')' : '';
        $css = '@layer configuration{:where(' . $root . $guard . '){';
        foreach ( $roles as $property => $value ) {
            $css .= $property . ':' . $value . ';';
        }
        $css .= '}}';
    }
    // Native preset background classes are important and inline custom
    // fills outrank normal CSS. Only explicitly qualified solid action
    // state values get this narrowly scoped importance. Resting styles,
    // disabled controls, gradients and forced colors stay native.
    foreach ( array( 'hover', 'active' ) as $state ) {
        $media = 'hover' === $state ? '(hover:hover) and (forced-colors:none)' : '(forced-colors:none)';
        $prop = '--_uibms-wp-local-' . $state;
        $css .= '@media ' . $media . '{:where(' . $root . ') .wp-block-button[style*="' . $prop . '"] > .wp-block-button__link:' . $state .
            ':where(:not(:disabled,[aria-disabled="true"],[hidden])){background-color:var(' . $prop . ') !important;}}';
    }
    return $css;
}
