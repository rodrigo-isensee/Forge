"""ESPERAR-ESTADO-ESPERA (v052 E900.254): a regra 6 da skill `esperar-estado` manda o `forge-vigiar-ci` no CI longo, no lugar
do laço sem teto, e diz a saída dele no PR sem check nenhum. A frase e o número vêm do próprio script, sem cópia aqui."""
import contextlib
import importlib.machinery
import importlib.util
import io
import re
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
SKILL = RAIZ / "skills" / "esperar-estado" / "SKILL.md"


def regras():
    """{número: texto} das regras numeradas da skill."""
    return dict(re.findall(r"(?m)^(\d+)\. (.*)$", SKILL.read_text(encoding="utf-8")))


def saida_sem_check():
    """(linha `fim=`, TETO_SEM_CHECK) do vigia com o PR aberto e sem check nenhum, sem rede, git nem espera."""
    carregador = importlib.machinery.SourceFileLoader("vigiar_ci_da_regra", str(RAIZ / "bin" / "forge-vigiar-ci"))
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader(carregador.name, carregador))
    carregador.exec_module(modulo)
    vazio = {"state": "OPEN", "mergeable": "MERGEABLE", "baseRefName": "develop", "statusCheckRollup": []}
    saida = io.StringIO()
    with mock.patch.multiple(modulo, exigidos_do_destino=lambda _: set(), piso_da_copia=frozenset,
                             caminho_do_batimento=lambda: None), \
            mock.patch.object(modulo, "ler_pr", side_effect=[vazio] * modulo.TETO_SEM_CHECK), \
            contextlib.redirect_stdout(saida):
        modulo.main(["123", "--intervalo", "0"])
    return saida.getvalue().strip(), modulo.TETO_SEM_CHECK


class RegraDoCiLongo(unittest.TestCase):
    def test_regra_manda_o_vigia_em_segundo_plano(self):
        self.assertRegex(regras()["6"], r"lance `forge-vigiar-ci 123` .*`run_in_background`")

    def test_nenhuma_regra_manda_laco_sem_teto(self):
        self.assertGreaterEqual(len(regras()), 6)
        self.assertEqual([n for n, texto in regras().items() if "laço sem teto" in texto], [])

    def test_regra_diz_a_saida_sem_check_e_o_passo_seguinte(self):
        fim, leituras = saida_sem_check()
        self.assertIn(f"depois de {leituras} leituras", fim)
        self.assertIn(f"`{fim}`", regras()["6"])
        passo = regras()["6"].split(f"`{fim}`", 1)[1]
        self.assertRegex(passo, r"o CI não nasceu: siga a linha `fim=sem-ci` e relance")
        self.assertRegex(SKILL.read_text(encoding="utf-8"), r"(?m)^\| `fim=sem-ci` \|.*`gh run list --branch <branch>`")


if __name__ == "__main__":
    unittest.main()
