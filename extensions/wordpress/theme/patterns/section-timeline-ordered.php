<?php
/**
 * Title: Timeline — Ordered process
 * Slug: uibms-reference/section-timeline-ordered
 * Categories: uibms-sections-timeline
 * Description: A semantic ordered list of project stages.
 * Keywords: timeline, section, uibms
 */
defined( 'ABSPATH' ) || exit;
?>
<!-- wp:group {"tagName":"section","align":"full","style":{"spacing":{"padding":{"top":"calc(var(--space) * 2)","bottom":"calc(var(--space) * 2)"}}},"layout":{"type":"constrained"}} -->
<section class="wp-block-group alignfull" style="padding-top:calc(var(--space) * 2);padding-bottom:calc(var(--space) * 2)">
<!-- wp:heading -->
<h2 class="wp-block-heading"><?php esc_html_e( 'How the process works', 'uibms-reference' ); ?></h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p><?php esc_html_e( 'Adapt the steps to match the actual experience you provide.', 'uibms-reference' ); ?></p>
<!-- /wp:paragraph -->
<!-- wp:list {"ordered":true} -->
<ol class="wp-block-list">
<!-- wp:list-item -->
<li><?php esc_html_e( 'Discovery — understand the requirements and agree on priorities.', 'uibms-reference' ); ?></li>
<!-- /wp:list-item -->
<!-- wp:list-item -->
<li><?php esc_html_e( 'Planning — define the scope, schedule and responsibilities.', 'uibms-reference' ); ?></li>
<!-- /wp:list-item -->
<!-- wp:list-item -->
<li><?php esc_html_e( 'Delivery — complete the agreed work and share progress.', 'uibms-reference' ); ?></li>
<!-- /wp:list-item -->
<!-- wp:list-item -->
<li><?php esc_html_e( 'Review — evaluate the outcome and plan any further support.', 'uibms-reference' ); ?></li>
<!-- /wp:list-item -->
</ol>
<!-- /wp:list -->
</section>
<!-- /wp:group -->
