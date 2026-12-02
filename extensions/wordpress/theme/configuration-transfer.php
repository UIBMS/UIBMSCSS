<?php
/** WP-16: versioned, reviewed transfers of the supplementary appearance
 * record. Native Global Styles, content, templates and patterns retain their
 * own storage, revisions and export workflows. No arbitrary CSS input.
 */
defined( 'ABSPATH' ) || exit;

/** Strict write validation, including legacy records when reading live
 * settings. Unlike the permissive legacy render reader, never silently
 * discard unrecognized properties in an import or exported snapshot.
 */
function uibms_reference_transfer_record( $raw, $schema, $require_version = true ) {
    if ( ! is_array( $raw ) ||
        ( $require_version && ! array_key_exists( '_version', $raw ) ) ||
        array_diff( array_keys( $raw ), array_merge( array_keys( $schema ), array( '_version', '_presets' ) ) ) ) {
        return null;
    }
    return uibms_reference_appearance_update( $raw, array(), $schema );
}

function uibms_reference_transfer_encode( $record, $schema ) {
    $record = uibms_reference_transfer_record( $record, $schema );
    if ( null === $record ) {
        return null;
    }
    return json_encode( array(
        'format' => 'uibms-appearance',
        'version' => 1,
        'appearance' => $record,
    ), JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_THROW_ON_ERROR ) . "\n";
}

function uibms_reference_transfer_decode( $json, $schema ) {
    // Limit both uploaded and pasted files, and bound nesting before any
    // existing preset validation. This is data, never PHP or stylesheet text.
    if ( ! is_string( $json ) || strlen( $json ) > 131072 ) {
        return null;
    }
    try {
        $data = json_decode( $json, true, 32, JSON_THROW_ON_ERROR );
    } catch ( JsonException $e ) {
        return null;
    }
    if ( ! is_array( $data ) || count( $data ) !== 3 ||
        ( $data['format'] ?? null ) !== 'uibms-appearance' ||
        ( $data['version'] ?? null ) !== 1 ||
        ! array_key_exists( 'appearance', $data ) ) {
        return null;
    }
    return uibms_reference_transfer_record( $data['appearance'], $schema );
}

/** Only distinct previous supplementary records, never an effective style
 * cache or a second live option. Unknown history versions fail closed.
 */
function uibms_reference_history_validate( $raw, $schema ) {
    if ( ! is_array( $raw ) || count( $raw ) !== 2 ||
        ( $raw['_version'] ?? null ) !== 1 ||
        ! is_array( $raw['entries'] ?? null ) ||
        ! array_is_list( $raw['entries'] ) || count( $raw['entries'] ) > 10 ) {
        return null;
    }
    $entries = array();
    $seen = array();
    foreach ( $raw['entries'] as $entry ) {
        if ( ! is_array( $entry ) || count( $entry ) !== 3 ||
            ! is_string( $entry['id'] ?? null ) ||
            ! is_int( $entry['replaced_at'] ?? null ) || $entry['replaced_at'] <= 0 ) {
            return null;
        }
        $record = uibms_reference_transfer_record( $entry['appearance'] ?? null, $schema );
        if ( null === $record || $entry['id'] !== uibms_reference_appearance_revision( $record ) ||
            isset( $seen[ $entry['id'] ] ) ) {
            return null;
        }
        $seen[ $entry['id'] ] = true;
        $entries[] = array( 'id' => $entry['id'], 'replaced_at' => $entry['replaced_at'], 'appearance' => $record );
    }
    return array( '_version' => 1, 'entries' => $entries );
}

function uibms_reference_history_next( $raw, $old, $new, $schema, $time ) {
    $history = uibms_reference_history_validate( $raw, $schema );
    $previous = uibms_reference_transfer_record( $old, $schema, false );
    $current = uibms_reference_transfer_record( $new, $schema, false );
    if ( null === $history || null === $previous || null === $current ||
        ! is_int( $time ) || $time <= 0 ) {
        return null;
    }
    if ( $previous === $current ) {
        return $history;
    }
    $old_id = uibms_reference_appearance_revision( $previous );
    $new_id = uibms_reference_appearance_revision( $current );
    $entries = array_values( array_filter( $history['entries'], static function ( $entry ) use ( $old_id, $new_id ) {
        return $entry['id'] !== $old_id && $entry['id'] !== $new_id;
    } ) );
    array_unshift( $entries, array( 'id' => $old_id, 'replaced_at' => $time, 'appearance' => $previous ) );
    return array( '_version' => 1, 'entries' => array_slice( $entries, 0, 10 ) );
}

