"""v049 E1.3712: o pre-push confere a árvore de trabalho só com o que é do projeto, e na dúvida a árvore não é limpa.

Roda o hook de verdade no repositório de brinquedo de `test_pre_push_afetados.Base`; o programa de prova só cria um arquivo vazio."""
import fcntl
import os
import shlex
import subprocess
import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_pre_push_afetados as base  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)

FUNCOES = ("indice_simples", "arvore_limpa")
MARCAS = ("assume-unchanged", "skip-worktree")


class Brinquedo(base.Base):
    def setUp(self):
        super().setUp()
        self.tmp = self.repo.parent
        self.marca = self.tmp / "rodou-prova"
        self.prova = self.tmp / "prova"
        self.prova.write_text(f"#!/bin/sh\n: > {shlex.quote(str(self.marca))}\ncat\n", encoding="utf-8")
        self.prova.chmod(0o755)

    def criar_interno(self, pasta):
        pasta.mkdir()
        self.git("-C", str(pasta), "init", "-q", "-b", "develop")
        self.git("-C", str(pasta), "config", "filter.prova.clean", shlex.quote(str(self.prova)))
        (pasta / ".gitattributes").write_text("*.txt filter=prova\n")
        (pasta / "x.txt").write_text("1\n")
        self.git("-C", str(pasta), "add", "-A")
        self.git("-C", str(pasta), "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-q", "-m", "c")
        (pasta / "x.txt").write_text("2\n")
        os.utime(pasta / "x.txt", (1577836800, 1577836800))  # data diferente da do índice: o git relê o conteúdo
        self.marca.unlink(missing_ok=True)

    def por_no_indice(self):
        self.criar_interno(self.repo / "interno")
        self.git("add", "interno")
        self.marca.unlink(missing_ok=True)

    def git_sem_protecao_roda(self, *args):
        self.git(*args)
        self.assertTrue(self.marca.exists(), "a montagem não prova nada: o git sem a proteção tem de rodar o programa")
        self.marca.unlink()

    def nao_rodou(self):
        self.assertFalse(self.marca.exists(), "o hook rodou programa de fora do projeto")

    def sem_prova(self):
        for nome in (self.verde, self.verde.with_suffix(".dirigida")):
            self.assertFalse(nome.exists(), f"{nome.name}: árvore não conferida não vira prova")


