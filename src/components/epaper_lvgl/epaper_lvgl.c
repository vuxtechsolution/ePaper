#include "epaper_lvgl.h"

#include <stdlib.h>
#include "esp_check.h"
#include "esp_log.h"
#include "esp_timer.h"

static const char *TAG = "epaper_lvgl";

#define STRIP_ROWS 40   /* LVGL render buffer: 400 x 40 x 2 bytes = 32 KB */

static epd_config_t s_pins;
static lv_display_t *s_disp;
static uint8_t *s_frame;    /* 2-bit panel frame, always holds the full screen */
static bool s_dirty;

static uint32_t tick_ms(void)
{
    return (uint32_t)(esp_timer_get_time() / 1000);
}

/* Nearest panel colour for an RGB565 pixel. Antialiased edges fall to
 * whichever side of the threshold they are closer to. */
static epd_color_t to_panel(uint16_t p)
{
    bool r = ((p >> 11) & 0x1F) >= 16;
    bool g = ((p >> 5) & 0x3F) >= 32;
    bool b = (p & 0x1F) >= 16;

    if (r && g && b) {
        return EPD_WHITE;
    }
    if (r && g) {
        return EPD_YELLOW;
    }
    if (r) {
        return EPD_RED;
    }
    return EPD_BLACK;
}

static void flush_cb(lv_display_t *disp, const lv_area_t *area, uint8_t *px_map)
{
    const uint16_t *px = (const uint16_t *)px_map;
    for (int y = area->y1; y <= area->y2; y++) {
        for (int x = area->x1; x <= area->x2; x++) {
            epd_set_pixel(s_frame, x, y, to_panel(*px++));
        }
    }
    s_dirty = true;
    lv_display_flush_ready(disp);
}

lv_display_t *epaper_lvgl_init(const epd_config_t *pins)
{
    s_pins = *pins;
    s_frame = malloc(EPD_FRAME_BYTES);
    void *strip = malloc(EPD_WIDTH * STRIP_ROWS * 2);
    if (!s_frame || !strip) {
        ESP_LOGE(TAG, "out of memory");
        return NULL;
    }
    epd_fill(s_frame, EPD_WHITE);

    lv_init();
    lv_tick_set_cb(tick_ms);

    s_disp = lv_display_create(EPD_WIDTH, EPD_HEIGHT);
    lv_display_set_color_format(s_disp, LV_COLOR_FORMAT_RGB565);
    lv_display_set_buffers(s_disp, strip, NULL, EPD_WIDTH * STRIP_ROWS * 2,
                           LV_DISPLAY_RENDER_MODE_PARTIAL);
    lv_display_set_flush_cb(s_disp, flush_cb);
    return s_disp;
}

esp_err_t epaper_lvgl_refresh(void)
{
    int64_t t0 = esp_timer_get_time();
    lv_refr_now(s_disp);
    ESP_LOGI(TAG, "render: %lld ms", (esp_timer_get_time() - t0) / 1000);

    if (!s_dirty) {
        ESP_LOGI(TAG, "nothing changed, panel not refreshed");
        return ESP_OK;
    }
    s_dirty = false;
    ESP_RETURN_ON_ERROR(epd_init(&s_pins), TAG, "init");
    ESP_RETURN_ON_ERROR(epd_show(s_frame), TAG, "show");
    return epd_sleep();
}
