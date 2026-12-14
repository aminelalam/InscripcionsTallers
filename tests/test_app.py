import sqlite3
from concurrent.futures import ThreadPoolExecutor
from html import unescape

import pytest

from app import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app({"TESTING": True, "DATABASE": tmp_path / "test.sqlite3"})
    return app.test_client()


def crea_taller(client, nom="Ceràmica", aforament="2"):
    resposta = client.post("/tallers/nou", data={
        "nom": nom, "data": "2026-12-19", "aforament": aforament,
    })
    assert resposta.status_code == 303
    return resposta.headers["Location"]


def inscriu(client, taller, nom, correu):
    return client.post(taller + "/inscripcions", data={"nom": nom, "correu": correu})


def contingut(resposta):
    return unescape(resposta.get_data(as_text=True))


def test_cataleg_i_fitxa(client):
    assert "Encara no hi ha tallers." in contingut(client.get("/"))
    taller = crea_taller(client)
    assert "Ceràmica" in contingut(client.get(taller))
    assert "19/12/2026" in contingut(client.get(taller))
    cataleg = contingut(client.get("/"))
    assert "0 de 2" in cataleg
    assert "<td>2</td>" in cataleg
    assert client.get("/tallers/9999").status_code == 404


def cancella(client, taller, inscripcio_id):
    return client.post(f"{taller}/inscripcions/{inscripcio_id}/cancel-la")


def test_confirmacio_cua_i_promocio_fifo(client):
    taller = crea_taller(client, aforament="1")
    assert inscriu(client, taller, "Marta Vidal", "marta@example.com").status_code == 303
    assert inscriu(client, taller, "Nora Puig", "nora@example.com").status_code == 303
    assert inscriu(client, taller, "Enric Ruiz", "enric@example.com").status_code == 303
    fitxa = contingut(client.get(taller))
    assert "Marta Vidal" in fitxa
    assert "Nora Puig" in fitxa
    assert "Enric Ruiz" in fitxa
    assert "En espera · 1" in fitxa
    assert "En espera · 2" in fitxa
    assert "1 de 1" in contingut(client.get("/"))

    assert cancella(client, taller, 1).status_code == 303
    fitxa = contingut(client.get(taller))
    assert "Marta Vidal" not in fitxa
    assert 'aria-label="Cancel·la la inscripció de Nora Puig"' in fitxa
    assert 'aria-label="Cancel·la la inscripció de Enric Ruiz"' not in fitxa
    assert "En espera · 2" not in fitxa
    assert "En espera · 1" in fitxa
    assert "1 de 1" in contingut(client.get("/"))

    assert cancella(client, taller, 2).status_code == 303
    assert 'aria-label="Cancel·la la inscripció de Enric Ruiz"' in contingut(client.get(taller))


def test_filtre_i_cancel_lacio_amb_cua_buida(client):
    ple = crea_taller(client, aforament="1")
    crea_taller(client, "Dibuix")
    inscriu(client, ple, "Nora", "nora@example.com")
    assert "Ceràmica" in contingut(client.get("/"))
    resposta = contingut(client.get("/?places=1"))
    assert "Ceràmica" not in resposta
    assert "Dibuix" in resposta
    assert "Ceràmica" in contingut(client.get("/"))

    assert cancella(client, ple, 1).status_code == 303
    assert "Ceràmica" in contingut(client.get("/?places=1"))
    assert "0 de 1" in contingut(client.get(ple))


def test_rebutja_cancel_lacions_invalides_sense_canvis(client):
    primer = crea_taller(client, aforament="1")
    segon = crea_taller(client, "Dibuix")
    inscriu(client, primer, "Marta", "marta@example.com")
    inscriu(client, primer, "Nora", "nora@example.com")
    inscriu(client, segon, "Enric", "enric@example.com")
    for inscripcio_id in (2, 3, 999):
        resposta = cancella(client, primer, inscripcio_id)
        assert resposta.status_code == 404
        zona_inscrits = contingut(resposta).split('aria-labelledby="afegir"', 1)[0]
        assert "No s’ha trobat una inscripció confirmada" in zona_inscrits
    assert "Marta" in contingut(client.get(primer))
    assert "En espera · 1" in contingut(client.get(primer))
    assert "Enric" in contingut(client.get(segon))


def test_peticions_simultanies_respecten_aforament(tmp_path):
    app = create_app({"TESTING": True, "DATABASE": tmp_path / "concurrencia.sqlite3"})
    with app.test_client() as client:
        taller = crea_taller(client, aforament="1")

    def alta(numero):
        with app.test_client() as client:
            return inscriu(client, taller, f"Participant {numero}", f"p{numero}@example.com").status_code

    with ThreadPoolExecutor(max_workers=4) as executor:
        assert list(executor.map(alta, range(4))) == [303] * 4
    with app.test_client() as client:
        fitxa = contingut(client.get(taller))
        assert fitxa.count('class="estat confirmada"') == 1
        assert fitxa.count('class="estat espera"') == 3


