"""P5 (LOTE-FORGE-CHECK-0.28.0): estado lido antes do ato. `brief gerar --branch` imprime as linhas `estado:` (PR pelo `gh`, base que
andou, worktree que já existe, parecer desatualizado) e recusa brief de etapa que não cabe com o PR já mesclado; o `--volta` mantém a
Branch e o Base-sha do brief anterior e diz o que leu. O `gh` é sempre falso (sem rede)."""
import os
import shutil
import subprocess
import sys
import importlib.machinery
import importlib.util
import tempfile
import time
import unittest
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gh_falso import com_gh_falso  # noqa: E402
from ambiente_git import remoto_sem_manutencao, sem_manutencao  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from test_volta_por_delta import conferida, selar  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
FORGE_CHECK = RAIZ.joinpath("bin", "forge-check")

PEDIDO = """---
id: exemplo
---
# Pedido EXEMPLO

## Escopo
- E1. Fazer o recurso X

## Etapas
- E1.1 (dev-exemplo): implementação do recurso X.
- E1.2 (revisor-exemplo): merge na develop.

## Decisões do usuário (registro literal)
DECISÃO DO DONO (2026-01-01): "A".
"""
PARECER = ("---\ntipo: {tipo}\ncontrato: 1\npedido: exemplo\nbranch: melhoria/x\ncommit: {c}\nparecer: {p}\n{extra}data: 2026-10-12\n---\n"
           "# x\n{corpo}")
EXTRA = {"review": "revisor: forge:tech-lead\n",
         "qa": "escopo: completo\nbugs_criticos: 0\nbugs_altos: 0\nbugs_medios: 0\nbugs_baixos: 0\n"}
GH_MERGED = 'echo \'{"number": 7, "state": "MERGED", "headRefOid": "abcdef0123456789abcdef0123456789abcdef01"}\'\n'


def carregar_forge_check():
    carregador = importlib.machinery.SourceFileLoader("forge_check_estado", str(FORGE_CHECK))
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader(carregador.name, carregador))
    carregador.exec_module(modulo)
    return modulo


