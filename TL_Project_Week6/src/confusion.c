#include <zephyr/kernel.h>
#include <zephyr/sys/printk.h>
#include <stdint.h>
#include "confusion.h"
#include "keskipisteet.h"
#include "random_forest_model.h"
#include "mitattu_data.h"

static int CM[6][6];
static int active_model = USE_RANDOM_FOREST;
"K-means luokittelu"
static int classify_kmeans(int x, int y, int z)
{
    int best_class = 0;
    int64_t min_dist2 = INT64_MAX;

    for (int i = 0; i < 6; i++) {
        int64_t dx = (int64_t)x - (int64_t)CP[i][0];
        int64_t dy = (int64_t)y - (int64_t)CP[i][1];
        int64_t dz = (int64_t)z - (int64_t)CP[i][2];
        int64_t dist2 = dx * dx + dy * dy + dz * dz;

        if (dist2 < min_dist2) {
            min_dist2 = dist2;
            best_class = i;
        }
    }
    return best_class;
}

static int classify_sample(int x, int y, int z)
{
    if (active_model == 1) {
        int xyz[3] = {x, y, z};
        return rf_predict(xyz);
    }
    return classify_kmeans(x, y, z);
}

void resetConfusionMatrix(void)
{
    for (int i = 0; i < 6; i++) {
        for (int j = 0; j < 6; j++) {
            CM[i][j] = 0;
        }
    }
}

void printConfusionMatrix(void)
{
    printk("Malli: %s (rivit: %d)\n",
           active_model ? "Random Forest" : "K-means",
           MITATTU_DATA_COUNT);
    printk("CM_START\n");
    for (int i = 0; i < 6; i++) {
        printk("cp%d: %d %d %d %d %d %d\n",
               i + 1,
               CM[i][0], CM[i][1], CM[i][2],
               CM[i][3], CM[i][4], CM[i][5]);
    }
    printk("CM_END\n");
}

void classifyAllFetchedData(void)
{
    resetConfusionMatrix();

    for (int idx = 0; idx < MITATTU_DATA_COUNT; idx++) {
        int true_dir = MITATTU_DATA[idx][0];
        int x = MITATTU_DATA[idx][1];
        int y = MITATTU_DATA[idx][2];
        int z = MITATTU_DATA[idx][3];

        if (true_dir >= 0 && true_dir <= 5) {
            int predicted = classify_sample(x, y, z);
            if (predicted >= 0 && predicted <= 5) {
                CM[true_dir][predicted]++;
            }
        }
    }

    printConfusionMatrix();
}

void toggleModelAndClassify(void)
{
    active_model = active_model ? 0 : 1;
    classifyAllFetchedData();
}
