"""v052 E900.1439 (cartão CI-PR-SO-PYTHON-312): a suíte no 3.14 roda a cada PR mesclado na develop, fora da espera do merge
seguinte, e o vermelho abre o mesmo aviso do Diário. As expressões do diario.yml são lidas do yml e avaliadas por evento."""
import re
import unittest
from pathlib import Path

DIARIO = (Path(__file__).resolve().parent.parent / ".github" / "workflows" / "diario.yml").read_text(encoding="utf-8")


class Nulo:
    """O `null` do Actions: falso, e qualquer campo dele também é nulo."""

    def __getattr__(self, _):
        return Nulo()

    def __bool__(self):
        return False


class Obj(Nulo):
    def __init__(self, **campos):
        self.__dict__.update(campos)

    def __bool__(self):
        return True


DIA = Obj(event_name="schedule", event=Obj())


def fechado(mesclado, numero=7):
    return Obj(event_name="pull_request", event=Obj(pull_request=Obj(merged=mesclado, number=numero, merge_commit_sha="abc")))


def avaliar(expressao, github, **resultados):
    python = re.sub(r"!(?!=)", " not ", expressao.replace("&&", " and ").replace("||", " or "))
    python = re.sub(r"needs\.([\w-]+)\.result", lambda m: f"resultados['{m.group(1)}']", python)
    return eval(python.strip(), {"github": github, "always": lambda: True, "resultados": resultados})


def job(nome):
    return re.search(rf"(?ms)^  {nome}:\n(.*?)(?=^  [\w-]+:$|\Z)", DIARIO).group(1)


def condicao(nome):
    achado = re.search(r"(?m)^    if: (.*)$", job(nome))
    return achado.group(1) if achado else "True"


class SuiteNaJuncaoDaDevelop(unittest.TestCase):
    def test_dispara_no_fechamento_do_pr_e_nao_no_push_que_o_merge_espera(self):
        gatilhos = re.search(r"(?ms)^on:\n(.*?)(?=^\S)", DIARIO).group(1)
        self.assertIn("  pull_request:\n    types: [closed]\n    branches: [develop]\n", gatilhos)
        self.assertNotRegex(gatilhos, r"(?m)^  (push|pull_request_target):")

    def test_na_juncao_so_a_suite_roda_e_no_dia_roda_tudo(self):
        jobs = ("suite-quatorze", "instalacao-doze", "mutantes")
        for github, esperado in ((DIA, [True, True, True]), (fechado(True), [True, False, False]),
                                 (fechado(False), [False, False, False])):
            self.assertEqual([bool(avaliar(condicao(j), github)) for j in jobs], esperado)

    def test_o_aviso_abre_so_quando_o_que_rodou_quebrou(self):
        def avisa(github, suite, resto):
            return bool(avaliar(condicao("cartao"), github,
                                **{"suite-quatorze": suite, "instalacao-doze": resto, "mutantes": resto}))
        self.assertTrue(avisa(fechado(True), "failure", "skipped"))
        self.assertFalse(avisa(fechado(True), "success", "skipped"))
        self.assertFalse(avisa(fechado(False), "skipped", "skipped"))
        self.assertTrue(avisa(DIA, "success", "failure"))
        self.assertTrue(avisa(DIA, "failure", "success"))
        self.assertFalse(avisa(DIA, "success", "success"))

    def test_testa_o_commit_da_juncao(self):
        ref = re.search(r"(?m)^          ref: \$\{\{ (.*) \}\}$", job("suite-quatorze")).group(1)
        self.assertEqual(avaliar(ref, fechado(True)), "abc")
        self.assertEqual(avaliar(ref, DIA), "develop")

    def test_pr_fechado_sem_merge_e_o_dia_nao_trocam_a_rodada_da_juncao(self):
        grupo = re.search(r"(?m)^  group: diario-\$\{\{ (.*) \}\}$", DIARIO).group(1)
        self.assertEqual([avaliar(grupo, g) for g in (fechado(True), fechado(True, 8), fechado(False), DIA)],
                         ["junta", "junta", 7, "dia"])


if __name__ == "__main__":
    unittest.main()
