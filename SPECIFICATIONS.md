# Inscripcions a tallers

L’aplicació web local permet a l’organització donar d’alta tallers i gestionar-ne les places. Cada taller té nom, data i un aforament màxim positiu. Una inscripció pertany a un sol taller. Les places lliures són l’aforament menys les inscripcions confirmades.

## Evolució

| Iteració | Què es pot demostrar | Origen |
| --- | --- | --- |
| 1 | Crear tallers, consultar l’ocupació i inscriure persones. Amb el taller ple, l’alta es rebutja. | Primera part de la proposta aprovada. |
| 2 | En un taller ple, les noves inscripcions entren a la cua. Una baixa confirmada promociona la primera persona en espera. El catàleg es pot filtrar per disponibilitat. | Segona part de la proposta aprovada i versió lliurada. |
| 3 | Retirar una inscripció en espera i veure com avança la resta de la cua. La plaça confirmada es manté. | Ampliació posterior al lliurament. També s’hi incorpora el redisseny visual. |

## Històries d’usuari

| ID | Iteració | Història | Requisits |
| --- | --- | --- | --- |
| H01 | 1 | Com a organitzadora, vull consultar dates i ocupació per tal de saber quins tallers tenen disponibilitat. | R01 |
| H02 | 1 | Com a organitzadora, vull crear tallers amb data i aforament per tal de preparar noves sessions. | R02, R06 |
| H03 | 1 | Com a organitzadora, vull consultar i afegir inscripcions per tal de gestionar les places de cada taller. | R03–R06 |
| H04 | 2 | Com a organitzadora, vull mantenir una llista d’espera i promocionar persones per tal de cobrir les baixes en ordre d’arribada. | R07–R10, R12 |
| H05 | 2 | Com a organitzadora, vull filtrar els tallers amb places per tal de localitzar sessions on encara puc confirmar inscripcions. | R11 |
| H06 | 3 | Com a organitzadora, vull retirar de la cua qui m’avisa que ja no vindrà per tal d’oferir la propera plaça a la següent persona. | R14, R15 |

## Increment 1 · Catàleg i inscripcions confirmades

| ID | Requisit SOPHIST |
| --- | --- |
| R01 | El sistema ha de mostrar a l’organització el nom, la data, el nombre d’inscripcions confirmades, l’aforament i les places lliures de cada taller al catàleg. |
| R02 | Quan l’organització enviï dades vàlides segons la taula de validació, el sistema ha de desar el taller i mostrar-ne la fitxa. |
| R03 | Quan l’organització obri un taller, el sistema ha de mostrar-ne les dades i el nom i el correu de les persones inscrites. |
| R04 | Quan l’organització enviï dades d’inscripció vàlides segons la taula de validació per a un taller amb places, el sistema ha de desar la inscripció com a confirmada. |
| R05 | Quan l’organització enviï una nova inscripció vàlida per a un taller ple, el sistema ha de mostrar un avís de manca de places i rebutjar-la. **Només a la iteració 1.** |
| R06 | Quan l’organització enviï una alta de taller o inscripció amb dades invàlides, el sistema ha de mostrar un missatge que indiqui el problema i conservar les dades persistides. |

Per a la validació s’eliminen els espais dels extrems dels camps.

| Camp | Valor vàlid |
| --- | --- |
| Nom del taller i nom del participant | Entre 1 i 120 caràcters. |
| Data del taller | Data de calendari vàlida en format `AAAA-MM-DD` a l’enviament del formulari. El catàleg i la fitxa la mostren com `DD/MM/AAAA`. |
| Aforament | Enter entre 1 i 9.999.999.999, introduït amb un màxim de 10 dígits. |
| Correu | Fins a 254 caràcters, una part local, un únic caràcter @ i un domini amb components no buits separats per punts. Sense espais interns. |
| Unicitat del correu | Sense distingir majúscules dins del mateix taller. Un mateix correu es pot inscriure en tallers diferents. |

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

## Increment 2 · Llista d’espera, cancel·lació i filtre

R01–R04 i R06 continuen vigents. R07 substitueix R05. Els tallers i les inscripcions de l’increment 1 es conserven, i les inscripcions anteriors queden confirmades.

