# frontend/app.py
# Tela principal do Sudoku por Coloração de Grafos, feita com Streamlit.
#
# Como rodar (a partir da pasta raiz do projeto):
#     streamlit run frontend/app.py
#
# Este arquivo cuida só da página: título, controles (pistas e botões) e as
# abas. O conteúdo de cada aba fica no seu próprio arquivo (aba_*.py), e os
# desenhos ficam em desenhos.py. Nenhum arquivo do frontend tem lógica de
# Sudoku: tudo isso vem do backend/servico.py.
#
# Arquivos do frontend:
#     app.py            -> esta tela principal
#     desenhos.py       -> desenha o tabuleiro e o grafo
#     aba_tabuleiro.py  -> aba "Tabuleiro"
#     aba_jogar.py      -> aba "Jogar"
#     aba_grafo.py      -> aba "Grafo"
#     aba_passos.py     -> aba "Passo a passo"

import os
import sys

import streamlit as st

# O Streamlit roda este arquivo a partir da pasta "frontend". Para o Python
# achar a pasta "backend", adicionamos a pasta raiz do projeto no caminho.
# Isso precisa vir ANTES de importar as abas, porque elas usam o backend.
PASTA_FRONTEND = os.path.dirname(os.path.abspath(__file__))
PASTA_RAIZ = os.path.dirname(PASTA_FRONTEND)
sys.path.append(PASTA_RAIZ)
sys.path.append(PASTA_FRONTEND)  # para achar desenhos.py e os aba_*.py

import aba_grafo  # noqa: E402
import aba_jogar  # noqa: E402
import aba_passos  # noqa: E402
import aba_tabuleiro  # noqa: E402
from backend.servico import gerar_novo_jogo, resolver_sudoku  # noqa: E402

# Acima disso, o passo a passo não é guardado: seriam centenas de milhares de
# passos ocupando memória, e o slider ficaria impossível de usar.
LIMITE_DE_PASSOS = 20000

st.set_page_config(page_title="Sudoku por Coloração de Grafos", page_icon="🧩")

st.title("🧩 Sudoku por Coloração de Grafos")
st.write(
    "Cada célula é um **vértice**, células da mesma linha, coluna ou bloco "
    "3×3 são ligadas por uma **aresta**, e os números de 1 a 9 são as "
    "**cores**. Resolver o Sudoku é pintar o grafo sem que dois vizinhos "
    "tenham a mesma cor."
)

# O session_state é a "memória" do Streamlit: guarda o jogo atual entre
# um clique e outro (sem ele, tudo se perderia a cada clique).
if "jogo" not in st.session_state:
    st.session_state.jogo = None
if "resultado" not in st.session_state:
    st.session_state.resultado = None
if "numero_jogo" not in st.session_state:
    st.session_state.numero_jogo = 0  # muda a cada jogo novo
if "total_de_passos" not in st.session_state:
    st.session_state.total_de_passos = 0

# --- Controles no topo da página ---
# (no topo, e não na barra lateral, porque no celular a barra lateral começa
# escondida e a pessoa não acharia os botões)
qtd_pistas = st.slider("Quantidade de pistas", min_value=17, max_value=81,
                       value=30)

col_gerar, col_resolver = st.columns(2)
clicou_gerar = col_gerar.button("🎲 Gerar tabuleiro")
clicou_resolver = col_resolver.button("✅ Resolver")

if clicou_gerar:
    try:
        st.session_state.jogo = gerar_novo_jogo(qtd_pistas)
        st.session_state.resultado = None  # tabuleiro novo, ainda sem solução
        st.session_state.numero_jogo += 1  # limpa a aba "Jogar"
    except ValueError as erro:
        st.error(str(erro))

if clicou_resolver:
    if st.session_state.jogo is None:
        st.warning("Gere um tabuleiro primeiro.")
    else:
        resultado = resolver_sudoku(
            st.session_state.jogo["tabuleiro_inicial"], registrar_passos=True
        )
        # Guarda quantos passos foram e, se forem demais, descarta a lista
        st.session_state.total_de_passos = len(resultado["passos"])
        if len(resultado["passos"]) > LIMITE_DE_PASSOS:
            resultado["passos"] = []
        st.session_state.resultado = resultado

st.divider()

jogo = st.session_state.jogo
resultado = st.session_state.resultado

if jogo is None:
    st.info("Escolha a quantidade de pistas e clique em **Gerar tabuleiro**.")
    st.stop()  # para aqui: não há nada para mostrar ainda

# Se já foi resolvido, mostramos a solução; senão, o tabuleiro inicial
resolvido = resultado is not None and resultado["resolvido"]
if resolvido:
    tabuleiro_atual = resultado["tabuleiro_solucao"]
else:
    tabuleiro_atual = jogo["tabuleiro_inicial"]

aba1, aba2, aba3, aba4 = st.tabs(
    ["Tabuleiro", "Jogar", "Grafo", "Passo a passo"]
)

# Cada aba chama a função "mostrar" do seu arquivo
with aba1:
    aba_tabuleiro.mostrar(jogo, resultado, tabuleiro_atual)
with aba2:
    aba_jogar.mostrar(jogo, st.session_state.numero_jogo)
with aba3:
    aba_grafo.mostrar(tabuleiro_atual)
with aba4:
    aba_passos.mostrar(jogo, resultado, resolvido,
                       st.session_state.total_de_passos)
