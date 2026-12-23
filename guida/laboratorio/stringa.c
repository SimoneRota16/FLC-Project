/* Laboratorio, esperimento 11: il bug di EDDI in miniatura.
 *
 * Dopo una chiamata a una funzione di libreria EDDI copia 8 byte dal dato
 * originale alla sua copia, per ogni puntatore passato alla funzione. Con una
 * stringa letterale le due copie del puntatore sono lo stesso indirizzo, in
 * memoria di sola lettura. */
#include <stdio.h>

int main(void) {
    const char *label     = "hello";
    const char *label_dup = label;              /* la copia del puntatore */
    printf("%s\n", label);                      /* la chiamata di libreria */
    void *otto_byte = *(void **)label;          /* EDDI legge 8 byte dall'originale... */
    *(void **)label_dup = otto_byte;            /* ...e li scrive nella copia: crash */
    printf("qui non si arriva\n");
    return 0;
}
