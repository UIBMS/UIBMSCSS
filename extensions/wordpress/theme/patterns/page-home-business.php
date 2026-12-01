<?php
/**
 * Title: Business — Home
 * Slug: uibms-reference/page-home-business
 * Description: Service-led company home page. Insert into a new page using its native title and template. Replace example content and service destinations before publishing.
 * Categories: uibms-page-compositions, uibms-starters-business
 * Keywords: page, starter, business, uibms
 * Block Types: core/post-content
 * Post Types: page
 * Viewport Width: 1280
 */
defined( 'ABSPATH' ) || exit;
echo uibms_reference_compose_page_sections( 'home-business', array(
    'hero' => 'section-hero-split',
    'about' => 'section-about-values',
    'services' => 'section-services-grid',
    'work' => 'section-portfolio-grid',
    'testimonials' => 'section-testimonials-pair',
    'contact' => 'section-contact-details',
) );
