"""v049 E1.3107 (FECHAR-ANEXAR-SEM-WORKTREE-REMOVE): o `forge-fechar --corte` grava e anexa a marca numa cópia sem worktree ligada (repositório
novo na pasta temporária, objetos por alternates), porque o sandbox protege o `.git/worktrees` e o `git worktree remove` falhava e deixava sobra.
Aqui o `git` falso recusa todo `git worktree`, como o sandbox: a marca sai igual, a pasta da cópia some no fim, o hook de envio desta cópia
roda no envio da marca e nenhuma falha da cópia mexe no repositório de quem roda.

Reaproveita o ambiente de `test_fechar_corte.Corte` (repositório temporário com remoto bare, `gh` e `git` falsos).
"""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar_corte as corte  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)

# git na frente dos falsos do corte: todo `git worktree` falha (o sandbox), `git init` cria a pasta e falha com $ESTADO/falha_init e o
# `git -C <pasta> config` falha com $ESTADO/falha_config; as chamadas recusadas vão ao registro.
GIT_SANDBOX = r'''#!/usr/bin/env bash
if [ "$1" = worktree ]; then echo "git $*" >> "$REGISTRO"; echo "fatal: .git/worktrees protegido" >&2; exit 128; fi
if [ "$1" = init ] && [ -f "$ESTADO/falha_init" ]; then mkdir -p "${@: -1}"; exit 1; fi
if [ "$1" = -C ] && [ "$3" = config ] && [ -f "$ESTADO/falha_config" ]; then exit 1; fi
exec "$FALSO_GIT_DO_CORTE" "$@"
'''
GANCHO = '#!/usr/bin/env bash\nwhile read -r _ _ ref _; do echo "gancho $ref" >> "$REGISTRO"; done\n'


