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

// WP-05: all preset definitions share the same strict v2 record owner.
function preset_form( $stored, $axis, $name, $values ) {
    return config_form( $stored, array( '_preset_action' => 'create:' . $axis . ':new',
        '_preset_fields' => array( $axis => array( 'new' => array( 'name' => $name, 'values' => $values ) ) ) ) );
}
$library = $empty;
$defs = array(
    'density' => array( 'space' => '1.20rem' ),
    'shape' => array( 'radius' => '0' ),
    'border' => array( 'intensity' => '65', 'subtle' => '20.5' ),
    'shadow' => array( 'scale' => '0.75' ),
    'palette' => array( 'base' => 'ocean', 'uibms-light-accent' => '#245F9E', 'uibms-light-on-accent' => '#FFFFFF' )
);
$ids = array();
foreach ( $defs as $axis => $values ) {
    $library = uibms_reference_appearance_update( preset_form( $library, $axis, 'My ' . $axis, $values ), $library, $schema );
    if ( ! is_array( $library ) ) throw new RuntimeException( 'Cannot create ' . $axis );
    $ids[ $axis ] = array_key_first( $library['_presets'][ $axis ] );
}
config_same( $library['_version'], 2, 'new library schema' );
config_same( uibms_reference_appearance_resolve( $library, $schema ), $defaults, 'new definitions are not automatically selected' );
config_same( $library['_presets']['density'][ $ids['density'] ]['values']['space'], '1.2rem', 'canonical relative length' );
config_same( $library['_presets']['shape'][ $ids['shape'] ]['values']['radius'], '0px', 'explicit length zero' );
config_same( $library['_presets']['palette'][ $ids['palette'] ]['values']['uibms-light-accent'], '#245f9e', 'native color literal' );
config_same( uibms_reference_appearance_update( $library, $library, $schema ), $library, 'canonical double sanitation v2' );
$selected = uibms_reference_appearance_update( config_form( $library, $ids ), $library, $schema );
foreach ( $ids as $axis => $id ) {
    config_same( uibms_reference_appearance_resolve( $selected, $schema )[ $axis ], $id, 'named selection' );
}
$shapeCSS = uibms_reference_preset_css( 'shape', $selected['_presets']['shape'][ $ids['shape'] ], $schema['shape'], false, array() );
if ( ! str_contains( $shapeCSS, '--radius:0px;' ) || ! str_contains( $shapeCSS, '[data-shape="sharp"]' ) ) throw new RuntimeException( 'contextual zero projection' );
$colorSchema = json_decode( file_get_contents( __DIR__ . '/../extensions/wordpress/generated/uibms-reference/colors.json' ), true, 512, JSON_THROW_ON_ERROR );
$palette = uibms_reference_custom_palette( $selected['_presets']['palette'][ $ids['palette'] ], $colorSchema );
config_same( $palette['expressions']['accent'], 'light-dark(#245f9e,' . array_column( $colorSchema['profiles']['ocean']['presets'], 'color', 'slug' )['uibms-dark-accent'] . ')', 'custom theme-origin palette' );
config_same( array_column( $palette['presets'], 'color', 'slug' )['uibms-light-accent'], '#245f9e', 'native picker matches custom baseline' );
$more = uibms_reference_appearance_update( preset_form( $selected, 'density', 'Another density', array( 'space' => '20px' ) ), $selected, $schema );
$second = array_key_last( $more['_presets']['density'] );
$moved = uibms_reference_appearance_update( config_form( $more, array( '_preset_action' => 'up:density:' . $second ) ), $more, $schema );
config_same( array_key_first( $moved['_presets']['density'] ), $second, 'keyboard-order command' );
config_same( $moved['density'], $ids['density'], 'order does not change assignment' );
$edit = config_form( $moved, array( '_preset_action' => 'edit:density:' . $ids['density'],
    '_preset_fields' => array( 'density' => array( $ids['density'] => array( 'name' => 'Renamed density', 'values' => array( 'space' => '1.4rem' ) ) ) ),
    'theme' => 'dark' ) );
