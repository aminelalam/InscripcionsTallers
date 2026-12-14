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


def test_confirmacio_i_rebuig_quan_ple(client):
    taller = crea_taller(client, aforament="1")
    assert inscriu(client, taller, "Nora Puig", "nora@example.com").status_code == 303
    resposta = inscriu(client, taller, "Enric Ruiz", "enric@example.com")
    assert resposta.status_code == 400
    assert "No queden places disponibles" in contingut(resposta)
    fitxa = contingut(client.get(taller))
    assert "Nora Puig" in fitxa
    assert "nora@example.com" in fitxa
    assert "Confirmada" in fitxa
    assert "Enric Ruiz" not in fitxa
    assert "1 de 1" in contingut(client.get("/"))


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

