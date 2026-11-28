"""Apstraktni interfejsi za izvore podataka i vizuelizatore."""

from abc import ABC, abstractmethod
from typing import Mapping

from ..model import Graph


class Plugin(ABC):
    """Zajednicki interfejs za sve plugin-ove."""

    @abstractmethod
    def name(self) -> str:
        """
        :return: naziv plugin-a za prikaz korisniku
        :rtype: str
        """

    @abstractmethod
    def identifier(self) -> str:
        """
        :return: jedinstveni kljuc po kojem platforma bira plugin
        :rtype: str
        """


class DataSourcePlugin(Plugin):
    """Interfejs za ucitavanje grafa iz izvora podataka."""

    @abstractmethod
    def parameters(self) -> Mapping[str, str]:
        """
        :return: nazivi ulaznih parametara i njihovi opisi za korisnika
        :rtype: Mapping[str, str]
        """

    @abstractmethod
    def load(self, **params: object) -> Graph:
        """
        Ucitava podatke iz izvora i pretvara ih u graf.

        :param params: vrednosti ulaznih parametara prosledjene po nazivu
        :type params: object
        :return: graf ucitan iz izvora podataka
        :rtype: Graph
        """


class VisualizerPlugin(Plugin):
    """Interfejs za prikaz grafa kao HTML-a."""

    @abstractmethod
    def visualize(self, graph: Graph) -> str:
        """
        :param graph: graf za prikaz
        :type graph: Graph
        :return: HTML prikaz grafa
        :rtype: str
        """
