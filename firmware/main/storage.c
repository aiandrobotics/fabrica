#include <stdio.h>
#include <stdint.h>
#include <stdbool.h>
#include <string.h>
#include <stddef.h>

#include "config.h"
#include "command.h"
#include "storage.h"

#ifdef ESP_PLATFORM
#include "nvs_flash.h"
#include "nvs.h"
#include "esp_log.h"

static const char *TAG = "FABRICA_STORAGE";
#else
/* Host testing mock storage */
typedef struct {
    char key[32];
    uint8_t data[256];
    size_t size;
    bool exists;
} mock_nvs_entry_t;

#define MOCK_NVS_MAX_ENTRIES 16
static mock_nvs_entry_t s_mock_nvs[MOCK_NVS_MAX_ENTRIES];
#endif

static volatile bool s_nvs_fault = false;

bool storage_has_fault(void)
{
    return s_nvs_fault;
}

/* ========================================================================= */
/* CRC32 Integrity Checksum Engine (IEEE 802.3 Standard)                     */
/* ========================================================================= */

/**
 * @brief Calculate standard IEEE 802.3 32-bit CRC.
 *        Polynomial: 0xEDB88320 (reversed 0x04C11DB7)
 */
static uint32_t crc32_ieee(const uint8_t *data, size_t len)
{
    uint32_t crc = 0xFFFFFFFFU;
    for (size_t i = 0; i < len; i++) {
        crc ^= data[i];
        for (int j = 0; j < 8; j++) {
            if (crc & 1U) {
                crc = (crc >> 1) ^ 0xEDB88320U;
            } else {
                crc = crc >> 1;
            }
        }
    }
    return ~crc;
}

/**
 * @brief Compute the IEEE 802.3 32-bit CRC checksum over a folding routine structure.
 *
 * Computes the checksum over all bytes preceding the `checksum` field in `fold_routine_t`.
 *
 * @param routine Pointer to fold_routine_t.
 * @return 32-bit computed CRC32 value.
 */
uint32_t storage_compute_crc32(const fold_routine_t *routine)
{
    if (routine == NULL) {
        return 0;
    }
    /* Calculate CRC over all struct bytes preceding the checksum field */
    size_t payload_len = offsetof(fold_routine_t, checksum);
    return crc32_ieee((const uint8_t *)routine, payload_len);
}

/* ========================================================================= */
/* Helper Functions                                                          */
/* ========================================================================= */

/**
 * @brief Generate the NVS key string corresponding to a preset ID.
 *
 * Formats keys as "preset_1", "preset_2", etc.
 *
 * @param preset_id Preset index (1 to 4).
 * @param key_buf Destination buffer for key string.
 * @param max_len Maximum length of key_buf.
 * @return ESP_OK on success, ESP_ERR_INVALID_ARG if parameters are invalid.
 */
static esp_err_t get_preset_key(uint8_t preset_id, char *key_buf, size_t max_len)
{
    if (preset_id < 1 || preset_id > TOTAL_PRESET_COUNT || key_buf == NULL) {
        return ESP_ERR_INVALID_ARG;
    }
    snprintf(key_buf, max_len, "%s%u", STORAGE_PRESET_KEY_PREFIX, (unsigned int)preset_id);
    return ESP_OK;
}

/* ========================================================================= */
/* Factory Default Folding Sequences                                         */
/* ========================================================================= */

/**
 * @brief Populate a routine structure with factory default folding steps.
 *
 * Factory Presets:
 *   - Preset 1: Adult T-Shirt (4 steps: Left -> Right -> Bottom -> Top)
 *   - Preset 2: Long-Sleeve Shirt (5 steps: Parallel sleeves -> Top -> Left -> Right -> Bottom)
 *   - Preset 3: Trousers / Jeans (3 steps: Vertical fold -> Bottom fold -> Top fold)
 *   - Preset 4: Towel / Linen (4 steps: Half fold -> Quarter fold -> Bottom fold -> Top fold)
 *
 * @param preset_id Target preset (1 to 4).
 * @param routine Pointer to destination fold_routine_t structure.
 * @return ESP_OK on success, ESP_ERR_INVALID_ARG if preset_id is invalid or routine is NULL.
 */
