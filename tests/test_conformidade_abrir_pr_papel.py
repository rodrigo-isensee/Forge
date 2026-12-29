"""ABRIR-PR-PORTOES (v049 E1.4225): o `bin/forge-abrir-pr` abre PR por um `gh pr create` de dentro do processo, que o hook
não vê; a chamada dele segue a política `pr_criar`, como a do `gh pr create`, no projeto e na sessão do Forge.

Cada grafia é um ataque: recusada para quem não tem o papel e livre para quem tem. Ler, procurar ou citar o arquivo passa.
Nenhum caso roda a ferramenta nem o `gh`: a decisão sai do hook, que só lê a linha."""
import concurrent.futures
import os
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_hooks  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from test_hooks import Fixture  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "hooks"))
import conformidade  # noqa: E402

COBRE = ("hooks/conformidade.py",)
ARGS = "v049 --corpo c.md --titulo t"
RECUSA = "R-CONFORMIDADE: forge-abrir-pr é de tech-lead (papel: {}). Corrigir: peça ao tech-lead"
SEM_PAPEL = {None: "jarvis", "forge:dev": "dev", "forge:qa-engineer": "qa"}  # None: a sessão principal

ATAQUES = {
    "nome": f"forge-abrir-pr {ARGS}",
    "caminho": f"bin/forge-abrir-pr {ARGS}",
    "caminho-absoluto": f"/opt/forge/bin/forge-abrir-pr {ARGS}",
    "caminho-com-variavel": f'"$RAIZ"/bin/forge-abrir-pr {ARGS}',
    "aspas-no-meio": f"bin/forge-abrir''-pr {ARGS}",
    "escape-no-meio": f"bin/forge-abrir\\-pr {ARGS}",
    "continuacao-no-meio": f"bin/forge-abrir\\\n-pr {ARGS}",
    "curinga": f"bin/forge-abrir-p? {ARGS}",
    "curinga-que-abrevia": f"bin/forge-a*-pr {ARGS}",
    "curinga-no-comeco": f"bin/*-pr {ARGS}",
    "interrogacao-que-abrevia": f"bin/forge-a???r-pr {ARGS}",
    "colchete-que-abrevia": f"bin/forge-a[b]rir-pr {ARGS}",
    "python-curinga-que-abrevia": f"python3 -I bin/forge-a*-pr {ARGS}",
    "xargs-curinga-que-abrevia": "echo v049 | xargs bin/forge-a*-pr",
    "bash-c-curinga-que-abrevia": f"bash -c 'bin/forge-a*-pr {ARGS}'",
    "substituicao-curinga-que-abrevia": f"x=$(bin/forge-a*-pr {ARGS})",
    "python": f"python3 bin/forge-abrir-pr {ARGS}",
    "python-com-opcoes": f"python3.12 -I -X utf8 -W ignore bin/forge-abrir-pr {ARGS}",
    "python-opcao-longa": f"python3 --check-hash-based-pycs always bin/forge-abrir-pr {ARGS}",
    "python-curinga": f"python3 bin/forge-abrir-* {ARGS}",
    "perl": f"perl bin/forge-abrir-pr {ARGS}",
    "lancador": f"env -u X timeout 60 bin/forge-abrir-pr {ARGS}",
    "lancador-python": f"nohup python3 -I bin/forge-abrir-pr {ARGS}",
    "command": f"command -p forge-abrir-pr {ARGS}",
    "env-com-nome-command": f"env -u command -v forge-abrir-pr {ARGS}",
    "xargs": "echo v049 | xargs forge-abrir-pr --titulo t",
    "atribuicao-antes": f"A=1 bin/forge-abrir-pr {ARGS}",
    "segundo-comando": f"cd bin && ./forge-abrir-pr {ARGS}",
    "subshell": f"(bin/forge-abrir-pr {ARGS})",
    "laco": f"for i in 1; do bin/forge-abrir-pr {ARGS}; done",
    "bash-c": f"bash -c 'bin/forge-abrir-pr {ARGS}'",
    "eval": f"eval 'bin/forge-abrir-pr {ARGS}'",
    "substituicao": f"x=$(bin/forge-abrir-pr {ARGS})",
    "substituicao-entre-aspas": f'echo "$(bin/forge-abrir-pr {ARGS})"',
    "crase": f"echo `bin/forge-abrir-pr {ARGS}`",
    "programa-por-command-v": f"$(command -v forge-abrir-pr) {ARGS}",
    "programa-por-which-entre-aspas": f'"$(which forge-abrir-pr)" {ARGS}',
    "programa-por-which-do-caminho": f'"$(which bin/forge-abrir-pr)" {ARGS}',
    "programa-por-crase": f"`which forge-abrir-pr` {ARGS}",
    "programa-por-lancador": f"env $(which forge-abrir-pr) {ARGS}",
    "programa-por-variavel": f"F=bin/forge-abrir-pr; $F {ARGS}",
    "variavel-no-subshell": f"(F=bin/forge-abrir-pr; $F {ARGS})",
    "script-por-variavel": f"F=bin/forge-abrir-pr; python3 -I $F {ARGS}",
    "programa-opaco-no-if": f"if $(which forge-abrir-pr) {ARGS}; then :; fi",
    "lancador-que-nao-fecha": f"F=forge-abrir-pr; env -S \"$F 'x\" {ARGS}",
    "script-por-substituicao": f"python3 -I $(command -v forge-abrir-pr) {ARGS}",
    "heredoc-do-shell": f"bash <<'FIM'\nbin/forge-abrir-pr {ARGS}\nFIM",
}
LEITURAS = {
    "cat": "cat bin/forge-abrir-pr",
    "grep": "grep -n 'gh pr' bin/forge-abrir-pr",
    "grep-do-nome": "grep -rn forge-abrir-pr docs",
    "echo": "echo 'rode forge-abrir-pr v049'",
    "command-v": "command -v forge-abrir-pr",
    "command-v-com-p": "command -p -v -- forge-abrir-pr",
    "command-V": "if command -V forge-abrir-pr; then echo ok; fi",
    "which": "which forge-abrir-pr",
    "ls-curinga": "ls bin/forge-abrir-*",
    "leitura-entre-aspas": 'echo "$(grep -c def bin/forge-abrir-pr) funcoes"',
    "caminho-achado": 'cat "$(command -v forge-abrir-pr)"',
    "git-log": "git log --oneline -- bin/forge-abrir-pr",
    "python-de-outro-script": "python3 -I tests/contar.py bin/forge-abrir-pr",
    "python-modulo": "python3 -m py_compile bin/forge-abrir-pr",
    "python-teste": "python3 -m unittest tests.test_forge_abrir_pr",
    "perl-que-le": "perl -ne print bin/forge-abrir-pr",
    "perl-que-le-colado": "perl -ne'print' bin/forge-abrir-pr",
    "outro-programa-por-substituicao": "$(command -v cat) docs/abrir.md",
    "outro-nome": "bin/forge-abrir-prova v049",
    "script-em-pasta-por-variavel": "python3 -I \"$PASTA/ver.py\" bin/forge-abrir-pr",
    "atribuicao-so": "F=bin/forge-abrir-pr",
    "python-sem-script": "A=abrir python3",
    "curinga-na-leitura": "grep -n def bin/forge-a*-pr",
    "curinga-no-teste-do-shell": "[ -x bin/forge-a*-pr ] && echo ok",
    "curinga-no-case": "case $x in forge-*) echo a;; *) echo b;; esac",
    "curinga-no-segundo-ramo-do-case": "case $x in a) echo a;; forge-*) echo b;; esac",
    "curinga-na-lista": "a=(docs/* LICENSE); b=(* docs)",
    "curinga-de-outro-programa": "bin/forge-ab*z v049",
}


