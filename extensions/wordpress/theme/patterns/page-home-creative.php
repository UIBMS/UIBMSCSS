<?php
/**
 * Title: Creative — Home
 * Slug: uibms-reference/page-home-creative
 * Description: Project-led home page with a native portfolio and gallery. Insert into a new page using its native title and template. Replace example content and service destinations before publishing.
 * Categories: uibms-page-compositions, uibms-starters-creative
 * Keywords: page, starter, creative, uibms
 * Block Types: core/post-content
 * Post Types: page
 * Viewport Width: 1280
 */
defined( 'ABSPATH' ) || exit;
echo uibms_reference_compose_page_sections( 'home-creative', array(
    'hero' => 'section-hero-choices',
    'work' => 'section-portfolio-grid',
    'gallery' => 'section-gallery-native',
    'about' => 'section-about-story',
    'team' => 'section-team-duo',
    'contact' => 'section-contact-enquiry',
) );
