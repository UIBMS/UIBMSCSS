<?php
/** Runtime input adapter; no generated geometry is persisted in post content. */
defined( 'ABSPATH' ) || exit;

function uibms_reference_geometry_schema() {
    static $schema;
    if ( null === $schema ) {
        $path = get_template_directory() . '/geometry.json';
        $schema = is_readable( $path ) ? json_decode( file_get_contents( $path ), true ) : array();
        if ( ! is_array( $schema ) ) {
            $schema = array();
        }
    }
    return $schema;
}

/** Only simple nonnegative circular lengths; reject arbitrary CSS and injection. */
function uibms_reference_geometry_length( $value, $tokens = array() ) {
    if ( is_string( $value ) && in_array( $value, $tokens, true ) ) {
        return $value;
    }
    if ( is_int( $value ) || is_float( $value ) ) {
        $value = (string) $value;
    }
    if ( ! is_string( $value ) ) {
        return null;
    }
    $value = trim( $value );
    if ( preg_match( '/^(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)$/D', $value ) ) {
        return (float) $value === 0.0 ? '0px' : $value . 'px';
    }
    return preg_match( '/^(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)(?:px|rem)$/D', $value ) ? $value : null;
}

function uibms_reference_geometry_merge( ...$styles ) {
    $out = array();
    foreach ( $styles as $style ) {
        if ( ! is_array( $style ) ) {
            continue;
        }
        foreach ( array( 'border', 'spacing', 'color' ) as $key ) {
            if ( isset( $style[ $key ] ) && is_array( $style[ $key ] ) ) {
                $out[ $key ] = array_replace( $out[ $key ] ?? array(), $style[ $key ] );
            }
        }
    }
    return $out;
}

/** Read native resolved styles, not a second saved theme configuration. */
function uibms_reference_geometry_globals() {
    $styles = wp_get_global_styles();
    return array(
        'button' => uibms_reference_geometry_merge( $styles['elements']['button'] ?? array(), $styles['blocks']['core/button'] ?? array() ),
        'group'  => uibms_reference_geometry_merge( $styles['blocks']['core/group'] ?? array() ),
        'image'  => uibms_reference_geometry_merge( $styles['blocks']['core/image'] ?? array() ),
    );
}

function uibms_reference_geometry_border( $style, $button ) {
    $b = $style['border'] ?? array();
    foreach ( array( 'left', 'right', 'top', 'bottom' ) as $side ) {
        if ( isset( $b[ $side ] ) ) {
            return null;
        }
    }
    $radius = uibms_reference_geometry_length( $b['radius'] ?? ( $button ? 'var(--radius)' : null ), $button ? array( 'var(--radius)' ) : array() );
    $kind = $b['style'] ?? ( $button ? 'solid' : 'none' );
    if ( ! in_array( $kind, array( 'none', 'hidden', 'solid', 'dotted', 'dashed', 'double' ), true ) ) {
        return null;
    }
    $width = in_array( $kind, array( 'none', 'hidden' ), true ) ? '0px' : uibms_reference_geometry_length( $b['width'] ?? ( $button ? 'var(--border-width)' : null ), $button ? array( 'var(--border-width)' ) : array() );
    return null !== $radius && null !== $width ? array( $radius, $width ) : null;
}

function uibms_reference_geometry_uniform_padding( $padding ) {
    if ( ! is_array( $padding ) ) {
        return uibms_reference_geometry_length( $padding );
    }
    $values = array();
    foreach ( array( 'top', 'right', 'bottom', 'left' ) as $side ) {
        $v = uibms_reference_geometry_length( $padding[ $side ] ?? null );
        if ( null === $v ) {
            return null;
        }
        $values[] = $v;
    }
    return count( array_unique( $values ) ) === 1 ? $values[0] : null;
}

/** Restrict proof cases to ordinary native block variants and geometry owners. */
function uibms_reference_geometry_ordinary( $attrs ) {
    return empty( $attrs['className'] ) && empty( $attrs['metadata']['bindings'] ) && empty( $attrs['align'] );
}