esp_err_t storage_get_default_routine(uint8_t preset_id, fold_routine_t *routine)
{
    if (preset_id < 1 || preset_id > TOTAL_PRESET_COUNT || routine == NULL) {
        return ESP_ERR_INVALID_ARG;
    }

    memset(routine, 0, sizeof(fold_routine_t));

    switch (preset_id) {
        case 1:
            /* Preset 1: Adult T-Shirt (4 Steps: Left Wing -> Right Wing -> Bottom -> Top) */
            routine->step_count = 4;
            /* Step 1: Full left wing fold (R4C1 Ch 0 + R2C1 Ch 1) */
            routine->steps[0].motor_count = 2;
            routine->steps[0].motor_ids[0] = SERVO_CH_R4C1_LEFT_BOT;
            routine->steps[0].motor_ids[1] = SERVO_CH_R2C1_LEFT_TOP;
            /* Step 2: Full right wing fold (R3C3 Ch 2 + R1C3 Ch 3) */
            routine->steps[1].motor_count = 2;
            routine->steps[1].motor_ids[0] = SERVO_CH_R3C3_RIGHT_BOT;
            routine->steps[1].motor_ids[1] = SERVO_CH_R1C3_RIGHT_TOP;
            /* Step 3: Bottom / hem fold (R4C2 Ch 6) */
            routine->steps[2].motor_count = 1;
            routine->steps[2].motor_ids[0] = SERVO_CH_R4C2_BOTTOM;
            /* Step 4: Top / collar fold (R1C2 Ch 4) */
            routine->steps[3].motor_count = 1;
            routine->steps[3].motor_ids[0] = SERVO_CH_R1C2_TOP;
            break;

        case 2:
            /* Preset 2: Long-Sleeve Shirt (5 Steps: Top Sleeves -> Top -> Left Wing -> Right Wing -> Bottom) */
            routine->step_count = 5;
            /* Step 1: Parallel top sleeve folds (R2C1 Ch 1 + R1C3 Ch 3) */
            routine->steps[0].motor_count = 2;
            routine->steps[0].motor_ids[0] = SERVO_CH_R2C1_LEFT_TOP;
            routine->steps[0].motor_ids[1] = SERVO_CH_R1C3_RIGHT_TOP;
            /* Step 2: Top collar fold (R1C2 Ch 4) */
            routine->steps[1].motor_count = 1;
            routine->steps[1].motor_ids[0] = SERVO_CH_R1C2_TOP;
            /* Step 3: Left body fold (R4C1 Ch 0 + R2C1 Ch 1) */
            routine->steps[2].motor_count = 2;
            routine->steps[2].motor_ids[0] = SERVO_CH_R4C1_LEFT_BOT;
            routine->steps[2].motor_ids[1] = SERVO_CH_R2C1_LEFT_TOP;
            /* Step 4: Right body fold (R3C3 Ch 2 + R1C3 Ch 3) */
            routine->steps[3].motor_count = 2;
            routine->steps[3].motor_ids[0] = SERVO_CH_R3C3_RIGHT_BOT;
            routine->steps[3].motor_ids[1] = SERVO_CH_R1C3_RIGHT_TOP;
            /* Step 5: Bottom fold (R4C2 Ch 6) */
            routine->steps[4].motor_count = 1;
            routine->steps[4].motor_ids[0] = SERVO_CH_R4C2_BOTTOM;
            break;

        case 3:
            /* Preset 3: Trousers / Jeans (3 Steps: Left Vertical -> Bottom -> Top) */
            routine->step_count = 3;
            /* Step 1: Vertical fold (R4C1 Ch 0 + R2C1 Ch 1) */
            routine->steps[0].motor_count = 2;
            routine->steps[0].motor_ids[0] = SERVO_CH_R4C1_LEFT_BOT;
            routine->steps[0].motor_ids[1] = SERVO_CH_R2C1_LEFT_TOP;
            /* Step 2: Bottom fold (R4C2 Ch 6) */
            routine->steps[1].motor_count = 1;
            routine->steps[1].motor_ids[0] = SERVO_CH_R4C2_BOTTOM;
            /* Step 3: Top waistband fold (R1C2 Ch 4) */
            routine->steps[2].motor_count = 1;
            routine->steps[2].motor_ids[0] = SERVO_CH_R1C2_TOP;
            break;

        case 4:
            /* Preset 4: Towel / Linen (4 Steps: Left -> Right -> Bottom -> Mid + Top) */
            routine->step_count = 4;
            /* Step 1: Left half fold (R4C1 Ch 0 + R2C1 Ch 1) */
            routine->steps[0].motor_count = 2;
            routine->steps[0].motor_ids[0] = SERVO_CH_R4C1_LEFT_BOT;
            routine->steps[0].motor_ids[1] = SERVO_CH_R2C1_LEFT_TOP;
            /* Step 2: Right quarter fold (R3C3 Ch 2 + R1C3 Ch 3) */
            routine->steps[1].motor_count = 2;
            routine->steps[1].motor_ids[0] = SERVO_CH_R3C3_RIGHT_BOT;
            routine->steps[1].motor_ids[1] = SERVO_CH_R1C3_RIGHT_TOP;
            /* Step 3: Bottom fold (R4C2 Ch 6) */
            routine->steps[2].motor_count = 1;
            routine->steps[2].motor_ids[0] = SERVO_CH_R4C2_BOTTOM;
            /* Step 4: Mid + Top final fold (R2C2 Ch 5 + R1C2 Ch 4) */
            routine->steps[3].motor_count = 2;
            routine->steps[3].motor_ids[0] = SERVO_CH_R2C2_MID;
            routine->steps[3].motor_ids[1] = SERVO_CH_R1C2_TOP;
            break;

        default:
            return ESP_ERR_INVALID_ARG;
    }

    /* Compute CRC for default routine */
    routine->checksum = storage_compute_crc32(routine);
    return ESP_OK;
}

