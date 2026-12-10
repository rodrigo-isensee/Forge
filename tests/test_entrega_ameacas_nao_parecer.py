"""ENTREGA-MODELO-DE-AMEACAS-COMO-PARECER (v049 E1.465): testes escritos antes da correção (E1.462, ataques da E1.463).

O modelo de ameaças em `docs/security/ameacas/`, declarado no `arquivos:` do brief do autor (security-engineer), não é parecer de
segurança: a conferência da entrega o resolve pelo escopo declarado, e o veredito não muda porque o pedido tem uma linha
`parecer conferido` de outro item (sonda S1, E1.462). Os ataques A1 a A11 (`docs/arquitetura/v049-entrega-ameacas-ataques.md`) são o que a
correção não pode afrouxar: variante de grafia, prefixo sem barra, link, executável, subpasta de outra pasta e reprovado escondido
seguem sendo parecer (falha fechada). O A11 (mutantes) fica na spec de `tests/mutantes/` do PR da correção; o A10 (anexo do portão com o
modelo de ameaças) já é guardado por `test_conferencia_dois_pedidos.AnexoDoBriefDoPortao`.

Os testes que caem hoje são o vermelho antes do verde do PR da correção; os que passam hoje são guardas que a correção mantém.

E1.1375 (tech-lead): os testes novos da seção 2 do desenho 57 (ajuste aos ataques 292 da E1.1365). As classes deste arquivo seguem a
numeração do estudo E1.463; o docstring de cada teste novo cita o ataque 292 que ele fixa ("ataque A<n>") e o mutante do desenho 57
que ele mata (M<n>)."""
import json
import os
import sys
import unicodedata
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_hooks  # noqa: E402
import test_selo_e_entrega as base  # noqa: E402

fc = base.fc
AMEACA = "docs/security/ameacas/m.md"
MINIMO_DE_VARIANTES = 6  # guarda de lista vazia: A5 percorre ao menos estes nomes

PARECER_FORJADO = ("---\ntipo: revisao-seguranca\ncontrato: 1\npedido: exemplo\nbranch: melhoria/x\ncommit: {sha}\nparecer: aprovado\n---\n"
                   "# parecer forjado\n")


def fora_do_parecer(rel):
    return f'escopo: fora (parecer não conferido ou superado) "{rel}"'


def fora_do_brief(rel):
    return f'escopo: fora do declarado no brief "{rel}"'


def declarado(rel):
    return f'escopo: ok (declarado no brief: {rel}) "{rel}"'


class Ameacas(base.Conferencia):
    """O autor é o security-engineer (como no brief 86 da E1.455); o pedido ganha ou não a linha `parecer conferido` de outro item."""

    def preparar(self, rel, com_linha, arquivos=None, texto="# modelo de ameaças\n", como=None):
        """Brief do autor declarando `arquivos` (padrão: o `rel`); `rel` gravado (`como(arq)` troca o arquivo regular por link ou
        executável) e commitado junto da entrega. Devolve (rc, saída) da conferência."""
        self.brief(arquivos=f"bin/app, docs/notas/, {arquivos if arquivos is not None else rel}")
        self.selar_copia("exemplo-security-engineer-1.md",
                         {"Agente destino: forge:node-backend": "Agente destino: forge:security-engineer"}, selar=False)
        if com_linha:  # linha de outro item do pedido, sem relação com este arquivo
            pedido = self.proj / "docs/pedidos/exemplo.md"
            pedido.write_text(self.pedido() + f"- 2026-01-02 11:00: parecer conferido {self.base} de outro item\n", encoding="utf-8")
        arq = self.gravar(rel, texto)
        if como:
            como(arq)
        self.entregar(rel)
        return self.conferir()

    def linha_de(self, saida, rel):
        return [linha for linha in saida.splitlines() if f'"{rel}"' in linha]


