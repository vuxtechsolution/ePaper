#include "esp_app_desc.h"
#include "esp_log.h"
#include "epaper_lvgl.h"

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

static lv_obj_t *label(lv_obj_t *parent, const char *text,
                       const lv_font_t *font, lv_color_t color)
{
    lv_obj_t *l = lv_label_create(parent);
    lv_label_set_text(l, text);
    lv_obj_set_style_text_font(l, font, 0);
    lv_obj_set_style_text_color(l, color, 0);
    return l;
}

/* First LVGL screen: uses all 4 colours, text in 3 sizes and one widget. */
static void build_ui(const esp_app_desc_t *app)
{
    lv_obj_t *scr = lv_screen_active();
    lv_obj_set_style_bg_color(scr, lv_color_white(), 0);

    lv_obj_t *title = label(scr, "Hello, e-paper!", &lv_font_montserrat_32, lv_color_black());
    lv_obj_align(title, LV_ALIGN_TOP_LEFT, 16, 14);

    lv_obj_t *rule = lv_obj_create(scr);
    lv_obj_remove_style_all(rule);
    lv_obj_set_size(rule, 368, 4);
    lv_obj_set_style_bg_color(rule, EPAPER_RED, 0);
    lv_obj_set_style_bg_opa(rule, LV_OPA_COVER, 0);
    lv_obj_align(rule, LV_ALIGN_TOP_LEFT, 16, 60);

    lv_obj_t *card = lv_obj_create(scr);
    lv_obj_remove_style_all(card);
    lv_obj_set_size(card, 368, 90);
    lv_obj_set_style_bg_color(card, EPAPER_YELLOW, 0);
    lv_obj_set_style_bg_opa(card, LV_OPA_COVER, 0);
    lv_obj_set_style_radius(card, 10, 0);
    lv_obj_set_style_border_color(card, lv_color_black(), 0);
    lv_obj_set_style_border_width(card, 2, 0);
    lv_obj_align(card, LV_ALIGN_TOP_LEFT, 16, 80);

    lv_obj_t *l1 = label(card, "", &lv_font_montserrat_24, lv_color_black());
    lv_label_set_text_fmt(l1, "LVGL %d.%d.%d", LVGL_VERSION_MAJOR, LVGL_VERSION_MINOR, LVGL_VERSION_PATCH);
    lv_obj_align(l1, LV_ALIGN_TOP_LEFT, 14, 12);
    lv_obj_t *l2 = label(card, "", &lv_font_montserrat_16, lv_color_black());
    lv_label_set_text_fmt(l2, "ESP-IDF %s  |  fw %s", app->idf_ver, app->version);
    lv_obj_align(l2, LV_ALIGN_BOTTOM_LEFT, 14, -12);

    lv_obj_t *l3 = label(scr, "Black  White  Red  Yellow", &lv_font_montserrat_24, EPAPER_RED);
    lv_obj_align(l3, LV_ALIGN_TOP_LEFT, 16, 186);

    lv_obj_t *bar = lv_bar_create(scr);
    lv_obj_set_size(bar, 368, 28);
    lv_bar_set_value(bar, 70, LV_ANIM_OFF);
    lv_obj_set_style_radius(bar, 6, 0);
    lv_obj_set_style_radius(bar, 6, LV_PART_INDICATOR);
    lv_obj_set_style_bg_color(bar, lv_color_white(), 0);
    lv_obj_set_style_bg_opa(bar, LV_OPA_COVER, 0);
    lv_obj_set_style_border_color(bar, lv_color_black(), 0);
    lv_obj_set_style_border_width(bar, 2, 0);
    lv_obj_set_style_pad_all(bar, 4, 0);
    lv_obj_set_style_bg_color(bar, lv_color_black(), LV_PART_INDICATOR);
    lv_obj_align(bar, LV_ALIGN_TOP_LEFT, 16, 236);
}

void app_main(void)
{
    const esp_app_desc_t *app = esp_app_get_description();
    ESP_LOGI(TAG, "ePaper firmware %s (ESP-IDF %s, LVGL %d.%d.%d)", app->version, app->idf_ver,
             LVGL_VERSION_MAJOR, LVGL_VERSION_MINOR, LVGL_VERSION_PATCH);

    if (!epaper_lvgl_init(&EPD_PINS)) {
        return;
    }
    build_ui(app);
    ESP_ERROR_CHECK(epaper_lvgl_refresh());
    ESP_LOGI(TAG, "done: LVGL screen on panel, panel asleep");
}
