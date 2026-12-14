# Sudoku por Coloração de Grafos

Gera tabuleiros de Sudoku 9×9 com a quantidade de pistas escolhida (17 a 81) e
resolve-os tratando o tabuleiro como um grafo: cada célula é um vértice, células
da mesma linha, coluna ou bloco 3×3 são ligadas por uma aresta, e os números de
1 a 9 são as cores. Resolver o Sudoku é encontrar uma 9-coloração própria do
grafo, mantendo as pistas iniciais.

**Link do app:** _(colocar aqui o link do Streamlit Cloud)_

## Estrutura

```
sudoku-coloracao-grafos/
├── backend/            # Lógica: grafo, algoritmo de coloração, gerador, validação
│   ├── grafo.py
│   ├── motor_sudoku.py
│   └── servico.py      # Única parte que o frontend usa
├── frontend/           # Interface em Streamlit
│   ├── app.py          # Tela principal: título, botões e abas
│   ├── desenhos.py     # Desenha o tabuleiro e o grafo
│   ├── aba_tabuleiro.py
│   ├── aba_jogar.py
│   ├── aba_grafo.py
│   └── aba_passos.py
├── tests/
│   ├── test_backend.py   # Testes do backend
│   └── test_frontend.py  # Testes das funções do frontend
├── requirements.txt
└── README.md
```

## Como rodar no computador

Todos os comandos são executados na pasta raiz do projeto.

1. Criar e ativar o ambiente virtual (Windows):

   ```
   python -m venv venv
   venv\Scripts\activate
   ```

2. Instalar as bibliotecas:

   ```
   pip install -r requirements.txt
   ```

3. Abrir o app (ele abre sozinho no navegador):

   ```
   streamlit run frontend/app.py
   ```

4. (Opcional) Rodar os testes (backend e frontend):

   ```
   python -m unittest discover -s tests -v
   ```

## O que o app faz

- **Tabuleiro:** escolher de 17 a 81 pistas, gerar um tabuleiro aleatório e
  resolver. As pistas aparecem em preto negrito, e os números encontrados pelo
  algoritmo em azul. Mostra tempo de execução, tentativas e backtracks.
- **Jogar:** o usuário resolve o tabuleiro à mão, numa grade 9×9 de Sudoku. O botão Conferir procura
  números repetidos olhando os vizinhos de cada vértice no grafo e marca os
  conflitos em vermelho.
- **Grafo:** desenho dos 81 vértices e 810 arestas com NetworkX e Matplotlib,
  pintados com as cores da solução. Dá para escolher uma célula e ver os seus
  20 vizinhos.
- **Passo a passo:** mostra o tabuleiro em cada passo do algoritmo, incluindo
  os recuos (backtracks).

## Algoritmo

Backtracking com a heurística MRV/DSATUR: a cada passo, escolhe o vértice vazio
com menos cores possíveis, testa cada cor válida e volta atrás (backtrack)
quando chega a um beco sem saída. Depois, um validador confere que todos os 81
vértices foram coloridos, que nenhum par de vizinhos tem a mesma cor e que as
pistas não foram alteradas.

## Bibliotecas

- [Streamlit](https://streamlit.io): interface web em Python, funciona no PC e no celular.
- [NetworkX](https://networkx.org): estrutura do grafo para o desenho.
- [Matplotlib](https://matplotlib.org): desenho do tabuleiro e do grafo.
