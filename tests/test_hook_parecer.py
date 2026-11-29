"""MERGE-SO-MERGE-COMMIT-NA-DEVELOP (v048 E14.306): o hook `parecer` recusa `gh pr merge` com `--squash` ou `--rebase` na
develop e na homolog (o squash do #994 deixou o parecer e a entrega apontando para commits fora da develop) e, sem método,
só avisa o usuário (`systemMessage`, saída 0).

Roda o `principal` do hook no mesmo processo, numa cópia git temporária com `develop` e `feature/x`; o `verificar` (a
conferência do parecer) é trocado por um que aprova, para o teste ver só o método.

O git da cópia roda com o ambiente do ponto único (`ambiente_git.sem_manutencao`). Sondas da 1ª rodada (44afdc4) que
provaram o bloqueante, hoje OK:
- review S1: `python3 -m unittest tests.test_ambiente_git.LeituraEstatica.test_nenhum_modulo_roda_git_sem_o_ponto_unico` no d08bfc54
- segurança S1: python3 -m unittest tests.test_ambiente_git.LeituraEstatica.test_nenhum_modulo_roda_git_sem_o_ponto_unico"""
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HOOKS = Path(__file__).resolve().parent.parent / "hooks"
sys.path.insert(0, str(HOOKS))
import parecer  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_manutencao  # noqa: E402

AMBIENTE = sem_manutencao({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": "/nonexistent",
                           "GIT_CONFIG_NOSYSTEM": "1", "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"})


class HookFalso:
    def __init__(self, raiz, comando):
        self.raiz, self.entrada = raiz, {"tool_name": "Bash", "tool_input": {"command": comando}, "cwd": str(raiz)}

    def campo(self, *chaves):
        valor = self.entrada
        for chave in chaves:
            valor = valor.get(chave) if isinstance(valor, dict) else None
        return valor

    def cwd(self):
        return self.raiz

    def projeto(self, inicio, clone_do_forge=False):
        return self.raiz


class SoMergeCommit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.raiz = Path(cls._tmp.name).resolve()
        for args in (["init", "-q", "-b", "develop"], ["commit", "-q", "--allow-empty", "-m", "base"],
                     ["branch", "feature/x"], ["branch", "homolog"]):
            subprocess.run(["git", "-C", str(cls.raiz), *args], check=True, env=AMBIENTE, capture_output=True)

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def setUp(self):
        getattr(parecer, "AVISOS", []).clear()  # na base sem a guarda, o teste falha pela asserção, não pelo nome
        parecer.critico_ou_alias.cache_clear()

    def rodar(self, comando):
        """(código, stderr, stdout) do `principal`: 2 se recusou, 0 se passou."""
        erro, saida = io.StringIO(), io.StringIO()
        with mock.patch.object(parecer, "verificar"), mock.patch.dict(os.environ, AMBIENTE, clear=True), \
                contextlib.redirect_stderr(erro), contextlib.redirect_stdout(saida):
            try:
                parecer.principal(HookFalso(self.raiz, comando))
                codigo = 0
            except SystemExit as fim:
                codigo = fim.code
        return codigo, erro.getvalue(), saida.getvalue()

    def test_squash_e_rebase_na_develop_recusam_com_o_comando_certo(self):
        for comando in ("gh pr merge feature/x --squash", "gh pr merge feature/x --rebase", "gh pr merge feature/x -s",
                        "gh pr merge feature/x -sd", "gh pr merge feature/x -r --match-head-commit abc",
                        "gh pr merge feature/x --squash=true", "gh pr merge feature/x --merge --squash"):
            with self.subTest(comando=comando):
                codigo, erro, _ = self.rodar(comando)
                self.assertEqual(codigo, 2, erro)
                self.assertIn("R-FLUXO", erro)
                self.assertIn("gh pr merge feature/x --merge --match-head-commit", erro)

    def test_squash_na_promocao_a_homolog_recusa(self):
        codigo, erro, _ = self.rodar("gh pr merge develop --squash")
        self.assertEqual(codigo, 2, erro)
        self.assertIn("na homolog", erro)

    def test_merge_commit_passa_sem_aviso(self):
        for comando in ("gh pr merge feature/x --merge --match-head-commit abc", "gh pr merge feature/x -md",
                        "gh pr merge feature/x --merge --squash=false"):
            with self.subTest(comando=comando):
                self.assertEqual(self.rodar(comando), (0, "", ""))

    def test_valor_de_opcao_e_depois_do_traco_duplo_nao_sao_metodo(self):
        """`-t --squash` é o título; `-b-s`, o corpo; depois de `--`, o gh não lê opção: sem método, só o aviso."""
        for comando in ("gh pr merge feature/x -t --squash", "gh pr merge feature/x -b-s", "gh pr merge feature/x -- -s"):
            with self.subTest(comando=comando):
                codigo, _, saida = self.rodar(comando)
                self.assertEqual(codigo, 0)
                self.assertIn("sem método", saida)

    def test_sem_metodo_avisa_o_usuario_e_passa(self):
        codigo, erro, saida = self.rodar("gh pr merge feature/x")
        self.assertEqual(codigo, 0)
        self.assertIn("systemMessage", saida, "sem método, o usuário recebe o aviso")
        aviso = json.loads(saida)["systemMessage"]
        self.assertIn("gh pr merge feature/x --merge --match-head-commit", aviso)
        self.assertIn(aviso, erro)

    def test_base_fora_da_develop_e_da_homolog_nao_confere_o_metodo(self):
        subprocess.run(["git", "-C", str(self.raiz), "config", "branch.feature/x.gh-merge-base", "release"], check=True,
                       env=AMBIENTE)
        try:
            self.assertEqual(self.rodar("gh pr merge feature/x --squash"), (0, "", ""))
        finally:
            subprocess.run(["git", "-C", str(self.raiz), "config", "--unset", "branch.feature/x.gh-merge-base"],
                           check=True, env=AMBIENTE)


if __name__ == "__main__":
    unittest.main()
