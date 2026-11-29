<?php
// Compare maintained classifications with the exact installed core metadata.
if ( $argc !== 2 ) {
    fwrite( STDERR, "Usage: php tests/wordpress-inventory.php /path/to/wordpress\n" );
    exit( 1 );
}
$catalogue = json_decode( file_get_contents( __DIR__ . '/../extensions/wordpress/catalogue.json' ), true, 512, JSON_THROW_ON_ERROR );
$metadata = require rtrim( $argv[1], '/\\' ) . '/wp-includes/blocks/blocks-json.php';
$expected = array_keys( $catalogue['blocks'] );
$actual = array_column( $metadata, 'name' );
sort( $expected );
sort( $actual );
if ( $expected !== $actual ) {
    fwrite( STDERR, 'Unmapped installed metadata: ' . implode( ', ', array_diff( $actual, $expected ) ) . "\n" );
    fwrite( STDERR, 'Unknown catalogue entries: ' . implode( ', ', array_diff( $expected, $actual ) ) . "\n" );
    exit( 1 );
}
echo 'Verified all ' . count( $actual ) . " core block metadata entries against the installed WordPress version.\n";
