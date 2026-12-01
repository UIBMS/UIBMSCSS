<?php
/**
 * Title: Portfolio — Complete page
 * Slug: uibms-reference/page-work
 * Description: Selected work, a project highlight, gallery and contact. Insert into a new page using its native title and template. Replace example content and service destinations before publishing.
 * Categories: uibms-page-compositions, uibms-starters-creative, uibms-starters-hospitality
 * Keywords: page, starter, work, uibms
 * Block Types: core/post-content
 * Post Types: page
 * Viewport Width: 1280
 */
defined( 'ABSPATH' ) || exit;
echo uibms_reference_compose_page_sections( 'work', array(
    'work' => 'section-portfolio-grid',
    'project' => 'section-portfolio-feature',
    'gallery' => 'section-gallery-studies',
    'contact' => 'section-contact-enquiry',
) );
