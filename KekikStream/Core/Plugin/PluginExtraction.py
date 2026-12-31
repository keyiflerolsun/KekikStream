# Bu araç @keyiflerolsun tarafından | @KekikAkademi için yazılmıştır.

from ...CLI                      import konsol
from ..Extractor.ExtractorModels import ExtractResult


class PluginExtractionMixin:
    failed_extractions_max_entries = 1000

    def _record_failed_extraction(self, failure):
        # Uzun ömürlü API nesnelerinde hata geçmişi tüm trafik boyunca büyümemeli.
        self.failed_extractions.append(failure)
        limit    = max(0, self.failed_extractions_max_entries)
        overflow = len(self.failed_extractions) - limit
        if overflow > 0:
            del self.failed_extractions[:overflow]

    def _report_failed_extraction(self, extractor: str, hata: Exception):
        """Düşen kaynağı bildirir: `failure_processor(eklenti, extractor, hata)` bağlıysa kaydı o yazar, yoksa hata olarak yazılır."""
        if self.failure_processor is not None:
            try:
                return self.failure_processor(self.name, extractor, hata)
            except Exception as islem_hatasi:
                # İşleyici düşse de öteki kaynakların çıkarımı sürer, düşen kaynak aşağıda yazılır.
                konsol.log("Hata işleyicisi düştü", {"eklenti" : self.name, "hata" : f"{type(islem_hatasi).__name__}: {islem_hatasi}"}, "hata")

        konsol.log("Extractor hatası", {"eklenti" : self.name, "extractor" : extractor, "hata" : f"{type(hata).__name__}: {hata}"}, "hata")

    async def extract(
        self,
        url           : str,
        referer       : str        = None,
        prefix        : str | None = None,
        name_override : str | None = None
    ) -> ExtractResult | list[ExtractResult] | None:
        """
        Extractor ile video URL'sini çıkarır.

        Args:
            url           : Iframe veya video URL'si
            referer       : Referer header (varsayılan: plugin main_url)
            prefix        : İsmin başına eklenecek opsiyonel etiket (örn: "Türkçe Dublaj")
            name_override : İsmi tamamen değiştirecek opsiyonel etiket (Extractor adını ezer)

        Returns:
            ExtractResult: Extractor sonucu (name prefix ile birleştirilmiş) veya None

        Extractor bulunamadığında veya hata oluştuğunda uyarı verir.
        """
        if referer is None:
            referer = f"{self.main_url}/"

        extractor = self.ex_manager.find_extractor(url)
        if not extractor:
            konsol.log("Extractor bulunamadı", {"eklenti" : self.name, "url" : url}, "uyari")
            self._record_failed_extraction({"url" : url, "extractor" : "", "name" : name_override or prefix or "", "error" : "Extractor bulunamadı"})

            return None

        try:
            data = await extractor.extract(url, referer=referer)

            # Liste ise her bir öğe için prefix/override ekle
            if isinstance(data, list):
                for item in data:
                    item.extractor = extractor.name
                    if not item.user_agent:
                        item.user_agent = extractor.httpx.headers.get("User-Agent")

                    if name_override:
                        item.name = name_override
                    elif prefix and item.name:
                        if item.name.lower() in prefix.lower():
                            item.name = prefix
                        else:
                            item.name = f"{prefix} | {item.name}"

                return data

            # Tekil öğe ise
            if data is None:
                return None

            data.extractor = extractor.name
            if not data.user_agent:
                data.user_agent = extractor.httpx.headers.get("User-Agent")

            if name_override:
                data.name = name_override
            elif prefix and data.name:
                if data.name.lower() in prefix.lower():
                    data.name = prefix
                else:
                    data.name = f"{prefix} | {data.name}"

            return data
        except Exception as hata:
            self._report_failed_extraction(extractor.name, hata)
            self._record_failed_extraction({"url" : url, "extractor" : extractor.name, "name" : name_override or prefix or "", "error" : str(hata)})

            return None
