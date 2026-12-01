"""Prepoznavanje instaliranih izvora podataka i vizuelizatora."""

import logging
from importlib.metadata import entry_points
from typing import TypeVar

from sok.api import DataSourcePlugin, Plugin, VisualizerPlugin


_logger = logging.getLogger(__name__)
_PluginType = TypeVar("_PluginType", bound=Plugin)


class PluginRegistry:
    """Ucitava plugin-ove registrovane u Python okruzenju."""

    def discover_data_sources(self) -> list[DataSourcePlugin]:
        """
        :return: instance instaliranih izvora podataka
        :rtype: list[DataSourcePlugin]
        """
        return self._discover("sok.datasource", DataSourcePlugin)

    def discover_visualizers(self) -> list[VisualizerPlugin]:
        """
        :return: instance instaliranih vizuelizatora
        :rtype: list[VisualizerPlugin]
        """
        return self._discover("sok.visualizer", VisualizerPlugin)

    @staticmethod
    def _discover(group: str, plugin_type: type[_PluginType]) -> list[_PluginType]:
        plugins: list[_PluginType] = []
        for entry_point in entry_points(group=group):
            try:
                plugin_class = entry_point.load()
            except (ImportError, AttributeError) as error:
                _logger.warning("Plugin '%s' iz grupe '%s' nije ucitan: %s", entry_point.name, group, error)
                continue

            if not isinstance(plugin_class, type) or not issubclass(plugin_class, plugin_type):
                _logger.warning(
                    "Plugin '%s' iz grupe '%s' mora da nasledjuje %s.",
                    entry_point.name,
                    group,
                    plugin_type.__name__,
                )
                continue

            try:
                plugins.append(plugin_class())
            except TypeError as error:
                _logger.warning(
                    "Plugin '%s' iz grupe '%s' nije moguce instancirati: %s", entry_point.name, group, error
                )

        return plugins
