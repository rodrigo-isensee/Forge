"""GIT-LIDO-CONFIG-DA-COPIA, conserto 8 (v052 E900.1018): o `scripts/ci-local` busca o PR e a base com a rede do usuário, nunca com o que
a config da cópia define. O script roda inteiro, com um `gh` falso, em repositório, casa e remoto só do teste, sem rede."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import remoto_sem_manutencao, sem_git_herdado  # noqa: E402
from test_ci_local import ci  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
COBRE = ("scripts/ci-local",)
WORKFLOW = "jobs:\n  j:\n    name: {}\n    steps:\n      - name: p\n        run: cat x\n"
BASE = "refs/remotes/origin/develop"


class CiLocalRedeNeutra(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="ci-local-rede-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.home, self.autor, self.nu, self.rep, self.bin, self.temp = (
            self.tmp / n for n in ("home", "autor", "r.git", "rep", "bin", "temp"))
        for pasta in (self.home, self.bin, self.temp):
            pasta.mkdir()
        self.env = sem_git_herdado({"PATH": f"{self.bin}:{os.environ['PATH']}", "HOME": str(self.home), "TMPDIR": str(self.temp),
                                    "GIT_CONFIG_NOSYSTEM": "1", "LC_ALL": "C.UTF-8"})
        self.marca, self.usou, self.publicou = (self.tmp / n for n in ("marca", "usou", "publicou"))
        self.isca = self.programa("isca", f': > "{self.marca}"\nexit 1')
        self.ssh = self.programa("ssh-do-dono", f': > "{self.usou}"\nfor c; do :; done\nexec sh -c "$c"')  # roda aqui o que iria ao servidor
        for chave, valor in (("core.sshCommand", self.ssh), ("ssh.variant", "simple"), ("user.name", "t"), ("user.email", "t@t")):
            self.git("config", "--global", chave, str(valor))
        self.git("init", "-q", "-b", "develop", str(self.autor))
        for nome in ("ci", "catraca"):
            self.gravar(f".github/workflows/{nome}.yml", WORKFLOW.format(nome))
        self.gravar("x", "antes\n")
        self.antiga = self.commitar()
        self.git("clone", "-q", "--bare", str(self.autor), str(self.nu))
        remoto_sem_manutencao(self.nu)
        self.git("clone", "-q", str(self.nu), str(self.rep))
        self.git("config", "remote.origin.url", f"ssh://exemplo.invalid{self.nu}", cwd=self.rep)
        # a base e o PR avançam depois do clone; o PR mexe na própria bateria, e com --publicar tem de ser recusado
        self.gravar("y", "base\n")
        self.base = self.commitar()
        self.gravar("tests/catraca.py", "")
        self.gravar("x", "depois\n")
        self.sha = self.commitar()
        self.enviar(self.nu)
        self.gh()

    # montagem

    def git(self, *args, cwd=None):
        return subprocess.run(["git", *args], cwd=cwd or self.tmp, env=self.env, check=True, capture_output=True,
                              text=True).stdout.strip()

    def git_comum(self, *args, cwd=None):
        """O comando sem proteção, na cópia: o caso só prova algo se ali a isca funciona."""
        subprocess.run(["git", *args], cwd=cwd or self.rep, env=self.env, capture_output=True, stdin=subprocess.DEVNULL, timeout=60)
        self.assertTrue(self.marca.exists(), "o git comum não rodou a isca; o caso não prova nada")
        self.marca.unlink()

    def programa(self, nome, corpo):
        caminho = self.bin / nome
        caminho.write_text(f"#!/bin/sh\n{corpo}\n", encoding="utf-8")
        caminho.chmod(0o755)
        return caminho

    def gravar(self, nome, texto):
        (self.autor / nome).parent.mkdir(parents=True, exist_ok=True)
        (self.autor / nome).write_text(texto, encoding="utf-8")

    def commitar(self):
        self.git("add", ".", cwd=self.autor)
        self.git("commit", "-q", "-m", "c", cwd=self.autor)
        return self.git("rev-parse", "HEAD", cwd=self.autor)

    def enviar(self, destino, base=None):
        self.git("push", "-q", str(destino), f"{base or self.base}:refs/heads/develop", f"{self.sha}:refs/pull/7/head", cwd=self.autor)

    def outro_remoto(self):
        """Um remoto que diz que a base já é a cabeça do PR: a diferença sai vazia."""
        outro = self.tmp / "outro.git"
        self.git("init", "-q", "--bare", str(outro))
        remoto_sem_manutencao(outro)
        self.enviar(outro, base=self.sha)
        return outro

    def gh(self, base=None):
        pr = {"number": 7, "headRefOid": self.sha, "headRefName": "melhoria/x", "baseRefName": "develop", "body": "", "state": "OPEN",
              "author": {"login": "a"}, "isCrossRepository": False, "headRepositoryOwner": {"login": "a"}}
        ref = {"object": {"sha": base or self.base}}
        self.programa("gh", f"""case "$1 $2" in
 'pr view') echo '{json.dumps(pr)}';;
 'repo view') echo '{{"nameWithOwner": "a/b"}}';;
 'auth token') echo tok;;
 'api repos/a/b/git/ref/heads/develop') echo '{json.dumps(ref)}';;
 'api -X') : > "{self.publicou}";;
 *) exit 1;;
