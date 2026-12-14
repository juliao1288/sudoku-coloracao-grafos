# frontend/aba_jogar.py
# Aba "Jogar": o usuário resolve o Sudoku à mão, numa grade 9x9 igual à de
# um Sudoku de verdade, e confere se está certo.

import streamlit as st

from backend.servico import GRAFO_SUDOKU

# ---------------------------------------------------------------------------
# Estilo (CSS) da grade
# ---------------------------------------------------------------------------
# O Streamlit não tem uma grade de Sudoku pronta. Montamos a grade com 9
# linhas de colunas (st.columns), cada uma com 9 caixinhas de texto, e usamos
# este CSS só para deixá-la com cara de Sudoku. Ele vale apenas dentro do
# container com key="grade_sudoku" (o Streamlit dá a ele a classe
# ".st-key-grade_sudoku"), então não muda o resto do app.
ESTILO_GRADE = """
<style>
/* Linhas da grade: coladas umas nas outras */
.st-key-grade_sudoku,
.st-key-grade_sudoku [data-testid="stVerticalBlock"] {
    gap: 4px !important;
}

/* No celular o Streamlit empilha as colunas. Aqui mandamos ele manter
   sempre as 9 colunas lado a lado, todas do mesmo tamanho. */
.st-key-grade_sudoku [data-testid="stHorizontalBlock"] {
    flex-wrap: nowrap !important;
    gap: 4px !important;
}
.st-key-grade_sudoku [data-testid="stColumn"],
.st-key-grade_sudoku [data-testid="column"] {
    min-width: 0 !important;
}

/* Todas as caixinhas brancas, com borda cinza. Cada caixinha do Streamlit
   é feita de várias camadas (divs) uma dentro da outra, então pintamos
   todas as camadas de dentro do widget de texto ([data-testid="stTextInput"]).
   As bordas das camadas de dentro ficam invisíveis, e só a de fora
   (stTextInputRootElement) ganha a borda cinza. */
.st-key-grade_sudoku [data-testid="stTextInput"] div,
.st-key-grade_sudoku [data-testid="stTextInput"] input {
    background-color: #ffffff !important;
    border-color: transparent !important;
}
.st-key-grade_sudoku [data-testid="stTextInput"] div[data-testid="stTextInputRootElement"] {
    border: 1px solid #999999 !important;
    border-radius: 6px;
}

/* Números que o usuário digita: centralizados, grandes, em azul */
.st-key-grade_sudoku input {
    text-align: center;
    font-size: 1.3rem;
    font-weight: 600;
    color: #1f4fd1 !important;
    -webkit-text-fill-color: #1f4fd1 !important;
    caret-color: #1f4fd1;
    padding: 0 !important;
}

/* Pistas (caixinhas travadas): número preto em negrito */
.st-key-grade_sudoku input:disabled {
    color: #000000 !important;
    -webkit-text-fill-color: #000000 !important;
    font-weight: 700;
    opacity: 1 !important;
    cursor: default;
}

/* Esconde o aviso "Press Enter to apply", que não cabe na caixinha */
.st-key-grade_sudoku [data-testid="InputInstructions"] {
    display: none;
}
</style>
"""

# Larguras das 11 colunas de cada linha: 9 células + 2 espaços finos
# (0.25) separando os blocos 3x3.
LARGURAS = [1, 1, 1, 0.25, 1, 1, 1, 0.25, 1, 1, 1]
# Em qual dessas 11 colunas fica cada uma das 9 células (pula os espaços)
POSICAO_DA_CELULA = [0, 1, 2, 4, 5, 6, 8, 9, 10]


# ---------------------------------------------------------------------------
# Funções de apoio
# ---------------------------------------------------------------------------

def ler_celula(texto):
    """Converte o que o usuário digitou num número de 0 a 9.

    Vazio vira 0. Devolve também True se o texto for inválido (letra, 0...).
    """
    texto = texto.strip()
    if texto == "":
        return 0, False
    if texto in ["1", "2", "3", "4", "5", "6", "7", "8", "9"]:
        return int(texto), False
    return 0, True


def encontrar_conflitos(tabuleiro):
    """Procura números repetidos usando o próprio grafo do Sudoku.

    Para cada célula preenchida, olha os seus 20 vizinhos no grafo
    (GRAFO_SUDOKU, do backend). Se algum vizinho tiver o mesmo número,
    as duas células estão em conflito. Devolve um conjunto de (linha, coluna).
    """
    conflitos = set()
    for vertice in range(81):
        linha, coluna = divmod(vertice, 9)
        valor = tabuleiro[linha][coluna]
        if valor == 0:
            continue
        for vizinho in GRAFO_SUDOKU[vertice]:
            l_viz, c_viz = divmod(vizinho, 9)
            if tabuleiro[l_viz][c_viz] == valor:
                conflitos.add((linha, coluna))
                conflitos.add((l_viz, c_viz))
    return conflitos


