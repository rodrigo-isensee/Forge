"""SELO-EJ34-SONDA-FALSO-POSITIVO (v048 E14.377): a sonda S1 do parecer de segurança do PR 1011 cita o caminho de exemplo
`{tmp}/home/.forge-contrib/wt/v1-tech-lead-fix-qa-engineer/...`, que a trava EJ 34 lia como worktree de outra branch e o
`brief selar` recusava. O brief com `Volta-de:` e `--ref` não lê esse caminho na linha de sonda ou de achado copiada de parecer
conferido do pedido; texto alterado, linha fora do achado, sem `--ref` ou sem `Volta-de:` seguem recusados."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_volta_por_delta as vv2  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

WT = "{tmp}/home/.forge-contrib/wt/v1-tech-lead-fix-qa-engineer"
S1_1011 = (f"Write em `{WT}/hooks/x.py` (clone com .git), agent_type forge:tech-lead, agent_id a1, cwd wt/v1-tech-lead")
A1 = f"a regex aceita `-<papel>` no meio do nome: a cópia `{WT}` é gravável pelo tech-lead (S1)."
SEGURANCA = ("---\ntipo: revisao-seguranca\ncontrato: 1\npedido: pedido-sintetico\nbranch: melhoria/x\ncommit: SHA7\nparecer: reprovado\n"
             "revisor: forge:security-engineer\ndata: 2026-11-29\n---\n# Parecer\n## Achados\n"
             f"- A1 (bloqueante) hooks/conformidade.py:4946 · {A1}\n\n## Sondas\n"
             f"- S1 · {S1_1011} · espera: recusa (2) · obtido: libera (0)\n")
EJ34 = 'cita a worktree "v1-tech-lead-fix-qa-engineer", de outra branch (EJ 34)'


class SondaComWorktreeDeExemplo(vv2.BriefDeVolta):
    def setUp(self):
        super().setUp()
        self.commitar({"docs/security/s1.md": SEGURANCA.replace("SHA7", self.c1[:7])}, "parecer de segurança")
        rc, saida = self.gerar()
        self.assertEqual(rc, 0, saida)
        self.texto = self.preenchido(saida)
        self.sonda = next(l for l in self.texto.splitlines() if l.startswith("- (sonda revisao-seguranca "))
        self.achado = next(l for l in self.texto.splitlines() if l.startswith("- (revisao-seguranca ") and " A1) " in l)
        self.assertIn(S1_1011, self.sonda)

    def recusado(self, texto, *extra, ref="melhoria/x"):
        rc, saida = self.conferir(texto, *extra, ref=ref)
        self.assertEqual(rc, 1, saida)
        self.assertIn(EJ34, saida)

    def test_volta_com_a_sonda_e_o_achado_do_parecer_sela(self):  # vermelho na base: o EJ 34 recusava a sonda S1 do PR 1011
        rc, saida = self.conferir(self.texto)
        self.assertEqual(rc, 0, saida)
        self.assertNotIn("EJ 34", saida)

    def test_sonda_ou_achado_com_texto_alterado_segue_recusado(self):
        casos = {"sonda": (self.sonda, self.sonda.replace("agent_id a1", "agent_id a2")),
                 "achado": (self.achado, self.achado.replace("gravável", "gravada"))}
        for nome, (de, para) in casos.items():
            with self.subTest(nome):
                self.recusado(self.texto.replace(de, para))

    def test_worktree_fora_da_linha_de_achado_ou_sonda_segue_recusada(self):
        self.recusado(self.texto.replace(self.sonda, self.sonda + f"\n- rode em `{WT}`"))

    def test_sem_ref_ou_sem_volta_de_segue_recusado(self):
        sem_volta = "\n".join(l for l in self.texto.splitlines() if not l.startswith("Volta-de:")) + "\n"
        for nome, (texto, ref) in {"sem --ref": (self.texto, None), "sem Volta-de": (sem_volta, "melhoria/x")}.items():
            with self.subTest(nome):
                self.recusado(texto, ref=ref)


for _nome in [n for n in dir(vv2.BriefDeVolta) if n.startswith("test_")]:  # os testes herdados já rodam no módulo deles
    setattr(SondaComWorktreeDeExemplo, _nome, None)


if __name__ == "__main__":
    unittest.main()