/** Pure plan: values are trusted formulas or validated input lengths. */
function uibms_reference_geometry_plan( $name, $attrs, $children, $globals, $schema ) {
    if ( empty( $schema['version'] ) || ! uibms_reference_geometry_ordinary( $attrs ) ) {
        return array();
    }
    $local = $attrs['style'] ?? array();
    if ( 'core/button' === $name ) {
        $style = uibms_reference_geometry_merge( $globals['button'] ?? array(), $local );
        $border = uibms_reference_geometry_border( $style, true );
        // Manual padding remains native. A partial custom padding may
        // intentionally opt out of automatic geometry for that control.
        if ( null === $border || isset( $local['spacing']['padding'] ) ) {
            return array();
        }
        $padding = $style['spacing']['padding'] ?? array();
        foreach ( $schema['buttonPadding'] as $side => $value ) {
            if ( isset( $padding[ $side ] ) && $padding[ $side ] !== $value ) {
                return array();
            }
        }
        // Do not write defaults to every block or shadow contextual profiles.
        $out = array();
        if ( 'var(--radius)' !== $border[0] ) {
            $out['--_uibms-wp-button-radius'] = $border[0];
        }
        if ( 'var(--border-width)' !== $border[1] ) {
            $out['--_uibms-wp-button-border'] = $border[1];
        }
        return $out;
    }
    if ( 'core/group' !== $name || ! in_array( $attrs['layout']['type'] ?? 'default', array( 'default', 'constrained' ), true ) ) {
        return array();
    }
    $style = uibms_reference_geometry_merge( $globals['group'] ?? array(), $local );
    $border = uibms_reference_geometry_border( $style, false );
    if ( null === $border || ( empty( $attrs['backgroundColor'] ) && empty( $style['color']['background'] ) ) || empty( $children ) ) {
        return array();
    }
    $padding = $style['spacing']['padding'] ?? null;
    $inset = null === $padding ? $schema['surfaceInset'] : uibms_reference_geometry_uniform_padding( $padding );
    $frame = array(
        '--_uibms-wp-frame-radius' => $border[0],
        '--_uibms-wp-frame-border' => $border[1],
        '--_uibms-wp-frame-inset' => $inset,
    );
    $text = true;
    foreach ( $children as $child ) {
        if ( ! in_array( $child['name'], array( 'core/paragraph', 'core/heading', 'core/list', 'core/quote' ), true ) ) {
            $text = false;
        }
    }
    if ( $text && null === $padding ) {
        return array_merge( $frame, array(
            'padding-top' => $inset, 'padding-bottom' => $inset,
            'padding-left' => $schema['groupRail'], 'padding-right' => $schema['groupRail'],
        ) );
    }
    if ( count( $children ) !== 1 || 'core/image' !== $children[0]['name'] || null === $inset ) {
        return array();
    }
    $image = $children[0]['attrs'] ?? array();
    if ( ! uibms_reference_geometry_ordinary( $image ) ||
        '100%' !== ( $image['width'] ?? null ) ||
        ! empty( $image['height'] ) || ! empty( $image['aspectRatio'] ) ||
        ! empty( $image['caption'] ) || ! empty( $image['href'] ) ||
        ! empty( $image['lightbox']['enabled'] ) || ! empty( $image['style']['border'] ) ||
        ! empty( $globals['image']['border'] ) ||
        ! in_array( $attrs['layout']['type'] ?? 'default', array( 'default' ), true ) ) {
        return array();
    }
    $frame['--_uibms-wp-media-radius'] = $schema['imageRadius'];
    if ( null === $padding ) {
        foreach ( array( 'top', 'right', 'bottom', 'left' ) as $side ) {
            $frame[ 'padding-' . $side ] = $inset;
        }
    }
    return $frame;
}

function uibms_reference_geometry_render( $content, $block ) {
    $name = $block['blockName'] ?? '';
    if ( ! in_array( $name, array( 'core/button', 'core/group' ), true ) || '' === $content ) {
        return $content;
    }
    $children = array();
    foreach ( $block['innerBlocks'] ?? array() as $child ) {
        $attrs = $child['attrs'] ?? array();
        // Source-backed image fields (caption/link) need a markup check too.
        if ( 'core/image' === ( $child['blockName'] ?? '' ) ) {
            $p = new WP_HTML_Tag_Processor( $child['innerHTML'] ?? '' );
            while ( $p->next_tag() ) {
                if ( 'FIGCAPTION' === $p->get_tag() || 'A' === $p->get_tag() ) {
                    $attrs['caption'] = 'nonempty markup';
                    break;
                }
            }
        }
        $children[] = array( 'name' => $child['blockName'], 'attrs' => $attrs );
    }
    $plan = uibms_reference_geometry_plan( $name, $block['attrs'] ?? array(), $children, uibms_reference_geometry_globals(), uibms_reference_geometry_schema() );
    if ( 'core/button' === $name ) {
        $plan = array_merge( $plan, uibms_reference_color_action_plan( $block['attrs'] ?? array(), uibms_reference_color_action_context( uibms_reference_color_context() ) ) );
    }
    if ( ! $plan ) {
        return $content;
    }
    $p = new WP_HTML_Tag_Processor( $content );
    $class = 'core/button' === $name ? 'wp-block-button' : 'wp-block-group';
    if ( ! $p->next_tag( array( 'class_name' => $class ) ) ) {
        return $content;
    }
    $style = $p->get_attribute( 'style' );
    $style = is_string( $style ) ? rtrim( $style, '; ' ) . ';' : '';
    foreach ( $plan as $key => $value ) {
        $style .= $key . ':' . $value . ';';
    }
    $p->set_attribute( 'style', $style );
    return $p->get_updated_html();
}
add_filter( 'render_block', 'uibms_reference_geometry_render', 20, 2 );

function uibms_reference_geometry_editor() {
    $file = get_template_directory() . '/geometry-editor.js';
    wp_enqueue_script( 'uibms-reference-geometry', get_template_directory_uri() . '/geometry-editor.js',
        array( 'wp-hooks', 'wp-element', 'wp-data', 'wp-block-editor' ), (string) filemtime( $file ), true );
    wp_add_inline_script( 'uibms-reference-geometry', 'window.UIBMSReferenceGeometryConfig=' . wp_json_encode(
        array( 'schema' => uibms_reference_geometry_schema(), 'globals' => uibms_reference_geometry_globals(),
            'colors' => uibms_reference_color_action_context( uibms_reference_color_context() ) ),
        JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT
    ) . ';', 'before' );
}
add_action( 'enqueue_block_editor_assets', 'uibms_reference_geometry_editor' );
