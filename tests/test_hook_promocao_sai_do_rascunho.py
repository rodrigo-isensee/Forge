"""E900.398: no clone do Forge, o `ready` do PR `promocao/<versão>` (base homolog) decide pela conferência da promoção, não
por parecer com o nome da branch, e só ele ganha o prazo longo; o `merge` dela segue pedindo o parecer. Sem rede:
repositório de brinquedo, remoto local atrás de um `ssh` falso (o `origin` é o endereço do Forge) e `gh` falso."""
import contextlib
import io
import json
import os
import re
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
ORIGEM = "git@github.com:rodrigo-isensee/Forge"
GH = '#!/bin/sh\necho "gh $*" >> "$REGISTRO"\ncase "$1 $2" in\n  "pr view") cat "$ESTADO/pr" ;;\n  *) exit 64 ;;\nesac\n'


class Promocao(promo.Promover):
    def setUp(self):
        super().setUp()
        (self.tmp / "bin").mkdir()
        (self.tmp / "bin" / "gh").write_text(GH, encoding="utf-8")
        (self.tmp / "bin" / "gh").chmod(0o755)
        ssh = self.tmp / "bin" / "ssh-falso"  # o último argumento é `<programa> '<caminho>'`: serve o remoto local
        ssh.write_text(f'#!/bin/sh\nfor ultimo; do :; done\nexec ${{ultimo%% *}} "{self.remoto}"\n', encoding="utf-8")
        ssh.chmod(0o755)
        (self.tmp / ".gitconfig").symlink_to("gitconfig")  # HOME é o tmp: o hook lê a config do usuário por aqui
        self.git("config", "--global", "core.sshCommand", str(ssh))
        self.git("remote", "set-url", "origin", ORIGEM)

    def marcar(self, sha=None, **pr):
        """A branch `promocao/0.2.0` local e no remoto em `sha` (padrão: a develop) e o PR dela no `gh` falso."""
        sha = sha or self.git("rev-parse", "develop")
        self.git("branch", "-f", RAMO, sha)
        self.git("push", "-q", "-f", "origin", RAMO)
        self.git("fetch", "-q", "origin")
        dados = {"baseRefName": "homolog", "headRefOid": sha, "state": "OPEN", "isCrossRepository": False, **pr}
        (self.estado / "pr").write_text(json.dumps(dados))
        return sha

    def sem_parecer_da_release(self):
        self.escrever(".claude-plugin/plugin.json", json.dumps({"name": "forge", "version": "0.2.0"}))
        self.avancar(CHANGELOG_md=promo.CHANGELOG.format(np="", v="0.2.0"))
        return self.marcar()

    def reprovada(self):
        self.pronta()
        self.avancar(docs__reviews__ruim_md=promo.PARECER.format(p="ruim", v="reprovado"))
        return self.marcar()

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
    def test_marca_aprovada_sai_do_rascunho(self):
        self.pronta()
        self.marcar()
        for comando in (PRONTO, f"cd {self.proj} && {PRONTO}", f"{PRONTO} 2>&1"):
            with self.subTest(comando=comando):
                self.passa(comando)

    def test_sem_a_branch_local_e_com_git_dir_herdado(self):
        self.pronta()
        self.marcar()
        self.git("branch", "-D", RAMO)
        r = self.hook(PRONTO, GIT_DIR=str(self.tmp / "nao-existe"))
        self.assertEqual(r.returncode, 0, r.stderr)


class JuncaoRecusada(Promocao):
    """O `gh pr merge` da promoção aprovada segue como na develop: sem parecer com o nome da branch, recusa."""

    def test_merge_da_marca_aprovada_pede_o_parecer(self):
        self.pronta()
        sha = self.marcar()
        for comando in (MESCLAR, f"cd {self.proj} && {MESCLAR} --match-head-commit {sha} --delete-branch"):
            with self.subTest(comando=comando):
                self.recusa(comando, "R-REVIEW.*parecer")
        self.git("branch", "-D", RAMO)
        self.recusa(MESCLAR, "R-REVIEW")
        self.assertEqual(self.gh_chamadas(), [])  # nem a conferência da promoção roda


