"""SELO-EJ34-SONDA-FALSO-POSITIVO (v048 E14.377): a sonda S1 do parecer de segurança do PR 1011 cita o caminho de exemplo
`{tmp}/home/.forge-contrib/wt/v1-tech-lead-fix-qa-engineer/...`, que a trava EJ 34 lia como worktree de outra branch e o
`brief selar` recusava. O brief com `Volta-de:` e `--ref` não lê esse caminho na linha de sonda ou de achado copiada de parecer
conferido do pedido; texto alterado, linha fora do achado, sem `--ref` ou sem `Volta-de:` seguem recusados."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_volta_por_delta as vv2  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

WT = "{tmp}/home/.forge-contrib/wt/v1-tech-lead-fix-qa-engineer"
S1_1011 = (f"Write em `{WT}/hooks/x.py` (clone com .git), agent_type forge:tech-lead, agent_id a1, cwd wt/v1-tech-lead")
A1 = f"a regex aceita `-<papel>` no meio do nome: a cópia `{WT}` é gravável pelo tech-lead (S1)."
SEGURANCA = ("---\ntipo: revisao-seguranca\ncontrato: 1\npedido: pedido-sintetico\nbranch: melhoria/x\ncommit: SHA7\nparecer: reprovado\n"
             "revisor: forge:security-engineer\ndata: 2026-11-29\n---\n# Parecer\n## Achados\n"
             f"- A1 (bloqueante) hooks/conformidade.py:4946 · {A1}\n\n## Sondas\n"
             f"- S1 · {S1_1011} · espera: recusa (2) · obtido: libera (0)\n")
EJ34 = 'cita a worktree "v1-tech-lead-fix-qa-engineer", de outra branch (EJ 34)'


class SondaComWorktreeDeExemplo(vv2.BriefDeVolta):
    def setUp(self):
        super().setUp()
        self.commitar({"docs/security/s1.md": SEGURANCA.replace("SHA7", self.c1[:7])}, "parecer de segurança")
        rc, saida = self.gerar()
        self.assertEqual(rc, 0, saida)
        self.texto = self.preenchido(saida)
        self.sonda = next(l for l in self.texto.splitlines() if l.startswith("- (sonda revisao-seguranca "))
        self.achado = next(l for l in self.texto.splitlines() if l.startswith("- (revisao-seguranca ") and " A1) " in l)
        self.assertIn(S1_1011, self.sonda)

    def recusado(self, texto, *extra, ref="melhoria/x"):
        rc, saida = self.conferir(texto, *extra, ref=ref)
        self.assertEqual(rc, 1, saida)
        self.assertIn(EJ34, saida)

    def test_volta_com_a_sonda_e_o_achado_do_parecer_sela(self):  # vermelho na base: o EJ 34 recusava a sonda S1 do PR 1011
        rc, saida = self.conferir(self.texto)
        self.assertEqual(rc, 0, saida)
        self.assertNotIn("EJ 34", saida)

    def test_sonda_ou_achado_com_texto_alterado_segue_recusado(self):
        casos = {"sonda": (self.sonda, self.sonda.replace("agent_id a1", "agent_id a2")),
                 "achado": (self.achado, self.achado.replace("gravável", "gravada"))}
        for nome, (de, para) in casos.items():
            with self.subTest(nome):
                self.recusado(self.texto.replace(de, para))

    def test_worktree_fora_da_linha_de_achado_ou_sonda_segue_recusada(self):
        self.recusado(self.texto.replace(self.sonda, self.sonda + f"\n- rode em `{WT}`"))

    def test_sem_ref_ou_sem_volta_de_segue_recusado(self):
        sem_volta = "\n".join(l for l in self.texto.splitlines() if not l.startswith("Volta-de:")) + "\n"
        for nome, (texto, ref) in {"sem --ref": (self.texto, None), "sem Volta-de": (sem_volta, "melhoria/x")}.items():
            with self.subTest(nome):
                self.recusado(texto, ref=ref)

    def test_parecer_fora_da_ref_segue_recusado(self):  # erro de leitura da --ref: nenhuma citação conferida
        self.recusado(self.texto, "--parecer", "docs/security/nao-existe.md")


class AchadoSemSonda(vv2.BriefDeVolta):  # o achado sozinho: o parecer de outro pedido ou com problema não o isenta do EJ 34
    recusado = SondaComWorktreeDeExemplo.recusado

    def setUp(self):
        super().setUp()
        self.corpo = SEGURANCA.split("\n\n## Sondas")[0] + "\n"
        self.commitar({"docs/security/s1.md": self.corpo.replace("SHA7", self.c1[:7])}, "parecer de segurança")
        rc, saida = self.gerar()
        self.assertEqual(rc, 0, saida)
        self.texto = self.preenchido(saida)

    def test_volta_com_o_achado_do_parecer_nao_cai_no_ej34(self):
        self.assertNotIn("EJ 34", self.conferir(self.texto)[1])

    def test_achado_de_parecer_de_outro_pedido_ou_com_problema_segue_recusado(self):
        casos = {"outro pedido": ("docs/security/outro.md", self.corpo.replace("pedido: pedido-sintetico", "pedido: outro-pedido")),
                 "com problema": ("docs/security/s1.md", self.corpo + "- A9 fora do formato\n")}
        for nome, (rel, corpo) in casos.items():
            with self.subTest(nome):
                self.commitar({rel: corpo.replace("SHA7", self.c1[:7])}, nome)
                self.recusado(self.texto, *(("--parecer", rel) if rel.endswith("outro.md") else ()))


A2_1003 = ("`--brief` lê qualquer caminho, sem exigir `docs/briefs` nem conferir o selo (`selo_do_brief` do forge-check): o autor passa "
           "um brief próprio com `arquivos: *` e a guarda aprova. Prender ao diretório dos briefs ou ao selo.")  # A2 da segurança, PR 1003
A1_1003 = ("- A1 (bloqueante) bin/forge-abrir-pr:155 · `diff --name-only` com renomeação lista só o destino: `git mv fora.py bin/fora.py` "
           "(fora.py fora da linha arquivos:) sai 0 e abre o PR; o `git rm` do mesmo arquivo sai 1. Corrigir com `--no-renames` e teste de "
           "renomeação.")  # o parecer reprovado traz o bloqueante ao lado do recomendado
ENTRA = " · entra (recomendado junto na volta, ordem do dono)"  # a decisão do Jarvis no brief de volta do PR 1003
BARRADA_BRIEFS = 'escrita: barrada "docs/briefs"'
CABECALHO = SEGURANCA.split("## Achados")[0]


class RecomendadoComCaminhoDeBriefs(vv2.BriefDeVolta):  # SELO-ESCRITA-RECOMENDADO: o A2 do parecer de segurança do PR 1003
    def setUp(self):
        super().setUp()
        corpo = f"## Achados\n{A1_1003}\n- A2 (recomendado) bin/forge-abrir-pr:135 · {A2_1003}\n"
        self.commitar({"docs/security/s1.md": CABECALHO.replace("SHA7", self.c1[:7]) + corpo}, "parecer de segurança")
        rc, saida = self.gerar()
        self.assertEqual(rc, 0, saida)
        texto = saida.replace(" · PREENCHER: entra ou corta", ENTRA)
        self.texto = "\n".join(l for l in texto.splitlines() if "PREENCHER" not in l) + "\n"
        self.linha = next(l for l in self.texto.splitlines() if l.startswith("- (revisao-seguranca ") and " A2) " in l)
        self.assertTrue(self.linha.endswith(f"{A2_1003} [bin/forge-abrir-pr:135]{ENTRA}"), self.linha)

    def barrado(self, texto):
        rc, saida = self.conferir(texto)
        self.assertEqual(rc, 1, saida)
        self.assertIn(BARRADA_BRIEFS, saida)

    def test_volta_com_o_recomendado_decidido_nao_barra_a_escrita(self):  # vermelho na base: barrava `docs/briefs` do A2
        rc, saida = self.conferir(self.texto)
        self.assertEqual(rc, 0, saida)
        self.assertNotIn(BARRADA_BRIEFS, saida)

    def test_recomendado_com_caminho_na_decisao_segue_barrado(self):
        self.barrado(self.texto.replace(self.linha, self.linha + " em `docs/briefs`"))

    def test_recomendado_com_texto_alterado_ou_sem_separador_nao_barra(self):  # BRIEF-SONDA-ESCRITA-FALSA: citado, conferido ou não
        for nome, para in {"texto": self.linha.replace("qualquer caminho", "todo caminho"), "sem o separador": self.linha.replace(ENTRA, " entra")}.items():
            with self.subTest(nome):
                self.assertNotIn(BARRADA_BRIEFS, self.conferir(self.texto.replace(self.linha, para))[1])

    def test_caminho_fora_da_linha_do_achado_segue_barrado(self):
        self.barrado(self.texto.replace(self.linha, self.linha + "\n- grave em `docs/briefs`"))


A1_1015 = ("o filtro de \"mesma base\" lê `.pull_requests[].base.sha` do run anterior, mas a API devolve o estado atual do PR, não a "
           "base do run: com a develop avançada (merge sem exigir branch atualizada), um envio só de docs reaproveita o verde de outra base (S1).")
S1_1015 = ("- S1 · `gh api repos/<repo>/actions/runs/46264002128 --jq '{head_sha,prs:[.pull_requests[]|{base:.base.sha,head:.head.sha}]}'` "
           "· espera: head e base do PR no momento do run (head 4be9d81f) · obtido: head_sha 4be9d81f, mas pull_requests.head f9c2ad77 e "
           "base e4e7db5b, o head e a base atuais do PR #1013")  # a sonda S1 da segurança no PR 1015, literal
SHA_1015 = "citação: sha 4be9d81 não existe"


class SondaComShaDeOutroPr(vv2.BriefDeVolta):  # SELO-SHA-SONDA: a sonda S1 do parecer de segurança do PR 1015
    def setUp(self):
        super().setUp()
        corpo = f"## Achados\n- A1 (bloqueante) .github/workflows/ci.yml:278 · {A1_1015}\n\n## Sondas\n{S1_1015}\n"
        self.commitar({"docs/security/s1.md": CABECALHO.replace("SHA7", self.c1[:7]) + corpo}, "parecer de segurança")
        rc, saida = self.gerar()
        self.assertEqual(rc, 0, saida)
        self.texto = self.preenchido(saida)
        self.sonda = next(l for l in self.texto.splitlines() if l.startswith("- (sonda revisao-seguranca "))
        self.assertIn("(head 4be9d81f)", self.sonda)

    def recusado(self, texto, ref="melhoria/x"):
        rc, saida = self.conferir(texto, ref=ref)
        self.assertEqual(rc, 1, saida)
        self.assertIn(SHA_1015, saida)

    def test_volta_com_a_sonda_do_parecer_nao_confere_o_sha_citado(self):  # vermelho na base: recusava o head do run de outro PR
        rc, saida = self.conferir(self.texto)
        self.assertEqual(rc, 0, saida)
        self.assertNotIn("citação: sha", saida)

    def test_sonda_com_espera_alterada_segue_conferida(self):
        self.recusado(self.texto.replace(self.sonda, self.sonda.replace("no momento do run", "na hora do run")))

    def test_sha_fora_da_linha_ou_sem_ref_segue_conferido(self):
        self.recusado(self.texto.replace(self.sonda, self.sonda + "\n- compare com o head 4be9d81f"))
        self.recusado(self.texto, ref=None)

    def test_sonda_de_parecer_de_outro_pedido_segue_conferida(self):
        outro = (CABECALHO.replace("pedido: pedido-sintetico", "pedido: outro-pedido").replace("SHA7", self.c1[:7])
                 + f"## Achados\n- A1 (bloqueante) .github/workflows/ci.yml:278 · {A1_1015}\n\n## Sondas\n{S1_1015}\n")
        self.commitar({"docs/security/outro.md": outro}, "parecer de outro pedido")
        rc, saida = self.conferir(self.texto, "--parecer", "docs/security/outro.md")
        self.assertEqual(rc, 1, saida)
        self.assertIn(SHA_1015, saida)

    def test_sha_no_achado_conferido_nao_e_lido_e_o_alterado_segue_lido(self):
        modulo = vv2.carregar_forge_check()
        linha = "- (revisao-seguranca 0123456 A1) visto no head 4be9d81f [x.py:1] · entra"
        conferidos = {("revisao-seguranca", "A1", "visto no head 4be9d81f [x.py:1]")}
        self.assertEqual(modulo.sem_citacao_conferida(linha, conferidos), "- (revisao-seguranca 0123456 A1)  · entra")
        for nome, outra in {"texto": linha.replace("visto", "lido"), "id": linha.replace(" A1)", " A2)")}.items():
            with self.subTest(nome):
                self.assertIn("4be9d81f", modulo.sem_citacao_conferida(outra, conferidos))


for _nome in [n for n in dir(vv2.BriefDeVolta) if n.startswith("test_")]:  # os testes herdados já rodam no módulo deles
    setattr(SondaComWorktreeDeExemplo, _nome, None)
    setattr(AchadoSemSonda, _nome, None)
    setattr(RecomendadoComCaminhoDeBriefs, _nome, None)
    setattr(SondaComShaDeOutroPr, _nome, None)


if __name__ == "__main__":
    unittest.main()
