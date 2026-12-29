"""bin/forge-copia: os registros que o Forge grava em .forge/run/ não seguram a cópia terminada (COPIA-LIMPAR-PYCACHE, v049
E1.3986, corte 1 do COPIA-LEVE-DISCO). Seis nomes exatos, lista fechada; qualquer outra coisa segue segurando, salvo o
parecer igual ao já enviado (E1.3987, corte 2). O gh é o falso do test_forge_copia_varrer (sem rede, R-CUSTO)."""
import ctypes
import io
import os
import resource
import shutil
import signal
import subprocess
import sys
import unittest
from contextlib import redirect_stderr
from importlib.machinery import SourceFileLoader
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_forge_copia_varrer  # noqa: E402  (pelo módulo: a classe importada pelo nome rodaria aqui de novo)
from ambiente_git import sem_manutencao  # noqa: E402

COBRE = ("bin/forge-copia",)
SEIS = ("testes.log", "erros.log", "pesado.json", ".trava", "comandos.jsonl", ".gitignore")
PRESA = "mudança ou arquivo novo (ou ignorado)"
AVISO = "aviso do `git status`"
LIBC = ctypes.CDLL(None, use_errno=True)


def sem_privilegio():
    """No filho, como root: tira do limite as capacidades que leem apesar do modo (CAP_DAC_OVERRIDE e CAP_DAC_READ_SEARCH), e o exec
    as perde. Fora do root (o CI) o modo já barra. Se não der para tirar, levanta: o teste reprova, nunca pula."""
    if os.geteuid() == 0:
        for capacidade in (1, 2):
            if LIBC.prctl(24, capacidade, 0, 0, 0):  # PR_CAPBSET_DROP
                raise OSError(ctypes.get_errno(), "prctl(PR_CAPBSET_DROP)")


class BaseRegistros(test_forge_copia_varrer.BaseVarrer):
    def setUp(self):
        super().setUp()
        (self.origem / "lido").write_text("a\n")
        self.git(self.origem, "add", "lido")
        self.commit(self.origem)
        self.git(self.origem, "update-ref", "refs/remotes/origin/develop", "HEAD")

    def commit(self, d):
        self.git(d, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "c")

    def com_registros(self, nome, ignora=".forge\n.env\n"):
        """Cópia de item terminado, com os seis registros em .forge/run/ e o último uso há 2 h."""
        d = self.novo(nome)
        (d / ".git" / "info" / "exclude").write_text(ignora)
        run = d / ".forge" / "run"
        run.mkdir(parents=True)
        for n in SEIS:
            (run / n).write_text("x\n")
        return self.envelhecer(d)

    def segura(self, d, motivo=PRESA):
        r = self.copia("limpar", str(d))
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn(motivo, r.stderr)
        self.assertTrue((d / ".git").is_dir())


class RegistrosDoForge(BaseRegistros):
    def test_t1_so_com_os_seis_registros_a_copia_sai(self):
        d = self.com_registros("c1")
        linha = self.varrer()["c1"]
        self.assertTrue(linha.startswith("sairia "), linha)
        r = self.copia("limpar", str(d))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(d.exists())

    def test_t1_o_varrer_apagar_tira_a_copia_e_poupa_a_de_uso_recente(self):
        velha, nova = self.com_registros("velha"), self.com_registros("nova")
        (nova / ".forge" / "run" / "testes.log").write_text("agora\n")
        r = self.copia("varrer", "--apagar")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(velha.exists(), r.stdout)
        self.assertTrue(nova.is_dir(), r.stdout)

    def test_t2_t3_outro_nome_ou_outra_pasta_segura(self):
        for i, arq in enumerate((".forge/run/outro.txt", ".forge/run/autoria.jsonl", ".forge/run/x/run.json",
                                 ".forge/run/sub/testes.log", ".forge/run-x/testes.log", ".forge/testes.log",
                                 "sub/.forge/run/testes.log", ".forge/run/testes.log\n", ".forge/run/testes.log.1")):
            with self.subTest(arq=arq):
                d = self.com_registros(f"c{i}")
                (d / arq).parent.mkdir(parents=True, exist_ok=True)
                (d / arq).write_text("trabalho\n")
                self.segura(d)

    def test_t3_pasta_ou_repositorio_com_nome_de_registro_segura(self):
        for nome in ("pasta", "repositorio"):
            with self.subTest(nome=nome):
                d = self.com_registros(nome)
                alvo = d / ".forge" / "run" / "testes.log"
                alvo.unlink()
                alvo.mkdir()
                if nome == "repositorio":
                    self.git(alvo, "init", "-q")
                    self.commit(alvo)
                else:
                    (alvo / "nota.txt").write_text("trabalho\n")
                self.segura(d)

    def test_t4_registro_que_o_git_nao_ignora_segura(self):
        d = self.com_registros("c1", ignora="")
        for n in SEIS[1:]:
            (d / ".forge" / "run" / n).unlink()
        self.assertEqual(self.git(d, "status", "--porcelain", "-uall").stdout, "?? .forge/run/testes.log\n")
        self.segura(d)

    def test_t5_trabalho_ao_lado_dos_registros_segura(self):
        def guarda(d):
            (d / "lido").write_text("b\n")
            self.git(d, "-c", "user.name=t", "-c", "user.email=t@t", "stash", "push", "-q")

        casos = {"env": (lambda d: (d / ".env").write_text("x\n"), PRESA),
                 "mudanca": (lambda d: (d / "lido").write_text("b\n"), PRESA),
                 "commit": (self.commit, "commit fora da origem"),
                 "stash": (guarda, "tem stash;")}
        for nome, (suja, motivo) in casos.items():
            with self.subTest(nome=nome):
                d = self.com_registros(nome)
                suja(d)
                self.segura(d, motivo)

    def test_t6_link_no_lugar_da_pasta_segura_e_o_alvo_fica(self):
        for nome in (".forge/run", ".forge"):
            with self.subTest(nome=nome):
                d = self.com_registros(f"c{len(nome)}")
                alvo = self.fora / f"alvo{len(nome)}"
                (d / nome).rename(alvo)
                (d / nome).symlink_to(alvo)
                self.segura(d)
                self.assertEqual(len([a for a in alvo.rglob("*") if a.is_file()]), len(SEIS))


