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

/** Gutenberg's linked radius control can serialize four equal corners.
 * Normalize only exact, complete equality; all other shapes remain native. */
function uibms_reference_geometry_radius( $value, $tokens ) {
    if ( ! is_array( $value ) ) {
        return uibms_reference_geometry_length( $value, $tokens );
    }
    $values = array();
    foreach ( array( 'topLeft', 'topRight', 'bottomLeft', 'bottomRight' ) as $corner ) {
        $length = uibms_reference_geometry_length( $value[ $corner ] ?? null, $tokens );
        if ( null === $length ) {
            return null;
        }
        $values[] = $length;
    }
    return 4 === count( $value ) && 1 === count( array_unique( $values ) ) ? $values[0] : null;
}

/** The native Global Styles border panel may emit four identical sides.
 * Collapse complete, unambiguous geometry at each input origin BEFORE
 * combining origins. This is a private normalization, not saved markup. */
function uibms_reference_geometry_border_input( $border ) {
    $sides = array( 'top', 'right', 'bottom', 'left' );
    $present = array_filter( $sides, static function ( $side ) use ( $border ) {
        return isset( $border[ $side ] );
    } );
    if ( ! $present || 4 !== count( $present ) ) {
        return $border;
    }
    $widths = array();
    $kinds = array();
    foreach ( $sides as $side ) {
        $entry = $border[ $side ];
        if ( ! is_array( $entry ) ) {
            return $border;
        }
        $kind = $entry['style'] ?? null;
        if ( ! in_array( $kind, array( 'none', 'hidden', 'solid', 'dotted', 'dashed', 'double' ), true ) ) {
            return $border;
        }
        $width = in_array( $kind, array( 'none', 'hidden' ), true ) ? '0px' :
            uibms_reference_geometry_length( $entry['width'] ?? null, array( 'var(--border-width)' ) );
        if ( null === $width ) {
            return $border;
        }
        $widths[] = $width;
        $kinds[] = $kind;
    }
    if ( 1 !== count( array_unique( $widths ) ) || 1 !== count( array_unique( $kinds ) ) ||
        ( isset( $border['width'] ) && uibms_reference_geometry_length( $border['width'], array( 'var(--border-width)' ) ) !== $widths[0] ) ||
        ( isset( $border['style'] ) && $border['style'] !== $kinds[0] ) ) {
        return $border;
    }
    foreach ( $sides as $side ) {
        unset( $border[ $side ] );
    }
    $border['width'] = $widths[0];
    $border['style'] = $kinds[0];
    return $border;
}

function uibms_reference_geometry_merge( ...$styles ) {
    $out = array();
    foreach ( $styles as $style ) {
        if ( ! is_array( $style ) ) {
            continue;
        }
        foreach ( array( 'border', 'spacing', 'color' ) as $key ) {
            if ( isset( $style[ $key ] ) && is_array( $style[ $key ] ) ) {
                $value = 'border' === $key ? uibms_reference_geometry_border_input( $style[ $key ] ) : $style[ $key ];
                $out[ $key ] = array_replace( $out[ $key ] ?? array(), $value );
            }
        }
    }
    return $out;
}

/** Read native resolved styles, not a second saved theme configuration. */
function uibms_reference_geometry_globals( $styles = null ) {
    $styles = $styles ?? wp_get_global_styles();
    return array(
        'button' => uibms_reference_geometry_merge( $styles['elements']['button'] ?? array(), $styles['blocks']['core/button'] ?? array() ),
        'group'  => uibms_reference_geometry_merge( $styles['blocks']['core/group'] ?? array() ),
        'columns' => uibms_reference_geometry_merge( $styles['blocks']['core/columns'] ?? array() ),
        'column' => uibms_reference_geometry_merge( $styles['blocks']['core/column'] ?? array() ),
        'cover' => uibms_reference_geometry_merge( $styles['blocks']['core/cover'] ?? array() ),
        'media-text' => uibms_reference_geometry_merge( $styles['blocks']['core/media-text'] ?? array() ),
        'image'  => uibms_reference_geometry_merge( $styles['blocks']['core/image'] ?? array() ),
        'video'  => uibms_reference_geometry_merge( $styles['blocks']['core/video'] ?? array() ),
        'outline' => uibms_reference_geometry_merge( $styles['elements']['button'] ?? array(), $styles['blocks']['core/button'] ?? array(), $styles['blocks']['core/button']['variations']['outline'] ?? array() ),
        'accordion' => uibms_reference_geometry_merge( $styles['blocks']['core/accordion'] ?? array() ),
        'list' => uibms_reference_geometry_merge( $styles['blocks']['core/list'] ?? array() ),
        'searchAction' => uibms_reference_geometry_merge( $styles['elements']['button'] ?? array() ),
    );
}

