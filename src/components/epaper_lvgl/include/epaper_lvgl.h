/*
 * LVGL display port for the GDEY0420F51 e-paper panel.
 *
 * LVGL renders in RGB565 into a small strip buffer. Each pixel is mapped to
 * the nearest panel colour (black, white, yellow, red) and stored in a full
 * 2-bit frame. The panel only refreshes when epaper_lvgl_refresh() is called
 * and something changed: a refresh takes about 30 s, so there is no
 * animation, only on-demand updates.
 *
 * Use these colours in the UI so they map exactly:
 *   lv_color_black(), lv_color_white(), EPAPER_RED, EPAPER_YELLOW
 */
#pragma once

#include "epd_gdey0420f51.h"
#include "esp_err.h"
#include "lvgl.h"

#define EPAPER_RED    lv_color_hex(0xFF0000)
#define EPAPER_YELLOW lv_color_hex(0xFFFF00)

/* Initialise LVGL and the panel port. Returns the LVGL display. */
lv_display_t *epaper_lvgl_init(const epd_config_t *pins);

/* Render pending LVGL changes and, if anything changed, refresh the panel
 * and put it back to sleep. Blocks for the whole refresh. */
esp_err_t epaper_lvgl_refresh(void);