class BaseSemLeitura(BaseRegistros):
    def copia(self, *a, cwd=None):
        return subprocess.run([sys.executable, *test_forge_copia_varrer.proc_legivel.programa(test_forge_copia_varrer.BIN), *a], cwd=cwd or self.origem, env=self.env,
                              capture_output=True, text=True, preexec_fn=sem_privilegio)

    def fechar(self, p):
        """Modo 000; o modo volta no fim, para a limpeza do teste."""
        modo = p.stat().st_mode
        p.chmod(0)
        self.addCleanup(lambda: p.exists() and p.chmod(modo))
        return p


class LeituraNegada(BaseSemLeitura):
    """O que a limpeza não consegue ler segura a cópia (review A1 e A2, segurança A1 e QA A1 do PR 1824)."""

    def negar(self, d, pasta):
        """`pasta` com um trabalho dentro e modo 000."""
        p = d / pasta
        p.mkdir(parents=True, exist_ok=True)
        (p / "trabalho.txt").write_text("trabalho\n")
        self.envelhecer(d)  # antes do modo: o uso recente não esconde o motivo
        return self.fechar(p)

    def test_s1_s3_pasta_sem_leitura_segura_com_o_motivo(self):
        pastas = (".forge/run/sub", ".forge/pareceres", "dados")
        for i, pasta in enumerate(pastas):
            self.negar(self.com_registros(f"c{i}", ignora=".forge\ndados\n"), pasta)
        linhas = self.varrer()
        for i, pasta in enumerate(pastas):
            with self.subTest(pasta=pasta):
                self.assertFica(linhas, f"c{i}", AVISO)
                self.assertIn(pasta, linhas[f"c{i}"])
                self.segura(self.wt / f"c{i}", AVISO)

    def test_s2_o_varrer_apagar_nao_perde_o_trabalho_quando_a_permissao_volta(self):
        d = self.com_registros("c1")
        sub = self.negar(d, ".forge/run/sub")
        for modo, motivo in ((0, AVISO), (0o755, PRESA)):
            sub.chmod(modo)
            r = self.copia("varrer", "--apagar")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn(motivo, r.stdout)
            self.assertTrue(d.is_dir(), r.stdout)
        self.assertEqual((sub / "trabalho.txt").read_text(), "trabalho\n")

    def test_copia_sem_registros_com_pasta_sem_leitura_segura(self):
        d = self.novo("c1")
        (d / ".git" / "info" / "exclude").write_text("dados\n")
        self.negar(d, "dados")
        self.assertFica(self.varrer(), "c1", AVISO)
        self.segura(d, AVISO)

    def test_pasta_de_registros_sem_leitura_segura_so_a_copia_dela(self):
        presa, livre = self.com_registros("a-presa"), self.com_registros("b-livre")
        self.negar(presa, ".forge/run")
        linhas = self.varrer()
        self.assertFica(linhas, "a-presa", "que não consegui ler")
        self.assertTrue(linhas["b-livre"].startswith("sairia "), linhas["b-livre"])
        r = self.copia("varrer", "--apagar")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((presa.is_dir(), livre.exists()), (True, False), r.stdout)

    def test_o_aviso_do_git_diz_o_que_fazer(self):
        d = self.com_registros("c1", ignora=".forge\ndados\n")
        self.negar(d, "dados")
        self.segura(d, "corrija o que o aviso aponta")


