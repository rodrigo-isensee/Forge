"""v052 E900.903 (ARQUIVAR-HISTORICO-FORA-DO-HOOK): o `forge-check arquivar-historico` regrava `docs/pedidos/<id>.md`, então o hook
`conformidade` o confere como as outras gravações no pedido (`FORGE_CHECK_ESCRITAS`): só o jarvis o roda, com qualquer raiz e de
qualquer cópia; a leitura do pedido segue livre. Usa a montagem do `tests/test_hooks.py`; nenhum caso roda a ferramenta."""
import shutil
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from test_hooks import FIXTURES, Fixture, montar_proc, pasta_temporaria, rodar  # noqa: E402

COBRE = ("hooks/conformidade.py",)
ARQUIVAR = "arquivar-historico p1 --ate '2026-10-30 23:59'"
PEDIDO = "# Pedido p1\n\n## Histórico\n- 2026-10-30 10:00: aberto\n"
DEV = "forge:node-backend"
RECUSA = "R-CONFORMIDADE: o pedido"


class HookArquivarHistorico(unittest.TestCase):
    def rodar_hook(self, comando, papel, **mais):
        entrada = {"tool_name": "Bash", "tool_input": {"command": comando}, "hook_event_name": "PreToolUse", "tool_use_id": "toolu_9"}
        if papel:
            entrada["agent_type"] = papel
        if "cwd" in mais:
            entrada["cwd"] = mais.pop("cwd")
        dados = {"arquivos": {"docs/pedidos/p1.md": PEDIDO}, "entrada": entrada, **mais}
        tmp = pasta_temporaria("forge-hook-")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        raiz, entrada = Fixture(FIXTURES / "conformidade" / "arquivar.json", dados).montar(tmp, 1)
        return rodar("conformidade", entrada, raiz, montar_proc(tmp, None), {"FORGE_NPROC": "8"})

    def recusa(self, comando, papel=DEV, **mais):
        with self.subTest(comando=comando, papel=papel):
            r = self.rodar_hook(comando, papel, **mais)
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn(RECUSA, r.stderr)

    def livre(self, comando, papel=None):
        with self.subTest(comando=comando, papel=papel):
            r = self.rodar_hook(comando, papel)
            self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""))

    def test_so_o_jarvis_arquiva(self):
        for papel in (DEV, "forge:tech-lead", "forge:qa-engineer", "outro"):
            self.recusa(f"forge-check {ARQUIVAR}", papel)

    def test_a_raiz_dada_nao_muda_a_recusa(self):
        for comando in (f"forge-check --raiz-pedidos {{tmp}}/outra {ARQUIVAR}",
                        f"forge-check {ARQUIVAR} --raiz-pedidos {{tmp}}/outra",
                        f"forge-check --raiz-pedidos={{tmp}}/outra {ARQUIVAR}",
                        f"forge-check --raiz {{tmp}}/outra {ARQUIVAR}"):
            self.recusa(comando)

    def test_de_dentro_de_uma_copia_e_por_caminho(self):
        self.recusa(f"forge-check {ARQUIVAR}", cwd="{tmp}/wt", git=[{"worktree": "wt", "branch": "fix/x"}])
        for comando in (f"bin/forge-check {ARQUIVAR}", f"python3 -I bin/forge-check {ARQUIVAR}", f"env forge-check {ARQUIVAR}",
                        f"cd docs && forge-check {ARQUIVAR}", f'bash -c "forge-check {ARQUIVAR}"',
                        "forge-check 'arquivar-historico' --ate '2026-10-30 23:59' p1"):
            self.recusa(comando)

    def test_jarvis_arquiva_e_a_leitura_segue_livre(self):
        self.livre(f"forge-check {ARQUIVAR}")
        self.livre(f"forge-check --raiz-pedidos ~/.forge-contrib {ARQUIVAR}")
        self.livre("forge-check proximo p1", DEV)
        self.livre("grep -n arquivar-historico docs/pedidos/p1.md", DEV)


if __name__ == "__main__":
    unittest.main()