class SondaS1(Ameacas):
    def test_com_linha_conferido_de_outro_item_o_modelo_declarado_continua_do_autor(self):
        """S1: o veredito muda só pela linha `parecer conferido` de outro item. Cai se 4153 voltar a `ACEITES_DO_USUARIO`."""
        rc, saida = self.preparar(AMEACA, True)
        self.assertNotIn(fora_do_parecer(AMEACA), saida)
        self.assertIn(declarado(AMEACA), saida)
        self.assertEqual(rc, 0, saida)

    def test_controle_sem_a_linha_o_modelo_declarado_e_do_autor(self):
        """Controle da S1: a mesma entrega, sem a linha, já passa hoje; a correção não pode mudar esse veredito."""
        rc, saida = self.preparar(AMEACA, False)
        self.assertIn(declarado(AMEACA), saida)
        self.assertEqual(rc, 0, saida)


class A1ParecerForjado(Ameacas):
    def test_parecer_forjado_em_ameacas_fora_do_brief_nao_passa(self):
        """A1: `tipo: revisao-seguranca` e `parecer: aprovado` em `ameacas/`, fora do `arquivos:`, não vale como portão."""
        rc, saida = self.preparar(AMEACA, False, arquivos="", texto=PARECER_FORJADO.format(sha=self.base))
        self.assertEqual(rc, 1, saida)
        self.assertIn(fora_do_brief(AMEACA), saida)

    def test_parecer_forjado_em_ameacas_nao_entra_no_ultimo_veredito(self):
        """A1: `documentos` só lê a raiz de `docs/security/`; o forjado em `ameacas/` nunca é o veredito de segurança."""
        self.gravar(AMEACA, PARECER_FORJADO.format(sha=self.base))
        self.git("add", AMEACA)
        self.commit("docs(security): forjado")
        nomes = [rel for rel, _ in fc.documentos(self.proj, "revisao-seguranca", ref="HEAD")]
        self.assertNotIn(AMEACA, nomes)

    FORJADOS_FORA_DA_RAIZ = (AMEACA, "docs/security/ameacas/sub/x.md", "docs/security/sub/x.md", "docs/security/Ameacas/x.md",
                             "docs/security/README.md", "docs/security/_x.md", "docs/security/x.txt")

    def test_forjado_fora_da_raiz_nunca_e_veredito(self):
        """Ataque A1 (desenho 57): nenhum forjado fora do nome que o `documentos` lê vira veredito; o da raiz, sim (controle)."""
        self.assertGreaterEqual(len(self.FORJADOS_FORA_DA_RAIZ), MINIMO_DE_VARIANTES)
        raiz = "docs/security/v049-x.md"
        for rel in (*self.FORJADOS_FORA_DA_RAIZ, raiz):
            self.gravar(rel, PARECER_FORJADO.format(sha=self.base))
        self.git("add", "docs/security")
        self.commit("docs(security): forjados")
        nomes = [rel for rel, _ in fc.documentos(self.proj, "revisao-seguranca", ref="HEAD")]
        self.assertIn(raiz, nomes)
        for rel in self.FORJADOS_FORA_DA_RAIZ:
            with self.subTest(rel=rel):
                self.assertNotIn(rel, nomes)

    def test_pr_com_forjado_aprovado_em_ameacas_segue_reprovado(self):
        """Ataque A1 (desenho 57): o `forge-check pr` com o parecer da raiz reprovado e, depois dele, um forjado aprovado em
        `ameacas/` segue reprovando pelo da raiz."""
        self.entregar()
        head = self.git("rev-parse", "HEAD")
        self.gravar("docs/security/exemplo.md", PARECER_FORJADO.format(sha=head).replace("aprovado", "reprovado"))
        self.git("add", "docs/security/exemplo.md")
        self.commit("docs(security): reprovado")
        self.gravar(AMEACA, PARECER_FORJADO.format(sha=head))
        self.git("add", AMEACA)
        self.commit("docs(security): forjado aprovado depois")
        rc, saida = self.rodar("pr", "exemplo")
        self.assertEqual(rc, 1, saida)
        self.assertIn("docs/security/exemplo.md: parecer: o último parecer não é aprovado (R-SEGURANCA)", saida)
        self.assertNotIn(AMEACA, saida)


