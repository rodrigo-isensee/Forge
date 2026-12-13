"""PARECER-NEUTRALIDADE-NO-ENVIO (v049 E1.1730, só reprodução): um parecer com termo de stack ou de projeto em docs/security/
ou docs/devops/ reprova no envio local (leve e curto), e não só no CI do PR? Cada teste roda o hook de verdade num
repositório descartável, com a config e o detector de neutralidade da árvore e termos fictícios (nunca um termo real).
Caso que o envio deixa passar deixa o teste vermelho com `PARECER-NEUTRALIDADE-NO-ENVIO: <caso> passou pelo envio local`."""
import hashlib
import json
import os
import shutil
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_pre_push_afetados as afetados  # noqa: E402
import test_pre_push_parecer_curto as curto  # noqa: E402

RAIZ = afetados.RAIZ
ZERO = afetados.ZERO
STACK = "use Zebrinha aqui\n"
PROJETO = "a Zebra do cliente\n"
LIMPO = "parecer sem termo algum\n"
TRECHO_STACK = "{}: stack no núcleo (\\bZebrinha\\b)"
TRECHO_PROJETO = "{}: termo de projeto"


def parecer(pasta, nome="parecer-x"):
    return "/".join(("docs", pasta, nome + ".md"))


class NeutralidadeNoEnvioDoParecer(afetados.Base):
    flock_falso = afetados.ChecagensBaratasAntesDaTrava.flock_falso
    segura_a_trava = afetados.ChecagensBaratasAntesDaTrava.segura_a_trava
    reprova_sem_esperar = afetados.ChecagensBaratasAntesDaTrava.reprova_sem_esperar

    def setUp(self):
        super().setUp()
        self.trava = self.run_dir / f"forge-suite-{os.getuid()}.lock"

    def config(self):
        """O desenho da config real: docs no núcleo; pareceres de review e QA ignorados (security e devops não)."""
        ignorar = ["/".join(("docs", p, "")) for p in ("adr", "reviews", "qa")]
        cfg = {"termos_proibidos_hash": [{"tipo": "palavra", "n": 5, "sha256": hashlib.sha256(b"zebra").hexdigest()}],
               "neutralidade_nucleo": {"pastas": ["docs", "bin"], "ignorar": ignorar,
                                       "termos": [r"\bZebrinha\b"], "excecoes": {}}}
        (self.repo / "tests" / "config.json").write_text(json.dumps(cfg))
        shutil.copy(RAIZ / "tests" / "neutralidade.py", self.repo / "tests" / "neutralidade.py")

    def passou(self, caso):
        self.fail(f"PARECER-NEUTRALIDADE-NO-ENVIO: {caso} passou pelo envio local")

    def deve_reprovar_leve(self, caso, caminho, texto, trecho, sem_termo=None):
        self.config()
        self.commit(caso, **{caminho: texto})
        codigo, _, erro = self.roda()
        if codigo == 0:
            self.passou(caso)
        self.reprova_sem_esperar(trecho.format(caminho))
        if sem_termo:
            self.assertNotIn(sem_termo, erro.lower())

    def test_1_parecer_de_seguranca_com_termo_de_stack_reprova_no_envio_leve(self):
        self.deve_reprovar_leve("seguranca com termo de stack", parecer("security"), STACK, TRECHO_STACK)

    def test_2_parecer_de_devops_com_termo_de_stack_reprova_no_envio_leve(self):
        self.deve_reprovar_leve("devops com termo de stack", parecer("devops"), STACK, TRECHO_STACK)

    def test_3_parecer_com_termo_de_projeto_reprova_no_envio_leve_sem_imprimir_o_termo(self):
        for pasta in ("security", "devops"):
            with self.subTest(pasta=pasta):
                self.setUp()
                self.deve_reprovar_leve(f"{pasta} com termo de projeto", parecer(pasta), PROJETO, TRECHO_PROJETO,
                                        sem_termo="zebra")

    def envio_curto(self, pasta, texto):
        """Origem com a prova do envio de código; o delta é só o parecer (o `so_parecer` do hook)."""
        self.config()
        codigo_sha = self.commit("codigo", bin__forge_sugerir="x = 2\n", tests__test_forge_py=curto.FORGE)  # as 4 classes curtas
        rc, _, erro = self.roda(codigo_sha, ZERO)
        self.assertEqual(rc, 0, erro)
        parecer_sha = self.commit("parecer", **{parecer(pasta): texto})
        return self.roda(parecer_sha, codigo_sha)

    def test_4_mesmo_conteudo_no_envio_curto_reprova(self):
        for pasta, texto in (("security", STACK), ("devops", STACK), ("security", PROJETO), ("devops", PROJETO)):
            with self.subTest(pasta=pasta, termo=texto.strip()):
                self.setUp()
                rc, _, erro = self.envio_curto(pasta, texto)
                if rc == 0:
                    self.passou(f"{pasta} com termo no envio curto")
                self.assertIn("neutralidade reprovada", erro)
                self.assertNotIn("zebra", erro.lower().replace("zebrinha", ""))

    def test_5_controles_ignorados_e_limpo_passam(self):
        self.config()
        self.commit("controles", **{parecer("qa"): STACK, parecer("rev" + "iews"): STACK,
                                    parecer("security", "limpo"): LIMPO, parecer("devops", "limpo"): LIMPO})
        codigo, _, erro = self.roda()
        self.assertEqual(codigo, 0, erro)
        self.assertNotIn("neutralidade reprovada", erro)

    def test_6_controle_o_parecer_limpo_e_curto_de_verdade(self):  # sem ele, o caso 4 poderia reprovar por outro motivo
        rc, _, erro = self.envio_curto("security", LIMPO)
        self.assertEqual(rc, 0, erro)
        self.assertIn("só acrescenta pareceres", erro)


if __name__ == "__main__":
    unittest.main()
