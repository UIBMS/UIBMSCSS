<?php
/**
 * Title: Navigation — Section links
 * Slug: uibms-reference/section-navigation-sections
 * Categories: uibms-sections-navigation
 * Description: A native navigation block with editable sample section anchors.
 * Keywords: navigation, section, uibms
 */
defined( 'ABSPATH' ) || exit;
?>
<!-- wp:group {"tagName":"section","align":"full","style":{"spacing":{"padding":{"top":"calc(var(--space) * 2)","bottom":"calc(var(--space) * 2)"}}},"layout":{"type":"constrained"}} -->
<section class="wp-block-group alignfull" style="padding-top:calc(var(--space) * 2);padding-bottom:calc(var(--space) * 2)">
<!-- wp:heading -->
<h2 class="wp-block-heading"><?php esc_html_e( 'Explore this page', 'uibms-reference' ); ?></h2>
<!-- /wp:heading -->
<!-- wp:navigation {"overlayMenu":"never","layout":{"type":"flex","orientation":"horizontal","flexWrap":"wrap"}} -->
<!-- wp:navigation-link <?php echo serialize_block_attributes( array( 'label' => __( 'About', 'uibms-reference' ), 'url' => '#about', 'kind' => 'custom' ) ); ?> /-->
<!-- wp:navigation-link <?php echo serialize_block_attributes( array( 'label' => __( 'Services', 'uibms-reference' ), 'url' => '#services', 'kind' => 'custom' ) ); ?> /-->
<!-- wp:navigation-link <?php echo serialize_block_attributes( array( 'label' => __( 'Work', 'uibms-reference' ), 'url' => '#work', 'kind' => 'custom' ) ); ?> /-->
<!-- wp:navigation-link <?php echo serialize_block_attributes( array( 'label' => __( 'Contact', 'uibms-reference' ), 'url' => '#contact', 'kind' => 'custom' ) ); ?> /-->
<!-- /wp:navigation -->
</section>
<!-- /wp:group -->
