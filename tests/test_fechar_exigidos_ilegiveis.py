"""I2312-0264 (v052 E900.1604 e E900.1625): o `bin/forge-fechar` não segue calado quando não lê os checks que a branch de destino exige.

Reaproveita os ambientes de `test_fechar` e `test_fechar_lote` (repositório temporário, `gh` e `forge-check` falsos). O `gh` daqui embrulha o
falso e responde às duas leituras (o ruleset e a proteção clássica) na forma do erro do `gh`; o corpo de sucesso passa pelo `--jq` do script, no
jq de verdade. Medidos no GitHub: `Branch not protected`, `Branch not found`, `Not Found`. Os outros textos não foram provocados lá.
"""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402  (os módulos, não as classes: a classe seria coletada de novo aqui)
import test_fechar_lote as lote  # noqa: E402

COBRE = ("bin/forge-fechar",)

# $ESTADO/<leitura>.erro: o stderr da leitura que falha, nas primeiras $ESTADO/<leitura>.vezes (sem ele, sempre); $ESTADO/<leitura>.json: o corpo.
# $ESTADO/pr.json: o PR que a parada relê (sem ele, a releitura falha). O ruleset sem a página cheia, e as outras chamadas, seguem para o falso.
GH_DAS_REGRAS = r'''#!/usr/bin/env bash
case "$*" in
  "api repos/{owner}/{repo}/rules/branches/"*"?per_page=100 --jq "*ruleset_id*) exec "$GH_REAL" "$@" ;;
  "api repos/{owner}/{repo}/rules/branches/"*"?per_page=100 --jq "*) n=regras ;;
  "api repos/{owner}/{repo}/branches/"*"/protection/required_status_checks --jq "*) n=protecao ;;
  "pr view "*" --json isDraft,state --jq "*) [ -f "$ESTADO/pr.json" ] || exit 1; exec jq -r "$7" "$ESTADO/pr.json" ;;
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
                 "gh: Resource not accessible by integration (HTTP 403)\n", "gh: Resource not accessible by personal access token (HTTP 403)\n")
SEM_PROTECAO = ("gh: Branch not protected (HTTP 404)\n", "gh: Required status checks not enabled (HTTP 404)\n")
AVISO = "aviso: a credencial do gh não pode ler"
FAZER_REDE = "confira a rede e a credencial do gh (gh auth status)"
FAZER_LIMITE = "espere o limite de uso do GitHub voltar (gh api rate_limit)"
FAZER_CREDENCIAL = "use no gh uma credencial que leia o repositório (gh auth status) ou, se for limite de uso, espere ele voltar (gh api rate_limit)"
FAZER_RESPOSTA = "confira a resposta com gh api 'repos/{owner}/{repo}/"


def embrulhar_gh(t):
    gh = t.tmp / "gh-das-regras"
    gh.write_text(GH_DAS_REGRAS, encoding="utf-8")
    gh.chmod(0o755)
    t.env.update(GH_REAL=t.env["FORGE_GH"], FORGE_GH=str(gh))


def exige(contexto, outras=1):
    """O corpo do ruleset que exige um check, depois de `outras` regras de outro tipo."""
    return json.dumps([{"type": "deletion"}] * outras
                      + [{"type": "required_status_checks", "parameters": {"required_status_checks": [{"context": contexto}]}}])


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

    def assert_parou(self, r, leitura, causa="", fazer=FAZER_REDE):
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn(f"parou no passo 4: não li {LEITURAS[leitura]} da develop, que diz quais checks ela exige (causa: {causa}", r.stderr)
        self.assertIn(f"nada foi mesclado; o PR #7 já existe; próximo passo: {fazer}", r.stderr)
        self.assertIn(" e repita o comando", r.stderr)
        self.assertNotIn(AVISO, r.stderr)
        self.assertEqual(self.lidas(leitura), 3)
        self.assertEqual(self.merges(), [])

    def assert_casos_param(self, casos):
        for leitura, texto, fazer in casos:
            with self.subTest(leitura=leitura, erro=texto):
                self.setUp()
                self.erro(leitura, texto)
                self.assert_parou(self.roda(), leitura, texto.splitlines()[0], fazer)

    def assert_fechou(self, r):
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(len(self.merges()), 1)

    def test_falha_de_rede_ou_desconhecida_para_com_a_causa(self):
        self.assert_casos_param((("regras", REDE, FAZER_REDE), ("protecao", REDE, FAZER_REDE), ("protecao", "gh: HTTP 502\n", FAZER_REDE),
                                 ("regras", "gh: Bad credentials (HTTP 401)\n", FAZER_REDE)))

    def test_falha_sem_texto_para_e_o_diz(self):
        self.erro("regras", "")
        self.assert_parou(self.roda(), "regras", "o gh falhou sem dizer o motivo)")

    def test_limite_de_uso_nao_e_falta_de_permissao(self):
        self.assert_casos_param((("protecao", "gh: API rate limit exceeded for user ID 1. (HTTP 403)\n", FAZER_LIMITE),
                                 ("protecao", "gh: You have exceeded a secondary RATE LIMIT. (HTTP 403)\n", FAZER_LIMITE),
                                 ("regras", "gh: HTTP 429\n", FAZER_LIMITE),
                                 ("protecao", "gh: You have triggered an abuse detection mechanism. (HTTP 403)\n", FAZER_CREDENCIAL)))

    def test_branch_que_nao_existe_para(self):
        self.assert_casos_param((("protecao", "gh: Branch not found (HTTP 404)\n", "confira se a develop existe no GitHub"),))

    def test_sem_permissao_no_ruleset_para(self):
        self.assert_casos_param([("regras", texto, FAZER_CREDENCIAL) for texto in SEM_PERMISSAO])

    def test_so_a_resposta_inteira_da_protecao_classica_segue(self):
        self.assert_casos_param([("regras", texto, FAZER_CREDENCIAL) for texto in SEM_PROTECAO]
                                + [("protecao", "gh: x " + texto[4:], FAZER_CREDENCIAL) for texto in (SEM_PROTECAO[0], SEM_PERMISSAO[0])]
                                + [("protecao", f"{texto.strip()} (HTTP 500)\n", FAZER_REDE) for texto in (SEM_PROTECAO[0], SEM_PERMISSAO[0])])

    def test_falha_passageira_repete_e_segue_com_o_que_leu(self):
        self.erro("regras", "gh: HTTP 502\n", vezes=2)
        (self.estado / "regras.json").write_text(exige("bateria"))
        r = self.roda()
        self.assert_fechou(r)
        self.assertEqual(self.lidas("regras"), 3)
        self.assertIn("Catraca/catraca */bateria)", r.stdout)

    def test_resposta_fora_da_forma_para(self):
        casos = [("regras", "{}"), ("protecao", '{"contexts": [7]}'), ("protecao", '{"contexts": [""]}')]
        casos += [("regras", exige(c)) for c in ("", "li\x1b[31mnt", "li\x9bnt")]
        for leitura, corpo in casos:
            with self.subTest(leitura=leitura, corpo=corpo):
                self.setUp()
                (self.estado / f"{leitura}.json").write_text(corpo)
                r = self.roda()
                self.assert_parou(r, leitura, fazer=FAZER_RESPOSTA if leitura == "regras" or '""' in corpo else "")

    def test_pagina_cheia_do_ruleset_e_leitura_incompleta(self):
        (self.estado / "regras.json").write_text(exige("bateria", outras=99))
        r = self.roda()
        self.assert_parou(r, "regras", fazer=FAZER_RESPOSTA + "rules/branches/develop?per_page=100'")
        self.assertIn("100 regras ou mais", r.stderr)

    def test_pagina_quase_cheia_vale(self):
        (self.estado / "regras.json").write_text(exige("bateria", outras=98))
        r = self.roda()
        self.assert_fechou(r)
        self.assertIn("Catraca/catraca */bateria)", r.stdout)

    def test_a_parada_diz_como_o_pr_ficou(self):
        for estado, rascunho, frase in (("OPEN", False, "está aberto, fora do rascunho"), ("OPEN", True, "está aberto, em rascunho"),
                                        ("CLOSED", False, "já existe")):
            with self.subTest(estado=estado, rascunho=rascunho):
                self.setUp()
                self.erro("regras", REDE)
                (self.estado / "pr.json").write_text(json.dumps({"state": estado, "isDraft": rascunho}))
                r = self.roda()
                self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
                self.assertIn(f"nada foi mesclado; o PR #7 {frase}; próximo passo: ", r.stderr)

    def test_sem_protecao_ou_sem_checks_exigidos_segue_sem_aviso(self):
        for texto in SEM_PROTECAO:
            with self.subTest(texto):
                self.setUp()
                self.erro("protecao", texto)
                r = self.roda()
                self.assert_fechou(r)
                self.assertEqual((self.lidas("regras"), self.lidas("protecao")), (1, 1))
                self.assertNotIn("proteção", r.stderr)
                self.assertNotIn("ruleset", r.stderr)

    def test_sem_permissao_na_protecao_segue_com_aviso_e_sem_repetir(self):
        for texto in SEM_PERMISSAO:
            with self.subTest(texto):
                self.setUp()
                self.erro("protecao", texto)
                r = self.roda()
                self.assert_fechou(r)
                self.assertEqual(r.stderr.count(f"{AVISO} a proteção clássica da develop (causa: {texto.strip()})"), 1, r.stderr)
                self.assertIn("CHECKS_EXIGIDOS (CI/bateria CI/bateria (python 3.14) Catraca/catraca)", r.stderr)
                self.assertIn("Só quem administra o repositório a lê", r.stderr)
                self.assertEqual(self.lidas("protecao"), 1)

    def test_sem_permissao_na_protecao_o_ruleset_vale(self):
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

    def test_sem_permissao_na_protecao_promove_com_aviso(self):
        (self.p.estado / "protecao.erro").write_text(SEM_PERMISSAO[0])
        r = self.p.promover()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn(f"{AVISO} a proteção clássica da homolog", r.stderr)
        self.assertEqual(len(self.p.merges()), 1)


if __name__ == "__main__":
    unittest.main()
