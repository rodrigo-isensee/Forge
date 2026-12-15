"""BRIEF-SONDA-ESCRITA (v0481 E45.53): a entrada da sonda que o `brief gerar --volta` copia do parecer cita um caminho
(`.git/hooks/...`, a cópia de teste da sonda) que não é arquivo a gravar: a sonda vai ao corpus de testes. O `brief` com
`Volta-de:` e `--ref` não lê esse caminho como escrita; qualquer outra linha do Entregar segue barrada, e a sonda alterada ou
sem par no parecer segue recusada.

E1.2383 (decisão do dono 15/12 16:32, opção A: não barrar o que está só citado): no brief de volta, a linha de sonda e a de achado
saem da escrita pelo formato, mesmo sem o parecer relido (sem --ref, ref ilegível, parecer de outro pedido, de outro repositório ou
com problema); a conferência da volta segue recusando a sonda sem par, e o brief sem `Volta-de:` segue barrado."""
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

    def test_sem_ref_a_sonda_citada_nao_barra_a_escrita(self):  # E1.2383: o parecer de outro repositório não se relê
        rc, saida = self.conferir(self.texto, ref=None)
        self.assertEqual(rc, 0, saida)
        self.assertNotIn(BARRADA, saida)

    def test_sem_volta_de_a_entrada_segue_barrada(self):  # só o brief de volta cita o parecer
        texto = "\n".join(l for l in self.texto.splitlines() if not l.startswith("Volta-de:")) + "\n"
        rc, saida = self.conferir(texto)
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


    def test_sonda_de_parecer_de_outro_pedido_segue_recusada_pela_volta(self):  # revisao-seguranca A1, sonda S1; E1.2383: não pela escrita
        entrada = "cópia com `.git/hooks/pre-push` executável"
        outro = self.REVIEW.replace("pedido: pedido-sintetico", "pedido: outro-pedido").format(
            c=self.c1[:7], p="reprovado", corpo=self.ACHADOS + f"\n## Sondas\n- S7 · {entrada} · espera: barrado · obtido: gravado\n")
        self.commitar({"docs/reviews/outro.md": outro}, "parecer de outro pedido")
        linha = f"- (sonda review {self.c1[:7]} S7) grave no corpus da branch: {entrada} · espera: barrado"
        rc, saida = self.conferir(self.texto.replace(self.linha, self.linha + "\n" + linha), "--parecer", "docs/reviews/outro.md")
        self.assertEqual(rc, 1, saida)
        self.assertNotIn('escrita: barrada ".git/hooks/pre-push"', saida)
        self.assertIn("volta: sonda S7 de review não está nos pareceres lidos", saida)

    def test_sonda_de_parecer_com_problema_segue_recusada_pela_volta(self):  # E1.2383: a volta recusa; a escrita, não
        self.parecer("reprovado", self.ACHADOS + "- A9 fora do formato\n" + f"\n## Sondas\n- S3 · {ENTRADA} · espera: hook não executado · obtido: executado\n")
        rc, saida = self.conferir(self.texto)
        self.assertEqual(rc, 1, saida)
        self.assertNotIn(BARRADA, saida)
        self.assertIn("volta: parecer docs/reviews/p1.md:", saida)
        self.assertIn("volta: sonda S3 de review não está nos pareceres lidos", saida)

    def test_ref_ilegivel_ou_parecer_fora_da_ref_segue_recusada_pela_volta(self):  # E1.2383: a volta recusa; a escrita, não
        casos = {"--ref sem commit": ((), "nada/aqui", "não é um commit"),
                 "--parecer fora da ref": (("--parecer", "docs/reviews/nao-existe.md"), "melhoria/x", "não está em")}
        for nome, (extra, ref, motivo) in casos.items():
            with self.subTest(nome):
                rc, saida = self.conferir(self.texto, *extra, ref=ref)
                self.assertEqual(rc, 1, saida)
                self.assertIn(motivo, saida)
                self.assertNotIn(BARRADA, saida)


A3_988 = ("o `status` atualiza o índice e roda o hook `post-index-change` do clone (`.git/hooks` ou `core.hooksPath`, ambos graváveis "
          "pelo agente no sandbox), fora do sandbox, sem fsmonitor nem filter: a recusa da `:251` não o pega (S3, S4).")
