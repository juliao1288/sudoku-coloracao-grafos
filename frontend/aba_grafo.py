# frontend/aba_grafo.py
# Aba "Grafo": desenho dos 81 vértices e 810 arestas.

import io

import matplotlib.pyplot as plt
import streamlit as st

from desenhos import desenhar_grafo


# @st.cache_data guarda o resultado: se pedirem o mesmo grafo (mesmo
# tabuleiro e mesmo vértice) de novo, a imagem já pronta é reaproveitada,
# sem desenhar tudo outra vez. max_entries limita quantas ficam guardadas.
@st.cache_data(max_entries=50)
def imagem_do_grafo(tabuleiro, vertice):
    """Desenha o grafo e devolve a imagem PNG (em bytes) e os totais."""
    fig, total_v, total_a = desenhar_grafo(tabuleiro, vertice)
    arquivo = io.BytesIO()  # um "arquivo" na memória
    fig.savefig(arquivo, format="png", dpi=110, bbox_inches="tight")
    plt.close(fig)
    return arquivo.getvalue(), total_v, total_a


# @st.fragment: trocar a linha/coluna roda só esta aba de novo
@st.fragment
def mostrar(tabuleiro_atual):
    st.write("Escolha uma célula para ver os seus **20 vizinhos** "
             "(mesma linha, coluna e bloco) destacados em vermelho.")

    col_linha, col_coluna = st.columns(2)
    linha_escolhida = col_linha.number_input("Linha", 1, 9, 1)
    coluna_escolhida = col_coluna.number_input("Coluna", 1, 9, 1)
    # O usuário vê linhas/colunas de 1 a 9; o backend usa de 0 a 8
    vertice = (linha_escolhida - 1) * 9 + (coluna_escolhida - 1)

    imagem, total_v, total_a = imagem_do_grafo(tabuleiro_atual, vertice)
    st.image(imagem)
    st.caption(f"{total_v} vértices · {total_a} arestas · vértice "
               f"escolhido: {vertice}. Cinza claro = vértice ainda sem cor.")
