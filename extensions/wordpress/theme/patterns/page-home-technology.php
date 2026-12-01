<?php
/**
 * Title: Technology — Home
 * Slug: uibms-reference/page-home-technology
 * Description: Product-led home page with feature highlights, pricing and questions. Insert into a new page using its native title and template. Replace example content and service destinations before publishing.
 * Categories: uibms-page-compositions, uibms-starters-technology
 * Keywords: page, starter, technology, uibms
 * Block Types: core/post-content
 * Post Types: page
 * Viewport Width: 1280
 */
defined( 'ABSPATH' ) || exit;
echo uibms_reference_compose_page_sections( 'home-technology', array(
    'hero' => 'section-hero-centered',
    'work' => 'section-features-visual',
    'features' => 'section-features-benefits',
    'pricing' => 'section-pricing-three',
    'faq' => 'section-faq-disclosures',
    'contact' => 'section-contact-enquiry',
) );