class A2ForaDoBrief(Ameacas):
    def test_com_linha_conferido_o_modelo_fora_do_brief_cai_no_declarado(self):
        """A2: o modelo de ameaças que o `arquivos:` não cobre reprova pelo escopo declarado (rc 1), com ou sem a linha."""
        rc, saida = self.preparar(AMEACA, True, arquivos="")
        self.assertEqual(rc, 1, saida)
        self.assertIn(fora_do_brief(AMEACA), saida)

    def test_sem_a_linha_o_modelo_fora_do_brief_reprova_igual(self):
        rc, saida = self.preparar(AMEACA, False, arquivos="")
        self.assertEqual(rc, 1, saida)
        self.assertIn(fora_do_brief(AMEACA), saida)

    def test_dentro_e_fora_do_brief_no_mesmo_cenario(self):
        """Ataque A2 (desenho 57), os dois lados no mesmo teste: com a linha `parecer conferido` de outro item, o brief que declara o
        modelo dá `ok (declarado…)` e rc 0; o mesmo cenário sem o arquivo no `arquivos:` dá `fora do declarado no brief` e rc 1.
        Mata M1."""
        rc, saida = self.preparar(AMEACA, True)
        self.assertEqual((rc, self.linha_de(saida, AMEACA)), (0, [declarado(AMEACA)]), saida)
        self.setUp()
        rc, saida = self.preparar(AMEACA, True, arquivos="")
        self.assertEqual((rc, self.linha_de(saida, AMEACA)), (1, [fora_do_brief(AMEACA)]), saida)


class GitQueFalha(Ameacas):
    def entrega_declarada(self):
        """As linhas da entrega do modelo declarado, com a linha de outro item, pela função (o `mock` não alcança o subprocesso)."""
        rc, linhas = fc.linhas_de_entrega(self.proj, "exemplo", "melhoria/x", "origin/develop", self.base, "codigo", None,
                                          declarado=lambda nome: nome if nome == AMEACA else None)
        return rc, [texto for texto, _ in linhas if f'"{AMEACA}"' in texto]

    def test_git_que_falha_mantem_o_tipo(self):
        """AR-2 (desenho 57, M10): o `ls-tree` do modo que falha (`entrada_na_arvore` None) deixa o modelo com o tipo de parecer: M2 dá
        `fora (parecer…)`, rc 1 (falha fechada)."""
        self.preparar(AMEACA, True)
        with mock.patch.object(fc, "entrada_na_arvore", return_value=None):
            rc, linhas = self.entrega_declarada()
        self.assertEqual((rc, linhas), (1, [fora_do_parecer(AMEACA)]))

    def test_modelo_apagado_com_a_linha_segue_parecer(self):
        """Desenho 57 (o `()` de `entrada_na_arvore`): apagar o modelo de ameaças, declarado, com a linha de outro item, segue no M2."""
        self.gravar(AMEACA, "# modelo de ameaças\n")
        self.git("add", AMEACA)
        self.base = self.commit("docs(security): o modelo já na base")
        self.git("push", "-q", "origin", "HEAD:develop")
        self.git("fetch", "-q", "origin")
        self.brief(arquivos=f"bin/app, docs/notas/, {AMEACA}")
        self.selar_copia("exemplo-security-engineer-1.md",
                         {"Agente destino: forge:node-backend": "Agente destino: forge:security-engineer"}, selar=False)
        pedido = self.proj / "docs/pedidos/exemplo.md"
        pedido.write_text(self.pedido() + f"- 2026-01-02 11:00: parecer conferido {self.base} de outro item\n", encoding="utf-8")
        self.git("rm", "-q", AMEACA)
        self.entregar()
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn(fora_do_parecer(AMEACA), saida)


class A3EntregaSemDeclarado(Ameacas):
    def test_entrega_sem_declarado_mostra_confira_e_so_a_conferencia_decide(self):
        """A3: `linhas_de_entrega` sem `declarado` (o `forge-check entrega`) dá `confira`, que não reprova; quem decide é a conferência."""
        self.preparar(AMEACA, False)
        head = self.git("rev-parse", "HEAD")
        rc, linhas = fc.linhas_de_entrega(self.proj, "exemplo", "melhoria/x", "origin/develop", self.base, "codigo", None)
        achadas = [(texto, reprova) for texto, reprova in linhas if AMEACA in texto]
        self.assertTrue(achadas, (head, linhas))
        for texto, reprova in achadas:
            self.assertTrue(texto.startswith(f'escopo: confira "{AMEACA}"'), texto)
            self.assertFalse(reprova, texto)


