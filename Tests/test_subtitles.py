# Bu araç @keyiflerolsun tarafından | @KekikAkademi için yazılmıştır.

from KekikStream.Core import ExtractResult, PluginBase, Subtitle
from unittest         import TestCase, main


def sonuc(name: str, *altyazilar: tuple[str, str]) -> ExtractResult:
    return ExtractResult(name=name, url=f"https://ornek.test/{name}", subtitles=[Subtitle(name=ad, url=url) for ad, url in altyazilar])


def adlar(sonuclar: list[ExtractResult]) -> list[list[str]]:
    return [[altyazi.name for altyazi in s.subtitles] for s in sonuclar]


class Altyazi(TestCase):
    def test_altyazi_oteki_baglantilara_da_verilir(self):
        sonuclar = PluginBase.sync_subtitles([sonuc("Altyazılı", ("Türkçe", "tr1")), sonuc("Yedek"), sonuc("Yedek 2", ("Türkçe", "tr2"), ("English", "en"))])
        self.assertEqual(adlar(sonuclar), [["Türkçe", "Türkçe (2)", "English"]] * 3)

    def test_dublaj_baska_baglantinin_altyazisini_almaz(self):
        for ad in ("Türkçe Dublaj", "TÜRKÇE DUBLAJ", "Vidmoly | dublajlı"):
            with self.subTest(ad):
                sonuclar = PluginBase.sync_subtitles([sonuc(ad), sonuc("Altyazılı", ("Türkçe", "tr")), sonuc("Yedek")])
                self.assertEqual(adlar(sonuclar), [[], ["Türkçe"], ["Türkçe"]])

    def test_dublajin_kendi_altyazisi_kalir(self):
        sonuclar = PluginBase.sync_subtitles([sonuc("Altyazılı", ("Türkçe", "a"), ("Türkçe", "b")), sonuc("Türkçe Dublaj", ("Türkçe", "c"), ("Forced", "f"))])
        self.assertEqual([[a.url for a in s.subtitles] for s in sonuclar], [["a", "b", "f"], ["c", "f"]])
        self.assertEqual(adlar(sonuclar)[1], ["Türkçe", "Forced"])


if __name__ == "__main__":
    main()
