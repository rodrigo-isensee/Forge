"""bin/forge-copia: a última leitura do status vem depois de toda consulta ao gh e à rede, e a conferência não confia no índice de
commits (commit-graph) gravado na cópia (COPIA-LEVE-DISCO, v049 E1.4095). O gh é o falso do test_forge_copia_varrer (sem rede,
R-CUSTO); o índice que não bate com os objetos é simulado na resposta do git, e o danificado é um arquivo cortado de verdade."""
import io
import os
import subprocess
import sys
import unittest
from contextlib import redirect_stderr
from importlib.machinery import SourceFileLoader
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_forge_copia_varrer  # noqa: E402  (pelo módulo: a classe importada pelo nome rodaria aqui de novo)
from ambiente_git import remoto_sem_manutencao, sem_manutencao  # noqa: E402

COBRE = ("bin/forge-copia",)
QUEM = ("-c", "user.name=t", "-c", "user.email=t@t")
AVISO = "aviso do `git status`"
PARECER = ".forge/pareceres/v1/review.md"
CORPO = "parecer: aprovado\n"
COMANDOS = {"limpar": ("limpar", "wt/c1"), "varrer": ("varrer", "--apagar")}
CASOS = [(tipo, modo) for tipo in ("clone", "worktree") for modo in COMANDOS]


class BaseRele(test_forge_copia_varrer.BaseVarrer):
    publicar, remotar, criar, mesclada = (getattr(test_forge_copia_varrer.ConfigDaCopia, n) for n in ("publicar", "remotar", "criar", "mesclada"))
    no_processo = test_forge_copia_varrer.Apagar.no_processo

    def setUp(self):
        super().setUp()
        for n in ("GIT_SSH_COMMAND", "GIT_SSH"):  # o ambiente de quem roda não entra (AR-4)
            self.env.pop(n, None)
        self.remoto = self.home.parent / "remoto.git"

    def terminada(self, tipo, ja_no_remoto=False):
        """A cópia c1 do item terminado, com o PR mesclado por squash, a branch remota apagada e um parecer já enviado; com
        `ja_no_remoto`, ela nasceu de branch que o remoto já tinha."""
        (self.origem / "docs").mkdir()
        self.publicar({"docs/v1.md": CORPO})
        self.remotar()
        if ja_no_remoto:
            self.git(self.remoto, "update-ref", "refs/heads/melhoria/x", "HEAD")
        d = self.criar(tipo)
        self.mesclada(d)
        self.comum = (d if tipo == "clone" else self.origem) / ".git"
        (self.comum / "info" / "exclude").write_text(".forge\n")
        (d / PARECER).parent.mkdir(parents=True)
        (d / PARECER).write_text(CORPO)
        return self.envelhecer(d)

    def roda(self, modo, antes=None):
        argv = [str(self.wt / "c1") if a == "wt/c1" else a for a in COMANDOS.get(modo, modo)]
        with redirect_stderr(io.StringIO()) as erro:
            rc, saida, _ = self.no_processo(antes, argv)
        return rc, saida + erro.getvalue()

    def fica(self, d, modo, motivo, antes=None):
        self.envelhecer(d)
        rc, saida = self.roda(modo, antes)
        self.assertTrue((d / ".git").exists(), saida)
        self.assertIn(motivo, saida)
        self.assertEqual(rc, 2 if modo == "limpar" else 0, saida)

    def sai(self, d, modo):
        self.envelhecer(d)
        rc, saida = self.roda(modo)
        self.assertEqual((rc, d.exists()), (0, False), saida)


