<?php
/**
 * Title: Services — Complete page
 * Slug: uibms-reference/page-services
 * Description: Service options, process, questions and an enquiry section. Insert into a new page using its native title and template. Replace example content and service destinations before publishing.
 * Categories: uibms-page-compositions, uibms-starters-business, uibms-starters-technology, uibms-starters-hospitality, uibms-starters-professional
 * Keywords: page, starter, services, uibms
 * Block Types: core/post-content
 * Post Types: page
 * Viewport Width: 1280
 */
defined( 'ABSPATH' ) || exit;
echo uibms_reference_compose_page_sections( 'services', array(
    'services' => 'section-services-grid',
    'process' => 'section-timeline-phases',
    'faq' => 'section-faq-disclosures',
    'contact' => 'section-contact-enquiry',
) );
