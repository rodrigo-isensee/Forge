"""GH-DICA-EVENT-LISTEN (v049 E1.1124, a parte do bin/forge-fechar): o `gh pr create` imprime no stderr, a cada chamada, uma dica de várias
linhas sobre o `gh event listen` (skills/qa-testing/comandos.md). O `forge-fechar` abre os PRs pela função `criar_pr`: com rc 0, o stderr do
`gh` não vai à tela nem ao log; com rc diferente de 0, sai inteiro antes do `die`. A URL e o número do PR seguem lidos do stdout.

Reaproveita o ambiente de `test_fechar.Fechar` (repositório temporário, `gh` e `forge-check` falsos) sem herdar os testes dele; um `gh` na
frente do falso da base imprime a dica (ou o erro) no stderr do `pr create`.
"""
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)

RAIZ = base.RAIZ
# A dica como o gh a imprime (8 linhas, no stderr de cada pr create e pr view).
DICA = """
! A new way to follow your pull request: gh event listen
  Run `gh event listen` to stream events for this pull request,
  including review comments and check runs, as they happen.
  Learn more:
    https://cli.github.com/manual/gh_event_listen
  To stop seeing this message, there is no setting yet.
---"""
ERRO = "GraphQL: Head sha can't be blank, Base sha can't be blank (createPullRequest)"
# gh na frente do falso da base: no `pr create`, imprime $ESTADO/stderr_create no stderr e, com $ESTADO/create_rc, sai com esse código sem
# criar o PR; o resto vai ao falso da base sem mudança.
GH_DICA = r'''#!/usr/bin/env bash
if [ "$1 $2" = "pr create" ]; then
  [ -f "$ESTADO/stderr_create" ] && cat "$ESTADO/stderr_create" >&2
  if [ -f "$ESTADO/create_rc" ]; then echo "gh $*" >> "$REGISTRO"; exit "$(cat "$ESTADO/create_rc")"; fi
fi
exec "$GH_DA_BASE" "$@"
'''
CREATE = re.compile(r"\bpr\b[\"'\s,]+create\b")
SO_IMPRIME = re.compile(r"\b(echo|passo)\b")
FUNCAO = re.compile(r"^criar_pr\(\) \{\n.*?^\}\n", re.S | re.M)  # o corpo da criar_pr, o único lugar do create executado


def creates_soltos(texto):
    """As linhas lógicas (continuações `\\` juntas) que executam `pr create` fora da `criar_pr`: as que só imprimem (echo, passo) ficam."""
    logicas = texto.replace("\\\n", " ").splitlines()
    return [l for l in logicas if CREATE.search(l) and not l.lstrip().startswith("#")
            and "criar_pr" not in l and not SO_IMPRIME.search(l.split("pr create")[0])]


class PRCreateSemDica(unittest.TestCase):
    setUp_base, tearDown, git, fechar, chamadas = (base.Fechar.setUp, base.Fechar.tearDown, base.Fechar.git, base.Fechar.fechar,
                                                   base.Fechar.chamadas)

    def setUp(self):
        self.setUp_base()
        (self.tmp / "gh_dica").write_text(GH_DICA, encoding="utf-8")
        (self.tmp / "gh_dica").chmod(0o755)
        self.env.update(GH_DA_BASE=self.env["FORGE_GH"], FORGE_GH=str(self.tmp / "gh_dica"))

    def stderr_create(self, texto):
        (self.estado / "stderr_create").write_text(texto + "\n", encoding="utf-8")

    def log(self):
        logs = sorted((self.tmp / "logs").rglob("*.log"))
        self.assertEqual(len(logs), 1, logs)
        return logs[0].read_text(encoding="utf-8")

    def test_dica_em_rc_0_nao_vai_a_tela_nem_ao_log(self):
        self.stderr_create(DICA)
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("PR #7 aberto: https://github.com/o/r/pull/7", r.stdout)
        for onde, texto in (("stdout", r.stdout), ("stderr", r.stderr), ("log", self.log())):
            self.assertNotIn("event listen", texto, onde)

    def test_erro_do_gh_sai_inteiro_e_para(self):
        self.stderr_create(DICA + "\n" + ERRO)
        (self.estado / "create_rc").write_text("1")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(ERRO, r.stderr)
        self.assertIn(DICA.strip(), r.stderr)  # o stderr inteiro, sem filtro
        self.assertIn("parou no passo 3: não consegui abrir o PR", r.stderr)
        self.assertIn(ERRO, self.log())
        self.assertLess(r.stderr.index(ERRO), r.stderr.index("parou no passo 3"))

    def test_stdout_sem_um_numero_unico_segue_recusado(self):
        self.stderr_create(DICA)
        for saida in ("https://github.com/o/r/pull/7\nhttps://github.com/o/r/pull/8\n", "https://github.com/o/r/compare/x\n"):
            with self.subTest(saida=saida):
                (self.estado / "saida_create").write_text(saida)
                (self.estado / "aberto").unlink(missing_ok=True)
                r = self.fechar("p1", "--ref", "melhoria/x")
                self.assertNotEqual(r.returncode, 0)
                self.assertIn("parou no passo 3: o PR foi criado, mas o número não foi lido", r.stderr)
                self.assertNotIn("event listen", r.stderr)

    def test_com_e_sem_a_dica_a_saida_e_a_mesma(self):
        saidas = []
        for dica in (False, True):
            if dica:
                self.setUp()  # ambiente novo: a 2.ª rodada parte do mesmo estado (pasta e shas mudam; a comparação os troca)
                self.stderr_create(DICA)
            r = self.fechar("p1", "--ref", "melhoria/x")
            self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
            for fluxo in (r.stdout, r.stderr):  # a tela inteira: as linhas seguintes ao create e os avisos
                texto = re.sub(r"\b[0-9a-f]{7,40}\b", "<sha>", fluxo.replace(str(self.tmp), "<tmp>"))
                saidas.append([l for l in texto.splitlines() if not l.startswith("log: ")])
        self.assertTrue(any(l.startswith("PR #7 aberto:") for l in saidas[0]), saidas[0])
        self.assertEqual(saidas[:2], saidas[2:])


class TodoCreatePelaFuncao(unittest.TestCase):
    def test_o_detector_pega_o_create_solto_e_poupa_o_que_so_imprime(self):
        solto = 'url="$("$gh" pr create --base main --head homolog \\\n  --title t)" || die x\n'
        self.assertEqual(len(creates_soltos(solto)), 1)
        self.assertEqual(creates_soltos('url="$(criar_pr --base main --head homolog)"\n'), [])
        self.assertEqual(creates_soltos('  if [ "$seco" = 1 ]; then echo "  rodaria: $gh pr create --base main"; return 0; fi\n'), [])
        self.assertEqual(creates_soltos('passo 3 "$gh pr create --base $alvo --head $ref"\n'), [])

    def test_forge_fechar_so_abre_pr_pela_criar_pr(self):
        texto = (RAIZ / "bin" / "forge-fechar").read_text(encoding="utf-8")
        fora, n = FUNCAO.subn("", texto)
        self.assertEqual(n, 1, "a criar_pr existe uma vez")
        self.assertEqual(creates_soltos(fora), [])
        self.assertGreaterEqual(len(re.findall(r"\$\(criar_pr ", texto)), 4, "os quatro PRs (P5, V3, V5 e passo 3) passam pela criar_pr")
        self.assertEqual(len(re.findall(r'"\$gh" pr create', texto)), 1, "o único create executado é o da criar_pr")


if __name__ == "__main__":
    unittest.main()
