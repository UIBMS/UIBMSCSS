<?php
/**
 * Title: Editorial — Home
 * Slug: uibms-reference/page-home-editorial
 * Description: Journal-led home page with a native recent-post list. Insert into a new page using its native title and template. Replace example content and service destinations before publishing.
 * Categories: uibms-page-compositions, uibms-starters-editorial
 * Keywords: page, starter, editorial, uibms
 * Block Types: core/post-content
 * Post Types: page
 * Viewport Width: 1280
 */
defined( 'ABSPATH' ) || exit;
echo uibms_reference_compose_page_sections( 'home-editorial', array(
    'hero' => 'section-hero-editorial',
    'articles' => 'section-blog-editorial',
    'about' => 'section-about-note',
    'newsletter' => 'section-newsletter-invitation',
    'contact' => 'section-contact-details',
) );
