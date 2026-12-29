"""PQ-ENTREGA-COM-FORGE-CHECK-VIGENTE (v049 E1.1159): no Forge, o item que muda `bin/forge-check` ou um `bin/forge_*.py` (no
Entregar ou na linha `- arquivos:`) recebe o PQ do autor com o `bin/forge-check` da cópia, como o PQ do mutante já roda o
`bin/forge-mutante`: o vigente pode ter o defeito que o item corrige e reprovar a entrega certa (falso vermelho do E1.328). Sem esses
arquivos, ou fora do Forge, o PQ segue `forge-check entrega`. Só o texto do PQ muda: a conferência não roda nem reprova por ele.
Sem rede: o `gh` é o dublê dos testes de origem."""
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_pre_envio_brief as base  # noqa: E402  (o módulo, não as classes: os testes dele não rodariam de novo aqui)
import test_estado_da_branch as eb  # noqa: E402  (o repositório com origin e a volta)
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

fc = base.fc

PEDIDO = """---
id: exemplo
---
# Pedido EXEMPLO

## Escopo
- E1. Consertar o conferente · `confirmado`

## Etapas
- E1.1 (dev-exemplo): o conserto em bin/forge-check e tests/test_x.py.
- E1.2 (dev-exemplo): o módulo bin/forge_run.py e o teste dele.
- E1.3 (dev-exemplo): o padrão bin/forge_*.py inteiro.
- E1.4 (dev-exemplo): parecidos que não são o conferente: bin/forge-checklist, stacks/x/bin/forge-check, bin/forge-x e bin/forge_run.pyc.
- E1.5 (dev-exemplo): o conserto no ./bin/forge-check.
- E1.6 (revisor-exemplo): review do conserto.

## Decisões do usuário (registro literal)
DECISÃO DO DONO (2026-01-01): "A".
"""

DO_HEAD = "- PQ-N (cmd, do autor): `bin/forge-check entrega --pedido exemplo "  # v052 E900.755: no Forge, a forma por pedido
VIGENTE = "- PQ-N (cmd, do autor): `forge-check entrega --pedido exemplo "
FORA_DO_FORGE = "- PQ-N (cmd, do autor): `forge-check entrega exemplo "


class Gerar(unittest.TestCase):
    setUp = base.Gerar.setUp

    def gerar(self, cobre, forge=True):
        (self.tmp / "docs" / "pedidos" / "exemplo.md").write_text(PEDIDO, encoding="utf-8")
        return base.Gerar.gerar(self, "codigo", cobre, forge=forge)

    def linha(self, saida):
        linhas = [l for l in saida.splitlines() if "forge-check entrega " in l]
        self.assertEqual(len(linhas), 1, saida)
        return linhas[0]

    def test_1_ataque_item_que_muda_o_forge_check_roda_o_da_copia(self):
        self.assertTrue(self.linha(self.gerar("E1.1")).startswith(DO_HEAD))

    def test_2_ataque_modulo_e_glob_do_forge_check_e_o_caminho_com_ponto(self):
        for cobre in ("E1.2", "E1.3", "E1.5"):
            with self.subTest(cobre=cobre):
                self.assertTrue(self.linha(self.gerar(cobre)).startswith(DO_HEAD))

    def test_3_ataque_parecidos_ou_fora_do_forge_seguem_o_vigente(self):
        self.assertTrue(self.linha(self.gerar("E1.4")).startswith(VIGENTE))
        self.assertTrue(self.linha(self.gerar("E1.1", forge=False)).startswith(FORA_DO_FORGE))
        for texto in ("stacks/x/bin/forge-check", "bin/forge-checklist", "bin/forge-check-2", "bin/forge_run.pyc", "bin/forge-x"):
            with self.subTest(texto=texto):
                self.assertEqual(fc.forge_check_da_entrega(self.tmp, texto), "forge-check")
        with mock.patch.object(fc, "e_o_forge", return_value=True):
            self.assertEqual(fc.forge_check_da_entrega(self.tmp, "- arquivos: bin/forge-check, tests/test_x.py"), "bin/forge-check")
            self.assertEqual(fc.forge_check_da_entrega(self.tmp, "o `bin/forge_tamanho.py`."), "bin/forge-check")

    def test_8_sem_cobre_segue_o_vigente_sem_quebrar(self):
        (self.tmp / "docs" / "pedidos" / "exemplo.md").write_text(PEDIDO, encoding="utf-8")  # papel sem etapa: o brief sai sem `Cobre:`
        saida = base.Gerar.gerar(self, "codigo", None, destino="forge:outro-exemplo")
        self.assertTrue(self.linha(saida).startswith(VIGENTE))

    def test_4_ataque_a_conferencia_nao_roda_nem_reprova_o_pq_do_head(self):
        linha = self.linha(self.gerar("E1.1")).replace("PQ-N", "PQ-1")
        brief = f"Agente destino: forge:dev-exemplo\n\n## Pronto quando\n{linha}\n"
        with mock.patch.object(fc, "rodar_prova", side_effect=AssertionError("a conferência rodou o PQ")):
            saida = fc.conferir_provas(self.tmp, brief, "melhoria/x", "a" * 40, str(self.tmp))
        self.assertEqual(len(saida), 1, saida)
        self.assertFalse(saida[0][1], saida)  # não reprova: fica com o relatório do autor e o CI, como o PQ do mutante


