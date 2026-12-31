# Bu araç @keyiflerolsun tarafından | @KekikAkademi için yazılmıştır.

from curl_cffi.requests        import AsyncSession
from httpx                     import AsyncClient
from .ExtractorModels          import ExtractResult
from ..Helpers                 import PlayabilityHelper, fix_url
from ..Helpers.FallbackClients import SSL_CONTEXT
from abc                       import ABC, abstractmethod
from contextvars               import ContextVar
from urllib.parse              import urlparse
import asyncio


_recursive_chain = ContextVar("extractor_recursive_chain", default=())


class ExtractorBase(ABC):
    # Çıkarıcının temel özellikleri
    name     : str = "Extractor"
    main_url : str = ""

    def __init__(self):
        # curl_cffi: tarayıcı oturumuyla istek
        self._cf_session = AsyncSession(impersonate="firefox", timeout=3)
        self._cf_session.headers.update({
            "User-Agent" : "Mozilla/5.0 (Macintosh; Intel Mac OS X 15.7; rv:135.0) Gecko/20100101 Firefox/135.0",
            "Accept"     : "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
        })

        # httpx - lightweight and safe for most HTTP requests
        self.httpx = AsyncClient(timeout=3, verify=SSL_CONTEXT)
        self.httpx.headers.update(self._cf_session.headers)
        self.httpx.headers.update({
            "User-Agent" : "Mozilla/5.0 (Macintosh; Intel Mac OS X 15.7; rv:135.0) Gecko/20100101 Firefox/135.0",
            "Accept"     : "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
        })

        # Metot sarmalama (ExtractResult URL'lerinin oynatılabilirliğini doğrular)
        self._wrap_extract_method()

    def can_handle_url(self, url: str) -> bool:
        if not isinstance(url, str) or not url:
            return False

        try:
            parsed = urlparse(url)
            host   = (parsed.hostname or "").lower().rstrip(".")
            if parsed.scheme not in ("http", "https") or not host:
                return False

            domains = [self.main_url, *getattr(self, "supported_domains", [])]
            for domain in filter(None, domains):
                candidate = urlparse(domain if "://" in domain else f"https://{domain}")
                hostname  = (candidate.hostname or "").lower().rstrip(".")
                if hostname and (host == hostname or host.endswith(f".{hostname}")):
                    return True
        except ValueError:
            return False

        return False

    def get_base_url(self, url: str) -> str:
        """URL'den base URL'i çıkar (scheme + netloc)"""
        parsed = urlparse(url)
        return f"{parsed.scheme}://{parsed.netloc}"

    @abstractmethod
    async def extract(self, url: str, referer: str | None = None) -> ExtractResult | list[ExtractResult] | None:
        # Alt sınıflar tarafından uygulanacak medya çıkarma fonksiyonu
        pass

    async def close(self):
        """Close HTTP clients."""
        await self.httpx.aclose()
        await self._cf_session.close()

    async def async_cf_get(self, url: str, **kwargs):
        """Tarayıcı oturumuyla (curl_cffi) GET isteği."""
        return await self._cf_session.get(url, **kwargs)

    async def async_cf_post(self, url: str, **kwargs):
        """Tarayıcı oturumuyla (curl_cffi) POST isteği."""
        return await self._cf_session.post(url, **kwargs)

    def fix_url(self, url: str) -> str:
        return fix_url(url, self.main_url)

    def _wrap_extract_method(self):
        """extract metodunu dinamik olarak sarmalar ve oynatılamayan linkleri ayıklar."""
        original_extract = getattr(self, "extract", None)
        if not original_extract or getattr(original_extract, "__wb_wrapped_extract__", False):
            return

        def _drop_empty_subtitles(item: ExtractResult) -> None:
            # Bazı extractor'lar boş `url`'li Subtitle üretebiliyor (ör. kaynak
            # JSON'da subtitle "file" alanı boş) - bu çöp kayıtları tüm
            # extractor'lar için tek noktadan (bu wrapper) süz.
            if item.subtitles:
                item.subtitles = [sub for sub in item.subtitles if sub.url]

        async def wrapped_extract(url: str, referer: str | None = None, *args, **kwargs) -> ExtractResult | list[ExtractResult] | None:
            try:
                res = await original_extract(url, referer, *args, **kwargs)
                if not res:
                    return None

                # Liste ise asyncio.gather ile paralel doğrulama yap
                if isinstance(res, list):
                    extract_items = [item for item in res if isinstance(item, ExtractResult)]

                    if not extract_items:
                        return None

                    # Görevleri hazırla
                    tasks = [PlayabilityHelper.is_url_playable(item) for item in extract_items]

                    # Paralel olarak çalıştır
                    playability_results = await asyncio.gather(*tasks)

                    # Sonuçları eşleştir ve filtrele
                    valid_results = [
                        item for item, (is_playable, _) in zip(extract_items, playability_results)
                        if is_playable
                    ]
                    for item in valid_results:
                        _drop_empty_subtitles(item)

                    return valid_results if valid_results else None

                # Tekil öğe ise tekli doğrulama yap
                elif isinstance(res, ExtractResult):
                    is_playable, _ = await PlayabilityHelper.is_url_playable(res)
                    if is_playable:
                        _drop_empty_subtitles(res)
                        return res
                    else:
                        return None

                return res
            except Exception as e:
                raise e

        wrapped_extract.__wb_wrapped_extract__ = True
        self.extract                           = wrapped_extract

    async def extract_recursive(self, url: str, referer: str | None = None, extractor_dir="Extractors"):
        """Bulunan bağlantıyı başka bir extractor'a devreder"""
        if not hasattr(self, "_ext_manager"):
            from .ExtractorManager import ExtractorManager  # noqa: lazy — ExtractorManager, ExtractorBase'i import eder (circular dependency)
            self._ext_manager = ExtractorManager(extractor_dir=extractor_dir)

        extractor = self._ext_manager.find_extractor(url)
        if not extractor or extractor is self or type(extractor) is type(self):
            return None

        # Aynı hedefe geri dönen yönlendirmeler ortak havuzda sonsuz çağrı üretmemeli.
        target = (id(extractor), url)
        chain  = _recursive_chain.get()
        if target in chain:
            return None

        token = _recursive_chain.set((*chain, target))
        try:
            return await extractor.extract(url, referer=referer)
        finally:
            _recursive_chain.reset(token)
