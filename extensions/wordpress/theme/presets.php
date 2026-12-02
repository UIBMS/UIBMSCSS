<?php
/** WP-05: named presets for genuine supplementary profile axes.
 * No arbitrary CSS, native style records, JS geometry or secondary option.
 */
defined( 'ABSPATH' ) || exit;

// One limit for validation, creation and the administration affordance.
const UIBMS_REFERENCE_PRESET_LIMIT = 8;

function uibms_reference_preset_id( $id ) {
    return is_string( $id ) && 1 === preg_match( '/\Acustom-[a-f0-9]{16}\z/D', $id );
}

/** Strict bounded decimal grammar. Zero remains an explicit value. */
function uibms_reference_preset_decimal( $raw, $maximum ) {
    if ( ! is_string( $raw ) || ! preg_match( '/\A(?:[0-9]{1,3}(?:\.[0-9]{1,4})?|\.[0-9]{1,4})\z/D', $raw ) ||
        (float) $raw > $maximum ) {
        return null;
    }
    return rtrim( rtrim( number_format( (float) $raw, 4, '.', '' ), '0' ), '.' );
}

function uibms_reference_preset_value( $raw, $field ) {
    if ( ! is_string( $raw ) || strlen( $raw ) > 64 ) {
        return null;
    }
    $raw = trim( $raw );
    switch ( $field['kind'] ) {
        case 'length':
            if ( ! preg_match( '/\A([0-9.]+)(px|rem)?\z/D', $raw, $match ) ) {
                return null;
            }
            $unit = $match[2] ?? '';
            $number = uibms_reference_preset_decimal( $match[1], $field['maximum'][ $unit ] ?? 0 );
            if ( null === $number || ( '' === $unit && '0' !== $number ) ) {
                return null;
            }
            return '0' === $number ? '0px' : $number . $unit;
        case 'number':
            return uibms_reference_preset_decimal( $raw, $field['maximum'] );
        case 'choice':
            return in_array( $raw, $field['choices'], true ) ? $raw : null;
        case 'color':
            // Native picker literals. Empty explicitly inherits copied swatch.
            return '' === $raw || preg_match( '/\A#[0-9a-f]{6}\z/iD', $raw ) ? strtolower( $raw ) : null;
    }
    return null;
}

function uibms_reference_preset_definition( $raw, $profile ) {
    if ( ! is_array( $raw ) || array_diff( array_keys( $raw ), array( 'name', 'values' ) ) ||
        ! is_string( $raw['name'] ?? null ) || ! is_array( $raw['values'] ?? null ) ||
        empty( $profile['customFields'] ) ) {
        return null;
    }
    $name = trim( $raw['name'] );
    if ( ! preg_match( '/\A[\p{L}\p{N}][\p{L}\p{M}\p{N} ._-]{0,59}\z/uD', $name ) ) {
        return null;
    }
    $fields = $profile['customFields'];
    if ( array_diff( array_keys( $raw['values'] ), array_keys( $fields ) ) ) {
        return null;
    }
    $values = array();
    foreach ( $fields as $key => $field ) {
        $value = uibms_reference_preset_value( $raw['values'][ $key ] ?? ( 'color' === $field['kind'] ? '' : null ), $field );
        if ( null === $value ) {
            return null;
        }
        // Sparse color overrides, complete numeric inputs.
        if ( 'color' !== $field['kind'] || '' !== $value ) {
            $values[ $key ] = $value;
        }
    }
    if ( isset( $values['intensity'], $values['subtle'] ) && (float) $values['subtle'] > (float) $values['intensity'] ) {
        return null;
    }
    return array( 'name' => $name, 'values' => $values );
}