def chave_da_celula(numero_jogo, linha, coluna):
    """Nome único de cada caixinha. Muda a cada jogo novo, para a grade
    começar limpa."""
    return f"celula_{numero_jogo}_{linha}_{coluna}"


# ---------------------------------------------------------------------------
# A aba
# ---------------------------------------------------------------------------

def desenhar_grade(inicial, mascara, numero_jogo):
    """Desenha a grade 9x9 de caixinhas e devolve o tabuleiro que o usuário
    montou, mais True se alguma caixinha tiver algo inválido (letra, 0...).
    """
    meu_tabuleiro = [[0] * 9 for _ in range(9)]
    tem_invalido = False

    with st.container(key="grade_sudoku"):
        for linha in range(9):
            # Espaço extra entre os blocos 3x3 (antes das linhas 4 e 7)
            if linha in (3, 6):
                st.markdown('<div style="height:6px"></div>',
                            unsafe_allow_html=True)

            colunas = st.columns(LARGURAS)

            for coluna in range(9):
                caixa = colunas[POSICAO_DA_CELULA[coluna]]
                chave = chave_da_celula(numero_jogo, linha, coluna)

                if mascara[linha][coluna]:
                    # Pista: caixinha travada com o número
                    valor = inicial[linha][coluna]
                    caixa.text_input("Pista", value=str(valor), disabled=True,
                                     key=chave, label_visibility="collapsed")
                    meu_tabuleiro[linha][coluna] = valor
                else:
                    # Célula vazia: o usuário digita (no máximo 1 caractere)
                    texto = caixa.text_input("Célula", max_chars=1, key=chave,
                                             label_visibility="collapsed")
                    valor, invalido = ler_celula(texto)
                    meu_tabuleiro[linha][coluna] = valor
                    if invalido:
                        tem_invalido = True

    return meu_tabuleiro, tem_invalido


# @st.fragment: quando o usuário clica em Conferir, o Streamlit roda só esta
# aba de novo, sem redesenhar as outras (como o grafo, que é mais lento).
@st.fragment
def mostrar(jogo, numero_jogo):
    st.write("Resolva você mesmo: digite um número de 1 a 9 em cada célula "
             "vazia e clique em **Conferir**. As pistas (em preto) não podem "
             "ser alteradas.")

    st.markdown(ESTILO_GRADE, unsafe_allow_html=True)

    # A grade fica dentro de um formulário (st.form): digitar nas caixinhas
    # não recarrega a página; tudo é enviado de uma vez ao clicar em Conferir.
    with st.form(f"form_jogar_{numero_jogo}", border=False):
        meu_tabuleiro, tem_invalido = desenhar_grade(
            jogo["tabuleiro_inicial"], jogo["mascara_pistas"], numero_jogo
        )
        conferiu = st.form_submit_button("🔍 Conferir")

    if not conferiu:
        return  # só confere quando o botão for clicado

    if tem_invalido:
        st.warning("Algumas células têm algo que não é um número de 1 a 9. "
                   "Elas foram contadas como vazias.")

    conflitos = encontrar_conflitos(meu_tabuleiro)
    vazias = sum(linha.count(0) for linha in meu_tabuleiro)

    if conflitos:
        # Pinta de vermelho as caixinhas em conflito, usando a classe que o
        # Streamlit dá a cada uma (".st-key-" + a chave da caixinha)
        regras = []
        for linha, coluna in conflitos:
            chave = chave_da_celula(numero_jogo, linha, coluna)
            # (o "grade_sudoku" repetido deixa esta regra mais forte que a do
            # branco das caixinhas, para o vermelho aparecer por cima)
            caixa = f".st-key-grade_sudoku.st-key-grade_sudoku .st-key-{chave}"
            regras.append(f"{caixa} div, {caixa} input "
                          "{ background-color: #ff9999 !important; }")
        st.markdown("<style>" + "\n".join(regras) + "</style>",
                    unsafe_allow_html=True)

        st.error(f"{len(conflitos)} células com número repetido na mesma "
                 "linha, coluna ou bloco (em vermelho).")
    elif vazias > 0:
        st.info(f"Nenhum erro até agora! Faltam {vazias} células.")
    else:
        st.balloons()
        st.success("🎉 Resolvido por você! Todas as células estão "
                   "preenchidas e nenhum vizinho repete número.")
