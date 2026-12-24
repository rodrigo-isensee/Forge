"""FORGE-CHECK-GIT-EM-LOTE (v048 E14.1499): `desde_valido` e `base_sha_como_desde` (bin/forge-check) perguntam ao git pelo trabalho
da branch num `rev-list <head> --not <base>` só (`trabalho_da_branch`), não 3 a 4 processos por linha do `## Histórico`. A escolha
segue a mesma: a linha ancestral do head e fora da base; a base que não resolve não tira nada; o head que não resolve e o git que
falha dão o conjunto vazio (falha fechada). A mesma leitura serve ao `conferidos_fora_da_ref` e ao `conferida_da_branch` (v052)."""
import os
import subprocess
import sys
import tempfile
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_manutencao  # noqa: E402

AQUI = Path(__file__).resolve().parent
fc = SourceFileLoader("forge_check_git_em_lote", str(AQUI.parent / "bin" / "forge-check")).load_module()

FALTA = "f" * 40  # sha40 que não existe no repositório


class Repositorio(unittest.TestCase):
    """base: b0 <- b1 (Base-sha) <- c1 <- c2 <- c3 (head); o `origin/develop` fica em b1."""
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.git("init", "-q", "-b", "develop")
        self.b0, self.b1 = self.commit("b0"), self.commit("b1")
        self.c1, self.c2, self.c3 = self.commit("c1"), self.commit("c2"), self.commit("c3")

    def git(self, *args):
        env = sem_manutencao({k: v for k, v in os.environ.items() if not k.startswith("GIT_")})
        r = subprocess.run(["git", "-C", str(self.dir), "-c", "user.name=t", "-c", "user.email=t@t",
                            "-c", "commit.gpgsign=false", *args], capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def commit(self, msg):
        self.git("commit", "-q", "--allow-empty", "-m", msg)
        return self.git("rev-parse", "HEAD")

    @staticmethod
    def historico(*shas):
        return "## Histórico\n" + "".join(f"- 2026-12-03 10:0{n}: entrega conferida {s}\n" for n, s in enumerate(shas))

    def parecer(self, nome, branch="melhoria/x"):
        """Commita `docs/reviews/<nome>.md` com o frontmatter da `branch` e devolve o sha."""
        arquivo = self.dir / "docs" / "reviews" / f"{nome}.md"
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        arquivo.write_text(f"---\ntipo: review\nbranch: {branch}\n---\n", encoding="utf-8")
        self.git("add", "--", str(arquivo))
        return self.commit(f"docs: parecer {nome}")

    @staticmethod
    def pareceres(*shas):
        return "## Histórico\n" + "".join(f"- 2026-12-24 10:{n:02d}: parecer conferido {s}\n" for n, s in enumerate(shas))

    def contar(self, falhar=None, parcial=None):
        """Grava os subcomandos do git; `falhar` (o subcomando) devolve 128 com uma saída parcial, sem rodar o git."""
        feitas, original = [], fc.git

        def git(raiz, *args, **kw):
            feitas.append(args)
            return (128, parcial or self.c2) if falhar and args[0] == falhar else original(raiz, *args, **kw)
        troca = mock.patch.object(fc, "git", git)
        troca.start()
        self.addCleanup(troca.stop)
        return feitas


class GitEmLote(Repositorio):
    def test_a_ultima_linha_da_branch_vale_e_a_da_base_nao(self):
        texto = self.historico(self.c1, self.c2, self.b0, FALTA)
        self.assertEqual(fc.desde_valido(self.dir, texto, self.c3, self.b1), (self.c2, "conferida"))

    def test_processos_do_git_nao_crescem_com_as_linhas(self):
        feitas = self.contar()
        texto = self.historico(*([self.b0] * 40), self.c1, *([FALTA] * 40))
        self.assertEqual(fc.desde_valido(self.dir, texto, self.c3, self.b1), (self.c1, "conferida"))
        self.assertLessEqual(len(feitas), 4, feitas)
        feitas.clear()
        self.assertFalse(fc.base_sha_como_desde(self.dir, texto, self.b1, self.c3))
        self.assertLessEqual(len(feitas), 5, feitas)

    def test_sem_linha_nao_roda_o_git_no_desde_valido(self):
        feitas = self.contar()
        self.assertEqual(fc.desde_valido(self.dir, "## Histórico\n", self.c3, self.b1), (None, None))
        self.assertEqual(feitas, [])

    def test_base_ref_que_nao_resolve_nao_tira_nada(self):
        self.assertEqual(fc.trabalho_da_branch(self.dir, self.c3, self.b1, "refs/remotes/origin/nao-existe"), {self.c1, self.c2, self.c3})

    def test_base_ref_tira_o_que_ja_entrou(self):
        self.assertEqual(fc.trabalho_da_branch(self.dir, self.c3, self.b1, self.c1), {self.c2, self.c3})

    def test_head_que_nao_resolve_da_vazio(self):
        self.assertEqual(fc.trabalho_da_branch(self.dir, FALTA, self.b1), set())

    def test_rev_list_que_falha_da_vazio(self):
        self.contar(falhar="rev-list")
        self.assertEqual(fc.trabalho_da_branch(self.dir, self.c3, self.b1), set())
        self.assertEqual(fc.desde_valido(self.dir, self.historico(self.c2), self.c3, self.b1), (None, None))

    def test_conferida_da_branch_impede_o_base_sha_como_desde(self):
        self.assertFalse(fc.base_sha_como_desde(self.dir, self.historico(self.c1), self.b1, self.c3))
        self.assertTrue(fc.base_sha_como_desde(self.dir, self.historico(self.b0), self.b1, self.c3))  # a da base não conta

    def test_ja_na_base_le_o_base_sha_e_a_base_ref(self):
        self.assertTrue(fc.ja_na_base(self.dir, self.b0, self.b1))
        self.assertFalse(fc.ja_na_base(self.dir, self.c1, self.b1))
        self.assertTrue(fc.ja_na_base(self.dir, self.c1, self.b1, self.c1))
        self.assertFalse(fc.ja_na_base(self.dir, self.c2, self.b1, self.c1))

    # v052 E900.26 (BRIEF-GERAR-E-PREVIO-LENTOS): os `parecer conferido` e as `entrega conferida` do registro também em lote
    def test_parecer_na_ref_fica_de_fora_e_o_fora_dela_entra(self):
        dentro = self.parecer("dentro")
        self.git("checkout", "-q", "-b", "parecer/x")
        fora, alheio = self.parecer("fora"), self.parecer("alheio", "melhoria/y")
        texto = self.pareceres(dentro, fora, alheio)
        self.assertEqual(fc.conferidos_fora_da_ref(self.dir, texto, "develop", "melhoria/x"), ({"docs/reviews/fora.md": fora}, None))
        self.assertEqual(fc.conferidos_fora_da_ref(self.dir, texto, "parecer/x", "melhoria/x"), ({}, None))

    def test_ref_ausente_ou_rev_list_que_falha_nao_da_o_parecer_por_dentro_da_ref(self):
        p = self.parecer("dentro")
        esperado = ({"docs/reviews/dentro.md": p}, None)
        for ref in ("nao-existe", FALTA):
            with self.subTest(ref=ref):
                self.assertEqual(fc.conferidos_fora_da_ref(self.dir, self.pareceres(p), ref, "melhoria/x"), esperado)
        self.contar(falhar="rev-list", parcial=p)  # a saída cortada traz o P, e ainda assim não vale
        self.assertEqual(fc.conferidos_fora_da_ref(self.dir, self.pareceres(p), "develop", "melhoria/x"), esperado)

    def test_parecer_conferido_inexistente_e_erro(self):
        fora, erro = fc.conferidos_fora_da_ref(self.dir, self.pareceres(self.parecer("dentro"), FALTA), "develop", "melhoria/x")
        self.assertIsNone(fora)
        self.assertIn(f"parecer conferido {FALTA[:7]}", erro)

    def test_entrega_conferida_e_da_branch_so_na_ref_e_fora_da_base(self):
        def da_branch(sha, ref=self.c2, base_ref=None):
            return fc.conferida_da_branch(self.dir, self.historico(sha), ref, self.b1, base_ref)
        self.assertTrue(da_branch(self.c1))
        self.assertFalse(da_branch(self.c3))  # adiante da ref
        self.assertFalse(da_branch(self.b0))  # no Base-sha
        self.assertFalse(da_branch(self.c1, base_ref=self.c1))  # na origin/<base>
        self.assertFalse(da_branch(FALTA))
        self.assertFalse(da_branch(self.c1, ref="nao-existe"))
        self.contar(falhar="rev-list")  # a saída cortada traz o c2
        self.assertFalse(da_branch(self.c2))

    def test_processos_do_git_iguais_com_3_e_com_30_linhas(self):
        """Também na primeira leitura: nenhum nome de arquivo lido antes (E900.50)."""
        shas = [self.parecer(f"p{n}") for n in range(30)]
        feitas, contas = self.contar(), []
        for n in (3, 30):
            fc.NOMES_DO_CONFERIDO.clear()
            feitas.clear()
            self.assertEqual(fc.conferidos_fora_da_ref(self.dir, self.pareceres(*shas[:n]), "develop", "melhoria/x"), ({}, None))
            pareceres = len(feitas)
            feitas.clear()
            self.assertFalse(fc.conferida_da_branch(self.dir, self.historico(*shas[:n]), "develop", self.b1, "develop"))
            contas.append((pareceres, len(feitas)))
        self.assertEqual(contas[0], contas[1])


class NomesEmLote(Repositorio):
    """v052 E900.50: os nomes dos arquivos de cada `parecer conferido` lidos em lote, com a saída da leitura um a um."""
    def setUp(self):
        super().setUp()
        fc.NOMES_DO_CONFERIDO.clear()
        self.addCleanup(fc.NOMES_DO_CONFERIDO.clear)

    def gravar(self, msg, **textos):
        for nome, texto in textos.items():
            (self.dir / nome).write_text(texto, encoding="utf-8")
        self.git("add", "-A")
        return self.commit(msg)

    def lidos(self):
        return {p: nomes for (_, p), nomes in fc.NOMES_DO_CONFERIDO.items()}

    def um_a_um(self, texto):
        """A leitura de antes, sem o lote; o cache sai vazio."""
        fc.NOMES_DO_CONFERIDO.clear()
        with mock.patch.object(fc, "nomes_em_lote", lambda *_: None):
            lido = fc.conferidos_do_historico(self.dir, texto)
        fc.NOMES_DO_CONFERIDO.clear()
        return lido

    def responder(self, sub, resposta):
        """O git de verdade, salvo no subcomando `sub`: sai a `resposta` (código, saída) ou sobe a exceção dada."""
        original = fc.git

        def git(raiz, *args, **kw):
            if args[0] != sub:
                return original(raiz, *args, **kw)
            if isinstance(resposta, Exception):
                raise resposta
            return resposta
        return mock.patch.object(fc, "git", git)

    def test_lote_da_a_mesma_saida_e_so_guarda_commit_com_pai(self):
        p1, p2 = self.parecer("um"), self.parecer("dois")
        varios = self.gravar("vários", **{"com espaço.md": "a", "ação.md": "b", "quebra\nde linha.md": "c", ":100644 a": "d", p1: "e"})
        self.git("mv", "ação.md", "docs/outro.md")
        renomeado = self.commit("renomeado")
        self.git("rm", "-q", "com espaço.md")
        apagado = self.commit("apagado")
        self.git("checkout", "-q", "-b", "lado", p2)
        lado = self.gravar("lado", lado="x")
        self.git("checkout", "-q", "develop")
        self.git("merge", "-q", "--no-ff", "-m", "merge", lado)
        merge = self.git("rev-parse", "HEAD")
        self.git("tag", "-a", "-m", "t", "anotada", lado)
        fora = [self.b0, self.git("rev-parse", f"{p1}:docs/reviews/um.md"), self.git("rev-parse", f"{p1}^{{tree}}"),
                self.git("rev-parse", "anotada"), FALTA]
        commits = [p1, p2, varios, renomeado, apagado, merge, self.c1]
        texto = self.pareceres(*commits[:3], *fora, *commits[3:], p1)
        esperado = self.um_a_um(texto)
        fc.nomes_em_lote(self.dir, [*commits, *fora])
        self.assertEqual(self.lidos(), {p: nomes for p, _, nomes in esperado if p in commits})
        self.assertEqual(len(self.lidos()[varios]), 5)
        self.assertEqual((self.lidos()[merge], self.lidos()[self.c1]), (["lado"], []))
        fc.NOMES_DO_CONFERIDO.clear()
        self.assertEqual(fc.conferidos_do_historico(self.dir, texto), esperado)

    def test_lote_que_falha_ou_estoura_o_tempo_nao_entra_e_a_leitura_segue_um_a_um(self):
        p1, p2 = self.parecer("um"), self.parecer("dois")
        texto = self.pareceres(p1, p2)
        esperado = self.um_a_um(texto)
        tempo = subprocess.TimeoutExpired("git", 5)
        pais = f"{p1} {self.b0}\n{p2} {self.b0}"  # pais trocados: o lote que falhou daria nomes a mais
        nomes = b"".join(p.encode() + b"\0:1 2 3 4 A\0falso.md\0" for p in (p1, p2)) + b"fim\n"
        for sub, resposta in (("rev-list", (128, pais)), ("rev-list", tempo), ("diff-tree", (128, nomes)), ("diff-tree", tempo)):
            with self.subTest(sub=sub, resposta=resposta), self.responder(sub, resposta):
                fc.nomes_em_lote(self.dir, [p1, p2])
                self.assertEqual(self.lidos(), {})
                self.assertEqual(fc.conferidos_do_historico(self.dir, texto), esperado)
                fc.NOMES_DO_CONFERIDO.clear()

    def test_resposta_torta_do_diff_tree_nao_entra(self):
        p1, p2 = self.parecer("um"), self.parecer("dois")
        a, b = (p.encode() + b"\0:1 2 3 4 A\0falso.md\0" for p in (p1, p2))
        for torta in (b"", b"fim\n", a, a + b"fim\n", a + b, a + b[:-1], a + b + b"fim", b + a + b"fim\n", a + a + b"fim\n",
                      b":1 2 3 4 A\0antes.md\0" + a + b + b"fim\n", a + b"sobra\0" + b + b"fim\n", a + b + b"sobra\0fim\n",
                      a + b"\0" + b + b"fim\n", a.replace(b":1", b"1") + b + b"fim\n"):
            with self.subTest(torta=torta), self.responder("diff-tree", (0, torta)):
                fc.nomes_em_lote(self.dir, [p1, p2])
                self.assertEqual(self.lidos(), {})
        with self.responder("diff-tree", (0, a + b + b"fim\n")):  # a mesma forma, inteira, entra: as de cima caem pelo defeito
            fc.nomes_em_lote(self.dir, [p1, p2])
        self.assertEqual(self.lidos(), {p1: ["falso.md"], p2: ["falso.md"]})

    def test_linha_torta_do_rev_list_nao_entra(self):
        p1, p2 = self.parecer("um"), self.parecer("dois")
        for torta in ("", f"{p2} {p1[:39]}", f"{p2} {p1} {self.b0[:39]}", f"x{p2} {p1}", p2, f"{self.c1} {self.b1}"):
            with self.subTest(torta=torta), self.responder("rev-list", (0, torta)):
                fc.nomes_em_lote(self.dir, [p1, p2])
                self.assertEqual(self.lidos(), {})

    def test_o_lote_pede_so_o_que_falta_e_so_com_dois_ou_mais(self):
        p1, p2, p3 = self.parecer("um"), self.parecer("dois"), self.parecer("tres")
        feitas = self.contar()
        fc.conferidos_do_historico(self.dir, self.pareceres(p1, p1))
        self.assertEqual([a[0] for a in feitas], ["diff"])
        feitas.clear()
        fc.conferidos_do_historico(self.dir, self.pareceres(p1, p2, p3))
        self.assertEqual([a[0] for a in feitas], ["rev-list", "diff-tree"])
        feitas.clear()
        fc.conferidos_do_historico(self.dir, self.pareceres(p1, p2, p3))
        self.assertEqual(feitas, [])


if __name__ == "__main__":
    unittest.main()
