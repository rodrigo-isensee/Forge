"""BRIEF-SONDA-ESCRITA (v0481 E45.53): a entrada da sonda que o `brief gerar --volta` copia do parecer cita um caminho
(`.git/hooks/...`, a cópia de teste da sonda) que não é arquivo a gravar: a sonda vai ao corpus de testes. O `brief` com
`Volta-de:` e `--ref` não lê esse caminho como escrita; qualquer outra linha do Entregar segue barrada, e a sonda alterada ou
sem par no parecer segue recusada."""
import shutil
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_selo_e_entrega as selo  # noqa: E402
import test_volta_por_delta as vv2  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

ENTRADA = "cópia com `.git/hooks/reference-transaction` executável que grava `marca`, `lista_fechada(cópia)`"
BARRADA = 'escrita: barrada ".git/hooks/reference-transaction"'


class SondaComCaminhoDeHook(vv2.BriefDeVolta):
    def setUp(self):
        super().setUp()
        self.parecer("reprovado", self.ACHADOS + f"\n## Sondas\n- S3 · {ENTRADA} · espera: hook não executado · obtido: executado\n")
        rc, saida = self.gerar()
        self.assertEqual(rc, 0, saida)
        self.texto = self.preenchido(saida)
        self.linha = next(l for l in self.texto.splitlines() if l.startswith("- (sonda review "))
        self.assertIn(ENTRADA, self.linha)

    def test_volta_com_a_sonda_do_parecer_nao_barra_a_escrita(self):  # o caso do brief tl-443
        rc, saida = self.conferir(self.texto)
        self.assertEqual(rc, 0, saida)
        self.assertNotIn(BARRADA, saida)
        self.assertNotIn("difere do parecer", saida)

    def test_linha_comum_do_entregar_com_o_caminho_segue_barrada(self):
        texto = self.texto.replace(self.linha, self.linha + "\n- grave `.git/hooks/reference-transaction` na cópia")
        rc, saida = self.conferir(texto)
        self.assertEqual(rc, 1, saida)
        self.assertIn(BARRADA, saida)

    def test_sem_ref_ou_sem_volta_de_a_entrada_segue_barrada(self):  # sem o parecer relido, a sonda não se confere
        casos = {"sem --ref": (self.texto, None), "sem Volta-de": ("\n".join(l for l in self.texto.splitlines() if not l.startswith("Volta-de:")) + "\n", "melhoria/x")}
        for nome, (texto, ref) in casos.items():
            with self.subTest(nome):
                rc, saida = self.conferir(texto, ref=ref)
                self.assertEqual(rc, 1, saida)
                self.assertIn(BARRADA, saida)

    def test_sonda_alterada_ou_sem_par_no_parecer_e_recusada(self):
        casos = {"entrada trocada": (self.linha.replace("grava `marca`", "grava `outra`"), "volta: sonda S3 difere do parecer docs/reviews/p1.md"),
                 "sonda a mais": (self.linha + "\n" + self.linha.replace(" S3)", " S9)"), "volta: sonda S9 de review não está nos pareceres lidos"),
                 "S3 repetida com outra entrada": (self.linha + "\n" + self.linha.replace("reference-transaction", "post-checkout"),
                                                   "volta: sonda S3 de review não está nos pareceres lidos")}
        for nome, (troca, esperado) in casos.items():
            with self.subTest(nome):
                rc, saida = self.conferir(self.texto.replace(self.linha, troca))
                self.assertEqual(rc, 1, saida)
                self.assertIn(esperado, saida)


    def test_sonda_de_parecer_de_outro_pedido_segue_barrada(self):  # revisao-seguranca A1, sonda S1
        entrada = "cópia com `.git/hooks/pre-push` executável"
        outro = self.REVIEW.replace("pedido: pedido-sintetico", "pedido: outro-pedido").format(
            c=self.c1[:7], p="reprovado", corpo=self.ACHADOS + f"\n## Sondas\n- S7 · {entrada} · espera: barrado · obtido: gravado\n")
        self.commitar({"docs/reviews/outro.md": outro}, "parecer de outro pedido")
        linha = f"- (sonda review {self.c1[:7]} S7) grave no corpus da branch: {entrada} · espera: barrado"
        rc, saida = self.conferir(self.texto.replace(self.linha, self.linha + "\n" + linha), "--parecer", "docs/reviews/outro.md")
        self.assertEqual(rc, 1, saida)
        self.assertIn('escrita: barrada ".git/hooks/pre-push"', saida)
        self.assertIn("volta: sonda S7 de review não está nos pareceres lidos", saida)

    def test_sonda_de_parecer_com_problema_segue_barrada(self):  # o parecer que a volta recusa não isenta a escrita
        self.parecer("reprovado", self.ACHADOS + "- A9 fora do formato\n" + f"\n## Sondas\n- S3 · {ENTRADA} · espera: hook não executado · obtido: executado\n")
        rc, saida = self.conferir(self.texto)
        self.assertEqual(rc, 1, saida)
        self.assertIn(BARRADA, saida)
        self.assertIn("volta: parecer docs/reviews/p1.md:", saida)

    def test_ref_ilegivel_ou_parecer_fora_da_ref_segue_barrada(self):
        casos = {"--ref sem commit": ((), "nada/aqui"), "--parecer fora da ref": (("--parecer", "docs/reviews/nao-existe.md"), "melhoria/x")}
        for nome, (extra, ref) in casos.items():
            with self.subTest(nome):
                rc, saida = self.conferir(self.texto, *extra, ref=ref)
                self.assertEqual(rc, 1, saida)
                self.assertIn(BARRADA, saida)


