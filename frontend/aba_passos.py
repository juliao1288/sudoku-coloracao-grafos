# frontend/aba_passos.py
# Aba "Passo a passo": mostra o tabuleiro em cada passo do algoritmo.

import matplotlib.pyplot as plt
import streamlit as st

from desenhos import desenhar_tabuleiro


def tabuleiro_no_passo(tabuleiro_inicial, passos, numero_do_passo):
    """Reconstrói o tabuleiro como ele estava depois de N passos do algoritmo.

    Cada passo é {"vertice": v, "cor": c, "acao": "colorir" ou "desfazer"}.
    Ao "desfazer", a cor vem como 0, então a célula volta a ficar vazia.
    """
    tabuleiro = [linha[:] for linha in tabuleiro_inicial]  # cópia
    for passo in passos[:numero_do_passo]:
        linha, coluna = divmod(passo["vertice"], 9)
        tabuleiro[linha][coluna] = passo["cor"]
    return tabuleiro


# @st.fragment: mexer no slider roda só esta aba de novo
@st.fragment
def mostrar(jogo, resultado, resolvido, total_de_passos):
    if not resolvido:
        st.info("Resolva o tabuleiro para ver o algoritmo trabalhando.")
    else:
        passos = resultado["passos"]
        if total_de_passos > len(passos):
            # O app.py descartou os passos porque eram muitos
            # Ex.: 459854 -> "459.854" (ponto separando os milhares)
            total_texto = f"{total_de_passos:,}".replace(",", ".")
            st.warning(f"O algoritmo fez {total_texto} passos para este "
                       "tabuleiro, longo demais para mostrar um por um. "
                       "Gere outro tabuleiro para ver o passo a passo.")
        elif len(passos) == 0:
            st.write("Não houve passos: o tabuleiro já estava completo.")
        else:
            st.write("Arraste para ver o tabuleiro em cada passo. "
                     "**Colorir** = o algoritmo testou uma cor; "
                     "**desfazer** = deu errado e ele voltou (backtrack).")
            n = st.slider("Passo", 0, len(passos), len(passos))

            if n > 0:
                passo = passos[n - 1]
                linha, coluna = divmod(passo["vertice"], 9)
                if passo["acao"] == "colorir":
                    st.write(f"Passo {n}: **colorir** a célula "
                             f"({linha + 1}, {coluna + 1}) com {passo['cor']}")
                else:
                    st.write(f"Passo {n}: **desfazer** a célula "
                             f"({linha + 1}, {coluna + 1})")

            tabuleiro_parcial = tabuleiro_no_passo(
                jogo["tabuleiro_inicial"], passos, n
            )
            fig = desenhar_tabuleiro(tabuleiro_parcial, jogo["mascara_pistas"])
            st.pyplot(fig)
            plt.close(fig)