esac""")

    def copia(self, chave, valor, *onde):
        self.git("config", *onde, "--add", chave, str(valor), cwd=self.rep)

    def parcial(self):
        for chave in ("uploadpack.allowFilter", "uploadpack.allowAnySHA1InWant"):
            self.git("config", chave, "true", cwd=self.nu)
        for chave, valor in (("core.repositoryFormatVersion", "1"), ("extensions.partialClone", "origin"),
                             ("remote.origin.promisor", "true"), ("remote.origin.partialclonefilter", "blob:none")):
            self.git("config", chave, valor, cwd=self.rep)

    # o script inteiro

    def rodar(self, *args):
        r = subprocess.run([sys.executable, str(RAIZ / "scripts" / "ci-local"), "7", *args], cwd=self.rep, env=self.env,
                           capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=120)
        self.assertFalse(self.marca.exists(), "rodou o programa que a cópia indica\n" + r.stdout + r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(list(self.temp.iterdir()), [])
        self.assertEqual(self.git("worktree", "list", "--porcelain", cwd=self.rep).count("worktree "), 1)
        return r

    def confere_verde(self):
        r = self.rodar()
        self.assertEqual((r.returncode, r.stderr), (0, ""), r.stdout)
        self.assertEqual(r.stdout.splitlines(), [
            f"PR #7 (OPEN): melhoria/x -> develop @ {self.sha[:12]}", "--- ci: p", "depois", "--- catraca: p", "depois", "",
            f"{'ci':<28} OK", f"{'catraca':<28} OK", "", "ci-local: success (2 ok / 0 falharam)"])

    def confere_recusa(self, dito, *args):
        r = self.rodar(*args)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn(dito, r.stderr)
        self.assertNotIn("--- ", r.stdout)  # nenhum passo rodou
        self.assertFalse(self.publicou.exists())

    def confere_base_certa(self):
        """O PR mexe na bateria: só uma base falsa esconderia isso."""
        self.confere_recusa("o PR altera a própria bateria (tests/catraca.py)", "--publicar")

    def test_copia_honesta(self):
        self.confere_verde()
        self.assertTrue(self.usou.exists())
        self.assertEqual(self.git("rev-parse", BASE, cwd=self.rep), self.base)
        self.confere_base_certa()

    def test_programa_de_rede_da_copia(self):
        for chave in ("core.sshCommand", "remote.origin.uploadpack"):
            with self.subTest(chave=chave):
                self.copia(chave, self.isca)
                self.git_comum("fetch", "-q", "origin", "develop")
                self.confere_verde()
                self.git("config", "--unset", chave, cwd=self.rep)

    def test_o_aviso_diz_a_chave_que_nao_valeu(self):
        self.git("config", "--global", "core.sshCommand", "false")
        self.confere_recusa("não consegui buscar 'pull/7/head' do origin.\n")
        self.copia("core.sshCommand", self.ssh)
        self.confere_recusa("tire de lá: core.sshcommand")

    def test_gancho_da_copia(self):
        for nome in ("reference-transaction", "post-checkout"):
            with self.subTest(gancho=nome):
                gancho = self.rep / ".git" / "hooks" / nome
                gancho.parent.mkdir(exist_ok=True)
                shutil.copy(self.isca, gancho)
                self.git_comum("switch", "-q", "--detach", "HEAD")
                self.confere_verde()
                gancho.unlink()

    def test_endereco_trocado_pela_copia(self):
        outro = self.outro_remoto()
        for chave, valor, dito in ((f"url.{outro}.insteadOf", f"ssh://exemplo.invalid{self.nu}", "leva a busca a outro endereço"),
                                   ("fetch.bundleURI", self.tmp / "pacote", "fetch.bundleuri")):
            with self.subTest(chave=chave):
                self.copia(chave, valor)
                self.confere_recusa(dito, "--publicar")
                self.git("config", "--unset", chave, cwd=self.rep)

    def test_endereco_do_origin_e_de_outro_repositorio(self):
        self.git("config", "remote.origin.url", str(self.outro_remoto()), cwd=self.rep)
        self.confere_base_certa()  # o commit da base veio junto, na história do PR
        self.git("push", "-q", str(self.nu), f"{self.lateral()}:refs/heads/develop", cwd=self.autor)
        self.confere_recusa("da base não chegou", "--publicar")

    def lateral(self):
        """Um commit da base que a história do PR não tem."""
        self.git("switch", "-q", "--detach", self.base, cwd=self.autor)
        self.gravar("z", "z\n")
        lateral = self.commitar()
        self.gh(base=lateral)
        return lateral

    def test_mapa_de_branches_da_copia(self):
        self.git("push", "-q", str(self.nu), f"{self.sha}:refs/heads/outra", cwd=self.autor)
        for mapa in (f"+refs/heads/outra:{BASE}", "+refs/heads/develop:refs/heads/tomada"):
            with self.subTest(mapa=mapa):
                self.git("config", "remote.origin.fetch", mapa, cwd=self.rep)
                self.git("update-ref", BASE, self.antiga, cwd=self.rep)
                self.confere_base_certa()
                self.assertEqual(self.git("rev-parse", BASE, cwd=self.rep), self.base)
                self.assertEqual(self.git("for-each-ref", "refs/heads/tomada", cwd=self.rep), "")

    def test_nome_curto_tomado_por_uma_tag(self):
        self.git("push", "-q", str(self.nu), f"{self.sha}:refs/tags/develop", cwd=self.autor)
        self.confere_base_certa()
        self.git("tag", "origin/develop", self.sha, cwd=self.rep)
        self.confere_base_certa()
        self.assertEqual(self.git("rev-parse", BASE, cwd=self.rep), self.base)

    def test_filtro_da_copia(self):
        (self.rep / ".git" / "info").mkdir(exist_ok=True)
        (self.rep / ".git" / "info" / "attributes").write_text("x filter=f\n", encoding="utf-8")
        self.copia("filter.f.smudge", self.isca)
        (self.rep / "x").unlink()
        self.git_comum("checkout", "--", "x")
        self.env["GIT_TRACE"] = str(self.tmp / "rastro")
        self.confere_recusa("define filtro")
        rastro = Path(self.env.pop("GIT_TRACE")).read_text(encoding="utf-8")
        self.assertIn("fetch", rastro)
        self.assertNotIn("worktree add", rastro)  # nem chegou a criar a pasta
        self.git("config", "--unset", "filter.f.smudge", cwd=self.rep)
        self.copia("extensions.worktreeConfig", "true")
        self.copia("filter.f.smudge", self.isca, "--worktree")
        self.confere_recusa("define filtro")
        self.git("config", "--worktree", "--unset", "filter.f.smudge", cwd=self.rep)
        self.git("config", "--global", "filter.f.smudge", "cat")  # o do usuário vale
        self.confere_verde()

    def test_config_que_so_vale_na_worktree_nova(self):
        """O `includeIf` pela pasta do git da worktree não aparece na leitura feita na cópia."""
        (self.rep / ".git" / "info").mkdir(exist_ok=True)
        (self.rep / ".git" / "info" / "attributes").write_text("x filter=f\n", encoding="utf-8")
        incluido = self.tmp / "incluido"
        self.git("config", "--file", str(incluido), "filter.f.smudge", str(self.isca))
        self.copia("includeIf.gitdir:**/worktrees/**.path", incluido)
        self.git("worktree", "add", "-q", "--no-checkout", "--detach", str(self.tmp / "prova"), cwd=self.rep)
        self.git_comum("reset", "--hard", cwd=self.tmp / "prova")
        self.git("worktree", "remove", "--force", str(self.tmp / "prova"), cwd=self.rep)
        self.confere_recusa("define filtro")

    def test_copia_parcial_traz_os_arquivos_pelo_usuario(self):
        self.parcial()
        self.copia("core.sshCommand", self.isca)
        self.git_comum("fetch", "-q", "origin", "develop")
        self.confere_verde()

    def test_copia_parcial_sem_os_arquivos_nao_roda(self):
        """Com o `uploadpack` da cópia, que na leitura local nada vence, o que falta não vem."""
        self.parcial()
        self.copia("remote.origin.uploadpack", self.isca)
        self.confere_recusa("não consegui gravar os arquivos do PR na worktree temporária.")

    # as falhas

    def test_cabeca_que_o_origin_nao_tem(self):
        self.gravar("x", "outra\n")
        self.sha = self.commitar()
        self.gh()
        self.confere_recusa(f"o sha {self.sha} da cabeça do PR não chegou")

    def test_worktree_que_nao_se_cria(self):
        (self.rep / ".git" / "worktrees").write_text("", encoding="utf-8")
        self.confere_recusa("não consegui criar a worktree temporária.")

    def test_config_que_nao_se_le(self):
        with mock.patch.dict(os.environ, self.env, clear=True):
            with mock.patch.object(ci.fsa.fp, "por_escopo", return_value=None):
                r = ci.git(self.rep, "rev-parse", "HEAD")
                self.assertEqual((r.returncode, r.stdout, r.stderr), (128, "", "a config do projeto não pôde ser lida"))
                with self.assertRaises(SystemExit) as saiu:
                    ci.recusar_filtro(self.rep)
        self.assertIn("não pôde ser lida", str(saiu.exception.code))


if __name__ == "__main__":
    unittest.main()
