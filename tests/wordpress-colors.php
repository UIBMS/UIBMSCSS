<?php
define( 'ABSPATH', __DIR__ );
function add_filter( ...$args ) {}
require __DIR__ . '/../extensions/wordpress/theme/colors.php';
$schema = json_decode( file_get_contents( __DIR__ . '/../extensions/wordpress/generated/uibms-reference/colors.json' ), true, 512, JSON_THROW_ON_ERROR );
$fixtures = json_decode( file_get_contents( __DIR__ . '/wordpress-colors-fixtures.json' ), true, 512, JSON_THROW_ON_ERROR );
function same( $actual, $expected, $name ) {
    if ( $actual !== $expected ) {
        throw new RuntimeException( $name . ': ' . json_encode( array( 'actual' => $actual, 'expected' => $expected ) ) );
    }
}
foreach ( $fixtures as $f ) {
    $expected = array();
    foreach ( $f['expected'] as $k => $v ) {
        $expected[$k] = '$' === $v[0] ? $schema['states'][substr($v,1)] : $v;
    }
    $config = array_merge( array('presets'=>$f['presets'] ?? array(),'states'=>$schema['states']), $f['config'] ?? array() );
    same( uibms_reference_color_action_plan( $f['attrs'] ?? array(), $config ), $expected, $f['name'] );
}
same( uibms_reference_color_literal('#AbC'), '#abc', 'hex normalization' );
same( uibms_reference_color_literal('#aabbccff',true), '#aabbccff', 'opaque alpha hex' );
same( uibms_reference_color_literal('#aabbcc80',true), null, 'nonopaque hex' );
same( uibms_reference_color_literal('transparent',true), null, 'nonopaque keyword' );
same( uibms_reference_color_value('var:preset|color|custom-blue',array('custom-blue'=>'#123456'),true), 'var(--wp--preset--color--custom-blue)', 'preset reference' );
foreach ( array( 'red; color:blue', 'url(https://example.invalid)', 'var(--other)', 'rgb(1 2 3);}', array(), null ) as $v ) {
    same( uibms_reference_color_literal($v), null, 'unsafe literal' );
}
$profile=$schema['profiles']['natural'];
same( uibms_reference_color_roles($profile,array()), array(), 'unmodified source is untouched' );
$ctx=array('palette'=>array(array('slug'=>'uibms-light-accent','color'=>'#245f9e')));
same( uibms_reference_color_roles($profile,$ctx), array('--color-accent'=>'light-dark(#245f9e,'.$profile['expressions']['accent'].')'), 'partial scheme inherits source' );
$ctx['palette'][]=array('slug'=>'uibms-dark-accent','color'=>'#224466');
$ctx['palette'][]=array('slug'=>'custom-independent','color'=>'#445566');
same( uibms_reference_color_roles($profile,$ctx), array('--color-accent'=>'light-dark(#245f9e,#224466)'), 'paired override; unrelated swatch stays independent' );
$ctx['presets']=array('custom-independent'=>'#445566');
$ctx['userStyles']=array('color'=>array('text'=>'var(--wp--preset--color--custom-independent)'),'elements'=>array('link'=>array('color'=>array('text'=>'#235678'))));
same( uibms_reference_color_roles($profile,$ctx), array('--color-accent'=>'light-dark(#245f9e,#224466)','--color-text'=>'var(--wp--preset--color--custom-independent)','--color-link'=>'#235678'), 'native direct styles override roles' );
echo count($fixtures) . " native action color input cases and semantic role precedence passed (PHP).\n";
