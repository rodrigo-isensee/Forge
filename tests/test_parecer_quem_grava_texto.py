"""v049 E1.2405 (issue 1525, interino até o C11): quando o brief e a delegação divergem sobre gravar e enviar o parecer, os
agentes de portão (QA e segurança) sabem qual instrução vale. O que manda é a linha `Parecer:` do brief; sem o campo, vale o
envio escrito no brief, e o conflito vai numa linha do relatório. O agents/tech-lead.md fica fora deste corte (o tech-lead
não edita o próprio papel no PR que revisa)."""
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
AGENTES = ("agents/qa-engineer.md", "agents/security-engineer.md")
ANCORA = "**Brief e delegação divergem:**"
REGRA = ("o que manda é a linha `Parecer:` do brief; sem o campo, vale o envio escrito no brief, e o conflito com a "
         "delegação vai numa linha do relatório, sem adivinhar")


def ler(rel):
    return (RAIZ / rel).read_text(encoding="utf-8")


class QuemGravaOParecer(unittest.TestCase):
    def test_os_dois_portoes_trazem_a_regra_numa_linha_so(self):
        for rel in AGENTES:
            with self.subTest(arquivo=rel):
                linhas = [l for l in ler(rel).splitlines() if ANCORA in l]
                self.assertEqual(len(linhas), 1, f"{rel}: precisa de uma linha com {ANCORA!r}")
                self.assertIn(REGRA, linhas[0])

    def test_a_regra_vem_junto_do_envio_do_parecer(self):
        """A linha fica logo abaixo da que manda commitar e enviar o parecer, que é a instrução que ela desempata."""
        for rel in AGENTES:
            with self.subTest(arquivo=rel):
                linhas = ler(rel).splitlines()
                i = next((n for n, l in enumerate(linhas) if ANCORA in l), None)
                self.assertIsNotNone(i, f"{rel}: falta a linha com {ANCORA!r}")
                self.assertIn("**Commite o parecer na branch revisada**", linhas[i - 1])


if __name__ == "__main__":
    unittest.main()
