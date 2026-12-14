# frontend/aba_tabuleiro.py
# Aba "Tabuleiro": mostra o tabuleiro (ou a solução) e as métricas.

import matplotlib.pyplot as plt
import streamlit as st

from desenhos import desenhar_tabuleiro


def formatar_tempo(tempo_ms):
    """Mostra o tempo com casas decimais suficientes para não virar 0.00.

    O formato "g" escolhe sozinho: 0.0018 -> "0.0018", 2.5261 -> "2.526".
    """
    return f"{tempo_ms:.4g} ms"


def mostrar(jogo, resultado, tabuleiro_atual):
    st.caption(f"{jogo['qtd_pistas']} pistas. Pistas em **preto negrito**, "
               "números do algoritmo em **azul**.")
    fig = desenhar_tabuleiro(tabuleiro_atual, jogo["mascara_pistas"])
    st.pyplot(fig)
    plt.close(fig)

    if resultado is None:
        st.info("Clique em **Resolver** para pintar as células vazias.")
    elif not resultado["resolvido"]:
        st.error(resultado["erro"])
    else:
        col1, col2, col3 = st.columns(3)
        col1.metric("Tempo", formatar_tempo(resultado["tempo_ms"]))
        col2.metric("Tentativas", resultado["tentativas"])
        col3.metric("Backtracks", resultado["backtracks"])

        if resultado["valido"]:
            st.success("Solução validada: todos os 81 vértices têm cor, "
                       "nenhum par de vizinhos repete cor e as pistas "
                       "foram mantidas.")
        else:
            st.error("A solução não passou na validação.")
