# Bu araç @keyiflerolsun tarafından | @KekikAkademi için yazılmıştır.

from .CLI     import pypi_kontrol_guncelle, konsol
from .CLI.App import KekikStream
from .Core    import PluginManager, ExtractorManager, UIManager, MediaManager, PluginBase, ExtractorBase, SeriesInfo, ExtractResult
from asyncio  import run

def basla():
    # PyPI güncellemelerini kontrol et
    pypi_kontrol_guncelle("KekikStream")

    # Uygulamayı başlat; yakalanmayan hata Kekik.konsol'un excepthook'una düşer (olay + yığın izi, çıkış kodu 1)
    try:
        run(KekikStream().start())
    except KeyboardInterrupt:
        konsol.log("Çıkış yapıldı")
