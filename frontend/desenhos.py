# frontend/desenhos.py
# Funções que desenham o tabuleiro e o grafo com Matplotlib e NetworkX.
# Elas só devolvem a figura; quem mostra na tela é cada aba.

import matplotlib.pyplot as plt
import networkx as nx

from backend.servico import obter_dados_grafo_para_visualizacao

# Uma cor para cada número de 1 a 9. A posição 0 é a "cor" de célula vazia.
CORES = [
    "#e0e0e0",  # 0 = vazio (cinza claro)
    "#e6194b",  # 1 = vermelho
    "#f58231",  # 2 = laranja
    "#ffe119",  # 3 = amarelo
    "#3cb44b",  # 4 = verde
    "#42d4f4",  # 5 = azul claro
    "#4363d8",  # 6 = azul
    "#911eb4",  # 7 = roxo
    "#f032e6",  # 8 = rosa
    "#9a6324",  # 9 = marrom
]


def desenhar_tabuleiro(tabuleiro, mascara):
    """Desenha o tabuleiro 9x9 e devolve a figura do Matplotlib.

    Fundo branco, igual à aba "Jogar".
    Pistas: número preto em negrito.
    Números encontrados pelo algoritmo: número azul.
    """
    fig, ax = plt.subplots(figsize=(5, 5))

    for linha in range(9):
        for coluna in range(9):
            valor = tabuleiro[linha][coluna]
            eh_pista = mascara[linha][coluna]

            # No gráfico, o eixo y cresce para cima, por isso usamos 8 - linha
            x = coluna
            y = 8 - linha

            # Número da célula (0 significa vazio, então não escreve nada)
            if valor != 0:
                if eh_pista:
                    ax.text(x + 0.5, y + 0.5, str(valor), ha="center",
                            va="center", fontsize=16, fontweight="bold",
                            color="black")
                else:
                    ax.text(x + 0.5, y + 0.5, str(valor), ha="center",
                            va="center", fontsize=16, color="#1f4fd1")

    # Linhas da grade: finas entre células, grossas entre os blocos 3x3
    for i in range(10):
        espessura = 3 if i % 3 == 0 else 0.8
        ax.plot([0, 9], [i, i], color="black", linewidth=espessura)
        ax.plot([i, i], [0, 9], color="black", linewidth=espessura)

    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_xlim(0, 9)
    ax.set_ylim(0, 9)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig


def desenhar_grafo(tabuleiro, vertice_destacado):
    """Desenha o grafo do Sudoku (81 vértices e 810 arestas).

    Cada vértice fica na posição da sua célula e é pintado com a cor do seu
    número. As arestas do vértice escolhido aparecem em vermelho.
    """
    dados = obter_dados_grafo_para_visualizacao(tabuleiro)

    # Monta o grafo no NetworkX com os dados que vieram do backend
    grafo = nx.Graph()
    for v in dados["vertices"]:
        grafo.add_node(v["id"])
    grafo.add_edges_from(dados["arestas"])

    # Posição de cada vértice: (coluna, -linha), igual ao tabuleiro
    posicoes = {}
    cores_dos_nos = []
    for v in dados["vertices"]:
        posicoes[v["id"]] = (v["coluna"], -v["linha"])
        cores_dos_nos.append(CORES[v["cor"]])

    # Separa as arestas do vértice escolhido das demais
    arestas_destacadas = list(grafo.edges(vertice_destacado))
    vizinhos = list(grafo.neighbors(vertice_destacado))

    fig, ax = plt.subplots(figsize=(6, 6))

    # 1) Todas as arestas, bem clarinhas (curvas, para dar para ver as linhas
    #    que ficariam umas em cima das outras)
    nx.draw_networkx_edges(grafo, posicoes, ax=ax, edge_color="#bbbbbb",
                           width=0.4, alpha=0.5, arrows=True, arrowstyle="-",
                           connectionstyle="arc3,rad=0.25")

    # 2) Arestas do vértice escolhido, em vermelho
    nx.draw_networkx_edges(grafo, posicoes, ax=ax,
                           edgelist=arestas_destacadas, edge_color="red",
                           width=1.5, arrows=True, arrowstyle="-",
                           connectionstyle="arc3,rad=0.25")

    # 3) Os vértices, pintados com a cor do número
    nx.draw_networkx_nodes(grafo, posicoes, ax=ax, node_color=cores_dos_nos,
                           node_size=180, edgecolors="black", linewidths=0.5)

    # 4) Contorno vermelho no vértice escolhido e nos seus vizinhos
    nx.draw_networkx_nodes(grafo, posicoes, ax=ax,
                           nodelist=[vertice_destacado] + vizinhos,
                           node_color="none", node_size=260,
                           edgecolors="red", linewidths=1.5)

    # 5) O número dentro de cada vértice
    rotulos = {}
    for v in dados["vertices"]:
        rotulos[v["id"]] = str(v["cor"]) if v["cor"] != 0 else ""
    nx.draw_networkx_labels(grafo, posicoes, labels=rotulos, ax=ax,
                            font_size=7)

    ax.set_aspect("equal")
    ax.axis("off")
    return fig, dados["total_vertices"], dados["total_arestas"]