class Envio(Brinquedo):
    def test_envio_leve_le_a_arvore_sem_sair_do_projeto(self):
        self.por_no_indice()
        self.git_sem_protecao_roda("diff", "--name-only", "HEAD", "--")
        self.env["FORGE_PREPUSH_SUITE"] = "0"
        codigo, marcas, erro = self.roda()
        self.assertEqual(codigo, 0, erro)
        self.assertEqual(marcas, set())
        self.nao_rodou()

    def test_gancho_inteiro_nao_segue_o_monitor_da_config(self):
        self.git("config", "core.fsmonitor", str(self.prova))
        self.git_sem_protecao_roda("ls-files", "--others", "--exclude-standard")
        for modo, esperado in (("0", set()), ("afetados", base.TODAS), ("1", base.TODAS)):
            with self.subTest(modo=modo):
                self.commit(modo, tests__test_a_py=base.BOA.format("a") + f"# {modo}\n", tests__test_forge_py=base.BOA.format("forge") + f"# {modo}\n",
                            tests__test_sugerir_py=base.LE_A_FERRAMENTA.format("sugerir") + f"# {modo}\n")
                self.marca.unlink(missing_ok=True)  # a montagem usa o git sem a proteção
                self.env["FORGE_PREPUSH_SUITE"] = modo
                codigo, marcas, erro = self.roda()
                self.assertEqual(codigo, 0, erro)
                self.assertEqual(marcas, esperado)
                self.nao_rodou()

    def test_arquivo_marcado_e_mudado_nao_vira_prova(self):
        self.env["FORGE_PREPUSH_SUITE"] = "1"
        alvo = self.repo / "bin" / "forge-sugerir"
        original = alvo.read_text(encoding="utf-8")
        for marca in MARCAS:
            with self.subTest(marca=marca):
                self.git("update-index", f"--{marca}", "bin/forge-sugerir")
                alvo.write_text("x = 9\n", encoding="utf-8")
                self.assertEqual(self.git("status", "--porcelain"), "", "a montagem não prova nada: o status tem de calar")
                codigo, marcas, erro = self.roda()
                self.assertEqual(codigo, 0, erro)
                self.assertEqual(marcas, base.TODAS)
                self.sem_prova()
                alvo.write_text(original, encoding="utf-8")
                self.git("update-index", f"--no-{marca}", "bin/forge-sugerir")
        self.assertEqual(self.roda()[0], 0)
        self.assertTrue(self.verde.exists(), "sem marca nem mudança, a suíte inteira vira prova")

    def test_teste_quebrado_no_commit_e_bom_no_disco_nao_vira_prova(self):
        self.env["FORGE_PREPUSH_SUITE"] = "1"
        self.commit("quebrado", tests__test_a_py=base.RUIM.format("a"))
        self.git("update-index", "--assume-unchanged", "tests/test_a.py")
        (self.repo / "tests" / "test_a.py").write_text(base.BOA.format("a"), encoding="utf-8")
        codigo, marcas, erro = self.roda()
        self.assertEqual(codigo, 0, erro)
        self.assertEqual(marcas, base.TODAS)
        self.sem_prova()

    def test_arvore_nao_conferida_roda_a_suite_inteira_e_nao_vira_prova(self):
        self.por_no_indice()
        self.git("commit", "-q", "-m", "interno")
        self.git_sem_protecao_roda("status", "--porcelain")
        codigo, marcas, erro = self.roda(remoto=self.base)  # ref que já existe no remoto: passa pela decisão do envio curto
        self.assertEqual(codigo, 0, erro)
        self.assertEqual(marcas, base.TODAS)
        self.nao_rodou()
        self.sem_prova()

    def test_arvore_que_muda_durante_a_suite_nao_vira_prova(self):
        fora = self.tmp / "interno"
        corpo = base.BOA.format("a") + (f"        import subprocess\n        pathlib.Path({str(fora)!r}).rename('interno')\n"
                                        "        subprocess.run(['git', 'add', 'interno'], check=True, capture_output=True)\n"
                                        f"        pathlib.Path({str(self.marca)!r}).unlink(missing_ok=True)\n")
        self.commit("suite", tests__test_a_py=corpo)
        self.git("update-ref", "-d", "refs/remotes/origin/develop")  # sem a base, a suíte inteira
        self.criar_interno(fora)
        codigo, marcas, erro = self.roda()
        self.assertEqual(codigo, 0, erro)
        self.assertEqual(marcas, base.TODAS)
        self.assertTrue((self.repo / "interno").is_dir())
        self.nao_rodou()
        self.sem_prova()

    def test_arvore_que_muda_na_espera_da_vez_e_conferida_de_novo(self):
        self.git("update-ref", "-d", "refs/remotes/origin/develop")
        sha, saida = self.git("rev-parse", "HEAD"), self.tmp / "saida"
        with open(self.verde.with_suffix(".lock"), "a", encoding="utf-8") as trava, open(saida, "w", encoding="utf-8") as erro:
            os.fchmod(trava.fileno(), 0o600)
            fcntl.flock(trava, fcntl.LOCK_EX)
            p = subprocess.Popen([str(base.HOOK), "origin", "u"], cwd=self.repo, env=self.env, stdin=subprocess.PIPE, stdout=erro, stderr=erro, text=True)
            self.addCleanup(p.wait)
            self.addCleanup(p.kill)
            p.stdin.write(f"refs/heads/x {sha} refs/heads/melhoria/x {base.ZERO}\n")
            p.stdin.close()
            limite = time.monotonic() + 15
            while "esperando a vez" not in saida.read_text(encoding="utf-8") and time.monotonic() < limite:
                time.sleep(0.05)
            self.assertIn("esperando a vez", saida.read_text(encoding="utf-8"))
            self.por_no_indice()
            fcntl.flock(trava, fcntl.LOCK_UN)
            self.assertEqual(p.wait(timeout=60), 0, saida.read_text(encoding="utf-8"))
        self.nao_rodou()
        self.sem_prova()


