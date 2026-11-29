"""Testni plugin-ovi i pytest fixture-i za komunikaciju sa platformom."""

from typing import Mapping

import pytest

from sok.api import DataSourcePlugin, Edge, Graph, Node, VisualizerPlugin


class StubDataSource(DataSourcePlugin):
    """Vraca mali fiksni graf za svaki ispravan testni zahtev."""

    def name(self) -> str:
        """Vraca naziv testnog izvora."""
        return "Testni izvor"

    def identifier(self) -> str:
        """Vraca identifikator testnog izvora."""
        return "stub-source"

    def parameters(self) -> Mapping[str, str]:
        """Opisuje obavezni parametar za probno ucitavanje."""
        return {"path": "Probna putanja do fajla"}

    def load(self, **params: object) -> Graph:
        """Vraca nov graf sa tri cvora i dve usmerene grane.

        :param params: parametar path sa nepraznom tekstualnom vrednoscu
        :type params: object
        :return: fiksni testni graf
        :rtype: Graph
        :raises ValueError: ako path nedostaje, nije tekst ili je prazan
        """
        path = params.get("path")
        if not isinstance(path, str) or not path.strip():
            raise ValueError("Parametar 'path' mora biti neprazan tekst.")

        graph = Graph(directed=True)
        first, second, third = Node("1"), Node("2"), Node("3")
        for node in (first, second, third):
            graph.add_node(node)
        graph.add_edge(Edge("12", first, second))
        graph.add_edge(Edge("23", second, third))
        return graph


class StubVisualizer(VisualizerPlugin):
    """Vraca predvidiv HTML sa brojem cvorova i grana."""

    def name(self) -> str:
        """Vraca naziv testnog vizuelizatora."""
        return "Testni vizuelizator"

    def identifier(self) -> str:
        """Vraca identifikator testnog vizuelizatora."""
        return "stub-visualizer"

    def visualize(self, graph: Graph) -> str:
        """
        :param graph: graf za probni prikaz
        :type graph: Graph
        :return: HTML sa brojem cvorova i grana
        :rtype: str
        """
        return f"<p>Cvorovi: {len(graph.nodes)}, grane: {len(graph.edges)}</p>"


@pytest.fixture
def stub_data_source() -> StubDataSource:
    """Vraca testni izvor podataka."""
    return StubDataSource()


@pytest.fixture
def stub_visualizer() -> StubVisualizer:
    """Vraca testni vizuelizator."""
    return StubVisualizer()
