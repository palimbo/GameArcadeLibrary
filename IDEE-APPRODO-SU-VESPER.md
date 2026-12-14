# Idee da fare per Approdo su Vesper

Le idee per far crescere [Approdo su Vesper](games/approdo-su-vesper/), nell'ordine in cui farle. Quando un'idea è fatta, si sposta in «Fatte» in fondo.

## In ordine

1. **Animazioni vere.** Camminata, corsa, scatto, salto e atterraggio per l'astronauta, e i movimenti delle creature, animati in Blender sullo scheletro che i modelli hanno già (oggi le pose sono calcolate dal codice del gioco). Gli script vanno accanto a quelli dei modelli, in [`tools/vesper-modelli/`](tools/vesper-modelli/README.md).
2. **Lotta con la Madre dello Sciame.** Oggi la lotta ha due tempi (prima le sacche luminose, poi il nucleo che si apre dopo gli schianti): diventa una sfida in più fasi attorno al nuovo cuore di cristallo, con attacchi diversi a ogni fase e un'arena che cambia.
3. **Il drone come aiutante.** Il drone minatore delle Grotte di Ghiaccio accompagna l'astronauta anche nelle altre zone: scansiona i dintorni, indica i pezzi della navetta e i segreti, e nei momenti difficili difende l'astronauta.
4. **Riparare la navetta.** I quattro pezzi recuperati si vedono montati sulla navetta, che a ogni zona torna un po' più intera; alla fine una scena di decollo.
5. **Rovine con enigmi.** Oltre alle pedane e alle quattro luci di oggi, iscrizioni da decifrare, bracieri da accendere in un certo ordine e un portale che si apre solo con la soluzione giusta.
6. **Suoni e musica.** Passi diversi per ogni terreno, versi per ogni creatura e un tema musicale per ogni zona.

## Senza priorità

- **Ossigeno e risorse.** Una barra di ossigeno che scende piano e si ricarica ai fari o con le casse, per dare un po' di tensione all'esplorazione.

## Fatte

- Astronauta, creature, oggetti e scenografia modellati in Blender (pull request 5, 6, 7 e 8).