class Funcoes(Brinquedo):
    """As duas funções do hook, rodadas sozinhas: só a árvore lida inteira e sem mudança é limpa."""

    def funcao(self, nome):
        corpo = "".join(f'eval "$(sed -n \'/^{f}() {{$/,/^}}$/p\' "$1")"\n' for f in FUNCOES)
        r = subprocess.run(["bash", "--noprofile", "--norc", "-c", f"{corpo}declare -F {' '.join(FUNCOES)} >/dev/null || exit 99\n{nome}", "x",
                            str(base.HOOK)], cwd=self.repo, env=self.env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30)
        self.assertIn(r.returncode, (0, 1), r.stderr)
        return r.returncode == 0

    def test_arvore_sem_mudanca_e_limpa(self):
        self.assertTrue(self.funcao("indice_simples"))
        self.assertTrue(self.funcao("arvore_limpa"))

    def test_arquivo_mudado_preparado_ou_novo_nao_e_limpa(self):
        alvo = self.repo / "bin" / "forge-sugerir"
        alvo.write_text("x = 9\n")
        self.assertFalse(self.funcao("arvore_limpa"), "mudado")
        self.git("add", "-A")
        self.assertFalse(self.funcao("arvore_limpa"), "preparado")
        self.git("commit", "-q", "-m", "c")
        self.assertTrue(self.funcao("arvore_limpa"))
        (self.repo / "novo.txt").write_text("x\n")
        self.assertFalse(self.funcao("arvore_limpa"), "novo")

    def test_interno_no_indice_nao_e_limpa_mesmo_sem_mudanca(self):
        self.por_no_indice()
        self.git("commit", "-q", "-m", "interno")
        (self.repo / "interno" / "x.txt").write_text("1\n")
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.marca.unlink(missing_ok=True)
        self.assertFalse(self.funcao("indice_simples"))
        self.assertFalse(self.funcao("arvore_limpa"))
        self.nao_rodou()

    def test_entrada_marcada_nao_e_limpa(self):
        for marca in MARCAS:
            with self.subTest(marca=marca):
                self.git("update-index", f"--{marca}", "bin/forge-sugerir")
                self.assertFalse(self.funcao("indice_simples"))
                self.assertFalse(self.funcao("arvore_limpa"))
                self.git("update-index", f"--no-{marca}", "bin/forge-sugerir")
                self.assertTrue(self.funcao("arvore_limpa"), "sem a marca, volta a ser limpa")

    def test_indice_ilegivel_nao_e_limpa(self):
        (self.repo / ".git" / "index").write_bytes(b"lixo")
        self.assertFalse(self.funcao("indice_simples"))
        self.assertFalse(self.funcao("arvore_limpa"))

    def test_status_que_falha_nao_e_limpa(self):
        (self.repo / ".git" / "refs" / "heads" / "melhoria" / "x").write_text("1" * 40 + "\n")
        self.assertTrue(self.funcao("indice_simples"), "o índice segue legível; quem falha é o status")
        self.assertFalse(self.funcao("arvore_limpa"))

    def test_monitor_da_config_nao_roda(self):
        self.git("config", "core.fsmonitor", str(self.prova))
        self.git_sem_protecao_roda("status", "--porcelain")
        self.assertTrue(self.funcao("indice_simples"))
        self.nao_rodou()
        self.assertTrue(self.funcao("arvore_limpa"))
        self.nao_rodou()


if __name__ == "__main__":
    unittest.main()
