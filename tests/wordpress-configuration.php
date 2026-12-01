<?php
/** WP-01 pure configuration contract against the generated profile catalogue. */
define( 'ABSPATH', __DIR__ );
function add_action( ...$args ) {}
require __DIR__ . '/../extensions/wordpress/theme/appearance.php';
$schema = json_decode( file_get_contents( __DIR__ . '/../extensions/wordpress/generated/uibms-reference/appearance.json' ), true, 512, JSON_THROW_ON_ERROR );
function config_same( $actual, $expected, $name ) {
    if ( is_array( $actual ) && is_array( $expected ) ) {
        ksort( $actual );
        ksort( $expected );
    }
    if ( $actual !== $expected ) {
        throw new RuntimeException( $name . ': ' . json_encode( array( 'actual' => $actual, 'expected' => $expected ) ) );
    }
}
function config_form( $stored, $values ) {
    return array_merge( array( '_form' => '1', '_revision' => uibms_reference_appearance_revision( $stored ) ), $values );
}
$empty = array( '_version' => 1 );
$defaults = array_map( fn( $p ) => $p['default'], $schema );
config_same( uibms_reference_appearance_resolve( array(), $schema ), $defaults, 'missing profile defaults' );
config_same( uibms_reference_appearance_record( array(), $schema ), $empty, 'missing option inherits' );
$legacy = array( 'density' => 'spacious', 'shape' => 'soft', 'theme' => 'auto' );
$record = array_merge( $empty, $legacy );
config_same( uibms_reference_appearance_record( $legacy, $schema ), $record, 'legacy explicit selections including default and environment auto' );
config_same( uibms_reference_appearance_update( config_form( $legacy, array() ), $legacy, $schema ), $record, 'migrate only on save' );
config_same( uibms_reference_appearance_update( $record, $record, $schema ), $record, 'canonical double sanitation' );
config_same( uibms_reference_appearance_mode( $record, 'theme' ), 'custom', 'theme auto is a profile ID not configuration automatic' );
config_same( uibms_reference_appearance_mode( $record, 'palette' ), 'inherit', 'absence' );
$changed = uibms_reference_appearance_update( config_form( $record, array( 'palette' => 'ocean', 'density' => 'spacious', 'mode' => array( 'shape' => 'automatic' ) ) ), $record, $schema );
config_same( $changed, array( '_version' => 1, 'theme' => 'auto', 'density' => 'spacious', 'shape' => 'automatic', 'palette' => 'ocean' ), 'independent modes and changed preset' );
config_same( uibms_reference_appearance_mode( $changed, 'shape' ), 'automatic', 'automatic distinct' );
config_same( uibms_reference_appearance_resolve( $changed, $schema )['shape'], $schema['shape']['default'], 'automatic follows factory' );
$next_schema = $schema;
$next_schema['shape']['default'] = 'sharp';
config_same( uibms_reference_appearance_resolve( $record, $next_schema )['shape'], 'soft', 'explicit factory-valued selection remains pinned' );
config_same( uibms_reference_appearance_resolve( $changed, $next_schema )['shape'], 'sharp', 'automatic follows changed factory' );
config_same( uibms_reference_appearance_resolve( $empty, $next_schema )['shape'], 'sharp', 'inherit follows changed baseline' );
$pinned = uibms_reference_appearance_update( config_form( $empty, array( 'density' => $schema['density']['default'], 'mode' => array( 'density' => 'custom' ) ) ), $empty, $schema );
config_same( $pinned, array( '_version' => 1, 'density' => $schema['density']['default'] ), 'explicit same-as-factory pin' );
config_same( uibms_reference_appearance_update( config_form( $empty, $defaults ), $empty, $schema ), $empty, 'unmodified form does not materialize defaults' );
config_same( uibms_reference_appearance_update( config_form( $pinned, array( 'mode' => array( 'density' => 'inherit' ) ) ), $pinned, $schema ), $empty, 'inherit removes only explicit selection' );
$reset = $changed;
unset( $reset['density'] );
config_same( uibms_reference_appearance_update( config_form( $changed, array( 'reset_profile' => 'density', 'palette' => 'default' ) ), $changed, $schema ), $reset, 'reset ignores unrelated posted controls' );
config_same( uibms_reference_appearance_update( config_form( $changed, array( 'reset' => '1' ) ), $changed, $schema ), $empty, 'reset all supplementary settings only' );
foreach ( array(
    array( 'density' => 0 ), array( 'density' => '0' ), array( 'density' => 'spacious; color:red' ),
    array( 'density' => array() ), array( 'mode' => array( 'density' => 'invalid' ) ),
    array( 'mode' => array( 'fontSize' => 'custom' ) ), array( 'styles' => array( 'border' => 0 ) ),
    array( 'reset_profile' => 'unknown' ), array( 'reset' => '0' )
) as $invalid ) {
    config_same( uibms_reference_appearance_update( config_form( $record, $invalid ), $record, $schema ), null, 'reject malformed form input' );
}
config_same( uibms_reference_appearance_update( config_form( $legacy, array( 'density' => 'compact' ) ), $changed, $schema ), null, 'stale revision rejected' );
config_same( uibms_reference_appearance_update( array( '_version' => 99 ), $record, $schema ), null, 'unknown incoming version' );
config_same( uibms_reference_appearance_update( config_form( array( '_version' => 99 ), array( 'reset' => '1' ) ), array( '_version' => 99 ), $schema ), null, 'future stored version preserved' );
config_same( uibms_reference_appearance_resolve( array( '_version' => 99, 'density' => 'spacious' ), $schema ), $defaults, 'unknown version safe baseline' );
config_same( uibms_reference_appearance_record( array( 'density' => 0, 'styles' => array(), 'palette' => 'ocean' ), $schema ), array( '_version' => 1, 'palette' => 'ocean' ), 'malformed historical values ignored' );
echo "WP-01 configuration: version, modes, same-default pin, stale/invalid input, migration, reset and owner isolation passed.\n";
