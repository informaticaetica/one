# Changelog — sezione Guide

Ogni guida ha anche una propria versione, indicata nei suoi sorgenti DocBook
(`<edition>` in `<guida>/docbook/guida.xml`).

## [1.2.0] - 2026-12-02

### Aggiunto
- Guide in anteprima per i libri in vendita: in `guida.json` la chiave `anteprima`
  elenca i capitoli pubblicati; gli altri compaiono nell'indice come «Nel libro».
  `anteprima_massima_percento` blocca il build se l'anteprima supera il limite
  (10% per KDP Select). `amazon_url` collega il libro completo.

## [1.1.0] - 2026-10-13

### Modificato
- *Il metodo Z.D.C.* passa dalla versione 2.0 alla **2.0.1 Accademica** (correzioni:
  refuso, anno di PRINCE2, origine dello Z.D.C., fonti di Locke e Latham e del
  principio del progresso). La cronologia è nel DocBook (`<revhistory>`).

### Aggiunto
- Nell'indice di ogni guida, l'elenco «Versioni di questa guida», letto dalla `<revhistory>`.

## [1.0.0] - 2026-10-13

### Aggiunto
- Sezione Guide, con le guide generate da sorgenti DocBook 5 (una pagina per capitolo).
- Prima guida: *Il metodo Z.D.C.* (versione 2.0 Accademica, licenza CC BY-SA 4.0),
  importata dal Markdown con `scripts/md2docbook.py`. Pubblicati prefazione e
  capitoli 1–3 di 9: il file ricevuto si interrompe all'inizio del capitolo 3.