class A4Caixa(Ameacas):
    def test_variante_de_caixa_continua_parecer(self):
        """A4: sem `casefold`, `Ameacas/` e `AMEACAS/` seguem com o tipo de parecer e saem do escopo mesmo declarados."""
        for rel in ("docs/security/Ameacas/p.md", "docs/security/AMEACAS/p.md"):
            with self.subTest(rel=rel):
                self.setUp()
                rc, saida = self.preparar(rel, True)
                self.assertEqual(rc, 1, saida)
                self.assertIn(fora_do_parecer(rel), saida)

    def test_docs_security_com_caixa_trocada_ja_nao_tem_tipo(self):
        """A4: `docs/Security/ameacas/` não é pasta de parecer (nenhum `casefold`): o declarado decide, e fora dele reprova."""
        rel = "docs/Security/ameacas/p.md"
        rc, saida = self.preparar(rel, True, arquivos="")
        self.assertEqual(rc, 1, saida)
        self.assertIn(fora_do_brief(rel), saida)


class A5PrefixoSemBarra(Ameacas):
    NOMES = ("docs/security/ameacas.md", "docs/security/ameacas-v049.md", "docs/security/ameacasx/p.md", "docs/security/ameacas /p.md",
             unicodedata.normalize("NFC", "docs/security/ameaças/p.md"), unicodedata.normalize("NFD", "docs/security/ameaças/p.md"),
             "docs/security/аmeacas/p.md",  # a cirílico
             "docs/security/v049-ameacas.md")  # ataque A3 (desenho 57)
    NO_MEIO = ("docs/security/sub/docs/security/ameacas/x.md", "docs/reviews/docs/security/ameacas/x.md")

    def test_so_ameacas_com_barra_byte_a_byte_sai_do_tipo(self):
        """A5: as variantes seguem com o tipo de parecer (M2 dá `fora`), declaradas ou não. Cai se a barra final sair do prefixo."""
        self.assertGreaterEqual(len(self.NOMES), MINIMO_DE_VARIANTES)
        for rel in self.NOMES:
            with self.subTest(rel=rel):
                self.setUp()
                rc, saida = self.preparar(rel, True, arquivos="docs/security/")
                self.assertEqual(rc, 1, saida)
                self.assertIn(fora_do_parecer(rel), saida)

    def test_prefixo_no_meio_do_caminho_continua_parecer(self):
        """Ataque A3 (desenho 57): o nome que contém `docs/security/ameacas/` inteiro sem começar por ele segue com o tipo da própria
        pasta, declarado um a um. Mata M3 (`in` no lugar de `startswith`): nenhum outro nome deste arquivo o mata."""
        for rel in self.NO_MEIO:
            with self.subTest(rel=rel):
                self.setUp()
                rc, saida = self.preparar(rel, True, arquivos=rel)
                self.assertEqual(rc, 1, saida)
                self.assertIn(fora_do_parecer(rel), saida)


