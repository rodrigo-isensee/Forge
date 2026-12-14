"""DOCS-SQUASH-RESTANTES (v048 E14.403): os guias do fechamento e dos hooks dizem o mesmo método de merge da `develop`
que o `bin/forge-fechar` usa (merge commit, `R-FLUXO` e a nota de 29/11 da ADR 0012), e nenhum chama o squash de método."""
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FALHA_DA_LEITURA = "não consegui conferir se o diff toca caminho de controle da catraca"


def ler(rel):
    return (RAIZ / rel).read_text(encoding="utf-8")


def metodo_da_develop():
    m = re.search(r"origin/develop\) alvo=develop; metodo=(--\w+)", ler("bin/forge-fechar"))
    if not m:
        raise AssertionError("bin/forge-fechar sem o método da develop")
    return m.group(1)


class MetodoDeMergeNosGuias(unittest.TestCase):
    def test_o_script_mescla_a_develop_por_merge_commit(self):
        self.assertEqual("--merge", metodo_da_develop())

    def test_passo_6_do_fechamento_usa_o_metodo_do_script(self):
        passo6 = next(linha for linha in ler("docs/fechamento-integrador.md").splitlines() if linha.startswith("6. "))
        metodos = re.findall(r"gh pr merge (--\w+)", passo6)
        self.assertEqual([metodo_da_develop()], metodos)
        self.assertIn("R-FLUXO", passo6)

    def test_hooks_md_diz_que_o_parecer_recusa_o_squash(self):
        texto = ler("docs/hooks.md")
        frases = [f for f in re.split(r"(?<=\.) ", texto) if "gh pr merge --squash" in f]
        self.assertTrue(all("recusa" in f for f in frases), frases)
        flags = next(linha for linha in texto.splitlines() if "**Flags do merge na integração**" in linha)
        self.assertIn("o hook `parecer` recusa `--squash` e `--rebase` (`R-FLUXO`)", flags)

    def test_promocao_pela_marca_diz_o_aviso_de_controle_do_dry_run(self):
        # v049 E1.2038 e E1.2088: o --promover --dry-run avisa a leva develop→homolog que toca a PROTEGIDOS inteira da
        # catraca (não só tests/catraca.py) e, se a leitura do diff falha, diz a mesma frase que o bin/forge-fechar imprime.
        item = next(linha for linha in ler("docs/fechamento-integrador.md").splitlines()
                    if linha.startswith("- **Promoção pela marca"))
        self.assertIn("toca caminho de controle que a catraca protege", item)
        self.assertIn("a `PROTEGIDOS` inteira da catraca", item)
        self.assertNotIn("a catraca protege (`tests/catraca.py`)", item)
        self.assertIn(FALHA_DA_LEITURA, item)
        self.assertIn(f"aviso: {FALHA_DA_LEITURA}", ler("bin/forge-fechar"))


if __name__ == "__main__":
    unittest.main()
