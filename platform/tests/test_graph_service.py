"""Testovi komunikacije platforme sa testnim plugin-ovima."""

from unittest.mock import patch

import pytest

from sok.api import DataSourcePlugin, Node, VisualizerPlugin
from sok.core.graph_service import GraphService, GraphServiceError


@pytest.fixture
def graph_service(stub_data_source: DataSourcePlugin, stub_visualizer: VisualizerPlugin) -> GraphService:
    """Vraca servis sa testnim izvorom i vizuelizatorom."""
    return GraphService([stub_data_source], [stub_visualizer])


def test_loads_graph_and_passes_it_to_visualizer(
    graph_service: GraphService,
    stub_data_source: DataSourcePlugin,
    stub_visualizer: VisualizerPlugin,
) -> None:
    with patch.object(stub_data_source, "load", wraps=stub_data_source.load) as load:
        graph = graph_service.load_graph("stub-source", path="primer.txt")
        load.assert_called_once_with(path="primer.txt")

    assert [node.id for node in graph.nodes] == ["1", "2", "3"]
    assert [(edge.source.id, edge.target.id) for edge in graph.edges] == [("1", "2"), ("2", "3")]

    with patch.object(stub_visualizer, "visualize", wraps=stub_visualizer.visualize) as visualize:
        assert graph_service.visualize_graph("stub-visualizer") == "<p>Cvorovi: 3, grane: 2</p>"
        visualize.assert_called_once()
        assert visualize.call_args.args[0] is graph


def test_rejects_unknown_source(graph_service: GraphService) -> None:
    with pytest.raises(GraphServiceError, match="Izvor podataka 'missing-source' nije pronadjen"):
        graph_service.load_graph("missing-source", path="primer.txt")


def test_rejects_unknown_visualizer(graph_service: GraphService) -> None:
    graph_service.load_graph("stub-source", path="primer.txt")

    with pytest.raises(GraphServiceError, match="Vizuelizator 'missing-visualizer' nije pronadjen"):
        graph_service.visualize_graph("missing-visualizer")


def test_rejects_visualization_before_loading_graph(graph_service: GraphService) -> None:
    with pytest.raises(GraphServiceError, match="Graf nije ucitan"):
        graph_service.visualize_graph("stub-visualizer")


@pytest.mark.parametrize("params", [{}, {"path": 123}, {"path": "   "}], ids=["missing", "wrong-type", "empty"])
def test_rejects_invalid_source_params(graph_service: GraphService, params: dict[str, object]) -> None:
    with pytest.raises(GraphServiceError, match="Parametar 'path' mora biti neprazan tekst") as error:
        graph_service.load_graph("stub-source", **params)

    assert isinstance(error.value.__cause__, ValueError)


def test_keeps_previous_graph_when_source_fails(graph_service: GraphService) -> None:
    graph = graph_service.load_graph("stub-source", path="primer.txt")
    graph.add_node(Node("4"))

    with pytest.raises(GraphServiceError, match="Parametar 'path' mora biti neprazan tekst"):
        graph_service.load_graph("stub-source", path="")

    assert graph_service.visualize_graph("stub-visualizer") == "<p>Cvorovi: 4, grane: 2</p>"
