<?php
/**
 * Title: Contact — Complete page
 * Slug: uibms-reference/page-contact
 * Description: Editable contact details, enquiry checklist and native questions. Insert into a new page using its native title and template. Replace example content and service destinations before publishing.
 * Categories: uibms-page-compositions, uibms-starters-business, uibms-starters-editorial, uibms-starters-creative, uibms-starters-technology, uibms-starters-hospitality, uibms-starters-professional
 * Keywords: page, starter, contact, uibms
 * Block Types: core/post-content
 * Post Types: page
 * Viewport Width: 1280
 */
defined( 'ABSPATH' ) || exit;
echo uibms_reference_compose_page_sections( 'contact', array(
    'contact' => 'section-contact-details',
    'enquiry' => 'section-contact-enquiry',
    'faq' => 'section-faq-disclosures',
) );