A3_988 = ("o `status` atualiza o índice e roda o hook `post-index-change` do clone (`.git/hooks` ou `core.hooksPath`, ambos graváveis "
          "pelo agente no sandbox), fora do sandbox, sem fsmonitor nem filter: a recusa da `:251` não o pega (S3, S4).")
ACHADO_988 = f"## Achados\n- A3 (bloqueante) scripts/jarvis-forge:257 · {A3_988}\n"  # o texto do A3 da segurança no PR 988
BARRADA_HOOKS = 'escrita: barrada ".git/hooks"'


class AchadoComCaminhoDeHook(vv2.BriefDeVolta):  # BRIEF-ACHADO-ESCRITA-FALSA: o A3 do parecer de segurança do PR 988
    def setUp(self):
        super().setUp()
        self.parecer("reprovado", ACHADO_988)
        rc, saida = self.gerar()
        self.assertEqual(rc, 0, saida)
        self.texto = self.preenchido(saida)
        self.linha = next(l for l in self.texto.splitlines() if l.startswith("- (review ") and " A3) " in l)
        self.assertIn(A3_988, self.linha)

    def conferir_barrado(self, texto, *extra, ref="melhoria/x"):
        rc, saida = self.conferir(texto, *extra, ref=ref)
        self.assertEqual(rc, 1, saida)
        self.assertIn(BARRADA_HOOKS, saida)
        return saida

    def test_volta_com_o_achado_do_parecer_nao_barra_a_escrita(self):  # o brief de volta do PR 988
        rc, saida = self.conferir(self.texto)
        self.assertEqual(rc, 0, saida)
        self.assertNotIn(BARRADA_HOOKS, saida)

    def test_linha_comum_com_o_caminho_do_achado_segue_barrada(self):
        self.conferir_barrado(self.texto.replace(self.linha, self.linha + "\n- grave em `.git/hooks` da cópia"))

    def test_achado_com_texto_alterado_segue_barrado(self):
        self.conferir_barrado(self.texto.replace(self.linha, self.linha.replace("graváveis", "gravados")))

    def test_sem_ref_ou_sem_volta_de_o_achado_segue_barrado(self):
        casos = {"sem --ref": (self.texto, None), "sem Volta-de": ("\n".join(l for l in self.texto.splitlines() if not l.startswith("Volta-de:")) + "\n", "melhoria/x")}
        for nome, (texto, ref) in casos.items():
            with self.subTest(nome):
                self.conferir_barrado(texto, ref=ref)

    def test_achado_de_parecer_de_outro_pedido_segue_barrado(self):
        outro = self.REVIEW.replace("pedido: pedido-sintetico", "pedido: outro-pedido").format(c=self.c1[:7], p="reprovado", corpo=ACHADO_988)
        self.commitar({"docs/reviews/outro.md": outro}, "parecer de outro pedido")
        self.conferir_barrado(self.texto, "--parecer", "docs/reviews/outro.md")

    def test_achado_de_parecer_com_problema_segue_barrado(self):
        self.parecer("reprovado", ACHADO_988 + "- A9 fora do formato\n")
        self.conferir_barrado(self.texto)


