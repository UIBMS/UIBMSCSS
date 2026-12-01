<?php
/**
 * Title: Navigation — Site identity and links
 * Slug: uibms-reference/section-navigation-starter
 * Categories: uibms-sections-navigation
 * Description: A native Site Title and Navigation starter with editable placeholder links.
 * Keywords: navigation, section, uibms
 */
defined( 'ABSPATH' ) || exit;
?>
<!-- wp:group {"tagName":"section","align":"full","style":{"spacing":{"padding":{"top":"calc(var(--space) * 2)","bottom":"calc(var(--space) * 2)"}}},"layout":{"type":"constrained"}} -->
<section class="wp-block-group alignfull" style="padding-top:calc(var(--space) * 2);padding-bottom:calc(var(--space) * 2)">
<!-- wp:group {"align":"wide","layout":{"type":"flex","justifyContent":"space-between","flexWrap":"wrap"}} -->
<div class="wp-block-group alignwide">
<!-- wp:site-title {"level":0} /-->
<!-- wp:navigation {"overlayMenu":"never","layout":{"type":"flex","orientation":"horizontal","flexWrap":"wrap"}} -->
<!-- wp:navigation-link <?php echo serialize_block_attributes( array( 'label' => __( 'Home', 'uibms-reference' ), 'url' => '/', 'kind' => 'custom' ) ); ?> /-->
<!-- wp:navigation-link <?php echo serialize_block_attributes( array( 'label' => __( 'About', 'uibms-reference' ), 'url' => '#about', 'kind' => 'custom' ) ); ?> /-->
<!-- wp:navigation-link <?php echo serialize_block_attributes( array( 'label' => __( 'Articles', 'uibms-reference' ), 'url' => '#articles', 'kind' => 'custom' ) ); ?> /-->
<!-- wp:navigation-link <?php echo serialize_block_attributes( array( 'label' => __( 'Contact', 'uibms-reference' ), 'url' => '#contact', 'kind' => 'custom' ) ); ?> /-->
<!-- /wp:navigation -->
</div>
<!-- /wp:group -->
</section>
<!-- /wp:group -->