ACHADO_988 = f"## Achados\n- A3 (bloqueante) scripts/jarvis-forge:257 · {A3_988}\n"  # o texto do A3 da segurança no PR 988
BARRADA_HOOKS = 'escrita: barrada ".git/hooks"'
SEPARADOR = "## Achados\n- A3 (bloqueante) scripts/jarvis-forge:257 · a cópia grava o hook · em `.git/hooks` do clone\n"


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

    def com_separador(self):
        """O brief de volta do A3 com ` · ` no texto: pelo formato, o fim depois do separador fica (lido como a decisão)."""
        self.parecer("reprovado", SEPARADOR)
        rc, saida = self.gerar()
        self.assertEqual(rc, 0, saida)
        return self.preenchido(saida)

    def test_achado_conferido_com_separador_no_texto_sai_inteiro(self):  # a conferência pelo parecer antes do formato
        self.conferir_sem_barrar(self.com_separador())

    def test_achado_com_separador_sem_parecer_valido_mantem_o_fim(self):  # o de outro pedido ou com problema não se confere
        texto = self.com_separador()
        outro = self.REVIEW.replace("pedido: pedido-sintetico", "pedido: outro-pedido").format(c=self.c1[:7], p="reprovado", corpo=SEPARADOR)
        self.commitar({"docs/reviews/outro.md": outro}, "parecer de outro pedido")
        with self.subTest("outro pedido"):
            self.conferir_barrado(texto, "--parecer", "docs/reviews/outro.md")
        with self.subTest("com problema"):
            self.parecer("reprovado", SEPARADOR + "- A9 fora do formato\n")
            self.conferir_barrado(texto)

    def test_linha_comum_com_o_caminho_do_achado_segue_barrada(self):
        self.conferir_barrado(self.texto.replace(self.linha, self.linha + "\n- grave em `.git/hooks` da cópia"))

    def conferir_sem_barrar(self, texto, *extra, ref="melhoria/x", rc=0):  # E1.2383: o achado citado sai da escrita pelo formato
        obtido, saida = self.conferir(texto, *extra, ref=ref)
        self.assertEqual(obtido, rc, saida)
        self.assertNotIn(BARRADA_HOOKS, saida)
        return saida

    def test_achado_com_texto_alterado_nao_barra_a_escrita(self):
        self.conferir_sem_barrar(self.texto.replace(self.linha, self.linha.replace("graváveis", "gravados")))

    def test_sem_ref_o_achado_citado_nao_barra_a_escrita(self):
        self.conferir_sem_barrar(self.texto, ref=None)

    def test_sem_volta_de_o_achado_segue_barrado(self):
        self.conferir_barrado("\n".join(l for l in self.texto.splitlines() if not l.startswith("Volta-de:")) + "\n")

    def test_achado_de_parecer_de_outro_pedido_nao_barra_a_escrita(self):
        outro = self.REVIEW.replace("pedido: pedido-sintetico", "pedido: outro-pedido").format(c=self.c1[:7], p="reprovado", corpo=ACHADO_988)
        self.commitar({"docs/reviews/outro.md": outro}, "parecer de outro pedido")
        self.conferir_sem_barrar(self.texto, "--parecer", "docs/reviews/outro.md")

    def test_achado_de_parecer_com_problema_segue_recusado_pela_volta(self):
        self.parecer("reprovado", ACHADO_988 + "- A9 fora do formato\n")
        self.assertIn("volta: parecer docs/reviews/p1.md:", self.conferir_sem_barrar(self.texto, rc=1))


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


