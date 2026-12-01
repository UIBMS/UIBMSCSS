<?php
/**
 * Title: About — A personal note
 * Slug: uibms-reference/section-about-note
 * Categories: uibms-sections-about
 * Description: A quiet editorial introduction with a quotation and signature placeholder.
 * Keywords: about, section, uibms
 */
defined( 'ABSPATH' ) || exit;
?>
<!-- wp:group {"tagName":"section","align":"full","style":{"spacing":{"padding":{"top":"calc(var(--space) * 2)","bottom":"calc(var(--space) * 2)"}}},"layout":{"type":"constrained"}} -->
<section class="wp-block-group alignfull" style="padding-top:calc(var(--space) * 2);padding-bottom:calc(var(--space) * 2)">
<!-- wp:heading -->
<h2 class="wp-block-heading"><?php esc_html_e( 'A note from our founder', 'uibms-reference' ); ?></h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p><?php esc_html_e( 'Use this space to speak directly to your audience. Explain the motivation for the work in your own words.', 'uibms-reference' ); ?></p>
<!-- /wp:paragraph -->
<!-- wp:quote -->
<blockquote class="wp-block-quote">
<!-- wp:paragraph -->
<p><?php esc_html_e( 'Add a personal statement that expresses your purpose and the kind of relationships you want to build.', 'uibms-reference' ); ?></p>
<!-- /wp:paragraph -->
<cite><?php esc_html_e( 'Founder name — replace with your own words', 'uibms-reference' ); ?></cite>
</blockquote>
<!-- /wp:quote -->
<!-- wp:buttons {"layout":{"type":"flex","justifyContent":"left","flexWrap":"wrap"}} -->
<div class="wp-block-buttons">
<!-- wp:button {"className":"is-style-outline"} -->
<div class="wp-block-button is-style-outline"><a class="wp-block-button__link wp-element-button" href="#contact"><?php esc_html_e( 'Learn more', 'uibms-reference' ); ?></a></div>
<!-- /wp:button -->
</div>
<!-- /wp:buttons -->
</section>
<!-- /wp:group -->
