import pytest

from app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config.update(TESTING=True)
    return app.test_client()


def luo_varasto(client, nimi="Eka", tilavuus="10"):
    return client.post(
        "/varastot",
        data={"nimi": nimi, "tilavuus": tilavuus},
    )


def test_etusivu_ohjaa_varastolistaan(client):
    response = client.get("/")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/varastot")


def test_luo_ja_listaa_varasto(client):
    response = luo_varasto(client, "Kaappi", "10")

    assert response.status_code == 302

    body = client.get("/varastot").get_data(as_text=True)
    assert "Kaappi" in body
    assert "10.0" in body
    assert "<td>0</td>" in body


def test_voi_luoda_useita_varastoja(client):
    luo_varasto(client, "Eka", "10")
    luo_varasto(client, "Toka", "20.5")

    body = client.get("/varastot").get_data(as_text=True)
    assert "Eka" in body
    assert "Toka" in body
    assert "20.5" in body


@pytest.mark.parametrize(
    "tiedot",
    [
        {"nimi": "", "tilavuus": "10"},
        {"nimi": "Eka", "tilavuus": "0"},
        {"nimi": "Eka", "tilavuus": "-5"},
        {"nimi": "Eka", "tilavuus": "abc"},
        {"nimi": "Eka", "tilavuus": "nan"},
    ],
)
def test_virheellinen_luonti_ei_lisaa_varastoa(client, tiedot):
    response = client.post("/varastot", data=tiedot)

    assert response.status_code == 400
    assert "Ei varastoja." in response.get_data(as_text=True)


def test_lisaa_tavaraa_varastoon(client):
    luo_varasto(client)

    response = client.post("/varastot/1/lisaa", data={"maara": "4"})

    assert response.status_code == 302
    body = client.get("/varastot").get_data(as_text=True)
    assert "<td>4.0</td>" in body
    assert "<td>6.0</td>" in body


def test_lisaa_yli_tilavuuden(client):
    luo_varasto(client)

    client.post("/varastot/1/lisaa", data={"maara": "100"})

    body = client.get("/varastot").get_data(as_text=True)
    assert "<td>10.0</td>" in body
    assert "<td>0.0</td>" in body


def test_ottaa_tavaraa_varastosta(client):
    luo_varasto(client)
    client.post("/varastot/1/lisaa", data={"maara": "8"})

    response = client.post("/varastot/1/ota", data={"maara": "3"})

    assert response.status_code == 302
    body = client.get("/varastot").get_data(as_text=True)
    assert "<td>5.0</td>" in body


def test_ottaa_kaiken_varastosta(client):
    luo_varasto(client)
    client.post("/varastot/1/lisaa", data={"maara": "8"})

    client.post("/varastot/1/ota", data={"maara": "100"})

    body = client.get("/varastot").get_data(as_text=True)
    assert "<td>0.0</td>" in body


@pytest.mark.parametrize("polku", ["/varastot/1/lisaa", "/varastot/1/ota"])
@pytest.mark.parametrize("maara", ["", "0", "-1", "abc", "nan"])
def test_virheellinen_maara_ei_muuta_saldoa(client, polku, maara):
    luo_varasto(client)

    response = client.post(polku, data={"maara": maara})

    assert response.status_code == 400
    assert "<td>0</td>" in response.get_data(as_text=True)


@pytest.mark.parametrize("polku", ["/varastot/999/lisaa", "/varastot/999/ota"])
def test_tuntematon_varasto_palauttaa_404(client, polku):
    response = client.post(polku, data={"maara": "1"})

    assert response.status_code == 404


def test_desimaalierotin_komma_toimii(client):
    luo_varasto(client, "Eka", "10,5")

    client.post("/varastot/1/lisaa", data={"maara": "2,5"})

    body = client.get("/varastot").get_data(as_text=True)
    assert "10.5" in body
    assert "<td>2.5</td>" in body


def test_sovellukset_eivat_jaa_varastoja():
    eka = create_app().test_client()
    toka = create_app().test_client()

    luo_varasto(eka, "Eka", "10")

    assert "Eka" in eka.get("/varastot").get_data(as_text=True)
    assert "Ei varastoja." in toka.get("/varastot").get_data(as_text=True)
