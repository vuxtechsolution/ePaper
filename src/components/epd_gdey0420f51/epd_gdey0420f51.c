#include "epd_gdey0420f51.h"

#include <string.h>
#include "esp_check.h"
#include "esp_log.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

static const char *TAG = "epd";

#define SPI_HZ          (4 * 1000 * 1000)
#define CHUNK           4000            /* bytes per SPI transaction */
#define BUSY_TIMEOUT_MS 40000

static epd_config_t s_cfg;
static spi_device_handle_t s_spi;
static bool s_bus_ready;

static esp_err_t send(bool is_data, const uint8_t *buf, size_t len)
{
    gpio_set_level(s_cfg.dc, is_data);
    while (len) {
        size_t n = len > CHUNK ? CHUNK : len;
        spi_transaction_t t = { .length = n * 8, .tx_buffer = buf };
        ESP_RETURN_ON_ERROR(spi_device_polling_transmit(s_spi, &t), TAG, "spi");
        buf += n;
        len -= n;
    }
    return ESP_OK;
}

/* One command byte followed by its data bytes. */
static esp_err_t cmd(uint8_t c, const uint8_t *data, size_t len)
{
    ESP_RETURN_ON_ERROR(send(false, &c, 1), TAG, "cmd 0x%02x", c);
    return len ? send(true, data, len) : ESP_OK;
}

#define CMD(c, ...) do { \
        const uint8_t d_[] = { __VA_ARGS__ }; \
        ESP_RETURN_ON_ERROR(cmd(c, d_, sizeof(d_)), TAG, "cmd 0x%02x", c); \
    } while (0)

/* BUSY is low while the controller is working. */
static esp_err_t wait_busy(const char *what)
{
    int64_t t0 = esp_timer_get_time();
    vTaskDelay(pdMS_TO_TICKS(1));
    while (gpio_get_level(s_cfg.busy) == 0) {
        if (esp_timer_get_time() - t0 > BUSY_TIMEOUT_MS * 1000LL) {
            ESP_LOGE(TAG, "%s: busy timeout", what);
            return ESP_ERR_TIMEOUT;
        }
        vTaskDelay(pdMS_TO_TICKS(10));
    }
    ESP_LOGI(TAG, "%s: %lld ms", what, (esp_timer_get_time() - t0) / 1000);
    return ESP_OK;
}

static esp_err_t bus_init(void)
{
    gpio_config_t out = {
        .pin_bit_mask = (1ULL << s_cfg.dc) | (1ULL << s_cfg.rst),
        .mode = GPIO_MODE_OUTPUT,
    };
    gpio_config_t in = {
        .pin_bit_mask = 1ULL << s_cfg.busy,
        .mode = GPIO_MODE_INPUT,
    };
    ESP_RETURN_ON_ERROR(gpio_config(&out), TAG, "gpio out");
    ESP_RETURN_ON_ERROR(gpio_config(&in), TAG, "gpio in");
    gpio_set_level(s_cfg.rst, 1);

    spi_bus_config_t bus = {
        .sclk_io_num = s_cfg.sclk,
        .mosi_io_num = s_cfg.mosi,
        .miso_io_num = -1,
        .quadwp_io_num = -1,
        .quadhd_io_num = -1,
        .max_transfer_sz = CHUNK,
    };
    spi_device_interface_config_t dev = {
        .clock_speed_hz = SPI_HZ,
        .mode = 0,
        .spics_io_num = s_cfg.cs,
        .queue_size = 1,
    };
    ESP_RETURN_ON_ERROR(spi_bus_initialize(s_cfg.host, &bus, SPI_DMA_CH_AUTO), TAG, "bus");
    ESP_RETURN_ON_ERROR(spi_bus_add_device(s_cfg.host, &dev, &s_spi), TAG, "device");
    s_bus_ready = true;
    return ESP_OK;
}

esp_err_t epd_init(const epd_config_t *cfg)
{
    if (!s_bus_ready) {
        s_cfg = *cfg;
        ESP_RETURN_ON_ERROR(bus_init(), TAG, "bus init");
    }

    /* Hardware reset: also wakes the controller from deep sleep. */
    gpio_set_level(s_cfg.rst, 1);
    vTaskDelay(pdMS_TO_TICKS(20));
    gpio_set_level(s_cfg.rst, 0);
    vTaskDelay(pdMS_TO_TICKS(2));
    gpio_set_level(s_cfg.rst, 1);
    vTaskDelay(pdMS_TO_TICKS(20));
    ESP_RETURN_ON_ERROR(wait_busy("reset"), TAG, "reset");

    CMD(0x00, 0x0F, 0x09);                         /* panel setting: 400x300, LUT from OTP */
    CMD(0x01, 0x07, 0x00, 0x22, 0x78, 0x0A, 0x22); /* power setting */
    CMD(0x03, 0x10, 0x54, 0x44);                   /* power-off sequence */
    CMD(0x06, 0x26, 0x26, 0x26);                   /* booster soft start */
    CMD(0x30, 0x02);                               /* PLL */
    CMD(0x41, 0x00);                               /* internal temperature sensor off */
    CMD(0x50, 0x37);                               /* VCOM/data interval, white border */
    CMD(0x60, 0x02, 0x02);                         /* TCON */
    CMD(0x61, EPD_WIDTH >> 8, EPD_WIDTH & 0xFF,    /* resolution */
              EPD_HEIGHT >> 8, EPD_HEIGHT & 0xFF);
    CMD(0x65, 0x00, 0x00, 0x00, 0x00);             /* gate/source start */
    CMD(0x82, 0xAD);                               /* VCOM DC */
    CMD(0xE7, 0x1C);
    CMD(0xE3, 0x22);                               /* power saving */
    CMD(0xE0, 0x00);
    CMD(0xE9, 0x01);

    ESP_RETURN_ON_ERROR(cmd(0x04, NULL, 0), TAG, "power on");
    return wait_busy("power on");
}

esp_err_t epd_show(const uint8_t *frame)
{
    ESP_RETURN_ON_ERROR(cmd(0x10, frame, EPD_FRAME_BYTES), TAG, "write frame");
    CMD(0x12, 0x00);                               /* refresh */
    return wait_busy("refresh");
}

esp_err_t epd_sleep(void)
{
    CMD(0x02, 0x00);                               /* power off */
    ESP_RETURN_ON_ERROR(wait_busy("power off"), TAG, "power off");
    CMD(0x07, 0xA5);                               /* deep sleep */
    return ESP_OK;
}

void epd_fill(uint8_t *frame, epd_color_t c)
{
    memset(frame, c * 0x55, EPD_FRAME_BYTES);
}

void epd_set_pixel(uint8_t *frame, int x, int y, epd_color_t c)
{
    if (x < 0 || y < 0 || x >= EPD_WIDTH || y >= EPD_HEIGHT) {
        return;
    }
    int i = (y * EPD_WIDTH + x) / 4;
    int shift = 6 - 2 * (x % 4);
    frame[i] = (frame[i] & ~(0x3 << shift)) | (c << shift);
}

void epd_fill_rect(uint8_t *frame, int x, int y, int w, int h, epd_color_t c)
{
    for (int j = y; j < y + h; j++) {
        for (int i = x; i < x + w; i++) {
            epd_set_pixel(frame, i, j, c);
        }
    }
}
