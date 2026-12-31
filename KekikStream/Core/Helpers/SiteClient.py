# Bu araç @keyiflerolsun tarafından | @KekikAkademi için yazılmıştır.

from Kekik.http import Cookies, Headers, HttpClient, HTTPError, Response

# Bağlantıyı alan oynatıcıya da aynı değer gider.
USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 15.7; rv:135.0) Gecko/20100101 Firefox/135.0"


class SiteClient(HttpClient):
    """
    Eklentinin ve çıkarıcının istemcisi (`self.http`): Firefox oturumu, istek başına 3 sn, istekler arasında taşınan çerez.

    `site` verilirse göreli adres onun o anki `main_url`'ine bağlanır.
    Yönlendirme izlenir. `strict` 2xx dışındaki yanıtı `HTTPError` yapar; `allow_redirects=False` diyen çağrı 3xx yanıtını hata olarak değil,
    adresini okumak için alır. Tek istekte `strict=False` durum kodunu çağırana bırakır.
    `headers` her isteğe eklenir, `jar` çerez kavanozudur. Oturum ilk istekte açılır.
    """

    def __init__(self, site=None, *, strict: bool = False, proxy: str | dict | None = None):
        super().__init__(USER_AGENT, timeout=3, cookies=True)
        self.site    = site
        self.strict  = strict
        self.proxies = {"http" : proxy, "https" : proxy} if isinstance(proxy, str) else proxy
        self.headers = Headers({"User-Agent" : USER_AGENT, "Accept" : "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"})
        self.jar     = Cookies()

    async def start(self):
        if self._session is None:
            await super().start()
            self._session.headers = self.headers
            # Oturum verilen kavanozu kopyalar; içindeki CookieJar verilince ikisi aynı çerezleri görür
            self._session.cookies = self.jar.jar
            self._session.proxies = self.proxies or {}

    async def head(self, url: str, **options) -> Response:
        return await self.request("HEAD", url, **options)

    async def request(self, method: str, url: str, **options) -> Response:
        """`stream=True` yanıtında durum kodunu çağıran denetler."""
        await self.start()
        strict   = options.pop("strict", self.strict)
        options  = {"impersonate" : "firefox", "allow_redirects" : True} | options
        response = await super().request(method, self._absolute(url), **options)
        accepted = 300 if options["allow_redirects"] else 400
        if strict and not options.get("stream") and not 200 <= response.status_code < accepted:
            raise HTTPError(f"HTTP Error {response.status_code}: {response.reason}", 0, response)

        return response

    def _absolute(self, url: str) -> str:
        url = url.strip()
        if url.startswith("//"):
            url = f"https:{url}"
        elif url and self.site and not url.startswith(("http://", "https://")):
            url = f"{self.site.main_url.rstrip('/')}/{url.removeprefix('/')}"

        # curl köşeli ayracı olduğu gibi yollar; sorguda kodlu gitmesi gerekir (RFC 3986)
        address, mark, query = url.partition("?")

        return address + mark + query.replace("[", "%5B").replace("]", "%5D")
