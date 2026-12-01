<?php
/**
 * Title: About — Complete page
 * Slug: uibms-reference/page-about
 * Description: Story, values, editable team and contact sections. Insert into a new page using its native title and template. Replace example content and service destinations before publishing.
 * Categories: uibms-page-compositions, uibms-starters-business, uibms-starters-editorial, uibms-starters-creative, uibms-starters-professional
 * Keywords: page, starter, about, uibms
 * Block Types: core/post-content
 * Post Types: page
 * Viewport Width: 1280
 */
defined( 'ABSPATH' ) || exit;
echo uibms_reference_compose_page_sections( 'about', array(
    'about' => 'section-about-story',
    'values' => 'section-about-values',
    'team' => 'section-team-roles',
    'contact' => 'section-contact-details',
) );