function uibms_reference_history_raw() {
    return get_option( 'uibms_reference_appearance_history', array( '_version' => 1, 'entries' => array() ) );
}

/** Observe actual successful option writes, including existing granular
 * reset/preset commands. Draft preview, rejected and no-op writes cannot
 * create a history entry. History is non-autoloaded and not read to render.
 */
function uibms_reference_record_history( $old, $new ) {
    $raw = uibms_reference_history_raw();
    $next = uibms_reference_history_next( $raw, $old, $new, uibms_reference_appearance_schema(), time() );
    if ( null !== $next && $next !== $raw ) {
        update_option( 'uibms_reference_appearance_history', $next, false );
    }
}
add_action( 'update_option_uibms_reference_appearance', 'uibms_reference_record_history', 20, 2 );

function uibms_reference_record_initial_history( $option, $value ) {
    uibms_reference_record_history( array(), $value );
}
add_action( 'add_option_uibms_reference_appearance', 'uibms_reference_record_initial_history', 20, 2 );

function uibms_reference_transfer_post_string( $key ) {
    return is_string( $_POST[ $key ] ?? null ) ? wp_unslash( $_POST[ $key ] ) : null;
}

function uibms_reference_transfer_url( $view = 'transfers' ) {
    $base = admin_url( 'themes.php?page=uibms-reference-appearance' );
    if ( '1' === ( $_GET['uibms-basic'] ?? null ) || '1' === ( $_POST['uibms-basic'] ?? null ) ) {
        return add_query_arg( 'uibms-basic', '1', $base );
    }
    return add_query_arg( 'uibms-panel', 'history' === $view ? 'history' : 'transfers', $base );
}

function uibms_reference_transfer_authorize() {
    if ( 'POST' !== ( $_SERVER['REQUEST_METHOD'] ?? '' ) || ! current_user_can( 'manage_options' ) ) {
        wp_die( esc_html__( 'You are not allowed to transfer this configuration.', 'uibms-reference' ), '', array( 'response' => 403 ) );
    }
}

function uibms_reference_transfer_css( $record ) {
    // Reuse the exact existing frontend projection of trusted compiled
    // profiles and validated named preset values. No new CSS parser.
    return "/* UIBMS supplementary appearance. Load after the matching UIBMS CSS distribution. Native WordPress authored styles are separate. */\n" .
        uibms_reference_appearance_css( false, $record ) . "\n";
}

function uibms_reference_download_configuration() {
    uibms_reference_transfer_authorize();
    check_admin_referer( 'uibms_reference_export', 'uibms_export_nonce' );
    $schema = uibms_reference_appearance_schema();
    $record = uibms_reference_transfer_record( get_option( 'uibms_reference_appearance', array() ), $schema, false );
    $kind = uibms_reference_transfer_post_string( 'uibms_export_kind' );
    if ( null === $record || ! in_array( $kind, array( 'json', 'css' ), true ) ) {
        wp_die( esc_html__( 'The current configuration or export type is unsupported.', 'uibms-reference' ), '', array( 'response' => 400 ) );
    }
    nocache_headers();
    header( 'X-Content-Type-Options: nosniff' );
    if ( 'css' === $kind ) {
        header( 'Content-Type: text/css; charset=utf-8' );
        header( 'Content-Disposition: attachment; filename="uibms-custom.css"' );
        echo uibms_reference_transfer_css( $record );
    } else {
        header( 'Content-Type: application/json; charset=utf-8' );
        header( 'Content-Disposition: attachment; filename="uibms-appearance.json"' );
        echo uibms_reference_transfer_encode( $record, $schema );
    }
    exit;
}
add_action( 'admin_post_uibms_reference_export_configuration', 'uibms_reference_download_configuration' );

/** Read a single JSON file from PHP's temporary upload or pasted text.
 * Do not create a Media Library attachment, fetch a URL or keep a file.
 */