class GitAninhado(BaseSemLeitura):
    """COPIA-GIT-ANINHADO: o que o git cala com rc 0 e sem aviso segura a cópia (review A4, segurança A2 e QA A3 do PR 1824)."""

    def aninhar(self, d, pasta="dados"):
        """Repositório com um commit e nenhum arquivo na árvore; devolve o .git dele."""
        (d / pasta).mkdir(exist_ok=True)
        self.git(d / pasta, "init", "-q")
        self.commit(d / pasta)
        return d / pasta / ".git"

    def test_repositorio_aninhado_ilegivel_fica_nas_duas_rodadas_e_o_commit_sobrevive(self):
        fechados = {}
        for i, (parte, ignorada) in enumerate((p, ig) for p in ("", "HEAD", "objects") for ig in (True, False)):
            d = self.com_registros(f"c{i}", ignora=".forge\ndados\n" if ignorada else ".forge\n")
            alvo = self.aninhar(d) / parte
            fechados[d] = alvo, alvo.stat().st_mode
            self.fechar(alvo)
        linhas = self.varrer()
        for d in fechados:
            self.assertFica(linhas, d.name, "repositório aninhado")
            self.segura(d, "repositório aninhado")
        for volta in (False, True):  # a 2ª rodada, com a permissão de volta, é a que terminaria o .lixo/
            for alvo, modo in fechados.values():
                alvo.chmod(modo if volta else 0)
            r = self.copia("varrer", "--apagar")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual([d.name for d in fechados if not d.is_dir()], [], r.stdout)
        for d in fechados:
            self.assertEqual(self.git(d / "dados", "log", "--format=%s").stdout, "c\n")

    def test_git_aninhado_legivel_que_o_status_nao_mostra_segura(self):
        def rastreada(d):  # ao lado de arquivo versionado, o status pula o .git calado
            self.aninhar(d, "pasta")

        def arquivo(d):
            (d / "pasta" / ".git").write_text("gitdir: /nao/existe\n")

        def link(d):
            (d / "pasta" / ".git").symlink_to("/nao/existe")

        for caso in (rastreada, arquivo, link):
            with self.subTest(caso=caso.__name__):
                d = self.com_pasta(caso.__name__)
                caso(d)
                self.assertEqual(self.git(d, "status", "--porcelain", "-uall").stdout, "")
                self.segura(d, "repositório aninhado")

    def com_pasta(self, nome):
        """Cópia com `pasta/a`, `atalho` (link para um repositório de fora) e `quebrado` (link sem alvo) versionados e enviados."""
        if not (self.origem / "pasta").exists():
            (self.fora / "outro").mkdir()
            self.git(self.fora / "outro", "init", "-q")
            (self.origem / "pasta").mkdir()
            (self.origem / "pasta" / "a").write_text("a\n")
            (self.origem / "atalho").symlink_to(self.fora / "outro")
            (self.origem / "quebrado").symlink_to("/nao/existe")
            self.git(self.origem, "add", "pasta", "atalho", "quebrado")
            self.commit(self.origem)
            self.git(self.origem, "update-ref", "refs/remotes/origin/develop", "HEAD")
        return self.com_registros(nome)

    def test_link_versionado_nao_e_seguido_e_a_copia_sai(self):
        d = self.com_pasta("c1")
        self.assertTrue((d / "atalho" / ".git").is_dir())
        r = self.copia("limpar", str(d))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((d.exists(), (self.fora / "outro" / ".git").is_dir()), (False, True))

    def test_git_da_copia_sem_leitura_segura(self):
        """O commit só no reflog e a worktree ligada: sem ler a pasta ou o arquivo, o rev-list e o worktree list calam."""
        def reflog(d):
            novo = self.git(d, "-c", "user.name=t", "-c", "user.email=t@t", "commit-tree", "HEAD^{tree}", "-m", "c").stdout.strip()
            self.git(d, "update-ref", "--create-reflog", "refs/heads/outra", novo)
            self.git(d, "update-ref", "refs/heads/outra", "HEAD")  # só o reflog de `outra` guarda o commit

        def ligada(d):
            alvo = self.fora / f"ligada-{d.name}"
            self.git(d, "worktree", "add", "-q", "--detach", str(alvo))
            self.commit(alvo)

        casos = ((reflog, "logs", "pasta que não abre"), (reflog, "logs/refs/heads", "pasta que não abre"),
                 (reflog, "logs/refs/heads/outra", "arquivo sem leitura"), (ligada, "worktrees", "pasta que não abre"),
                 (ligada, "worktrees/{}", "pasta que não abre"), (ligada, "worktrees/{}/gitdir", "arquivo sem leitura"))
        for i, (suja, parte, motivo) in enumerate(casos):
            with self.subTest(parte=parte):
                d = self.com_registros(f"c{i}")
                suja(d)
                self.envelhecer(d)
                self.fechar(d / ".git" / parte.format(f"ligada-{d.name}"))
                self.segura(d, motivo)


