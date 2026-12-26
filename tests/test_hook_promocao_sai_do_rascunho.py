"""E900.398: no clone do Forge, o `ready` e o `merge` do PR `promocao/<versão>` (base homolog) decidem pela conferência da
promoção, não por parecer com o nome da branch, e só esses dois comandos ganham o prazo longo. Sem rede: repositório de
brinquedo com remoto local e `gh` falso."""
import contextlib
import io
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI.parent / "hooks"))
import test_promover_homolog as promo  # noqa: E402  (o módulo: o repositório de brinquedo, sem herdar os testes dele)
from test_hooks import RelogioFalso  # noqa: E402

import _comum  # noqa: E402
import parecer  # noqa: E402

HOOK = AQUI.parent / "hooks" / "parecer.py"
RAMO = "promocao/0.2.0"
PRONTO = f"gh pr ready {RAMO}"
MESCLAR = f"{promo.MERGE} {RAMO} --merge"
GH = ('#!/bin/sh\necho "gh $*" >> "$REGISTRO"\ncase "$1 $2" in\n'
      '  "pr view") cat "$ESTADO/pr" ;;\n  "pr checks") cat "$ESTADO/checks" ;;\n  *) exit 64 ;;\nesac\n')


class Promocao(promo.Promover):
    def setUp(self):
        super().setUp()
        (self.tmp / "bin").mkdir()
        (self.tmp / "bin" / "gh").write_text(GH, encoding="utf-8")
        (self.tmp / "bin" / "gh").chmod(0o755)

    def marcar(self, sha=None, **pr):
        """A branch `promocao/0.2.0` local e no remoto em `sha` (padrão: a develop) e o PR dela no `gh` falso."""
        sha = sha or self.git("rev-parse", "develop")
        self.git("branch", "-f", RAMO, sha)
        self.git("push", "-q", "-f", "origin", RAMO)
        self.git("fetch", "-q", "origin")
        dados = {"baseRefName": "homolog", "headRefOid": sha, "state": "OPEN", "isCrossRepository": False, **pr}
        (self.estado / "pr").write_text(json.dumps(dados))
        return sha

    def hook(self, comando, **extra):
        entrada = {"tool_name": "Bash", "tool_input": {"command": comando}, "hook_event_name": "PreToolUse",
                   "cwd": str(self.proj)}
        env = {**self.env, "PATH": f"{self.tmp / 'bin'}{os.pathsep}{self.env['PATH']}",
               "CLAUDE_PROJECT_DIR": str(self.proj)}
        env.pop("FORGE_GUARDA_ABERTA", None)
        env.update(extra)
        return subprocess.run([sys.executable, "-s", "-E", str(HOOK)], input=json.dumps(entrada), cwd=self.proj, env=env,
                              capture_output=True, text=True, timeout=90)

    def passa(self, comando):
        r = self.hook(comando)
        self.assertEqual(r.returncode, 0, r.stderr)

    def recusa(self, comando, motivo):
        r = self.hook(comando)
        self.assertEqual(r.returncode, 2, f"{comando}: {r.stdout}{r.stderr}")
        self.assertRegex(r.stderr, motivo)


class Aprovada(Promocao):
    def test_marca_aprovada_sai_do_rascunho_e_e_mesclada(self):
        self.pronta()
        sha = self.marcar()
        for comando in (PRONTO, MESCLAR, f"cd {self.proj} && {MESCLAR} --match-head-commit {sha} --delete-branch"):
            with self.subTest(comando=comando):
                self.passa(comando)

    def test_sem_a_branch_local_e_com_git_dir_herdado(self):
        self.pronta()
        self.marcar()
        self.git("branch", "-D", RAMO)
        r = self.hook(PRONTO, GIT_DIR=str(self.tmp / "nao-existe"))
        self.assertEqual(r.returncode, 0, r.stderr)


