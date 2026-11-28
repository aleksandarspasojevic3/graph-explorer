"""Komunikacija platforme sa izvorima podataka i vizuelizatorima."""

from typing import Iterable, TypeVar

from sok.api import DataSourcePlugin, Graph, GraphError, Plugin, VisualizerPlugin


_PluginType = TypeVar("_PluginType", bound=Plugin)


class GraphServiceError(GraphError):
    """Graf ili plugin nije dostupan ili izvor ne prihvata prosledjene parametre."""


class GraphService:
    """Ucitava graf iz izabranog izvora i prosledjuje ga vizuelizatoru."""

    def __init__(
        self,
        data_sources: Iterable[DataSourcePlugin],
        visualizers: Iterable[VisualizerPlugin],
    ) -> None:
        """
        :param data_sources: dostupni izvori podataka
        :type data_sources: Iterable[DataSourcePlugin]
        :param visualizers: dostupni vizuelizatori
        :type visualizers: Iterable[VisualizerPlugin]
        :raises GraphServiceError: ako dva plugin-a iste uloge imaju isti identifikator
        """
        self._data_sources = self._index_plugins(data_sources)
        self._visualizers = self._index_plugins(visualizers)
        self._graph: Graph | None = None

    def load_graph(self, source_id: str, **params: object) -> Graph:
        """
        Ucitava i cuva graf. Ako ucitavanje ne uspe, prethodni graf se zadrzava.

        :param source_id: identifikator izvora podataka
        :type source_id: str
        :param params: ulazni parametri koji se prosledjuju izvoru
        :type params: object
        :return: ucitani graf
        :rtype: Graph
        :raises GraphServiceError: ako izvor ne postoji ili odbije parametre
        """
        source = self._data_sources.get(source_id)
        if source is None:
            raise GraphServiceError(f"Izvor podataka '{source_id}' nije pronadjen.")

        try:
            graph = source.load(**params)
        except (TypeError, ValueError) as error:
            raise GraphServiceError(f"Izvor podataka '{source_id}' nije ucitao graf: {error}") from error

        self._graph = graph
        return graph

    def visualize_graph(self, visualizer_id: str) -> str:
        """
        :param visualizer_id: identifikator vizuelizatora
        :type visualizer_id: str
        :return: HTML prikaz poslednjeg uspesno ucitanog grafa
        :rtype: str
        :raises GraphServiceError: ako vizuelizator ne postoji ili graf nije ucitan
        """
        visualizer = self._visualizers.get(visualizer_id)
        if visualizer is None:
            raise GraphServiceError(f"Vizuelizator '{visualizer_id}' nije pronadjen.")

        if self._graph is None:
            raise GraphServiceError("Graf nije ucitan. Prvo izaberite izvor podataka.")

        return visualizer.visualize(self._graph)

    @staticmethod
    def _index_plugins(plugins: Iterable[_PluginType]) -> dict[str, _PluginType]:
        indexed: dict[str, _PluginType] = {}
        for plugin in plugins:
            identifier = plugin.identifier()
            if identifier in indexed:
                raise GraphServiceError(f"Vise plugin-ova iste uloge ima identifikator '{identifier}'.")
            indexed[identifier] = plugin
        return indexed
