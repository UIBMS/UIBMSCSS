<?php
/**
 * Title: Blog — Recent article cards
 * Slug: uibms-reference/section-blog-cards
 * Categories: uibms-sections-blog
 * Description: A native non-inherited Query Loop using the existing Classic article card.
 * Keywords: blog, section, uibms
 */
defined( 'ABSPATH' ) || exit;
?>
<!-- wp:group {"tagName":"section","align":"full","style":{"spacing":{"padding":{"top":"calc(var(--space) * 2)","bottom":"calc(var(--space) * 2)"}}},"layout":{"type":"constrained"}} -->
<section class="wp-block-group alignfull" style="padding-top:calc(var(--space) * 2);padding-bottom:calc(var(--space) * 2)">
<!-- wp:heading -->
<h2 class="wp-block-heading"><?php esc_html_e( 'Latest articles', 'uibms-reference' ); ?></h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p><?php esc_html_e( 'Discover recent writing and updates from this website.', 'uibms-reference' ); ?></p>
<!-- /wp:paragraph -->
<!-- wp:query {"align":"wide","query":{"inherit":false,"postType":"post","perPage":3,"offset":0,"order":"desc","orderBy":"date","sticky":"ignore"}} -->
<div class="wp-block-query alignwide">
<!-- wp:post-template <?php echo serialize_block_attributes( array( 'layout' => uibms_reference_archive_presets()['grid'][1] ) ); ?> -->
<?php require __DIR__ . '/post-card-classic.php'; ?>
<!-- /wp:post-template -->
<!-- wp:query-no-results -->
<!-- wp:paragraph -->
<p><?php esc_html_e( 'New articles will appear here when they are published.', 'uibms-reference' ); ?></p>
<!-- /wp:paragraph -->
<!-- /wp:query-no-results -->
</div>
<!-- /wp:query -->
</section>
<!-- /wp:group -->
