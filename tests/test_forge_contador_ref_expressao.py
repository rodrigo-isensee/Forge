"""bin/forge-contador: --ref expressão (develop~0, develop^0) com a develop local atrás nunca sai em silêncio.

CONTADOR-REF-EXPRESSAO-SEM-AVISO (v049 E1.3121): antes, rev-parse --symbolic-full-name dava vazio para a expressão,
a comparação com a origin/<ramo> não acontecia e o stderr só dizia a ref e o sha; agora diz que não a comparou.
--ref develop e --ref <sha> seguem como antes.
"""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_forge_contador import Base  # noqa: E402  (só a base, sem testes: nada roda duas vezes)

AVISO = ("forge-contador: aviso: --ref {ref} é expressão, não nome de ramo; não a comparei com a do origin: conte "
         "por --ref <ramo> ou sem --ref (a develop do origin agora)\n")


class RefExpressao(Base):
    def setUp(self):
        super().setUp()
        self.commit({".claude-plugin/plugin.json": json.dumps({"version": "0.1.0"}), "changelog.d/a.md": "a"})
        self.velha = self.git("rev-parse", "HEAD").stdout.strip()
        outra = self.dir / "outra"  # outra cópia integra dois itens; o fetch traz a origin/develop, a develop fica
        self.git("clone", "-q", str(self.raiz), str(outra), cwd=self.dir)
        for nome in ("b", "c"):
            (outra / "changelog.d" / f"{nome}.md").write_text(nome, encoding="utf-8")
            self.git("add", "-A", cwd=outra)
            self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", nome, cwd=outra)
        self.git("remote", "add", "origin", str(outra))
        self.git("fetch", "-q", "origin")

    def contou(self, ref):
        return f"forge-contador: contou --ref {ref} em {self.velha[:12]}\n"

    def test_expressao_com_a_develop_atras_diz_que_nao_comparou(self):
        # sonda do ataque (E1.3121): na base, rc=0, 1 de 20 e o stderr só com a linha "contou"
        for ref in ("develop~0", "develop^0", "develop@{0}"):
            with self.subTest(ref=ref):
                r = self.contador("--ref", ref)
                self.assertEqual((r.returncode, r.stdout), (0, "0.1.1: 1 de 20\n"), r.stderr)
                self.assertEqual(r.stderr, self.contou(ref) + AVISO.format(ref=ref))

    def test_nome_ambiguo_diz_que_nao_comparou(self):
        self.git("update-ref", "refs/tags/develop", self.velha)  # ramo e marca com o mesmo nome: o git não dá ramo
        r = self.contador("--ref", "develop")
        self.assertEqual((r.returncode, r.stdout), (0, "0.1.1: 1 de 20\n"), r.stderr)
        self.assertTrue(r.stderr.endswith(AVISO.format(ref="develop")), r.stderr)

    def test_sha_inteiro_curto_ou_maiusculo_segue_sem_aviso(self):
        for ref in (self.velha, self.velha[:7], self.velha[:10].upper()):
            with self.subTest(ref=ref):
                r = self.contador("--ref", ref)
                self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "0.1.1: 1 de 20\n", self.contou(ref)))

    def test_ramo_segue_com_o_aviso_de_atrasada(self):
        r = self.contador("--ref", "develop")
        self.assertEqual((r.returncode, r.stdout), (0, "0.1.1: 1 de 20\n"), r.stderr)
        self.assertIn("aviso: develop está 2 commit(s) atrás de refs/remotes/origin/develop", r.stderr)
        self.assertNotIn("expressão", r.stderr)

    def test_ref_inexistente_segue_erro(self):
        r = self.contador("--ref", "nao~0")
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertNotIn("contou", r.stderr)


if __name__ == "__main__":
    unittest.main()