class WorktreeLigadaCalada(BaseSemLeitura):
    """O registro de worktree que o git pula com rc 0 e a administração da worktree sem leitura (segurança A3 e A4 e review A5 do PR 1824)."""

    def ligar(self, d):
        """Worktree ligada ao clone `d`, em --detach e com um commit que só ela tem; devolve (a pasta dela, o registro)."""
        alvo = self.fora / f"ligada-{d.name}"
        self.git(d, "worktree", "add", "-q", "--detach", str(alvo))
        self.commit(alvo)
        self.envelhecer(d)
        return alvo, d / ".git" / "worktrees" / alvo.name

    def calada(self, d):
        """O git de agora não lista a ligada nem o commit dela."""
        self.assertEqual(self.git(d, "worktree", "list", "--porcelain").stdout.count("worktree "), 1)
        self.assertEqual(self.git(d, "rev-list", "--all", "--reflog", "--not", "--remotes").stdout, "")

    def test_s7_move_sem_espaco_deixa_gitdir_vazio_e_o_clone_fica(self):
        d = self.com_registros("c1")
        alvo, registro = self.ligar(d)
        movida = self.fora / "movida"
        subprocess.run(["git", "worktree", "move", str(alvo), str(movida)], cwd=d, env=sem_manutencao(self.env), capture_output=True,
                       preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_FSIZE, (0, 0)))  # nada se grava, como no disco cheio
        self.assertEqual((registro / "gitdir").stat().st_size, 0)
        self.calada(d)
        r = self.copia("varrer", "--apagar")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("registro de worktree ligada", r.stdout)
        self.assertEqual(self.git(movida, "log", "-1", "--format=%s").stdout, "c\n")

    def test_s8_gitdir_vazio_ou_ausente_segura_o_clone(self):
        for nome, estragar in (("vazio", lambda g: g.write_text("")), ("ausente", lambda g: g.unlink())):
            with self.subTest(gitdir=nome):
                d = self.com_registros(nome)
                estragar(self.ligar(d)[1] / "gitdir")
                self.calada(d)
                self.assertFica(self.varrer(), nome, "registro de worktree ligada")
                self.segura(d, "registro de worktree ligada")

    def test_worktrees_que_e_link_ou_arquivo_segura_e_a_pasta_vazia_nao(self):
        (self.fora / "vazia").mkdir()
        for nome, por in (("link", lambda w: w.symlink_to(self.fora / "vazia")), ("arquivo", lambda w: w.write_text("x\n"))):
            with self.subTest(nome=nome):
                d = self.com_registros(nome)
                por(d / ".git" / "worktrees")
                self.segura(d, "registro de worktree ligada")
        d = self.com_registros("vazia")
        (d / ".git" / "worktrees").mkdir()
        r = self.copia("limpar", str(d))
        self.assertEqual((r.returncode, d.exists()), (0, False), r.stderr)

    def test_clone_com_a_ligada_removida_sai(self):
        d = self.com_registros("c1")
        alvo = self.fora / "ligada"
        self.git(d, "worktree", "add", "-q", "--detach", str(alvo))
        self.git(d, "worktree", "remove", str(alvo))
        self.envelhecer(d)
        r = self.copia("limpar", str(d))
        self.assertEqual((r.returncode, d.exists()), (0, False), r.stderr)

    def test_git_que_e_link_para_pasta_de_fora_tambem_e_conferido(self):
        d = self.com_registros("c1")
        fora = self.fora / "git-c1"
        shutil.move(d / ".git", fora)
        (d / ".git").symlink_to(fora)
        self.fechar(fora / "logs")
        self.segura(d, "pasta que não abre")

    def test_a5_link_sem_alvo_no_git_diz_que_e_link(self):
        d = self.com_registros("c1")
        (d / ".git" / "hooks").mkdir(exist_ok=True)
        (d / ".git" / "hooks" / "pre-commit").symlink_to("/nao/existe")
        self.segura(d, "link sem alvo")
        self.segura(d, "apague o link ou refaça o alvo")

    def worktree(self, nome, solto=False):
        """Worktree do principal, com os registros; com `solto`, um commit feito em --detach que só o reflog dela guarda."""
        w = self.wt / nome
        self.assertEqual(self.copia("worktree", str(w), "--branch", f"melhoria/{nome}").returncode, 0)
        (self.origem / ".git" / "info" / "exclude").write_text(".forge\n")
        (w / ".forge" / "run").mkdir(parents=True, exist_ok=True)
        for n in SEIS:
            (w / ".forge" / "run" / n).write_text("x\n")
        if solto:
            self.git(w, "switch", "-q", "--detach")
            self.commit(w)
            self.git(w, "switch", "-q", f"melhoria/{nome}")
        return self.envelhecer(w), Path(self.git(w, "rev-parse", "--absolute-git-dir").stdout.strip())

    def test_s9_administracao_da_worktree_sem_leitura_segura(self):
        (self.home.parent / "falsos" / "gh").write_text(test_forge_copia_varrer.GH_ENVIADAS)
        (self.home.parent / "abertos").write_text("")
        self.env["GH_ABERTOS"] = str(self.home.parent / "abertos")
        self.worktree("w-legivel", solto=True)
        self.worktree("w-limpa")
        for nome, parte in (("w-arquivo", "logs/HEAD"), ("w-pasta", "logs")):
            self.fechar(self.worktree(nome, solto=True)[1] / parte)
        r = self.copia("varrer", "--enviadas", "--apagar")
        self.assertEqual(r.returncode, 0, r.stderr)
        linhas = {lin.split("'")[1]: lin for lin in r.stdout.splitlines() if "'" in lin}
        for nome, motivo in (("w-legivel", "commit fora dos ramos vivos"), ("w-arquivo", "arquivo sem leitura"),
                             ("w-pasta", "pasta que não abre")):
            self.assertFica(linhas, nome, motivo)
            self.assertTrue((self.wt / nome / ".git").is_file())
        self.assertFalse((self.wt / "w-limpa").exists(), r.stdout)