| ID | Requisit SOPHIST |
| --- | --- |
| R07 | Quan l’organització enviï una nova inscripció vàlida per a un taller ple, el sistema ha d’afegir-la al final de la llista d’espera del taller. |
| R08 | Quan l’organització obri un taller, el sistema ha de mostrar l’estat de cada inscripció i la posició de les persones en espera. |
| R09 | Quan l’organització cancel·li una inscripció confirmada del taller obert, el sistema ha de retirar-la de les inscripcions actives. |
| R10 | Quan es cancel·li una inscripció confirmada amb persones en espera al mateix taller, el sistema ha de confirmar la primera de la cua en la mateixa transacció. |
| R11 | Mentre l’organització tingui actiu el filtre de disponibilitat, el sistema ha de mostrar al catàleg només els tallers amb almenys una plaça lliure. |
| R12 | Quan l’organització faci servir l’acció de cancel·lar una plaça confirmada sobre una inscripció inexistent, en espera o d’un altre taller, el sistema ha de rebutjar l’operació i mantenir les inscripcions. |
| R13 | Quan l’organització torni a iniciar l’aplicació amb la mateixa base de dades, el sistema ha de recuperar els tallers i les inscripcions actives. En migrar des de la iteració 1, ha de conservar aquestes inscripcions com a confirmades. |

L’ordre d’arribada és l’ordre en què SQLite registra les inscripcions. Les cancel·lacions treuen el registre actiu i el correu es pot tornar a inscriure. La cua no ocupa places mentre la inscripció és en espera.

```gherkin
Feature: Llista d'espera i catàleg en la iteració 2
  Scenario: Inscriure dues persones en un taller ple (R07, R08)
    Given que "Ceràmica" és ple amb una inscripció confirmada
    When l'organització hi inscriu "Nora Puig" i després "Enric Ruiz"
    Then "Nora Puig" es mostra en espera a la posició 1
    And "Enric Ruiz" es mostra en espera a la posició 2
    And el taller continua amb una sola plaça ocupada

  Scenario: Ocupar amb la primera persona de la cua una plaça cancel·lada (R09, R10, R08)
    Given que "Ceràmica" té una plaça ocupada i dues persones en espera
    When l'organització cancel·la la inscripció confirmada
    Then la inscripció cancel·lada desapareix de la fitxa
    And la primera persona de la cua queda confirmada
    And la segona persona passa a la posició 1
    And el taller continua ple

  Scenario: Cancel·lar sense persones en espera (R09, R11)
    Given que "Ceràmica" és ple i té la cua buida
    When l'organització cancel·la una inscripció confirmada
    Then la fitxa mostra una plaça lliure
    And "Ceràmica" apareix al catàleg amb el filtre activat

  Scenario: Consultar només els tallers amb plaça (R11)
    Given que "Ceràmica" és ple i "Dibuix" té places disponibles
    When l'organització activa el filtre de disponibilitat
    Then el catàleg mostra "Dibuix"
    And el catàleg oculta "Ceràmica"

  Scenario: Restaurar el catàleg complet (R11)
    Given que "Ceràmica" és ple i "Dibuix" té places disponibles
    And que el filtre de disponibilitat està actiu
    When l'organització desactiva el filtre i l'aplica
    Then el catàleg mostra "Ceràmica" i "Dibuix"

  Scenario: Conservar les dades en passar de l'MVP al segon increment (R13)
    Given que "Ceràmica" té una inscripció desada a la iteració 1
    When l'organització inicia la iteració 2 amb la mateixa base de dades
    Then "Ceràmica" apareix al catàleg
    And la inscripció inicial apareix com a confirmada a la fitxa

  Scenario: Recuperar la cua després de reiniciar l’aplicació (R13)
    Given que "Ceràmica" té una inscripció confirmada i una inscripció en espera
    When l'organització reinicia la iteració 2 amb la mateixa base de dades
    Then la fitxa mostra la inscripció confirmada
    And la persona en espera continua a la posició 1

  Scenario Outline: Rebutjar una cancel·lació invàlida (R12)
    Given que l'organització és a la fitxa de "Ceràmica"
    When sol·licita cancel·lar <inscripció>
    Then el sistema comunica que no ha trobat una inscripció confirmada en aquest taller
    And no canvia cap llista d'inscripcions
    Examples:
      | inscripció                              |
      | una inscripció que no existeix          |
      | una inscripció en espera de Ceràmica    |
      | una confirmada d'un taller diferent     |
```

