"""Testovi za uzastopnu primenu pretrage i filtera"""

import pytest

from sok.api import Edge, Graph, Node
from sok.core.exceptions import InvalidQueryError
from sok.core.query_chain import QueryChain


def make_graph() -> Graph:
    """Graf sa cetiri osobe, grane 1->2, 2->3, 3->4"""
    graph = Graph()
    nodes = [
        Node("1", {"name": "Alice", "age": 25, "city": "Novi Sad"}),
        Node("2", {"name": "Tom", "age": 30, "city": "Beograd"}),
        Node("3", {"name": "Ana", "age": 35, "city": "Novi Sad"}),
        Node("4", {"name": "Marko", "age": 45, "city": "Novi Sad"}),
    ]
    for node in nodes:
        graph.add_node(node)
    graph.add_edge(Edge("12", nodes[0], nodes[1]))
    graph.add_edge(Edge("23", nodes[1], nodes[2]))
    graph.add_edge(Edge("34", nodes[2], nodes[3]))
    return graph


def node_ids(graph: Graph) -> set:
    return {node.id for node in graph.nodes}


def test_new_chain_current_is_original():
    graph = make_graph()
    chain = QueryChain(graph)

    assert chain.current is graph
    assert chain.original is graph
    assert chain.queries == []


def test_filter_then_search_then_filter():
    chain = QueryChain(make_graph())

    chain.apply_filter("age > 20")
    chain.apply_search("novi")
    chain.apply_filter("age < 40")

    assert node_ids(chain.current) == {"1", "3"}


def test_each_step_works_on_previous_result():
    chain = QueryChain(make_graph())

    assert node_ids(chain.apply_filter("age >= 30")) == {"2", "3", "4"}
    assert node_ids(chain.apply_search("novi")) == {"3", "4"}


def test_queries_are_remembered_in_order():
    chain = QueryChain(make_graph())

    chain.apply_filter("age > 20")
    chain.apply_search("novi")

    assert chain.queries == [("filter", "age > 20"), ("search", "novi")]


def test_changing_returned_queries_does_not_change_chain():
    chain = QueryChain(make_graph())
    chain.apply_search("novi")

    chain.queries.clear()

    assert chain.queries == [("search", "novi")]


def test_reset_returns_original_graph_and_clears_queries():
    graph = make_graph()
    chain = QueryChain(graph)
    chain.apply_filter("age > 30")
    chain.apply_search("novi")

    chain.reset()

    assert chain.current is graph
    assert chain.queries == []


def test_original_graph_is_not_changed():
    graph = make_graph()
    chain = QueryChain(graph)

    chain.apply_filter("age > 30")
    chain.apply_search("ana")

    assert node_ids(chain.original) == {"1", "2", "3", "4"}
    assert len(chain.original.edges) == 3


def test_chain_can_continue_after_reset():
    chain = QueryChain(make_graph())
    chain.apply_filter("age > 40")
    chain.reset()

    chain.apply_search("tom")

    assert node_ids(chain.current) == {"2"}
    assert chain.queries == [("search", "tom")]


def test_invalid_filter_does_not_change_current_graph_or_queries():
    chain = QueryChain(make_graph())
    chain.apply_filter("age > 20")
    before = chain.current

    with pytest.raises(InvalidQueryError):
        chain.apply_filter("age > abc")

    assert chain.current is before
    assert chain.queries == [("filter", "age > 20")]


def test_chain_with_empty_result_stays_empty_and_reset_works():
    graph = make_graph()
    chain = QueryChain(graph)

    chain.apply_filter("age > 100")
    chain.apply_search("novi")

    assert chain.current.nodes == []

    chain.reset()

    assert chain.current is graph