/* ========================================================================= */
/* NVS CRUD Storage Operations                                               */
/* ========================================================================= */

/**
 * @brief Save a folding routine to Non-Volatile Storage (NVS) with CRC32 protection.
 *
 * Automatically recomputes the CRC32 checksum before persisting as a binary blob.
 *
 * @param preset_id Target preset slot (1 to 4).
 * @param routine Pointer to fold_routine_t structure to save.
 * @return ESP_OK on success, or an NVS write error code.
 */
esp_err_t storage_save_routine(uint8_t preset_id, const fold_routine_t *routine)
{
    if (preset_id < 1 || preset_id > TOTAL_PRESET_COUNT || routine == NULL) {
        return ESP_ERR_INVALID_ARG;
    }

    if (routine->step_count > MAX_STEPS_PER_ROUTINE) {
        return ESP_ERR_INVALID_ARG;
    }

    char key[16];
    esp_err_t err = get_preset_key(preset_id, key, sizeof(key));
    if (err != ESP_OK) {
        return err;
    }

    /* Create copy to update checksum */
    fold_routine_t to_save = *routine;
    to_save.checksum = storage_compute_crc32(&to_save);

#ifdef ESP_PLATFORM
    nvs_handle_t handle;
    err = nvs_open(STORAGE_NVS_NAMESPACE, NVS_READWRITE, &handle);
    if (err != ESP_OK) {
        ESP_LOGE(TAG, "Failed to open NVS namespace '%s' for writing: %s",
                 STORAGE_NVS_NAMESPACE, esp_err_to_name(err));
        return err;
    }

    err = nvs_set_blob(handle, key, &to_save, sizeof(fold_routine_t));
    if (err == ESP_OK) {
        err = nvs_commit(handle);
    }
    nvs_close(handle);

    if (err == ESP_OK) {
        s_nvs_fault = false;
        ESP_LOGI(TAG, "Saved Preset %d to NVS (Steps: %d, CRC: 0x%08" PRIX32 ")",
                 preset_id, to_save.step_count, to_save.checksum);
    } else {
        s_nvs_fault = true;
        ESP_LOGE(TAG, "Failed to commit Preset %d blob to NVS: %s",
                 preset_id, esp_err_to_name(err));
    }
    return err;
#else
    /* Host Mock Implementation */
    for (int i = 0; i < MOCK_NVS_MAX_ENTRIES; i++) {
        if (s_mock_nvs[i].exists && strcmp(s_mock_nvs[i].key, key) == 0) {
            memcpy(s_mock_nvs[i].data, &to_save, sizeof(fold_routine_t));
            s_mock_nvs[i].size = sizeof(fold_routine_t);
            return ESP_OK;
        }
    }
    for (int i = 0; i < MOCK_NVS_MAX_ENTRIES; i++) {
        if (!s_mock_nvs[i].exists) {
            strncpy(s_mock_nvs[i].key, key, sizeof(s_mock_nvs[i].key) - 1);
            memcpy(s_mock_nvs[i].data, &to_save, sizeof(fold_routine_t));
            s_mock_nvs[i].size = sizeof(fold_routine_t);
            s_mock_nvs[i].exists = true;
            return ESP_OK;
        }
    }
    return ESP_ERR_NO_MEM;
#endif
}

