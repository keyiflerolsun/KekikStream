# Bu araç @keyiflerolsun tarafından | @KekikAkademi için yazılmıştır.

"""Paketin her modülü yalnız pyproject'teki bağımlılıklarla açılır; eksik bağımlılık temiz kurulumda burada görünür."""

from importlib import import_module
from pkgutil   import walk_packages
from unittest  import TestCase, main
import KekikStream


class ImportTest(TestCase):
    def test_every_module_imports(self):
        names = [module.name for module in walk_packages(KekikStream.__path__, "KekikStream.") if not module.name.endswith("__main__")]
        self.assertGreater(len(names), 20)
        for name in names:
            with self.subTest(name):
                import_module(name)


if __name__ == "__main__":
    main()