class UltimaLeitura(BaseRele):
    """O que é escrito durante a última consulta do PR mesclado segura a cópia."""

    def na_ultima(self, modo, escreve):
        """A ação para `head_do_pr_mesclado`: escreve só na última consulta (no varrer, com a cópia já no .lixo)."""
        ultima, vistas = {"limpar": 2, "varrer": 3}[modo], []

        def acao(_, real, *__):
            vistas.append(real)
            if len(vistas) == ultima:
                escreve(Path(real))
        return {"head_do_pr_mesclado": acao}

    def escritas(self, d, modo):
        """Por caso: (escreve, desfaz, motivo). O status do varrer não mostra o gitlink: quem o vê é a releitura do índice."""
        exclude = self.comum / "info" / "exclude"

        def ilegivel(real):
            alvo = real / ".git/info/exclude" if (real / ".git").is_dir() else exclude  # no clone, o .git anda com a cópia
            alvo.unlink()
            alvo.mkdir()

        def legivel():
            exclude.rmdir()
            exclude.write_text(".forge\n")

        sha = self.git(d, "rev-parse", "HEAD").stdout.strip()
        mudou = "mudança ou arquivo novo (ou ignorado)"
        return {"arquivo novo": (lambda r: (r / "novo.txt").write_text("trabalho\n"), lambda: (d / "novo.txt").unlink(), mudou),
                "mudança": (lambda r: (r / "docs/v1.md").write_text("trabalho\n"), lambda: (d / "docs/v1.md").write_text(CORPO), mudou),
                "parecer": (lambda r: (r / PARECER).write_text("trabalho\n"), lambda: (d / PARECER).write_text(CORPO), mudou),
                "erro na leitura": (ilegivel, legivel, AVISO),
                "gitlink": (lambda r: self.git(r, "update-index", "--add", "--cacheinfo", f"160000,{sha},sub"),
                            lambda: self.git(d, "update-index", "--force-remove", "sub"),
                            mudou if modo == "limpar" else "submódulo (gitlink 160000) no índice")}

    def escrita_segura(self, tipo, modo):
        d = self.terminada(tipo)
        casos = self.escritas(d, modo)
        self.assertEqual(len(casos), 5)
        for nome, (escreve, desfaz, motivo) in casos.items():
            with self.subTest(escrita=nome):
                self.fica(d, modo, motivo, self.na_ultima(modo, escreve))
                desfaz()
        self.sai(d, modo)

    def test_limpar_clone(self):
        self.escrita_segura("clone", "limpar")

    def test_limpar_worktree(self):
        self.escrita_segura("worktree", "limpar")

    def test_varrer_clone(self):
        self.escrita_segura("clone", "varrer")

    def test_varrer_worktree(self):
        self.escrita_segura("worktree", "varrer")

    def test_commit_na_ultima_consulta_segura(self):
        """Noutra branch local: o HEAD segue no PR mesclado, e só a releitura dos commits vê o novo."""
        def commit(r):
            novo = self.git(r, *QUEM, "commit-tree", "HEAD^{tree}", "-p", "HEAD", "-m", "só aqui").stdout.strip()
            self.git(r, "update-ref", "refs/heads/outra", novo)

        for modo in COMANDOS:
            with self.subTest(modo=modo):
                self.setUp()
                d = self.terminada("clone")
                self.fica(d, modo, "commit fora da origem", self.na_ultima(modo, commit))

    def test_config_posta_depois_da_rede_segura_antes_do_status(self):
        """No limpar o git abre a config da cópia: a releitura a confere antes do status."""
        d = self.terminada("clone")
        vistas = []

        def acao(_, *cmd):
            if cmd[0] == "merge-base":  # vem depois do fetch, o último acesso à rede
                vistas.append(cmd)
                if len(vistas) == 2:
                    self.git(d, "config", "core.excludesFile", "/dev/null")
        self.fica(d, "limpar", "'core.excludesfile'", {"ler_nos_dois": acao})


