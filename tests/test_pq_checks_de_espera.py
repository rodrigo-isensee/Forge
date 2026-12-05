"""v049 E1.466 (cartão PQ-PARECER-CHECKS-DE-ESPERA, desenho docs/arquitetura/v049-pq-parecer-checks-de-espera.md, PR 1): a PQ de `gh pr checks`
do brief de parecer com PR não pode exigir `rc=0`, porque `bateria (espera parecer)` e `catraca (espera rótulo)` ficam pendentes por desenho até o
parecer e o rótulo do dono. A linha passa a ser do tipo `pr`, sem `espera: rc=0`, e cita cada check de `FORA_DA_ENTREGA`. Escrito antes do código:
os testes de `LinhaDaPqComPr` caem hoje e passam com a correção; os de `Controles` passam antes e depois (o que não pode mudar).
Sem rede: o `gh` é falso (`pr_da_branch` simulado); a decisão é lida no brief montado."""
import importlib.machinery
import importlib.util
import io
import re
import shutil
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent


def carregar(nome, rel):
    carregador = importlib.machinery.SourceFileLoader(nome, str(RAIZ / rel))
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader(nome, carregador))
    carregador.exec_module(modulo)
    return modulo


fc = carregar("forge_check_pq_espera", "bin/forge-check")

PEDIDO = """---
id: exemplo
---
# Pedido EXEMPLO

## Escopo
- E1. Fazer o recurso X · `confirmado`

## Etapas
- E1.1 (dev-exemplo): o recurso X em bin/forge-x e tests/test_x.py.
- E1.4 (revisor-exemplo): parecer do recurso X.

## Decisões do usuário (registro literal)
DECISÃO DO DONO (2026-01-01): "A".
"""

COM_PR = ({"number": 7, "state": "OPEN", "head": "a" * 40}, None)
SEM_PR = ({}, None)
SEM_GH = (None, "sem gh")
PARECERES = ("review", "seguranca", "qa")
PQ_CMD_GH = re.compile(r"PQ-N \(cmd\): `gh pr checks")


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-pq-espera-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        (self.tmp / "docs" / "pedidos").mkdir(parents=True)
        (self.tmp / "docs" / "pedidos" / "exemplo.md").write_text(PEDIDO, encoding="utf-8")

    def gerar(self, etapa, pr):
        with mock.patch.object(fc, "e_o_forge", return_value=True), mock.patch.object(fc, "pareceres_da_etapa", return_value=[]), \
                mock.patch.object(fc, "estado_da_branch", return_value=([], [])), mock.patch.object(fc, "pr_da_branch", return_value=pr), \
                mock.patch.object(fc, "base_sha_real", return_value="b" * 40), redirect_stderr(io.StringIO()):
            saida, rc, erros = fc.montar_brief(self.tmp, "exemplo", "forge:revisor-exemplo", "melhoria/x", "develop", etapa=etapa, cobre="E1.4")
        self.assertEqual(rc, 0, erros)
        return saida

    def linhas_gh(self, saida):
        return [linha for linha in saida.splitlines() if "gh pr checks 7" in linha]


class LinhaDaPqComPr(Base):
    """Cai hoje (a linha é `(cmd)` com `espera: rc=0` e não cita os de espera) e passa com a correção."""

    def test_pq_nao_e_cmd_de_gh_pr_checks_em_nenhum_parecer(self):  # a conferência não reexecuta `gh`; `(cmd)` prometeria o rc=0
        for etapa in PARECERES:
            with self.subTest(etapa=etapa):
                saida = self.gerar(etapa, COM_PR)
                self.assertIsNone(PQ_CMD_GH.search(saida), f"{etapa}: PQ `(cmd)` de `gh pr checks` ainda no brief")
                self.assertTrue(any(l.startswith("- PQ-N (pr):") for l in self.linhas_gh(saida)), f"{etapa}: falta a PQ `(pr)` de `gh pr checks 7`")

    def test_pq_nao_promete_rc_zero(self):  # o rc=0 do `gh pr checks` nunca vem com os de espera pendentes
        for etapa in PARECERES:
            with self.subTest(etapa=etapa):
                linhas = self.linhas_gh(self.gerar(etapa, COM_PR))
                self.assertTrue(linhas)
                for linha in linhas:
                    self.assertNotIn("rc=0", linha)

    def test_pq_exclui_cada_check_de_espera_pelo_nome(self):  # a lista é a FORA_DA_ENTREGA, sem lista nova
        for etapa in PARECERES:
            with self.subTest(etapa=etapa):
                pq = next((l for l in self.linhas_gh(self.gerar(etapa, COM_PR)) if l.startswith("- PQ-N (pr):")), "")
                self.assertTrue(pq, f"{etapa}: falta a PQ `(pr)`")
                for nome in fc.FORA_DA_ENTREGA:
                    self.assertIn(nome, pq)
                self.assertIn("bateria (espera parecer)", pq)
                self.assertIn("catraca (espera rótulo)", pq)

    def test_pq_diz_que_o_merge_exige_todos_e_que_outro_check_nao_aprova(self):  # o critério do merge não afrouxa
        pq = next((l for l in self.linhas_gh(self.gerar("qa", COM_PR)) if l.startswith("- PQ-N (pr):")), "")
        self.assertTrue(pq, "falta a PQ `(pr)`")
        self.assertIn("o merge exige todos", pq)
        self.assertIn("e2e incluso", pq)
        self.assertIn("outro check pendente ou vermelho não aprova", pq)


class Controles(Base):
    """Passam antes e depois: o que a correção não pode mudar."""

    def test_check_de_espera_continua_fora_da_entrega_e_a_linha_do_ci_segue_com_tres(self):
        self.assertIn("bateria (espera parecer)", fc.FORA_DA_ENTREGA)
        self.assertIn("catraca (espera rótulo)", fc.FORA_DA_ENTREGA)
        self.assertEqual(fc.CHECKS_FORA_DA_LINHA_DO_CI, ("bateria (pareceres)", "bateria", "catraca"))

    def test_review_e_qa_com_pr_seguem_com_a_linha_le_o_ci(self):
        for etapa in fc.PORTOES_QUE_LEEM_O_CI:
            with self.subTest(etapa=etapa):
                self.assertIn(fc.LINHA_LE_O_CI, self.gerar(etapa, COM_PR))

    def test_sem_pr_nao_traz_pq_de_gh_pr_checks(self):
        for etapa in PARECERES:
            with self.subTest(etapa=etapa):
                saida = self.gerar(etapa, SEM_PR)
                self.assertIsNone(PQ_CMD_GH.search(saida))
                self.assertNotIn("gh pr checks 7", saida)

    def test_sem_gh_mantem_a_regra_do_ci_do_head_verde(self):
        saida = self.gerar("seguranca", SEM_GH)
        self.assertIn("aprova só com o CI do head todo verde, e2e incluso (`gh pr checks <n>`), quando houver PR", saida)


if __name__ == "__main__":
    unittest.main()
