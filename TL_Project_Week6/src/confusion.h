#ifndef CONFUSION_H
#define CONFUSION_H

/* Oletusmalli kaynnistyksessa: 0 = K-means (keskipisteet.h), 1 = Random Forest (random_forest_model.h) */
#define USE_RANDOM_FOREST 0

void resetConfusionMatrix(void);
void printConfusionMatrix(void);
void classifyAllFetchedData(void);
void toggleModelAndClassify(void);

#endif /* CONFUSION_H */
