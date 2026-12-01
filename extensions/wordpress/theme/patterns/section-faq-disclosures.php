<?php
/**
 * Title: FAQ — Native disclosures
 * Slug: uibms-reference/section-faq-disclosures
 * Categories: uibms-sections-faq
 * Description: Three keyboard-accessible native Details blocks, with no custom accordion runtime.
 * Keywords: faq, section, uibms
 */
defined( 'ABSPATH' ) || exit;
?>
<!-- wp:group {"tagName":"section","align":"full","style":{"spacing":{"padding":{"top":"calc(var(--space) * 2)","bottom":"calc(var(--space) * 2)"}}},"layout":{"type":"constrained"}} -->
<section class="wp-block-group alignfull" style="padding-top:calc(var(--space) * 2);padding-bottom:calc(var(--space) * 2)">
<!-- wp:heading -->
<h2 class="wp-block-heading"><?php esc_html_e( 'Frequently asked questions', 'uibms-reference' ); ?></h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p><?php esc_html_e( 'Provide clear answers to common questions.', 'uibms-reference' ); ?></p>
<!-- /wp:paragraph -->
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
</section>
<!-- /wp:group -->
