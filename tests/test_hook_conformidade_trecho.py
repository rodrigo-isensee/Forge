"""HOOK-CONFORMIDADE-CITA-TRECHO (v049 E1.546): toda recusa do hook de conformidade cita o trecho que a causou.

A cauda ` (em `…`)` vem depois do corte dos 200 caracteres de `_comum.mensagem`: nunca corta o motivo nem o `Corrigir:`
(C-A6-3) e nunca some. Dentro de um comando simples, o trecho é ele (HOOK-MSG-SEGMENTO); fora dele (a recusa da linha
inteira, a da escrita de arquivo, o erro interno, o prazo, a sessão sem `.forge/versao`), é o começo do comando ou o fim
do caminho (`_comum.palavras_da_entrada`). A cobertura de 100% é a do `Hooks.executar_fixture` (`CAUDA_DO_TRECHO`): toda
fixture de recusa do conformidade (2071 na medida do item) passa por ela.

Vermelho até o dono aplicar o trecho de hooks/ (hooks/ é travado; o patch fica fora do repositório). Este módulo lê
hooks/_comum.py e hooks/conformidade.py pelo `modulos_dos_hooks` e roda o hook pelas fixtures de tests/hooks/conformidade/."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_hooks  # noqa: E402
from test_forge import minimo  # noqa: E402
from test_hooks import FIXTURES, Fixture, modulos_dos_hooks  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

DO_ITEM = "HOOK-CONFORMIDADE-CITA-TRECHO"
# As fixtures de HOOK-MSG-SEGMENTO que mudaram com o item e as de cada caminho de recusa fora do `Guarda.barrar`.
OUTRAS = ("hook-msg-segmento-recusa-da-linha-sem-trecho-bloqueia", "hook-msg-segmento-linha-ilegivel-sem-trecho-bloqueia",
          "hook-msg-segmento-corrigir-forjado-bloqueia", "erro-interno-push-bloqueia", "d-git-dir-renomeado-bloqueia",
          "errointerno-prazo-cd-e-cp-em-pedidos-bloqueia", "propria-copia-alheia-write-bloqueia",
          "trava-branch-f-main-bloqueia-iniciante")


class Citacao(unittest.TestCase):
    def setUp(self):
        self.comum = modulos_dos_hooks()[0]

    def test_cauda_com_o_trecho(self):
        self.assertEqual(self.comum.citacao(["git", "push", "origin", "main"]), " (em `git push origin main`)")

    def test_sem_trecho_sem_cauda(self):
        for vazio in (None, (), [""], ["  "], ["‮\x1b"]):
            self.assertEqual(self.comum.citacao(vazio), "", repr(vazio))

    def test_corta_em_50_com_reticencias_e_nao_antes(self):
        cinquenta = "a" * self.comum.TETO_DO_TRECHO
        self.assertEqual(self.comum.citacao([cinquenta]), f" (em `{cinquenta}`)")
        self.assertEqual(self.comum.citacao([cinquenta + "b"]), f" (em `{cinquenta[:-1]}…`)")

    def test_mascara_atribuicao_e_token_e_so_eles(self):
        self.assertEqual(self.comum.citacao(["GH_TOKEN=ghp_abc", "git", "--x=1", "ghp_AAAA"]),
                         " (em `GH_TOKEN=*** git --x=1 ghp_***`)")

    def test_crase_vira_aspa_e_invisiveis_saem(self):
        self.assertEqual(self.comum.citacao(["echo", "a`b`", "c‮d\x1b"]), " (em `echo a'b' cd`)")


class PalavrasDaEntrada(unittest.TestCase):
    def setUp(self):
        self.comum = modulos_dos_hooks()[0]

    def palavras(self, tool_input):
        return self.comum.palavras_da_entrada({"tool_input": tool_input})

    def test_comando_em_palavras_com_a_atribuicao_entre_aspas_inteira(self):
        palavras = self.palavras({"command": 'X="segredo com espaco" git push'})
        self.assertEqual(palavras, ['X="segredo com espaco"', "git", "push"])
        self.assertEqual(self.comum.citacao(palavras), " (em `X=*** git push`)")

    def test_caminho_curto_inteiro_e_longo_pelo_fim(self):
        self.assertEqual(self.palavras({"file_path": "/p/a.md"}), ["/p/a.md"])
        fim = "/" + "x" * (self.comum.TETO_DO_TRECHO - 2)
        self.assertEqual(self.palavras({"file_path": "/tmp/pasta-temporaria" + fim}), ["…" + fim])
        self.assertEqual(self.palavras({"notebook_path": "/p/n.ipynb"}), ["/p/n.ipynb"])

    def test_caminho_de_exatamente_50_inteiro(self):
        caminho = "/" + "c" * (self.comum.TETO_DO_TRECHO - 1)
        self.assertEqual(self.palavras({"file_path": caminho}), [caminho])

    def test_comando_vence_o_caminho_e_o_vazio_nao(self):
        self.assertEqual(self.palavras({"command": "ls", "file_path": "/p/a.md"}), ["ls"])
        self.assertEqual(self.palavras({"command": "", "file_path": "/p/a.md"}), ["/p/a.md"])

    def test_entrada_sem_forma_nao_cita_nem_quebra(self):
        for entrada in (None, [], "x", {"tool_input": None}, {"tool_input": "git push"}, {"tool_input": []}):
            self.assertEqual(tuple(self.comum.palavras_da_entrada(entrada)), (), repr(entrada))
        for tool_input in ({}, {"command": ""}, {"command": 3}, {"file_path": ["a"]}, {"command": None, "file_path": 7}):
            self.assertEqual(tuple(self.palavras(tool_input)), (), repr(tool_input))


class PeloHook(unittest.TestCase):
    _pasta_temporaria = test_hooks.Hooks._pasta_temporaria
    executar_em_lote = test_hooks.Hooks.executar_em_lote
    executar_fixture = test_hooks.Hooks.executar_fixture
    depende_de_pid_ou_trava = staticmethod(test_hooks.Hooks.depende_de_pid_ou_trava)

    def test_fixtures_do_item(self):
        """As fixtures do item (descrição aberta pelo ID) e as dos caminhos de recusa fora do `Guarda.barrar`: cada uma
        recusa e termina na cauda com o trecho (`CAUDA_DO_TRECHO`, no `executar_fixture`)."""
        pasta = FIXTURES / "conformidade"
        do_item = [p for p in sorted(pasta.glob("*.json")) if Fixture(p).dados.get("descricao", "").startswith(DO_ITEM)]
        caminhos = minimo(do_item, 4, "fixtures do item") + [pasta / f"{nome}.json" for nome in OUTRAS]
        casos = [(f"conformidade/{p.stem}", Fixture(p)) for p in caminhos]
        self.assertTrue(all(f.dados["esperado"]["codigo"] == 2 for _, f in casos), "só recusas")
        self.assertEqual(self.executar_em_lote(casos), len(casos), "todo caso é verificado")


if __name__ == "__main__":
    unittest.main()