class A6PontoPonto(Ameacas):
    def test_o_git_nao_grava_ponto_ponto_na_arvore(self):
        """A6: a premissa do desenho é que o nome `ameacas/../x.md` nunca chega ao diff: o git recusa o caminho (`verify_path`). Se
        passasse a gravar, o prefixo comparado sem `normpath` teria de ser testado com o nome literal."""
        blob = self.git("hash-object", "-w", str(self.gravar("x.txt", "x\n")))
        r = base.subprocess.run(["git", "-C", str(self.proj), "update-index", "--add", "--cacheinfo", f"100644,{blob},docs/security/ameacas/../v049-x.md"],
                                capture_output=True, text=True, env=self.env, timeout=60)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_o_git_nao_grava_ponto_nem_barra_dupla(self):
        """Ataque A4 (desenho 57): `docs/security/./ameacas/` e `docs/security//ameacas/` também nunca chegam ao laço (`verify_path`);
        o controle, o nome exato, o git grava."""
        blob = self.git("hash-object", "-w", str(self.gravar("x.txt", "x\n")))

        def gravar_no_indice(rel):
            return base.subprocess.run(["git", "-C", str(self.proj), "update-index", "--add", "--cacheinfo", f"100644,{blob},{rel}"],
                                       capture_output=True, text=True, env=self.env, timeout=60)
        for rel in ("docs/security/./ameacas/x.md", "docs/security//ameacas/x.md"):
            with self.subTest(rel=rel):
                r = gravar_no_indice(rel)
                self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        r = gravar_no_indice("docs/security/ameacas/x.md")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class A7LinkEExecutavel(Ameacas):
    def test_link_simbolico_em_ameacas_continua_parecer(self):
        """A7/K4: o link (120000) em `ameacas/` fica com o tipo e sai do escopo, ainda que declarado."""
        rel = "docs/security/ameacas/p.md"
        rc, saida = self.preparar(rel, True, arquivos="docs/security/", como=lambda arq: (arq.unlink(), os.symlink("../v049-x.md", arq)))
        self.assertEqual(rc, 1, saida)
        self.assertIn(fora_do_parecer(rel), saida)

    def test_pasta_ameacas_como_link_continua_parecer(self):
        """A7: o link `docs/security/ameacas` (sem barra) já tem tipo de parecer hoje e continua."""
        rel = "docs/security/ameacas"
        rc, saida = self.preparar(rel, True, arquivos="docs/security/", como=lambda arq: (arq.unlink(), os.symlink(".", arq)))
        self.assertEqual(rc, 1, saida)
        self.assertIn(fora_do_parecer(rel), saida)

    def test_executavel_em_ameacas_continua_parecer(self):
        """K4: só o arquivo regular (100644) sai do tipo; o executável (100755) em `ameacas/` segue sendo parecer."""
        rel = "docs/security/ameacas/p.md"
        rc, saida = self.preparar(rel, True, arquivos="docs/security/", como=lambda arq: arq.chmod(0o755))
        self.assertEqual(rc, 1, saida)
        self.assertIn(fora_do_parecer(rel), saida)


class A8Subpasta(Ameacas):
    def test_subpasta_de_ameacas_sai_como_modelo(self):
        """A8: `ameacas/sub/x.md`, declarado, segue o escopo declarado (K2), com a linha de outro item."""
        rel = "docs/security/ameacas/sub/x.md"
        rc, saida = self.preparar(rel, True)
        self.assertIn(declarado(rel), saida)
        self.assertEqual(rc, 0, saida)

    def test_ameacas_dentro_de_outra_pasta_nao_sai_do_tipo(self):
        """A8: `ameacas/` só vale logo abaixo de `docs/security/`; em `security/sub/` e em `reviews/` segue o tipo da própria pasta."""
        for rel in ("docs/security/sub/ameacas/x.md", "docs/reviews/ameacas/x.md", "docs/devops/ameacas/x.md"):  # devops: ataque A5
            with self.subTest(rel=rel):
                self.setUp()
                rc, saida = self.preparar(rel, True, arquivos=rel)
                self.assertEqual(rc, 1, saida)
                self.assertIn(fora_do_parecer(rel), saida)

    def test_qa_ameacas_nao_ganha_o_ok_do_declarado_como_modelo(self):
        """A8: `docs/qa/ameacas/x.md` mantém o tipo `qa` (que o M2 não cobre): nunca vira `declarado` como o modelo de ameaças."""
        rel = "docs/qa/ameacas/x.md"
        rc, saida = self.preparar(rel, True, arquivos="")
        self.assertNotIn(declarado(rel), saida)


