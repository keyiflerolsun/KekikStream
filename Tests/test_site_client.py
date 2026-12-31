# Bu araç @keyiflerolsun tarafından | @KekikAkademi için yazılmıştır.

"""`self.http`: istekler yerel sunucuya gerçek istemciyle gider."""

from Kekik.http       import HTTPError
from KekikStream.Core import ExtractorBase, PluginBase
from unittest         import IsolatedAsyncioTestCase, main
import asyncio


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


class SiteClientTests(IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.lines  = []
        self.server = await asyncio.start_server(self._answer, "127.0.0.1", 0)
        self.origin = f"http://127.0.0.1:{self.server.sockets[0].getsockname()[1]}"

    async def asyncTearDown(self):
        self.server.close()
        self.server.close_clients()

    async def _answer(self, reader, writer):
        head = (await reader.readuntil(b"\r\n\r\n")).decode()
        line = head.split("\r\n")[0]
        path = line.split()[1]
        self.lines.append(line)
        status = "200 OK"
        if path.endswith("/yok"):
            status = "404 Not Found"
        elif path.endswith("/tasi"):
            status = "302 Found\r\nLocation: /son"

        writer.write(f"HTTP/1.1 {status}\r\nContent-Length: 2\r\nConnection: close\r\n\r\nok".encode())
        await writer.drain()
        writer.close()

    def _open(self, kind, **options):
        client          = kind(**options)
        client.main_url = self.origin
        self.addAsyncCleanup(client.close)

        return client

    async def test_plugin_raises_and_extractor_reads_the_status(self):
        plugin, extractor = self._open(Plugin), self._open(Extractor)
        with self.assertRaises(HTTPError) as caught:
            await plugin.http.get("/yok")

        self.assertEqual(caught.exception.response.status_code, 404)
        self.assertEqual((await plugin.http.get("/yok", strict=False)).status_code, 404)
        self.assertEqual((await extractor.http.get(f"{self.origin}/yok")).status_code, 404)

    async def test_redirects_are_followed_unless_refused(self):
        plugin = self._open(Plugin)
        self.assertEqual((await plugin.http.get("/tasi")).url, f"{self.origin}/son")
        self.assertEqual((await plugin.http.get("/tasi", allow_redirects=False)).headers["Location"], "/son")

    async def test_proxy_carries_the_request(self):
        for proxy in (self.origin, {"http" : self.origin, "https" : self.origin}):
            with self.subTest(proxy):
                self.lines.clear()
                self.assertEqual((await self._open(Plugin, proxy=proxy).http.get("http://site.example/a")).text, "ok")
                self.assertEqual(self.lines, ["GET http://site.example/a HTTP/1.1"])


if __name__ == "__main__":
    main()
