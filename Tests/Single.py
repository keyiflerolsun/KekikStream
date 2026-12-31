# Bu araç @keyiflerolsun tarafından | @KekikAkademi için yazılmıştır.

"""Tek eklentiyi baştan sona dener: `python Tests/Single.py <Eklenti>` (adsız: ilk eklenti)."""

# -- Ana dizine geçip path ekle
import sys, os

script_dir = os.path.dirname(os.path.abspath(__file__))
root_dir   = os.path.dirname(script_dir)
os.chdir(root_dir)
sys.path.append(root_dir)
# ---------------------------------------------------------->

from KekikStream.CLI  import konsol
from asyncio          import run
from KekikStream.Core import PluginBase, PluginManager, SeriesInfo


async def try_plugin(plugin: PluginBase):
    """İlk dolu kategorinin ilk içeriğini açar ve ilk bağlantısını oynatır."""
    konsol.log(plugin.name, {"main_url" : plugin.main_url, "favicon" : plugin.favicon, "description" : plugin.description})

    for url, category in plugin.main_page.items():
        konsol.log("Kategori", {"ad" : category, "url" : url})
        items = await plugin.get_main_page(1, url, category)
        if not items:
            continue

        konsol.print(items[0])
        detail = await plugin.load_item(items[0].url)
        konsol.print(detail)
        if not detail:
            return

        is_series = isinstance(detail, SeriesInfo)
        if is_series and not detail.episodes:
            konsol.log("Bölüm bulunamadı", {"dizi" : detail.title}, "uyari")
            return

        links = await plugin.load_links(detail.episodes[0].url if is_series else detail.url)
        if not links:
            konsol.log("Bağlantı bulunamadı", {"içerik" : detail.title}, "uyari")
            return

        konsol.log("Bağlantı", {"ad" : links[0].name, "url" : links[0].url})
        await plugin.play(**links[0].model_dump())

        return

    konsol.log("Dolu kategori yok", {"eklenti" : plugin.name}, "uyari")


async def main():
    plugins = PluginManager()
    names   = sys.argv[1:2] or plugins.get_plugin_names()[:1]
    try:
        for name in names:
            if plugin := plugins.select_plugin(name):
                await try_plugin(plugin)
            else:
                konsol.log("Eklenti yok", {"istenen" : name, "olanlar" : ", ".join(plugins.get_plugin_names())}, "hata")
    finally:
        await plugins.close_plugins()


if __name__ == "__main__":
    run(main())
