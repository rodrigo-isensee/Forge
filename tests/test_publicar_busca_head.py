"""PUBLICAR-ANCESTRAL-FALSO (v049 E1.4308): o `forge-check parecer publicar` busca o head do PR que falta na cópia, pelo `git()` do
forge-check, e decide sempre pelo sha que o `gh` devolveu. Head que segue ausente: a recusa diz para rodar `git fetch origin`; o
"não é ancestral" fica para a história que a cópia tem inteira. Sem rede: a classe `Ancestral` de test_publicar_ancestral.py (`gh`
falso, `git` falso só no `fetch`, que falha ou lê de uma cópia local) e repositório e HOME temporários (AR-4)."""
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_manutencao  # noqa: E402
from test_publicar_ancestral import Ancestral, BRANCH, fc, fp  # noqa: E402

AUSENTE, REESCRITA = "não está nesta cópia", "não é ancestral"
QA, CODIGO = {"docs/qa/v9.md": "# qa\n"}, {"src/codigo.py": "x = 2\n"}


class BuscaHead(Ancestral):
    def setUp(self):
        super().setUp()
        self.env = sem_manutencao(self.env)  # a leitura estática do test_ambiente_git lê o módulo
        self.outro = self.tmp / "outro"

    def outra_copia(self, *lotes, base=None):
        """Outra cópia da branch, com um commit por lote depois de X (ou de `base`); o `fetch` lê dela. Devolve os shas."""
        shutil.rmtree(self.outro, ignore_errors=True)
        self.git("clone", "-q", str(self.repo), str(self.outro))
        self.git("switch", "-q", BRANCH, cwd=self.outro)
        self.git("reset", "-q", "--hard", base or self.x, cwd=self.outro)
        self.fetch(modo="traz", de=self.outro)
        return [self.commita(lote, cwd=self.outro) for lote in lotes]

    def tem(self, sha):
        return subprocess.run(["git", "cat-file", "-e", f"{sha}^{{commit}}"], cwd=self.repo, env=self.env,
                              capture_output=True).returncode == 0

    def recusa_ausente(self, h):
        saida = self.recusa()
        self.assertIn(f"o commit {self.x[:7]} não é o head do PR ({h[:7]}): o head {AUSENTE}", saida)
        self.assertIn("rode `git fetch origin` e", saida, "o comando sugerido é fixo")
        self.assertNotIn(REESCRITA, saida)
        self.assertNotIn(BRANCH, saida)

    def test_busca_que_falha_diz_o_que_fazer(self):
        h, = self.outra_copia(QA)
        self.fetch(modo="falha")
        self.head(h)
        self.recusa_ausente(h)
        self.assertEqual(len(self.buscou()), 1)
        self.assertIs(fc().e_ancestral(str(self.repo), self.x, h), False, "o `e_ancestral` não muda: commit ausente é falso")

    def test_prazo_vencido_recusa_do_mesmo_modo(self):
        h, = self.outra_copia(QA)
        self.head(h)
        git, buscas = fc().git, []

        def sem_resposta(raiz, *args, **k):
            if args[0] == "fetch":
                buscas.append(args)
                raise subprocess.TimeoutExpired("git", 5)
            return git(raiz, *args, **k)
        with mock.patch.object(fc(), "git", sem_resposta):
            self.recusa_ausente(h)
        self.assertEqual(len(buscas), 1)

    def test_head_trazido_publica_no_commit_revisado(self):
        """O status e o agregado vão para X, também quando a branch já andou depois da leitura do `gh`; a cópia não ganha ref."""
        h, _ = self.outra_copia(QA, CODIGO)
        self.assertFalse(self.tem(h))
        self.head(h)
        refs = self.git("for-each-ref")
        rc, saida = self.publica()
        self.assertEqual(rc, 0, saida)
        self.assertEqual(len(self.buscou()), 1)
        gravados = [next(x for x in c if "/statuses/" in x) for c in self.gravou_status()]
        self.assertGreaterEqual(len(gravados), 3)
        self.assertTrue(all(alvo.endswith(f"/statuses/{self.x}") for alvo in gravados), gravados)
        self.assertEqual(self.git("for-each-ref"), refs)
        self.assertFalse((self.repo / ".git" / "FETCH_HEAD").exists())

    def test_head_presente_nao_busca(self):
        self.head(self.commita(QA))
        self.assertEqual(self.publica()[0], 0)
        self.assertEqual(self.buscou(), [])

    def test_head_trazido_passa_pela_mesma_conferencia(self):
        for nome, lotes, ruim in (("código no meio", (CODIGO, QA), 0), ("misto", (QA | CODIGO,), 0),
                                  ("aceite", (QA, {"docs/security/aceites/v9.md": "# a\n"}), 1)):
            with self.subTest(nome):
                shas = self.outra_copia(*lotes)
                self.head(shas[-1])
                self.recusa(shas[ruim])
                self.assertTrue(self.tem(shas[-1]), "a busca trouxe o head")
        with self.subTest("merge"):
            self.outra_copia(QA)
            self.git("switch", "-q", "-c", "lateral", self.x, cwd=self.outro)
            self.commita({"docs/security/v9.md": "# s\n"}, cwd=self.outro)
            self.git("switch", "-q", BRANCH, cwd=self.outro)
            self.git("merge", "-q", "--no-ff", "-m", "merge", "lateral", cwd=self.outro)
            merge = self.git("rev-parse", "HEAD", cwd=self.outro)
            self.head(merge)
            self.recusa(merge)

    def test_historia_reescrita_mantem_o_texto(self):
        h, = self.outra_copia(QA, base=self.base)
        self.head(h)
        for caso in ("head trazido pela busca", "head já na cópia"):
            with self.subTest(caso):
                saida = self.recusa()
                self.assertIn(f"{REESCRITA} do head {h[:7]}", saida)
                self.assertNotIn(AUSENTE, saida)
                self.assertEqual(len(self.buscou()), 1, "não busca de novo o que já tem")

    def test_vale_o_sha_do_gh_e_nao_a_ponta_trazida(self):
        """O sha que o `gh` devolveu não vem com a ponta da branch: recusa, mesmo com a ponta só de parecer."""
        self.outra_copia(QA)
        h = "ab" * 20
        self.head(h)
        self.recusa_ausente(h)
        self.assertEqual(len(self.buscou()), 1)

    def test_branch_vai_como_ref_completa(self):
        for branch in (BRANCH, "-q", "melhoria/a;b"):
            with self.subTest(branch):
                with self.assertRaisesRegex(fp().Recusa, AUSENTE) as e:
                    fc().aceito_no_publicar(str(self.repo), fp(), self.x, branch)("ab" * 20)
                self.assertEqual(self.buscou()[-1][-2:], ["origin", f"refs/heads/{branch}"])
                self.assertNotIn(branch, str(e.exception))

    def test_busca_nao_roda_programa_da_config_da_copia(self):
        marca, programa, ganchos = self.tmp / "rodou", self.tmp / "programa", self.tmp / "ganchos"
        programa.write_text(f"#!/bin/sh\necho x >> '{marca}'\nexit 1\n", encoding="utf-8")
        (self.bin / "ssh").write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        programa.chmod(0o755), (self.bin / "ssh").chmod(0o755), ganchos.mkdir()
        shutil.copy(programa, ganchos / "reference-transaction")
        h, = self.outra_copia(QA)
        for chave, valor in (("core.fsmonitor", programa), ("remote.origin.uploadpack", programa), ("core.sshCommand", programa),
                             ("core.hooksPath", ganchos)):
            self.git("config", chave, str(valor))
        marca.unlink(missing_ok=True)
        aceito = fc().aceito_no_publicar(str(self.repo), fp(), self.x, BRANCH)
        self.assertTrue(aceito(h))
        self.fetch(modo="traz", de="ssh://exemplo.invalid/a/b")
        with self.assertRaisesRegex(fp().Recusa, AUSENTE):
            aceito("ab" * 20)
        self.assertEqual(len(self.buscou()), 2)
        self.assertFalse(marca.exists())

    def test_busca_usa_a_config_de_rede_do_ambiente(self):
        """O endereço do `origin` só leva à outra cópia pela config que o ambiente injeta: sem ela, o head não vem."""
        h, = self.outra_copia(QA)
        url = "https://github.com/dono/repo.git"
        self.fetch(modo="traz", de=url)
        self.head(h)
        with mock.patch.dict(os.environ, {"GIT_CONFIG_PARAMETERS": f"'url.{self.outro}.insteadOf={url}'"}):
            rc, saida = self.publica()
        self.assertEqual(rc, 0, saida)

    def test_copia_rasa_recusa_sem_falar_em_historia_reescrita(self):
        """O head está na cópia e a história entre ele e X, não: a cópia não prova nada, e a recusa diz isso."""
        h = self.outra_copia(QA, {"docs/security/v9.md": "# s\n"})[-1]
        self.git("fetch", "-q", "--depth=1", f"file://{self.outro}", BRANCH)
        self.head(h)
        saida = self.recusa()
        self.assertIn("a cópia é rasa", saida)
        self.assertIn("rode `git fetch --unshallow origin`", saida)
        self.assertNotIn(REESCRITA, saida)

    def test_copia_rasa_com_codigo_no_intervalo_aponta_o_commit(self):
        """Com X alcançável do head, a cópia rasa não muda o motivo: o commit de código segue apontado."""
        ruim = self.commita(CODIGO)
        (self.repo / ".git" / "shallow").write_text(self.x + "\n", encoding="utf-8")
        self.assertEqual(self.git("rev-parse", "--is-shallow-repository"), "true")
        self.head(ruim)
        self.assertNotIn("rasa", self.recusa(ruim))


if __name__ == "__main__":
    unittest.main()
