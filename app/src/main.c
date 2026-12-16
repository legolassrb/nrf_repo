#include <zephyr/kernel.h>
#include <zephyr/drivers/gpio.h>
#include <zephyr/logging/log.h>
#include <zephyr/app_version.h> /* generated from app/VERSION */

LOG_MODULE_REGISTER(app, LOG_LEVEL_INF);

#define BLINK_PERIOD_MS 500

static const struct gpio_dt_spec led0 = GPIO_DT_SPEC_GET(DT_ALIAS(led0), gpios);
static const struct gpio_dt_spec led1 = GPIO_DT_SPEC_GET(DT_ALIAS(led1), gpios);
static const struct gpio_dt_spec btn0 = GPIO_DT_SPEC_GET(DT_ALIAS(sw0), gpios);

static struct gpio_callback btn_cb;

#if defined(CONFIG_BT)
int ble_start(void); /* src/ble.c */
#endif

static void button_pressed(const struct device *dev, struct gpio_callback *cb,
                           uint32_t pins)
{
    ARG_UNUSED(dev);
    ARG_UNUSED(cb);
    ARG_UNUSED(pins);

    gpio_pin_toggle_dt(&led1);
    LOG_INF("Button 1 pressed");
}

static int io_init(void)
{
    if (!gpio_is_ready_dt(&led0) || !gpio_is_ready_dt(&led1) ||
        !gpio_is_ready_dt(&btn0)) {
        LOG_ERR("GPIO device not ready");
        return -ENODEV;
    }

    gpio_pin_configure_dt(&led0, GPIO_OUTPUT_INACTIVE);
    gpio_pin_configure_dt(&led1, GPIO_OUTPUT_INACTIVE);
    gpio_pin_configure_dt(&btn0, GPIO_INPUT);
    gpio_pin_interrupt_configure_dt(&btn0, GPIO_INT_EDGE_TO_ACTIVE);

    gpio_init_callback(&btn_cb, button_pressed, BIT(btn0.pin));
    gpio_add_callback(btn0.port, &btn_cb);

    return 0;
}

int main(void)
{
    LOG_INF("nRF52840 starter v%s on %s", APP_VERSION_STRING, CONFIG_BOARD_TARGET);

    if (io_init() != 0) {
        return 0;
    }

#if defined(CONFIG_BT)
    if (ble_start() != 0) {
        LOG_ERR("BLE start failed");
    }
#endif

    while (1) {
        gpio_pin_toggle_dt(&led0);
        k_msleep(BLINK_PERIOD_MS);
    }

    return 0;
}
