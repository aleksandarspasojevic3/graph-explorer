"""Testovi komunikacije platforme sa testnim plugin-ovima."""

from unittest.mock import patch

import pytest

from sok.api import DataSourcePlugin, Node, VisualizerPlugin
from sok.core.workspace import Workspace, WorkspaceError


@pytest.fixture
def workspace(stub_data_source: DataSourcePlugin, stub_visualizer: VisualizerPlugin) -> Workspace:
    """Vraca servis sa testnim izvorom i vizuelizatorom."""
    return Workspace([stub_data_source], [stub_visualizer])


def test_loads_graph_and_passes_it_to_visualizer(
    workspace: Workspace,
    stub_data_source: DataSourcePlugin,
    stub_visualizer: VisualizerPlugin,
) -> None:
    with patch.object(stub_data_source, "load", wraps=stub_data_source.load) as load:
        graph = workspace.load_graph("stub-source", path="primer.txt")
        load.assert_called_once_with(path="primer.txt")

    assert [node.id for node in graph.nodes] == ["1", "2", "3"]
    assert [(edge.source.id, edge.target.id) for edge in graph.edges] == [("1", "2"), ("2", "3")]

    with patch.object(stub_visualizer, "visualize", wraps=stub_visualizer.visualize) as visualize:
        assert workspace.visualize_graph("stub-visualizer") == "<p>Cvorovi: 3, grane: 2</p>"
        visualize.assert_called_once()
        assert visualize.call_args.args[0] is graph


def test_rejects_unknown_source(workspace: Workspace) -> None:
    with pytest.raises(WorkspaceError, match="Izvor podataka 'missing-source' nije pronadjen"):
        workspace.load_graph("missing-source", path="primer.txt")


def test_rejects_unknown_visualizer(workspace: Workspace) -> None:
    workspace.load_graph("stub-source", path="primer.txt")

    with pytest.raises(WorkspaceError, match="Vizuelizator 'missing-visualizer' nije pronadjen"):
        workspace.visualize_graph("missing-visualizer")


def test_rejects_visualization_before_loading_graph(workspace: Workspace) -> None:
    with pytest.raises(WorkspaceError, match="Graf nije ucitan"):
        workspace.visualize_graph("stub-visualizer")


@pytest.mark.parametrize("params", [{}, {"path": 123}, {"path": "   "}], ids=["missing", "wrong-type", "empty"])
def test_rejects_invalid_source_params(workspace: Workspace, params: dict[str, object]) -> None:
    with pytest.raises(WorkspaceError, match="Parametar 'path' mora biti neprazan tekst") as error:
        workspace.load_graph("stub-source", **params)

    assert isinstance(error.value.__cause__, ValueError)


def test_keeps_previous_graph_when_source_fails(workspace: Workspace) -> None:
    graph = workspace.load_graph("stub-source", path="primer.txt")
    graph.add_node(Node("4"))

    with pytest.raises(WorkspaceError, match="Parametar 'path' mora biti neprazan tekst"):
        workspace.load_graph("stub-source", path="")

    assert workspace.visualize_graph("stub-visualizer") == "<p>Cvorovi: 4, grane: 2</p>"