/**
 * @brief Load a folding routine from NVS and verify its CRC32 integrity.
 *
 * If the entry is not found or fails CRC validation, automatically restores and returns
 * the factory default sequence for that preset slot to ensure fault tolerance.
 *
 * @param preset_id Target preset slot (1 to 4).
 * @param routine Pointer to destination fold_routine_t buffer.
 * @return ESP_OK on clean load or factory fallback, ESP_ERR_INVALID_CRC if corruption was recovered.
 */
esp_err_t storage_load_routine(uint8_t preset_id, fold_routine_t *routine)
{
    if (preset_id < 1 || preset_id > TOTAL_PRESET_COUNT || routine == NULL) {
        return ESP_ERR_INVALID_ARG;
    }

    char key[16];
    esp_err_t err = get_preset_key(preset_id, key, sizeof(key));
    if (err != ESP_OK) {
        return err;
    }

#ifdef ESP_PLATFORM
    nvs_handle_t handle;
    err = nvs_open(STORAGE_NVS_NAMESPACE, NVS_READONLY, &handle);
    if (err != ESP_OK) {
        /* If namespace doesn't exist yet, fall back to safe default */
        storage_get_default_routine(preset_id, routine);
        return err;
    }

    size_t required_size = sizeof(fold_routine_t);
    err = nvs_get_blob(handle, key, routine, &required_size);
    nvs_close(handle);

    if (err != ESP_OK || required_size != sizeof(fold_routine_t)) {
        ESP_LOGW(TAG, "Preset %d not found in NVS (or size mismatch), loading factory default...", preset_id);
        storage_get_default_routine(preset_id, routine);
        return (err == ESP_ERR_NVS_NOT_FOUND) ? ESP_OK : err;
    }
#else
    /* Host Mock Implementation */
    bool found = false;
    for (int i = 0; i < MOCK_NVS_MAX_ENTRIES; i++) {
        if (s_mock_nvs[i].exists && strcmp(s_mock_nvs[i].key, key) == 0) {
            if (s_mock_nvs[i].size != sizeof(fold_routine_t)) {
                storage_get_default_routine(preset_id, routine);
                return ESP_ERR_INVALID_SIZE;
            }
            memcpy(routine, s_mock_nvs[i].data, sizeof(fold_routine_t));
            found = true;
            break;
        }
    }
    if (!found) {
        storage_get_default_routine(preset_id, routine);
        return ESP_OK;
    }
#endif

    /* Verify CRC32 Integrity */
    uint32_t computed_crc = storage_compute_crc32(routine);
    if (computed_crc != routine->checksum) {
        s_nvs_fault = true;
#ifdef ESP_PLATFORM
        ESP_LOGE(TAG, "CRC error on Preset %d! Expected 0x%08" PRIX32 ", Got 0x%08" PRIX32 ". Restoring default...",
                 preset_id, routine->checksum, computed_crc);
#endif
        /* Fall back to safe default routine on corrupted flash data */
        storage_get_default_routine(preset_id, routine);
        return ESP_ERR_INVALID_CRC;
    }

    return ESP_OK;
}