function uibms_reference_import_source() {
    $pasted = uibms_reference_transfer_post_string( 'uibms_import_json' );
    $file = $_FILES['uibms_import_file'] ?? null;
    if ( null === $file || ( is_array( $file ) && UPLOAD_ERR_NO_FILE === ( $file['error'] ?? null ) ) ) {
        return $pasted;
    }
    if ( ! is_array( $file ) || UPLOAD_ERR_OK !== ( $file['error'] ?? null ) ||
        ! is_string( $file['tmp_name'] ?? null ) || ! is_uploaded_file( $file['tmp_name'] ) ||
        ! is_int( $file['size'] ?? null ) || $file['size'] > 131072 ||
        ( null !== $pasted && '' !== trim( $pasted ) ) ) {
        return null;
    }
    $json = file_get_contents( $file['tmp_name'], false, null, 0, 131073 );
    return is_string( $json ) && strlen( $json ) <= 131072 ? $json : null;
}

/** A review nonce binds the canonical target to the exact live revision.
 * No draft or import staging record is written to the database.
 */
function uibms_reference_transfer_review_action( $revision, $payload ) {
    return 'uibms_reference_apply:' . hash( 'sha256', $revision . "\n" . $payload );
}

function uibms_reference_review_configuration( $stored, $schema, $history ) {
    $kind = uibms_reference_transfer_post_string( 'uibms_transfer_review' );
    if ( 'POST' !== ( $_SERVER['REQUEST_METHOD'] ?? '' ) || null === $kind ) {
        return null;
    }
    $current = uibms_reference_transfer_record( $stored, $schema, false );
    if ( null === $current || ! current_user_can( 'manage_options' ) ) {
        return array( 'error' => __( 'The current configuration cannot be edited by this version.', 'uibms-reference' ) );
    }
    $target = null;
    if ( 'import' === $kind ) {
        $nonce = uibms_reference_transfer_post_string( 'uibms_import_nonce' );
        if ( ! is_string( $nonce ) || ! wp_verify_nonce( $nonce, 'uibms_reference_review_import' ) ) {
            return array( 'error' => __( 'The import review request expired. Reload the page.', 'uibms-reference' ) );
        }
        $target = uibms_reference_transfer_decode( uibms_reference_import_source(), $schema );
    } elseif ( 'restore' === $kind ) {
        $nonce = uibms_reference_transfer_post_string( 'uibms_history_nonce' );
        if ( ! is_string( $nonce ) || ! wp_verify_nonce( $nonce, 'uibms_reference_review_restore' ) ) {
            return array( 'error' => __( 'The restoration review request expired. Reload the page.', 'uibms-reference' ) );
        }
        $id = uibms_reference_transfer_post_string( 'uibms_history_id' );
        foreach ( $history['entries'] ?? array() as $entry ) {
            if ( $entry['id'] === $id ) {
                $target = $entry['appearance'];
                break;
            }
        }
    }
    if ( null === $target ) {
        return array( 'error' => __( 'No valid configuration was selected. Use a supported UIBMS JSON export or a retained history entry. Nothing was changed.', 'uibms-reference' ) );
    }
    return array(
        'current' => $current,
        'target' => $target,
        'payload' => uibms_reference_transfer_encode( $target, $schema ),
        'revision' => uibms_reference_appearance_revision( $stored ),
    );
}

function uibms_reference_apply_configuration() {
    uibms_reference_transfer_authorize();
    $schema = uibms_reference_appearance_schema();
    $revision = uibms_reference_transfer_post_string( 'uibms_transfer_revision' );
    $target = uibms_reference_transfer_decode( uibms_reference_transfer_post_string( 'uibms_transfer_payload' ), $schema );
    $nonce = uibms_reference_transfer_post_string( 'uibms_apply_nonce' );
    if ( null === $target || ! is_string( $revision ) || ! preg_match( '/\A[a-f0-9]{64}\z/D', $revision ) ||
        ! is_string( $nonce ) || ! wp_verify_nonce( $nonce, uibms_reference_transfer_review_action( $revision, uibms_reference_transfer_encode( $target, $schema ) ) ) ) {
        wp_die( esc_html__( 'The reviewed configuration or authorization is invalid. Review it again.', 'uibms-reference' ), '', array( 'response' => 403 ) );
    }
    $stored = get_option( 'uibms_reference_appearance', array() );
    if ( null === uibms_reference_transfer_record( $stored, $schema, false ) ||
        ! hash_equals( uibms_reference_appearance_revision( $stored ), $revision ) ) {
        wp_die( esc_html__( 'The live configuration changed after review. Reload and review the transfer again; nothing was applied.', 'uibms-reference' ), '', array( 'response' => 409 ) );
    }
    // Same option and existing Settings API sanitizer; only the
    // supplementary record is replaced. The successful-write hook records
    // the previous state. This is optimistic conflict detection, not a
    // cross-request database transaction.
    update_option( 'uibms_reference_appearance', $target );
    if ( get_option( 'uibms_reference_appearance', array() ) !== $target ) {
        wp_die( esc_html__( 'The configuration could not be verified after saving. Reload before trying again.', 'uibms-reference' ), '', array( 'response' => 500 ) );
    }
    if ( '1' === ( $_POST['uibms_builder_ajax'] ?? null ) ) {
        wp_send_json_success( array( 'revision' => uibms_reference_appearance_revision( $target ) ) );
    }
    $view = 'history' === ( $_POST['uibms_transfer_panel'] ?? null ) ? 'history' : 'transfers';
    wp_safe_redirect( add_query_arg( 'uibms-transfer', 'applied', uibms_reference_transfer_url( $view ) ) . '#uibms-builder-' . $view );
    exit;
}
add_action( 'admin_post_uibms_reference_apply_configuration', 'uibms_reference_apply_configuration' );