$edited = uibms_reference_appearance_update( $edit, $moved, $schema );
config_same( $edited['_presets']['density'][ $ids['density'] ]['name'], 'Renamed density', 'stable id on rename' );
config_same( $edited['density'], $ids['density'], 'edit preserves selected id' );
config_same( array_key_exists( 'theme', $edited ), false, 'library command ignores unrelated draft' );
$reset = uibms_reference_appearance_update( config_form( $edited, array( 'reset' => '1' ) ), $edited, $schema );
config_same( $reset, array( '_version' => 2, '_presets' => $edited['_presets'] ), 'reset selections preserves library' );
$deleted = uibms_reference_appearance_update( config_form( $edited, array( '_preset_action' => 'delete:density:' . $ids['density'] ) ), $edited, $schema );
config_same( array_key_exists( 'density', $deleted ), false, 'delete selected returns to inherit' );
config_same( $deleted['shape'], $ids['shape'], 'independent selection remains' );
foreach ( array(
    array('density',array('space'=>'1rem; color:red')),
    array('density',array('space'=>'calc(1rem + 1px)')),
    array('density',array('space'=>'-1rem')),
    array('density',array('space'=>'999px')),
    array('shape',array('radius'=>'3em')),
    array('shadow',array('scale'=>'1e2')),
    array('border',array('intensity'=>'20','subtle'=>'30')),
    array('palette',array('base'=>'ocean','uibms-light-accent'=>'url(https://example.invalid)')),
    array('palette',array('base'=>'unknown')),
    array('palette',array('base'=>'ocean','unexpected'=>'#ffffff')),
    array('effects',array('scale'=>'1'))
) as $invalid ) {
    config_same( uibms_reference_appearance_update( preset_form( $library, $invalid[0], 'Invalid', $invalid[1] ), $library, $schema ), null, 'invalid custom definition' );
}
config_same( uibms_reference_appearance_update( preset_form( $library, 'density', 'My density', array('space'=>'1rem') ), $library, $schema ), null, 'duplicate preset name' );
config_same( uibms_reference_appearance_update( config_form( $library, array('density'=>'custom-0000000000000000') ), $library, $schema ), null, 'unknown named preset' );
$damaged = $library;
$damaged['_presets']['density'][$ids['density']]['values']['space'] = '99rem';
config_same( uibms_reference_appearance_record( $damaged, $schema ), null, 'damaged v2 fails closed' );
config_same( uibms_reference_appearance_update( config_form( $damaged, array('reset'=>'1') ), $damaged, $schema ), null, 'damaged record is preserved' );
$single = uibms_reference_appearance_update( preset_form( $empty, 'shape', 'Only shape', array('radius'=>'0px') ), $empty, $schema );
$single_id = array_key_first( $single['_presets']['shape'] );
config_same( uibms_reference_appearance_update( config_form( $single, array('_preset_action'=>'delete:shape:'.$single_id) ), $single, $schema ), $empty, 'remove final definition returns to v1' );
// WP-A01: command outputs must already be in the exact canonical order
// expected after Settings API sanitation. config_same intentionally sorts
// top-level keys; these byte/revision assertions must not do so.
$populated = uibms_reference_appearance_record( array( '_version' => 1,
    'density' => 'spacious', 'typography' => 'editorial', 'site-layout' => 'contained' ), $schema );
function exact_preset_command( $stored, $action, $fields = array() ) {
    global $schema;
    $input = config_form( $stored, array( '_preset_action' => $action, '_preset_fields' => $fields ) );
    $actual = uibms_reference_appearance_update( $input, $stored, $schema );
    if ( ! is_array( $actual ) ) throw new RuntimeException( 'Rejected valid ' . $action );
    $canonical = uibms_reference_appearance_update( $actual, $stored, $schema );
    if ( $actual !== $canonical || uibms_reference_appearance_revision( $actual ) !== uibms_reference_appearance_revision( $canonical ) ) {
        throw new RuntimeException( 'Not byte-stable after sanitation: ' . $action );
    }
    foreach ( array( 'density', 'typography', 'site-layout' ) as $axis ) {
        if ( $stored[$axis] !== $actual[$axis] ) throw new RuntimeException( 'Lost selection ' . $axis );
    }
    return $actual;
}
$populated = exact_preset_command( $populated, 'create:border:new', array( 'border' => array( 'new' => array( 'name' => 'Workspace test border', 'values' => array( 'intensity' => '65', 'subtle' => '20' ) ) ) ) );
$first_border = array_key_first( $populated['_presets']['border'] );
$populated = exact_preset_command( $populated, 'create:border:new', array( 'border' => array( 'new' => array( 'name' => 'Another border', 'values' => array( 'intensity' => '45', 'subtle' => '15' ) ) ) ) );
$second_border = array_key_last( $populated['_presets']['border'] );
$populated = exact_preset_command( $populated, 'up:border:' . $second_border );
config_same( array_key_first( $populated['_presets']['border'] ), $second_border, 'canonical reordered preset' );
$populated = exact_preset_command( $populated, 'down:border:' . $second_border );
config_same( array_key_first( $populated['_presets']['border'] ), $first_border, 'canonical restored preset order' );
$populated = exact_preset_command( $populated, 'edit:border:' . $first_border, array( 'border' => array( $first_border => array( 'name' => 'Renamed border', 'values' => array( 'intensity' => '70', 'subtle' => '20' ) ) ) ) );
config_same( $populated['_presets']['border'][$first_border]['name'], 'Renamed border', 'canonical edited preset identity' );
$populated = exact_preset_command( $populated, 'delete:border:' . $first_border );
$populated = exact_preset_command( $populated, 'delete:border:' . $second_border );
config_same( $populated, array( '_version' => 1, 'density' => 'spacious', 'typography' => 'editorial', 'site-layout' => 'contained' ), 'canonical deletion retains existing selections' );
echo "PASS WP-A01 exact canonical command serialization with populated profiles (create/edit/reorder/delete).\n";
echo "WP-05 named preset validation, v2 persistence, order, stable identity, explicit zero, native palette and independent resets passed.\n";

