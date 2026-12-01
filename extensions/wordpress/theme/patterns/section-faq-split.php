<?php
/**
 * Title: FAQ — Introduction and questions
 * Slug: uibms-reference/section-faq-split
 * Categories: uibms-sections-faq
 * Description: A short introduction beside independently expandable native Details blocks.
 * Keywords: faq, section, uibms
 */
defined( 'ABSPATH' ) || exit;
?>
<!-- wp:group {"tagName":"section","align":"full","style":{"spacing":{"padding":{"top":"calc(var(--space) * 2)","bottom":"calc(var(--space) * 2)"}}},"layout":{"type":"constrained"}} -->
<section class="wp-block-group alignfull" style="padding-top:calc(var(--space) * 2);padding-bottom:calc(var(--space) * 2)">
<!-- wp:columns {"align":"wide","verticalAlignment":"top"} -->
<div class="wp-block-columns alignwide are-vertically-aligned-top">
<!-- wp:column -->
<div class="wp-block-column">
<!-- wp:heading -->
<h2 class="wp-block-heading"><?php esc_html_e( 'Questions before you begin?', 'uibms-reference' ); ?></h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p><?php esc_html_e( 'Use this section to answer practical questions. Add a contact action for anything not covered.', 'uibms-reference' ); ?></p>
<!-- /wp:paragraph -->
<!-- wp:buttons {"layout":{"type":"flex","justifyContent":"left","flexWrap":"wrap"}} -->
<div class="wp-block-buttons">
<!-- wp:button {"className":"is-style-outline"} -->
<div class="wp-block-button is-style-outline"><a class="wp-block-button__link wp-element-button" href="#contact"><?php esc_html_e( 'Ask a question', 'uibms-reference' ); ?></a></div>
<!-- /wp:button -->
</div>
<!-- /wp:buttons -->
</div>
<!-- /wp:column -->
<!-- wp:column -->
<div class="wp-block-column">
<!-- wp:details -->
<details class="wp-block-details"><summary><?php esc_html_e( 'How do we get started?', 'uibms-reference' ); ?></summary>
<!-- wp:paragraph -->
<p><?php esc_html_e( 'Explain the first step, what information you need and how you respond.', 'uibms-reference' ); ?></p>
<!-- /wp:paragraph -->
</details>
<!-- /wp:details -->
<!-- wp:details -->
<details class="wp-block-details"><summary><?php esc_html_e( 'What does the process involve?', 'uibms-reference' ); ?></summary>
<!-- wp:paragraph -->
<p><?php esc_html_e( 'Describe the main stages and how decisions are made.', 'uibms-reference' ); ?></p>
<!-- /wp:paragraph -->
</details>
<!-- /wp:details -->
<!-- wp:details -->
<details class="wp-block-details"><summary><?php esc_html_e( 'What happens after completion?', 'uibms-reference' ); ?></summary>
<!-- wp:paragraph -->
<p><?php esc_html_e( 'Explain the available support and next steps.', 'uibms-reference' ); ?></p>
<!-- /wp:paragraph -->
</details>
<!-- /wp:details -->
</div>
<!-- /wp:column -->
</div>
<!-- /wp:columns -->
</section>
<!-- /wp:group -->
