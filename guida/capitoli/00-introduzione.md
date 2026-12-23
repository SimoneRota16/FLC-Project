---
title: "Guida al progetto «Harden a C application with ASPIS»"
subtitle: "Per studiarlo partendo da zero"
author:
  - "Per Alberto Rotolo e Simone Rota"
date: "Linguaggi Formali e Compilatori, A.A. 2026/27, Politecnico di Milano"
lang: it
---

Questa guida serve a una cosa sola: portarvi da zero a saper spiegare ogni
parte del progetto, nella chiamata con i supervisori e all'orale. Dà per
scontato quello che si impara nei primi anni di ingegneria informatica: il
linguaggio C, un'idea di com'è fatto un processore (registri, memoria,
istruzioni) e di come lavora un sistema operativo (processi, segnali).
Compilatori, LLVM e guasti dell'hardware sono spiegati da capo.

# Come studiare con questa guida {#studiare .unnumbered}

Leggere tutto di fila non funziona. Meglio cinque sessioni di circa due ore
ciascuna (è una stima: conta anche il laboratorio e le domande), fatte in due
o ognuno per conto suo, chiudendo ogni sessione con una prova: uno dei due
spiega all'altro quello che ha letto, senza guardare la guida.

| Sessione | Capitoli | Alla fine sapete |
|---|---|---|
| 1 | [[progetto]], [[llvm]], [[guasti]] | cosa chiede il progetto, cos'è l'IR di LLVM, che danni può fare un guasto |
| 2 | [[tecniche]], [[lab]] | come funzionano EDDI, CFCSS e RASM, e li avete provati con le vostre mani |
| 3 | [[aspis]], [[app]], [[test]], [[bug]] | cosa fa ASPIS, cosa fanno le quattro applicazioni, quali bug sono stati trovati |
| 4 | [[iniezione]], [[campagna]], [[risultati]] | come si iniettano i guasti e cosa dicono i numeri |
| 5 | [[integrazione]], [[rifare]], [[chiamata]], [[orale]] | cosa si consegna, cosa dire nella chiamata, come rispondere all'orale |

**Se avete solo due ore**, leggete i capitoli [[progetto]] e [[tecniche]], la
sezione [[messaggio]] e la scheda di una pagina del capitolo [[scheda]]; poi
provate a rispondere alle domande del capitolo [[orale]].

**Il report** che leggeranno i supervisori è in inglese:
`ASPIS-Project/report/report.pdf`, 12 pagine. Leggetelo dopo la quarta
sessione: a quel punto dovreste capirne ogni frase. Se una frase non è
chiara, il capitolo corrispondente di questa guida la spiega più a fondo.

Ogni capitolo è fatto allo stesso modo:

- comincia con un riquadro **In breve**: se avete poco tempo leggete almeno
  quello;
- i riquadri **Per approfondire** si possono saltare alla prima lettura;
- finisce con poche domande per **verificare di aver capito**; le risposte
  sono nell'appendice [[risposte]].

I percorsi dei file sono scritti in `questo formato` e partono dalla cartella
`ASPIS-Project/` del repository, salvo dove è indicato diversamente. Le parole
che non conoscete sono quasi certamente nel glossario (capitolo
[[glossario]]).
