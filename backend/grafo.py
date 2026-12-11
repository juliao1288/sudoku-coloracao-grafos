#backend\grafo.py

def coordenada_para_vertice(linha: int, coluna: int) -> int:
    """
    Converte uma coordenada (linha, coluna) da matriz 9x9 no índice do vértice.

    Args:
        linha (int): Índice da linha no tabuleiro (0 a 8).
        coluna (int): Índice da coluna no tabuleiro (0 a 8).

    Returns:
        int: Índice único do vértice no grafo (0 a 80).
    """
    return linha * 9 + coluna

def vertice_para_coordenada(vertice: int) -> tuple[int, int]:
    """
    Converte o índice de um vértice do grafo de volta para (linha, coluna).

    Args:
        vertice (int): Índice único do vértice no grafo (0 a 80).

    Returns:
        tuple[int, int]: Tupla contendo (linha, coluna) no tabuleiro 9x9.
    """
    return divmod(vertice, 9)

def construir_grafo_sudoku() -> dict[int, set[int]]:
    """
    Constrói o grafo G=(V, E) do Sudoku 9x9 usando lista de adjacência.
    Cada vértice (0 a 80) é conectado a todos os vértices da mesma linha,
    mesma coluna e mesmo bloco 3x3.

    Returns:
        dict[int, set[int]]: Dicionário onde cada chave é um vértice e o valor
        é um conjunto (set) com os índices de seus 20 vértices adjacentes.
    """

    grafo: dict[int, set[int]] = {v: set() for v in range(81)}

    for linha in range(9):
        for coluna in range(9):
            vertice = coordenada_para_vertice(linha, coluna)

            for c in range(9):
                if c != coluna:
                    grafo[vertice].add(coordenada_para_vertice(linha, c))

            for l in range(9):
                if l != linha:
                    grafo[vertice].add(coordenada_para_vertice(l, coluna))

            inicio_linha_bloco = (linha // 3) * 3
            inicio_coluna_bloco = (coluna // 3) * 3

            for l in range(inicio_linha_bloco, inicio_linha_bloco + 3):
                for c in range(inicio_coluna_bloco, inicio_coluna_bloco + 3):
                    vizinho = coordenada_para_vertice(l, c)
                    if vizinho != vertice:
                        grafo[vertice].add(vizinho)

    return grafo

def matriz_para_cores(matriz: list[list[int]]) -> dict[int, int]:
    """
    Converte o tabuleiro em formato de matriz 9x9 para um dicionário de cores
    dos vértices do grafo.

    Args:
        matriz (list[list[int]]): Matriz 9x9 com valores de 0 a 9, onde 0
            indica célula vazia (vértice não colorido).

    Returns:
        dict[int, int]: Dicionário mapeando cada vértice (0 a 80) à sua cor (0 a 9).
    """
    cores: dict[int, int] = {}
    for linha in range(9):
        for coluna in range(9):
            vertice = coordenada_para_vertice(linha, coluna)
            cores[vertice] = matriz[linha][coluna]

    return cores

def cores_para_matriz(cores: dict[int, int]) -> list[list[int]]:
    """
    Converte um dicionário de cores dos vértices de volta para uma matriz 9x9.

    Args:
        cores (dict[int, int]): Dicionário mapeando cada vértice (0 a 80) à sua cor.

    Returns:
        list[list[int]]: Tabuleiro reconstruído como matriz 9x9.
    """
    matriz: list[list[int]] = [[0 for _ in range(9)] for _ in range(9)]
    for vertice, cor in cores.items():
        linha, coluna = vertice_para_coordenada(vertice)
        matriz[linha][coluna] = cor
    return matriz

def obter_arestas(grafo: dict[int, set[int]]) -> list[tuple[int, int]]:
    """
    Extrai a lista de arestas únicas (sem duplicatas) do grafo não-direcionado,
    facilitando a visualização gráfica dos vértices e conexões.

    Args:
        grafo (dict[int, set[int]]): Lista de adjacência do grafo do Sudoku.

    Returns:
        list[tuple[int, int]]: Lista de tuplas (u, v) representando as 810 arestas.
    """
    arestas: list[tuple[int, int]] = []
    for u, vizinhos in grafo.items():
        for v in vizinhos:
            if u < v:
                arestas.append((u, v))
    return arestas