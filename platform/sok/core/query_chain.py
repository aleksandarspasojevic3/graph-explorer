"""Uzastopna primena pretrage i filtera"""

from typing import List, Tuple

from sok.api import Graph

from .filter import filter_graph
from .search import search


class QueryChain:
    """
    Primenjuje pretragu i filter jedan za drugim, svaki nad rezultatom prethodnog,
    i pamti pocetni graf da bi se moglo vratiti na njega

    Primer::
        chain = QueryChain(graph)
        chain.apply_filter("age > 20")
        chain.apply_search("novi")
        chain.reset()
    """

    def __init__(self, graph: Graph):
        """
        :param graph: pocetni graf
        :type graph: Graph
        """
        self._original = graph
        self._current = graph
        self._queries: List[Tuple[str, str]] = []

    @property
    def original(self) -> Graph:
        """
        :return: pocetni graf
        :rtype: Graph
        """
        return self._original

    @property
    def current(self) -> Graph:
        """
        :return: graf posle svih primenjenih upita
        :rtype: Graph
        """
        return self._current

    @property
    def queries(self) -> List[Tuple[str, str]]:
        """
        :return: primenjeni upiti redom, kao (vrsta, upit), npr. ("filter", "age > 20")
            (nova lista, izmena liste ne menja lanac)
        :rtype: List[Tuple[str, str]]
        """
        return list(self._queries)

    def apply_filter(self, query: str) -> Graph:
        """
        Primenjuje filter na trenutni graf

        :param query: upit oblika "<atribut> <komparator> <vrednost>"
        :type query: str
        :return: novi trenutni graf
        :rtype: Graph
        :raises InvalidQueryError: ako upit nije ispravan, trenutni graf tada ostaje isti
        """
        self._current = filter_graph(self._current, query)
        self._queries.append(("filter", query))
        return self._current

    def apply_search(self, query: str) -> Graph:
        """
        Primenjuje pretragu na trenutni graf

        :param query: tekst koji se trazi
        :type query: str
        :return: novi trenutni graf
        :rtype: Graph
        """
        self._current = search(self._current, query)
        self._queries.append(("search", query))
        return self._current

    def reset(self) -> None:
        """Vraca se na pocetni graf i brise spisak primenjenih upita"""
        self._current = self._original
        self._queries.clear()
