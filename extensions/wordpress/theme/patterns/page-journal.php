<?php
/**
 * Title: Journal — Complete page
 * Slug: uibms-reference/page-journal
 * Description: Native recent articles, newsletter invitation and contact. Insert into a new page using its native title and template. Replace example content and service destinations before publishing.
 * Categories: uibms-page-compositions, uibms-starters-editorial
 * Keywords: page, starter, journal, uibms
 * Block Types: core/post-content
 * Post Types: page
 * Viewport Width: 1280
 */
defined( 'ABSPATH' ) || exit;
echo uibms_reference_compose_page_sections( 'journal', array(
    'articles' => 'section-blog-cards',
    'newsletter' => 'section-newsletter-invitation',
    'contact' => 'section-contact-details',
) );
