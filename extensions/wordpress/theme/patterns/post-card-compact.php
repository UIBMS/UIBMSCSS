<?php
/**
 * Title: Post card — Compact
 * Slug: uibms-reference/post-card-compact
 * Categories: uibms-post-cards
 * Description: A text-first native repeating article without image or excerpt. Insert inside a Post Template.
 * Keywords: post card, query loop, article
 */
defined( 'ABSPATH' ) || exit;
?>
<!-- wp:group {"tagName":"article","className":"card","layout":{"type":"default"}} -->
<article class="wp-block-group card">
<!-- wp:post-title {"level":2,"isLink":true} /-->
<!-- wp:post-terms {"term":"category"} /-->
<!-- wp:group {"layout":{"type":"flex","orientation":"horizontal","flexWrap":"wrap"}} -->
<div class="wp-block-group">
<!-- wp:post-author-name /-->
<!-- wp:post-date /-->
</div>
<!-- /wp:group -->
<!-- wp:read-more /-->
</article>
<!-- /wp:group -->
