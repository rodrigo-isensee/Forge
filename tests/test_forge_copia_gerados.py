"""bin/forge-copia: os registros que o Forge grava em .forge/run/ não seguram a cópia terminada (COPIA-LIMPAR-PYCACHE, v049
E1.3986, corte 1 do COPIA-LEVE-DISCO). Seis nomes exatos, lista fechada; qualquer outra coisa segue segurando. O gh é o falso do
test_forge_copia_varrer (sem rede, R-CUSTO)."""
import ctypes
import os
import resource
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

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
        return subprocess.run([sys.executable, "-I", str(test_forge_copia_varrer.BIN), *a], cwd=cwd or self.origem, env=self.env,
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


if __name__ == "__main__":
    unittest.main()
