/* Laboratorio, esperimenti 8-10: controllo del flusso a firme, scritto a mano.
 *
 * Il programma da proteggere e'
 *     A: if (v > 10)  T: r = 100;  else  F: r = 200;
 * e viene protetto in tre modi, a seconda di come lo si compila:
 *     clang -O0 -DCFCSS firme.c        la firma cambia con uno XOR all'ingresso dei blocchi
 *     clang -O0 -DRASM firme.c         la firma cambia prima del salto, in base alla condizione
 *     clang -O0 -DRASM -DBUG firme.c   come il bug di RASM: i blocchi reimpostano la firma */
#include <stdio.h>
#include <stdlib.h>

void SigMismatch_Handler(void) {
    printf("FAULT_DETECTED: SigMismatch\n");
    exit(3);
}

volatile int v = 42;            /* 42 > 10: il percorso giusto e' A -> T, r = 100 */
volatile int S;                 /* la firma di esecuzione */

#ifdef CFCSS
enum { sig_A = 1, sig_T = 2, sig_F = 4 };           /* 0001, 0010, 0100 */
#define USCITA_DA_A(c)  /* niente: la firma cambia all'ingresso dei successori */
#define INGRESSO(X)     S = S ^ (sig_A ^ sig_##X); if (S != sig_##X) SigMismatch_Handler();
#else
enum { sig_A = 100, sig_T = 40, sub_T = 5, sig_F = 60, sub_F = 9 };
enum { adj_T = sig_A - (sig_T + sub_T), adj_F = sig_A - (sig_F + sub_F) };
#define USCITA_DA_A(c)  S = S - ((c) ? adj_T : adj_F);
#ifdef BUG
#define INGRESSO(X)     S = sig_##X;                /* reimposta la firma, non controlla */
#else
#define INGRESSO(X)     S = S - sub_##X; if (S != sig_##X) SigMismatch_Handler();
#endif
#endif

int main(void) {
    int r;
    S = sig_A;                                      /* blocco A */
    int c = v > 10;
    USCITA_DA_A(c)
    if (c) {
        INGRESSO(T)                                 /* blocco T */
        r = 100;
    } else {
        INGRESSO(F)                                 /* blocco F */
        r = 200;
    }
    printf("r = %d\n", r);
    return 0;
}
