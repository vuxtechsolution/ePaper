#include <inttypes.h>
#include <stdlib.h>
#include "esp_app_desc.h"
#include "esp_chip_info.h"
#include "esp_flash.h"
#include "esp_log.h"
#include "epd_gdey0420f51.h"

static const char *TAG = "epaper";

/* Pin map: see docs/hardware/ */
static const epd_config_t EPD_PINS = {
    .host = SPI2_HOST,
    .sclk = GPIO_NUM_4,
    .mosi = GPIO_NUM_5,
    .dc   = GPIO_NUM_6,
    .rst  = GPIO_NUM_7,
    .busy = GPIO_NUM_8,
    .cs   = GPIO_NUM_10,
};

/* Test pattern: four vertical colour bars (black, white, yellow, red) with a
 * black frame around the screen and a red marker square at the top-left
 * corner (x=0, y=0) to show the orientation. */
static void draw_test_pattern(uint8_t *f)
{
    const epd_color_t bars[] = { EPD_BLACK, EPD_WHITE, EPD_YELLOW, EPD_RED };
    int w = EPD_WIDTH / 4;

    for (int i = 0; i < 4; i++) {
        epd_fill_rect(f, i * w, 0, w, EPD_HEIGHT, bars[i]);
    }
    /* frame */
    epd_fill_rect(f, 0, 0, EPD_WIDTH, 4, EPD_BLACK);
    epd_fill_rect(f, 0, EPD_HEIGHT - 4, EPD_WIDTH, 4, EPD_BLACK);
    epd_fill_rect(f, 0, 0, 4, EPD_HEIGHT, EPD_BLACK);
    epd_fill_rect(f, EPD_WIDTH - 4, 0, 4, EPD_HEIGHT, EPD_BLACK);
    /* orientation marker: red square on white, top-left */
    epd_fill_rect(f, 12, 12, 50, 50, EPD_WHITE);
    epd_fill_rect(f, 20, 20, 34, 34, EPD_RED);
}

void app_main(void)
{
    const esp_app_desc_t *app = esp_app_get_description();
    ESP_LOGI(TAG, "ePaper firmware %s (ESP-IDF %s)", app->version, app->idf_ver);

    uint8_t *frame = malloc(EPD_FRAME_BYTES);
    if (!frame) {
        ESP_LOGE(TAG, "no memory for frame");
        return;
    }
    draw_test_pattern(frame);

    ESP_ERROR_CHECK(epd_init(&EPD_PINS));
    ESP_ERROR_CHECK(epd_show(frame));
    ESP_ERROR_CHECK(epd_sleep());
    free(frame);
    ESP_LOGI(TAG, "done: test pattern on screen, panel asleep");
}
