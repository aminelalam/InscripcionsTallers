# Pla de tasques

Les dependències són identificadors de tasques que cal completar abans de la tasca actual.

## Iteració 1

- [x] T01 · Definir l’esquema SQLite dels tallers i de les inscripcions confirmades. Dependències: cap. Requisits: R01–R06.
- [x] T02 · Donar d’alta tallers amb validació dels tres camps. Dependències: T01. Requisits: R02, R06.
- [x] T03 · Mostrar el catàleg i calcular ocupació i places per taller. Dependències: T01. Requisit: R01.
- [x] T04 · Mostrar les dades i inscripcions d’un taller a la fitxa. Dependències: T01. Requisit: R03.
- [x] T05 · Confirmar inscripcions amb places i rebutjar la resta a la mateixa transacció. Dependències: T01, T04. Requisits: R04–R06.
- [x] T06 · Executar les proves d’alta, consulta, inscripció i validació. Dependències: T02–T05. Requisits: R01–R06.

## Iteració 2

- [x] T07 · Incorporar l’estat de les inscripcions i migrar les confirmacions de l’MVP. Dependència: T01. Requisits: R04, R07–R10, R13.
- [x] T08 · Afegir a la cua les inscripcions vàlides dels tallers plens. Dependències: T05, T07. Requisits: R04, R07.
- [x] T09 · Mostrar les persones en espera i la seva posició a la fitxa. Dependències: T04, T07. Requisit: R08.
- [x] T10 · Retirar inscripcions confirmades del taller correcte. Dependències: T07, T09. Requisits: R09, R12.
- [x] T11 · Promocionar automàticament la primera persona de la cua en la transacció de cancel·lació. Dependències: T08, T10. Requisit: R10.
- [x] T12 · Afegir el filtre de places disponibles al catàleg. Dependències: T03, T07. Requisit: R11.
- [x] T13 · Comprovar FIFO, cancel·lació, filtre i conservació dels tallers de l’MVP. Dependències: T08–T12. Requisits: R04, R07–R13.

## Iteració 3

- [x] T14 · Implementar la retirada d’una fila en espera i validar que pertany al taller. Dependència: T07. Requisits: R14, R15.
- [x] T15 · Mostrar l’acció «Retira de la cua» només a les files en espera i actualitzar la fitxa després de la retirada. Dependències: T09, T14. Requisit: R14.
- [x] T16 · Comprovar l’ocupació, la posició a la cua, la promoció posterior i els intents de retirada no vàlids. Dependències: T11, T12, T15. Requisits: R10, R11, R14, R15.

## Evidències de verificació

| Increment | Tasques | Execució |
| --- | --- | --- |
| 1 | T01-T06 | 6 proves superades a `b02ed3c`. Inclou el rebuig quan el taller és ple. |
| 2 | T07-T13 | 10 proves superades a `b88792b`, la versió lliurada. Inclou la promoció FIFO, el filtre, els errors de cancel·lació i la migració. |
| 3 | T14-T16 | 12 proves superades. Les dues proves noves cobreixen la retirada i promoció posterior, i el rebuig sense canvis d’una retirada incorrecta. |

Els escenaris de l’increment 3 es poden localitzar amb aquests noms a `tests/test_app.py`.

| Escenari | Prova pytest |
| --- | --- |
| Retirar la primera persona de la cua (R14) | `test_retira_la_primera_persona_de_la_cua_i_promou_la_seguent_quan_toca` |
| Rebutjar una retirada invàlida (R15) | `test_rebutja_retirades_invalides_i_mante_les_dues_cues` |
