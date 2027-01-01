"""I2312-0264 (v052 E900.1604): o `bin/forge-fechar` não segue calado quando não lê os checks que a branch de destino exige.

Reaproveita os ambientes de `test_fechar` e `test_fechar_lote` (repositório temporário, `gh` e `forge-check` falsos). O `gh` daqui embrulha o
falso e responde às duas leituras (o ruleset e a proteção clássica) com as linhas de erro medidas no GitHub; o corpo de sucesso passa pelo
`--jq` do script, no jq de verdade.
"""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402  (os módulos, não as classes: a classe seria coletada de novo aqui)
import test_fechar_lote as lote  # noqa: E402

COBRE = ("bin/forge-fechar",)

# $ESTADO/<leitura>.erro: o stderr da leitura que falha, nas primeiras $ESTADO/<leitura>.vezes (sem ele, sempre); $ESTADO/<leitura>.json: o corpo
GH_DAS_REGRAS = r'''#!/usr/bin/env bash
case "$1 $2" in
  *"?"*) exec "$GH_REAL" "$@" ;;
  "api repos/{owner}/{repo}/rules/branches/"*) n=regras ;;
  "api repos/{owner}/{repo}/branches/"*"/protection/required_status_checks") n=protecao ;;
  *) exec "$GH_REAL" "$@" ;;
esac
echo "leitura $n" >> "$REGISTRO"
vezes="$(cat "$ESTADO/$n.vezes" 2>/dev/null || echo 99)"
if [ -f "$ESTADO/$n.erro" ] && [ "$vezes" -gt 0 ]; then
  echo $((vezes - 1)) > "$ESTADO/$n.vezes"
  echo '{"message":"corpo do erro"}'; cat "$ESTADO/$n.erro" >&2; exit 1
fi
[ -f "$ESTADO/$n.json" ] || exec "$GH_REAL" "$@"
exec jq -r "$4" "$ESTADO/$n.json"
'''
LEITURAS = {"regras": "o ruleset", "protecao": "a proteção clássica"}
REDE = "error connecting to api.github.com\ncheck your internet connection or https://githubstatus.com\n"
SEM_PERMISSAO = ("gh: Not Found (HTTP 404)\n", "gh: Must have admin rights to Repository. (HTTP 403)\n",
                 "gh: Resource not accessible by integration (HTTP 403)\n")
AVISO = "aviso: a credencial do gh não pode ler"


def embrulhar_gh(t):
    gh = t.tmp / "gh-das-regras"
    gh.write_text(GH_DAS_REGRAS, encoding="utf-8")
    gh.chmod(0o755)
    t.env.update(GH_REAL=t.env["FORGE_GH"], FORGE_GH=str(gh))


def exige(contexto):
    """O corpo do ruleset que exige um check."""
    return json.dumps([{"type": "deletion"}, {"type": "required_status_checks", "parameters": {"required_status_checks": [{"context": contexto}]}}])