def test_migracio_de_la_base_del_mvp(tmp_path):
    base = tmp_path / "mvp.sqlite3"
    with sqlite3.connect(base) as db:
        db.executescript("""
            CREATE TABLE tallers (
                id INTEGER PRIMARY KEY,
                nom TEXT NOT NULL,
                data TEXT NOT NULL,
                aforament INTEGER NOT NULL CHECK (aforament > 0)
            );
            CREATE TABLE inscripcions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                taller_id INTEGER NOT NULL REFERENCES tallers(id),
                nom TEXT NOT NULL,
                correu TEXT NOT NULL,
                correu_clau TEXT NOT NULL,
                UNIQUE (taller_id, correu_clau)
            );
            INSERT INTO tallers VALUES (1, 'Ceràmica', '2026-12-19', 1);
            INSERT INTO inscripcions VALUES (1, 1, 'Nora', 'nora@example.com', 'nora@example.com');
        """)
    app = create_app({"TESTING": True, "DATABASE": base})
    with app.test_client() as client:
        assert "Confirmada" in contingut(client.get("/tallers/1"))
        assert inscriu(client, "/tallers/1", "Marta", "marta@example.com").status_code == 303
        assert "En espera · 1" in contingut(client.get("/tallers/1"))
    reiniciada = create_app({"TESTING": True, "DATABASE": base})
    with reiniciada.test_client() as client:
        fitxa = contingut(client.get("/tallers/1"))
        assert "Nora" in fitxa and "Confirmada" in fitxa
        assert "Marta" in fitxa and "En espera · 1" in fitxa


@pytest.mark.parametrize(("camp", "valor"), [("nom", " "), ("data", "2026-02-30"), ("aforament", "0")])
def test_valida_taller(client, camp, valor):
    camps = {"nom": "Ceràmica", "data": "2026-12-19", "aforament": "3"}
    camps[camp] = valor
    assert client.post("/tallers/nou", data=camps).status_code == 400
    assert "Encara no hi ha tallers." in contingut(client.get("/"))


def test_valida_correu_i_duplicat_per_taller(client):
    primer = crea_taller(client)
    segon = crea_taller(client, "Dibuix")
    assert inscriu(client, primer, "Nora", "nora@invalid").status_code == 400
    assert inscriu(client, primer, "Nora", " nora@example.com ").status_code == 303
    assert inscriu(client, primer, "Nora", "NORA@example.com").status_code == 400
    assert inscriu(client, segon, "Nora", "nora@example.com").status_code == 303
    assert "1 de 2" in contingut(client.get(primer))


def test_retira_la_primera_persona_de_la_cua_i_promou_la_seguent_quan_toca(client):
    taller = crea_taller(client, aforament="1")
    inscriu(client, taller, "Marta", "marta@example.com")
    inscriu(client, taller, "Nil", "nil@example.com")
    inscriu(client, taller, "Laia", "laia@example.com")
    inicial = contingut(client.get(taller))
    assert 'aria-label="Retira de la cua Nil"' in inicial
    assert 'aria-label="Retira de la cua Marta"' not in inicial

    resposta = client.post(f"{taller}/inscripcions/2/retira-de-la-cua", follow_redirects=True)
    assert resposta.status_code == 200
    fitxa = contingut(resposta)
    assert "Inscripció retirada de la llista d’espera" in fitxa
    assert "Nil" not in fitxa
    assert 'aria-label="Cancel·la la inscripció de Marta"' in fitxa
    assert 'aria-label="Retira de la cua Laia"' in fitxa
    assert "En espera · 1" in fitxa and "En espera · 2" not in fitxa
    assert "1 de 1" in fitxa
    assert "Ceràmica" not in contingut(client.get("/?places=1"))

    assert cancella(client, taller, 1).status_code == 303
    assert 'aria-label="Cancel·la la inscripció de Laia"' in contingut(client.get(taller))


def test_rebutja_retirades_invalides_i_mante_les_dues_cues(client):
    primer = crea_taller(client, aforament="1")
    segon = crea_taller(client, "Dibuix", "1")
    inscriu(client, primer, "Marta", "marta@example.com")
    inscriu(client, primer, "Nil", "nil@example.com")
    inscriu(client, segon, "Iu", "iu@example.com")
    inscriu(client, segon, "Laia", "laia@example.com")

    for inscripcio_id in (1, 4, 999):
        resposta = client.post(f"{primer}/inscripcions/{inscripcio_id}/retira-de-la-cua")
        assert resposta.status_code == 404
        assert "No s’ha trobat aquesta inscripció a la llista d’espera" in contingut(resposta)

    assert 'aria-label="Cancel·la la inscripció de Marta"' in contingut(client.get(primer))
    assert 'aria-label="Retira de la cua Nil"' in contingut(client.get(primer))
    assert 'aria-label="Retira de la cua Laia"' in contingut(client.get(segon))
