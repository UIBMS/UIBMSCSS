<?php
/**
 * Title: Testimonials — Two quotations
 * Slug: uibms-reference/section-testimonials-pair
 * Categories: uibms-sections-testimonials
 * Description: Two independent native quote cards with clearly identified placeholder attribution.
 * Keywords: testimonials, section, uibms
 */
defined( 'ABSPATH' ) || exit;
?>
<!-- wp:group {"tagName":"section","align":"full","style":{"spacing":{"padding":{"top":"calc(var(--space) * 2)","bottom":"calc(var(--space) * 2)"}}},"layout":{"type":"constrained"}} -->
<section class="wp-block-group alignfull" style="padding-top:calc(var(--space) * 2);padding-bottom:calc(var(--space) * 2)">
<!-- wp:heading -->
<h2 class="wp-block-heading"><?php esc_html_e( 'Client perspectives', 'uibms-reference' ); ?></h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p><?php esc_html_e( 'Replace these sample quotation prompts with approved feedback.', 'uibms-reference' ); ?></p>
<!-- /wp:paragraph -->
<!-- wp:group {"align":"wide","layout":{"type":"grid","minimumColumnWidth":"24rem"}} -->
<div class="wp-block-group alignwide">
<!-- wp:group {"layout":{"type":"default"},"className":"card"} -->
<div class="wp-block-group card">
<!-- wp:quote -->
<blockquote class="wp-block-quote">
<!-- wp:paragraph -->
<p><?php esc_html_e( 'Describe what the client appreciated about the process.', 'uibms-reference' ); ?></p>
<!-- /wp:paragraph -->
<cite><?php esc_html_e( 'Client name — approved attribution', 'uibms-reference' ); ?></cite>
</blockquote>
<!-- /wp:quote -->
</div>
<!-- /wp:group -->
<!-- wp:group {"layout":{"type":"default"},"className":"card"} -->
<div class="wp-block-group card">
<!-- wp:quote -->
<blockquote class="wp-block-quote">
<!-- wp:paragraph -->
<p><?php esc_html_e( 'Describe the difference the completed work made for the client.', 'uibms-reference' ); ?></p>
<!-- /wp:paragraph -->
<cite><?php esc_html_e( 'Client name — approved attribution', 'uibms-reference' ); ?></cite>
</blockquote>
<!-- /wp:quote -->
</div>
<!-- /wp:group -->
</div>
<!-- /wp:group -->
</section>
<!-- /wp:group -->
