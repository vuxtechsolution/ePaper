idf_component_register(SRCS "epaper_lvgl.c"
                       INCLUDE_DIRS "include"
                       REQUIRES lvgl epd_gdey0420f51
                       PRIV_REQUIRES esp_timer)