// Prove the existing native color role bridge still overrides custom
// theme-origin definitions and handles a reset without rewriting them.
function add_filter( ...$args ) {}
require __DIR__ . '/../extensions/wordpress/theme/colors.php';
config_same( uibms_reference_color_roles( $palette, array() ), array(), 'custom baseline without native overrides' );
config_same( uibms_reference_color_roles( $palette, array('palette'=>array(
    array('slug'=>'uibms-light-accent','color'=>'#225577'),
    array('slug'=>'uibms-dark-accent','color'=>'#225577')
)) ), array('--color-accent'=>'light-dark(#225577,#225577)'), 'native swatch overrides custom baseline' );
echo "WP-05 native color precedence on custom palette passed (PHP).\n";

 // WP-13: the same source-derived context allowlist is used by the native
 // schema, the conditional render filters and the bootstrapped editor.
function get_template_directory() {
    return __DIR__ . '/../extensions/wordpress/generated/uibms-reference';
}
require __DIR__ . '/../extensions/wordpress/theme/blocks.php';
$owners = array(
    'core/group' => 'wp-block-group', 'core/cover' => 'wp-block-cover',
    'core/columns' => 'wp-block-columns', 'core/column' => 'wp-block-column',
);
config_same( uibms_reference_block_context_classes(), $owners, 'native context owners only' );
$native_args = array( 'attributes' => array( 'anchor' => array( 'type' => 'string' ) ) );
foreach ( array_keys( $owners ) as $owner ) {
    $expected_args = $native_args;
    $expected_args['attributes']['uibmsContext'] = array( 'type' => 'object' );
    config_same( uibms_reference_block_context_schema( $native_args, $owner ), $expected_args, 'preserve native schema: ' . $owner );
}
foreach ( array( 'core/button', 'core/image', 'core/media-text', 'core/paragraph', 'example/block' ) as $owner ) {
    config_same( uibms_reference_block_context_schema( $native_args, $owner ), $native_args, 'unsupported owner remains native: ' . $owner );
}
config_same( uibms_reference_block_context_attributes( array( 'density' => 'compact', 'shape' => 'rounded', 'palette' => 'ocean' ) ),
    array( 'data-density' => 'compact', 'data-shape' => 'rounded', 'data-palette' => 'ocean' ), 'native context values' );
config_same( uibms_reference_block_context_attributes( array( 'density' => 'invalid', 'shape' => array('sharp'), 'palette' => 'ocean" onclick="alert(1)', 'site-layout' => 'default', 'unknown' => 'value' ) ),
    array(), 'untrusted context values are ignored' );
config_same( uibms_reference_block_context_attributes( null ), array(), 'absence inherits' );
echo "WP-13 exact native owner schema and profile allowlist passed (PHP).\n";


