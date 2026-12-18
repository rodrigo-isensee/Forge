"""AUTOMATICO-ELEGIVEL (v049 E1.2694, 1º corte da mescla automática na develop; requisitos RB4 e RB8 do E1.2575).

`forge-fechar --disparo` é o disparo: quem mescla segue sendo a cadeia inteira do script (RB1). A opção só confere, no passo 3c, que o PR é
elegível: melhoria/* da develop, aberto e fora de rascunho, do próprio repositório, de autor que não é bot, sem o rótulo nem a citação
afrouxa-regra no título e sem mudar arquivo do portão (RB4: o `.github/`, os hooks, o próprio forge-fechar, a catraca, as regras e os aceites).
Cada recusa sai com código 1, sem merge, e vai ao caminho manual (sem a opção). Leitura que falha também para (falha fechada).
RB3 (v049 E1.2717, 2º corte): no instante do merge o disparo relê o título, os rótulos, as rodadas em fila e o status mais novo de cada parecer-*.
Casos de abuso cobertos: CA5 (RB3), CA6 (RB3), CA11 (RB4), CA12 (RB4) e CA15 (RB8).
"""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)

# um arquivo de cada prefixo do portão (a catraca e os extras do script); o caminho do forge-check vai em dois pedaços, senão o mapa FORGE_CHECK do forge-testes
# trataria este módulo como executor do script
PROTEGIDOS = [".github/workflows/ci.yml", ".github/ISSUE_TEMPLATE/a.md", "hooks/outro.py", ".githooks/pre-push", "hooks/parecer.py", ".claude-plugin/marketplace.json", "bin/forge-" "check",
              "bin/forge-fechar", "bin/forge_pareceres.py", "bin/forge_autorizacao.py", "bin/forge_tamanho.py", "scripts/arvore-testada.py",
              "scripts/conferir-release.py", "scripts/promover-homolog.py", "tests/catraca.py", "tests/neutralidade.py", "tests/config.json",
              "docs/regras/R-QA.md", "docs/security/aceites/p1.md"]


