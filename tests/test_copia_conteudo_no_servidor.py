"""bin/forge-copia: o commit local cujo conteúdo já está no servidor não segura a cópia, e o que só ela tem segura
(COPIA-CONTEUDO-NO-SERVIDOR, v052 E900.1418).

Só cópias fictícias, em pasta temporária; o gh é falso e o origin é um repositório local."""
import os
import shutil
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_forge_copia as copia  # noqa: E402  (pelo módulo: a classe importada pelo nome rodaria aqui de novo)
import test_forge_copia_varrer as varrer  # noqa: E402
from ambiente_git import remoto_sem_manutencao  # noqa: E402

COBRE = ("bin/forge-copia",)
QUEM = ("-c", "user.name=t", "-c", "user.email=t@t")
FORA = "commit fora da origem"
MODOS = (("limpar",), ("varrer", "--apagar"), ("varrer", "--enviadas", "--apagar"))


class NoServidor(varrer.BaseVarrer):
    mesclado = copia.Limpar.mesclado
    no_processo = varrer.Apagar.no_processo

    def setUp(self):
        super().setUp()
        (self.home.parent / "falsos" / "gh").write_text(varrer.GH_ENVIADAS)
        self.env["GH_ABERTOS"] = str(self.home.parent / "abertos")
        (self.home.parent / "abertos").write_text("")
        self.nu, self.outra = self.fora / "nu.git", self.fora / "outra"
        self.git(self.origem, "clone", "-q", "--bare", ".", str(self.nu))
        remoto_sem_manutencao(self.nu)
        self.git(self.origem, "remote", "set-url", "origin", str(self.nu))
        self.git(self.fora, "clone", "-q", "-b", "develop", str(self.nu), str(self.outra))
        self.git(self.outra, "switch", "-q", "-c", "melhoria/x")

    def retrato(self):
        """Sem a hora: a busca que traz um objeto que a cópia já tem não grava outro, só renova a hora dele, também pelo alternates."""
        return {caminho[:3] for caminho in super().retrato()}

    def gravar(self, d, texto, nome="docs/parecer.md"):
        (d / nome).parent.mkdir(exist_ok=True)
        (d / nome).write_text(texto)
        self.git(d, "add", nome)
        self.git(d, *QUEM, "commit", "-q", "-m", f"grava {nome}")

    def publicar(self):
        self.git(self.outra, "push", "-q", "origin", "HEAD:refs/heads/melhoria/x")

    def levar(self, d, quantos=1):
        """Leva os últimos commits da cópia ao servidor por cherry-pick, sobre o commit de outro: o sha muda, e a cópia não sabe."""
        self.gravar(self.outra, "de outro\n", "outro.md")
        self.git(self.outra, "fetch", "-q", str(d), "HEAD")
        self.git(self.outra, *QUEM, "cherry-pick", f"FETCH_HEAD~{quantos}..FETCH_HEAD")
        self.publicar()

    def com_parecer(self, tipo="clone"):
        if tipo == "clone":
            d = self.novo("c1")
        else:
            d = self.wt / "c1"
            self.assertEqual(self.copia("worktree", str(d), "--branch", "melhoria/x").returncode, 0)
        self.gravar(d, "aprovado\n")
        return self.envelhecer(d)

    def rodar(self, d, modo):
        return self.copia(*modo, *([str(d)] if modo == ("limpar",) else []))

    def fica(self, d, motivo=FORA):
        """O ensaio e a rodada real seguram a cópia, em todo modo, pelo mesmo motivo."""
        self.envelhecer(d)
        self.assertFica(self.varrer(), d.name, motivo)
        for modo in (("limpar",), *MODOS[1:]):
            r = self.rodar(d, modo)
            self.assertIn(motivo, r.stdout + r.stderr, modo)
            self.assertTrue((d / ".git").exists(), modo)

    def sai(self, d):
        self.envelhecer(d)
        self.assertTrue(self.varrer()[d.name].startswith("sairia "))  # confere também que o ensaio não grava nada
        r = self.copia("limpar", str(d))
        self.assertEqual((r.returncode, d.exists()), (0, False), r.stderr)

    def test_parecer_levado_por_cherry_pick_sai_em_todo_modo(self):
        for tipo in ("clone", "worktree"):
            for modo in MODOS:
                with self.subTest(tipo=tipo, modo=modo):
                    self.setUp()
                    d = self.com_parecer(tipo)
                    self.levar(d)
                    self.assertTrue(self.varrer()["c1"].startswith("sairia "))
                    r = self.rodar(d, modo)
                    self.assertEqual((r.returncode, d.exists()), (0, False), r.stdout + r.stderr)

    def test_conteudo_que_nao_foi_ao_servidor_fica(self):
        d = self.com_parecer()
        self.publicar()
        self.fica(d)

    def test_um_commit_levado_e_outro_nao_fica(self):
        d = self.com_parecer()
        self.levar(d)
        self.gravar(d, "nota\n", "docs/nota.md")
        self.fica(d)

    def test_versao_intermediaria_que_so_a_copia_tem_fica(self):
        d = self.com_parecer()
        self.gravar(d, "aprovado, com ressalva\n")
        self.gravar(self.outra, "aprovado, com ressalva\n")
        self.publicar()
        self.fica(d)

    def test_versao_intermediaria_so_no_reflog_fica(self):
        d = self.com_parecer()
        (d / "docs/parecer.md").write_text("versão final\n")
        self.git(d, *QUEM, "commit", "-q", "-a", "--amend", "-m", "final")
        self.levar(d)
        self.fica(d)

    def test_arquivo_nao_rastreado_fica(self):
        d = self.com_parecer()
        self.levar(d)
        (d / "novo").write_text("x\n")
        self.fica(d, "mudança ou arquivo novo")

    def test_mesmo_blob_noutro_caminho_ou_modo_fica(self):
        d = self.com_parecer()
        self.gravar(self.outra, "aprovado\n", "docs/outro.md")
        (self.outra / "docs/parecer.md").write_text("aprovado\n")
        (self.outra / "docs/parecer.md").chmod(0o755)
        self.git(self.outra, "add", "docs/parecer.md")
        self.git(self.outra, *QUEM, "commit", "-q", "-m", "executável")
        self.publicar()
        self.fica(d)

    def test_arquivo_apagado_so_sai_se_o_servidor_tambem_apagou(self):
        d = self.com_parecer()
        self.git(d, "rm", "-q", "docs/parecer.md")
        self.git(d, *QUEM, "commit", "-q", "-m", "apaga")
        self.gravar(self.outra, "aprovado\n")
        self.publicar()
        self.fica(d)
        self.git(self.outra, "rm", "-q", "docs/parecer.md")
        self.git(self.outra, *QUEM, "commit", "-q", "-m", "apaga")
        self.publicar()
        self.sai(d)

    def test_commit_vazio_fica(self):
        d = self.novo("c1")
        self.git(d, *QUEM, "commit", "-q", "--allow-empty", "-m", "só a mensagem")
        self.fica(d)

    def test_servidor_que_nao_responde_fica(self):
        d = self.com_parecer()
        self.levar(d)
        self.git(d, "fetch", "-q", "origin", "melhoria/x")  # os objetos já estão aqui: só falta o servidor dizer que são dele
        self.nu.rename(self.fora / "fora-do-ar")
        self.envelhecer(d)
        self.assertFica(self.varrer(), "c1", FORA)
        self.assertIn(FORA, self.copia("limpar", str(d)).stderr)
        self.assertTrue(d.is_dir())

    def git_falho(self, sub, corpo="exit 128"):
        """Um `git` no PATH que, no subcomando `sub`, roda `corpo`; no resto é o de verdade."""
        falso = self.home.parent / "falsos" / "git"
        falso.write_text(f'#!/bin/sh\ncase " $* " in *" {sub} "*) {corpo} ;; esac\nexec {shutil.which("git")} "$@"\n')
        falso.chmod(0o755)

    def test_ls_remote_que_falha_depois_de_responder_fica(self):
        d = self.com_parecer()
        self.levar(d)
        self.git_falho("ls-remote --heads origin", f'{shutil.which("git")} "$@"; exit 128')
        self.assertIn(FORA, self.copia("limpar", str(d)).stderr)
        self.assertTrue(d.is_dir())

    def test_busca_que_falha_fica(self):
        d = self.com_parecer()
        self.levar(d)
        self.git_falho("fetch")
        self.assertIn(FORA, self.copia("limpar", str(d)).stderr)
        self.assertTrue(d.is_dir())

    def test_commit_local_que_nao_se_le_inteiro_fica(self):
        """A lista de arquivos para no meio: o que veio antes está no servidor, e o do commit do reflog, sem a árvore, não se sabe."""
        d = self.com_parecer()
        self.levar(d)
        self.env["GIT_COMMITTER_DATE"] = "2001-01-01T00:00:00Z"  # o mais velho sai por último na lista
        self.gravar(d, "só aqui\n", "docs/nota.md")
        arvore = self.git(d, "rev-parse", "HEAD^{tree}").stdout.strip()
        self.git(d, "reset", "-q", "--hard", "HEAD~1")
        os.unlink(d / ".git" / "objects" / arvore[:2] / arvore[2:])
        self.assertIn(FORA, self.copia("limpar", str(d)).stderr)
        self.assertTrue(d.is_dir())

    def test_commit_emendado_com_o_mesmo_conteudo_do_pr_mesclado_sai(self):
        """A branch saiu do servidor, e o squash não está na develop: só o head do PR tem o conteúdo do commit que ficou no reflog."""
        d = self.com_parecer()
        self.git(d, *QUEM, "commit", "-q", "--amend", "-m", "outra mensagem")
        origem, self.origem = self.origem, self.nu
        self.mesclado(d)
        self.origem = origem
        self.sai(d)

    def test_escrita_durante_a_consulta_ao_servidor_fica(self):
        def arquivo(d):
            (d / "no-meio").write_text("x\n")
        casos = ((arquivo, "mudança ou arquivo novo"), (lambda d: self.gravar(d, "no meio\n", "no-meio"), FORA))
        for escrever, motivo in casos:
            with self.subTest(motivo=motivo):
                self.setUp()
                d = self.com_parecer()
                self.levar(d)
                feito, vezes = [], []
                rc, saida, _ = self.no_processo(antes={"no_servidor": lambda *_: vezes.append(1) or feito or feito.append(escrever(d))},
                                                argv=("varrer", "--seco"))
                self.assertEqual((rc, len(vezes)), (0, 1), saida)  # uma consulta só
                self.assertIn(motivo, saida)

    def test_sem_rede_o_conteudo_nao_e_consultado(self):
        """O --entregues: nenhuma pergunta ao servidor, e o commit local segura."""
        d = self.com_parecer()
        self.levar(d)
        mod = varrer.carregar("forge_copia_conteudo", copia.BIN)
        perguntas = []
        mod.no_servidor = lambda *a: perguntas.append(a) or a[3]
        g = ["git", *mod.BLINDADO, "-C", str(d)]
        self.assertIn(FORA, mod.sujeira(g, str(d), False, "melhoria/x", pr_mesclado=False) or "")
        self.assertEqual(perguntas, [])


if __name__ == "__main__":
    unittest.main()