class IndiceDeCommits(BaseRele):
    """O índice de commits gravado não solta a cópia, e o erro dele, que já segurava, segue segurando."""

    def com_indice(self, trecho, rc, fim=""):
        """Com o índice ligado, o git que leva `trecho` no comando e termina em `fim` dá `rc` e saída vazia; desligado, responde
        pelos objetos."""
        original = subprocess.run

        def run(cmd, *a, **k):
            ligado = [c for c in cmd if str(c).startswith("core.commitGraph=")][-1:] != ["core.commitGraph=false"]
            if "git" in cmd and trecho in cmd and str(cmd[-1]).endswith(fim) and ligado:
                return subprocess.CompletedProcess(cmd, rc, "", "")
            return original(cmd, *a, **k)
        return mock.patch.object(subprocess, "run", side_effect=run)

    def test_indice_que_esconde_o_commit_local_nao_solta(self):
        for tipo, modo in CASOS:
            with self.subTest(tipo=tipo, modo=modo):
                self.setUp()
                d = self.terminada(tipo)
                self.git(d, *QUEM, "commit", "-q", "--allow-empty", "-m", "só aqui")
                with self.com_indice("rev-list", 0):
                    self.fica(d, modo, "commit fora da origem")

    def test_erro_do_indice_segue_segurando(self):
        for trecho in ("rev-list", "merge-base", "fetch"):
            for modo in COMANDOS:
                with self.subTest(trecho=trecho, modo=modo):
                    self.setUp()
                    d = self.terminada("clone")
                    with self.com_indice(trecho, 128):
                        self.fica(d, modo, "commit fora da origem")

    def test_erro_do_indice_so_na_primeira_lista_de_commits_segura(self):
        """E1.4109: a releitura já desconta o PR mesclado, percorre menos histórico e não vê o erro; a primeira lista o vê."""
        casos = [(tipo, modo, False) for tipo, modo in CASOS] + [("clone", modo, True) for modo in COMANDOS]
        self.assertEqual(len(casos), 6)
        for tipo, modo, ja_no_remoto in casos:
            with self.subTest(tipo=tipo, modo=modo, ja_no_remoto=ja_no_remoto):
                self.setUp()
                d = self.terminada(tipo, ja_no_remoto)
                with self.com_indice("rev-list", 128, "--remotes"):  # a releitura termina no sha do PR
                    self.fica(d, modo, "commit fora da origem")
                self.sai(d, modo)

    def test_erro_do_indice_segura_o_clone_do_fechamento(self):
        self.publicar()
        self.remotar()
        d = self.wt / "c1"
        r = self.copia("clone", str(d), "--d2", "--origem", str(self.origem))
        self.assertEqual(r.returncode, 0, r.stderr)
        with self.com_indice("merge-base", 128):
            self.fica(d, "limpar", "o HEAD dela não está em")
        self.sai(d, "limpar")

    def test_indice_que_poe_na_base_o_clone_de_fora_dela_nao_solta(self):
        """O clone do fechamento com o HEAD só noutra branch enviada: tudo está na origem, e só o merge-base o segura."""
        self.publicar()
        self.remotar()
        d = self.wt / "c1"
        r = self.copia("clone", str(d), "--d2", "--origem", str(self.origem))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.git(d, *QUEM, "commit", "-q", "--allow-empty", "-m", "outra")
        self.git(d, "push", "-q", "origin", "HEAD:refs/heads/outra")
        self.git(d, "fetch", "-q", "origin")
        with self.com_indice("merge-base", 0):
            self.fica(d, "limpar", "o HEAD dela não está em")

    def test_erro_do_indice_segura_no_enviadas(self):
        (self.home.parent / "falsos" / "gh").write_text(test_forge_copia_varrer.GH_ENVIADAS)
        (self.home.parent / "abertos").write_text("")
        self.env["GH_ABERTOS"] = str(self.home.parent / "abertos")
        d = self.novo("c1")
        with self.com_indice("--ignore-missing", 128):
            self.fica(d, ("varrer", "--enviadas", "--apagar"), "commit fora dos ramos vivos")
        self.sai(d, ("varrer", "--enviadas", "--apagar"))

    def cortar_indice(self, repo, comum):
        """O índice de commits do git, cortado, como o disco cheio deixa."""
        self.git(repo, "commit-graph", "write", "--reachable")
        arq = comum / "objects" / "info" / "commit-graph"
        arq.chmod(0o644)
        os.truncate(arq, 100)
        return arq

    def test_indice_cortado_segura_pelo_aviso_e_sem_ele_a_copia_sai(self):
        for tipo, modo in CASOS:
            with self.subTest(tipo=tipo, modo=modo):
                self.setUp()
                d = self.terminada(tipo)
                arq = self.cortar_indice(d, self.comum)
                self.fica(d, modo, AVISO)
                arq.unlink()
                self.sai(d, modo)

    def test_base_de_objetos_com_indice_cortado_nao_vale(self):
        nua = self.fora / "base.git"
        self.git(self.fora, "clone", "-q", "--bare", str(self.origem), str(nua))
        remoto_sem_manutencao(nua)
        arq = self.cortar_indice(nua, nua)
        mod = SourceFileLoader("forge_copia_fsck", str(test_forge_copia_varrer.BIN)).load_module()
        with mock.patch.dict(os.environ, sem_manutencao(self.env), clear=True), redirect_stderr(io.StringIO()) as erro:
            self.assertNotEqual(mod.conferir(["git", *mod.BLINDADO], str(nua)), 0)
            self.assertIn("não confere com o hash", erro.getvalue())
            arq.unlink()
            self.assertEqual(mod.conferir(["git", *mod.BLINDADO], str(nua)), 0)


if __name__ == "__main__":
    unittest.main()
