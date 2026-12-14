# Inscripcions a tallers

L’aplicació web local permet a l’organització donar d’alta tallers i gestionar-ne les places. Cada taller té nom, data i un aforament màxim positiu. Una inscripció pertany a un sol taller. Les places lliures són l’aforament menys les inscripcions confirmades.

## Increment 1 · Catàleg i inscripcions confirmades

| ID | Requisit SOPHIST |
| --- | --- |
| R01 | El sistema ha de mostrar a l’organització el nom, la data, el nombre d’inscripcions confirmades, l’aforament i les places lliures de cada taller al catàleg. |
| R02 | Quan l’organització enviï un nom no buit, una data vàlida i un aforament enter positiu, el sistema ha de desar el taller i mostrar-ne la fitxa. |
| R03 | Quan l’organització obri un taller, el sistema ha de mostrar-ne les dades i el nom i el correu de les persones inscrites. |
| R04 | Quan l’organització enviï un nom no buit i un correu vàlid no inscrit en un taller amb places, el sistema ha de desar la inscripció com a confirmada. |
| R05 | Quan l’organització enviï una nova inscripció vàlida per a un taller ple, el sistema ha de mostrar un avís de manca de places i rebutjar-la. **Només a la iteració 1.** |
| R06 | Quan l’organització enviï una alta de taller o inscripció amb dades invàlides, el sistema ha de mostrar un missatge que indiqui el problema i conservar les dades persistides. |

Per a la validació, s’eliminen els espais dels extrems dels camps. Un correu ha de tenir una part local, un únic caràcter @ i un domini amb punt. Dins del mateix taller es compara el correu sense distingir majúscules. Un mateix correu es pot inscriure en tallers diferents.

```gherkin
Feature: Catàleg i inscripcions de tallers en la iteració 1
  Scenario: Crear un taller i consultar-ne les places (R01, R02, R03)
    Given que el catàleg és buit
    When l'organització crea "Ceràmica" el 2026-12-19 amb aforament 2
    Then la fitxa mostra "Ceràmica" i la data 19/12/2026
    And el catàleg mostra 0 inscripcions confirmades de 2 i 2 places lliures

  Scenario: Inscriure una persona amb una plaça disponible (R01, R03, R04)
    Given que "Ceràmica" té una plaça lliure
    When l'organització inscriu "Nora Puig" amb "nora@example.com"
    Then la fitxa mostra la inscripció confirmada amb el nom i el correu
    And el catàleg mostra el taller ple

  Scenario: Rebutjar una inscripció quan el taller és ple (R05)
    Given que un taller d'aforament 1 ja té una inscripció confirmada
    When l'organització prova d'inscriure una altra persona amb dades vàlides
    Then el sistema avisa que no queden places
    And només es conserva la inscripció inicial

  Scenario Outline: Rebutjar una alta incorrecta (R06)
    Given que el formulari corresponent està obert
    When l'organització envia <entrada>
    Then es mostra un missatge d'error
    And les dades desades són les mateixes que abans de l'enviament
    Examples:
      | entrada                                           |
      | un taller amb el nom buit                         |
      | un taller amb la data 2026-02-30                   |
      | un taller amb aforament 0                         |
      | una inscripció amb un correu sense domini vàlid   |
      | un correu que ja consta al mateix taller          |
```

