"""bin/forge-copia: o ensaio da limpeza não grava nada na cópia, e a pasta temporária dele some também no sinal (COPIA-SECO-NAO-GRAVA,
v052 E900.980).

O ensaio é comparado com a rodada real na mesma cópia. Só cópias fictícias, em pasta temporária; o gh e o origin são falsos."""
import contextlib
import os
import shutil
import signal
import subprocess
import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import proc_legivel  # noqa: E402
import test_forge_copia as copia  # noqa: E402  (pelo módulo: a classe importada pelo nome rodaria aqui de novo)
import test_forge_copia_varrer as varrer  # noqa: E402
from ambiente_git import remoto_sem_manutencao  # noqa: E402

COBRE = ("bin/forge-copia",)
QUEM = ("-c", "user.name=t", "-c", "user.email=t@t")


class Ensaio(varrer.BaseVarrer):
    mesclado = copia.Limpar.mesclado

    def pr_mesclado(self):
        d = self.novo("c1")
        self.mesclado(d)
        return self.envelhecer(d)

    def sem_pr(self, na_develop):
        """A branch enviada, sem PR, com a develop um commit adiante: o fim do item pergunta ao `forge-check vazio`, que faz a mescla."""
        d, outra = self.novo("c1"), self.fora / "outra"
        (d / "da-branch").write_text("x\n")
        self.git(d, "add", "da-branch")
        self.git(d, *QUEM, "commit", "-q", "-m", "b")
        self.git(d, "push", "-q", "origin", "melhoria/x")
        self.git(self.fora, "clone", "-q", "-b", "develop", str(self.origem), str(outra))
        for nome in ("da-develop", *na_develop):
            (outra / nome).write_text("x\n")
        self.git(outra, "add", ".")
        self.git(outra, *QUEM, "commit", "-q", "-m", "d")
        self.git(self.origem, "config", "receive.denyCurrentBranch", "ignore")
        self.git(outra, "push", "-q", "origin", "develop")
        self.git(d, "fetch", "-q", "origin")
        self.estados.write_text("")
        return self.envelhecer(d)

    def lado_a_lado(self, d, sai, motivo=""):
        """O --seco do limpar e o do varrer não mudam nada (nem objeto nem ref), e a rodada real, na mesma cópia, dá o mesmo veredito."""
        refs, antes = self.git(d, "for-each-ref").stdout, self.retrato()
        seco = self.copia("limpar", str(d), "--seco")
        self.assertEqual(self.retrato() - antes, set())
        linha = self.varrer()[d.name]  # confere também o retrato
        self.assertEqual((self.git(d, "for-each-ref").stdout, self.retrato()), (refs, antes))
        real = self.copia("limpar", str(d))
        self.assertEqual((seco.returncode, real.returncode), (0, 0) if sai else (2, 2), seco.stderr + real.stderr)
        self.assertEqual((linha.startswith("sairia "), d.exists()), (sai, not sai), linha)
        if not sai:
            self.assertEqual(seco.stderr, real.stderr)
            self.assertIn(motivo, seco.stderr)
            self.assertIn(motivo, linha)

    def test_branch_sem_pr_e_fora_da_develop_fica_nos_dois(self):
        self.lado_a_lado(self.sem_pr([]), False, "vazio: sim")

    def test_branch_sem_pr_com_o_conteudo_na_develop_sai_nos_dois(self):
        """A mescla dá uma árvore que a cópia já tem: o git não grava outra, só renova a hora da que existe, também pelo alternates."""
        d, com_hora = self.sem_pr(["da-branch"]), self.retrato
        self.retrato = lambda: {caminho[:3] for caminho in com_hora()}
        self.lado_a_lado(d, True)

    def test_pr_mesclado_sai_nos_dois_e_o_ensaio_nao_grava(self):
        self.lado_a_lado(self.pr_mesclado(), True)

    def test_commit_alem_do_pr_fica_nos_dois(self):
        d = self.pr_mesclado()
        self.git(d, *QUEM, "commit", "-q", "--allow-empty", "-m", "depois do merge")
        self.lado_a_lado(self.envelhecer(d), False, "commit fora da origem")

    def test_commit_so_no_reflog_que_o_pr_contem_sai_nos_dois(self):
        """O HEAD voltou um commit: o que só o reflog guarda está no PR, e só os objetos dele dizem isso."""
        d = self.pr_mesclado()
        self.git(d, *QUEM, "commit", "-q", "--allow-empty", "-m", "mais um")
        self.git(d, "push", "-q", "--force", "origin", "HEAD:refs/pull/7/head")
        self.git(d, "reset", "-q", "--hard", "HEAD~1")
        self.lado_a_lado(self.envelhecer(d), True)

    def test_pr_sem_o_ref_no_origin_fica_nos_dois(self):
        d = self.pr_mesclado()
        self.mesclados.write_text("8 false\n")
        self.lado_a_lado(d, False, "commit fora da origem")

    def test_mudanca_nao_salva_fica_nos_dois(self):
        d = self.pr_mesclado()
        (d / "novo").write_text("x\n")
        self.lado_a_lado(d, False, "mudança ou arquivo novo")

    def test_repositorio_aninhado_estragado_da_o_mesmo_motivo_nos_dois(self):
        """O status decide pela pasta de objetos se o `.git` aninhado é um repositório: a do ensaio não pode entrar nessa conta."""
        d = self.pr_mesclado()
        (d / ".git" / "info" / "exclude").write_text("dados\n")
        self.git(d, "init", "-q", "dados")
        self.git(d / "dados", *QUEM, "commit", "-q", "--allow-empty", "-m", "c")
        shutil.rmtree(d / "dados" / ".git" / "objects")
        self.lado_a_lado(d, False, "fica")

    def test_refspec_da_config_nao_cria_ref_no_ensaio(self):
        d = self.pr_mesclado()
        self.git(d, "config", "--add", "remote.origin.fetch", "+refs/pull/*/head:refs/remotes/pr/*")
        self.lado_a_lado(d, True)

    def test_worktree_de_pr_mesclado_nao_grava_no_principal(self):
        """Os objetos da worktree são os do principal; aqui o origin é outro repositório, com o PR um commit além."""
        nu, d = self.fora / "nu.git", self.wt / "w1"
        self.assertEqual(self.copia("worktree", str(d), "--branch", "melhoria/x").returncode, 0)
        self.git(self.origem, "clone", "-q", "--bare", ".", str(nu))
        remoto_sem_manutencao(nu)
        self.git(self.origem, "remote", "set-url", "origin", str(nu))
        self.git(d, *QUEM, "commit", "-q", "--allow-empty", "-m", "da worktree")
        self.git(d, "push", "-q", "origin", "HEAD:refs/pull/7/head")
        alem = self.git(nu, *QUEM, "commit-tree", "refs/pull/7/head^{tree}", "-p", "refs/pull/7/head", "-m", "pr").stdout.strip()
        self.git(nu, "update-ref", "refs/pull/7/head", alem)
        self.git(nu, "update-ref", "-d", "refs/heads/melhoria/x")
        self.estados.write_text("MERGED false\n")
        self.mesclados.write_text("7 false\n")
        self.lado_a_lado(self.envelhecer(d), True)

    def test_enviadas_com_pr_mesclado_da_o_mesmo_veredito_nos_dois(self):
        """O ramo vivo está no head do PR, um commit além da cópia: só com os objetos do PR a conta do --enviadas o alcança."""
        d = self.pr_mesclado()
        (self.home.parent / "falsos" / "gh").write_text(varrer.GH_ENVIADAS)
        abertos = self.home.parent / "abertos"
        abertos.write_text("")
        self.env["GH_ABERTOS"] = str(abertos)
        self.git(self.origem, "update-ref", "refs/heads/outra", "refs/pull/7/head")
        antes = self.retrato()
        seco = self.copia("varrer", "--enviadas", "--seco")
        self.assertEqual(self.retrato(), antes)
        self.assertIn("sairia 'c1': enviada", seco.stdout, seco.stderr)
        real = self.copia("varrer", "--enviadas", "--apagar")
        self.assertIn("apagada 'c1': enviada", real.stdout, real.stderr)
        self.assertFalse(d.exists())

    def test_o_alternates_do_ensaio_nao_roda_programa_da_config(self):
        d, programa, config = self.pr_mesclado(), self.fora / "programa", self.home.parent / "config-global"
        programa.write_text(f"#!/bin/sh\n: > '{self.marca}'\n")
        programa.chmod(0o755)
        config.write_text(f"[core]\n\talternateRefsCommand = {programa}\n")
        self.env["GIT_CONFIG_GLOBAL"] = str(config)
        self.assertEqual(self.copia("limpar", str(d), "--seco").returncode, 0)
        self.assertFalse(self.marca.exists())

    def test_dois_pontos_na_pasta_temporaria_recusa_sem_veredito(self):
        """O caminho partiria o PATH do ensaio: ele recusa e diz a correção, em vez de dizer que fica a cópia que a rodada real tira."""
        d, pasta = self.sem_pr(["da-branch"]), self.pasta_temporaria("com:dois")
        for args in (("limpar", str(d), "--seco"), ("varrer", "--seco")):
            with self.subTest(args=args[0]):
                r = self.copia(*args)
                self.assertEqual((r.returncode, r.stdout), (2, ""), r.stderr)
                self.assertIn("aponte o TMPDIR para uma sem `:`", r.stderr)
        self.assertEqual(os.listdir(pasta), [])
        self.assertEqual(self.copia("limpar", str(d)).returncode, 0)  # a rodada real não usa a pasta
        self.assertFalse(d.exists())

    def pasta_temporaria(self, nome="tmp"):
        """O TMPDIR só da ferramenta: o que ela deixa fora da cópia aparece aqui."""
        pasta = self.home.parent / nome
        pasta.mkdir()
        self.env["TMPDIR"] = str(pasta)
        return pasta

    def test_a_pasta_do_ensaio_some_no_fim(self):
        d, pasta = self.pr_mesclado(), self.pasta_temporaria()
        self.assertEqual(self.copia("limpar", str(d), "--seco").returncode, 0)
        self.assertEqual(os.listdir(pasta), [])

    @contextlib.contextmanager
    def preso(self, *args, **mais):
        """A ferramenta no meio do ensaio, presa num `git ls-remote` que nunca responde; no fim, sai o grupo inteiro."""
        armado, falso = self.home.parent / "armado", self.home.parent / "falsos" / "git"
        armado.unlink(missing_ok=True)
        falso.write_text(f'#!/bin/sh\ncase " $* " in *" ls-remote "*) : > {armado}; exec sleep 300 ;; esac\nexec {shutil.which("git")} "$@"\n')
        falso.chmod(0o755)
        self.addCleanup(falso.unlink, missing_ok=True)
        with subprocess.Popen(["python3", *proc_legivel.programa(varrer.BIN), *args], cwd=self.origem, env=self.env,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True, **mais) as p:
            try:
                fim = time.monotonic() + 30
                while not armado.exists() and time.monotonic() < fim:
                    time.sleep(0.05)
                self.assertTrue(armado.exists(), "a sonda armada: o git preso no ensaio")
                yield p
            finally:
                with contextlib.suppress(ProcessLookupError):  # no Ctrl-C o Python já parou o git
                    os.killpg(p.pid, signal.SIGKILL)

    def test_a_pasta_do_ensaio_some_no_sinal_e_a_saida_e_por_ele(self):
        d, pasta = self.pr_mesclado(), self.pasta_temporaria()
        for sinal in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
            for args in (("limpar", str(d), "--seco"), ("varrer", "--seco")):
                with self.subTest(sinal=sinal, args=args[0]), self.preso(*args) as p:
                    self.assertEqual(len(os.listdir(pasta)), 1, "a pasta do ensaio em uso")
                    p.send_signal(sinal)
                    self.assertEqual(p.wait(30), -sinal)
                    self.assertEqual(os.listdir(pasta), [])

    def test_o_sinal_que_quem_chamou_ignora_segue_ignorado_no_ensaio(self):
        d, pasta = self.pr_mesclado(), self.pasta_temporaria()
        with self.preso("limpar", str(d), "--seco", preexec_fn=lambda: signal.signal(signal.SIGHUP, signal.SIG_IGN)) as p:  # o nohup
            p.send_signal(signal.SIGHUP)
            with self.assertRaises(subprocess.TimeoutExpired):
                p.wait(1)
            self.assertEqual(len(os.listdir(pasta)), 1)

    def test_a_busca_do_pr_nao_dispara_a_limpeza_do_git(self):
        """A limpeza automática reescreveria a cópia (reflog, refs e pacotes) no meio do ensaio."""
        d, rastro = self.pr_mesclado(), self.home.parent / "rastro"
        self.git(d, "config", "maintenance.auto", "true")
        self.git(d, "config", "gc.auto", "1")
        self.env = {n: v for n, v in self.env.items() if not n.startswith(("GIT_CONFIG_COUNT", "GIT_CONFIG_KEY_", "GIT_CONFIG_VALUE_"))}
        self.env["GIT_TRACE"] = str(rastro)
        self.assertEqual(self.copia("limpar", str(d), "--seco").returncode, 0)
        self.assertIn("--no-write-fetch-head", rastro.read_text())
        self.assertNotIn("maintenance run", rastro.read_text())


if __name__ == "__main__":
    unittest.main()