class Recusadas(Promocao):
    def test_commit_fora_da_develop(self):
        self.pronta()
        self.git("switch", "-q", "-c", "lado")
        self.git("commit", "-q", "--allow-empty", "-m", "fora da develop")
        self.marcar(self.git("rev-parse", "HEAD"))
        self.recusa(PRONTO, "não está na develop")

    def test_marca_sem_parecer(self):
        self.escrever(".claude-plugin/plugin.json", json.dumps({"name": "forge", "version": "0.2.0"}))
        self.avancar(CHANGELOG_md=promo.CHANGELOG.format(np="", v="0.2.0"))
        self.marcar()
        for comando in (PRONTO, MESCLAR):
            with self.subTest(comando=comando):
                self.recusa(comando, "não promovível: promover-homolog: forge-check pr release-0.2.0.*faltando")

    def test_marca_com_parecer_reprovado(self):
        self.pronta()
        self.avancar(docs__reviews__ruim_md=promo.PARECER.format(p="ruim", v="reprovado"))
        self.marcar()
        self.recusa(MESCLAR, "não promovível: promover-homolog: pareceres não aprovados.*reprovado")

    def test_base_que_nao_e_a_homolog(self):
        self.pronta()
        for base in ("develop", "main"):
            self.marcar(baseRefName=base)
            for comando in (PRONTO, MESCLAR):
                with self.subTest(base=base, comando=comando):
                    self.recusa(comando, "homolog")

    def test_pr_de_outro_commit_fechado_ou_de_fork(self):
        self.pronta()
        for campo, valor in (("headRefOid", "0" * 40), ("state", "CLOSED"), ("isCrossRepository", True)):
            self.marcar(**{campo: valor})
            with self.subTest(campo=campo):
                self.recusa(PRONTO, "PR ")

    def test_nome_parecido_segue_pelo_parecer(self):
        self.pronta()
        sha = self.marcar()
        for nome in ("promocao-0.2.0", "PROMOCAO/0.2.0", "promocao/x", "promocao/0.2.0-x", f"origin/{RAMO}"):
            if not nome.startswith("origin/"):
                self.git("branch", "-f", nome, sha)
            with self.subTest(nome=nome):
                self.recusa(f"gh pr ready {nome}", "parecer")
        self.recusa("gh pr ready promocao/", "R-")
        self.recusa(f"{promo.MERGE} {RAMO}-x --merge", "parecer")

    def test_versao_do_nome_que_nao_e_a_da_marca(self):
        self.pronta()
        sha = self.marcar()
        self.git("branch", "promocao/0.3.0", sha)
        self.git("push", "-q", "origin", "promocao/0.3.0")
        self.recusa("gh pr ready promocao/0.3.0", "versão")

    def test_versao_que_ja_esta_na_homolog(self):
        self.pronta()
        self.marcar()
        self.git("push", "-q", "origin", "develop:homolog")
        self.git("fetch", "-q", "origin")
        self.recusa(PRONTO, "não é a marca")

    def test_branch_que_nao_esta_no_remoto(self):
        self.pronta()
        self.marcar()
        self.git("push", "-q", "origin", f":{RAMO}")
        self.recusa(PRONTO, f"falta no remoto: refs/heads/{RAMO}")

    def test_no_projeto_a_promocao_segue_pelo_parecer(self):
        self.pronta()
        self.marcar()
        self.escrever(".forge/versao", "0.1.0\n")
        self.recusa(MESCLAR, "parecer")

    def test_commit_local_diferente_do_remoto(self):
        self.pronta()
        self.marcar()
        self.git("branch", "-f", RAMO, "develop~1")
        self.recusa(PRONTO, "local.*remoto")

    def test_homolog_e_main_locais_atrasadas_ou_trocadas(self):
        self.pronta()
        sha = self.marcar()
        for ref in ("homolog", "main"):
            antes = self.git("rev-parse", f"refs/remotes/origin/{ref}")
            self.git("update-ref", f"refs/remotes/origin/{ref}", sha)
            with self.subTest(ref=ref):
                self.recusa(PRONTO, f"origin/{ref}.*git fetch")
            self.git("update-ref", f"refs/remotes/origin/{ref}", antes)

    def test_formas_do_comando_fora_das_aceitas(self):
        self.pronta()
        self.marcar()
        for comando in (f"{MESCLAR} --auto", f"{MESCLAR} --admin", f"{promo.MERGE} {RAMO} --squash",
                        f"{MESCLAR} -R outro/repo", f"GH_HOST=outro.example {MESCLAR}", f"git fetch && {MESCLAR}",
                        f"{PRONTO} && {MESCLAR}", f'cd "$X" && {MESCLAR}'):
            with self.subTest(comando=comando):
                self.recusa(comando, "R-")

    def test_check_pendente_vermelho_ou_ausente_recusa_o_merge(self):
        self.pronta()
        self.marcar()
        casos = (promo.checks(*promo.VERDES[:2], ("catraca", "skipping")),
                 promo.checks(*promo.VERDES[:2], ("catraca", "pending")), promo.checks(*promo.VERDES, ("x", "fail")),
                 promo.checks(*promo.VERDES[:2]), promo.checks(*promo.VERDES, evento="push"), "[]")
        for saida in casos:
            (self.estado / "checks").write_text(saida)
            with self.subTest(saida=saida):
                self.recusa(MESCLAR, "check")

    def test_leitura_que_falha_recusa(self):
        self.pronta()
        self.marcar()
        (self.estado / "pr").write_text("não é JSON")
        self.recusa(PRONTO, "não li")
        (self.estado / "pr").unlink()
        self.recusa(PRONTO, "não li")
        self.marcar()
        (self.estado / "checks").unlink()
        self.recusa(MESCLAR, "não li")
        (self.tmp / "bin" / "gh").write_text("#!/bin/sh\necho sem-sessao-do-gh\nexit 1\n")
        self.recusa(PRONTO, "não li o PR: sem-sessao-do-gh")
        self.git("remote", "set-url", "origin", str(self.tmp / "sumiu.git"))
        self.recusa(PRONTO, "não li o remoto")

    def test_lista_de_checks_obrigatorios_vazia_recusa(self):
        with mock.patch.object(parecer.re, "findall", lambda *_a: []), \
                mock.patch.object(parecer, "lido_como_json", lambda *_a, **_k: []), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            parecer.checks_verdes(self.proj, RAMO)