/* ========================================================================= */
/* Factory Defaults Seeding & Initialization                                 */
/* ========================================================================= */

/**
 * @brief Seed factory default folding sequences for Presets 1..4 into NVS flash.
 *
 * Marks the initialization flag in NVS to prevent redundant writes on subsequent boots.
 *
 * @return ESP_OK on success, or an error code on failure.
 */
esp_err_t storage_init_factory_defaults(void)
{
#ifdef ESP_PLATFORM
    ESP_LOGI(TAG, "Seeding factory default folding presets into NVS...");
#endif

    for (uint8_t id = 1; id <= TOTAL_PRESET_COUNT; id++) {
        fold_routine_t def_routine;
        esp_err_t err = storage_get_default_routine(id, &def_routine);
        if (err != ESP_OK) {
            return err;
        }
        err = storage_save_routine(id, &def_routine);
        if (err != ESP_OK) {
            return err;
        }
    }

#ifdef ESP_PLATFORM
    nvs_handle_t handle;
    esp_err_t err = nvs_open(STORAGE_NVS_NAMESPACE, NVS_READWRITE, &handle);
    if (err == ESP_OK) {
        uint8_t init_val = 1;
        nvs_set_u8(handle, STORAGE_INIT_KEY, init_val);
        nvs_commit(handle);
        nvs_close(handle);
    }
#else
    for (int i = 0; i < MOCK_NVS_MAX_ENTRIES; i++) {
        if (s_mock_nvs[i].exists && strcmp(s_mock_nvs[i].key, STORAGE_INIT_KEY) == 0) {
            s_mock_nvs[i].data[0] = 1;
            s_mock_nvs[i].size = 1;
            return ESP_OK;
        }
    }
    for (int i = 0; i < MOCK_NVS_MAX_ENTRIES; i++) {
        if (!s_mock_nvs[i].exists) {
            strncpy(s_mock_nvs[i].key, STORAGE_INIT_KEY, sizeof(s_mock_nvs[i].key) - 1);
            s_mock_nvs[i].data[0] = 1;
            s_mock_nvs[i].size = 1;
            s_mock_nvs[i].exists = true;
            return ESP_OK;
        }
    }
#endif

    return ESP_OK;
}

/**
 * @brief Initialize the NVS flash partition and seed factory defaults if first boot.
 *
 * Automatically recovers from truncated partitions or version changes by reformatting.
 *
 * @return ESP_OK on success, or an ESP-IDF error code.
 */
