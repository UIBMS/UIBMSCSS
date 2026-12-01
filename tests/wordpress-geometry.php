<?php
// Pure normalization test; no WordPress server needed.
define( 'ABSPATH', __DIR__ );
function add_filter( ...$args ) {}
function add_action( ...$args ) {}
require __DIR__ . '/../extensions/wordpress/theme/geometry.php';
$schema = json_decode( file_get_contents( __DIR__ . '/../extensions/wordpress/generated/uibms-reference/geometry.json' ), true, 512, JSON_THROW_ON_ERROR );
$fixtures = json_decode( file_get_contents( __DIR__ . '/wordpress-geometry-fixtures.json' ), true, 512, JSON_THROW_ON_ERROR );
foreach ( $fixtures as $f ) {
    $expected = array();
    foreach ( $f['expected'] as $k => $v ) {
        $expected[$k] = '$' === $v[0] ? $schema[substr($v,1)] : $v;
    }
    $actual = uibms_reference_geometry_plan( $f['block'], $f['attrs'] ?? array(), $f['children'] ?? array(), $f['global'] ?? array(), $schema );
    if ( $actual !== $expected ) {
        throw new RuntimeException( $f['name'] . ': ' . json_encode(array('actual'=>$actual,'expected'=>$expected)) );
    }
}
foreach ( array( '-1px', '20%', 'calc(2rem + 4px)', array(), null ) as $v ) {
    if ( null !== uibms_reference_geometry_length( $v ) ) {
        throw new RuntimeException( 'Unsupported geometry length accepted' );
    }
}
echo count($fixtures) . " native geometry input cases passed (PHP).\n";

$layout_text = array( array( 'name' => 'core/paragraph' ) );
$layout_child = array( array( 'name' => 'core/group' ) );
$frame_attrs = array( 'style' => array( 'border' => array( 'radius' => '64px', 'width' => '2px', 'style' => 'solid' ) ) );
$frame = uibms_reference_geometry_hierarchy( 'core/group', $frame_attrs, $layout_child, array(), $schema );
function hierarchy_assert( $condition, $message ) {
    if ( ! $condition ) { throw new RuntimeException( $message ); }
}
hierarchy_assert( $frame['plan']['padding-inline'] === $schema['surfaceInset'], 'structural inset' );
hierarchy_assert( $frame['plan']['--_uibms-wp-context-radius-0'] === $schema['imageRadius'], 'source inset formula' );
$context = array( 'radius' => 'var(--_uibms-wp-context-radius-0)', 'depth' => 1 );
hierarchy_assert( $frame['next'] === $context, 'parent context' );
for ( $i = 0; $i < 32; $i++ ) {
    $wrapper = uibms_reference_geometry_hierarchy( 'core/group', array(), $layout_child, array(), $schema, $context );
    hierarchy_assert( array() === $wrapper['plan'] && $wrapper['next'] === $context, 'transparent wrapper' );
}
$leaf = uibms_reference_geometry_hierarchy( 'core/column', array(), $layout_text, array(), $schema, $context );
hierarchy_assert( $leaf['plan']['border-radius'] === $context['radius'] && $leaf['next']['depth'] === 2, 'leaf radius' );
hierarchy_assert( $leaf['plan']['padding-inline-start'] === $schema['groupRail'], 'text rail' );
$zero = uibms_reference_geometry_hierarchy( 'core/column', array( 'style' => array( 'spacing' => array( 'padding' => 0 ) ) ), $layout_text, array(), $schema, $context );
hierarchy_assert( '0px' === $zero['plan']['--_uibms-wp-frame-inset'] && ! isset( $zero['plan']['padding-inline-start'] ), 'zero padding remains native' );
$zero_radius = uibms_reference_geometry_hierarchy( 'core/column', array( 'style' => array( 'border' => array( 'radius' => 0 ) ) ), $layout_text, array(), $schema, $context );
hierarchy_assert( '0px' === $zero_radius['plan']['--_uibms-wp-frame-radius'], 'zero radius remains native' );
$frame_attrs['style']['color'] = array( 'background' => 'transparent' );
hierarchy_assert( $frame === uibms_reference_geometry_hierarchy( 'core/group', $frame_attrs, $layout_child, array(), $schema ), 'decoration cannot change context' );
$root = uibms_reference_geometry_hierarchy( 'core/group', array(), $layout_child, array(), $schema );
hierarchy_assert( $root['next'] === array( 'radius' => $schema['surfaceRadius'], 'depth' => 0 ), 'default context' );
echo "Recursive geometry: native owners, transparent wrappers, zero overrides and default context passed (PHP).\n";

$deep = $frame['next'];
for ( $i = 0; $i < 32; $i++ ) {
    $owner = uibms_reference_geometry_hierarchy( 'core/group', $frame_attrs, $layout_child, array(), $schema, $deep );
    hierarchy_assert( $owner['next']['depth'] === $deep['depth'] + 1, 'recursive owner depth' );
    hierarchy_assert( $owner['plan']['--_uibms-wp-context-radius-' . $deep['depth']] === $schema['imageRadius'], 'recursive owner formula' );
    $deep = $owner['next'];
}
$cover = uibms_reference_geometry_hierarchy( 'core/cover', $frame_attrs, $layout_text, array(), $schema, $frame['next'] );
hierarchy_assert( $cover['plan']['padding-inline-start'] === $schema['groupRail'], 'Cover contextual content rail' );
$media_text = uibms_reference_geometry_hierarchy( 'core/media-text', $frame_attrs, $layout_text, array(), $schema, $frame['next'] );
hierarchy_assert( $media_text['plan']['--_uibms-wp-media-text-rail'] === $schema['groupRail'] && ! isset( $media_text['plan']['padding-inline-start'] ), 'Media/Text independent content rail' );
$frame_attrs['style']['spacing'] = array( 'padding' => 0 );
$manual_media = uibms_reference_geometry_hierarchy( 'core/media-text', $frame_attrs, $layout_text, array(), $schema, $frame['next'] );
hierarchy_assert( ! isset( $manual_media['plan']['--_uibms-wp-media-text-rail'] ), 'Media/Text manual native spacing' );
echo "Recursive owner depth, Cover and Media/Text content rails passed (PHP).\n";
