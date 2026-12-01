"""O doc de proteção registra o estado lido dos rulesets da develop (v048 E14.792), sem passo de escrita."""
import pathlib
import unittest

DOC = pathlib.Path(__file__).resolve().parent.parent / "docs" / "protecao-de-branch.md"

# Sondas do parecer de segurança (S1 e S2), só leitura:
#   gh api repos/<dono>/<repo>/rules/branches/develop (ruleset_id, type)
#   gh api repos/<dono>/<repo>/rulesets (id, name, enforcement)


class ProtecaoDevelopRuleset(unittest.TestCase):
    def secao(self):
        t = DOC.read_text(encoding="utf-8")
        i = t.index("## Develop: apagar e reescrever o histórico já são proibidos")
        return t[i:t.index("## Limites", i)]

    def test_registra_os_rulesets_que_tocam_a_develop(self):
        s = self.secao()
        for trecho in ("26701749", "required_status_checks", "28232670", "deletion", "non_fast_forward", "25432260"):
            self.assertIn(trecho, s)

    def test_sem_passo_de_escrita(self):
        s = self.secao()
        self.assertNotIn("-X PUT", s)
        self.assertIn("Não há PUT a fazer", s)


if __name__ == "__main__":
    unittest.main()
