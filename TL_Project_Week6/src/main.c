#include <zephyr/kernel.h>
#include <zephyr/sys/printk.h>
#include <dk_buttons_and_leds.h>
#include "confusion.h"
#include "mitattu_data.h"

static void button_changed(uint32_t button_state, uint32_t has_changed)
{
    uint32_t pressed = button_state & has_changed;

    if (pressed & DK_BTN1_MSK) {
        printConfusionMatrix();
    }

    if (pressed & DK_BTN2_MSK) {
        toggleModelAndClassify();
    }

    if (pressed & DK_BTN4_MSK) {
        classifyAllFetchedData();
    }
}

int main(void)
{
    int err = dk_buttons_init(button_changed);
    if (err) {
        printk("Painikkeiden alustus epaonnistui (virhe %d)\n", err);
        return 0;
    }

    printk("\n=== TL_Project_Week6 (Data haettu: measurements.php) ===\n");
    printk("Ladattu %d valmiiksi mitattua rivia.\n", MITATTU_DATA_COUNT);
    printk("Button 1: Tulosta Confusion Matrix\n");
    printk("Button 2: Vaihda malli (K-means <-> Random Forest) ja luokittele\n");
    printk("Button 4: Luokittele kaikki haetut rivit uudelleen\n\n");

    classifyAllFetchedData();

    while (1) {
        k_sleep(K_MSEC(500));
    }

    return 0;
}
