# Bu araç @keyiflerolsun tarafından | @KekikAkademi için yazılmıştır.

from ...CLI         import konsol
from .ExtractorBase import ExtractorBase
from pathlib        import Path
import os, importlib.util, traceback

class ExtractorLoader:
    def __init__(self, extractors_dir: str):
        # Yerel ve global çıkarıcı dizinlerini ayarla
        self.local_extractors_dir  = Path(extractors_dir)
        self.global_extractors_dir = Path(__file__).parent.parent.parent / "Extractors"

    def load_all(self) -> list[ExtractorBase]:
        extractors = []

        # Yerel Extractor'lar varsa önce onları yükle (ek/öncelikli yetenekler)
        # Eğer yerel dizin global dizinle aynıysa (örn: doğrudan core'da çalışırken) tekrar yükleme yapma
        if self.local_extractors_dir.exists() and self.local_extractors_dir.resolve() != self.global_extractors_dir.resolve():
            extractors.extend(self._load_from_directory(self.local_extractors_dir))

        # Global Extractor'ları her zaman yükle (temel yetenekler)
        if self.global_extractors_dir.exists():
            extractors.extend(self._load_from_directory(self.global_extractors_dir))

        # Benzersizliği sağlama (modül adı + sınıf adı bazında)
        unique_extractors = []
        seen_names        = set()
        for ext in extractors:
            identifier = f"{ext.__module__}.{ext.__name__}"
            if identifier not in seen_names:
                unique_extractors.append(ext)
                seen_names.add(identifier)


        if not unique_extractors:
            konsol.log("Yüklenecek extractor bulunamadı", level="uyari")

        return unique_extractors

    def _load_from_directory(self, directory: Path) -> list[ExtractorBase]:
        extractors = []

        # Dizindeki tüm .py dosyalarını tara
        for file in os.listdir(directory):
            if file.endswith(".py") and not file.startswith("__"):
                module_name       = file[:-3]  # .py uzantısını kaldır
                module_extractors = self._load_extractor(directory, module_name)
                if module_extractors:
                    extractors.extend(module_extractors)

        return extractors

    def _load_extractor(self, directory: Path, module_name: str):
        try:
            # Modül dosyasını bul ve yükle
            path = directory / f"{module_name}.py"
            spec = importlib.util.spec_from_file_location(module_name, path)
            if not spec or not spec.loader:
                return []

            # Modülü içe aktar
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            # Yalnızca doğru modülden gelen ExtractorBase sınıflarını yükle (TÜM CLASS'LAR)
            extractors = []
            for attr in dir(module):
                obj = getattr(module, attr)
                # isinstance kontrolünü __module__ kontrolünden ÖNCE yap
                if isinstance(obj, type) and issubclass(obj, ExtractorBase) and obj is not ExtractorBase and obj.__module__ == module_name:
                    extractors.append(obj)

            return extractors

        except Exception as hata:
            konsol.log(
                "Extractor yüklenemedi",
                {"modül" : module_name, "hata" : f"{type(hata).__name__}: {hata}", "iz" : traceback.format_exc().rstrip()},
                "hata"
            )

        return []