// WP-16: reuse the strict native supplementary write boundary, preserving
// IDs, library order, explicit zero and automatic/inherit modes.
require __DIR__ . '/../extensions/wordpress/theme/configuration-transfer.php';
$transfer = uibms_reference_transfer_record( $edited, $schema );
config_same( array_keys( $transfer['_presets']['density'] ), array_keys( $edited['_presets']['density'] ), 'round trip preserves reordered definition IDs' );
$json = uibms_reference_transfer_encode( $transfer, $schema );
config_same( uibms_reference_transfer_decode( $json, $schema ), $transfer, 'versioned transfer round trip' );
config_same( uibms_reference_transfer_encode( uibms_reference_transfer_decode( $json, $schema ), $schema ), $json, 'canonical transfer bytes' );
config_same( uibms_reference_transfer_record( array('density'=>'compact'), $schema ), null, 'import requires version' );
config_same( uibms_reference_transfer_record( array('density'=>'compact'), $schema, false ), array('_version'=>1,'density'=>'compact'), 'strict legacy export' );
$envelope = json_decode( $json, true, 32, JSON_THROW_ON_ERROR );
foreach ( array(
    array_merge( $envelope, array('version'=>2) ),
    array_merge( $envelope, array('format'=>'unknown') ),
    array_merge( $envelope, array('styles'=>array()) ),
    array_merge( $envelope, array('appearance'=>array('_version'=>99)) ),
    array_merge( $envelope, array('appearance'=>array('_version'=>1,'density'=>'missing')) ),
    array_merge( $envelope, array('appearance'=>array('_version'=>1,'css'=>'body{display:none}')) ),
    array_merge( $envelope, array('appearance'=>array('_version'=>1,'_presets'=>array())) ),
) as $invalid ) {
    config_same( uibms_reference_transfer_decode( json_encode( $invalid ), $schema ), null, 'reject unsupported transfer' );
}
$unsafe = $envelope;
$unsafe['appearance']['_presets']['shape'][ $ids['shape'] ]['values']['radius'] = '0px;}body{display:none';
config_same( uibms_reference_transfer_decode( json_encode( $unsafe ), $schema ), null, 'reject CSS injection through transfer' );
foreach ( array( '{', str_repeat( ' ', 131073 ), str_repeat( '[', 40 ) . str_repeat( ']', 40 ), '[]', null ) as $invalid ) {
    config_same( uibms_reference_transfer_decode( $invalid, $schema ), null, 'malformed or oversized JSON' );
}
$history = array('_version'=>1,'entries'=>array());
config_same( uibms_reference_history_next( $history, $transfer, $transfer, $schema, 1 ), $history, 'no-op records no history' );
$history = uibms_reference_history_next( $history, $empty, $transfer, $schema, 1 );
config_same( $history['entries'][0]['appearance'], $empty, 'prior defaults retained' );
$history = uibms_reference_history_next( $history, $transfer, $empty, $schema, 2 );
config_same( count( $history['entries'] ), 1, 'history excludes current and duplicate records' );
config_same( $history['entries'][0]['appearance'], $transfer, 'restore captures replaced named presets' );
config_same( uibms_reference_history_validate( $history, $schema ), $history, 'history canonical validation' );
$broken = $history;
$broken['entries'][0]['id'] = str_repeat( 'a', 64 );
config_same( uibms_reference_history_validate( $broken, $schema ), null, 'reject damaged history identity' );
config_same( uibms_reference_history_next( array('_version'=>2,'entries'=>array()), $empty, $transfer, $schema, 3 ), null, 'future history preserved' );
$prior = $empty;
for ( $i = 0; $i < 15; ++$i ) {
    $next = $transfer;
    $next['_presets']['density'][ $ids['density'] ]['values']['space'] = number_format( ( $i + 1 ) / 10, 1, '.', '' ) . 'rem';
    $next = uibms_reference_transfer_record( $next, $schema );
    if ( null === $next ) { throw new RuntimeException( 'Invalid history fixture' ); }
    $history = uibms_reference_history_next( $history, $prior, $next, $schema, 10 + $i );
    $prior = $next;
}
config_same( count( $history['entries'] ), 10, 'bounded history' );
config_same( uibms_reference_history_validate( $history, $schema ), $history, 'bounded history valid' );
$css = uibms_reference_transfer_css( $transfer );
config_same( strpos( $css, '--radius:0px;' ) !== false, true, 'explicit zero CSS export' );
config_same( strpos( $css, uibms_reference_appearance_css( false, $transfer ) ) !== false, true, 'same compiled projection' );
config_same( strpos( $css, 'body{display:none' ) === false, true, 'only validated CSS values' );
echo "WP-16 canonical transfer, strict rejection, bounded history and shared CSS projection passed (PHP).\n";

