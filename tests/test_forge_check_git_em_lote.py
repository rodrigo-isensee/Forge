"""FORGE-CHECK-GIT-EM-LOTE (v048 E14.1499): `desde_valido` e `base_sha_como_desde` (bin/forge-check) perguntam ao git pelo trabalho
da branch num `rev-list <head> --not <base>` só (`trabalho_da_branch`), não 3 a 4 processos por linha do `## Histórico`. A escolha
segue a mesma: a linha ancestral do head e fora da base; a base que não resolve não tira nada; o head que não resolve e o git que
falha dão o conjunto vazio (falha fechada). A mesma leitura serve ao `conferidos_fora_da_ref` e ao `conferida_da_branch` (v052)."""
import io
import os
import signal
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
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


class AlcanceEmLote(Repositorio):
    """v052 E900.74: o `etapas_conferidas` lê as refs e o grafo das branches dos briefs selados em lote, com a resposta do `rev-list` de
    cada branch. O pior erro é dar por conferida (e arquivar) a etapa que não foi: na dúvida, ela fica aberta."""
    def selos(self, *branches, dir_=None):
        """Grava um brief por branch, com `Cobre: E1.<n>`, e devolve as linhas do selo."""
        pasta = (dir_ or self.dir) / "docs" / "briefs"
        pasta.mkdir(parents=True, exist_ok=True)
        linhas = []
        for n, branch in enumerate(branches):
            (pasta / f"b{n}.md").write_text(f"Agente destino: forge:x\nPedido: p\nBranch: {branch}   Base: develop\n"
                                            f"Etapa: codigo   Cobre: E1.{n}\n\n## Objetivo\nx\n", encoding="utf-8")
            linhas.append(f"- 2026-12-24 10:00: brief selado docs/briefs/b{n}.md {'a' * 64}")
        return linhas

    @staticmethod
    def entregas(*shas):
        return [f"- 2026-12-24 11:00: entrega conferida {s}" for s in shas]

    def conferidas(self, *linhas, dir_=None):
        dir_ = dir_ or self.dir
        return fc.etapas_conferidas(dir_, dir_ / "docs" / "pedidos" / "p.md", list(linhas))

    def de_cada_branch(self, dir_, branch):
        """O oráculo: os commits do `rev-list` da branch local, senão da `origin`, sem passar pelo código testado."""
        env = sem_manutencao({k: v for k, v in os.environ.items() if not k.startswith("GIT_")})
        for ref in (f"refs/heads/{branch}", f"refs/remotes/origin/{branch}"):
            r = subprocess.run(["git", "-C", str(dir_), "rev-list", "--end-of-options", ref], capture_output=True, text=True, env=env)
            if r.returncode == 0:
                return set(r.stdout.split())
        return set()

    def conferir_contra_o_rev_list(self, branches, shas, dir_=None):
        dir_ = dir_ or self.dir
        selos = self.selos(*branches, dir_=dir_)
        alcance = [self.de_cada_branch(dir_, b) for b in branches]
        for sha in shas:
            with self.subTest(sha=sha):
                self.assertEqual(self.conferidas(*selos, *self.entregas(sha), dir_=dir_),
                                 {f"E1.{n}" for n, commits in enumerate(alcance) if sha in commits})
        return alcance

    def responder(self, sub, resposta):
        """O git de verdade, salvo no lote: o `for-each-ref`, ou o `rev-list` com `--stdin`, dá a `resposta` ou sobe a exceção."""
        original = fc.git

        def git(raiz, *args, **kw):
            if args[0] != sub or (sub == "rev-list" and "--stdin" not in args):
                return original(raiz, *args, **kw)
            if isinstance(resposta, Exception):
                raise resposta
            return resposta
        return mock.patch.object(fc, "git", git)

    def grafo_variado(self):
        """Merge de três pais, local atrás da `origin`, só na `origin`, nome `x` ao lado de `x/y`, branch sem ref; devolve (branches, shas)."""
        lados = []
        for nome in ("l1", "l2"):
            self.git("checkout", "-q", "-b", nome, self.c1)
            lados.append(self.commit(nome))
        self.git("checkout", "-q", "-b", "melhoria/tres", self.c2)
        self.git("merge", "-q", "--no-ff", "-m", "três pais", *lados)
        merge = self.git("rev-parse", "HEAD")
        self.assertEqual(len(self.git("rev-list", "--parents", "-n", "1", merge).split()), 4)
        self.git("update-ref", "refs/heads/melhoria/atras", self.c1)
        self.git("update-ref", "refs/remotes/origin/melhoria/atras", merge)
        self.git("update-ref", "refs/remotes/origin/melhoria/remota", self.c2)
        self.git("update-ref", "refs/heads/melhoria/x", self.b1)
        self.git("update-ref", "refs/remotes/origin/melhoria/x/y", self.c3)
        branches = ["melhoria/tres", "melhoria/atras", "melhoria/remota", "melhoria/x", "melhoria/x/y", "melhoria/sumiu", "develop"]
        return branches, [self.b0, self.b1, self.c1, self.c2, self.c3, *lados, merge, FALTA]

    def test_processos_do_git_iguais_com_3_e_com_30_linhas_e_branches(self):
        for n in range(30):
            if n % 3:  # uma em cada três não tem ref
                self.git("update-ref", f"refs/{'heads' if n % 2 else 'remotes/origin'}/melhoria/b{n}", (self.c1, self.c2, self.c3)[n % 3])
        feitas, contas = self.contar(), []
        for n in (3, 30):
            selos = self.selos(*(f"melhoria/b{i}" for i in range(n)))
            feitas.clear()
            self.assertEqual(self.conferidas(*selos, *self.entregas(*([self.c1] * n))), {f"E1.{i}" for i in range(n) if i % 3})
            contas.append(len(feitas))
        self.assertEqual(contas, [2, 2])

    def test_mesma_resposta_do_rev_list_de_cada_branch(self):
        branches, shas = self.grafo_variado()
        alcance = self.conferir_contra_o_rev_list(branches, shas)
        self.assertEqual([len(a) for a in alcance], [7, 3, 4, 2, 5, 0, 5])  # o oráculo tem o que distinguir

    def test_mesma_resposta_no_clone_raso(self):
        branches, shas = self.grafo_variado()
        self.git("update-ref", "refs/heads/melhoria/remota", self.c2)
        self.git("update-ref", "-d", "refs/heads/melhoria/x")  # a ponta em b1 traria o b0 de volta
        raso = self.dir / "raso"
        self.git("clone", "-q", "--depth", "2", "--no-single-branch", self.dir.as_uri(), str(raso))
        alcance = self.conferir_contra_o_rev_list(branches, shas, dir_=raso)
        self.assertNotIn(self.b0, alcance[0])  # o corte do clone raso está no caminho
        self.assertIn(self.c2, alcance[0])

    def test_branch_quebrada_derruba_o_lote_e_as_outras_seguem_uma_a_uma(self):
        branches, shas = self.grafo_variado()
        for ref in ("refs/heads/melhoria/quebrada", "refs/heads/melhoria/sem-saida"):  # apontam para commit que não existe
            arquivo = self.dir / ".git" / ref
            arquivo.parent.mkdir(parents=True, exist_ok=True)
            arquivo.write_text(FALTA + "\n", encoding="utf-8")
        self.git("update-ref", "refs/remotes/origin/melhoria/quebrada", self.c1)
        self.assertNotEqual(fc.git(self.dir, "rev-list", "--stdin", entrada=f"{self.c1}\n{FALTA}\n")[0], 0)
        self.conferir_contra_o_rev_list([*branches, "melhoria/quebrada", "melhoria/sem-saida"], shas)

    def test_lote_com_codigo_de_erro_nao_vale_nem_com_saida_bem_formada(self):
        self.git("update-ref", "refs/heads/melhoria/x", self.c1)
        linhas = [*self.selos("melhoria/x", "melhoria/sumiu"), *self.entregas(self.c1, self.c3)]
        refs = f"refs/heads/melhoria/x {self.c3}\nrefs/heads/melhoria/sumiu {self.c3}\n".encode()  # daria a mais a E1.1
        grafo = f"{self.c1} {self.c3}\n{self.c3}"
        so_c3 = [*linhas[:2], linhas[-1]]
        for sub, saida in (("for-each-ref", refs), ("rev-list", grafo)):
            with self.subTest(sub=sub), self.responder(sub, (128, saida)):
                self.assertEqual(self.conferidas(*linhas), {"E1.0"})
                self.assertEqual(self.conferidas(*so_c3), set())
            with self.subTest(sub=sub, codigo=0), self.responder(sub, (0, saida)):  # a mesma saída sem erro muda a resposta
                self.assertIn("E1.0", self.conferidas(*so_c3))

    def test_lote_que_falha_avisa_o_passo_so_no_stderr(self):
        linhas = [*self.selos("develop"), *self.entregas(self.c1)]

        def ler():
            with redirect_stdout(io.StringIO()) as saida, redirect_stderr(io.StringIO()) as erro:
                self.assertEqual(self.conferidas(*linhas), {"E1.0"})
            return saida.getvalue(), erro.getvalue()
        self.assertEqual(ler(), ("", ""))  # o lote que dá certo não avisa
        for sub, vazia in (("for-each-ref", b""), ("rev-list", "")):
            with self.subTest(sub=sub), self.responder(sub, (128, vazia)):
                saida, erro = ler()
                self.assertEqual(saida, "")
                self.assertRegex(erro, rf"\Aaviso: o git falhou \({sub}\); [^\n]+\n\Z")

    def test_branch_quebrada_nao_muda_a_saida_nem_o_codigo_do_proximo(self):
        pedido = self.dir / "docs" / "pedidos" / "p.md"
        pedido.parent.mkdir(parents=True)
        pedido.write_text("# Pedido p\n\n## Etapas\n- E1.0 (dev-x): fazer.\n- E1.1 (dev-x): mais.\n\n## Histórico\n"
                          + "\n".join([*self.selos("develop", "melhoria/quebrada"), *self.entregas(self.c1)]) + "\n", encoding="utf-8")

        def proximo():
            env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
            r = subprocess.run([sys.executable, "-I", str(AQUI.parent / "bin" / "forge-check"), "--raiz", str(self.dir), "proximo", "p"],
                               capture_output=True, text=True, env=env)
            return (r.returncode, r.stdout), r.stderr
        sa, erro = proximo()
        self.assertIn("proximo: etapas: 1 entregues", sa[1])  # a E1.0; a E1.1 é da branch sem ref
        self.assertNotIn("aviso: o git falhou", erro)
        ref = self.dir / ".git" / "refs" / "heads" / "melhoria" / "quebrada"  # aponta para commit que não existe
        ref.parent.mkdir(parents=True)
        ref.write_text(FALTA + "\n", encoding="utf-8")
        quebrada, erro = proximo()
        self.assertEqual(quebrada, sa)
        self.assertIn("aviso: o git falhou (rev-list)", erro)

    def test_ciclo_por_git_replace_acaba(self):
        """c1 passa a ter o c3 por pai: c3 -> c2 -> c1 -> c3. O teto conta CPU deste processo, não relógio: a carga da máquina não o gasta."""
        self.git("replace", "--graft", self.c1, self.c3)

        def estourou(*_):
            raise AssertionError("a caminhada não acabou em 3 s de CPU: o ciclo do git replace a prende")
        self.addCleanup(signal.signal, signal.SIGVTALRM, signal.signal(signal.SIGVTALRM, estourou))
        self.addCleanup(signal.setitimer, signal.ITIMER_VIRTUAL, 0)  # roda antes da troca do tratador
        signal.setitimer(signal.ITIMER_VIRTUAL, 3)
        lidos = fc.alcance_em_lote(self.dir, {"develop"})  # sem subTest, que engoliria o estouro e seguiria para outra caminhada
        self.assertEqual(lidos, {"develop": {self.c1, self.c2, self.c3}})  # o ciclo está no caminho, e o b1 saiu dele
        self.assertEqual(lidos["develop"], self.de_cada_branch(self.dir, "develop"))

    def test_sha_que_so_aparece_como_pai_nao_conta(self):
        self.git("update-ref", "refs/heads/melhoria/x", self.c2)
        selos = self.selos("melhoria/x")
        with self.responder("rev-list", (0, f"{self.c2} {self.c1}")):
            self.assertEqual(self.conferidas(*selos, *self.entregas(self.c1)), set())
            self.assertEqual(self.conferidas(*selos, *self.entregas(self.c2)), {"E1.0"})

    def test_head_fora_do_grafo_segue_a_leitura_da_branch(self):
        self.git("tag", "-a", "-m", "t", "anotada", self.c2)  # a ref que aponta para a tag: o rev-list lista o commit, não a tag
        self.git("update-ref", "refs/remotes/origin/melhoria/tag", self.git("rev-parse", "refs/tags/anotada"))
        self.conferir_contra_o_rev_list(["melhoria/tag", "develop"], [self.c1, self.c2, self.c3])
        with self.responder("rev-list", (0, "")):  # a saída que veio vazia não fecha nem esconde nada
            self.conferir_contra_o_rev_list(["melhoria/tag", "develop"], [self.c1, self.c2, self.c3])

    def test_o_lote_recebe_shas_pela_entrada_e_nunca_nomes(self):
        self.git("update-ref", "refs/heads/melhoria/x", self.c1)
        chamadas, original = [], fc.git

        def git(raiz, *args, **kw):
            chamadas.append((args, kw.get("entrada")))
            return original(raiz, *args, **kw)
        with mock.patch.object(fc, "git", git):
            self.assertEqual(self.conferidas(*self.selos("melhoria/x", "--all", "*", "develop~1"), *self.entregas(self.c1)), {"E1.0"})
        self.assertEqual([args[0] for args, _ in chamadas], ["for-each-ref", "rev-list"])
        self.assertEqual(chamadas[1][1], f"{self.c1}\n")  # nem linha vazia da branch sem ref, que encerra a lista
        self.assertFalse([a for args, _ in chamadas for a in args if "melhoria/x" in a or a in ("--all", "*") or "~" in a])

    def test_nome_de_ref_fora_do_utf8_nao_quebra(self):
        self.git("update-ref", b"refs/heads/melhoria/a\xe7\xe3o", self.c3)
        self.git("update-ref", "refs/heads/melhoria/ação", self.c1)
        self.conferir_contra_o_rev_list(["melhoria/ação"], [self.c1, self.c3])

    def test_sem_entrega_ou_sem_selo_antes_dela_nao_roda_o_git(self):
        selos, feitas = self.selos("develop"), self.contar()
        self.assertEqual(self.conferidas(*selos), set())
        self.assertEqual(self.conferidas(*self.entregas(self.c1), *selos), set())
        self.assertEqual(feitas, [])

    def test_o_selo_depois_da_entrega_nao_vale_para_ela(self):
        selos = self.selos("develop", "develop")
        self.assertEqual(self.conferidas(selos[0], *self.entregas(self.c1), selos[1]), {"E1.0"})
        self.assertEqual(self.conferidas(selos[0], *self.entregas(self.c1), selos[1], *self.entregas(self.c2)), {"E1.0", "E1.1"})

    def test_prazo_esgotado_no_lote_sobe_e_o_pedido_nao_muda(self):
        pedido = self.dir / "docs" / "pedidos" / "p.md"
        pedido.parent.mkdir(parents=True)
        texto = "# Pedido p\n\n## Etapas\n- E1.0 (x): fazer.\n\n## Histórico\n" + "\n".join([*self.selos("develop"), *self.entregas(self.c1)]) + "\n"
        pedido.write_text(texto, encoding="utf-8")
        for sub in ("for-each-ref", "rev-list"):
            with self.subTest(sub=sub), self.responder(sub, subprocess.TimeoutExpired("git", 5)), self.assertRaises(subprocess.TimeoutExpired):
                fc.arquivar_etapas_fechadas(self.dir, pedido)
            self.assertEqual(pedido.read_text(encoding="utf-8"), texto)
        self.assertEqual(fc.arquivar_etapas_fechadas(self.dir, pedido)[0], 1)  # sem a falha, a mesma etapa é arquivada


if __name__ == "__main__":
    unittest.main()
