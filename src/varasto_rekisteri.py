import json
from pathlib import Path

from varasto import Varasto


class VarastoRekisteri:
    def __init__(self, tietotiedosto=None):
        self._tietotiedosto = tietotiedosto
        self._varastot = {}
        self._seuraava_id = 1
        self._lataa()

    def _lataa(self):
        if self._tietotiedosto is None:
            return
        polku = Path(self._tietotiedosto)
        if not polku.exists():
            return
        for rivi in json.loads(polku.read_text(encoding="utf-8")):
            varasto_id = rivi["id"]
            self._varastot[varasto_id] = {
                "nimi": rivi["nimi"],
                "varasto": Varasto(rivi["tilavuus"], rivi["saldo"]),
            }
            self._seuraava_id = max(self._seuraava_id, varasto_id + 1)

    def _tallenna(self):
        if self._tietotiedosto is None:
            return
        rivit = [
            {
                "id": varasto_id,
                "nimi": tiedot["nimi"],
                "tilavuus": tiedot["varasto"].tilavuus,
                "saldo": tiedot["varasto"].saldo,
            }
            for varasto_id, tiedot in self._varastot.items()
        ]
        with Path(self._tietotiedosto).open(
            "w", encoding="utf-8"
        ) as tiedosto:
            json.dump(rivit, tiedosto, indent=2)

    def luo_varasto(self, nimi, tilavuus):
        varasto_id = self._seuraava_id
        self._seuraava_id += 1
        self._varastot[varasto_id] = {
            "nimi": nimi,
            "varasto": Varasto(tilavuus),
        }
        self._tallenna()
        return varasto_id

    def kaikki_varastot(self):
        return [
            {
                "id": varasto_id,
                "nimi": tiedot["nimi"],
                "tilavuus": tiedot["varasto"].tilavuus,
                "saldo": tiedot["varasto"].saldo,
                "vapaa_tila": tiedot["varasto"].paljonko_mahtuu(),
            }
            for varasto_id, tiedot in self._varastot.items()
        ]

    def hae_varasto(self, varasto_id):
        return self._varastot.get(varasto_id)

    def lisaa_varastoon(self, varasto_id, maara):
        tiedot = self.hae_varasto(varasto_id)
        if tiedot is None:
            return False
        tiedot["varasto"].lisaa_varastoon(maara)
        self._tallenna()
        return True

    def ota_varastosta(self, varasto_id, maara):
        tiedot = self.hae_varasto(varasto_id)
        if tiedot is None:
            return None
        saatu_maara = tiedot["varasto"].ota_varastosta(maara)
        self._tallenna()
        return saatu_maara

    def poista_varasto(self, varasto_id):
        if varasto_id not in self._varastot:
            return False
        del self._varastot[varasto_id]
        self._tallenna()
        return True
