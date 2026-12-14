# tests/test_frontend.py
# Testes das funções do frontend que não dependem da tela: ler o que o
# usuário digitou, achar conflitos, reconstruir o passo a passo e formatar
# o tempo.
#
# Rodar (na pasta raiz do projeto):
#     python -m unittest discover -s tests -v

import os
import sys
import unittest

# Deixa o Python achar a pasta "backend" e os arquivos da pasta "frontend"
PASTA_RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(PASTA_RAIZ)
sys.path.append(os.path.join(PASTA_RAIZ, "frontend"))

from aba_jogar import encontrar_conflitos, ler_celula  # noqa: E402
from aba_passos import tabuleiro_no_passo  # noqa: E402
from aba_tabuleiro import formatar_tempo  # noqa: E402
from backend.servico import gerar_novo_jogo, resolver_sudoku  # noqa: E402


def tabuleiro_resolvido():
    """Gera e resolve um jogo, devolvendo (jogo, resultado)."""
    jogo = gerar_novo_jogo(30)
    resultado = resolver_sudoku(jogo["tabuleiro_inicial"],
                                registrar_passos=True)
    return jogo, resultado


class TestLerCelula(unittest.TestCase):
    def test_vazio_vira_zero(self):
        self.assertEqual(ler_celula(""), (0, False))
        self.assertEqual(ler_celula("   "), (0, False))

    def test_numeros_validos(self):
        for numero in range(1, 10):
            self.assertEqual(ler_celula(str(numero)), (numero, False))
        self.assertEqual(ler_celula(" 7 "), (7, False))

    def test_invalidos(self):
        for texto in ["0", "a", "12", "-1", "x9"]:
            self.assertEqual(ler_celula(texto), (0, True), texto)


class TestEncontrarConflitos(unittest.TestCase):
    def test_solucao_completa_nao_tem_conflito(self):
        _, resultado = tabuleiro_resolvido()
        self.assertEqual(encontrar_conflitos(resultado["tabuleiro_solucao"]),
                         set())

    def test_tabuleiro_vazio_nao_tem_conflito(self):
        vazio = [[0] * 9 for _ in range(9)]
        self.assertEqual(encontrar_conflitos(vazio), set())

    def test_repetido_na_linha(self):
        tabuleiro = [[0] * 9 for _ in range(9)]
        tabuleiro[0][0] = 5
        tabuleiro[0][8] = 5
        self.assertEqual(encontrar_conflitos(tabuleiro), {(0, 0), (0, 8)})

    def test_repetido_na_coluna(self):
        tabuleiro = [[0] * 9 for _ in range(9)]
        tabuleiro[1][4] = 3
        tabuleiro[7][4] = 3
        self.assertEqual(encontrar_conflitos(tabuleiro), {(1, 4), (7, 4)})

    def test_repetido_no_bloco(self):
        tabuleiro = [[0] * 9 for _ in range(9)]
        tabuleiro[3][3] = 9
        tabuleiro[5][5] = 9
        self.assertEqual(encontrar_conflitos(tabuleiro), {(3, 3), (5, 5)})

    def test_mesmo_numero_longe_nao_e_conflito(self):
        tabuleiro = [[0] * 9 for _ in range(9)]
        tabuleiro[0][0] = 4
        tabuleiro[4][4] = 4  # outra linha, outra coluna, outro bloco
        self.assertEqual(encontrar_conflitos(tabuleiro), set())


class TestTabuleiroNoPasso(unittest.TestCase):
    def test_passo_zero_e_o_tabuleiro_inicial(self):
        jogo, resultado = tabuleiro_resolvido()
        self.assertEqual(
            tabuleiro_no_passo(jogo["tabuleiro_inicial"],
                               resultado["passos"], 0),
            jogo["tabuleiro_inicial"],
        )

    def test_ultimo_passo_e_a_solucao(self):
        jogo, resultado = tabuleiro_resolvido()
        passos = resultado["passos"]
        self.assertEqual(
            tabuleiro_no_passo(jogo["tabuleiro_inicial"], passos,
                               len(passos)),
            resultado["tabuleiro_solucao"],
        )

    def test_desfazer_esvazia_a_celula(self):
        inicial = [[0] * 9 for _ in range(9)]
        passos = [
            {"vertice": 10, "cor": 4, "acao": "colorir"},
            {"vertice": 10, "cor": 0, "acao": "desfazer"},
        ]
        self.assertEqual(tabuleiro_no_passo(inicial, passos, 1)[1][1], 4)
        self.assertEqual(tabuleiro_no_passo(inicial, passos, 2)[1][1], 0)

    def test_nao_altera_o_tabuleiro_original(self):
        inicial = [[0] * 9 for _ in range(9)]
        passos = [{"vertice": 0, "cor": 1, "acao": "colorir"}]
        tabuleiro_no_passo(inicial, passos, 1)
        self.assertEqual(inicial[0][0], 0)


class TestFormatarTempo(unittest.TestCase):
    def test_tempo_muito_pequeno_nao_vira_zero(self):
        self.assertEqual(formatar_tempo(0.0018), "0.0018 ms")

    def test_tempo_normal(self):
        self.assertEqual(formatar_tempo(2.5261), "2.526 ms")


if __name__ == "__main__":
    unittest.main()
