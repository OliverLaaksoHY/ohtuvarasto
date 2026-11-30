# ohtuvarasto


[![GHA workflow badge](https://github.com/OliverLaaksoHY/ohtuvarasto/actions/workflows/main.yml/badge.svg)](https://github.com/OliverLaaksoHY/ohtuvarasto/actions)
[![codecov](https://codecov.io/github/OliverLaaksoHY/ohtuvarasto/graph/badge.svg?token=AJG86BT6DG)](https://codecov.io/github/OliverLaaksoHY/ohtuvarasto)

Flask-pohjainen web-käyttöliittymä varastojen luontiin, listaamiseen sekä tavaroiden lisäämiseen ja ottamiseen.

## Käyttö

Asenna riippuvuudet:

```sh
uv sync
```

Käynnistä palvelin:

```sh
uv run flask --app src/app.py run
```

Avaa selaimessa osoite http://127.0.0.1:5000. Varastot säilyvät palvelimen muistissa, joten ne nollautuvat uudelleenkäynnistyksessä.

## Testit

```sh
uv run pytest
```