class ParecerPublicado(BaseSemLeitura):
    """COPIA-LEVE-DISCO, corte 2 (v049 E1.3987): o parecer de .forge/pareceres/<pedido>/<tipo>.md só deixa de segurar a cópia com os
    mesmos bytes num arquivo comum da árvore do HEAD, que o resto da conferência já exige na origem."""
    no_processo = test_forge_copia_varrer.Apagar.no_processo
    ARQ = ".forge/pareceres/v1/review.md"
    CORPO = b"parecer: aprovado\n"

    def setUp(self):
        super().setUp()
        self.publicar("docs/reviews/v1.md", self.CORPO)

    def publicar(self, nome, dados):
        p = self.origem / nome
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(dados)
        self.enviar(nome)

    def enviar(self, nome):
        self.git(self.origem, "add", nome)
        self.commit(self.origem)
        self.git(self.origem, "update-ref", "refs/remotes/origin/develop", "HEAD")

    def com_parecer(self, nome, dados=CORPO, arq=ARQ, ignora=".forge\n"):
        d = self.com_registros(nome, ignora)
        (d / arq).parent.mkdir(parents=True, exist_ok=True)
        (d / arq).write_bytes(dados)
        return d

    def sai(self, d):
        r = self.copia("limpar", str(d))
        self.assertEqual((r.returncode, d.exists()), (0, False), r.stderr)

    def direto(self, d, mod=None):
        """A prova chamada direto, como se o arquivo mudasse depois do status; presa numa FIFO, o alarme reprova (nunca um OSError)."""
        def preso(*_):
            raise AssertionError("a leitura do parecer ficou presa")

        mod = mod or SourceFileLoader("forge_copia_parecer", str(test_forge_copia_varrer.BIN)).load_module()
        antes = signal.signal(signal.SIGALRM, preso)
        signal.alarm(20)
        try:
            with mock.patch.dict(os.environ, self.env, clear=True):
                return mod.publicado(["git", *mod.BLINDADO, "-C", str(d)], str(d), f"!! {self.ARQ}")
        finally:
            signal.alarm(0)
            signal.signal(signal.SIGALRM, antes)

    def test_p1_parecer_igual_ao_enviado_nao_segura(self):
        for i, tipo in enumerate(("review", "revisao-seguranca", "revisao-devops", "qa")):
            for ignora in (".forge\n", ".forge/run\n"):  # no projeto, a .forge/pareceres não é ignorada (`?? `)
                with self.subTest(tipo=tipo, ignora=ignora):
                    d = self.com_parecer(f"c{i}{len(ignora)}", arq=f".forge/pareceres/v1/{tipo}.md", ignora=ignora)
                    self.assertTrue(self.varrer()[d.name].startswith("sairia "))
                    self.sai(d)

    def test_p1_o_varrer_apagar_tira_a_copia_pela_sombra(self):
        igual, outro = self.com_parecer("igual"), self.com_parecer("outro", b"parecer: reprovado\n")
        r = self.copia("varrer", "--apagar")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((igual.exists(), outro.is_dir()), (False, True), r.stdout)

    def test_p1_igual_a_arquivo_executavel_do_head_sai(self):
        (self.origem / "exec").write_bytes(b"executavel\n")
        (self.origem / "exec").chmod(0o755)
        self.enviar("exec")
        self.assertIn("100755 ", self.git(self.origem, "ls-tree", "HEAD", "exec").stdout)
        self.sai(self.com_parecer("c1", b"executavel\n"))

    def test_p2_um_byte_diferente_segura(self):
        crlf = self.CORPO.replace(b"\n", b"\r\n")
        for i, dados in enumerate((self.CORPO[:-1], self.CORPO + b"\n", b"", crlf)):
            with self.subTest(dados=dados):
                self.segura(self.com_parecer(f"c{i}", dados))
        (self.home / ".gitconfig").write_text("[core]\n\tautocrlf = input\n")
        self.segura(self.com_parecer("autocrlf", crlf))
        self.publicar(".gitattributes", b"*.md text eol=lf\n")
        self.segura(self.com_parecer("atributo", crlf))

    def test_p2_igual_ao_alvo_de_um_link_do_head_segura(self):
        (self.origem / "atalho").symlink_to("lido")
        self.enviar("atalho")
        self.segura(self.com_parecer("c1", b"lido"))

    def test_p3_igual_so_a_commit_nao_enviado_segura(self):
        d = self.com_parecer("c1", b"so aqui\n")
        (d / "docs" / "reviews" / "v2.md").write_bytes(b"so aqui\n")
        self.git(d, "add", "docs/reviews/v2.md")
        self.commit(d)
        self.assertTrue(self.direto(d))  # está no HEAD: quem segura é a conferência do commit
        self.segura(d, "commit fora da origem")

    def test_p4_outro_nome_tipo_ou_pasta_segura(self):
        outros = (b"v1/notas.md", b"v1/sub/review.md", b"v1/review.md\n", b"v1/review.md\r", b"v1/review.md.bak", b"review.md",
                  b"-v1/review.md", b".v1/review.md", b"v\xff/qa.md", b"v1\n/qa.md", b"../pareceres-x/v1/review.md", b"../../sub/v1/qa.md")
        for i, outro in enumerate(outros):
            with self.subTest(outro=outro):
                d = self.com_parecer(f"c{i}", ignora=".forge\nsub\n")  # com o parecer certo ao lado
                p = os.path.join(os.fsencode(d / ".forge" / "pareceres"), outro)
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p, "wb") as f:
                    f.write(self.CORPO)
                self.segura(d)

    def test_p4_parecer_no_indice_segura(self):
        d = self.com_parecer("c1")
        self.git(d, "add", "-f", self.ARQ)
        self.assertEqual(self.git(d, "status", "--porcelain").stdout, f"A  {self.ARQ}\n")
        self.segura(d)

    def test_p5_link_em_cada_nivel_segura_e_o_alvo_fica(self):
        for i, nivel in enumerate((".forge", ".forge/pareceres", ".forge/pareceres/v1", self.ARQ)):
            with self.subTest(nivel=nivel):
                d, alvo = self.com_parecer(f"c{i}"), self.fora / f"alvo{i}"
                self.assertTrue(self.direto(d))
                shutil.move(d / nivel, alvo)
                (d / nivel).symlink_to(alvo)
                self.assertEqual((d / self.ARQ).read_bytes(), self.CORPO)
                self.assertFalse(self.direto(d))
                self.segura(d)
                self.assertEqual((d / self.ARQ).read_bytes(), self.CORPO)

    def test_p5_fifo_posta_depois_do_status_segura_sem_pendurar(self):
        d = self.com_parecer("c1")
        (d / self.ARQ).unlink()
        os.mkfifo(d / self.ARQ)
        self.assertFalse(self.direto(d))

    def test_p5_acima_de_1_mib_segura(self):
        for tamanho in (1024 * 1024, 1024 * 1024 + 1):
            with self.subTest(tamanho=tamanho):
                dados = b"x" * tamanho
                self.publicar(f"docs/{tamanho}.md", dados)
                d = self.com_parecer(f"c{tamanho}", dados)
                if tamanho > 1024 * 1024:
                    self.segura(d)
                else:
                    self.sai(d)

    def test_p6_leitura_que_falha_segura(self):
        d = self.com_parecer("arquivo")
        self.fechar(d / self.ARQ)
        self.segura(d)
        d = self.com_parecer("arvore")
        mod = SourceFileLoader("forge_copia_ls_tree", str(test_forge_copia_varrer.BIN)).load_module()
        ler = mod.ler
        with mock.patch.object(mod, "ler", side_effect=lambda *a: (128, ler(*a)[1])):  # a árvore sai inteira, e o git diz que falhou
            self.assertFalse(self.direto(d, mod))
        self.git(d, "symbolic-ref", "HEAD", "refs/heads/nada")
        self.assertFalse(self.direto(d))

    def test_p7_parecer_trocado_depois_da_conferencia_segura(self):
        def troca(d):
            (Path(d) / self.ARQ).write_bytes(b"trabalho novo\n")

        casos = {"limpar": {"apagar": lambda g, real, *_: troca(real)}, "antes": {"remover": lambda *a: troca(self.wt / a[2])},
                 "depois": {"mesma": lambda dentro, *_: troca(dentro)}}  # o `mesma` roda logo depois da troca de nome para o .lixo
        for nome, antes in casos.items():
            with self.subTest(nome=nome):
                d = self.com_parecer(nome)
                argv = ("limpar", str(d)) if nome == "limpar" else ("varrer", "--apagar")
                with redirect_stderr(io.StringIO()) as erro:
                    rc, saida, _ = self.no_processo(antes, argv)
                self.assertEqual(rc, 2 if nome == "limpar" else 0, saida)
                self.assertIn("mudou", saida + erro.getvalue())
                self.assertEqual((d / self.ARQ).read_bytes(), b"trabalho novo\n")
                shutil.rmtree(d)

    def test_a9_arvore_trocada_por_git_replace_segura(self):
        d = self.com_parecer("c1", b"nunca enviado\n")
        velha = self.git(d, "rev-parse", "HEAD:docs/reviews").stdout.strip()
        (d / "docs" / "reviews" / "v2.md").write_bytes(b"nunca enviado\n")
        self.git(d, "add", "docs/reviews/v2.md")
        nova = self.git(d, "rev-parse", self.git(d, "write-tree").stdout.strip() + ":docs/reviews").stdout.strip()
        self.git(d, "replace", velha, nova)
        self.envelhecer(d)
        self.assertIn("docs/reviews/v2.md", self.git(d, "ls-tree", "-r", "HEAD").stdout)
        self.assertNotIn("v2.md", self.git(d, "status", "--porcelain").stdout)  # o git comum não vê nada
        self.assertFalse(self.direto(d))
        self.segura(d)


