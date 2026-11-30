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
