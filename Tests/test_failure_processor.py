# Bu araç @keyiflerolsun tarafından | @KekikAkademi için yazılmıştır.

from KekikStream.Core        import ExtractResult, PluginBase
from KekikStream.Core.Plugin import PluginExtraction
from types                   import SimpleNamespace
from unittest                import IsolatedAsyncioTestCase, main, mock


class _Kaynak:
    httpx = SimpleNamespace(headers={"User-Agent" : "test"})

    def __init__(self, name: str, hata: Exception | None = None):
        self.name = name
        self.hata = hata

    async def extract(self, url, referer=None):
        if self.hata:
            raise self.hata

        return ExtractResult(name=self.name, url=url, referer=referer)


class _Kaynaklar:
    kaynaklar = {"iyi" : _Kaynak("Iyi"), "bozuk" : _Kaynak("Bozuk", ValueError("video yok"))}

    def find_extractor(self, url):
        return self.kaynaklar.get(url.rsplit("/", 1)[-1])


class _Eklenti(PluginBase):
    name          = "Deneme"
    get_main_page = search = load_item = load_links = None

    def __init__(self):
        self.ex_manager         = _Kaynaklar()
        self.failed_extractions = []

    async def dene(self):
        return await self.gather_with_limit([self.extract(f"https://ornek.test/{ad}") for ad in ("bozuk", "iyi")])


class FailureProcessorTests(IsolatedAsyncioTestCase):
    def setUp(self):
        self.eklenti = _Eklenti()
        yama         = mock.patch.object(PluginExtraction, "konsol")
        self.konsol  = yama.start()
        self.addCleanup(yama.stop)

    def _satirlar(self):
        return [cagri.args for cagri in self.konsol.log.call_args_list]

    async def test_default_logs_error(self):
        bozuk, iyi = await self.eklenti.dene()
        self.assertIsNone(bozuk)
        self.assertEqual(iyi.name, "Iyi")
        self.assertEqual(self._satirlar(), [
            ("Extractor hatası", {"eklenti" : "Deneme", "extractor" : "Bozuk", "hata" : "ValueError: video yok"}, "hata"),
        ])

    async def test_processor_replaces_log(self):
        dusenler                       = []
        self.eklenti.failure_processor = lambda eklenti, extractor, hata: dusenler.append((eklenti, extractor, str(hata)))
        _, iyi                         = await self.eklenti.dene()
        self.assertEqual(iyi.name, "Iyi")
        self.assertEqual(dusenler, [("Deneme", "Bozuk", "video yok")])
        self.assertEqual(self._satirlar(), [])
        self.assertEqual(self.eklenti.failed_extractions, [
            {"url" : "https://ornek.test/bozuk", "extractor" : "Bozuk", "name" : "", "error" : "video yok"},
        ])

    async def test_failing_processor_keeps_other_sources(self):
        self.eklenti.failure_processor = mock.Mock(side_effect=RuntimeError("işleyici"))
        _, iyi                         = await self.eklenti.dene()
        self.assertEqual(iyi.name, "Iyi")
        self.assertEqual([satir[0] for satir in self._satirlar()], ["Hata işleyicisi düştü", "Extractor hatası"])
        self.assertEqual(len(self.eklenti.failed_extractions), 1)


if __name__ == "__main__":
    main()
