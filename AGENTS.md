# Inscripcions a tallers

Aplicació local per a les persones organitzadores de tallers. La proposta de la sessió 6 delimita dues iteracions. Respecta els requisits i criteris d'acceptació de `SPECIFICATIONS.md` i executa `TASKS.md` en ordre de dependències.

- Utilitza Flask, plantilles Jinja, CSS, SQLite i pytest. Mantén la interfície i els missatges en català.
- Abans de canviar el comportament, actualitza el requisit, l'escenari i les tasques afectades. Marca les tasques completades quan hagis comprovat el criteri.
- Executa les proves amb `python -m pytest -q`. Utilitza bases de dades temporals a les proves i participants ficticis als exemples.
- Comprova l’aforament i modifica la cua dins de transaccions SQLite. Mantén l'ordre FIFO.
- Registra cada increment amb un commit descriptiu. Exclou la base local, entorns virtuals i fitxers temporals.
- L'agent estudiant documenta i implementa. L'agent professor revisa la traçabilitat i els criteris i retorna observacions verificables. L'estudiant corregeix i torna a executar les comprovacions afectades.
