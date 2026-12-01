<?php
/**
 * Title: Professional — Home
 * Slug: uibms-reference/page-home-professional
 * Description: Practice-led home page with a process, feedback and recent writing. Insert into a new page using its native title and template. Replace example content and service destinations before publishing.
 * Categories: uibms-page-compositions, uibms-starters-professional
 * Keywords: page, starter, professional, uibms
 * Block Types: core/post-content
 * Post Types: page
 * Viewport Width: 1280
 */
defined( 'ABSPATH' ) || exit;
echo uibms_reference_compose_page_sections( 'home-professional', array(
    'hero' => 'section-hero-editorial',
    'services' => 'section-services-list',
    'process' => 'section-timeline-ordered',
    'testimonials' => 'section-testimonials-featured',
    'articles' => 'section-blog-cards',
    'contact' => 'section-contact-details',
) );