/** Preserve order (used by the picker). Fail closed on damaged v2 records. */
function uibms_reference_preset_library( $raw, $schema ) {
    if ( ! is_array( $raw ) || array_diff( array_keys( $raw ), array_keys( $schema ) ) ) {
        return null;
    }
    $library = array();
    foreach ( $schema as $axis => $profile ) {
        if ( ! array_key_exists( $axis, $raw ) ) {
            continue;
        }
        $items = $raw[ $axis ];
        if ( ! is_array( $items ) || count( $items ) > UIBMS_REFERENCE_PRESET_LIMIT || empty( $profile['customFields'] ) ) {
            return null;
        }
        $names = array();
        foreach ( $items as $id => $entry ) {
            $entry = uibms_reference_preset_definition( $entry, $profile );
            if ( ! uibms_reference_preset_id( $id ) || null === $entry || in_array( $entry['name'], $names, true ) ) {
                return null;
            }
            $names[] = $entry['name'];
            $library[ $axis ][ $id ] = $entry;
        }
    }
    return $library;
}

function uibms_reference_preset_pack( $record, $library ) {
    unset( $record['_presets'] );
    $record['_version'] = $library ? 2 : 1;
    if ( $library ) {
        $record['_presets'] = $library;
    }
    return $record;
}

function uibms_reference_preset_exists( $record, $axis, $value, $profile ) {
    return is_string( $value ) && ( isset( $profile['options'][ $value ] ) || isset( $record['_presets'][ $axis ][ $value ] ) );
}

/** One explicit library command. Unrelated draft selections are not applied. */
function uibms_reference_preset_command( $input, $record, $schema ) {
    $command = $input['_preset_action'] ?? null;
    if ( ! is_string( $command ) || ! preg_match( '/\A(create|edit|delete|up|down):([a-z-]+):(new|custom-[a-f0-9]{16})\z/D', $command, $parts ) ) {
        return null;
    }
    list( , $action, $axis, $id ) = $parts;
    $profile = $schema[ $axis ] ?? array();
    if ( empty( $profile['customFields'] ) ) {
        return null;
    }
    $library = $record['_presets'] ?? array();
    $items = $library[ $axis ] ?? array();
    if ( 'create' === $action || 'edit' === $action ) {
        if ( ( 'create' === $action && ( 'new' !== $id || count( $items ) >= UIBMS_REFERENCE_PRESET_LIMIT ) ) ||
            ( 'edit' === $action && ! isset( $items[ $id ] ) ) ) {
            return null;
        }
        $entry = uibms_reference_preset_definition( $input['_preset_fields'][ $axis ][ $id ] ?? null, $profile );
        if ( null === $entry ) {
            return null;
        }
        if ( 'create' === $action ) {
            $id = 'custom-' . substr( hash( 'sha256', $entry['name'] ), 0, 16 );
            if ( isset( $items[ $id ] ) ) {
                return null;
            }
        }
        $items[ $id ] = $entry;
    } elseif ( ! isset( $items[ $id ] ) ) {
        return null;
    } elseif ( 'delete' === $action ) {
        unset( $items[ $id ] );
        if ( ( $record[ $axis ] ?? null ) === $id ) {
            unset( $record[ $axis ] );
        }
    } else {
        $keys = array_keys( $items );
        $index = array_search( $id, $keys, true );
        $next = $index + ( 'up' === $action ? -1 : 1 );
        if ( ! isset( $keys[ $next ] ) ) {
            return null;
        }
        list( $keys[ $index ], $keys[ $next ] ) = array( $keys[ $next ], $keys[ $index ] );
        $items = array_replace( array_fill_keys( $keys, null ), $items );
    }
    $library[ $axis ] = $items;
    $library = uibms_reference_preset_library( $library, $schema );
    return null === $library ? null : uibms_reference_preset_pack( $record, $library );
}

/** Reuse the generated native swatch catalogue. Custom palette definitions
 *  are named copies of theme-origin swatches, not saved Global Styles.
 *  Native custom styles still override the selected baseline.
 */
