<?php
/**
 * Title: Post — Editorial heading
 * Slug: uibms-reference/single-post-heading
 * Categories: uibms-single-posts
 * Description: Native post title, categories, author and publication date.
 */
defined( 'ABSPATH' ) || exit;
?>
<!-- wp:group <?php echo serialize_block_attributes( array( 'tagName' => 'header', 'metadata' => array( 'name' => __( 'Article introduction', 'uibms-reference' ) ), 'style' => array( 'spacing' => array( 'blockGap' => 'calc(var(--space) * 0.5)' ) ), 'layout' => array( 'type' => 'default' ) ) ); ?> -->
<header class="wp-block-group">
<!-- wp:post-terms {"term":"category"} /-->
<!-- wp:post-title {"level":1} /-->
<!-- wp:group <?php echo serialize_block_attributes( array( 'metadata' => array( 'name' => __( 'Article byline', 'uibms-reference' ) ), 'layout' => array( 'type' => 'flex', 'flexWrap' => 'wrap' ) ) ); ?> -->
<div class="wp-block-group">
<!-- wp:post-author-name /-->
<!-- wp:post-date /-->
</div>
<!-- /wp:group -->
</header>
<!-- /wp:group -->