class Automatico(unittest.TestCase):
    setUp, tearDown, git, fechar = base.Fechar.setUp, base.Fechar.tearDown, base.Fechar.git, base.Fechar.fechar
    chamadas, merges = base.Fechar.chamadas, base.Fechar.merges

    def leitura(self, linha):
        (self.estado / "automatico").write_text(linha + "\n", encoding="utf-8")

    def parou(self, r, frase):
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("passo 3c", r.stderr)
        self.assertIn(frase, r.stderr)
        self.assertEqual(self.merges(), [])

    def rodar(self, *extra):
        return self.fechar("p1", "--ref", "melhoria/x", "--disparo", *extra)

    def muda(self, *arquivos):
        """Acrescenta à melhoria/x um commit que grava os arquivos e o envia."""
        self.git("switch", "-q", "melhoria/x")
        for a in arquivos:
            (self.proj / a).parent.mkdir(parents=True, exist_ok=True)
            (self.proj / a).write_text("x\n")
            self.git("add", a)
        self.git("commit", "-q", "-m", "feat: protegido")
        self.git("push", "-q", "origin", "melhoria/x")
        self.git("switch", "-q", "develop")

    def test_pr_elegivel_mescla_pela_cadeia_completa_presa_ao_head(self):
        sha = self.git("rev-parse", "melhoria/x")
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("é elegível", r.stdout)
        self.assertEqual(self.merges(), [f"gh pr merge melhoria/x --merge --match-head-commit {sha}"])

    def test_sem_a_opcao_o_pr_do_portao_segue_o_caminho_manual(self):
        self.muda(".github/workflows/ci.yml")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertNotIn("passo 3c", r.stdout)
        self.assertEqual(len(self.merges()), 1)

    def test_rascunho_para(self):
        self.leitura("true false autor false false feat: b")
        self.parou(self.rodar(), "rascunho")

    def test_fork_para(self):  # CA15
        self.leitura("false true autor false false feat: b")
        self.parou(self.rodar(), "fork")

    def test_bot_para_pelo_login_e_pelo_tipo(self):  # CA15
        for linha in ("false false dependabot[bot] false false feat: b", "false false app/robo false false feat: b", "false false pessoa true false feat: b"):
            with self.subTest(linha=linha):
                self.leitura(linha)
                self.parou(self.rodar(), "bot")

    def test_titulo_com_afrouxa_regra_para_mesmo_com_o_rotulo(self):  # CA12
        self.leitura("false false autor false true feat: b [afrouxa-regra: R-QA]")
        (self.estado / "rotulos").write_text("afrouxa-regra\n")
        self.parou(self.rodar(), "título")

    def test_rotulo_afrouxa_regra_para(self):
        (self.estado / "rotulos").write_text("afrouxa-regra\n")
        self.parou(self.rodar(), "rótulo")

    def test_arquivo_do_portao_vai_ao_manual_mesmo_com_o_rotulo(self):  # CA11
        (self.estado / "rotulos").write_text("outro\n")
        for arquivo in PROTEGIDOS:
            with self.subTest(arquivo=arquivo):
                self.setUp()
                self.muda(arquivo)
                self.parou(self.rodar(), arquivo)

    def test_renomear_arquivo_do_portao_tambem_para(self):
        self.git("switch", "-q", "develop")
        (self.proj / "hooks").mkdir()
        (self.proj / "hooks" / "h.py").write_text("conteudo igual\n")
        self.git("add", "hooks/h.py")
        self.git("commit", "-q", "-m", "chore: hook")
        self.git("push", "-q", "origin", "develop")
        self.git("switch", "-q", "-c", "melhoria/y")
        self.git("mv", "hooks/h.py", "leve.py")
        self.git("commit", "-q", "-m", "refactor: tira o hook")
        self.git("push", "-q", "origin", "melhoria/y")
        self.git("switch", "-q", "develop")
        r = self.fechar("p1", "--ref", "melhoria/y", "--disparo")
        self.parou(r, "hooks/h.py")

    def test_leitura_que_falha_para_sem_merge(self):
        (self.estado / "falha_automatico").write_text("1\n")
        self.parou(self.rodar(), "não li o PR")

    def test_leitura_dos_rotulos_que_falha_para_sem_merge(self):
        (self.estado / "falha_leitura").write_text("1\n")
        self.parou(self.rodar(), "não li os rótulos")

    def test_branch_fora_de_melhoria_recusa_antes_de_tudo(self):
        r = self.fechar("p1", "--ref", "hotfix/x", "--disparo")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("melhoria/*", r.stderr)
        self.assertEqual(self.chamadas(), [])

    def test_nao_combina_com_promocao_lote_laco_corte_limpar_nem_esperar_rotulo(self):
        casos = (["p1:melhoria/a", "p2:melhoria/b", "--lote"], ["--laco"], ["--corte"], ["p1", "--ref", "melhoria/x", "--limpar"],
                 ["p1", "--ref", "melhoria/x", "--esperar-rotulo"], ["p1", "--promover", "a" * 40])
        for args in casos:
            with self.subTest(args=args):
                r = self.fechar(*args, "--disparo")
                self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
                self.assertIn("--disparo é só do fechamento de um item na develop", r.stderr)
                self.assertEqual(self.merges(), [])

    def test_citacao_na_2a_linha_do_titulo_tambem_para(self):  # RB4: o título é testado inteiro no --jq, não só a 1ª linha que o read lê
        json_pr = {"title": "feat: b\n\nNota [Afrouxa-Regra: R-QA]", "isDraft": False, "isCrossRepository": False, "author": {"login": "autor", "is_bot": False}}
        (self.estado / "automatico_json").write_text(json.dumps(json_pr), encoding="utf-8")
        self.parou(self.rodar(), "título")

    def test_titulo_de_varias_linhas_sem_a_citacao_segue(self):
        json_pr = {"title": "feat: b\n\nsó o corpo", "isDraft": False, "isCrossRepository": False, "author": {"login": "autor", "is_bot": False}}
        (self.estado / "automatico_json").write_text(json.dumps(json_pr), encoding="utf-8")
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("é elegível", r.stdout)

    def test_diff_que_nao_le_para_sem_merge(self):  # a leitura do diff decide o portão: falha fechada
        self.git("config", "diff.renames", "invalido")  # o git do diff do 3c sai com erro; os demais passos não leem essa chave
        self.parou(self.rodar(), "não li os arquivos")

    def test_base_fora_da_develop_recusa(self):
        r = self.fechar("p1", "--ref", "melhoria/x", "--disparo", "--base", "origin/homolog")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("base fora do fluxo: origin/homolog", r.stderr)
        self.assertEqual(self.merges(), [])

    def parou6(self, r, frase):
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("passo 6", r.stderr)
        self.assertIn(frase, r.stderr)
        self.assertEqual(self.merges(), [])

    def depois(self, nome, texto):
        """O arquivo <nome> do estado muda na leitura das rodadas do instante do merge (depois da elegibilidade)."""
        (self.estado / f"apos_checks_{nome}").write_text(texto, encoding="utf-8")

    def test_rodada_em_fila_no_instante_do_merge_para(self):  # CA6: um unlabeled enfileirado depois da catraca verde
        self.depois("check_runs", "catraca\t903\tcompleted\tsuccess\nbateria\t901\tcompleted\tsuccess\ncatraca\t904\tqueued\t-\n")
        self.parou6(self.rodar(), "em andamento")

    def test_rodada_em_andamento_no_instante_do_merge_para(self):
        self.depois("check_runs", "bateria\t901\tcompleted\tsuccess\ncatraca\t904\tin_progress\t-\n")
        self.parou6(self.rodar(), "em andamento")

    def test_rodada_em_outro_status_nao_concluido_no_instante_do_merge_para(self):  # waiting, pending e requested também não são completed
        for status in ("waiting", "pending", "requested"):
            with self.subTest(status=status):
                self.setUp()
                self.depois("check_runs", f"bateria\t901\tcompleted\tsuccess\ncatraca\t904\t{status}\t-\n")
                self.parou6(self.rodar(), "em andamento")

    def test_pr_que_volta_a_rascunho_antes_do_ready_para_sem_ready_nem_merge(self):  # S1: o --disparo não põe o rascunho em pronto
        (self.estado / "pre_apos_checks").write_text("develop true\n")
        self.parou6(self.rodar(), "voltou a rascunho")
        self.assertNotIn("gh pr ready", "\n".join(self.chamadas()))

    def test_pr_que_volta_a_rascunho_no_instante_do_merge_para(self):  # a releitura também lê o isDraft
        self.depois("automatico", "true false autor false false feat: b\n")
        self.parou6(self.rodar(), "voltou a rascunho")

    def test_titulo_que_nao_se_rele_no_instante_do_merge_para(self):
        self.depois("falha_automatico", "1\n")
        self.parou6(self.rodar(), "não reli o título")

    def test_corpo_que_nao_se_rele_no_instante_do_merge_para(self):  # falha aberta seria texto vazio: o item marcado de afrouxa-regra não seria visto
        self.depois("falha_corpo", "1\n")
        self.parou6(self.rodar(), "não reli o corpo")

    def test_rotulo_aplicado_depois_da_elegibilidade_para(self):
        self.depois("rotulos", "afrouxa-regra\n")
        self.parou6(self.rodar(), "afrouxa-regra")

    def test_titulo_editado_para_citar_afrouxa_regra_depois_da_elegibilidade_para(self):
        self.depois("automatico", "false false autor false true feat: b [afrouxa-regra: R-QA]\n")
        self.parou6(self.rodar(), "afrouxa-regra")

    def test_rotulo_pedido_no_corpo_e_tirado_para(self):  # CA6: o item marcado do corpo pede o rótulo; sem ele na hora do merge, vai ao dono
        self.depois("texto", "feat: b\n- [x] Rótulo `afrouxa-regra` pedido ao dono\n")
        self.parou6(self.rodar(), "afrouxa-regra")

    def test_corpo_que_so_menciona_o_rotulo_segue(self):
        self.depois("texto", "feat: b\nnão se aplica: afrouxa-regra\n- [ ] afrouxa-regra pedido\n")
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(len(self.merges()), 1)

    def test_parecer_que_virou_failure_depois_da_elegibilidade_para(self):  # CA5
        (self.estado / "statuses.json").write_text(json.dumps([{"context": "parecer-qa", "state": "success"}, {"context": "parecer-review", "state": "success"}]))
        self.depois("statuses.json", json.dumps([{"context": "parecer-qa", "state": "failure"}, {"context": "parecer-qa", "state": "success"}, {"context": "parecer-review", "state": "success"}]))
        self.parou6(self.rodar(), "parecer-*")

    def test_status_velho_atras_do_novo_nao_conta(self):  # o mais novo vem primeiro: um failure antigo atrás do success não muda o estado
        antigo = [{"context": "parecer-qa", "state": "success"}, {"context": "parecer-qa", "state": "failure"}]
        (self.estado / "statuses.json").write_text(json.dumps(antigo))
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(len(self.merges()), 1)

    def test_estado_igual_no_instante_do_merge_mescla(self):
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(len(self.merges()), 1)

    def test_leitura_dos_pareceres_que_falha_na_elegibilidade_para(self):
        (self.estado / "falha_statuses").write_text("3\n")
        self.parou(self.rodar(), "não li os pareceres")

    def test_leitura_dos_pareceres_que_falha_no_instante_do_merge_para(self):
        self.depois("falha_statuses", "3\n")
        self.parou6(self.rodar(), "não reli os pareceres")

    def test_leitura_das_rodadas_que_falha_no_instante_do_merge_para(self):
        self.depois("falha_check_runs", "3\n")
        self.parou6(self.rodar(), "não reli as rodadas")

    def test_leitura_dos_rotulos_que_falha_no_instante_do_merge_para(self):
        self.depois("falha_rotulos", "1\n")
        self.parou6(self.rodar(), "não reli os rótulos")

    def test_sem_o_disparo_nada_e_relido(self):  # o caminho manual segue igual: o rótulo que aparece depois não o muda
        self.depois("rotulos", "afrouxa-regra\n")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(len(self.merges()), 1)


if __name__ == "__main__":
    unittest.main()