function uibms_reference_custom_palette( $definition, $colors ) {
    $values = $definition['values'];
    $base = $colors['profiles'][ $values['base'] ] ?? null;
    if ( ! $base ) {
        return array();
    }
    $presets = array();
    $literals = array();
    foreach ( $base['presets'] as $item ) {
        $slug = $item['slug'];
        $item['color'] = $values[ $slug ] ?? $item['color'];
        $presets[] = $item;
        $literals[ $slug ] = $item['color'];
    }
    $expressions = array();
    foreach ( $colors['roles'] as $role ) {
        $expressions[ $role ] = 'light-dark(' . $literals['uibms-light-' . $role] . ',' . $literals['uibms-dark-' . $role] . ')';
    }
    return array( 'presets' => $presets, 'expressions' => $expressions );
}

function uibms_reference_preset_css( $axis, $definition, $profile, $editor, $colors ) {
    $root = $editor ? '.editor-styles-wrapper:not(.editor-styles-wrapper .editor-styles-wrapper)' : ':root';
    $selectors = array_map( static function ( $value ) use ( $axis ) {
        return '[data-' . $axis . '="' . $value . '"]';
    }, array_keys( $profile['options'] ) );
    $decls = array();
    if ( 'palette' === $axis ) {
        foreach ( uibms_reference_custom_palette( $definition, $colors )['expressions'] ?? array() as $role => $value ) {
            $decls[ '--color-' . $role ] = $value;
        }
    } else {
        foreach ( $profile['customFields'] as $key => $field ) {
            $decls[ $field['token'] ] = $definition['values'][ $key ] . ( $field['suffix'] ?? '' );
        }
    }
    $css = '@layer configuration{:where(' . $root . ':not(' . implode( ',', $selectors ) . ')){';
    foreach ( $decls as $property => $value ) {
        $css .= $property . ':' . $value . ';';
    }
    return $css . '}}';
}

/** Reusable native field controls for the allowlisted supplementary inputs. */
function uibms_reference_render_preset_fields( $axis, $profile, $id, $entry ) {
    $prefix = 'uibms_reference_appearance[_preset_fields][' . $axis . '][' . $id . ']';
    $control = 'uibms-preset-' . $axis . '-' . $id;
    ?>
    <fieldset id="<?php echo esc_attr( $control ); ?>">
        <legend><?php echo esc_html( $entry['name'] ?? __( 'New preset', 'uibms-reference' ) ); ?></legend>
        <p><label for="<?php echo esc_attr( $control . '-name' ); ?>"><?php esc_html_e( 'Preset name', 'uibms-reference' ); ?></label>
        <input type="text" maxlength="60" id="<?php echo esc_attr( $control . '-name' ); ?>" name="<?php echo esc_attr( $prefix . '[name]' ); ?>" value="<?php echo esc_attr( $entry['name'] ?? '' ); ?>"></p>
        <?php foreach ( $profile['customFields'] as $key => $field ) : ?>
            <?php
            $value = $entry['values'][ $key ] ?? $field['default'];
            $field_id = $control . '-' . $key;
            $name = $prefix . '[values][' . $key . ']';
            ?>
            <p><label for="<?php echo esc_attr( $field_id ); ?>"><?php echo esc_html( $field['label'] ); ?></label>
                <?php if ( 'choice' === $field['kind'] ) : ?>
                    <select id="<?php echo esc_attr( $field_id ); ?>" name="<?php echo esc_attr( $name ); ?>">
                        <?php foreach ( $field['choices'] as $choice ) : ?>
                            <option value="<?php echo esc_attr( $choice ); ?>" <?php selected( $value, $choice ); ?>><?php echo esc_html( ucfirst( $choice ) ); ?></option>
                        <?php endforeach; ?>
                    </select>
                <?php else : ?>
                    <input type="text" maxlength="64" <?php if ( 'number' === $field['kind'] ) { echo 'inputmode="decimal"'; } ?> id="<?php echo esc_attr( $field_id ); ?>" name="<?php echo esc_attr( $name ); ?>" value="<?php echo esc_attr( $value ); ?>" <?php if ( 'color' === $field['kind'] ) { echo 'placeholder="#rrggbb"'; } ?>>
                    <?php if ( 'length' === $field['kind'] ) : ?>
                        <span class="description"><?php echo esc_html( sprintf( __( '0–%1$srem or 0–%2$spx. Zero is explicit.', 'uibms-reference' ), $field['maximum']['rem'], $field['maximum']['px'] ) ); ?></span>
                    <?php elseif ( 'number' === $field['kind'] ) : ?>
                        <span class="description"><?php echo esc_html( sprintf( __( '0–%s%s', 'uibms-reference' ), $field['maximum'], $field['suffix'] ?? '' ) ); ?></span>
                    <?php endif; ?>
                <?php endif; ?>
            </p>
        <?php endforeach; ?>
    </fieldset>
    <?php
}

