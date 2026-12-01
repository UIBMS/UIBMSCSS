<?php
/**
 * Title: Hero — Split with illustration
 * Slug: uibms-reference/section-hero-split
 * Categories: uibms-sections-hero
 * Description: A responsive two-column opening using an original local illustration.
 * Keywords: hero, section, uibms
 */
defined( 'ABSPATH' ) || exit;
?>
<!-- wp:group {"tagName":"section","align":"full","style":{"spacing":{"padding":{"top":"calc(var(--space) * 2)","bottom":"calc(var(--space) * 2)"}}},"layout":{"type":"constrained"}} -->
<section class="wp-block-group alignfull" style="padding-top:calc(var(--space) * 2);padding-bottom:calc(var(--space) * 2)">
<!-- wp:columns {"align":"wide","verticalAlignment":"center"} -->
<div class="wp-block-columns alignwide are-vertically-aligned-center">
<!-- wp:column -->
<div class="wp-block-column">
<!-- wp:paragraph -->
<p><?php esc_html_e( 'WELCOME', 'uibms-reference' ); ?></p>
<!-- /wp:paragraph -->
<!-- wp:heading -->
<h2 class="wp-block-heading"><?php esc_html_e( 'Good ideas deserve a clear direction', 'uibms-reference' ); ?></h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p><?php esc_html_e( 'Tell visitors what you do, who it is for and why it matters. Start a conversation or lead them to your work.', 'uibms-reference' ); ?></p>
<!-- /wp:paragraph -->
<!-- wp:buttons {"layout":{"type":"flex","justifyContent":"left","flexWrap":"wrap"}} -->
<div class="wp-block-buttons">
<!-- wp:button -->
<div class="wp-block-button"><a class="wp-block-button__link wp-element-button" href="#about"><?php esc_html_e( 'Discover more', 'uibms-reference' ); ?></a></div>
<!-- /wp:button -->
<!-- wp:button {"className":"is-style-outline"} -->
<div class="wp-block-button is-style-outline"><a class="wp-block-button__link wp-element-button" href="#contact"><?php esc_html_e( 'Talk to us', 'uibms-reference' ); ?></a></div>
<!-- /wp:button -->
</div>
<!-- /wp:buttons -->
</div>
<!-- /wp:column -->
<!-- wp:column -->
<div class="wp-block-column">
<!-- wp:image {"sizeSlug":"full","linkDestination":"none"} -->
<figure class="wp-block-image size-full"><img src="<?php echo esc_url( get_theme_file_uri( 'assets/patterns/study-arch.svg' ) ); ?>" alt="<?php esc_attr_e( 'Abstract architectural study with layered arches', 'uibms-reference' ); ?>"/></figure>
<!-- /wp:image -->
</div>
<!-- /wp:column -->
</div>
<!-- /wp:columns -->
</section>
<!-- /wp:group -->
