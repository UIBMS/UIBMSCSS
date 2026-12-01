<?php
/**
 * Title: Post card — Classic
 * Slug: uibms-reference/post-card-classic
 * Categories: uibms-post-cards
 * Description: Native repeating article with featured image, category, linked title, author, publication date, excerpt and Read More. Insert inside a Post Template.
 * Keywords: post card, query loop, article
 */
defined( 'ABSPATH' ) || exit;
?>
<!-- wp:group {"tagName":"article","className":"card","layout":{"type":"default"}} -->
<article class="wp-block-group card">
<!-- wp:post-featured-image {"aspectRatio":"16/9","scale":"cover","sizeSlug":"large"} /-->
<!-- wp:post-terms {"term":"category"} /-->
<!-- wp:post-title {"level":2,"isLink":true} /-->
<!-- wp:group {"layout":{"type":"flex","orientation":"horizontal","flexWrap":"wrap"}} -->
<div class="wp-block-group">
<!-- wp:post-author-name /-->
<!-- wp:post-date /-->
</div>
<!-- /wp:group -->
<!-- wp:post-excerpt {"moreText":""} /-->
<!-- wp:read-more /-->
</article>
<!-- /wp:group -->