## Increment 3 · Retirar-se de la cua

Quan una persona avisa que ja no vindrà, l’organització pot triar **Retira de la cua** a la seva fila. Això és diferent de donar de baixa una plaça confirmada. La base de dades conserva el mateix esquema que a l’increment 2.

| ID | Requisit SOPHIST |
| --- | --- |
| R14 | Quan l’organització retiri una inscripció en espera del taller obert, el sistema ha d’eliminar-la de la cua i mostrar les posicions restants per ordre d’arribada, sense modificar cap inscripció confirmada. |
| R15 | Quan l’organització intenti retirar de la cua una inscripció confirmada, inexistent o d’un altre taller, el sistema ha de mostrar un avís i mantenir les inscripcions. |

```gherkin
Feature: Retirada d'una inscripció en espera en la iteració 3
  Scenario: Retirar la primera persona de la cua (R14)
    Given que Marta ocupa l'única plaça de "Ceràmica"
    And que Nil i Laia esperen en aquest ordre
    When l'organització retira Nil de la cua
    Then Nil desapareix de la fitxa i Laia passa a la posició 1
    And Marta continua confirmada i "Ceràmica" continua ple
    When l'organització cancel·la la plaça de Marta
    Then Laia queda confirmada

  Scenario Outline: Rebutjar una retirada invàlida (R15)
    Given que l'organització és a la fitxa de "Ceràmica"
    When intenta retirar de la cua <inscripció>
    Then el sistema avisa que no ha trobat la inscripció a la cua del taller
    And totes les inscripcions es mantenen
    Examples:
      | inscripció                               |
      | una inscripció confirmada de Ceràmica    |
      | una inscripció que no existeix           |
      | una inscripció en espera d'un altre taller |
```

## Model de domini · Diagrama de classes (obligatori)

L’aforament limita la cardinalitat de les inscripcions confirmades, mentre que la cua admet zero o més inscripcions. La clau de correu normalitzada és única per taller. Les places lliures i la posició a la cua es calculen a partir de les dades persistides.

```mermaid
classDiagram
  direction TB
  class Taller {
    +int id
    +string nom
    +date data
    +int aforament
    +int confirmades()
    +int placesLliures()
  }
  class Inscripcio {
    +int id
    +int tallerId
    +string nom
    +string correu
    +string correuClau
    +Estat estat
    +int posicioEspera()
  }
  class Estat {
    <<enumeration>>
    confirmada
    espera
  }
  Taller "1" *-- "0..*" Inscripcio : conte
  Inscripcio --> "1" Estat : es troba en
```

## Cancel·lació i promoció · Diagrama de seqüència (opcional)

```mermaid
sequenceDiagram
  actor O as Organització
  participant A as Flask
  participant D as SQLite
  O->>A: Cancel·la la inscripció
  A->>D: Obre transacció d’escriptura
  A->>D: Retira la inscripció confirmada del taller
  alt La inscripció no existeix o no és confirmada
    A->>D: Tanca la transacció sense canvis
    A-->>O: Mostra l’avís de cancel·lació invàlida
  else S’ha retirat la inscripció
    A->>D: Busca la primera persona en espera per ordre d’arribada
    opt La cua té persones en espera
      A->>D: Confirma la primera persona
    end
    A->>D: Confirma la transacció
    A-->>O: Torna a la fitxa amb l’ocupació actualitzada
  end
```

## Retirada de la cua · Diagrama de seqüència

```mermaid
sequenceDiagram
  actor O as Organització
  participant A as Flask
  participant D as SQLite
  O->>A: Retira una inscripció en espera
  A->>D: Suprimeix la fila del taller amb estat espera
  alt La fila en espera existeix
    D-->>A: Una fila retirada
    A-->>O: Torna a la fitxa amb la cua actualitzada
  else La fila no és a la cua del taller
    D-->>A: Cap fila retirada
    A-->>O: Mostra l’avís de retirada invàlida
  end
```