class Volta(eb.Repo):
    """O gêmeo do `brief gerar` de código: o `brief gerar --volta` lê o Entregar e a linha `- arquivos:` do brief anterior."""
    ANTERIOR = eb.Volta.ANTERIOR

    def volta(self, arquivos, forge):
        eb.Volta.anterior(self)
        arq = self.repo / "docs" / "briefs" / "exemplo-dev-exemplo-1.md"
        arq.write_text(arq.read_text(encoding="utf-8").replace("- Recurso (E1).\n", f"- Recurso (E1).\n- arquivos: {arquivos}\n"),
                       encoding="utf-8")
        eb.selar(self.repo / "docs" / "pedidos" / "exemplo.md", arq)
        if forge:  # o manifesto do Forge fora do git: a árvore da branch fica a mesma
            (self.repo / ".claude-plugin").mkdir()
            (self.repo / ".claude-plugin" / "plugin.json").write_text(json.dumps({"name": "forge"}), encoding="utf-8")
            with open(self.repo / ".git" / "info" / "exclude", "a", encoding="utf-8") as f:
                f.write(".claude-plugin/\n")
        self.pareceres(self.c1, p="reprovado", corpo="## Achados\n- A1 (bloqueante) src/app.py:1 · o valor está errado\n")
        eb.conferida(self.repo / "docs" / "pedidos" / "exemplo.md", eb.git("rev-parse", "HEAD", cwd=self.repo))
        rc, saida, erro = self.rodar("brief", "gerar", "--pedido", "exemplo", "--destino", "forge:dev-exemplo",
                                     "--volta", "docs/briefs/exemplo-dev-exemplo-1.md", "--ref", "melhoria/x")
        self.assertEqual(rc, 0, saida + erro)
        return saida

    def test_5_volta_com_o_forge_check_nos_arquivos_roda_o_da_copia(self):
        self.assertIn("- PQ-2 (cmd, do autor): `bin/forge-check entrega --pedido exemplo --branch melhoria/x", self.volta("bin/forge-check, tests/test_x.py", True))

    def test_6_volta_sem_o_forge_check_ou_fora_do_forge_segue_o_vigente(self):
        self.assertIn("- PQ-2 (cmd, do autor): `forge-check entrega --pedido exemplo --branch melhoria/x", self.volta("src/app.py", True))

    def test_7_volta_fora_do_forge_segue_o_vigente(self):
        self.assertIn("- PQ-2 (cmd, do autor): `forge-check entrega exemplo --branch melhoria/x", self.volta("bin/forge-check", False))


if __name__ == "__main__":
    unittest.main()