class Recusadas(Promocao):
    def test_commit_fora_da_develop(self):
        self.pronta()
        self.git("switch", "-q", "-c", "lado")
        self.git("commit", "-q", "--allow-empty", "-m", "fora da develop")
        self.marcar(self.git("rev-parse", "HEAD"))
        self.recusa(PRONTO, "não está na develop")

    def test_pai_enxertado_nao_poe_o_commit_na_develop(self):
        self.pronta()
        develop = self.git("rev-parse", "develop")
        self.git("switch", "-q", "-c", "lado")
        self.git("commit", "-q", "--allow-empty", "-m", "fora da develop")
        sha = self.marcar(self.git("rev-parse", "HEAD"))
        enxertos = self.proj / ".git" / "info" / "grafts"
        enxertos.parent.mkdir(exist_ok=True)
        enxertos.write_text(f"{develop} {self.git('rev-parse', 'develop~1')} {sha}\n")
        self.recusa(PRONTO, "não está na develop")

    def test_marca_sem_parecer(self):
        self.sem_parecer_da_release()
        self.recusa(PRONTO, "não promovível.*forge-check pr release-0.2.0.*faltando")

    def test_marca_com_parecer_reprovado(self):
        self.reprovada()
        self.recusa(PRONTO, "não promovível.*pareceres não aprovados.*reprovado")

    def test_a_recusa_diz_tudo_o_que_falta(self):
        self.sem_parecer_da_release()
        self.avancar(docs__reviews__ruim_md=promo.PARECER.format(p="ruim", v="reprovado"))
        self.marcar()
        self.retro.unlink()
        self.recusa(PRONTO, "(?s)docs/reviews/ruim.md.*retro dos erros da 0.2.0.*forge-check pr release-0.2.0.*3 problema")

    def test_ref_local_de_mesmo_nome_nao_vale_pela_do_remoto(self):
        sha = self.reprovada()
        for ref in ("refs/heads/origin/homolog", "refs/tags/origin/homolog", "refs/heads/origin/main"):
            self.git("update-ref", ref, sha)
            with self.subTest(ref=ref):
                self.recusa(PRONTO, "reprovado")
            self.git("update-ref", "-d", ref)

    def test_substituicao_de_objeto_nao_esconde_a_versao_na_homolog(self):
        self.pronta()
        antiga = self.git("rev-parse", "origin/homolog")
        self.git("push", "-q", "origin", "develop:homolog")
        self.git("fetch", "-q", "origin")
        self.avancar()  # a marca é outro commit: a troca do commit da homolog não muda a leitura dela
        self.marcar()
        self.git("replace", self.git("rev-parse", "origin/homolog"), antiga)
        self.recusa(PRONTO, "não é a marca")

    def test_substituicao_de_objeto_recusa_a_release(self):
        self.pronta()
        boa = self.git("rev-parse", "develop")
        self.escrever("codigo.py", "x = 1\n")  # código depois do parecer da release
        self.avancar()
        nova = self.marcar()
        self.recusa(PRONTO, "parecer desatualizado")
        self.git("replace", nova, boa)
        self.recusa(PRONTO, "substituição de objeto")

    def test_estado_local_nao_salva_o_parecer_desatualizado(self):
        for estado in promo.ESTADOS_LOCAIS:
            with self.subTest(estado=estado):
                _, motivo = self.enganar(estado)
                self.marcar()
                self.recusa(PRONTO, motivo)
                self.tearDown()
                self.setUp()

    def test_origin_que_nao_e_o_forge(self):
        self.pronta()
        self.marcar()
        for url in ("git@github.com:outro/Forge", str(self.remoto)):
            self.git("remote", "set-url", "origin", url)
            with self.subTest(url=url):
                self.recusa(PRONTO, "origin desta cópia não é o repositório do Forge")

    def test_base_que_nao_e_a_homolog(self):
        self.pronta()
        for base in ("develop", "main"):
            self.marcar(baseRefName=base)
            with self.subTest(base=base):
                self.recusa(PRONTO, "base homolog")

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

    def test_no_projeto_nada_muda(self):
        self.reprovada()
        self.escrever(".forge/versao", "0.1.0\n")
        self.passa(PRONTO)  # nos projetos o `ready` não pede parecer, e a conferência do Forge não roda
        self.recusa(MESCLAR, "parecer")
        self.assertEqual(self.gh_chamadas(), [])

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
        for comando in (f"{PRONTO} -R outro/repo", f"GH_HOST=outro.example {PRONTO}", f"git fetch && {PRONTO}",
                        f"{PRONTO} && {PRONTO}", f'cd "$X" && {PRONTO}'):
            with self.subTest(comando=comando):
                self.recusa(comando, "R-")

    def test_leitura_que_falha_recusa(self):
        self.pronta()
        self.marcar()
        (self.estado / "pr").write_text("não é JSON")
        self.recusa(PRONTO, "não li")
        (self.estado / "pr").unlink()
        self.recusa(PRONTO, "não li")
        self.marcar()
        (self.tmp / "bin" / "gh").write_text("#!/bin/sh\necho sem-sessao-do-gh\nexit 1\n")
        self.recusa(PRONTO, "não li o PR: sem-sessao-do-gh")
        self.git("config", "--global", "core.sshCommand", "false")
        self.recusa(PRONTO, "não li o remoto")


