import random
from backend.grafo import cores_para_matriz

def obter_cores_disponiveis(
        vertice: int,
        cores: dict[int, int],
        grafo: dict[int, set[int]],
) -> list[int]:
    """
    Retorna as cores válidas (1 a 9) que podem ser atribuídas a um vértice
    sem gerar conflito com seus vértices adjacentes.

    Args:
        vertice (int): Índice do vértice a ser avaliado (0 a 80).
        cores (dict[int, int]): Dicionário atual de cores dos vértices.
        grafo (dict[int, set[int]]): Lista de adjacência do grafo do Sudoku.

    Returns:
        list[int]: Lista com as cores disponíveis para o vértice.
    """
    cores_vizinhos = {
        cores[vizinho]
        for vizinho in grafo[vertice]
        if cores[vizinho] != 0
    }
    return [cor for cor in range(1,10) if cor not in cores_vizinhos]

def escolher_vertice_mais_restrito(
        cores: dict[int, int],
        grafo: dict[int, set[int]],
) -> tuple[int | None, list[int]]:
    """
    Seleciona o próximo vértice não colorido usando a heurística MRV/DSATUR
    (escolhe o vértice com a menor quantidade de cores válidas restantes).

    Args:
        cores (dict[int, int]): Dicionário atual de cores dos vértices.
        grafo (dict[int, set[int]]): Lista de adjacência do grafo do Sudoku.

    Returns:
        tuple[int | None, list[int]]: Tupla contendo o vértice escolhido (ou None caso todos já estejam coloridos) e a lista de suas cores válidas.
    """
    melhor_vertice: int | None = None
    melhores_opcoes: list[int] = []
    menor_quantidade = 10

    for vertice, cor in cores.items():
        if cor == 0:
            opcoes = obter_cores_disponiveis(vertice, cores, grafo)
            qtd_opcoes = len(opcoes)

            if qtd_opcoes < menor_quantidade:
                menor_quantidade = qtd_opcoes
                melhor_vertice = vertice
                melhores_opcoes = opcoes

                if menor_quantidade == 0:
                    break
    return melhor_vertice, melhores_opcoes

def colorir_grafo_backtracking(
        cores: dict[int, int],
        grafo: dict[int, set[int]],
        aleatorio: bool = False,
        metricas: dict[str, int] | None = None,
        passos: list[dict[str, int | str]] | None = None,
) -> bool:
    """
    Resolve a coloração própria do grafo do Sudoku utilizando Backtracking
    combinado com a heurística MRV/DSATUR.

    Args:
        cores (dict[int, int]): Dicionário de cores dos vértices (modificado
            diretamente durante a execução).
        grafo (dict[int, set[int]]): Lista de adjacência do grafo do Sudoku.
        aleatorio (bool, optional): Se True, embaralha a ordem das cores
            testadas (usado para gerar tabuleiros aleatórios). Padrão é False.
        metricas (dict[str, int] | None, optional): Dicionário opcional com as
            chaves "tentativas" e "backtracks" para contabilizar o esforço do
            algoritmo. Padrão é None.
        passos (list[dict[str, int | str]] | None, optional): Lista opcional
            para registrar cada ação de coloração e recuo, permitindo animar o
            processo no frontend. Padrão é None.

    Returns:
        bool: True se encontrou uma coloração completa válida; False caso
        contrário.
    """

    vertice, opcoes = escolher_vertice_mais_restrito(cores, grafo)

    if vertice is None:
        return True
    if not opcoes:
        return False
    if aleatorio:
        random.shuffle(opcoes)

    for cor in opcoes:
        cores[vertice] = cor

        if metricas is not None:
            metricas["tentativas"] += 1

        if passos is not None:
            passos.append({"vertice": vertice, "cor": cor, "acao": "colorir"})

        if colorir_grafo_backtracking(cores, grafo, aleatorio, metricas, passos):
            return True

        cores[vertice] = 0

        if metricas is not None:
            metricas["backtracks"] += 1

        if passos is not None:
            passos.append({"vertice": vertice, "cor": 0, "acao": "desfazer"})

    return False

def validar_estado_parcial(
        cores: dict[int, int],
        grafo: dict[int, set[int]],
) -> bool:
    """
    Verifica se um tabuleiro parcial (ainda com células vazias/zeros) respeita
    as regras de adjacência do Sudoku entre os vértices já coloridos.

    Args:
        cores (dict[int, int]): Dicionário atual de cores dos vértices (0 a 9).
        grafo (dict[int, set[int]]): Lista de adjacência do grafo do Sudoku.

    Returns:
        bool: True se não houver conflitos nem cores inválidas; False caso contrário.
    """
    for vertice, cor in cores.items():
        if cor == 0:
            continue
        if not (1 <= cor <= 9):
            return False
        for vizinho in grafo[vertice]:
            if cores[vizinho] == cor:
                return False
    return True

def validar_coloracao_completa(
    cores_solucao: dict[int, int],
    cores_iniciais: dict[int, int],
    grafo: dict[int, set[int]],
) -> bool:
    """
    Valida se a solução encontrada é uma coloração própria completa do grafo
    do Sudoku e se todas as pistas iniciais foram preservadas sem alteração.

    Args:
        cores_solucao (dict[int, int]): Dicionário de cores após a resolução.
        cores_iniciais (dict[int, int]): Dicionário de cores original (pistas).
        grafo (dict[int, set[int]]): Lista de adjacência do grafo do Sudoku.

    Returns:
        bool: True se a solução for 100% válida; False caso viole alguma regra.
    """
    if len(cores_solucao) != 81:
        return False

    for vertice, cor in cores_solucao.items():
        if not (1 <= cor <= 9):
            return False

        cor_inicial = cores_iniciais[vertice]
        if cor_inicial != 0 and cor != cor_inicial:
            return False

        for vizinho in grafo[vertice]:
            if cores_solucao[vizinho] == cor:
                return False

    return True

def gerar_tabuleiro_valido(
    qtd_pistas: int,
    grafo: dict[int, set[int]],
) -> list[list[int]]:
    """
    Gera aleatoriamente uma matriz 9x9 válida de Sudoku com a quantidade de
    pistas solicitada, garantindo que o tabuleiro possua pelo menos uma solução.

    Args:
        qtd_pistas (int): Quantidade de pistas iniciais desejadas (entre 17 e 81).
        grafo (dict[int, set[int]]): Lista de adjacência do grafo do Sudoku.

    Raises:
        ValueError: Se qtd_pistas estiver fora do intervalo permitido [17, 81].

    Returns:
        list[list[int]]: Matriz 9x9 contendo exatamente qtd_pistas preenchidas
        (valores de 1 a 9) e o restante preenchido com zeros.
    """
    if not (17 <= qtd_pistas <= 81):
        raise ValueError("A quantidade de pistas deve estar entre 17 e 81.")

    cores_completas: dict[int, int] = {v: 0 for v in range(81)}
    colorir_grafo_backtracking(cores_completas, grafo, aleatorio=True)

    qtd_remover = 81 - qtd_pistas
    vertices_removidos = random.sample(range(81), qtd_remover)

    for vertice in vertices_removidos:
        cores_completas[vertice] = 0

    return cores_para_matriz(cores_completas)