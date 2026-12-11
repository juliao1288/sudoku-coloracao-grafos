import time
from backend.grafo import (
    construir_grafo_sudoku,
    cores_para_matriz,
    matriz_para_cores,
    obter_arestas,
    vertice_para_coordenada,
)
from backend.motor_sudoku import (
    colorir_grafo_backtracking,
    gerar_tabuleiro_valido,
    validar_coloracao_completa,
    validar_estado_parcial,
)

GRAFO_SUDOKU = construir_grafo_sudoku()

def criar_mascara_pistas(tabuleiro: list[list[int]]) -> list[list[bool]]:
    """
    Cria uma matriz booleana 9x9 indicando quais células são pistas iniciais
    (True) e quais estão vazias (False), permitindo que o frontend exiba
    pistas e números resolvidos de forma visualmente distinta.

    Args:
        tabuleiro (list[list[int]]): Matriz 9x9 do tabuleiro inicial.

    Returns:
        list[list[bool]]: Matriz 9x9 de booleanos (True para pista, False para vazia).
    """
    return [[valor != 0 for valor in linha] for linha in tabuleiro]

def gerar_novo_jogo(qtd_pistas: int) -> dict:
    """
    Gera um novo jogo de Sudoku válido com a quantidade de pistas escolhida
    e retorna os dados prontos para renderização no frontend.

    Args:
        qtd_pistas (int): Quantidade de pistas iniciais desejadas (entre 17 e 81).

    Raises:
        ValueError: Se qtd_pistas estiver fora do intervalo [17, 81].

    Returns:
        dict: Dicionário contendo:
            - "tabuleiro_inicial" (list[list[int]]): Matriz 9x9 gerada.
            - "mascara_pistas" (list[list[bool]]): Matriz 9x9 marcando as pistas.
            - "qtd_pistas" (int): Quantidade de pistas solicitada.
    """
    tabuleiro_inicial = gerar_tabuleiro_valido(qtd_pistas, GRAFO_SUDOKU)
    mascara_pistas = criar_mascara_pistas(tabuleiro_inicial)

    return {
        "tabuleiro_inicial": tabuleiro_inicial,
        "mascara_pistas": mascara_pistas,
        "qtd_pistas": qtd_pistas,
    }

def resolver_sudoku(
    tabuleiro_inicial: list[list[int]],
    registrar_passos: bool = False,
) -> dict:
    """
    Resolve um tabuleiro 9x9 de Sudoku utilizando coloração de grafos,
    medindo o tempo de execução, validando a solução e contabilizando métricas.

    Args:
        tabuleiro_inicial (list[list[int]]): Matriz 9x9 com pistas (1 a 9)
            e células vazias representadas por 0.
        registrar_passos (bool, optional): Se True, grava o histórico de
            colorações e recuos para animação no frontend. Padrão é False.

    Returns:
        dict: Dicionário com o resultado completo da execução contendo status
        ("resolvido", "valido", "erro"), tabuleiros, máscara de pistas, tempo
        de execução (segundos e ms), tentativas, backtracks e lista de passos.
    """
    cores_iniciais = matriz_para_cores(tabuleiro_inicial)
    cores_trabalho = cores_iniciais.copy()
    mascara_pistas = criar_mascara_pistas(tabuleiro_inicial)

    if not validar_estado_parcial(cores_iniciais, GRAFO_SUDOKU):
        return {
            "resolvido": False,
            "valido": False,
            "erro": "O tabuleiro inicial possui conflitos entre pistas adjacentes.",
            "tabuleiro_inicial": [linha[:] for linha in tabuleiro_inicial],
            "tabuleiro_solucao": None,
            "mascara_pistas": mascara_pistas,
            "tempo_segundos": 0.0,
            "tempo_ms": 0.0,
            "tentativas": 0,
            "backtracks": 0,
            "passos": [],
        }

    metricas = {"tentativas": 0, "backtracks": 0}
    passos: list[dict[str, int | str]] | None = [] if registrar_passos else None

    inicio = time.perf_counter()
    sucesso = colorir_grafo_backtracking(
        cores=cores_trabalho,
        grafo=GRAFO_SUDOKU,
        aleatorio=False,
        metricas=metricas,
        passos=passos,
    )
    fim = time.perf_counter()

    tempo_segundos = fim - inicio
    solucao_valida = (
        validar_coloracao_completa(cores_trabalho, cores_iniciais, GRAFO_SUDOKU)
        if sucesso
        else False
    )

    return {
        "resolvido": sucesso,
        "valido": solucao_valida,
        "erro": None if sucesso else "Não foi encontrada solução para o tabuleiro.",
        "tabuleiro_inicial": [linha[:] for linha in tabuleiro_inicial],
        "tabuleiro_solucao": cores_para_matriz(cores_trabalho) if sucesso else None,
        "mascara_pistas": mascara_pistas,
        "tempo_segundos": tempo_segundos,
        "tempo_ms": round(tempo_segundos * 1000, 4),
        "tentativas": metricas["tentativas"],
        "backtracks": metricas["backtracks"],
        "passos": passos if passos is not None else [],
    }

def obter_dados_grafo_para_visualizacao(tabuleiro: list[list[int]]) -> dict:
    """
    Prepara os dados estruturados dos vértices (com coordenadas e cores) e das
    arestas do grafo do Sudoku para renderização gráfica no frontend.

    Args:
        tabuleiro (list[list[int]]): Matriz 9x9 do tabuleiro (inicial ou resolvido).

    Returns:
        dict: Dicionário contendo:
            - "total_vertices" (int): Total de vértices do grafo (81).
            - "total_arestas" (int): Total de arestas únicas do grafo (810).
            - "vertices" (list[dict]): Lista com id, linha, coluna e cor de cada vértice.
            - "arestas" (list[tuple[int, int]]): Lista de pares (u, v) conectados.
    """
    cores = matriz_para_cores(tabuleiro)
    arestas = obter_arestas(GRAFO_SUDOKU)
    vertices: list[dict[str, int]] = []

    for vertice, cor in cores.items():
        linha, coluna = vertice_para_coordenada(vertice)
        vertices.append({
            "id": vertice,
            "linha": linha,
            "coluna": coluna,
            "cor": cor,
        })

    return {
        "total_vertices": len(vertices),
        "total_arestas": len(arestas),
        "vertices": vertices,
        "arestas": arestas,
    }