class OQueFalta(unittest.TestCase):
    def test_sai_sem_caractere_de_controle(self):
        saida = subprocess.CompletedProcess([], 1, stdout="", stderr="falta \x1b[31m o \u202e parecer")
        erro = io.StringIO()
        with mock.patch.object(parecer.subprocess, "run", return_value=saida), contextlib.redirect_stderr(erro), \
                self.assertRaises(SystemExit):
            parecer.rodar_na_promocao(AQUI, [parecer.SCRIPT_DA_PROMOCAO], "a conferência", timeout=1)
        self.assertIn("falta [31m o  parecer", erro.getvalue())


class Forma(unittest.TestCase):
    def test_so_a_forma_exata_e_linha_de_promocao(self):
        def forma(texto):
            return parecer.linha_de_promocao(parecer.palavras_do_texto(texto).simples)

        for texto in (PRONTO, f"cd /x && {PRONTO}"):
            with self.subTest(texto=texto):
                self.assertTrue(forma(texto))
        for texto in ("gh pr ready", "gh pr ready melhoria/x", f"git pr ready {RAMO}", f"gh issue ready {RAMO}",
                      f"gh pr view {RAMO}", MESCLAR, f"{promo.MERGE} {RAMO}", f'cd "$X" && {PRONTO}',
                      f"cd `pwd` && {PRONTO}", f"{PRONTO} --undo", "cd /x", f"cd /a /b && {PRONTO}", f"echo x && {PRONTO}"):
            with self.subTest(texto=texto):
                self.assertFalse(forma(texto))


class Prazo(unittest.TestCase):
    """O prazo longo vale só para o `ready` da promoção, também com a máquina carregada, e vencido recusa."""

    def decidir(self, comando, demora=0.0, carga=0.0):
        relogio = RelogioFalso(_comum.PrazoVencido)
        entrada = {"tool_name": "Bash", "tool_input": {"command": comando}, "hook_event_name": "PreToolUse",
                   "cwd": str(AQUI.parent)}
        ambiente = {k: v for k, v in os.environ.items() if k != "FORGE_GUARDA_ABERTA"}
        with mock.patch.dict(os.environ, {**ambiente, "CLAUDE_PROJECT_DIR": str(AQUI.parent)}, clear=True), \
                mock.patch("sys.stdin", io.StringIO(json.dumps(entrada))), \
                mock.patch.object(_comum, "carga_por_nucleo", lambda: carga), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as saida:
            _comum.executar("parecer", lambda _h: relogio.dormir(demora), parecer.CriticoOuAlias, clone_do_forge=True,
                            regra_do_prazo="R-REVIEW", prazo_longo=parecer.MERGE_DE_PR, relogio=relogio,
                            armar=relogio.armar, idade=0.0)
        return saida.exception.code, relogio.armados

    def test_so_o_ready_da_promocao_ganha_40_s(self):
        for comando in (PRONTO, f"cd /x && {PRONTO} 2>&1"):
            with self.subTest(comando=comando):
                self.assertEqual(self.decidir(comando, 39.0), (0, [3.0, 40.0, 0]))
        for comando in (MESCLAR, f"{promo.MERGE} melhoria/x --merge", "gh pr ready melhoria/x", f"{PRONTO} && echo x",
                        f"{promo.MERGE} melhoria/x && {PRONTO}"):
            with self.subTest(comando=comando):
                self.assertEqual(self.decidir(comando)[1], [3.0, _comum.PRAZO_DO_MERGE_S, 0])
        self.assertEqual(self.decidir(f"gh pr view {RAMO}")[1], [3.0, 0])

    def test_40_s_tambem_com_a_maquina_carregada(self):
        for carga in (0.0, 2.5, 4.0):
            with self.subTest(carga=carga):
                codigo, armados = self.decidir(PRONTO, 39.0, carga)
                self.assertEqual((codigo, armados[-2:]), (0, [40.0, 0]))

    def test_comando_que_nao_e_texto_nao_muda_o_prazo(self):
        hook = _comum.Hook("parecer")
        hook.entrada, hook.prazo_s = {"tool_input": {"command": None}}, 3.0
        _comum.estender_prazo(hook, re.compile("x"), 0.0, lambda: 0.0, lambda *_a: self.fail("armou"))
        self.assertEqual(hook.prazo_s, 3.0)

    def test_vencido_recusa(self):
        self.assertEqual(self.decidir(PRONTO, 40.0)[0], 2)
        self.assertEqual(self.decidir(PRONTO, 40.0, 4.0)[0], 2)

    def test_timeout_do_hooks_json_acima_do_prazo(self):
        d = json.loads((AQUI.parent / "hooks" / "hooks.json").read_text(encoding="utf-8"))
        limites = [h["timeout"] for g in d["hooks"]["PreToolUse"] for h in g["hooks"]
                   if any(a.endswith("/hooks/parecer.py") for a in h.get("args", []))]
        self.assertEqual(len(limites), 1)
        self.assertGreaterEqual(limites[0], 40 + 5)


if __name__ == "__main__":
    unittest.main()
