/* Laboratorio, esperimenti 5-7: somma.c protetto con EDDI, scritto a mano.
 *
 * Ogni variabile ha una copia (_dup) e ogni calcolo e' fatto due volte. Le
 * due copie si confrontano prima di scrivere in memoria (store), prima di un
 * salto condizionale e prima di una chiamata: gli stessi punti di ASPIS. */
#include <stdio.h>
#include <stdlib.h>

void DataCorruption_Handler(void) {
    printf("FAULT_DETECTED: DataCorruption\n");
    exit(2);
}

int dati[8]     = {3, 1, 4, 1, 5, 9, 2, 6};
int dati_dup[8] = {3, 1, 4, 1, 5, 9, 2, 6};

int main(void) {
    int s = 0, s_dup = 0;
    int i = 0, i_dup = 0;
    for (;;) {
        if (i != i_dup) DataCorruption_Handler();   /* controllo prima del salto */
        if (i >= 8) break;                          /* un salto solo per le due copie */
        int t     = s     + dati[i];
        int t_dup = s_dup + dati_dup[i_dup];
        if (t != t_dup) DataCorruption_Handler();   /* controllo prima della store */
        s     = t;
        s_dup = t_dup;
        i++;
        i_dup++;
    }
    if (s != s_dup) DataCorruption_Handler();       /* controllo prima della chiamata */
    printf("somma = %d\n", s);
    return 0;
}