class ExigidosIlegiveis(base.AmbienteFechar, unittest.TestCase):
    fechar, merges = base.Fechar.fechar, base.Fechar.merges

    def setUp(self):
        super().setUp()
        embrulhar_gh(self)

    def erro(self, leitura, texto, vezes=99):
        (self.estado / f"{leitura}.erro").write_bytes(texto if isinstance(texto, bytes) else texto.encode())
        (self.estado / f"{leitura}.vezes").write_text(str(vezes))

    def roda(self):
        return self.fechar("p1", "--ref", "melhoria/x", "--espera", "0")

    def lidas(self, leitura):
        return self.chamadas().count(f"leitura {leitura}")

    def assert_parou(self, r, leitura, causa=""):
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn(f"parou no passo 4: não li {LEITURAS[leitura]} da develop, que diz quais checks ela exige (causa: {causa}", r.stderr)
        self.assertIn("nada foi mesclado; próximo passo: confira a rede e a credencial do gh (gh auth status) e repita o comando", r.stderr)
        self.assertNotIn(AVISO, r.stderr)
        self.assertEqual(self.lidas(leitura), 3)
        self.assertEqual(self.merges(), [])

    def assert_fechou(self, r):
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(len(self.merges()), 1)

    def test_falha_de_rede_ou_desconhecida_para_com_a_causa(self):
        for leitura, texto in (("regras", REDE), ("protecao", REDE), ("regras", "gh: Bad credentials (HTTP 401)\n"), ("protecao", "gh: HTTP 502\n")):
            with self.subTest(leitura=leitura, erro=texto):
                self.setUp()
                self.erro(leitura, texto)
                self.assert_parou(self.roda(), leitura, texto.splitlines()[0])

    def test_falha_sem_texto_para_e_o_diz(self):
        self.erro("regras", "")
        self.assert_parou(self.roda(), "regras", "o gh falhou sem dizer o motivo)")

    def test_limite_de_uso_em_403_nao_e_falta_de_permissao(self):
        for texto in ("gh: API rate limit exceeded for user ID 1. (HTTP 403)\n", "gh: You have exceeded a secondary rate limit. (HTTP 403)\n"):
            with self.subTest(texto):
                self.setUp()
                self.erro("protecao", texto)
                self.assert_parou(self.roda(), "protecao", texto.strip())

    def test_branch_que_nao_existe_para(self):
        self.erro("protecao", "gh: Branch not found (HTTP 404)\n")
        self.assert_parou(self.roda(), "protecao", "gh: Branch not found (HTTP 404)")

    def test_falha_passageira_repete_e_segue_com_o_que_leu(self):
        self.erro("regras", "gh: HTTP 502\n", vezes=2)
        (self.estado / "regras.json").write_text(exige("bateria"))
        r = self.roda()
        self.assert_fechou(r)
        self.assertEqual(self.lidas("regras"), 3)
        self.assertIn("Catraca/catraca */bateria)", r.stdout)

    def test_resposta_fora_da_forma_para(self):
        casos = [("regras", "{}"), ("protecao", "{}"), ("protecao", '{"contexts": [7]}')]
        casos += [("regras", exige(c)) for c in ("", "li\x1b[31mnt", "li\x9bnt")]
        for leitura, corpo in casos:
            with self.subTest(leitura=leitura, corpo=corpo):
                self.setUp()
                (self.estado / f"{leitura}.json").write_text(corpo)
                self.assert_parou(self.roda(), leitura)

    def test_branch_sem_protecao_segue_sem_aviso(self):
        r = self.roda()
        self.assert_fechou(r)
        self.assertEqual((self.lidas("regras"), self.lidas("protecao")), (1, 1))
        self.assertNotIn("proteção", r.stderr)
        self.assertNotIn("ruleset", r.stderr)

    def test_sem_permissao_segue_com_aviso_e_sem_repetir(self):
        for leitura, texto in zip(("protecao", "protecao", "regras"), SEM_PERMISSAO, strict=True):
            with self.subTest(leitura=leitura, erro=texto):
                self.setUp()
                self.erro(leitura, texto)
                r = self.roda()
                self.assert_fechou(r)
                self.assertEqual(r.stderr.count(f"{AVISO} {LEITURAS[leitura]} da develop"), 1, r.stderr)
                self.assertIn("CHECKS_EXIGIDOS (CI/bateria CI/bateria (python 3.14) Catraca/catraca)", r.stderr)
                self.assertEqual(self.lidas(leitura), 1)

    def test_sem_permissao_numa_leitura_a_outra_vale(self):
        self.erro("protecao", SEM_PERMISSAO[0])
        (self.estado / "regras.json").write_text(exige("lint"))
        r = self.roda()
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("o check exigido lint não passou (estado: ausente", r.stderr)
        self.assertEqual(self.merges(), [])

    def test_erro_do_servidor_nao_chega_cru(self):
        self.erro("regras", b"gh: \x1b[2Jpane\x07 \xc2\x9b31m\xff " + b"x" * 500 + b" (HTTP 500)\n")
        r = self.roda()
        self.assert_parou(r, "regras", "gh: [2Jpane 31m xxx")
        for c in "\x1b\x07\x9b\ufffd":
            self.assertNotIn(c, r.stderr)
        self.assertNotIn("x" * 200, r.stderr)

    def test_a_ajuda_diz_quando_o_codigo_6_depende_da_opcao(self):
        r = self.fechar("--help")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("no passo 4, só com --esperar-rotulo (sem a opção, a mesma parada sai com 1)", r.stdout)


class ExigidosIlegiveisNaPromocao(unittest.TestCase):
    """A promoção (P6) lê as regras da homolog pela mesma função."""

    def setUp(self):
        self.p = lote.Promover("promover")  # o ambiente da promoção, sem coletar de novo os testes dele
        self.p.setUp()
        self.addCleanup(self.p.doCleanups)
        embrulhar_gh(self.p)

    def test_falha_de_rede_para_no_p6(self):
        (self.p.estado / "regras.erro").write_text(REDE)
        r = self.p.promover()
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo P6: não li o ruleset da homolog, que diz quais checks ela exige (causa: error connecting", r.stderr)
        self.assertEqual(self.p.merges(), [])

    def test_sem_permissao_promove_com_aviso(self):
        (self.p.estado / "protecao.erro").write_text(SEM_PERMISSAO[0])
        r = self.p.promover()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn(f"{AVISO} a proteção clássica da homolog", r.stderr)
        self.assertEqual(len(self.p.merges()), 1)


if __name__ == "__main__":
    unittest.main()
