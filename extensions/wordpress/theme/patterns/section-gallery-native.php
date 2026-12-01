<?php
/**
 * Title: Gallery — Native image collection
 * Slug: uibms-reference/section-gallery-native
 * Categories: uibms-sections-gallery
 * Description: A native editable Gallery using four local illustrations and uncropped images.
 * Keywords: gallery, section, uibms
 */
defined( 'ABSPATH' ) || exit;
?>
<!-- wp:group {"tagName":"section","align":"full","style":{"spacing":{"padding":{"top":"calc(var(--space) * 2)","bottom":"calc(var(--space) * 2)"}}},"layout":{"type":"constrained"}} -->
<section class="wp-block-group alignfull" style="padding-top:calc(var(--space) * 2);padding-bottom:calc(var(--space) * 2)">
<!-- wp:heading -->
<h2 class="wp-block-heading"><?php esc_html_e( 'Image gallery', 'uibms-reference' ); ?></h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p><?php esc_html_e( 'Add, remove or rearrange the images using the native Gallery block.', 'uibms-reference' ); ?></p>
<!-- /wp:paragraph -->
<!-- wp:gallery {"align":"wide","columns":2,"imageCrop":false,"linkTo":"none"} -->
<figure class="wp-block-gallery alignwide has-nested-images columns-2">
<!-- wp:image {"sizeSlug":"full","linkDestination":"none"} -->
<figure class="wp-block-image size-full"><img src="<?php echo esc_url( get_theme_file_uri( 'assets/patterns/study-arch.svg' ) ); ?>" alt="<?php esc_attr_e( 'Abstract architectural study with layered arches', 'uibms-reference' ); ?>"/></figure>
<!-- /wp:image -->
<!-- wp:image {"sizeSlug":"full","linkDestination":"none"} -->
<figure class="wp-block-image size-full"><img src="<?php echo esc_url( get_theme_file_uri( 'assets/patterns/study-orbit.svg' ) ); ?>" alt="<?php esc_attr_e( 'Abstract composition of intersecting circles and an orbit', 'uibms-reference' ); ?>"/></figure>
<!-- /wp:image -->
<!-- wp:image {"sizeSlug":"full","linkDestination":"none"} -->
<figure class="wp-block-image size-full"><img src="<?php echo esc_url( get_theme_file_uri( 'assets/patterns/study-horizon.svg' ) ); ?>" alt="<?php esc_attr_e( 'Abstract landscape with layered hills and a rising sun', 'uibms-reference' ); ?>"/></figure>
<!-- /wp:image -->
<!-- wp:image {"sizeSlug":"full","linkDestination":"none"} -->
<figure class="wp-block-image size-full"><img src="<?php echo esc_url( get_theme_file_uri( 'assets/patterns/study-grid.svg' ) ); ?>" alt="<?php esc_attr_e( 'Abstract geometric study of modular rectangular shapes', 'uibms-reference' ); ?>"/></figure>
<!-- /wp:image -->
</figure>
<!-- /wp:gallery -->
</section>
<!-- /wp:group -->