class MarcaSemWorktree(unittest.TestCase):
    tearDown, git, fechar, chamadas = corte.Corte.tearDown, corte.Corte.git, corte.Corte.fechar, corte.Corte.chamadas
    versao, fragmentos, novo_fragmento, no_origin = corte.Corte.versao, corte.Corte.fragmentos, corte.Corte.novo_fragmento, corte.Corte.no_origin

    def setUp(self):
        corte.Corte.setUp(self)
        (self.tmp / "bin3").mkdir()
        (self.tmp / "bin3" / "git").write_text(GIT_SANDBOX, encoding="utf-8")
        (self.tmp / "bin3" / "git").chmod(0o755)
        self.pasta_tmp = self.tmp / "t"
        self.pasta_tmp.mkdir()
        self.env.update(FALSO_GIT_DO_CORTE=str(self.tmp / "bin2" / "git"), TMPDIR=str(self.pasta_tmp),
                        PATH=f"{self.tmp / 'bin3'}:{self.env['PATH']}")

    def gancho_em(self, ganchos):
        ganchos.mkdir(exist_ok=True)
        (ganchos / "pre-push").write_text(GANCHO, encoding="utf-8")
        (ganchos / "pre-push").chmod(0o755)
        return ganchos

    def com_gancho(self):
        self.git("config", "core.hooksPath", str(self.gancho_em(self.tmp / "ganchos")))
        self.git("config", "user.name", "Autor Local")  # só na config local: a cópia da marca precisa levá-la

    def gancho_roda_na_marca(self):
        self.fragmentos(2)
        self.registro.write_text("")
        r = self.fechar("--corte")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn(f"gancho refs/heads/{corte.MARCA}", self.chamadas())
        self.assertEqual(self.sobras(), [])

    def sobras(self):
        return sorted(str(p) for p in self.pasta_tmp.glob("*/marca"))

    def test_marca_gravada_sem_worktree_e_a_copia_some(self):
        self.fragmentos(2)
        self.com_gancho()
        self.registro.write_text("")
        r = self.fechar("--corte")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual([c for c in self.chamadas() if c.startswith("git worktree")], [])
        self.git("fetch", "-q", "origin", corte.MARCA)
        self.assertEqual(json.loads(self.git("show", "FETCH_HEAD:.claude-plugin/plugin.json"))["version"], "0.9.1")
        self.assertEqual(self.git("rev-parse", "FETCH_HEAD^"), self.git("rev-parse", "origin/develop"))
        self.assertIn(f"gancho refs/heads/{corte.MARCA}", self.chamadas())  # o hook de envio desta cópia roda na marca
        self.assertEqual(self.git("log", "-1", "--format=%an", "FETCH_HEAD"), "Autor Local")
        self.assertEqual(self.sobras(), [])
        self.assertEqual(self.git("symbolic-ref", "HEAD"), "refs/heads/develop")

    # R-VERIFY (QA A1, segurança A1, S1 e S2): o hook vale na marca também quando não vem do core.hooksPath literal da config local.
    # Sondas da segurança (58c7d0d), espera HOOK-RODOU no push da cópia; aqui o gancho registra `gancho <ref>`:
    # S1: sonda.sh caso-githooks githooks (pre-push em .git/hooks, sem core.hooksPath; copia_da_marca do head e git push na cópia)
    # S2: sonda.sh caso-include include (core.hooksPath vindo de include.path da config local)
    def test_gancho_em_git_hooks_sem_hooks_path_roda_na_marca(self):  # S1: só o .git/hooks, que a worktree dividia
        self.gancho_em(self.proj / ".git" / "hooks")
        self.gancho_roda_na_marca()

    def test_hooks_path_por_include_roda_na_marca(self):  # S2: o core.hooksPath vem do include.path da config local
        incluido = self.tmp / "incluido.cfg"
        incluido.write_text(f"[core]\n\thooksPath = {self.gancho_em(self.tmp / 'ganchos-inc')}\n", encoding="utf-8")
        self.git("config", "include.path", str(incluido))
        self.gancho_roda_na_marca()

    def test_hooks_path_global_vale_na_marca(self):  # o global não é trocado pelo hooks/ do diretório comum
        with open(self.tmp / "gitconfig", "a", encoding="utf-8") as cfg:
            cfg.write(f"[core]\n\thooksPath = {self.gancho_em(self.tmp / 'ganchos-glob')}\n")
        self.gancho_roda_na_marca()

    def test_anexar_sem_worktree_e_a_copia_some(self):
        self.fragmentos(2)
        self.assertEqual(self.fechar("--corte").returncode, 0)
        self.novo_fragmento()
        self.registro.write_text("")
        r = self.fechar("--corte")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual([c for c in self.chamadas() if c.startswith("git worktree")], [])
        self.git("fetch", "-q", "origin", corte.MARCA)
        self.assertIn("- novo depois do corte", self.git("show", "FETCH_HEAD:CHANGELOG.md"))
        self.assertEqual(self.sobras(), [])

    def test_init_que_falha_nao_mexe_no_repositorio(self):
        # A pasta temporária dentro do projeto: sem a parada no init, o config e o checkout da cópia cairiam no repositório de quem roda.
        dentro = self.proj / "tmp-dentro"
        dentro.mkdir()
        self.fragmentos(2)
        (self.estado / "falha_init").write_text("")
        r = self.fechar("--corte", TMPDIR=str(dentro))
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo V5: a marca da 0.9.1 não foi gravada nem enviada", r.stderr)
        self.assertEqual(self.git("symbolic-ref", "HEAD"), "refs/heads/develop")
        self.assertEqual(self.no_origin(corte.MARCA), "")

    def test_config_que_falha_nao_envia(self):
        self.fragmentos(2)
        self.com_gancho()
        (self.estado / "falha_config").write_text("")
        r = self.fechar("--corte")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo V5: a marca da 0.9.1 não foi gravada nem enviada", r.stderr)
        self.assertEqual(self.no_origin(corte.MARCA), "")

    def test_hooks_path_do_diretorio_comum_que_falha_nao_envia(self):  # sem config local: falha o core.hooksPath do hooks/ comum
        self.fragmentos(2)
        (self.estado / "falha_config").write_text("")
        r = self.fechar("--corte")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo V5: a marca da 0.9.1 não foi gravada nem enviada", r.stderr)
        self.assertEqual(self.no_origin(corte.MARCA), "")

    def test_sem_pasta_temporaria_para(self):
        self.fragmentos(2)
        r = self.fechar("--corte", TMPDIR=str(self.tmp / "nao-existe"))
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo V5: sem pasta temporária para a cópia da marca (nada foi gravado)", r.stderr)
        self.assertEqual(self.no_origin(corte.MARCA), "")
        self.assertEqual(self.fechar("--corte").returncode, 0)
        self.novo_fragmento()
        antes = self.no_origin(corte.MARCA)
        r = self.fechar("--corte", TMPDIR=str(self.tmp / "nao-existe"))
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo V5: sem pasta temporária para a cópia da marca (nada foi anexado)", r.stderr)
        self.assertEqual(self.no_origin(corte.MARCA), antes)


if __name__ == "__main__":
    unittest.main()