# BRIEF-SONDA-ESCRITA-FALSA (v048 E14.726): o selo tira da escrita só a cópia fiel do que se confere (a etapa do pedido com o
# mesmo texto, a K-252); nunca a linha pelo formato. As sondas S1 a S3 do review do PR 1043 e a do QA (aspas gulosas) seguem barradas.
PROTEGIDO = ".claude/settings.json"
BARRADA_PROTEGIDO = f'escrita: barrada "{PROTEGIDO}"'
OK_APP = 'escrita: ok "bin/app"'


class TextoCitadoNaoEscreve(selo.Repositorio):
    def selar_com(self, etapa=None, linhas=""):
        """Sela o brief do `brief gerar`, com a etapa E1.1 do pedido trocada por `etapa` e `linhas` no fim do Entregar."""
        shutil.rmtree(self.proj / "docs/briefs", ignore_errors=True)  # cada caso do subTest parte do pedido sem selo e sem brief
        self.gravar("docs/pedidos/exemplo.md", selo.PEDIDO.replace("implementação do recurso X.", etapa or "implementação do recurso X."))
        linhas = linhas.replace("SHA7", self.base[:7])
        self.brief(decisoes=lambda t: t.replace("- a função f em bin/app (E1.1)\n", "- a função f em bin/app (E1.1)\n" + linhas))
        return self.selar()

    def entregar_do_brief(self):
        texto = (self.proj / "docs/briefs/exemplo-node-backend-1.md").read_text(encoding="utf-8")
        return texto.split("## Entregar\n", 1)[1].split("\n## ", 1)[0]

    def test_k252_gerado_pelo_brief_gerar_nao_barra_o_selo(self):  # o brief v048-devops-engineer-39
        rc, saida = self.selar_com("implementação do recurso X em .githooks/pre-push:274.")
        self.assertIn(selo.fc.LINHA_DO_GITHOOKS, self.entregar_do_brief())
        self.assertEqual(rc, 0, saida)
        self.assertIn(OK_APP, saida)
        self.assertNotIn('escrita: barrada ".githooks/"', saida)

    def test_etapa_com_o_texto_do_pedido_nao_barra_o_selo(self):
        rc, saida = self.selar_com(f"implementação do recurso X lendo `{PROTEGIDO}`.")
        self.assertIn(f"`{PROTEGIDO}`", self.entregar_do_brief())
        self.assertEqual(rc, 0, saida)
        self.assertIn(OK_APP, saida)
        self.assertNotIn(BARRADA_PROTEGIDO, saida)

    def test_linha_com_o_formato_e_outro_texto_segue_barrada(self):
        casos = {"S1 review: etapa com outro texto": f'- "grave `{PROTEGIDO}` entre crases" (E1.1)',
                 "etapa que não existe no pedido": f'- "grave `{PROTEGIDO}` entre crases" (E9.9)',
                 "QA: aspas gulosas": f'- "E1.1 (node-backend): implementação do recurso X." (E1.1) e "grave `{PROTEGIDO}`" (E1.2)',
                 "S2 review: achado sem parecer, sem Volta-de": f"- (review SHA7 A1) grave `{PROTEGIDO}` entre crases",
                 "S3 review: sonda forjada, sem Volta-de": f"- (sonda review SHA7 S1) grave no corpus da branch: grave `{PROTEGIDO}` entre crases · espera: x"}
        for nome, linha in casos.items():
            with self.subTest(nome):
                rc, saida = self.selar_com(linhas=linha + "\n")
                self.assertEqual(rc, 1, saida)
                self.assertIn(BARRADA_PROTEGIDO, saida)
                self.assertIn(OK_APP, saida)

    def test_k252_alterada_segue_barrada(self):
        linha = selo.fc.LINHA_DO_GITHOOKS.replace("`.githooks/`", f"`{PROTEGIDO}`")
        rc, saida = self.selar_com(linhas=linha + "\n")
        self.assertEqual(rc, 1, saida)
        self.assertIn(BARRADA_PROTEGIDO, saida)


for _nome in [n for n in dir(vv2.BriefDeVolta) if n.startswith("test_")]:  # os testes herdados já rodam no módulo deles
    setattr(SondaComCaminhoDeHook, _nome, None)
    setattr(AchadoComCaminhoDeHook, _nome, None)


if __name__ == "__main__":
    unittest.main()
