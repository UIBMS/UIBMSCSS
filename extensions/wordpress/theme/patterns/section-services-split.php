<?php
/**
 * Title: Services — Featured service
 * Slug: uibms-reference/section-services-split
 * Categories: uibms-sections-services
 * Description: A single featured service with a benefits list and local illustration.
 * Keywords: services, section, uibms
 */
defined( 'ABSPATH' ) || exit;
?>
<!-- wp:group {"tagName":"section","align":"full","style":{"spacing":{"padding":{"top":"calc(var(--space) * 2)","bottom":"calc(var(--space) * 2)"}}},"layout":{"type":"constrained"}} -->
<section class="wp-block-group alignfull" style="padding-top:calc(var(--space) * 2);padding-bottom:calc(var(--space) * 2)">
<!-- wp:columns {"align":"wide","verticalAlignment":"center"} -->
<div class="wp-block-columns alignwide are-vertically-aligned-center">
<!-- wp:column -->
<div class="wp-block-column">
<!-- wp:heading -->
<h2 class="wp-block-heading"><?php esc_html_e( 'A service shaped around your needs', 'uibms-reference' ); ?></h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p><?php esc_html_e( 'Describe one service in more depth and explain what the engagement includes.', 'uibms-reference' ); ?></p>
<!-- /wp:paragraph -->
<!-- wp:list -->
<ul class="wp-block-list">
<!-- wp:list-item -->
<li><?php esc_html_e( 'A clear starting conversation', 'uibms-reference' ); ?></li>
<!-- /wp:list-item -->
<!-- wp:list-item -->
<li><?php esc_html_e( 'An agreed plan and deliverables', 'uibms-reference' ); ?></li>
<!-- /wp:list-item -->
<!-- wp:list-item -->
<li><?php esc_html_e( 'A defined review and next step', 'uibms-reference' ); ?></li>
<!-- /wp:list-item -->
</ul>
<!-- /wp:list -->
<!-- wp:buttons {"layout":{"type":"flex","justifyContent":"left","flexWrap":"wrap"}} -->
<div class="wp-block-buttons">
<!-- wp:button -->
<div class="wp-block-button"><a class="wp-block-button__link wp-element-button" href="#contact"><?php esc_html_e( 'Enquire about this service', 'uibms-reference' ); ?></a></div>
<!-- /wp:button -->
</div>
<!-- /wp:buttons -->
</div>
<!-- /wp:column -->
<!-- wp:column -->
<div class="wp-block-column">
<!-- wp:image {"sizeSlug":"full","linkDestination":"none"} -->
<figure class="wp-block-image size-full"><img src="<?php echo esc_url( get_theme_file_uri( 'assets/patterns/study-grid.svg' ) ); ?>" alt="<?php esc_attr_e( 'Abstract geometric study of modular rectangular shapes', 'uibms-reference' ); ?>"/></figure>
<!-- /wp:image -->
</div>
<!-- /wp:column -->
</div>
<!-- /wp:columns -->
</section>
<!-- /wp:group -->
