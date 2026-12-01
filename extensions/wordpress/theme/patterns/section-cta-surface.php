<?php
/**
 * Title: Call to action — Shared surface
 * Slug: uibms-reference/section-cta-surface
 * Categories: uibms-sections-cta
 * Description: A native Group using the existing shared card appearance and geometry.
 * Keywords: cta, section, uibms
 */
defined( 'ABSPATH' ) || exit;
?>
<!-- wp:group {"tagName":"section","align":"full","style":{"spacing":{"padding":{"top":"calc(var(--space) * 2)","bottom":"calc(var(--space) * 2)"}}},"layout":{"type":"constrained"}} -->
<section class="wp-block-group alignfull" style="padding-top:calc(var(--space) * 2);padding-bottom:calc(var(--space) * 2)">
<!-- wp:group {"align":"wide","layout":{"type":"default"}} -->
<div class="wp-block-group alignwide">
<!-- wp:group {"layout":{"type":"default"},"className":"card"} -->
<div class="wp-block-group card">
<!-- wp:heading -->
<h2 class="wp-block-heading"><?php esc_html_e( 'Have something in mind?', 'uibms-reference' ); ?></h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p><?php esc_html_e( 'Share your plans and agree on a useful next step.', 'uibms-reference' ); ?></p>
<!-- /wp:paragraph -->
<!-- wp:buttons {"layout":{"type":"flex","justifyContent":"left","flexWrap":"wrap"}} -->
<div class="wp-block-buttons">
<!-- wp:button -->
<div class="wp-block-button"><a class="wp-block-button__link wp-element-button" href="#contact"><?php esc_html_e( 'Contact us', 'uibms-reference' ); ?></a></div>
<!-- /wp:button -->
</div>
<!-- /wp:buttons -->
</div>
<!-- /wp:group -->
</div>
<!-- /wp:group -->
</section>
<!-- /wp:group -->