def ambiente_do_git():
    """Sem GIT_* herdado (um hook do git exporta GIT_DIR) e sem config global ou de sistema: o git só vê o repositório temporário."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
    return sem_manutencao(env)


def git(*args, cwd):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True, env=ambiente_do_git()).stdout.strip()


class Repo(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-estado-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.origem = self.tmp / "origem.git"
        git("init", "-q", "--bare", "-b", "develop", str(self.origem), cwd=self.tmp)
        remoto_sem_manutencao(self.origem)
        self.semente = self.clone("semente")
        self.commitar(self.semente, {"README.md": "x\n", "src/app.py": "v1\n", "docs/pedidos/exemplo.md": PEDIDO}, "base")
        git("push", "-q", "origin", "develop", cwd=self.semente)
        self.repo = self.clone("repo")
        git("switch", "-q", "-c", "melhoria/x", cwd=self.repo)
        self.c1 = self.commitar(self.repo, {"src/app.py": "v2\n"}, "entrega")

    def clone(self, nome):
        destino = self.tmp / nome
        git("clone", "-q", str(self.origem), str(destino), cwd=self.tmp)
        git("config", "user.email", "t@example.com", cwd=destino)
        git("config", "user.name", "Teste", cwd=destino)
        return destino

    def commitar(self, pasta, arquivos, mensagem):
        for rel, texto in arquivos.items():
            arq = pasta / rel
            arq.parent.mkdir(parents=True, exist_ok=True)
            arq.write_text(texto, encoding="utf-8")
        git("add", "-A", cwd=pasta)
        git("commit", "-q", "-m", mensagem, cwd=pasta)
        return git("rev-parse", "HEAD", cwd=pasta)

    def pareceres(self, commit, p="aprovado", corpo=""):
        self.commitar(self.repo, {f"docs/{pasta}/exemplo.md": PARECER.format(tipo=tipo, c=commit, p=p, extra=EXTRA[tipo], corpo=corpo)
                                  for tipo, pasta in (("review", "reviews"), ("qa", "qa"))}, "pareceres")

    def rodar(self, *args, env=None):
        env = env or com_gh_falso()
        env["HOME"] = str(self.tmp / "home")
        inicio = time.monotonic()
        r = subprocess.run([sys.executable, str(FORGE_CHECK), "--raiz", str(self.repo), *map(str, args)], capture_output=True,
                           text=True, env=env, timeout=60)
        self.duracao = time.monotonic() - inicio
        return r.returncode, r.stdout, r.stderr

    def gerar(self, *extra, destino="dev-exemplo", env=None):
        return self.rodar("brief", "gerar", "--pedido", "exemplo", "--destino", f"forge:{destino}", "--branch", "melhoria/x",
                          "--base", "develop", *extra, env=env)


class Estado(Repo):
    def test_pr_mesclado_recusa_etapa_que_nao_e_de_merge(self):
        rc, saida, erro = self.gerar("--etapa", "codigo", env=com_gh_falso(script=GH_MERGED))
        self.assertEqual(rc, 1, saida)
        self.assertIn("estado: PR #7 MERGED head abcdef0", erro)
        self.assertIn("brief gerar: recusado: o PR #7 já foi mesclado", saida)
        self.pareceres(self.c1)
        pedido = self.repo / "docs" / "pedidos" / "exemplo.md"  # E7: o merge espera a conferência de entrega do head
        pedido.write_text(PEDIDO + f"\n## Histórico\n- 2026-10-12 09:00: entrega conferida {self.c1}\n", encoding="utf-8")
        rc, saida, erro = self.gerar("--etapa", "merge-integracao", destino="revisor-exemplo", env=com_gh_falso(script=GH_MERGED))
        self.assertEqual(rc, 0, saida + erro)

    def test_sem_gh_no_path_a_linha_e_nao_verificavel(self):
        so_git = Path(tempfile.mkdtemp(prefix="forge-so-git-"))
        self.addCleanup(shutil.rmtree, so_git, ignore_errors=True)
        (so_git / "git").symlink_to(shutil.which("git"))
        rc, saida, erro = self.gerar("--etapa", "codigo", env=dict(os.environ, PATH=str(so_git)))
        self.assertEqual(rc, 0, saida + erro)
        self.assertIn("estado: PR de melhoria/x não verificável (sem gh)", erro)
        rc, _, erro = self.gerar("--etapa", "codigo")
        self.assertIn("não verificável (gh sem rede ou sem acesso)", erro)

    def test_base_que_andou_conta_os_commits(self):
        for i in range(3):
            self.commitar(self.semente, {f"src/outro{i}.py": "x\n"}, f"outro {i}")
        git("push", "-q", "origin", "develop", cwd=self.semente)
        git("fetch", "-q", "origin", cwd=self.repo)
        _, _, erro = self.gerar("--etapa", "codigo")
        self.assertIn("estado: origin/develop 3 commits à frente do Base-sha", erro)

    def test_worktree_que_ja_existe(self):
        git("switch", "-q", "develop", cwd=self.repo)
        wt = self.tmp / "wt-x"
        git("worktree", "add", "-q", str(wt), "melhoria/x", cwd=self.repo)
        _, _, erro = self.gerar("--etapa", "codigo")
        self.assertIn(f"estado: worktree {wt} já existe para melhoria/x", erro)

    def test_parecer_desatualizado(self):
        self.pareceres(self.c1)
        self.commitar(self.repo, {"src/app.py": "v3\n"}, "mudou depois do parecer")
        _, _, erro = self.gerar("--etapa", "codigo")
        self.assertRegex(erro, r"estado: parecer review desatualizado \(")

    def test_gh_lento_respeita_o_teto(self):
        """E43.1: o `gh` que passa do teto vira `não verificável`, sem barrar. O relógio é o do `subprocess` falso, que levanta
        `TimeoutExpired` ao ser chamado com o teto: o que se prova é o teto passado ao `gh` e a linha que sai, não a duração."""
        fc, gh_chamadas, real = carregar_forge_check(), [], subprocess.run

        def gh_estoura(comando, *args, **kwargs):
            if comando[0] != "gh":
                return real(comando, *args, **kwargs)
            gh_chamadas.append(kwargs.get("timeout"))
            raise subprocess.TimeoutExpired(comando, kwargs["timeout"])

        with mock.patch.object(fc.subprocess, "run", gh_estoura):
            linhas, recusas = fc.estado_da_branch(self.repo, "exemplo", "melhoria/x", "develop", "codigo")
        self.assertEqual(set(gh_chamadas), {10}, "todo gh recebe o teto de 10 s (P5: o `gerar` nunca espera mais que isto)")
        self.assertEqual(fc.TETO_DO_GH_S, 10)
        self.assertIn("estado: PR de melhoria/x não verificável (gh passou de 10 s)", linhas)
        self.assertEqual(recusas, [])


class Volta(Repo):
    ANTERIOR = ("Agente destino: forge:dev-exemplo\nPedido: exemplo\nBranch: melhoria/x   Base: develop   Base-sha: {base}\n\n"
                "## Objetivo\nRecurso.\n\n## Ler\n- o pedido.\n\n## Entregar\n- Recurso (E1).\n\n## Fora do escopo\n"
                '- "E1.2 (revisor-exemplo): merge na develop." · outra etapa\n\n## Decisões e restrições\n- DECISÃO DO DONO (2026-01-01): "A".\n\n'
                "## Pronto quando\n- PQ-1 (push): `git ls-remote origin refs/heads/melhoria/x` igual ao head local.\n\n## Relatório\nAté 8 linhas.\n")

    def anterior(self, base=None):
        base = base or git("merge-base", "origin/develop", "melhoria/x", cwd=self.repo)
        arq = self.repo / "docs" / "briefs" / "exemplo-dev-exemplo-1.md"
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_text(self.ANTERIOR.format(base=base), encoding="utf-8")
        selar(self.repo / "docs" / "pedidos" / "exemplo.md", arq)  # a volta parte de um selado (BRIEF-VOLTA-CONTA-SEM-SELO)
        (self.repo / ".git" / "info" / "exclude").write_text("docs/briefs/\n", encoding="utf-8")
        return base

    def test_ref_por_sha_mantem_a_branch_e_o_base_sha_do_anterior(self):
        base = self.anterior()
        self.pareceres(self.c1, p="reprovado", corpo="## Achados\n- A1 (bloqueante) src/app.py:1 · o valor está errado\n")
        conferida(self.repo / "docs" / "pedidos" / "exemplo.md", git("rev-parse", "HEAD", cwd=self.repo))  # E14.875: a volta parte de uma conferida da branch (o pedido mora no repo: a do head)
        head = git("rev-parse", "HEAD", cwd=self.repo)
        rc, saida, erro = self.rodar("brief", "gerar", "--pedido", "exemplo", "--destino", "forge:dev-exemplo",
                                     "--volta", "docs/briefs/exemplo-dev-exemplo-1.md", "--ref", head)
        self.assertEqual(rc, 0, saida + erro)
        self.assertIn(f"Branch: melhoria/x   Base: develop   Base-sha: {base}", saida)
        self.assertNotIn(f"Branch: {head}", saida)
        self.assertIn("A1", saida.split("## Entregar", 1)[1].split("## Fora do escopo", 1)[0])
        self.assertIn("volta: lido docs/reviews/exemplo.md parecer=reprovado bloqueantes=1", erro)

    def test_sem_parecer_lido_nao_ha_volta(self):
        self.anterior()
        rc, saida, _ = self.rodar("brief", "gerar", "--pedido", "exemplo", "--destino", "forge:dev-exemplo",
                                  "--volta", "docs/briefs/exemplo-dev-exemplo-1.md", "--ref", "melhoria/x")
        self.assertEqual(rc, 1)
        self.assertIn("nenhum parecer lido", saida)
        self.assertNotIn("## Entregar", saida)

    # VOLTA-BASE-SHA-DO-MERGE (v049 E1.1340): desenho 49 (T1 a T7) e ataques 286 (T8, T8b, T9). O Base-sha da volta anda até o
    # merge-base atual da ref com a `<base>` do `origin` lida pelo `git ls-remote` (S2), na 1.a linha de pais dela; qualquer falha ou
    # ambiguidade mantém o do anterior (o diff fica igual ou maior, nunca menor). O `origin` é um repositório nu local: sem rede real.
    def develop_andou(self, arquivos=None, mensagem="develop andou"):
        """Um commit novo na develop do `origin` (pela semente), buscado no repo: devolve o sha40 dele."""
        sha = self.commitar(self.semente, arquivos or {"src/outro.py": "y\n"}, mensagem)
        git("push", "-q", "origin", "develop", cwd=self.semente)
        git("fetch", "-q", "origin", cwd=self.repo)
        return sha

    def mesclar(self, ref):
        git("merge", "-q", "--no-edit", ref, cwd=self.repo)

    def volta(self, env=None):
        """Parecer reprovado com um bloqueante, a entrega do head conferida e a volta gerada do anterior com `--ref` no head."""
        self.pareceres(self.c1, p="reprovado", corpo="## Achados\n- A1 (bloqueante) src/app.py:1 · o valor está errado\n")
        head = git("rev-parse", "HEAD", cwd=self.repo)
        conferida(self.repo / "docs" / "pedidos" / "exemplo.md", head)
        return self.rodar("brief", "gerar", "--pedido", "exemplo", "--destino", "forge:dev-exemplo",
                          "--volta", "docs/briefs/exemplo-dev-exemplo-1.md", "--ref", head, env=env)

    def assert_base_sha(self, resultado, esperado):
        rc, saida, erro = resultado
        self.assertEqual(rc, 0, saida + erro)
        self.assertIn(f"Branch: melhoria/x   Base: develop   Base-sha: {esperado}\n", saida)

    def test_volta_depois_do_merge_da_base_traz_o_merge_base_atual(self):
        """T1: a branch mesclou a develop do `origin`; o Base-sha anda do anterior até ela e o stderr diz de onde para onde."""
        x = self.anterior()
        y = self.develop_andou()
        self.mesclar("origin/develop")
        resultado = self.volta()
        self.assert_base_sha(resultado, y)
        self.assertIn(f"volta: Base-sha {x[:7]} -> {y[:7]} (a branch mesclou origin/develop)", resultado[2])

    def test_volta_depois_do_merge_nao_conta_a_base_no_tamanho(self):
        """T2: o código que a develop trouxe no merge (acima do teto do H1) não conta como linha do item na volta."""
        self.anterior()
        self.develop_andou({"src/grande.py": "".join(f"linha_{i} = {i}\n" for i in range(200))}, "código grande da base")
        self.mesclar("origin/develop")
        self.commitar(self.repo, {"src/app.py": "v3\n"}, "uma linha do item")
        rc, saida, erro = self.volta()
        self.assertEqual(rc, 0, saida + erro)
        self.assertNotIn("tamanho:", erro)

    def test_volta_sem_merge_mantem_o_base_sha_do_anterior(self):
        """T3 (guarda): a develop andou e a branch não a mesclou: fica o anterior."""
        x = self.anterior()
        self.develop_andou()
        resultado = self.volta()
        self.assert_base_sha(resultado, x)
        self.assertNotIn("volta: Base-sha ", resultado[2])

    def test_volta_com_develop_so_local_nao_move_o_base_sha(self):
        """T4 (guarda, S1): commit só em refs/heads/develop, mesclado na branch, com a develop do `origin` parada: fica o anterior."""
        x = self.anterior()
        git("switch", "-q", "develop", cwd=self.repo)
        self.commitar(self.repo, {"src/local.py": "l\n"}, "só na develop local")
        git("switch", "-q", "melhoria/x", cwd=self.repo)
        self.mesclar("develop")
        resultado = self.volta()
        self.assert_base_sha(resultado, x)
        self.assertNotIn("volta: Base-sha ", resultado[2])

    def test_origin_base_reescrita_para_tras_nao_recua_o_base_sha(self):
        """T5 (guarda, S4): o anterior é a develop que a branch mesclou; a develop do `origin` (e a de rastreio) volta para antes dele."""
        raiz_da_base = git("rev-parse", "origin/develop", cwd=self.repo)
        y = self.develop_andou()
        self.mesclar("origin/develop")
        self.anterior(base=y)
        git("--git-dir", str(self.origem), "update-ref", "refs/heads/develop", raiz_da_base, cwd=self.tmp)
        git("update-ref", "refs/remotes/origin/develop", raiz_da_base, cwd=self.repo)
        resultado = self.volta()
        self.assert_base_sha(resultado, y)
        self.assertNotIn("volta: Base-sha ", resultado[2])

    def test_dois_merge_bases_mantem_o_anterior(self):
        """T6 (guarda, S3): merge cruzado (a develop do `origin` mesclou a branch e a branch mesclou a develop): dois merge-bases."""
        x = self.anterior()
        git("push", "-q", "origin", "melhoria/x", cwd=self.repo)
        d1 = self.develop_andou()
        git("fetch", "-q", "origin", cwd=self.semente)
        git("merge", "-q", "--no-edit", self.c1, cwd=self.semente)
        git("push", "-q", "origin", "develop", cwd=self.semente)
        git("fetch", "-q", "origin", cwd=self.repo)
        self.mesclar(d1)
        pontos = git("merge-base", "--all", "origin/develop", "HEAD", cwd=self.repo).split()
        self.assertEqual(len(pontos), 2, "a montagem precisa de dois merge-bases")
        resultado = self.volta()
        self.assert_base_sha(resultado, x)
        self.assertNotIn("volta: Base-sha ", resultado[2])

    def test_git_que_falha_mantem_o_anterior(self):
        """T7 (guarda): o `git merge-base --all` que falha (rc != 0) depois do merge real da develop: fica o anterior."""
        x = self.anterior()
        self.develop_andou()
        self.mesclar("origin/develop")
        falso = self.tmp / "bin-git"
        falso.mkdir()
        (falso / "git").write_text('#!/bin/sh\ncase " $* " in *" merge-base --all "*) exit 1;; esac\n'
                                   f'exec {shutil.which("git")} "$@"\n', encoding="utf-8")
        (falso / "git").chmod(0o755)
        env = com_gh_falso()
        env["PATH"] = f"{falso}{os.pathsep}{env['PATH']}"
        resultado = self.volta(env=env)
        self.assert_base_sha(resultado, x)
        self.assertNotIn(f"volta: Base-sha {x[:7]} ->", resultado[2])

    def test_ref_de_rastreio_forjada_nao_move_o_base_sha(self):
        """T8 (ataque A1): a develop do `origin` andou até Y e a branch a mesclou; depois a `origin/develop` local é forjada
        (`update-ref`) para um commit C da própria branch. O Base-sha vem do `ls-remote` (Y), nunca do ref de rastreio (C)."""
        x = self.anterior()
        y = self.develop_andou()
        self.mesclar("origin/develop")
        c = self.commitar(self.repo, {"src/app.py": "v3\n"}, "código do autor C")
        self.commitar(self.repo, {"src/app.py": "v4\n"}, "código do autor D")
        git("update-ref", "refs/remotes/origin/develop", c, cwd=self.repo)
        resultado = self.volta()
        self.assert_base_sha(resultado, y)
        self.assertNotIn(f"Base-sha: {c}", resultado[1])
        self.assertNotIn(f"-> {c[:7]}", resultado[2])
        self.assertIn(f"volta: Base-sha {x[:7]} -> {y[:7]}", resultado[2])

    def test_sem_ls_remote_mantem_o_anterior_e_avisa(self):
        """T8b (ataque A1, decisão S2): o `origin` inacessível (o `ls-remote` falha) e a `origin/develop` local adiantada por merge
        real: fica o anterior, com a linha `Base-sha mantido` no stderr."""
        x = self.anterior()
        y = self.develop_andou()
        self.mesclar("origin/develop")
        git("remote", "set-url", "origin", str(self.tmp / "nao-existe.git"), cwd=self.repo)
        resultado = self.volta()
        self.assert_base_sha(resultado, x)
        self.assertNotIn(f"-> {y[:7]}", resultado[2])
        self.assertIn("volta: Base-sha mantido (origin/develop não conferido pelo ls-remote)", resultado[2])

    def test_merge_base_lateral_fora_da_primeira_linha_mantem_o_anterior(self):
        """T9 (ataque A2): a develop do `origin` mesclou um lateral X -> L -> L2 (L2 desfaz L); a branch mescla L, que nunca foi a ponta
        da develop: o merge-base L fica fora da 1.a linha de pais da develop remota, e fica o anterior."""
        x = self.anterior()
        git("switch", "-q", "-c", "lateral", cwd=self.semente)
        lateral = self.commitar(self.semente, {"src/lateral.py": "estado intermediario\n"}, "L")
        (self.semente / "src" / "lateral.py").unlink()
        git("add", "-A", cwd=self.semente)
        git("commit", "-q", "-m", "L2 desfaz L", cwd=self.semente)
        git("switch", "-q", "develop", cwd=self.semente)
        git("merge", "-q", "--no-ff", "--no-edit", "lateral", cwd=self.semente)
        git("push", "-q", "origin", "develop", cwd=self.semente)
        git("fetch", "-q", "origin", cwd=self.repo)
        self.mesclar(lateral)
        self.assertEqual(git("merge-base", "--all", "origin/develop", "HEAD", cwd=self.repo).split(), [lateral])
        resultado = self.volta()
        self.assert_base_sha(resultado, x)
        self.assertNotIn(f"Base-sha: {lateral}", resultado[1])


class DiffVazio(Repo):
    """ACELERA-E2b (C-1 a C-8 do modelo de ameaças da 0.39): `vazio` só diz `sim` com as duas provas; o resto nunca encerra."""
    def vazio(self, *args, **extra):
        env = {k: v for k, v in ambiente_do_git().items() if k != "CI"}
        env.update(HOME=str(self.tmp / "home"), **extra)
        r = subprocess.run([sys.executable, "-I", str(FORGE_CHECK), "--raiz", str(self.repo), "vazio", *args],
                           capture_output=True, text=True, env=env, timeout=60)
        return r.returncode, r.stdout.strip()

    def develop_com(self, arquivos):
        self.commitar(self.semente, arquivos, "squash")
        git("push", "-q", "origin", "develop", cwd=self.semente)
        git("fetch", "-q", "origin", cwd=self.repo)

    def test_squash_na_develop_da_sim_com_os_tres_sha40_sem_mexer_no_repositorio(self):
        self.develop_com({"src/app.py": "v2\n"})
        estado = lambda: (git("status", "--porcelain", cwd=self.repo), git("for-each-ref", cwd=self.repo))  # noqa: E731
        antes = estado()
        rc, saida = self.vazio("--ref", "melhoria/x")
        self.assertEqual(rc, 0, saida)
        self.assertRegex(saida, r"^vazio: sim ref [0-9a-f]{40} base [0-9a-f]{40} árvore [0-9a-f]{40} ")
        self.assertEqual(estado(), antes)
        _, _, erro = self.gerar("--etapa", "codigo")
        self.assertIn("estado: diff vazio contra origin/develop", erro)

    def test_arquivo_a_mais_conflito_e_squash_seguido_de_mudanca_dao_nao(self):
        self.develop_com({"src/app.py": "v2\n"})
        self.commitar(self.repo, {"src/b.py": "b\n"}, "a mais")
        self.assertEqual(self.vazio("--ref", "melhoria/x"), (1, "vazio: não (1 arquivos)"))
        self.develop_com({"src/m.py": "a\nb\nc\nd\ne\n"})
        git("switch", "-q", "-c", "z", "origin/develop", cwd=self.repo)  # (b): mescla limpa com a árvore da base, arquivo diferente
        self.commitar(self.repo, {"src/m.py": "A\nb\nc\nd\ne\n"}, "z")
        self.develop_com({"src/m.py": "A\nb\nc\nd\nE\n"})
        self.assertEqual(self.vazio("--ref", "z"), (1, "vazio: não (1 arquivos)"))
        git("switch", "-q", "melhoria/x", cwd=self.repo)
        git("reset", "-q", "--hard", "HEAD~1", cwd=self.repo)
        self.develop_com({"src/app.py": "outra\n"})
        self.assertEqual(self.vazio("--ref", "melhoria/x"), (1, "vazio: não (conflito)"))

    def test_mesclada_e_revertida_da_nao(self):
        git("push", "-q", "origin", "melhoria/x", cwd=self.repo)
        git("fetch", "-q", "origin", cwd=self.semente)
        git("merge", "-q", "--no-ff", "-m", "merge", "origin/melhoria/x", cwd=self.semente)
        git("revert", "--no-edit", "-m", "1", "HEAD", cwd=self.semente)
        git("push", "-q", "origin", "develop", cwd=self.semente)
        git("fetch", "-q", "origin", cwd=self.repo)
        rc, saida = self.vazio("--ref", "melhoria/x")
        self.assertEqual(rc, 1, saida)

    def test_ref_ilegivel_base_fora_ref_igual_a_base_e_local_atras_nao_verificam(self):
        git("branch", "y", "origin/develop", cwd=self.repo)
        sonda = self.tmp / "p"
        for args, motivo in ((["--ref=-x"], "ref ilegível"), ([f"--ref=--output={sonda}"], "ref ilegível"),
                             (["--ref", "melhoria/x", "--base", "melhoria/x"], "base fora do fluxo"),
                             (["--ref", "origin/develop"], "a ref é a base"), (["--ref", "y"], "a ref é a base")):
            with self.subTest(args=args):
                self.assertEqual(self.vazio(*args), (2, f"vazio: não verificável ({motivo})"))
        self.assertFalse(sonda.exists())
        self.develop_com({"src/app.py": "v2\n"})
        self.commitar(self.repo, {"src/c.py": "c\n"}, "enviado de outra worktree")
        git("push", "-q", "origin", "melhoria/x", cwd=self.repo)
        git("reset", "-q", "--hard", "HEAD~1", cwd=self.repo)
        self.assertEqual(self.vazio("--ref", "melhoria/x"), (2, "vazio: não verificável (local e origin divergem)"))

    def test_git_sem_write_tree_ou_com_falha_nao_verifica(self):
        falso = self.tmp / "bin"
        falso.mkdir()
        (falso / "git").write_text(f'#!/bin/sh\nfor a; do [ "$a" = "$FALHA" ] && exit 129; done\nexec {shutil.which("git")} "$@"\n')
        (falso / "git").chmod(0o755)
        self.develop_com({"src/app.py": "v2\n"})
        for falha, motivo in (("merge-tree", "git sem merge-tree --write-tree ou com falha"), ("merge-base", "git com falha"),
                              ("--literal-pathspecs", "git com falha")):
            with self.subTest(falha=falha):
                self.assertEqual(self.vazio("--ref", "melhoria/x", FALHA=falha, PATH=f"{falso}{os.pathsep}{os.environ['PATH']}"),
                                 (2, f"vazio: não verificável ({motivo})"))


if __name__ == "__main__":
    unittest.main()
