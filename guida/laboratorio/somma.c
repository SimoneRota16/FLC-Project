/* Laboratorio, esperimenti 1-4: un programma senza nessuna protezione. */
#include <stdio.h>

int dati[8] = {3, 1, 4, 1, 5, 9, 2, 6};

int main(void) {
    int s = 0;
    for (int i = 0; i < 8; i++)
        s += dati[i];
    printf("somma = %d\n", s);
    return 0;
}