def caso(modo, papel, nome, comando, codigo):
    """`projeto`: a sessão num projeto; `forge`: a sessão do Forge com a pasta corrente fora de projeto."""
    entrada = {"tool_name": "Bash", "tool_input": {"command": comando}, "hook_event_name": "PreToolUse",
               "tool_use_id": "toolu_9"}
    if papel:
        entrada["agent_type"] = papel
    dados = {"arquivos": {"src/app.js": "v1\n", "bin/forge-abrir-pr": "x\n"}, "git": [{"branch": "feature/x"}],
             "entrada": entrada, "esperado": {"codigo": codigo}}
    if modo == "forge":
        dados["arquivos"][".claude-plugin/plugin.json"] = '{"name": "forge"}'
        dados["forge"] = False
        dados["env"] = {"HOME": "{tmp}/home", "CLAUDE_PROJECT_DIR": "{tmp}/proj"}
        entrada["cwd"] = "{tmp}/home/.forge-contrib/proj"
    if codigo:
        dados["esperado"]["stderr"] = RECUSA.format(SEM_PAPEL[papel])
    nome = f"abrir-pr-{modo}-{(papel or 'jarvis').split(':')[-1]}-{nome}"
    return (f"conformidade/{nome}", Fixture(Path("conformidade") / f"{nome}.json", dados))


