#include <inttypes.h>
#include "esp_chip_info.h"
#include "esp_flash.h"
#include "esp_log.h"
#include "esp_app_desc.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

static const char *TAG = "epaper";

void app_main(void)
{
    const esp_app_desc_t *app = esp_app_get_description();
    esp_chip_info_t chip;
    uint32_t flash_size = 0;

    esp_chip_info(&chip);
    esp_flash_get_size(NULL, &flash_size);

    ESP_LOGI(TAG, "ePaper firmware %s (ESP-IDF %s)", app->version, app->idf_ver);
    ESP_LOGI(TAG, "chip rev v%d.%d, %d core(s), %" PRIu32 " MB flash",
             chip.revision / 100, chip.revision % 100, chip.cores,
             flash_size / (1024 * 1024));

    for (int i = 0;; i++) {
        ESP_LOGI(TAG, "alive %d", i);
        vTaskDelay(pdMS_TO_TICKS(2000));
    }
}
