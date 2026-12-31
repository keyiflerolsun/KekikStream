# Bu araç @keyiflerolsun tarafından | @KekikAkademi için yazılmıştır.

"""Bütün eklentileri sırayla baştan sona dener: `python Tests/Multi.py`."""

from Single           import try_plugin
from KekikStream.CLI  import konsol
from asyncio          import run
from KekikStream.Core import PluginManager


async def main():
    plugins = PluginManager()
    try:
        for name in plugins.get_plugin_names():
            try:
                await try_plugin(plugins.select_plugin(name))
            except Exception as error:
                konsol.log("Eklenti düştü", {"eklenti" : name}, error=error)
    finally:
        await plugins.close_plugins()


if __name__ == "__main__":
    run(main())