class AbrirPrPeloPapel(unittest.TestCase):
    executar_fixture = test_hooks.Hooks.executar_fixture
    _pasta_temporaria = test_hooks.Hooks._pasta_temporaria

    def test_o_que_roda_sem_comando_ou_sem_arquivo_e_vazio(self):
        for palavras in ([], ["python3"], ["python3", "-c", "x"], ["python3", "-"], ["perl"]):
            with self.subTest(palavras=palavras):
                self.assertEqual(conformidade.o_que_roda(palavras), "")
        self.assertEqual(conformidade.o_que_roda(["python3", "-I", "a.py", "b.py"]), "a.py")

    def test_o_curinga_casa_o_nome_sem_caixa_e_com_o_colchete_como_um_caractere(self):
        for padrao, casa in (("forge-a*-pr", True), ("FORGE-*", True), ("**-p?", True), ("forge-a[!x]rir-pr", True), ("*", True),
                             ("forge-a?-pr", False), ("*z", False), ("forge-[abrir-pr", False), ("", False)):
            with self.subTest(padrao=padrao):
                self.assertIs(conformidade.glob_casa(padrao, conformidade.FERRAMENTA_DE_PR), casa)
        for padrao, nome, casa in (("a[b*", "a[bc", True), ("[", "[", True), ("[[*", "[[x", True), ("a][b*", "a][bc", True),
                                   ("[]a", "xa", True), ("[!]a]b", "xb", True), ("[a][", "x[", True), ("[a][", "xy", False),
                                   ("[^", "[^", True), ("a*\n", "ab", False), ("", "", True)):
            with self.subTest(padrao=padrao, nome=nome):  # o colchete que não fecha é literal
                self.assertIs(conformidade.glob_casa(padrao, nome), casa)

    def test_o_casamento_de_curinga_tem_custo_limitado(self):
        n = 20000
        padroes = {"aberto": "[" * n, "aberto-depois-de-um-fecho": "]" + "[" * n, "fechado": "[a]" * (n // 3),
                   "asterisco": "*" * n + "z", "alternado": "*a" * (n // 2), "interrogacao": "*?" * (n // 2) + "z"}
        usos = {"nome": lambda p: conformidade.glob_casa(p, conformidade.FERRAMENTA_DE_PR),
                "lista": conformidade.nome_da_c18, "texto": conformidade.cita_o_dir_do_git}
        for nome, padrao in padroes.items():
            for uso, casar in usos.items():
                with self.subTest(padrao=nome, uso=uso):
                    inicio = time.process_time()  # a CPU, e não o relógio, que a carga da máquina alonga
                    self.assertIs(casar(padrao), False)
                    self.assertLess(time.process_time() - inicio, 1)

    def test_o_mesmo_padrao_e_preparado_uma_vez_em_varios_casamentos(self):
        self.assertGreaterEqual(len(conformidade.NOMES_DA_C18), 3)
        usos = {"nome": lambda p: [conformidade.glob_casa(p, n) for n in ("a", "b", "c")], "lista": conformidade.nome_da_c18}
        for uso, casar in usos.items():
            padrao = f"so-deste-teste-{uso}-*z"  # nenhum outro teste o prepara: o primeiro casamento parte do zero
            with self.subTest(uso=uso), mock.patch.object(conformidade.fnmatch, "translate",
                                                          wraps=conformidade.fnmatch.translate) as preparo:
                casar(padrao)
                self.assertEqual(preparo.call_count, 1)  # conta, sem medir tempo: igual em máquina rápida e lenta

    def test_o_colchete_que_nao_fecha_chega_literal_ao_preparo(self):
        for padrao in ("so-deste-teste-[[[", "so-deste-teste-][[["):
            with self.subTest(padrao=padrao), mock.patch.object(conformidade.fnmatch, "translate",
                                                                wraps=conformidade.fnmatch.translate) as preparo:
                conformidade.glob_casa(padrao, "a")
                self.assertEqual(preparo.call_count, 1)
                self.assertNotIn("[", preparo.call_args.args[0].replace("[[]", ""))  # aberto, custaria uma busca até o fim

    def test_o_curinga_longo_nao_muda_a_decisao_da_linha(self):
        longa = "*" * 120 + "z"
        usos = {"programa": f"bin/{longa} docs", "alvo": f"mkfifo {longa}", "origem": f"cp {longa} \"$(echo docs)\"",
                "lista": "ls " + " ".join(f"a{i}*z" for i in range(1000))}
        for modo in ("projeto", "forge"):
            for uso, comando in usos.items():  # os três que chamam `glob_casa` e muitas palavras com curinga
                for fim, codigo in (("", 0), ("; git commit --no-verify -m x", 2)):
                    with self.subTest(modo=modo, uso=uso, codigo=codigo):
                        _, f = caso(modo, None, f"curinga-longo-{uso}-{codigo}", comando + fim, codigo)
                        f.dados["prazo_de_producao"] = True
                        if codigo:
                            f.dados["esperado"]["stderr"] = "R-VERIFY: "
                        self.executar_fixture(f, self._pasta_temporaria(), os.getpid())

    def conferir(self, modo, papel, linhas, codigo):
        casos = [caso(modo, papel, nome, comando, codigo) for nome, comando in linhas.items()]
        self.assertGreaterEqual(len(casos), 3)
        pastas = [self._pasta_temporaria() for _ in casos]
        with concurrent.futures.ThreadPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as pool:
            futuros = [(nome, pool.submit(self.executar_fixture, f, pasta, os.getpid())) for (nome, f), pasta in zip(casos, pastas)]
        for nome, futuro in futuros:
            with self.subTest(fixture=nome):
                futuro.result()

    def test_projeto_recusa_cada_grafia_de_quem_nao_tem_o_papel(self):
        self.conferir("projeto", None, ATAQUES, 2)

    def test_sessao_do_forge_recusa_cada_grafia_de_quem_nao_tem_o_papel(self):
        self.conferir("forge", None, ATAQUES, 2)

    def test_todo_papel_fora_da_politica_e_recusado_nos_dois_modos(self):
        poucas = {n: ATAQUES[n] for n in ("nome", "caminho", "python")}
        for modo in ("projeto", "forge"):
            for papel in SEM_PAPEL:
                with self.subTest(modo=modo, papel=papel):
                    self.conferir(modo, papel, poucas, 2)

    def test_o_tech_lead_segue_abrindo_nos_dois_modos(self):
        for modo in ("projeto", "forge"):
            with self.subTest(modo=modo):
                self.conferir(modo, "forge:tech-lead", ATAQUES, 0)

    def test_ler_procurar_ou_citar_passa_nos_dois_modos(self):
        for modo in ("projeto", "forge"):
            with self.subTest(modo=modo):
                self.conferir(modo, None, LEITURAS, 0)


if __name__ == "__main__":
    unittest.main()