esp_err_t storage_init(void)
{
#ifdef ESP_PLATFORM
    ESP_LOGI(TAG, "Initializing ESP-IDF NVS Flash subsystem...");

    esp_err_t err = nvs_flash_init();
    if (err == ESP_ERR_NVS_NO_FREE_PAGES || err == ESP_ERR_NVS_NEW_VERSION_FOUND) {
        ESP_LOGW(TAG, "NVS partition truncated or version updated. Erasing and re-initializing...");
        err = nvs_flash_erase();
        if (err != ESP_OK) {
            ESP_LOGE(TAG, "Failed to erase NVS partition: %s", esp_err_to_name(err));
            return err;
        }
        err = nvs_flash_init();
        if (err != ESP_OK) {
            ESP_LOGE(TAG, "Failed to initialize NVS flash after erase: %s", esp_err_to_name(err));
            return err;
        }
    } else if (err != ESP_OK) {
        ESP_LOGE(TAG, "NVS Flash initialization failed: %s", esp_err_to_name(err));
        return err;
    }

    /* Check if factory defaults have been seeded */
    nvs_handle_t handle;
    err = nvs_open(STORAGE_NVS_NAMESPACE, NVS_READONLY, &handle);
    bool need_seed = false;
    if (err == ESP_ERR_NVS_NOT_FOUND) {
        need_seed = true;
    } else if (err == ESP_OK) {
        uint8_t init_val = 0;
        err = nvs_get_u8(handle, STORAGE_INIT_KEY, &init_val);
        if (err != ESP_OK || init_val != 1) {
            need_seed = true;
        }
        nvs_close(handle);
    } else {
        need_seed = true;
    }

    if (need_seed) {
        ESP_LOGI(TAG, "First boot detected (NVS uninitialized). Seeding factory presets...");
        err = storage_init_factory_defaults();
        if (err != ESP_OK) {
            s_nvs_fault = true;
            ESP_LOGE(TAG, "Failed to seed factory defaults: %s", esp_err_to_name(err));
            return err;
        }
    }

    s_nvs_fault = false;
    ESP_LOGI(TAG, "Storage Subsystem initialized successfully.");
    return ESP_OK;
#else
    /* Host Mock Initialization */
    s_nvs_fault = false;
    bool need_seed = !storage_mock_key_exists(STORAGE_INIT_KEY);
    if (need_seed) {
        return storage_init_factory_defaults();
    }
    return ESP_OK;
#endif
}

/* ========================================================================= */
/* Test Harness Mock Helper Functions (Host-Only)                            */
/* ========================================================================= */
#ifndef ESP_PLATFORM
/**
 * @brief Reset mock NVS entries for host testing.
 */
void storage_mock_reset(void)
{
    memset(s_mock_nvs, 0, sizeof(s_mock_nvs));
    s_nvs_fault = false;
}

/**
 * @brief Inject byte-level corruption into a mock NVS entry to test CRC recovery.
 *
 * @param key Key name of target entry.
 * @param byte_offset Offset within stored blob to invert.
 */
void storage_mock_corrupt_key(const char *key, size_t byte_offset)
{
    for (int i = 0; i < MOCK_NVS_MAX_ENTRIES; i++) {
        if (s_mock_nvs[i].exists && strcmp(s_mock_nvs[i].key, key) == 0) {
            if (byte_offset < s_mock_nvs[i].size) {
                s_mock_nvs[i].data[byte_offset] ^= 0xFF; /* Invert byte to corrupt */
            }
            return;
        }
    }
}

/**
 * @brief Remove a key from mock NVS storage to test missing-key fallback.
 *
 * @param key Key name to erase.
 */
void storage_mock_erase_key(const char *key)
{
    for (int i = 0; i < MOCK_NVS_MAX_ENTRIES; i++) {
        if (s_mock_nvs[i].exists && strcmp(s_mock_nvs[i].key, key) == 0) {
            s_mock_nvs[i].exists = false;
            memset(s_mock_nvs[i].data, 0, sizeof(s_mock_nvs[i].data));
            return;
        }
    }
}

/**
 * @brief Check if a key exists in mock NVS storage.
 *
 * @param key Key name to look up.
 * @return true if key exists, false otherwise.
 */
bool storage_mock_key_exists(const char *key)
{
    for (int i = 0; i < MOCK_NVS_MAX_ENTRIES; i++) {
        if (s_mock_nvs[i].exists && strcmp(s_mock_nvs[i].key, key) == 0) {
            return true;
        }
    }
    return false;
}
#endif
