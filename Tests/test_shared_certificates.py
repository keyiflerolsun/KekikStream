# Bu araç @keyiflerolsun tarafından | @KekikAkademi için yazılmıştır.

"""Eklenti ve extractor istemcileri kök sertifikaları yeniden yüklemez."""

from KekikStream.Core import ExtractorBase, PluginBase
from unittest         import TestCase, main
from unittest.mock    import patch


class Extractor(ExtractorBase):
    async def extract(self, url, referer=None):
        return None


class Plugin(PluginBase):
    async def get_main_page(self, page, url, category):
        return []

    async def search(self, query):
        return []

    async def load_item(self, url):
        return None

    async def load_links(self, url):
        return []


class SharedCertificatesTest(TestCase):
    def test_clients_do_not_load_certificates_again(self):
        with patch("ssl.create_default_context", side_effect=AssertionError("sertifikalar yeniden yüklendi")):
            Extractor()
            Plugin()
            Plugin(proxy="http://127.0.0.1:9")


if __name__ == "__main__":
    main()
