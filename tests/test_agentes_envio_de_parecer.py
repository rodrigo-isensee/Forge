"""E900.287 (C1): quem dá parecer lê no agente o mesmo que na receita: para no commit, e o envio é um só."""
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
RECEITA = "skills/briefs-e-conferencia/envio-de-parecer.md"
ENVIAR = re.compile(r"\benvi(?:e|ar|a)\b", re.IGNORECASE)


class EnvioDeParecer(unittest.TestCase):
    def _confere(self, agente):
        linhas = (RAIZ / "agents" / agente).read_text(encoding="utf-8").splitlines()
        do_parecer = [t for t in linhas if "parecer" in t.lower()]
        self.assertEqual([], [t for t in do_parecer if ENVIAR.search(t)], "manda enviar o parecer")
        commite = [t for t in do_parecer if "Commite o parecer na branch revisada" in t]
        self.assertEqual(1, len(commite))
        self.assertIn("pare no commit e relate a cópia", commite[0])
        self.assertIn(RECEITA, commite[0])

    def test_tech_lead_para_no_commit(self):
        self._confere("tech-lead.md")

    def test_qa_engineer_para_no_commit(self):
        self._confere("qa-engineer.md")

    def test_security_engineer_para_no_commit(self):
        self._confere("security-engineer.md")

    def test_devops_engineer_para_no_commit(self):
        self._confere("devops-engineer.md")


if __name__ == "__main__":
    unittest.main()
