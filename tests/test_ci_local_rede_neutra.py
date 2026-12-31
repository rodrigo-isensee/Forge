"""GIT-LIDO-CONFIG-DA-COPIA, conserto 8 (v052 E900.1018): o `scripts/ci-local` busca o PR e a base com a rede do usuário, nunca com o que
a config da cópia define. O script roda inteiro, com um `gh` falso, em repositório, casa e remoto só do teste, sem rede."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import urllib.parse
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
        """Um segundo remoto, com outra develop."""
        outro = self.tmp / "outro.git"
        self.git("init", "-q", "--bare", str(outro))
        remoto_sem_manutencao(outro)
        self.enviar(outro, base=self.sha)
        return outro

    def gh(self, base=None, ramo="develop"):
        """O nome da base sem codificação no endereço dá outra referência, como no GitHub."""
        pr = {"number": 7, "headRefOid": self.sha, "headRefName": "melhoria/x", "baseRefName": ramo, "body": "", "state": "OPEN",
              "author": {"login": "a"}, "isCrossRepository": False, "headRepositoryOwner": {"login": "a"}}
        ref, outra = ({"object": {"sha": s}} for s in (base or self.base, self.sha))
        self.programa("gh", f"""case "$1 $2" in
 'pr view') echo '{json.dumps(pr)}';;
 'repo view') echo '{{"nameWithOwner": "a/b"}}';;
 'auth token') echo tok;;
 'api repos/a/b/git/ref/heads/{urllib.parse.quote(ramo)}') echo '{json.dumps(ref)}';;
 'api repos/a/b/git/ref/heads/{ramo}') echo '{json.dumps(outra)}';;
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
        """A recusa de sempre do `--publicar`: o PR é comparado com a base certa."""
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

    def test_base_que_anda_depois_da_leitura_do_gh(self):
        nova = self.lateral()
        self.gh(base=self.base)
        self.git("push", "-q", str(self.nu), f"{nova}:refs/heads/develop", cwd=self.autor)
        self.confere_verde()
        self.assertEqual(self.git("rev-parse", BASE, cwd=self.rep), nova)
        self.confere_base_certa()

    def test_nome_da_base_no_endereco(self):
        for ramo in ("versao/1", "versao/2#x", "versao/3%23x"):
            with self.subTest(ramo=ramo):
                self.git("push", "-q", str(self.nu), f"{self.base}:refs/heads/{ramo}", cwd=self.autor)
                self.gh(ramo=ramo)
                self.confere_base_certa()

    # o estado local da cópia

    def buscar(self):
        self.git("fetch", "-q", str(self.nu), "refs/pull/7/head", "refs/heads/develop", cwd=self.rep)

    def info(self, nome, texto):
        (self.rep / ".git" / "info").mkdir(exist_ok=True)
        (self.rep / ".git" / "info" / nome).write_text(texto, encoding="utf-8")

    def comum_se_engana(self):
        """O git comum, na cópia, não vê a mudança do PR; sem isso o caso não prova nada."""
        base = self.git("merge-base", self.sha, self.base, cwd=self.rep)
        self.assertNotIn("tests/catraca.py", self.git("diff", "--name-only", base, self.sha, cwd=self.rep))

    def trocar_a_cabeca(self):
        falsa = self.git("commit-tree", f"{self.base}^{{tree}}", "-p", self.base, "-m", "f", cwd=self.rep)
        self.git("replace", self.sha, falsa, cwd=self.rep)

    def test_commit_trocado_na_copia(self):
        self.buscar()
        self.trocar_a_cabeca()
        self.comum_se_engana()
        self.confere_base_certa()

    def test_historico_enxertado_na_copia(self):
        self.buscar()
        self.info("grafts", f"{self.sha}\n{self.base} {self.sha}\n")
        self.comum_se_engana()
        self.confere_base_certa()

    def test_indice_de_commits_da_copia(self):
        self.buscar()
        self.git("update-ref", "refs/heads/p", self.sha, cwd=self.rep)
        self.git("commit-graph", "write", "--reachable", cwd=self.rep)
        indice = self.rep / ".git" / "objects" / "info" / "commit-graph"
        dados = indice.read_bytes()
        arvore = {c: bytes.fromhex(self.git("rev-parse", f"{c}^{{tree}}", cwd=self.rep)) for c in (self.sha, self.base)}
        self.assertEqual(dados.count(arvore[self.sha]), 1)
        indice.chmod(0o644)
        indice.write_bytes(dados.replace(arvore[self.sha], arvore[self.base]))
        self.comum_se_engana()
        self.confere_base_certa()

    def test_selecao_de_arquivos_da_copia(self):
        self.copia("core.sparseCheckout", "true")
        self.info("sparse-checkout", "/*\n!/x\n")
        self.git("read-tree", "-mu", "HEAD", cwd=self.rep)
        self.assertFalse((self.rep / "x").exists(), "o git comum gravou o arquivo; o caso não prova nada")
        self.confere_verde()

    def test_o_git_dos_passos_le_os_objetos_do_pr(self):
        """A saída do passo, com o stderr, é a mesma na cópia honesta e na que troca o commit ou o histórico."""
        for nome in ("ci", "catraca"):
            self.gravar(f".github/workflows/{nome}.yml", WORKFLOW.format(nome).replace("cat x", "git log -1 --format=%T.%P 2>&1"))
        self.sha = self.commitar()
        self.enviar(self.nu)
        self.gh()
        self.buscar()
        certo = self.git("log", "-1", "--format=%T.%P", self.sha, cwd=self.rep)
        for caso, armar in (("honesta", lambda: None), ("troca", self.trocar_a_cabeca),
                            ("enxerto", lambda: self.info("grafts", f"{self.sha}\n"))):
            with self.subTest(caso=caso):
                armar()
                r = self.rodar()
                self.assertEqual((r.returncode, r.stderr), (0, ""), r.stdout)
                self.assertEqual(r.stdout.splitlines()[1:5], ["--- ci: p", certo, "--- catraca: p", certo])
            if caso == "troca":
                self.git("replace", "-d", self.sha, cwd=self.rep)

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