/** Reviewable, escaped, native administration controls. Separate forms
 * avoid publishing unsaved appearance selections with a transfer.
 */
function uibms_reference_render_configuration_transfer( $view = 'all' ) {
    if ( ! current_user_can( 'manage_options' ) ) {
        return;
    }
    $schema = uibms_reference_appearance_schema();
    $stored = get_option( 'uibms_reference_appearance', array() );
    $record = uibms_reference_transfer_record( $stored, $schema, false );
    $history = uibms_reference_history_validate( uibms_reference_history_raw(), $schema );
    $review = uibms_reference_review_configuration( $stored, $schema, $history );
    $endpoint = admin_url( 'admin-post.php' );
    $native = admin_url( 'site-editor.php' );
    ?>
    <?php $panel = 'history' === $view ? 'history' : 'transfers'; ?>
    <section id="uibms-builder-<?php echo esc_attr( $panel ); ?>" aria-labelledby="uibms-builder-<?php echo esc_attr( $panel ); ?>-title">
        <h2 id="uibms-builder-<?php echo esc_attr( $panel ); ?>-title"><?php echo esc_html( 'history' === $view ? __( 'Configuration history', 'uibms-reference' ) : ( 'transfers' === $view ? __( 'Import / Export', 'uibms-reference' ) : __( 'Import, export and configuration history', 'uibms-reference' ) ) ); ?></h2>
        <p><?php esc_html_e( 'Transfer the saved supplementary UIBMS appearance selections and named preset definitions. Import and restoration replace that entire record only after review, including definitions with matching IDs or names. Native Global Styles, fonts, templates, patterns, navigation, pages and posts are not transferred or reset here. This is not a website backup.', 'uibms-reference' ); ?></p>
        <?php if ( ( $_GET['uibms-transfer'] ?? null ) === 'applied' ) : ?>
            <div class="notice notice-success inline" id="uibms-transfer-applied"><p><?php esc_html_e( 'Configuration saved. Review the current live settings.', 'uibms-reference' ); ?></p></div>
        <?php endif; ?>
        <?php if ( null === $record ) : ?>
            <p><?php esc_html_e( 'The existing configuration is unsupported or damaged. It is preserved; use a compatible version before transferring it.', 'uibms-reference' ); ?></p>
        <?php else : ?>
            <?php if ( 'history' !== $view ) : ?>
            <h3><?php esc_html_e( 'Export published appearance', 'uibms-reference' ); ?></h3>
            <form id="uibms-transfer-export" method="post" action="<?php echo esc_url( $endpoint ); ?>">
                <input type="hidden" name="action" value="uibms_reference_export_configuration">
                <?php wp_nonce_field( 'uibms_reference_export', 'uibms_export_nonce', false ); ?>
                <p class="uibms-builder-actions">
                    <button class="button" type="submit" name="uibms_export_kind" value="json"><?php esc_html_e( 'Download configuration JSON', 'uibms-reference' ); ?></button>
                    <button class="button" type="submit" name="uibms_export_kind" value="css"><?php esc_html_e( 'Download uibms-custom.css', 'uibms-reference' ); ?></button>
                </p>
            </form>
            <p class="description"><?php esc_html_e( 'The CSS file contains derived supplementary appearance rules for the matching UIBMS CSS distribution, not native WordPress style overrides or a complete stylesheet. Load it after the matching framework. It is generated on download; no imported CSS or additional live stylesheet is installed.', 'uibms-reference' ); ?></p>
            <h3><?php esc_html_e( 'Review a configuration import', 'uibms-reference' ); ?></h3>
            <form id="uibms-transfer-import" method="post" enctype="multipart/form-data" action="<?php echo esc_url( uibms_reference_transfer_url( $panel ) . '#uibms-builder-' . $panel ); ?>">
                <?php wp_nonce_field( 'uibms_reference_review_import', 'uibms_import_nonce', false ); ?>
                <p><label for="uibms-transfer-file"><?php esc_html_e( 'Choose a UIBMS configuration JSON file (maximum 128 KiB)', 'uibms-reference' ); ?></label>
                <input id="uibms-transfer-file" type="file" name="uibms_import_file" accept=".json,application/json"></p>
                <p><label for="uibms-transfer-json"><?php esc_html_e( 'Or paste configuration JSON', 'uibms-reference' ); ?></label>
                <textarea id="uibms-transfer-json" name="uibms_import_json" rows="6" maxlength="131072" class="large-text code"></textarea></p>
                <button id="uibms-transfer-review-import" type="submit" class="button" name="uibms_transfer_review" value="import"><?php esc_html_e( 'Review import', 'uibms-reference' ); ?></button>
            </form>
            <?php endif; ?>
            <?php if ( 'transfers' !== $view ) : ?>
            <h3><?php esc_html_e( 'Configuration history', 'uibms-reference' ); ?></h3>
            <p class="description"><?php esc_html_e( 'Up to ten distinct previous supplementary configurations, captured on successful changes from this version onwards. Existing granular resets retain named presets; restoration itself is reviewable and preserves the previous live state.', 'uibms-reference' ); ?></p>
            <?php if ( null === $history ) : ?>
                <p><?php esc_html_e( 'The stored history format is unsupported or damaged. It is preserved.', 'uibms-reference' ); ?></p>
            <?php elseif ( ! $history['entries'] ) : ?>
                <p><?php esc_html_e( 'No previous configuration is recorded yet.', 'uibms-reference' ); ?></p>
            <?php else : ?>
                <form id="uibms-transfer-history" method="post" action="<?php echo esc_url( uibms_reference_transfer_url( $panel ) . '#uibms-builder-' . $panel ); ?>">
                    <?php wp_nonce_field( 'uibms_reference_review_restore', 'uibms_history_nonce', false ); ?>
                    <p><label for="uibms-history-id"><?php esc_html_e( 'Previous configuration', 'uibms-reference' ); ?></label>
                    <select id="uibms-history-id" name="uibms_history_id">
                        <?php foreach ( $history['entries'] as $entry ) : ?>
                            <option value="<?php echo esc_attr( $entry['id'] ); ?>"><?php echo esc_html( sprintf(
                                /* translators: 1: date replaced, 2: short snapshot identifier. */
                                __( 'Replaced %1$s — %2$s', 'uibms-reference' ),
                                wp_date( get_option( 'date_format' ) . ' ' . get_option( 'time_format' ), $entry['replaced_at'] ),
                                substr( $entry['id'], 0, 10 )
                            ) ); ?></option>
                        <?php endforeach; ?>
                    </select></p>
                    <button id="uibms-transfer-review-restore" type="submit" class="button" name="uibms_transfer_review" value="restore"><?php esc_html_e( 'Review restoration', 'uibms-reference' ); ?></button>
                </form>
            <?php endif; ?>
            <?php endif; ?>
        <?php endif; ?>
        <?php if ( isset( $review['error'] ) ) : ?>
            <div id="uibms-transfer-error" class="notice notice-error inline" role="alert"><p><?php echo esc_html( $review['error'] ); ?></p></div>
        <?php elseif ( isset( $review['payload'] ) ) : ?>
            <div id="uibms-transfer-review">
                <h3><?php esc_html_e( 'Review before publishing', 'uibms-reference' ); ?></h3>
                <p><?php esc_html_e( 'The current and proposed records are shown below. This includes any named definitions that will be replaced or removed. No change has been saved. A newer configuration change will invalidate this review.', 'uibms-reference' ); ?></p>
                <table class="widefat striped">
                    <thead><tr><th scope="col"><?php esc_html_e( 'Profile', 'uibms-reference' ); ?></th><th scope="col"><?php esc_html_e( 'Current', 'uibms-reference' ); ?></th><th scope="col"><?php esc_html_e( 'Proposed', 'uibms-reference' ); ?></th></tr></thead>
                    <tbody>
                        <?php foreach ( $schema as $axis => $profile ) : ?>
                            <tr><th scope="row"><?php echo esc_html( $profile['label'] ); ?></th>
                                <?php foreach ( array( 'current', 'target' ) as $side ) : ?>
                                    <?php
                                    $value = $review[ $side ][ $axis ] ?? null;
                                    $name = $review[ $side ]['_presets'][ $axis ][ $value ]['name'] ?? $value;
                                    $label = null === $value ? __( 'Inherit', 'uibms-reference' ) : ( 'automatic' === $value ? __( 'Automatic', 'uibms-reference' ) : $name );
                                    ?>
                                    <td><?php echo esc_html( $label ); ?><br><?php echo esc_html( sprintf( __( '%d named presets', 'uibms-reference' ), count( $review[ $side ]['_presets'][ $axis ] ?? array() ) ) ); ?></td>
                                <?php endforeach; ?>
                            </tr>
                        <?php endforeach; ?>
                    </tbody>
                </table>
                <details open>
                    <summary><?php esc_html_e( 'Compare exact saved selections and preset definitions', 'uibms-reference' ); ?></summary>
                    <p><label for="uibms-transfer-current"><?php esc_html_e( 'Current configuration', 'uibms-reference' ); ?></label>
                    <textarea id="uibms-transfer-current" class="large-text code" rows="8" readonly><?php echo esc_textarea( uibms_reference_transfer_encode( $review['current'], $schema ) ); ?></textarea></p>
                    <p><label for="uibms-transfer-proposed"><?php esc_html_e( 'Proposed configuration', 'uibms-reference' ); ?></label>
                    <textarea id="uibms-transfer-proposed" class="large-text code" rows="8" readonly><?php echo esc_textarea( $review['payload'] ); ?></textarea></p>
                </details>
                <form id="uibms-transfer-confirm" method="post" action="<?php echo esc_url( $endpoint ); ?>">
                    <input type="hidden" name="action" value="uibms_reference_apply_configuration">
                    <input type="hidden" name="uibms_transfer_revision" value="<?php echo esc_attr( $review['revision'] ); ?>">
                    <input type="hidden" name="uibms_transfer_panel" value="<?php echo esc_attr( $panel ); ?>">
                    <?php if ( 'all' === $view ) : ?><input type="hidden" name="uibms-basic" value="1"><?php endif; ?>
                    <textarea name="uibms_transfer_payload" hidden><?php echo esc_textarea( $review['payload'] ); ?></textarea>
                    <?php wp_nonce_field( uibms_reference_transfer_review_action( $review['revision'], $review['payload'] ), 'uibms_apply_nonce', false ); ?>
                    <p class="uibms-builder-actions"><button id="uibms-transfer-apply" type="submit" class="button button-primary"><?php esc_html_e( 'Publish reviewed configuration', 'uibms-reference' ); ?></button>
                    <?php // A distinct query guarantees navigation away from the review POST, even when its fragment already matches. ?>
                    <a class="button" data-uibms-cancel-review href="<?php echo esc_url( add_query_arg( 'uibms-transfer', 'cancelled', uibms_reference_transfer_url( $panel ) ) . '#uibms-builder-' . $panel ); ?>"><?php esc_html_e( 'Cancel review', 'uibms-reference' ); ?></a></p>
                </form>
            </div>
        <?php endif; ?>
        <?php if ( current_user_can( 'edit_theme_options' ) ) : ?>
            <h3><?php esc_html_e( 'Native WordPress history and exports', 'uibms-reference' ); ?></h3>
            <p><?php esc_html_e( 'Use the native Global Styles revisions and reset controls for authored styles. In the Site Editor, use its Export command for a native theme ZIP; use the native pattern manager for supported pattern JSON import/export and content overrides. These are separate operations, not a UIBMS configuration import. Review native template revisions where available.', 'uibms-reference' ); ?></p>
            <p class="uibms-builder-actions">
                <a class="button" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( add_query_arg( 'p', '/styles', $native ) ); ?>"><?php esc_html_e( 'Open native Styles and revisions', 'uibms-reference' ); ?></a>
                <a class="button" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( $native ); ?>"><?php esc_html_e( 'Open native Site Editor and export', 'uibms-reference' ); ?></a>
                <a class="button" target="_blank" rel="noopener noreferrer" href="<?php echo esc_url( add_query_arg( 'p', '/pattern', $native ) ); ?>"><?php esc_html_e( 'Open native pattern import/export', 'uibms-reference' ); ?></a>
            </p>
        <?php endif; ?>
    </section>
    <?php
}