function uibms_reference_geometry_border( $style, $button ) {
    $b = uibms_reference_geometry_border_input( $style['border'] ?? array() );
    foreach ( array( 'left', 'right', 'top', 'bottom' ) as $side ) {
        if ( isset( $b[ $side ] ) ) {
            return null;
        }
    }
    $radius = uibms_reference_geometry_radius( $b['radius'] ?? ( $button ? 'var(--radius)' : null ), $button ? array( 'var(--radius)' ) : array() );
    $kind = $b['style'] ?? ( $button ? 'solid' : 'none' );
    if ( ! in_array( $kind, array( 'none', 'hidden', 'solid', 'dotted', 'dashed', 'double' ), true ) ) {
        return null;
    }
    $width = in_array( $kind, array( 'none', 'hidden' ), true ) ? '0px' : uibms_reference_geometry_length( $b['width'] ?? ( $button ? 'var(--border-width)' : null ), $button ? array( 'var(--border-width)' ) : array() );
    return null !== $radius && null !== $width ? array( $radius, $width ) : null;
}

/** A uniform circular inner radius is bounded by the largest physical inset.
 * Keep lengths as CSS inputs: mixed px/rem values resolve at the owner.
 * Incomplete, preset, elliptical and arbitrary CSS stay native. */
function uibms_reference_geometry_media_inset( $padding ) {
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
    $values = array_values( array_unique( $values ) );
    return count( $values ) === 1 ? $values[0] : 'max(' . implode( ', ', $values ) . ')';
}

/** Only sole media that actually occupies the frame's inner edges.
 * Do not assume a caption, link, author-set margin, or Studio owner is
 * an ordinary media-only inset. Native sizing/crop attributes stay saved. */
function uibms_reference_geometry_media_eligible( $child, $globals ) {
    $name = $child['name'] ?? '';
    $attrs = $child['attrs'] ?? array();
    if ( ! in_array( $name, array( 'core/image', 'core/video' ), true ) ||
        ! uibms_reference_geometry_ordinary( $attrs ) || ! empty( $attrs['caption'] ) ||
        ! empty( $attrs['href'] ) || ! empty( $attrs['lightbox']['enabled'] ) ) {
        return false;
    }
    $style = uibms_reference_geometry_merge( $globals[ 'core/image' === $name ? 'image' : 'video' ] ?? array(), $attrs['style'] ?? array() );
    if ( ! empty( $style['border'] ) || ! empty( $style['spacing']['margin'] ) || ! empty( $style['spacing']['padding'] ) ) {
        return false;
    }
    if ( 'core/image' === $name ) {
        // A 100%-width image may own an aspect ratio without a fixed height.
        return '100%' === ( $attrs['width'] ?? null ) && empty( $attrs['height'] ) &&
            in_array( $attrs['linkDestination'] ?? '', array( '', 'none' ), true );
    }
    // Animation Studio owns its independently pinned or scrubbed video.
    return empty( $attrs['gasVideoScrollEnabled'] ) && empty( $attrs['gmsVideoScrollEnabled'] ) &&
        empty( $attrs['gasVideoScroll'] ) && empty( $attrs['gmsVideoScroll'] );
}

/** Restrict proof cases to ordinary native block variants and geometry owners. */
function uibms_reference_geometry_ordinary( $attrs ) {
    return empty( $attrs['className'] ) && empty( $attrs['metadata']['bindings'] ) && empty( $attrs['align'] );
}

