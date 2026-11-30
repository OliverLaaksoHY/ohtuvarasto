from varasto import Varasto


class VarastoRekisteri:
    def __init__(self):
        self._varastot = {}
        self._seuraava_id = 1

    def luo_varasto(self, nimi, tilavuus):
        varasto_id = self._seuraava_id
        self._seuraava_id += 1
        self._varastot[varasto_id] = {
            "nimi": nimi,
            "varasto": Varasto(tilavuus),
        }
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
        return True

    def ota_varastosta(self, varasto_id, maara):
        tiedot = self.hae_varasto(varasto_id)
        if tiedot is None:
            return None
        return tiedot["varasto"].ota_varastosta(maara)
