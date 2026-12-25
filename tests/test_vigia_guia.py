"""VIGIAR-CI-PISO-E-ESPERA (v052 E900.217): o guia `envio-longo.md` diz a saída do `forge-vigiar-ci` no PR aberto sem check
nenhum e o que fazer nela. A frase e o número vêm do próprio script, sem cópia aqui."""
import contextlib
import importlib.machinery
import importlib.util
import io
import re
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
GUIA = RAIZ / "skills" / "esperar-estado" / "envio-longo.md"


def vigia():
    carregador = importlib.machinery.SourceFileLoader("vigiar_ci_do_guia", str(RAIZ / "bin" / "forge-vigiar-ci"))
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader(carregador.name, carregador))
    carregador.exec_module(modulo)
    return modulo


def secao_do_vigia():
    """A seção do `forge-vigiar-ci` no guia, numa linha só (a quebra do texto não conta)."""
    secoes = [s for s in re.split(r"(?m)^## ", GUIA.read_text(encoding="utf-8")) if "\nforge-vigiar-ci 123\n" in s]
    assert len(secoes) == 1, "o guia tem uma seção do forge-vigiar-ci só"
    return " ".join(secoes[0].split())


class GuiaDoVigia(unittest.TestCase):
    def saida_sem_check(self):
        """(saída, código, leituras) do vigia com o PR aberto e sem check nenhum, sem rede, git nem espera."""
        modulo = vigia()
        vazio = {"state": "OPEN", "mergeable": "MERGEABLE", "baseRefName": "develop", "statusCheckRollup": []}
        saida = io.StringIO()
        with mock.patch.multiple(modulo, exigidos_do_destino=lambda _: set(), piso_da_copia=frozenset,
                                 caminho_do_batimento=lambda: None), \
                mock.patch.object(modulo, "ler_pr", side_effect=[vazio] * modulo.TETO_SEM_CHECK) as lido, \
                contextlib.redirect_stdout(saida):
            codigo = modulo.main(["123", "--intervalo", "0"])
        self.assertEqual(lido.call_count, modulo.TETO_SEM_CHECK)
        return saida.getvalue().strip(), codigo, modulo.TETO_SEM_CHECK

    def test_guia_diz_a_saida_sem_check_e_o_proximo_passo(self):
        fim, codigo, leituras = self.saida_sem_check()
        self.assertIn(str(leituras), fim)
        secao = secao_do_vigia()
        frase = f"`{fim}` ({codigo})"
        self.assertIn(frase, secao)
        passo = secao.split(frase, 1)[1]
        self.assertRegex(passo, r"conflito com a base .*`gh pr view 123 --json mergeable`")
        self.assertRegex(passo, r"workflow disparou .*`gh run list --branch <branch>`")

    def test_guia_nao_promete_espera_sem_teto_no_pr_sem_check(self):
        secao = secao_do_vigia()
        self.assertNotIn("a cada 30 s, sem teto", secao)
        self.assertNotIn("rollup vazio é pendente", secao)


if __name__ == "__main__":
    unittest.main()
