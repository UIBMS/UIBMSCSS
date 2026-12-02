<?php
/**
 * Reference integration only. Native WordPress block behavior and styles
 * remain registered; UIBMS is the visual baseline, not a replacement editor.
 */
defined( 'ABSPATH' ) || exit;
require_once __DIR__ . '/appearance.php';
require_once __DIR__ . '/blocks.php';
require_once __DIR__ . '/colors.php';
require_once __DIR__ . '/geometry.php';
require_once __DIR__ . '/sections.php';
require_once __DIR__ . '/headers.php';
require_once __DIR__ . '/footers.php';
require_once __DIR__ . '/templates.php';
require_once __DIR__ . '/post-cards.php';
require_once __DIR__ . '/archives.php';
require_once __DIR__ . '/single-posts.php';
require_once __DIR__ . '/section-library.php';
require_once __DIR__ . '/page-library.php';
require_once __DIR__ . '/configuration-transfer.php';

function uibms_reference_enqueue_css() {
    // enqueue_block_assets also reaches the parent editor document. Use
    // canvas-scoped output there, not a global CSS reset.
    $editor = is_admin();
    $core = $editor ? 'uibms.editor.min.css' : 'uibms.min.css';
    $adapter = $editor ? 'uibms.wordpress.editor.min.css' : 'uibms.wordpress.min.css';
    $layout = $editor ? 'uibms.wordpress.layout.editor.min.css' : 'uibms.wordpress.layout.min.css';
    $directory = get_theme_file_path( 'assets/css/' );
    if ( ! is_readable( $directory . $core ) || ! is_readable( $directory . $adapter ) || ! is_readable( $directory . $layout ) ) {
        return;
    }
    wp_enqueue_style(
        'uibms-reference-core',
        get_theme_file_uri( 'assets/css/' . $core ),
        array(),
        (string) filemtime( $directory . $core )
    );
    wp_add_inline_style( 'uibms-reference-core', uibms_reference_appearance_css( $editor ) . uibms_reference_color_css( $editor ) );
    wp_enqueue_style(
        'uibms-reference-wordpress',
        get_theme_file_uri( 'assets/css/' . $adapter ),
        array( 'uibms-reference-core' ),
        (string) filemtime( $directory . $adapter )
    );
    wp_enqueue_style(
        'uibms-reference-layout',
        get_theme_file_uri( 'assets/css/' . $layout ),
        array( 'uibms-reference-wordpress' ),
        (string) filemtime( $directory . $layout )
    );
}
add_action( 'enqueue_block_assets', 'uibms_reference_enqueue_css' );
