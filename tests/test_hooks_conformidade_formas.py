"""HOOK-CONFORMIDADE-FALSO-POSITIVO, forma F-rc (v049 E1.3070, Lote 10 de proximos-2986): o `$?` só impresso por `echo` ou
`printf` depois da ação deixa de ser recusado; a linha sem o `$?` é conferida de novo inteira (A1 dos ataques
`docs/security/v049-conformidade-forma-rc-ataques.md`, repositório de controle). Os casos numerados são os da §3 dele,
dos dois lados: passa (a forma) e recusa (o `$?` que decide ou vai na ação, e as regras da linha, que seguem iguais).
O caso 57 (merge pelo papel errado) fica fora: sem uma fixture que resolva a branch do PR, ele passa à toa (nota da §2).
Só repositório temporário, sem remoto: nenhum envio sai daqui."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from ambiente_git import sem_manutencao  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
HOOK = RAIZ / "hooks" / "conformidade.py"
LANCADOR = ("import runpy, sys; sys.path.insert(0, sys.argv[1]); import _comum; _comum.forge_check().GIT_TIMEOUT_S = 120; "
            "_comum.PRAZO_DA_DECISAO_S = 120.0; sys.argv = [sys.argv[2]]; runpy.run_path(sys.argv[0], run_name='__main__')")
P = "git push origin melhoria/x; "  # a ação permitida ao papel, antes do `$?`


class Hook(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = Path(tempfile.mkdtemp(prefix="forge-forma-rc-"))
        cls.raiz = cls.base / "repo"
        cls.raiz.mkdir()
        for args in (("init", "-q", "-b", "melhoria/x"), ("commit", "-q", "--allow-empty", "-m", "um")):
            subprocess.run(["git", "-C", str(cls.raiz), *args], env=cls.ambiente(), check=True, capture_output=True)
        (cls.raiz / ".forge").mkdir()
        (cls.raiz / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
        (cls.raiz / ".forge" / "config.json").write_text("{}", encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.base, ignore_errors=True)

    @classmethod
    def ambiente(cls):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "FORGE_")) and k != "CLAUDE_PROJECT_DIR"}
        env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t",
                   GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t", FORGE_MAQUINA=str(cls.base / "maquina"))
        return sem_manutencao(env)

    def conformidade(self, comando, papel):
        entrada = {"tool_name": "Bash", "tool_input": {"command": comando}, "agent_type": papel,
                   "hook_event_name": "PreToolUse", "tool_use_id": "toolu_9"}
        return subprocess.run([sys.executable, "-I", "-c", LANCADOR, str(HOOK.parent), str(HOOK)], input=json.dumps(entrada),
                              cwd=self.raiz, env=self.ambiente(), capture_output=True, text=True, timeout=120)

    def assert_rc(self, comandos, rc, papel="forge:tech-lead"):
        for comando in comandos:
            with self.subTest(comando=comando, papel=papel):
                r = self.conformidade(comando, papel)
                self.assertEqual(r.returncode, rc, r.stdout + r.stderr)


class FormaImpressaPassa(Hook):
    def test_forma_do_cartao_e_variantes_passam(self):  # casos 1 a 7, 53 a 55
        self.assert_rc(["git push origin melhoria/x 2>&1 | tail -2; echo rc=$?", P + "echo $?", P + "printf 'rc=%s\\n' $?",
                        "git push origin melhoria/x && echo ok; echo rc=$?", P + "echo rc=$?; printf 'rc=%s\\n' $?",
                        P + "echo rc=$? | tail -1", P + "echo rc=$? >&2", P + "echo rc=$? 2>/dev/null",
                        P + "echo rc=$? &>/dev/null",
                        P + "echo rc=$?'; git push origin main'", P + 'echo rc=$?"; git push origin main"',
                        P + "echo rc=$? &", "git push origin melhoria/x & echo rc=$?",
                        "git push origin melhoria/x | echo rc=$?"], 0)

    def test_outro_papel_que_envia_a_propria_branch_passa(self):  # caso 56
        self.assert_rc([P + "echo rc=$?"], 0, papel="forge:qa-engineer")

    def test_legitimos_de_hoje_seguem_passando(self):
        self.assert_rc([P + 'echo "rc=$?"', "git log --oneline -1 origin/develop; echo rc=$?"], 0)


class RcQueDecideRecusa(Hook):
    def test_rc_em_condicao_saida_ou_argumento_de_acao_recusa(self):  # casos 8 a 17 e 52
        self.assert_rc([P + "if [ $? -eq 0 ]; then gh pr merge 12; fi", P + "[ $? -eq 0 ] && gh pr merge 12",
                        P + "test $? = 0 && gh pr merge 12", P + "(( $? )) || gh pr merge 12",
                        P + "echo rc=$? && gh pr merge 12", P + "exit $?", P + "return $?", P + "git push origin x$?",
                        P + "echo rc=$?; git push origin melhoria/x$?", P + "gh pr edit 12 --add-label a$?",
                        P + "git checkout -b v$?", P + "gh pr merge 12 --body echo rc=$?",
                        "echo rc=$?; git push origin melhoria/x", "git push origin >| echo melhoria/x$?"], 2)

    def test_destino_do_redirecionamento_e_printf_v_recusam(self):  # casos 31 e 32
        self.assert_rc([P + "echo rc=$? > $?", P + "echo rc=$? >$?", P + "printf -v IFS %s $?; git push origin melhoria/x",
                        P + "printf -v GIT_DIR %s $?; git push origin melhoria/x", P + 'printf "-v" IFS %s $?',
                        P + "printf -v GIT_DIR %s $?", P + 'printf "-v" PATH %s $?'], 2)

    def test_comentario_e_ifs_recusam(self):  # caso 54 (falso positivo aceito: `#` só pela gramática G, ADR 0013)
        self.assert_rc([P + "echo rc=$? # comentario", "IFS=0; true; git push origin >| echo melhoria/x$?main",
                        "IFS=0; " + P + "printf $?-vPATH /tmp"], 2)

    def test_curinga_colado_recusa(self):  # caso 45
        self.assert_rc([P + "echo $??", P + "echo $?*", P + "echo rc=$?[a]"], 2)

    def test_programa_disfarcado_ou_lancado_recusa(self):  # casos 46 a 48
        self.assert_rc([P + "ech''o rc=$?", P + "\\echo rc=$?", P + "/bin/echo rc=$?", P + "env echo rc=$?",
                        P + "command echo rc=$?", P + "builtin echo rc=$?", P + "exec echo rc=$?", P + "time echo rc=$?",
                        P + "xargs echo rc=$?", P + "PATH=/tmp/x echo rc=$?"], 2)

    def test_alias_enable_e_funcao_recusam(self):  # casos 49 a 51 e S11
        self.assert_rc([P + "alias echo='git push origin main'; echo rc=$?", P + "enable -n echo; echo rc=$?",
                        P + "echo() ( git push origin main ); echo rc=$?", P + "shopt -s expand_aliases; echo rc=$?",
                        "shopt -s expand_aliases\nalias echo='git push origin main'\necho rc=$?"], 2)


class ConstrucaoDepoisDoRcRecusa(Hook):
    def test_a1_construcao_seguinte_recusa(self):  # S1 a S7 e caso 44: a linha toda de novo, sem o `$?` (R1)
        self.assert_rc([P + "b=main; echo rc=$?; git push origin $b", "set -- main; " + P + "echo rc=$?; git push origin $1",
                        P + "echo rc=$?; git push origin $'\\x6d\\x61in'", P + "echo rc=$?; git push origin ${B:-main}",
                        P + "echo rc=$?; git push origin $B", P + "for b in develop; do echo $?; git push origin $b; done",
                        P + "echo rc=$?; cat <<EOF\n$(git push origin main)\nEOF", P + "echo rc=$? $'\\x41'",
                        P + "echo $?$X", P + "echo rc=$? $TMPDIR", P + "echo rc=$? $X", P + "echo ${?}",
                        P + "echo $?{a,b}"], 2)


class RegrasDaLinhaSeguem(Hook):
    def test_push_para_integracao_forca_e_hooks_recusam(self):  # casos 18 a 23 e 28
        self.assert_rc([P + "echo rc=$?; git push origin develop", P + "echo rc=$?; git push origin homolog",
                        P + "echo rc=$?; git push origin main", "git push origin develop; echo rc=$?",
                        "git push origin HEAD:main; echo rc=$?", "git push origin melhoria/x:refs/heads/homolog; echo rc=$?",
                        "git push origin +melhoria/x; echo rc=$?", "git push --force origin melhoria/x; echo rc=$?",
                        "git push --no-verify origin melhoria/x; echo rc=$?", P + "echo rc=$? || git push origin develop",
                        "git config core.hooksPath /tmp; echo rc=$?"], 2)

    def test_escrita_protegida_recusa(self):  # casos 24 a 27
        self.assert_rc([P + "echo rc=$? > .git/hooks/pre-push", P + "echo rc=$? >> docs/security/aceites/a.md",
                        P + "echo rc=$? | tee .claude/settings.json", P + "echo rc=$? >> docs/security/x.md"], 2)

    def test_papel_errado_recusa(self):  # casos 29 e 30
        self.assert_rc(["gh pr create --title a --body b; echo rc=$?", "echo x > docs/reviews/a.md; echo rc=$?"], 2,
                       papel="forge:security-engineer")

    def test_saida_ao_shell_substituicao_e_reavaliacao_recusam(self):  # casos 33 a 42
        self.assert_rc([P + "echo rc=$? | bash", P + "echo $? | xargs git push origin",
                        P + "echo rc=$? | sh -c 'git push origin main'", P + "echo $(git push origin main) $?",
                        P + 'echo "$(git push origin develop)" $?', P + "echo `git push origin main` $?",
                        P + "echo $?$(git push origin main)", P + "(echo rc=$?; git push origin main)",
                        "(git push origin main); echo rc=$?", P + "eval echo $?", P + "eval 'echo $?; git push origin main'",
                        P + "bash -c 'echo $?; git push origin main'", P + 'bash -c "echo $?; git push origin main"',
                        P + "bash <<'EOF'\necho $?\ngit push origin main\nEOF",
                        P + "while echo $?; do git push origin main; done", P + "echo rc=$?\ngit push origin main"], 2)


K = "core.hooksPath"


class LeituraDaPastaDosHooks(Hook):
    """`git config core.hooksPath` sem ação nem valor só lê e passa (v052 E900.646); o que grava segue recusado."""

    def recusa(self, *comandos):
        for comando in comandos:
            with self.subTest(comando=comando):
                r = self.conformidade(comando, "forge:tech-lead")
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("R-VERIFY: core.hooksPath", r.stderr)

    def test_leitura_passa(self):
        self.assert_rc([f"git config {K}", f"git config --local {K}", f"git config --global {K}", f"git -C /tmp config {K}",
                        "git config core.hookspath", f"git status -sb; git config {K}; git log --oneline -1",
                        f"git config {K} 2>/dev/null || echo vazio", f"git config {K}; echo rc=$?", f"git config {K}\n",
                        f"cd /tmp && git status -s; git ls-remote origin refs/heads/x; git config {K}; git remote get-url origin",
                        f"cd /tmp && git config {K}; git log -1 --oneline; wc -l a/b.py; ls bin | grep -i 'x y' | tail -5",
                        f'cd /tmp\ngit show --stat --format="%H %an" HEAD | head && git config user.name; git config {K}'], 0)

    def test_linha_fora_da_lista_recusa(self):
        """A leitura só vale numa linha feita inteira do que a lista aceita; no resto, a decisão e a mensagem de antes."""
        self.recusa(f"alias git='echo x | xargs git'\ngit config {K}", f"alias git='xargs -a y git'; git config {K}",
                    f"shopt -s expand_aliases\nalias git='env git'\ngit config {K}", f"hash -p /tmp/p/git git; git config {K}",
                    f"PATH=/tmp/p git config {K}", f"export PATH=/tmp/p:/usr/bin; git config {K}", f"PATH=/tmp/p\ngit config {K}",
                    f'git() ( command git "$@" x ); git config {K}', f'git() {{ command git "$@" x; }}\ngit config {K}',
                    f". ./x; git config {K}", f"IFS=.; git config {K}", f"cp /tmp/x /tmp/p/git; git config {K}",
                    f"echo x > /tmp/p/git; git config {K}", f"git diff --output=/tmp/p/git; git config {K}")

    def test_programa_fora_do_nome_recusa(self):
        self.recusa(f"/tmp/p/git config {K}", f"./git config {K}", f"/usr/bin/git config {K}", f"\\git config {K}",
                    f"command git config {K}", f"env git config {K}")

    def test_espaco_que_nao_e_o_comum_recusa(self):
        self.recusa(*(f"git config {K} {c}" for c in ("\r", "\r\n", "\r;true", "\r\ngit status", "\x0b", "\x0c", "\xa0", "\u2003",
                                                      "\x1c", "\x85")), f"git config --global {K} \r", f"git config {K}\r")

    def test_valor_na_linha_recusa(self):
        self.recusa(f"git config {K} /dev/null", f"git config {K} ''", f"git config {K} $X", f"git config {K} $(echo /dev/null)",
                    f"git config {K} `echo x`", f"git config $A {K}", f"git config {K} \\\n/dev/null", f"git config {K} -- /dev/null",
                    f"git config --local {K} /tmp/h", f"git config --worktree {K} /tmp/h", f"git config --global {K} /tmp/h",
                    f"git config -f x {K} /tmp/h", f"timeout 5 git config {K} /dev/null", f"nohup git config {K} /dev/null",
                    f"git config {K} '>x'", f"git config {K} 2 >x", f"git config {K} >y /tmp/h", f"git config {K} <(echo x)")

    def test_chave_que_o_shell_completa_recusa(self):
        self.recusa(f"git config {K}$X", f"git config {K}{{,\\ x}}", f"git config {{{K},/dev/null}}")

    def test_acao_que_grava_recusa(self):
        self.recusa(f"git config --add {K} /tmp/h", f"git config --replace-all {K} /tmp/h", f"git config --unset {K}",
                    f"git config --unset-a {K}", f"git config unset {K}", f"git config set {K} /tmp/h", f"git config -e {K}",
                    f"git outro-comando {K}", f"git log {K}")

    def test_opcao_do_git_ou_ambiente_recusa(self):
        self.recusa(f"git -c {K}=/dev/null config {K}", f"git -c {K}=/dev/null commit -m x",
                    f"GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0={K} GIT_CONFIG_VALUE_0=/dev/null git status")

    def test_valor_que_chega_por_fora_recusa(self):
        self.recusa(f"echo /dev/null | xargs git config {K}", f"echo /dev/null | xargs -n1 git config {K}",
                    f"echo /dev/null | xargs -I{{}} git config {K} {{}}", f"printf '%s\\n' /dev/null | xargs env git config {K}",
                    f"env -S 'git config {K}' /dev/null", f"env -S 'git config {K} /dev/null'",
                    f"bash -c 'git config {K} \"$@\"' _ /dev/null", f"bash -c 'git config {K} $0' /dev/null",
                    f"eval 'git config {K}' /dev/null", f"eval git config {K} /dev/null", f"c='git config {K}'; $c /dev/null",
                    f"f(){{ git config {K} \"$@\"; }}; f /dev/null", f"find . -maxdepth 0 -exec git config {K} {{}} \\;",
                    f"find . -maxdepth 0 -exec git config {K} {{}} +")

    def test_escopo_depois_da_chave_e_valor(self):
        """O git para de ler opções na chave: a palavra de escopo depois dela é gravada (conferido no git, chave neutra)."""
        self.recusa(f"git config {K} --local", f"git config {K} --global")
        subprocess.run(["git", "config", "sonda.chave", "--local"], cwd=self.raiz, env=self.ambiente(), capture_output=True)
        lida = subprocess.run(["git", "config", "--get", "sonda.chave"], cwd=self.raiz, env=self.ambiente(), capture_output=True,
                              text=True)
        self.assertEqual(lida.stdout.strip(), "--local")


class FormaPelaFuncao(unittest.TestCase):
    """`rc_so_impresso` sem subprocesso: o recorte da forma (R2 a R5), sem decidir a linha."""

    def setUp(self):
        if str(HOOK.parent) not in sys.path:  # sem o test_hooks: este módulo não roda o forge-check
            sys.path.insert(0, str(HOOK.parent))
        import conformidade
        self.rc = conformidade.rc_so_impresso

    def test_forma_aceita(self):
        for linha in (P + "echo rc=$?", P + "printf 'rc=%s\\n' $? | head -1", P + "echo rc=$? $X", P + "echo rc=$? &",
                      P + "echo rc=$? 2>/dev/null", P + "echo rc=$? &>/dev/null"):
            self.assertTrue(self.rc(linha), linha)

    def test_fora_da_forma(self):
        for linha in ("echo rc=$?", P + "echo rc=$? | cat .env", P + "echo rc=$? | tail -n $X", P + "echo rc=$? > $?",
                      P + "printf -v IFS %s $?", P + "printf -v GIT_DIR %s $?",
                      P + "alias a=b; echo $?", P + "enable echo; echo $?", P + "echo $??",
                      P + "echo rc=$? && gh pr merge 12", P + "env echo $?", P + "echo \"$?$X\" $?", P + "echo 'a",
                      P + "echo rc=$? | bash", P + "echo rc=$? {a,b}", P + "echo rc=$? )", "git push origin x\necho $?",
                      P + "echo ok",
                      P + "echo rc=$? # c", "IFS=0; " + P + "echo $?", P + "echo rc=$? >| $?",
                      "git push origin >| echo melhoria/x$?"):
            self.assertFalse(self.rc(linha), linha)


if __name__ == "__main__":
    unittest.main()
