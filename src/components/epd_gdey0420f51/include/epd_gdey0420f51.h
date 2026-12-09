/*
 * Driver for the Good Display GDEY0420F51: 4.2" e-paper, 400x300,
 * 4 colours (black, white, yellow, red), 4-wire SPI.
 *
 * Frame format: 2 bits per pixel, rows top to bottom, 4 pixels per byte,
 * leftmost pixel in the top two bits. 400 * 300 / 4 = 30000 bytes.
 */
#pragma once

#include <stdint.h>
#include "driver/gpio.h"
#include "driver/spi_master.h"
#include "esp_err.h"

#define EPD_WIDTH       400
#define EPD_HEIGHT      300
#define EPD_FRAME_BYTES (EPD_WIDTH * EPD_HEIGHT / 4)

typedef enum {
    EPD_BLACK  = 0x0,
    EPD_WHITE  = 0x1,
    EPD_YELLOW = 0x2,
    EPD_RED    = 0x3,
} epd_color_t;

typedef struct {
    spi_host_device_t host;
    gpio_num_t sclk, mosi, cs, dc, rst, busy;
} epd_config_t;

/* Set up SPI and GPIOs, reset the panel and send the init sequence. */
esp_err_t epd_init(const epd_config_t *cfg);

/* Send a full frame (EPD_FRAME_BYTES) and refresh. Blocks for the whole
 * refresh, about 28 s on this panel. */
esp_err_t epd_show(const uint8_t *frame);

/* Turn off the panel's high voltages and put the controller in deep sleep.
 * The image stays on screen. Call epd_init() again before the next frame. */
esp_err_t epd_sleep(void);

/* Frame buffer helpers. */
void epd_fill(uint8_t *frame, epd_color_t c);
void epd_set_pixel(uint8_t *frame, int x, int y, epd_color_t c);
void epd_fill_rect(uint8_t *frame, int x, int y, int w, int h, epd_color_t c);
