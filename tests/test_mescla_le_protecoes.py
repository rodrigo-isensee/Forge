"""MESCLA-AUTOMATICA-DEVELOP, RB10 (v052 E900.1446): antes de juntar sozinho, o `forge-fechar --disparo` lê no servidor as proteções da develop.

Um teste por ataque: check que deixou de ser exigido, check verde de outro aplicativo, aplicativo não fixado, quem passa por cima do ruleset e
leitura que falha ou volta incompleta. `gh` e `forge-check` falsos (os de `test_fechar`): nenhuma junção de verdade e sem rede (R-CUSTO).
"""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar_automatico as auto  # noqa: E402  (o módulo, não a classe: ela seria coletada de novo aqui)

NOMES = ("bateria", "bateria (python 3.14)", "catraca")
APP, OUTRO = 15368, 999


def regras(nomes=NOMES, **app):
    """As regras da develop: os checks exigidos (ruleset 1; `app` troca o integration_id de todos) e a que impede apagar (ruleset 2)."""
    checks = [{"context": n, "integration_id": APP, **app} for n in nomes]
    return [{"type": "required_status_checks", "ruleset_id": 1, "parameters": {"required_status_checks": checks}}, {"type": "deletion", "ruleset_id": 2}]


def rodada(nome, numero=900, app=APP, conclusao="success"):
    return {"name": nome, "id": numero, "status": "completed", "conclusion": conclusao, "app": app and {"id": app}}


def rodadas(*extras, nomes=NOMES, faltam=0):
    todas = [rodada(n) for n in nomes] + list(extras)
    return {"total_count": len(todas) + faltam, "check_runs": todas}


class LeProtecoes(unittest.TestCase):
    tearDown, git, fechar = auto.Automatico.tearDown, auto.Automatico.git, auto.Automatico.fechar
    chamadas, merges, setUp = auto.Automatico.chamadas, auto.Automatico.merges, auto.Automatico.setUp
    pareceres, rodar = auto.Automatico.pareceres, auto.Automatico.rodar

    def servidor(self, arquivo, dado):
        """O que o servidor responde; None é a leitura que falha."""
        (self.estado / arquivo).write_text("" if dado is None else json.dumps(dado), encoding="utf-8")

    def recusa(self, frase):
        r = self.rodar()
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("passo 6", r.stderr)
        self.assertIn(frase, r.stderr)
        self.assertIn("RB10", r.stderr)
        self.assertEqual(self.merges(), [])

    def junta(self):
        r = self.rodar()
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)  # 3: fechado, limpeza pendente
        self.assertEqual(len(self.merges()), 1)

    def test_develop_protegida_junta_depois_de_ler_regras_rulesets_e_aplicativos(self):
        self.junta()
        feitas = self.chamadas()
        merge = next(i for i, c in enumerate(feitas) if c.startswith("gh pr merge"))
        for trecho in ("rules/branches/develop?per_page=100", "/rulesets/1 ", "/rulesets/2 ", ".app.id"):
            self.assertTrue(any(trecho in c for c in feitas[:merge]), trecho)

    def test_nenhum_check_exigido_no_servidor_recusa(self):
        self.servidor("regras.json", [{"type": "deletion", "ruleset_id": 2}])
        self.recusa("o servidor não exige o check bateria na develop")

    def test_um_dos_checks_que_deixou_de_ser_exigido_recusa(self):
        self.servidor("regras.json", regras(NOMES[:2]))
        self.recusa("o servidor não exige o check catraca na develop")

    def test_check_verde_de_outro_aplicativo_recusa(self):
        self.servidor("apps.json", rodadas(rodada("catraca", app=OUTRO), nomes=NOMES[:2]))
        self.recusa("o check catraca não está verde só pelo aplicativo que o servidor exige (15368; lido: execução do aplicativo 999")

    def test_execucao_de_outro_aplicativo_ao_lado_da_certa_recusa(self):
        for numero in (1, 9999):  # mais velha ou mais nova que a certa
            with self.subTest(numero=numero):
                self.setUp()
                self.servidor("apps.json", rodadas(rodada("bateria", numero, OUTRO)))
                self.recusa("execução do aplicativo 999")

    def test_check_sem_aplicativo_recusa(self):
        self.servidor("apps.json", rodadas(rodada("catraca", app=None), nomes=NOMES[:2]))
        self.recusa("execução do aplicativo -")

    def test_exigido_sem_aplicativo_fixado_recusa(self):
        self.servidor("regras.json", regras(integration_id=None))
        self.recusa("(nenhum; lido: execução do aplicativo 15368")

    def test_exigido_sem_aplicativo_e_check_sem_aplicativo_recusa(self):
        self.servidor("regras.json", regras(integration_id=None))
        self.servidor("apps.json", rodadas(*(rodada(n, app=None) for n in NOMES), nomes=()))
        self.recusa("(nenhum; lido: execução do aplicativo -")

    def test_outro_check_exigido_no_servidor_e_ausente_no_head_recusa(self):
        self.servidor("regras.json", regras((*NOMES, "lint")))
        self.recusa("o check lint não está verde só pelo aplicativo que o servidor exige (15368; lido: ausente")

    def test_vale_a_execucao_mais_nova_fora_de_pulada(self):
        self.servidor("apps.json", rodadas(rodada("catraca", 901, conclusao="skipped"), rodada("catraca", 10, conclusao="cancelled")))
        self.junta()

    def test_execucao_mais_nova_vermelha_recusa(self):
        self.servidor("apps.json", rodadas(rodada("catraca", 901, conclusao="failure")))
        self.recusa("lido: completed/failure")

    def test_quem_passa_por_cima_de_qualquer_ruleset_recusa(self):
        for numero in (1, 2):
            with self.subTest(ruleset=numero):
                self.setUp()
                self.servidor(f"ruleset_{numero}.json", {"bypass_actors": [{"actor_id": 5, "actor_type": "RepositoryRole", "bypass_mode": "always"}]})
                self.recusa(f"há quem passe por cima do ruleset {numero} da develop (bypass_actors: 1")

    def test_ruleset_sem_a_lista_de_quem_passa_recusa_e_diz_a_permissao(self):
        for dado in ({"id": 1}, {"bypass_actors": None}):
            with self.subTest(dado=dado):
                self.setUp()
                self.servidor("ruleset_1.json", dado)
                self.recusa("falta à credencial do gh a permissão de escrita em Administration do repositório")

    def test_leitura_que_falha_recusa(self):
        for arquivo, frase in (("regras.json", "não li inteiras as regras"), ("ruleset_2.json", "não li o ruleset 2"), ("apps.json", "não li inteiros os aplicativos")):
            with self.subTest(arquivo=arquivo):
                self.setUp()
                self.servidor(arquivo, None)
                self.recusa(frase)

    def test_pagina_cheia_de_regras_e_leitura_incompleta(self):
        self.servidor("regras.json", regras() + [{"type": "deletion", "ruleset_id": 2}] * 98)
        self.recusa("não li inteiras as regras")

    def test_lista_de_checks_menor_que_o_total_e_leitura_incompleta(self):
        self.servidor("apps.json", rodadas(faltam=1))
        self.recusa("não li inteiros os aplicativos")

    def test_a_juncao_a_mao_nao_le_nada_disso(self):
        for arquivo in ("regras.json", "ruleset_1.json", "apps.json"):
            self.servidor(arquivo, None)
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(len(self.merges()), 1)
        self.assertFalse([c for c in self.chamadas() if "/rulesets/" in c or ".app.id" in c])


if __name__ == "__main__":
    unittest.main()