class HistoricoTrocado(BaseSemLeitura):
    """COPIA-LIMPAR-PYCACHE (v049 E1.4097): a cópia com qualquer entrada em refs/replace fica, no limpar e no varrer, em clone e em
    worktree: a conferência lê o histórico real, e o objeto da troca pode só existir ali."""
    no_processo = test_forge_copia_varrer.Apagar.no_processo
    MOTIVO = "histórico trocado por `git replace`"

    def nova(self, tipo, nome=None):
        """A cópia terminada; na worktree, as refs/replace são do principal."""
        nome = nome or tipo
        if tipo == "clone":
            return self.com_registros(nome)
        d = self.wt / nome
        r = self.copia("worktree", str(d), "--branch", f"melhoria/{nome}")
        self.assertEqual(r.returncode, 0, r.stderr)
        return self.envelhecer(d)

    def trocas(self, d):
        return Path(os.path.join(d, self.git(d, "rev-parse", "--git-path", "refs/replace").stdout.removesuffix("\n")))

    def trocar_arvore(self, d):
        """A árvore do HEAD trocada por uma com um arquivo nunca enviado, e o índice igual ao HEAD real."""
        velha = self.git(d, "rev-parse", "HEAD^{tree}").stdout.strip()
        (d / "novo.md").write_text("nunca enviado\n")
        self.git(d, "add", "novo.md")
        nova = self.git(d, "write-tree").stdout.strip()
        self.git(d, "rm", "-q", "-f", "--cached", "novo.md")
        (d / "novo.md").unlink()
        self.git(d, "replace", velha, nova)

    def fica_nas_duas(self, d):
        self.envelhecer(d)
        self.assertFica(self.varrer(), d.name, self.MOTIVO)
        r = self.copia("varrer", "--apagar")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(d.is_dir(), r.stdout)
        (self.wt / ".lixo").rmdir()  # vazia: nada foi apagado
        r = self.copia("limpar", str(d))
        self.assertEqual((r.returncode, d.is_dir()), (2, True), r.stderr)
        self.assertIn(self.MOTIVO, r.stderr)

    def test_a_copia_com_a_arvore_do_head_trocada_fica_e_sem_a_troca_sai(self):
        for tipo in ("clone", "worktree"):
            for empacotada in (False, True):
                with self.subTest(tipo=tipo, empacotada=empacotada):
                    d = self.nova(tipo, f"{tipo}{empacotada:d}")
                    self.trocar_arvore(d)
                    self.assertEqual(self.git(d, "--no-replace-objects", "status", "--porcelain").stdout, "")
                    if empacotada:
                        self.git(d, "pack-refs", "--all", "--prune")
                        self.assertFalse(self.trocas(d).exists() and os.listdir(self.trocas(d)))
                    self.fica_nas_duas(d)
                    self.git(d, "replace", "-d", self.git(d, "replace", "-l").stdout.strip())
                    r = self.copia("limpar", str(d))
                    self.assertEqual((r.returncode, d.exists()), (0, False), r.stderr)
                    if tipo == "worktree":  # ela sai pelo .lixo, que a volta seguinte contaria
                        (self.wt / ".lixo").rmdir()

    def test_outro_espaco_de_trocas_no_ambiente_segura(self):
        """v049 E1.4101: com o GIT_REPLACE_REF_BASE a troca mora fora de refs/replace; qualquer valor segura, mesmo o vazio."""
        for tipo in ("clone", "worktree"):
            for valor in ("refs/outra/", ""):
                with self.subTest(tipo=tipo, valor=valor):
                    d = self.nova(tipo, f"{tipo}{len(valor)}")
                    self.trocar_arvore(d)
                    velha = self.git(d, "replace", "-l").stdout.strip()
                    self.git(d, "update-ref", f"refs/outra/{velha}", self.git(d, "rev-parse", f"refs/replace/{velha}").stdout.strip())
                    self.git(d, "replace", "-d", velha)
                    with mock.patch.dict(self.env, GIT_REPLACE_REF_BASE=valor):
                        self.assertNotEqual(self.git(d, "status", "--porcelain").stdout, "")  # o git comum aceita a troca
                        self.fica_nas_duas(d)
                    self.git(d, "update-ref", "-d", f"refs/outra/{velha}")

    def test_enxerto_que_esconde_commit_nao_enviado_segura(self):
        """v049 E1.4101: o enxerto faz a origem parecer filha do commit local, e o parecer igual ao dele passaria por enviado."""
        self.env.update(GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="advice.graftFileDeprecated", GIT_CONFIG_VALUE_0="false")  # sem o aviso
        for tipo in ("clone", "worktree"):
            for via in ("arquivo", "ambiente"):
                with self.subTest(tipo=tipo, via=via):
                    d = self.nova(tipo, tipo + via)
                    rascunho = d / ".forge" / "pareceres" / "v1" / "qa.md"
                    rascunho.parent.mkdir(parents=True)
                    for p in (d / "novo.md", rascunho):
                        p.write_text("nunca enviado\n")
                    self.git(d, "add", "novo.md")
                    self.commit(d)
                    padrao = Path(os.path.join(d, self.git(d, "rev-parse", "--git-path", "info/grafts").stdout.removesuffix("\n")))
                    enxerto = padrao if via == "arquivo" else self.fora / tipo
                    enxerto.write_text(self.git(d, "rev-parse", "origin/develop", "HEAD").stdout.replace("\n", " ").strip() + "\n")
                    with mock.patch.dict(self.env, {} if via == "arquivo" else {"GIT_GRAFT_FILE": str(enxerto)}):
                        self.assertEqual(self.git(d, "rev-list", "HEAD", "--not", "--remotes").stdout, "")  # o commit some da conta
                        self.fica_nas_duas(d)
                    enxerto.unlink()

    def test_entrada_que_o_git_nao_lista_segura(self):
        d = self.nova("worktree")  # no clone, o rev-list --all já falha com ela
        p = self.trocas(d)
        p.mkdir(parents=True, exist_ok=True)
        (p / self.git(d, "rev-parse", "HEAD").stdout.strip()).write_text("quebrada\n")
        self.assertEqual(self.git(d, "for-each-ref", "refs/replace/").stdout, "")
        self.fica_nas_duas(d)

    def test_pasta_das_trocas_sem_leitura_segura(self):
        for tipo in ("clone", "worktree"):
            with self.subTest(tipo=tipo):
                d = self.nova(tipo)
                p = self.trocas(d)
                p.mkdir(parents=True, exist_ok=True)
                self.fechar(p)  # o for-each-ref passa por ela com rc 0 e sem aviso
                self.fica_nas_duas(d)
                p.chmod(0o700)

    def test_git_que_falha_ao_listar_as_trocas_segura(self):
        self.nova("clone"), self.nova("worktree")
        ler = SourceFileLoader("forge_copia_trocas", str(test_forge_copia_varrer.BIN)).load_module().ler_com_aviso

        def falha(cmd, *a, **k):
            return (128, "", "") if "refs/replace/" in cmd else ler(cmd, *a, **k)

        rc, saida, _ = self.no_processo(ler_com_aviso=falha)
        self.assertEqual(rc, 0, saida)
        for tipo in ("clone", "worktree"):
            self.assertTrue((self.wt / tipo).is_dir(), saida)
            with redirect_stderr(io.StringIO()) as erro:
                self.assertEqual(self.no_processo(argv=("limpar", str(self.wt / tipo)), ler_com_aviso=falha)[0], 2)
            self.assertIn(self.MOTIVO, erro.getvalue())


if __name__ == "__main__":
    unittest.main()
