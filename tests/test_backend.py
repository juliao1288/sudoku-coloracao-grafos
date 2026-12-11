import unittest
from backend.grafo import construir_grafo_sudoku, obter_arestas
from backend.servico import (
    gerar_novo_jogo,
    obter_dados_grafo_para_visualizacao,
    resolver_sudoku,
)


class TestSudokuBackend(unittest.TestCase):
    """
    Suite de testes automatizados para validar a modelagem do grafo,
    a geração de tabuleiros e o algoritmo de coloração do backend.
    """

    def test_estrutura_do_grafo(self) -> None:
        """
        Verifica se o grafo possui exatamente 81 vértices, grau 20 para
        cada vértice e 810 arestas únicas.
        """
        grafo = construir_grafo_sudoku()
        self.assertEqual(len(grafo), 81)

        for vizinhos in grafo.values():
            self.assertEqual(len(vizinhos), 20)

        self.assertEqual(len(obter_arestas(grafo)), 810)

    def test_geracao_limites_de_pistas(self) -> None:
        """
        Garante que o gerador cria tabuleiros com a quantidade exata de
        pistas solicitada nos limites (17, 30 e 81) e máscara coerente.
        """
        for qtd in (17, 30, 81):
            jogo = gerar_novo_jogo(qtd)
            pistas_contadas = sum(
                1
                for linha in jogo["tabuleiro_inicial"]
                for valor in linha
                if valor != 0
            )
            mascara_verdadeira = sum(
                1
                for linha in jogo["mascara_pistas"]
                for eh_pista in linha
                if eh_pista
            )
            self.assertEqual(pistas_contadas, qtd)
            self.assertEqual(mascara_verdadeira, qtd)

    def test_erro_fora_do_intervalo_de_pistas(self) -> None:
        """
        Verifica se o backend lança ValueError quando a quantidade de
        pistas está fora do intervalo permitido [17, 81].
        """
        with self.assertRaises(ValueError):
            gerar_novo_jogo(16)

        with self.assertRaises(ValueError):
            gerar_novo_jogo(82)

    def test_gerar_e_resolver_sudoku_dificil(self) -> None:
        """
        Testa o fluxo completo gerando um tabuleiro com o mínimo de 17 pistas
        e resolvendo-o com registro de passos ativado.
        """
        jogo = gerar_novo_jogo(17)
        resultado = resolver_sudoku(
            jogo["tabuleiro_inicial"],
            registrar_passos=True,
        )

        self.assertTrue(resultado["resolvido"])
        self.assertTrue(resultado["valido"])
        self.assertIsNone(resultado["erro"])
        self.assertIsNotNone(resultado["tabuleiro_solucao"])
        self.assertGreaterEqual(resultado["tempo_segundos"], 0.0)
        self.assertGreater(resultado["tentativas"], 0)
        self.assertGreater(len(resultado["passos"]), 0)

    def test_tabuleiro_invalido_com_conflito(self) -> None:
        """
        Verifica se o backend rejeita corretamente um tabuleiro inicial que
        já contém pistas adjacentes com a mesma cor.
        """
        tabuleiro_invalido = [[0 for _ in range(9)] for _ in range(9)]
        tabuleiro_invalido[0][0] = 5
        tabuleiro_invalido[0][1] = 5

        resultado = resolver_sudoku(tabuleiro_invalido)

        self.assertFalse(resultado["resolvido"])
        self.assertFalse(resultado["valido"])
        self.assertIsNotNone(resultado["erro"])
        self.assertIsNone(resultado["tabuleiro_solucao"])

    def test_dados_visualizacao_grafo(self) -> None:
        """
        Confirma que os dados exportados para visualização contêm todos os
        81 vértices e as 810 arestas únicas do grafo do Sudoku.
        """
        jogo = gerar_novo_jogo(25)
        dados = obter_dados_grafo_para_visualizacao(jogo["tabuleiro_inicial"])

        self.assertEqual(dados["total_vertices"], 81)
        self.assertEqual(dados["total_arestas"], 810)
        self.assertEqual(len(dados["vertices"]), 81)
        self.assertEqual(len(dados["arestas"]), 810)


if __name__ == "__main__":
    unittest.main()