function uibms_reference_render_preset_library( $axis, $profile, $record ) {
    if ( empty( $profile['customFields'] ) ) {
        return;
    }
    $items = $record['_presets'][ $axis ] ?? array();
    $keys = array_keys( $items );
    ?>
    <details id="<?php echo esc_attr( 'uibms-presets-' . $axis ); ?>">
        <summary><?php echo esc_html( sprintf( __( 'Manage %s presets (%d)', 'uibms-reference' ), $profile['label'], count( $items ) ) ); ?></summary>
        <p class="description"><?php esc_html_e( 'Save definitions separately before selecting them in your draft. Editing a selected preset updates the published baseline immediately. Removing a selected preset returns that axis to Inherit. These actions do not publish other draft changes.', 'uibms-reference' ); ?></p>
        <?php if ( 'palette' === $axis ) : ?>
            <p class="description"><?php esc_html_e( 'Choose a maintained base palette. Leave a color blank to copy its native swatch, or enter an opaque six-digit hex color. Native Global Styles overrides still win. Review text/action contrast in both schemes.', 'uibms-reference' ); ?></p>
        <?php endif; ?>
        <?php foreach ( $items as $id => $entry ) : ?>
            <details id="<?php echo esc_attr( 'uibms-preset-details-' . $axis . '-' . $id ); ?>">
                <summary><?php echo esc_html( $entry['name'] ); ?></summary>
                <?php uibms_reference_render_preset_fields( $axis, $profile, $id, $entry ); ?>
                <p class="uibms-builder-actions">
                    <?php foreach ( array( 'edit' => __( 'Save preset', 'uibms-reference' ), 'up' => __( 'Move earlier', 'uibms-reference' ), 'down' => __( 'Move later', 'uibms-reference' ), 'delete' => __( 'Delete preset', 'uibms-reference' ) ) as $action => $label ) : ?>
                        <button type="submit" class="button" name="uibms_reference_appearance[_preset_action]" value="<?php echo esc_attr( $action . ':' . $axis . ':' . $id ); ?>" aria-label="<?php echo esc_attr( $label . ': ' . $entry['name'] ); ?>" <?php disabled( ( 'up' === $action && $id === $keys[0] ) || ( 'down' === $action && $id === end( $keys ) ) ); ?>><?php echo esc_html( $label ); ?></button>
                    <?php endforeach; ?>
                </p>
            </details>
        <?php endforeach; ?>
        <?php if ( count( $items ) < UIBMS_REFERENCE_PRESET_LIMIT ) : ?>
            <details id="<?php echo esc_attr( 'uibms-preset-details-' . $axis . '-new' ); ?>">
                <summary><?php esc_html_e( 'Create a preset', 'uibms-reference' ); ?></summary>
                <?php uibms_reference_render_preset_fields( $axis, $profile, 'new', array() ); ?>
                <p><button type="submit" class="button" name="uibms_reference_appearance[_preset_action]" value="<?php echo esc_attr( 'create:' . $axis . ':new' ); ?>"><?php esc_html_e( 'Create preset', 'uibms-reference' ); ?></button></p>
            </details>
        <?php endif; ?>
    </details>
    <?php
}
