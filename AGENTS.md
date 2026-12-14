# Inscripcions a tallers

## Objectiu i abast

Aplicació web local perquè l’organització registri tallers i controli les places.
La proposta de la sessió 6 es va lliurar en dos increments. El primer permet
crear tallers i confirmar inscripcions fins a l’aforament. El segon afegeix
la cua FIFO, la cancel·lació i el filtre de disponibilitat.
La tercera iteració permet retirar una inscripció de la cua quan la persona
avisa que ja no hi vol participar.

## Entorn

- Python 3.11 o posterior amb Flask, plantilles Jinja, CSS, SQLite i pytest.
- La configuració de VS Code a `.devcontainer/` prepara el contenidor del curs.
- Mantén la interfície i els missatges d’error en català.
- Utilitza persones i correus ficticis quan afegeixis dades de prova.

## Comandes

- Crea l’entorn amb `python -m venv .venv`.
- Activa’l amb `.\.venv\Scripts\Activate.ps1` a Windows o `source .venv/bin/activate` a macOS i Linux, o executa directament el Python de l’entorn.
- Instal·la les dependències amb `python -m pip install -r requirements.txt`.
- Executa el servidor amb `python -m flask --app app run`.
- Obre `http://127.0.0.1:5000/`.
- Executa les proves amb `python -m pytest -q`.
- Consulta `instruccions.txt` per llançar les comandes sense activar l’entorn.

## Procés SSD

- Llegeix `SPECIFICATIONS.md` i el criteri d’acceptació de la tasca actual.
- Acaba les dependències abans d’iniciar una tasca de `TASKS.md`. Marca-la `[ ]` quan és pendent, `[/]` mentre hi treballes i `[x]` després de verificar-la.
- Acorda amb l’equip els canvis de comportament i reflecteix-los a l’especificació abans d’implementar-los.
- Treballa una tasca atòmica cada cop i mantén els identificadors de requisits. Quan l’hagis verificat, atura’t i demana confirmació abans de seguir.
- Revisa l’impacte sobre les dades creades en la iteració 1 quan modifiquis l’esquema.
- L’agent estudiant documenta, implementa i executa les proves. L’agent professor comprova la traçabilitat i retorna observacions verificables per a la següent revisió.
- Registra el progrés amb commits petits i missatges breus en català.

## Persistència i comprovacions

- Calcula l’aforament amb les inscripcions confirmades.
- Comprova l’aforament i modifica la cua dins de transaccions SQLite.
- Conserva l’ordre FIFO segons l’identificador d’inscripció.
- Executa les proves amb bases de dades temporals.
- Exclou la base local, entorns virtuals i memòries cau de Git i del ZIP.
- Comprova que el ZIP inclou els fitxers de lliurament i que arrenca des d’una còpia extreta.