/** Explicit local action geometry only; the WP renderer owns the actual border.
 * The bridge does not guess about a variant's or search block's inherited border. */
function uibms_reference_geometry_local_action( $local ) {
    $b = $local['border'] ?? array();
    if ( ! isset( $b['radius'], $b['width'] ) ) {
        return array();
    }
    $border = uibms_reference_geometry_border( $local, true );
    if ( null === $border || in_array( 'var(--radius)', $border, true ) || in_array( 'var(--border-width)', $border, true ) ) {
        return array();
    }
    return array(
        '--_uibms-wp-button-radius' => $border[0],
        '--_uibms-wp-button-border' => $border[1],
    );
}

/** An authored text surface owns its own logical rail; list markers have
 * an independent inset, derived from the native list declaration. */
function uibms_reference_geometry_text_surface( $style, $attrs, $schema, $list, $layout = false ) {
    $border = uibms_reference_geometry_border( $style, false );
    if ( null === $border || isset( $style['spacing']['padding'] ) ||
        ( ! $layout && empty( $attrs['backgroundColor'] ) && empty( $style['color']['background'] ) && '0px' === $border[1] ) ) {
        return array();
    }
    return array(
        '--_uibms-wp-frame-radius' => $border[0],
        '--_uibms-wp-frame-border' => $border[1],
        '--_uibms-wp-frame-inset' => $schema['surfaceInset'],
        'padding-block' => $schema['surfaceInset'],
        'padding-inline-start' => $list ? $schema['listRail'] : $schema['groupRail'],
        'padding-inline-end' => $schema['groupRail'],
    );
}

