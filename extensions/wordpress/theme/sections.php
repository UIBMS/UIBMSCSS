<?php
/**
 * Discoverable native Group variations, not custom saved block types.
 *
 * The outer alignment and inner layout are independent WordPress inputs.
 * No frontend renderer, CSS width override, JavaScript or stored option.
 */
defined( 'ABSPATH' ) || exit;

function uibms_reference_section_variations( $variations, $block_type ) {
    if ( 'core/group' !== $block_type->name ) {
        return $variations;
    }

    $variations[] = array(
        'name'        => 'uibms-section',
        'title'       => __( 'UIBMS Section', 'uibms-reference' ),
        'description' => __( 'A full-width section with content on the native editorial rail. Change its background, padding, gap, or content and wide widths using the ordinary Group controls.', 'uibms-reference' ),
        'keywords'    => array( 'section', 'full width', 'hero', 'landing page' ),
        'scope'       => array( 'inserter' ),
        'attributes'  => array(
            'align'   => 'full',
            'tagName' => 'section',
            'layout'  => array( 'type' => 'constrained' ),
        ),
        'innerBlocks' => array(
            array( 'core/heading', array( 'level' => 2, 'content' => __( 'Section heading', 'uibms-reference' ) ) ),
            array( 'core/paragraph', array( 'content' => __( 'Add your section content here.', 'uibms-reference' ) ) ),
        ),
    );
    $variations[] = array(
        'name'        => 'uibms-full-width-container',
        'title'       => __( 'UIBMS Full-width Container', 'uibms-reference' ),
        'description' => __( 'An edge-to-edge native Group for media and custom layouts. Its children use the available width; add native padding or a constrained Group for text.', 'uibms-reference' ),
        'keywords'    => array( 'container', 'full width', 'edge to edge', 'media' ),
        'scope'       => array( 'inserter' ),
        'attributes'  => array(
            'align'  => 'full',
            'layout' => array( 'type' => 'default' ),
        ),
        'innerBlocks' => array(
            array( 'core/paragraph', array( 'content' => __( 'Add your full-width content here.', 'uibms-reference' ) ) ),
        ),
    );
    return $variations;
}
add_filter( 'get_block_type_variations', 'uibms_reference_section_variations', 10, 2 );
