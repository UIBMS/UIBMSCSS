<?php
/**
 * Title: Pricing — Complete page
 * Slug: uibms-reference/page-pricing
 * Description: Editable example plans, a tailored proposal, questions and contact. Insert into a new page using its native title and template. Replace example content and service destinations before publishing.
 * Categories: uibms-page-compositions, uibms-starters-technology
 * Keywords: page, starter, pricing, uibms
 * Block Types: core/post-content
 * Post Types: page
 * Viewport Width: 1280
 */
defined( 'ABSPATH' ) || exit;
echo uibms_reference_compose_page_sections( 'pricing', array(
    'pricing' => 'section-pricing-three',
    'proposal' => 'section-pricing-custom',
    'faq' => 'section-faq-disclosures',
    'contact' => 'section-contact-details',
) );
