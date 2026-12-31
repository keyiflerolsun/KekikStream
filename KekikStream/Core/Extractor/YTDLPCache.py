# Bu araç @keyiflerolsun tarafından | @KekikAkademi için yazılmıştır.

from ...CLI           import konsol
from yt_dlp.extractor import gen_extractors

# Global cache (module-level singleton)
_YTDLP_EXTRACTORS_CACHE = None
_CACHE_INITIALIZED      = False

def get_ytdlp_extractors() -> list:
    """
    yt-dlp extractorlarını cache'le ve döndür

    Returns:
        list: yt-dlp extractor sınıfları
    """
    global _YTDLP_EXTRACTORS_CACHE, _CACHE_INITIALIZED

    if _CACHE_INITIALIZED:
        return _YTDLP_EXTRACTORS_CACHE

    try:
        extractors = list(gen_extractors())
        extractors = [ie for ie in extractors if ie.ie_key() != 'Generic']

        _YTDLP_EXTRACTORS_CACHE = extractors
        _CACHE_INITIALIZED      = True

        return extractors

    except Exception as e:
        konsol.log("yt-dlp extractor önbelleği kurulamadı", {"hata" : f"{type(e).__name__}: {e}"}, "hata")
        _YTDLP_EXTRACTORS_CACHE = []
        _CACHE_INITIALIZED      = True

        return []
