"""
Módulo: graph.py
Estructura de datos: Grafo dirigido ponderado
Representa las rutas de buses como grafos donde:
  - Nodos = Paradas / Zonas
  - Aristas = Trayectos con peso (tiempo en minutos)

Complejidad:
  - add_node: O(1)
  - add_edge: O(1)
  - get_total_time (BFS/suma de aristas): O(V + E)
  - Representación: Lista de adyacencia → O(V + E) espacio
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Edge:
    """Arista del grafo: representa un trayecto entre dos paradas."""
    destination: str
    weight: float  # tiempo en minutos

    def __repr__(self):
        return f"→ {self.destination} ({self.weight} min)"


class RouteGraph:
    """
    Grafo dirigido ponderado implementado con lista de adyacencia.
    
    Estructura interna:
      adjacency_list: dict[str, list[Edge]]
      nodes: set[str]
    
    Complejidad espacial: O(V + E)
    """

    def __init__(self):
        self.adjacency_list: dict[str, list[Edge]] = {}
        self.nodes: set[str] = set()
        self._ordered_nodes: list[str] = []  # mantiene orden de inserción

    def add_node(self, node: str) -> None:
        """O(1) - Agrega un nodo (parada) al grafo."""
        if node not in self.nodes:
            self.nodes.add(node)
            self._ordered_nodes.append(node)
            self.adjacency_list[node] = []

    def add_edge(self, origin: str, destination: str, weight: float) -> None:
        """O(1) - Agrega una arista dirigida con peso (tiempo en minutos)."""
        self.add_node(origin)
        self.add_node(destination)
        self.adjacency_list[origin].append(Edge(destination, weight))

    def get_total_time(self) -> float:
        """
        Suma todos los pesos de las aristas en el camino principal.
        Recorre el grafo en orden de inserción de nodos.
        Complejidad: O(V + E)
        """
        visited = set()
        total = 0.0

        for node in self._ordered_nodes:
            if node not in visited:
                visited.add(node)
                for edge in self.adjacency_list[node]:
                    total += edge.weight

        return total

    def get_stops_count(self) -> int:
        """O(1) - Retorna el número total de paradas (nodos)."""
        return len(self.nodes)

    def get_path_description(self) -> str:
        """
        Genera una representación legible del recorrido.
        Complejidad: O(V + E)
        """
        parts = []
        for node in self._ordered_nodes:
            edges = self.adjacency_list[node]
            if edges:
                for edge in edges:
                    parts.append(f"{node} → {edge.destination} ({edge.weight} min)")
        return " | ".join(parts)

    def __repr__(self):
        return f"RouteGraph(nodes={self._ordered_nodes}, edges={sum(len(e) for e in self.adjacency_list.values())})"
