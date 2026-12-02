<?php
/**
 * Title: Post — Navigation and discussion
 * Slug: uibms-reference/single-post-discussion
 * Categories: uibms-single-posts
 * Description: Native adjacent article navigation and comments.
 */
defined( 'ABSPATH' ) || exit;
?>
<!-- wp:group <?php echo serialize_block_attributes( array( 'tagName' => 'nav', 'metadata' => array( 'name' => __( 'Adjacent articles', 'uibms-reference' ) ), 'ariaLabel' => __( 'Adjacent articles', 'uibms-reference' ), 'layout' => array( 'type' => 'flex', 'justifyContent' => 'space-between', 'flexWrap' => 'wrap' ) ) ); ?> -->
<nav class="wp-block-group" aria-label="<?php esc_attr_e( 'Adjacent articles', 'uibms-reference' ); ?>">
<!-- wp:post-navigation-link {"type":"previous","showTitle":true,"linkLabel":true} /-->
<!-- wp:post-navigation-link {"type":"next","showTitle":true,"linkLabel":true} /-->
</nav>
<!-- /wp:group -->
<!-- wp:comments {"tagName":"section"} -->
<section class="wp-block-comments">
<!-- wp:comments-title {"level":2,"showPostTitle":false,"showCommentsCount":true} /-->
<!-- wp:comment-template -->
<!-- wp:comment-author-name /-->
<!-- wp:comment-date /-->
<!-- wp:comment-content /-->
<!-- wp:comment-reply-link /-->
<!-- /wp:comment-template -->
<!-- wp:comments-pagination -->
<!-- wp:comments-pagination-previous /-->
<!-- wp:comments-pagination-numbers /-->
<!-- wp:comments-pagination-next /-->
<!-- /wp:comments-pagination -->
<!-- wp:post-comments-form /-->
</section>
<!-- /wp:comments -->
