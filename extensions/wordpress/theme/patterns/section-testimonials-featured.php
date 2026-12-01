<?php
/**
 * Title: Testimonials — Featured quotation
 * Slug: uibms-reference/section-testimonials-featured
 * Categories: uibms-sections-testimonials
 * Description: One native quote with an explicit example attribution.
 * Keywords: testimonials, section, uibms
 */
defined( 'ABSPATH' ) || exit;
?>
<!-- wp:group {"tagName":"section","align":"full","style":{"spacing":{"padding":{"top":"calc(var(--space) * 2)","bottom":"calc(var(--space) * 2)"}}},"layout":{"type":"constrained"}} -->
<section class="wp-block-group alignfull" style="padding-top:calc(var(--space) * 2);padding-bottom:calc(var(--space) * 2)">
<!-- wp:heading -->
<h2 class="wp-block-heading"><?php esc_html_e( 'In their own words', 'uibms-reference' ); ?></h2>
<!-- /wp:heading -->
<!-- wp:quote -->
<blockquote class="wp-block-quote">
<!-- wp:paragraph -->
<p><?php esc_html_e( 'Add a short, specific quotation about the experience of working with you.', 'uibms-reference' ); ?></p>
<!-- /wp:paragraph -->
<cite><?php esc_html_e( 'Example testimonial — replace with approved client feedback', 'uibms-reference' ); ?></cite>
</blockquote>
<!-- /wp:quote -->
<!-- wp:paragraph -->
<p><?php esc_html_e( 'Use published feedback only with the appropriate permission.', 'uibms-reference' ); ?></p>
<!-- /wp:paragraph -->
</section>
<!-- /wp:group -->