# E1.2383 (decisão do dono 15/12 16:32, opção A): as linhas do brief v049-tech-lead-1232 (volta E1.2380 do PR 1533), copiadas do
# parecer de outro repositório, que o selo barrava; a linha `- arquivos:` e a linha comum do Entregar seguem barradas.
LINHAS_1232 = (
    "- (sonda revisao-seguranca b384603 S1) grave no corpus da branch: parecer de review em c1 na raiz dos docs; no código, commit só de "
    "tests/test_app.py e depois docs/qa/p1.md aprovado com commit dele; `parecer delta docs/reviews/p1.md --repo <código>` · espera: no "
    'dominio: "tests/test_app.py"',
    "- (sonda revisao-seguranca b384603 S2) grave no corpus da branch: parecer de segurança riscos-aceitos em c1 sem aceite na raiz dos "
    "docs; no código, docs/security/aceites/p1.md com aceite: sim e commit: c1; `parecer delta docs/security/p1.md --repo <código>` · "
    "espera: revalida: sim (este parecer barrou)",
    "- (qa b384603 A1) No modo de dois repositórios `testes_do_qa` lê `docs/qa/` da raiz do código e não acha o QA: a dispensa de testes "
    "some e o review relê o teste do QA. Seguro, mas sem teste que o fixe nem linha no changelog; registrar ou ligar a dispensa à "
    "`--raiz` dos pareceres. [bin/forge-check:5043] · entra nesta volta",
)
CITADOS_1232 = ("docs/reviews/p1.md", "docs/security/p1.md", "docs/qa/")


class CitacaoDoPR1533(vv2.BriefDeVolta):
    def setUp(self):
        super().setUp()
        rc, saida = self.gerar()
        self.assertEqual(rc, 0, saida)
        self.texto = self.preenchido(saida)
        self.ancora = next(l for l in self.texto.splitlines() if l.startswith("- (review ") and " A1) " in l)

    def com(self, *linhas):
        return self.texto.replace(self.ancora, "\n".join((self.ancora,) + linhas))

    def test_linhas_citadas_do_brief_1232_nao_barram_a_escrita(self):  # sem --ref, como o parecer em outro repositório
        _, saida = self.conferir(self.com(*LINHAS_1232), ref=None)  # o sha b384603 do outro repositório reprova na citação, não aqui
        self.assertNotIn("escrita: barrada", saida)
        for caminho in CITADOS_1232:
            self.assertNotIn(f'escrita: barrada "{caminho}"', saida)

    def test_citacoes_do_brief_de_volta_tiram_so_o_texto_citado(self):
        modulo = vv2.carregar_forge_check()
        volta = "Volta-de: docs/briefs/x.md sha256 " + "0" * 64 + "\n"
        casos = {"sonda": ("- (sonda qa 0123456 S1) grave no corpus da branch: `docs/qa/p1.md` · espera: x", [], ["docs/qa/p1.md"]),
                 "achado": ("- (qa 0123456 A1) lê `docs/qa/` [bin/x:1]", [], ["docs/qa/"]),
                 "recomendado decidido": ("- (qa 0123456 A1) lê `docs/qa/` [bin/x:1] · entra em `docs/a/b`", ["docs/a/b"], ["docs/qa/", "docs/a/b"]),
                 "linha comum": ("- grave `docs/qa/p1.md`", ["docs/qa/p1.md"], ["docs/qa/p1.md"])}
        for nome, (linha, com_volta, sem_volta) in casos.items():
            with self.subTest(nome):
                secoes = {"Entregar": [linha]}
                for cabecalho, esperado in ((volta, com_volta), ("", sem_volta)):
                    citadas = modulo.citacoes_do_brief_de_volta(cabecalho, secoes, set())
                    self.assertEqual(modulo.caminhos_do_entregar(secoes, citadas), esperado)

    def test_arquivos_ou_linha_comum_com_pasta_de_parecer_segue_barrada(self):
        casos = {"- arquivos:": "- arquivos: src/app.txt, docs/qa/p1.md",
                 "linha comum": "- grave o parecer em `docs/qa/p1.md`",
                 "sonda fora do formato (sem sha)": "- (sonda revisao-seguranca S1) grave no corpus da branch: `docs/qa/p1.md` · espera: x"}
        for nome, linha in casos.items():
            with self.subTest(nome):
                rc, saida = self.conferir(self.com(*LINHAS_1232, linha), ref=None)
                self.assertEqual(rc, 1, saida)
                self.assertIn('escrita: barrada "docs/qa/p1.md"', saida)


for _nome in [n for n in dir(vv2.BriefDeVolta) if n.startswith("test_")]:  # os testes herdados já rodam no módulo deles
    setattr(SondaComCaminhoDeHook, _nome, None)
    setattr(AchadoComCaminhoDeHook, _nome, None)
    setattr(CitacaoDoPR1533, _nome, None)


if __name__ == "__main__":
    unittest.main()