class Forma(unittest.TestCase):
    def test_so_a_forma_exata_e_linha_de_promocao(self):
        def forma(texto):
            return parecer.linha_de_promocao(parecer.palavras_do_texto(texto).simples)

        for texto in (PRONTO, MESCLAR, f"cd /x && {MESCLAR} -d"):
            with self.subTest(texto=texto):
                self.assertTrue(forma(texto))
        for texto in ("gh pr ready", "gh pr ready melhoria/x", f"git pr ready {RAMO}", f"gh issue ready {RAMO}",
                      f"gh pr view {RAMO}", f'cd "$X" && {PRONTO}', f"cd `pwd` && {PRONTO}", f"{PRONTO} --undo", "cd /x",
                      f"cd /a /b && {PRONTO}", f"echo x && {PRONTO}"):
            with self.subTest(texto=texto):
                self.assertFalse(forma(texto))


class Prazo(unittest.TestCase):
    """O prazo longo vale só para os dois comandos da promoção, e vencido recusa."""

    def decidir(self, comando, demora=0.0):
        relogio = RelogioFalso(_comum.PrazoVencido)
        entrada = {"tool_name": "Bash", "tool_input": {"command": comando}, "hook_event_name": "PreToolUse",
                   "cwd": str(AQUI.parent)}
        ambiente = {k: v for k, v in os.environ.items() if k != "FORGE_GUARDA_ABERTA"}
        with mock.patch.dict(os.environ, {**ambiente, "CLAUDE_PROJECT_DIR": str(AQUI.parent)}, clear=True), \
                mock.patch("sys.stdin", io.StringIO(json.dumps(entrada))), \
                mock.patch.object(_comum, "carga_por_nucleo", lambda: 0.0), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as saida:
            _comum.executar("parecer", lambda _h: relogio.dormir(demora), parecer.CriticoOuAlias, clone_do_forge=True,
                            regra_do_prazo="R-REVIEW", prazo_longo=parecer.MERGE_DE_PR, relogio=relogio,
                            armar=relogio.armar, idade=0.0)
        return saida.exception.code, relogio.armados

    def test_so_os_dois_comandos_da_promocao_ganham_40_s(self):
        for comando in (PRONTO, MESCLAR, f"cd /x && {PRONTO} 2>&1"):
            with self.subTest(comando=comando):
                self.assertEqual(self.decidir(comando, 39.0), (0, [3.0, _comum.PRAZO_DO_MERGE_S, 40.0, 0]))
        for comando in (f"{promo.MERGE} melhoria/x --merge", "gh pr ready melhoria/x", f"{PRONTO} && echo x",
                        f"{promo.MERGE} melhoria/x && {PRONTO}"):
            with self.subTest(comando=comando):
                self.assertEqual(self.decidir(comando)[1], [3.0, _comum.PRAZO_DO_MERGE_S, 0])
        self.assertEqual(self.decidir(f"gh pr view {RAMO}")[1], [3.0, 0])

    def test_vencido_recusa(self):
        self.assertEqual(self.decidir(PRONTO, 40.0)[0], 2)

    def test_timeout_do_hooks_json_acima_do_prazo(self):
        d = json.loads((AQUI.parent / "hooks" / "hooks.json").read_text(encoding="utf-8"))
        limites = [h["timeout"] for g in d["hooks"]["PreToolUse"] for h in g["hooks"]
                   if any(a.endswith("/hooks/parecer.py") for a in h.get("args", []))]
        self.assertEqual(len(limites), 1)
        self.assertGreaterEqual(limites[0], 40 + 5)


if __name__ == "__main__":
    unittest.main()