// WP-17: keep validated projection equivalent and request-local. A preview
// filter must always run; a changed option or filter result cannot reuse
// the previous normalized record.
$render_option = $transfer;
$render_override = null;
$render_filter_calls = 0;
function get_option( $key, $default = array() ) {
    global $render_option;
    return 'uibms_reference_appearance' === $key ? $render_option : $default;
}
function apply_filters( $key, $value ) {
    global $render_override, $render_filter_calls;
    ++$render_filter_calls;
    return $render_override ?? $value;
}
config_same( uibms_reference_render_record(), $transfer, 'WP-17 live record' );
config_same( uibms_reference_render_record(), $transfer, 'WP-17 repeated live record' );
$render_override = array('_version'=>1,'density'=>'spacious');
config_same( uibms_reference_appearance_values()['density'], 'spacious', 'WP-17 changed draft projection' );
$render_override = array('_version'=>99);
config_same( uibms_reference_appearance_values(), $defaults, 'WP-17 invalid draft defaults' );
$render_override = null;
$render_option = array('_version'=>1,'density'=>'compact');
config_same( uibms_reference_appearance_values()['density'], 'compact', 'WP-17 live option change after draft' );
config_same( $render_filter_calls, 5, 'WP-17 render filter always runs' );
config_same( uibms_reference_appearance_values_from_record( $transfer, $schema ), uibms_reference_appearance_resolve( $transfer, $schema ), 'WP-17 canonical projection equivalence' );
config_same( uibms_reference_appearance_css( false, $unsafe['appearance'] ), uibms_reference_appearance_css( false, $empty ), 'WP-17 invalid explicit record cannot project untrusted CSS' );

// Instrument the native catalogue boundary with distinct fixture records.
// These are call-count fixtures, not a substitute for installed WP tests.
function get_stylesheet() { return 'uibms-reference'; }
$catalogue_calls = array();
$catalogue_parses = 0;
$pattern_reads = 0;
$fixture_templates = array(
    (object) array('slug'=>'page','theme'=>'uibms-reference','content'=>'page raw','title'=>'Page'),
    (object) array('slug'=>'archive-custom','theme'=>'uibms-reference','content'=>'archive raw','title'=>'Archive'),
    (object) array('slug'=>'foreign','theme'=>'other','content'=>'foreign raw','title'=>'Foreign'),
);
function get_block_templates( $query, $type ) {
    global $catalogue_calls, $fixture_templates;
    $catalogue_calls[] = array( $query, $type );
    if ( 'wp_template_part' === $type ) {
        $area = $query['area'];
        return array(
            (object) array('slug'=>$area.'-alternate','area'=>$area,'theme'=>'uibms-reference','title'=>'Alternate'),
            (object) array('slug'=>$area,'area'=>$area,'theme'=>'uibms-reference','title'=>'Classic'),
            (object) array('slug'=>'foreign','area'=>$area,'theme'=>'other','title'=>'Foreign'),
        );
    }
    if ( isset( $query['post_type'] ) ) {
        return array( (object) array('slug'=>'custom-post','theme'=>'uibms-reference','title'=>'Post') );
    }
    return $fixture_templates;
}
function parse_blocks( $content ) {
    global $catalogue_parses;
    ++$catalogue_parses;
    return array( $content );
}
class WP_Block_Patterns_Registry {
    public static function get_instance() { return new self(); }
    public function get_all_registered() {
        global $pattern_reads;
        ++$pattern_reads;
        return array( array('name'=>'uibms-reference/post-card-classic','categories'=>array('uibms-post-cards')) );
    }
}
require __DIR__ . '/../extensions/wordpress/theme/templates.php';
$catalogue = uibms_reference_builder_catalogue();
config_same( array_keys( $catalogue['templates'] ), array('page','archive-custom'), 'WP-17 native template scope' );
config_same( $catalogue['blocks'], array('page'=>array('page raw'),'archive-custom'=>array('archive raw')), 'WP-17 shared parsed references' );
config_same( array_keys( $catalogue['parts']['header'] ), array('header','header-alternate'), 'WP-17 native header ordering' );
config_same( array_keys( $catalogue['parts']['footer'] ), array('footer','footer-alternate'), 'WP-17 native footer ordering' );
config_same( array_keys( $catalogue['post_templates'] ), array('custom-post'), 'WP-17 retain native post-type query' );
config_same( $catalogue_calls, array(array(array(),'wp_template'),array(array('area'=>'header'),'wp_template_part'),array(array('area'=>'footer'),'wp_template_part'),array(array('post_type'=>'post'),'wp_template')), 'WP-17 four distinct native template reads' );
config_same( $catalogue_parses, 2, 'WP-17 one parse per current-theme template' );
config_same( $pattern_reads, 1, 'WP-17 one pattern registry read' );
$fixture_templates[0] = (object) array('slug'=>'page','theme'=>'uibms-reference','content'=>'changed raw','title'=>'Page');
config_same( uibms_reference_builder_catalogue()['blocks']['page'], array('changed raw'), 'WP-17 fresh snapshot on new render' );
echo "WP-17 shared catalogue reads, native scope, fresh snapshot and validated appearance projection passed (PHP).\n";
