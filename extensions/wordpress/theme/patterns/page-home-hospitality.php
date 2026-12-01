<?php
/**
 * Title: Hospitality — Home
 * Slug: uibms-reference/page-home-hospitality
 * Description: Visual home page for a venue or visitor-oriented service. Insert into a new page using its native title and template. Replace example content and service destinations before publishing.
 * Categories: uibms-page-compositions, uibms-starters-hospitality
 * Keywords: page, starter, hospitality, uibms
 * Block Types: core/post-content
 * Post Types: page
 * Viewport Width: 1280
 */
defined( 'ABSPATH' ) || exit;
echo uibms_reference_compose_page_sections( 'home-hospitality', array(
    'hero' => 'section-hero-split',
    'about' => 'section-about-story',
    'work' => 'section-gallery-studies',
    'services' => 'section-services-list',
    'team' => 'section-team-spotlight',
    'contact' => 'section-contact-details',
) );