/** Pure plan: values are trusted formulas or validated input lengths. */
function uibms_reference_geometry_plan( $name, $attrs, $children, $globals, $schema ) {
    // WordPress 6.9 appends its own variation-instance class during
    // render_block_data; do not treat that native class as author CSS.
    $outline = 'core/button' === $name && is_string( $attrs['className'] ?? null ) &&
        preg_match( '/^is-style-outline(?: is-style-outline--[0-9]+)?$/D', $attrs['className'] );
    // WP-09: the existing shared .card is a known native Group surface,
    // not an arbitrary authored class or a new geometry owner scale.
    // Only bridge native edited circular inputs into the source formula.
    if ( 'core/group' === $name && 'card' === ( $attrs['className'] ?? '' ) &&
        empty( $attrs['metadata']['bindings'] ) && ! empty( $schema['surfaceRadius'] ) ) {
        $style = uibms_reference_geometry_merge( $globals['group'] ?? array(), $attrs['style'] ?? array() );
        $native = $style['border'] ?? array();
        if ( ! $native || isset( $style['spacing']['padding'] ) ) {
            return array();
        }
        // The helper's solid/width defaults are the same token inputs
        // used by the shared card. Its radius fallback is supplied by the
        // source schema (twice the base radius), not the button radius.
        $border = uibms_reference_geometry_border( $style, true );
        if ( null === $border ) {
            return array();
        }
        $radius = isset( $native['radius'] ) ? $border[0] : $schema['surfaceRadius'];
        return array(
            '--_uibms-wp-frame-radius' => $radius,
            '--_uibms-wp-frame-border' => $border[1],
            '--_uibms-wp-frame-inset' => $schema['surfaceInset'],
            '--_uibms-surface-radius' => $radius,
            '--_uibms-surface-inline-padding' => $schema['groupRail'],
        );
    }
    $qualification = $attrs;
    if ( $outline ) {
        unset( $qualification['className'] );
    }
    if ( empty( $schema['version'] ) || ! uibms_reference_geometry_ordinary( $qualification ) ) {
        return array();
    }
    $local = $attrs['style'] ?? array();
    if ( 'core/search' === $name ) {
        $position = $attrs['buttonPosition'] ?? 'button-outside';
        if ( ! in_array( $position, array( 'button-outside', 'no-button', 'button-inside' ), true ) ) {
            return array();
        }
        // Native search skips numeric zero when serializing border width/radius.
        // Require explicit unit-bearing strings, including 0px, for this proof.
        if ( ! is_string( $local['border']['radius'] ?? null ) || ! is_string( $local['border']['width'] ?? null ) ||
            ! preg_match( '/(?:px|rem)$/D', $local['border']['radius'] ) || ! preg_match( '/(?:px|rem)$/D', $local['border']['width'] ) ) {
            return array();
        }
        $plan = uibms_reference_geometry_local_action( $local );
        if ( ! $plan || 'button-inside' !== $position ) {
            return $plan;
        }
        // WordPress authors the inner radius but applies the width to the
        // outer wrapper. Its inner button has an independent element border.
        $out = array(
            '--_uibms-wp-search-radius' => $plan['--_uibms-wp-button-radius'],
            '--_uibms-wp-search-border' => $plan['--_uibms-wp-button-border'],
        );
        $action = $globals['searchAction'] ?? array();
        $border = uibms_reference_geometry_border( $action, true );
        $padding = $action['spacing']['padding'] ?? array();
        if ( null === $border || ! is_array( $padding ) ) {
            return $out;
        }
        foreach ( $schema['buttonPadding'] as $side => $value ) {
            if ( isset( $padding[ $side ] ) && $padding[ $side ] !== $value ) {
                return $out;
            }
        }
        $out['--_uibms-wp-button-radius'] = $plan['--_uibms-wp-button-radius'];
        if ( 'var(--border-width)' !== $border[1] ) {
            $out['--_uibms-wp-button-border'] = $border[1];
        }
        return $out;
    }
    if ( 'core/accordion' === $name || 'core/list' === $name ) {
        $is_list = 'core/list' === $name;
        // A global list border excludes nested lists in WordPress. Adapt only
        // explicitly bordered lists here; do not infer a nested global owner.
        if ( $is_list && ! isset( $local['border']['radius'], $local['border']['width'], $local['border']['style'] ) ) {
            return array();
        }
        return uibms_reference_geometry_text_surface( uibms_reference_geometry_merge( $globals[ $is_list ? 'list' : 'accordion' ] ?? array(), $local ), $attrs, $schema, $is_list );
    }
    if ( 'core/button' === $name ) {
        $style = uibms_reference_geometry_merge( $outline ? ( $globals['outline'] ?? $globals['button'] ?? array() ) : ( $globals['button'] ?? array() ), $local );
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
    if ( in_array( $name, array( 'core/columns', 'core/column' ), true ) ||
        ( 'core/group' === $name && in_array( $attrs['layout']['type'] ?? 'default', array( 'flex', 'grid' ), true ) ) ) {
        $style = uibms_reference_geometry_merge( $globals[ substr( $name, 5 ) ] ?? array(), $local );
        return uibms_reference_geometry_text_surface( $style, $attrs, $schema, false, true );
    }
    if ( 'core/group' !== $name || ! in_array( $attrs['layout']['type'] ?? 'default', array( 'default', 'constrained' ), true ) ) {
        return array();
    }
    $style = uibms_reference_geometry_merge( $globals['group'] ?? array(), $local );
    $border = uibms_reference_geometry_border( $style, false );
    if ( null === $border || empty( $children ) ) {
        return array();
    }
    $padding = $style['spacing']['padding'] ?? null;
    $inset = null === $padding ? $schema['surfaceInset'] : uibms_reference_geometry_media_inset( $padding );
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
    // A group of native layout blocks owns a structural inset, not a text rail.
    if ( null === $padding && ! empty( $children ) && ! array_diff( array_column( $children, 'name' ), array( 'core/group', 'core/columns', 'core/column' ) ) ) {
        return array_merge( $frame, array( 'padding-block' => $inset, 'padding-inline' => $inset ) );
    }
    if ( null === $padding && array_intersect( array_column( $children, 'name' ), array( 'core/paragraph', 'core/heading', 'core/list', 'core/quote' ) ) ) {
        return uibms_reference_geometry_text_surface( $style, $attrs, $schema, false, true );
    }
    if ( count( $children ) !== 1 || null === $inset ||
        'default' !== ( $attrs['layout']['type'] ?? 'default' ) ||
        ! uibms_reference_geometry_media_eligible( $children[0], $globals ) ) {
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


/** Resolve each native layout owner's geometry against its actual ancestor.
 * Geometry arithmetic remains in CSS. Each owner publishes its next inset
 * radius under a depth-specific private property, so inherited values are
 * resolved on the parent without self-referential custom-property cycles.
 * Transparent structural wrappers forward the context unchanged.
 */
function uibms_reference_geometry_hierarchy( $name, $attrs, $children, $globals, $schema, $context = null ) {
    $plan = uibms_reference_geometry_plan( $name, $attrs, $children, $globals, $schema );
    $layouts = array( 'core/group', 'core/columns', 'core/column', 'core/cover', 'core/media-text' );
    $media_text = 'core/media-text' === $name;
    $local = $attrs['style'] ?? array();
    if ( ! in_array( $name, $layouts, true ) ) {
        // Unknown authored geometry is an independent owner, not a transparent wrapper.
        $safe = empty( $attrs['className'] ) && empty( $attrs['metadata']['bindings'] ) &&
            empty( $local['border'] ) && ! isset( $local['spacing']['padding'] );
        return array( 'plan' => $plan, 'next' => $safe ? $context : null );
    }
    $qual = $attrs;
    unset( $qual['align'] );
    if ( ! uibms_reference_geometry_ordinary( $qual ) || ! isset( $schema['surfaceRadius'] ) ||
        ( 'core/group' === $name && ! in_array( $attrs['layout']['type'] ?? 'default', array( 'default', 'constrained', 'flex', 'grid' ), true ) ) ) {
        return array( 'plan' => $plan, 'next' => null );
    }
    $style = uibms_reference_geometry_merge( $globals[ substr( $name, 5 ) ] ?? array(), $local );
    $border = uibms_reference_geometry_border( $style, false );
    $authored = isset( $style['border']['radius'] );
    $padding = $style['spacing']['padding'] ?? null;
    $names = array_column( $children, 'name' );
    $text = (bool) array_intersect( $names, array( 'core/paragraph', 'core/heading', 'core/list', 'core/quote' ) );
    $structural = ! empty( $names ) && ! array_diff( $names, $layouts );
    $media = count( $children ) === 1 && 'core/group' === $name &&
        'default' === ( $attrs['layout']['type'] ?? 'default' ) &&
        uibms_reference_geometry_media_eligible( $children[0], $globals );
    $fallback = $context ?? array( 'radius' => $schema['surfaceRadius'], 'depth' => 0 );
    if ( $authored && null === $border ) {
        return array( 'plan' => $plan, 'next' => null );
    }
    if ( ! $authored ) {
        if ( ! empty( $style['border'] ) ) {
            // Validate native width/style independently of the missing radius.
            $probe = $style;
            $probe['border']['radius'] = '0px';
            $border = uibms_reference_geometry_border( $probe, false );
            if ( null === $border ) {
                return array( 'plan' => $plan, 'next' => null );
            }
        } else {
            $border = array( '0px', '0px' );
        }
        // Unstyled structural/width wrappers do not create an inset or a shape.
        if ( null === $padding && '0px' === $border[1] &&
            ( $structural || ! empty( $attrs['align'] ) || ( null === $context && 'core/column' !== $name ) ) ) {
            return array( 'plan' => $plan, 'next' => $fallback );
        }
        $border[0] = $fallback['radius'];
    }
    if ( ! $text && ! $structural && ! $media ) {
        return array( 'plan' => $plan, 'next' => null );
    }
    // A native manual inset remains authoritative, even when it is zero.
    $inset = null === $padding ? $schema['surfaceInset'] : uibms_reference_geometry_media_inset( $padding );
    if ( null === $inset ) {
        return array( 'plan' => $plan, 'next' => null );
    }
    // A media child with its own geometry remains native; do not broaden the
    // existing media qualification by assigning it an unrelated corner.
    $plan = array_merge( $plan, array(
        '--_uibms-wp-frame-radius' => $border[0],
        '--_uibms-wp-frame-border' => $border[1],
        '--_uibms-wp-frame-inset' => $inset,
    ) );
    if ( ! $authored ) {
        $plan['border-radius'] = $border[0];
    }
    if ( null === $padding ) {
        if ( $media_text ) {
            // Native Media/Text has a separate content box; do not pad the
            // grid owner or alter the authored image track/crop.
            $plan['--_uibms-wp-media-text-rail'] = $structural ? $inset : $schema['groupRail'];
            $plan['--_uibms-wp-media-text-block-inset'] = $inset;
        } elseif ( $structural || $media ) {
            foreach ( array( 'padding-top', 'padding-bottom', 'padding-left', 'padding-right',
                'padding-block', 'padding-inline-start', 'padding-inline-end', 'padding-inline' ) as $key ) {
                unset( $plan[$key] );
            }
            $plan['padding-block'] = $inset;
            $plan['padding-inline'] = $inset;
        } elseif ( $text ) {
            if ( ! isset( $plan['padding-top'], $plan['padding-left'] ) ) {
                $plan['padding-block'] = $inset;
                $plan['padding-inline-start'] = $schema['groupRail'];
                $plan['padding-inline-end'] = $schema['groupRail'];
            }
        }
    }
    if ( $media ) {
        $plan['--_uibms-wp-media-radius'] = $schema['imageRadius'];
    }
    $depth = $context['depth'] ?? 0;
    $property = '--_uibms-wp-context-radius-' . $depth;
    $formula = $schema['imageRadius'];
    if ( $text && ! $structural && ! $media && null === $padding ) {
        // The text rail can be wider than the block inset; use the actual
        // largest intervening inset for the child corner.
        $formula = str_replace( 'var(--_uibms-wp-frame-inset)', 'max(var(--_uibms-wp-frame-inset), ' . $schema['groupRail'] . ')', $formula );
    }
    if ( $media_text && null !== $padding ) {
        // Manual padding belongs to the root; the existing native content
        // density inset remains separate and must also bound descendants.
        $formula = str_replace( 'var(--_uibms-wp-frame-inset)', 'calc(var(--_uibms-wp-frame-inset) + ' . $schema['surfaceInset'] . ')', $formula );
    }
    $plan[$property] = $formula;
    return array( 'plan' => $plan, 'next' => array( 'radius' => 'var(' . $property . ')', 'depth' => $depth + 1 ) );
}

/** Read the same direct-child inputs during the top-down rendering pass. */
function uibms_reference_geometry_children( $block ) {
    $children = array();
    foreach ( $block['innerBlocks'] ?? array() as $child ) {
        $attrs = $child['attrs'] ?? array();
        if ( in_array( $child['blockName'] ?? '', array( 'core/image', 'core/video' ), true ) ) {
            $p = new WP_HTML_Tag_Processor( $child['innerHTML'] ?? '' );
            while ( $p->next_tag() ) {
                if ( 'FIGCAPTION' === $p->get_tag() || 'A' === $p->get_tag() ) {
                    $attrs['caption'] = 'nonempty markup';
                    break;
                }
            }
        }
        $children[] = array( 'name' => $child['blockName'] ?? '', 'attrs' => $attrs );
    }
    return $children;
}

/** Private parsed-block metadata exists only for this native render pass. */
function uibms_reference_geometry_render_data( $block, $source, $parent ) {
    $context = $parent ? ( $parent->parsed_block['_uibms_geometry_next'] ?? null ) : null;
    $name = $block['blockName'] ?? '';
    // The existing source excludes a locally selected shape from a shared
    // concentric corner. Start the same geometry contract at that owner.
    if ( isset( uibms_reference_block_context_classes()[ $name ] ) &&
        isset( uibms_reference_block_context_attributes( $block['attrs']['uibmsContext'] ?? null )['data-shape'] ) ) {
        $context = null;
    }
    // Avoid changing parsed-block data for independent ordinary leaf blocks.
    $layout = in_array( $name, array( 'core/group', 'core/columns', 'core/column', 'core/cover', 'core/media-text' ), true );
    if ( ! $layout && null === $context ) {
        return $block;
    }
    $schema = uibms_reference_geometry_schema();
    if ( empty( $schema['version'] ) ) {
        return $block;
    }
    $result = uibms_reference_geometry_hierarchy( $block['blockName'] ?? '', $block['attrs'] ?? array(),
        uibms_reference_geometry_children( $block ), uibms_reference_geometry_globals(), $schema, $context );
    if ( $layout && $result['plan'] ) {
        $block['_uibms_geometry_plan'] = $result['plan'];
    }
    if ( null !== $result['next'] ) {
        $block['_uibms_geometry_next'] = $result['next'];
    }
    return $block;
}
add_filter( 'render_block_data', 'uibms_reference_geometry_render_data', 30, 3 );

function uibms_reference_geometry_render( $content, $block ) {
    $name = $block['blockName'] ?? '';
    $classes = array( 'core/button' => 'wp-block-button', 'core/group' => 'wp-block-group', 'core/columns' => 'wp-block-columns', 'core/column' => 'wp-block-column', 'core/cover' => 'wp-block-cover', 'core/media-text' => 'wp-block-media-text', 'core/search' => 'wp-block-search', 'core/accordion' => 'wp-block-accordion', 'core/list' => 'wp-block-list' );
    if ( ! isset( $classes[ $name ] ) || '' === $content ) {
        return $content;
    }
    $plan = $block['_uibms_geometry_plan'] ?? uibms_reference_geometry_plan( $name, $block['attrs'] ?? array(),
        uibms_reference_geometry_children( $block ), uibms_reference_geometry_globals(), uibms_reference_geometry_schema() );
    if ( 'core/button' === $name ) {
        $plan = array_merge( $plan, uibms_reference_color_action_plan( $block['attrs'] ?? array(), uibms_reference_color_action_context( uibms_reference_color_context() ) ) );
    }
    if ( ! $plan ) {
        return $content;
    }
    $p = new WP_HTML_Tag_Processor( $content );
    $class = $classes[ $name ];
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

/** Native Site Editor has already resolved its own Global Styles entity.
 * Never create a style record just to preview geometry. Read the base origin
 * separately so an unsaved native reset cannot inherit a stale saved value. */
function uibms_reference_geometry_native_preview() {
    $screen = get_current_screen();
    if ( ! $screen || 'site-editor' !== $screen->base || ! current_user_can( 'edit_theme_options' ) ) {
        return null;
    }
    $record = WP_Theme_JSON_Resolver::get_user_data_from_wp_global_styles( wp_get_theme(), false );
    $id = (int) ( $record['ID'] ?? 0 );
    if ( ! $id || ! current_user_can( 'edit_post', $id ) ) {
        return null;
    }
    return array(
        'id' => $id,
        'baseStyles' => wp_get_global_styles( array(), array( 'origin' => 'base' ) ),
        'basePalette' => wp_get_global_settings( array( 'color', 'palette' ), array( 'origin' => 'base' ) ),
    );
}

function uibms_reference_geometry_editor() {
    $file = get_template_directory() . '/geometry-editor.js';
    wp_enqueue_script( 'uibms-reference-geometry', get_template_directory_uri() . '/geometry-editor.js',
        array( 'wp-hooks', 'wp-element', 'wp-data', 'wp-block-editor', 'wp-components', 'wp-i18n' ), (string) filemtime( $file ), true );
    wp_add_inline_script( 'uibms-reference-geometry', 'window.UIBMSReferenceGeometryConfig=' . wp_json_encode(
        array( 'schema' => uibms_reference_geometry_schema(), 'globals' => uibms_reference_geometry_globals(),
            'colors' => uibms_reference_color_action_context( uibms_reference_color_context() ),
            'nativePreview' => uibms_reference_geometry_native_preview(),
            'contextProfiles' => uibms_reference_block_context_options(),
            'contextBlocks' => array_keys( uibms_reference_block_context_classes() ) ),
        JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT
    ) . ';', 'before' );
}
add_action( 'enqueue_block_editor_assets', 'uibms_reference_geometry_editor' );
