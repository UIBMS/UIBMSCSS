<?php
/**
 * Title: Gallery — Three visual studies
 * Slug: uibms-reference/section-gallery-studies
 * Categories: uibms-sections-gallery
 * Description: An intrinsic grid of three native Image blocks with independent captions.
 * Keywords: gallery, section, uibms
 */
defined( 'ABSPATH' ) || exit;
?>
<!-- wp:group {"tagName":"section","align":"full","style":{"spacing":{"padding":{"top":"calc(var(--space) * 2)","bottom":"calc(var(--space) * 2)"}}},"layout":{"type":"constrained"}} -->
<section class="wp-block-group alignfull" style="padding-top:calc(var(--space) * 2);padding-bottom:calc(var(--space) * 2)">
<!-- wp:heading -->
<h2 class="wp-block-heading"><?php esc_html_e( 'A visual collection', 'uibms-reference' ); ?></h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p><?php esc_html_e( 'Replace these original abstract studies with images from your own collection.', 'uibms-reference' ); ?></p>
<!-- /wp:paragraph -->
<!-- wp:group {"align":"wide","layout":{"type":"grid","minimumColumnWidth":"16rem"}} -->
<div class="wp-block-group alignwide">
<!-- wp:image {"sizeSlug":"full","linkDestination":"none"} -->
<figure class="wp-block-image size-full"><img src="<?php echo esc_url( get_theme_file_uri( 'assets/patterns/study-arch.svg' ) ); ?>" alt="<?php esc_attr_e( 'Abstract architectural study with layered arches', 'uibms-reference' ); ?>"/><figcaption class="wp-element-caption"><?php esc_html_e( 'Study one', 'uibms-reference' ); ?></figcaption></figure>
<!-- /wp:image -->
<!-- wp:image {"sizeSlug":"full","linkDestination":"none"} -->
<figure class="wp-block-image size-full"><img src="<?php echo esc_url( get_theme_file_uri( 'assets/patterns/study-orbit.svg' ) ); ?>" alt="<?php esc_attr_e( 'Abstract composition of intersecting circles and an orbit', 'uibms-reference' ); ?>"/><figcaption class="wp-element-caption"><?php esc_html_e( 'Study two', 'uibms-reference' ); ?></figcaption></figure>
<!-- /wp:image -->
<!-- wp:image {"sizeSlug":"full","linkDestination":"none"} -->
<figure class="wp-block-image size-full"><img src="<?php echo esc_url( get_theme_file_uri( 'assets/patterns/study-horizon.svg' ) ); ?>" alt="<?php esc_attr_e( 'Abstract landscape with layered hills and a rising sun', 'uibms-reference' ); ?>"/><figcaption class="wp-element-caption"><?php esc_html_e( 'Study three', 'uibms-reference' ); ?></figcaption></figure>
<!-- /wp:image -->
</div>
<!-- /wp:group -->
</section>
<!-- /wp:group -->
