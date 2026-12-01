<?php
/**
 * Title: Text — Editorial section
 * Slug: uibms-reference/section-text-editorial
 * Categories: uibms-sections-text
 * Description: A readable native text composition with a heading, body and list.
 * Keywords: text, section, uibms
 */
defined( 'ABSPATH' ) || exit;
?>
<!-- wp:group {"tagName":"section","align":"full","style":{"spacing":{"padding":{"top":"calc(var(--space) * 2)","bottom":"calc(var(--space) * 2)"}}},"layout":{"type":"constrained"}} -->
<section class="wp-block-group alignfull" style="padding-top:calc(var(--space) * 2);padding-bottom:calc(var(--space) * 2)">
<!-- wp:heading -->
<h2 class="wp-block-heading"><?php esc_html_e( 'An important idea', 'uibms-reference' ); ?></h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p><?php esc_html_e( 'Use this section for a longer explanation, an editorial introduction or a statement of purpose. Keep the writing clear and make the relationship between paragraphs easy to follow.', 'uibms-reference' ); ?></p>
<!-- /wp:paragraph -->
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading"><?php esc_html_e( 'Key points', 'uibms-reference' ); ?></h3>
<!-- /wp:heading -->
<!-- wp:list -->
<ul class="wp-block-list">
<!-- wp:list-item -->
<li><?php esc_html_e( 'Introduce the central idea.', 'uibms-reference' ); ?></li>
<!-- /wp:list-item -->
<!-- wp:list-item -->
<li><?php esc_html_e( 'Explain the supporting details.', 'uibms-reference' ); ?></li>
<!-- /wp:list-item -->
<!-- wp:list-item -->
<li><?php esc_html_e( 'Describe the next step or conclusion.', 'uibms-reference' ); ?></li>
<!-- /wp:list-item -->
</ul>
<!-- /wp:list -->
<!-- wp:paragraph -->
<p><?php esc_html_e( 'Replace this example text with your own content.', 'uibms-reference' ); ?></p>
<!-- /wp:paragraph -->
</section>
<!-- /wp:group -->