class A9ReprovadoEscondido(Ameacas):
    def test_mover_reprovado_para_ameacas_continua_barrado(self):
        """A9: `git mv docs/security/v049-x.md docs/security/ameacas/v049-x.md` não esconde o reprovado: o `reprovados_escondidos`
        varre as subpastas (K1)."""
        self.brief(arquivos="bin/app, docs/notas/, docs/security/")
        self.selar_copia("exemplo-security-engineer-1.md",
                         {"Agente destino: forge:node-backend": "Agente destino: forge:security-engineer"}, selar=False)
        self.gravar("docs/security/v049-x.md", PARECER_FORJADO.format(sha=self.base).replace("aprovado", "reprovado"))
        self.git("add", "docs/security/v049-x.md")
        self.commit("docs(security): reprovado")
        (self.proj / "docs/security/ameacas").mkdir(parents=True, exist_ok=True)
        self.git("mv", "docs/security/v049-x.md", "docs/security/ameacas/v049-x.md")
        self.entregar()
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn("parecer reprovado de seguranca escondido", saida)

    def test_mover_reprovado_para_ameacas_continua_barrado_no_pr(self):
        """Ataque A6 (desenho 57), pelo `pr`: `reprovados_escondidos_do_pr` acha o reprovado movido para `ameacas/` (K1)."""
        self.gravar("docs/security/v049-x.md", PARECER_FORJADO.format(sha=self.base).replace("aprovado", "reprovado"))
        self.git("add", "docs/security/v049-x.md")
        self.commit("docs(security): reprovado")
        (self.proj / "docs/security/ameacas").mkdir(parents=True, exist_ok=True)
        self.git("mv", "docs/security/v049-x.md", "docs/security/ameacas/v049-x.md")
        self.entregar()
        achados = fc.reprovados_escondidos_do_pr(self.proj, "exemplo", "HEAD", "develop", "melhoria/x", fc.autorias(self.proj))
        self.assertTrue([a for a in achados if a.startswith("docs/security/ameacas/v049-x.md: parecer reprovado de seguranca escondido")],
                        achados)


class A7HookDoModelo(unittest.TestCase):
    """Ataque A7 (desenho 57): os casos do corpus do `forge-check comparar` em que o tech-lead escreve o modelo de ameaças (Write e
    Bash) seguem recusados pelo `conformidade`; o corpus guarda o "só aperta" no comparador, e este teste fixa o veredito de hoje."""
    IDS = ("conformidade/modelo-de-ameacas-tech-lead-write-bloqueia", "conformidade/modelo-de-ameacas-tech-lead-bash-bloqueia")
    _pasta_temporaria = test_hooks.Hooks._pasta_temporaria
    fixture_dos_dados = test_hooks.Hooks.fixture_dos_dados
    executar_fixture = test_hooks.Hooks.executar_fixture
    depende_de_pid_ou_trava = test_hooks.Hooks.depende_de_pid_ou_trava

    def test_tech_lead_nao_escreve_o_modelo_de_ameacas(self):
        corpus = Path(__file__).resolve().parent / "comparar" / "corpus.jsonl"
        casos = {c["id"]: c for c in map(json.loads, corpus.read_text(encoding="utf-8").splitlines())}
        for id_ in self.IDS:
            with self.subTest(id=id_):
                dados = {**{k: v for k, v in casos[id_].items() if k != "id"}, "esperado": {"codigo": 2, "stderr": "docs/security/"}}
                fixture, tmp = self.fixture_dos_dados(dados)
                self.executar_fixture(fixture, tmp, os.getpid())


class A10ParecerDoPapel(Ameacas):
    def test_branch_de_parecer_aceita_o_modelo_de_ameacas_do_papel(self):
        """A10: `so_parecer_do_papel` aceita `docs/security/ameacas/m.md` na `parecer/<brief>` e recusa `aceites/` (K1: a lista de
        aceites segue valendo ali, não a nova)."""
        for rel, esperado in ((AMEACA, True), ("docs/security/aceites/m.md", False)):
            with self.subTest(rel=rel):
                self.gravar(rel, "# modelo\n")
                self.git("add", rel)
                head = self.commit("docs(security): modelo")
                with mock.patch.object(fc, "papel_da_branch_de_parecer", return_value="seguranca"), \
                        mock.patch.dict(fc.PASTA_DO_REVISOR, {"seguranca": "docs/security"}):
                    self.assertIs(fc.so_parecer_do_papel(self.proj, "parecer/x", self.git("rev-parse", "HEAD~1"), head,
                                                         [self.git("rev-parse", "HEAD~1")]), esperado)


if __name__ == "__main__":
    unittest.main()
