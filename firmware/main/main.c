#include "board_pins.h"
#include "epoch.h"
#include "esp_log.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "protocol.h"

#define CONTROL_HZ 100
#define CONTROL_CORE 1
#define COMMS_CORE 0

static const char *TAG = "reativa";
static epoch_state_t s_epoch;

static void control_task(void *arg)
{
    (void)arg;
    TickType_t last = xTaskGetTickCount();
    const TickType_t period = pdMS_TO_TICKS(1000 / CONTROL_HZ);
    for (;;) {
        xTaskDelayUntil(&last, period);
    }
}

static void comms_task(void *arg)
{
    (void)arg;
    for (;;) {
        vTaskDelay(pdMS_TO_TICKS(1000));
    }
}

void app_main(void)
{
    epoch_init(&s_epoch);
    ESP_LOGI(TAG, "protocolo v%d, epoch %lu, LED no GPIO%d", PROTO_VERSION, (unsigned long)s_epoch.world_epoch, PIN_STATUS_LED);
    xTaskCreatePinnedToCore(control_task, "control", 4096, NULL, configMAX_PRIORITIES - 2, NULL, CONTROL_CORE);
    xTaskCreatePinnedToCore(comms_task, "comms", 6144, NULL, 5, NULL, COMMS_CORE);
}
