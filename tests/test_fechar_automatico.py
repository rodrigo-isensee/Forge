"""AUTOMATICO-ELEGIVEL (v049 E1.2694, 1º corte da mescla automática na develop; requisitos RB4 e RB8 do E1.2575).

`forge-fechar --disparo` é o disparo: quem mescla segue sendo a cadeia inteira do script (RB1). A opção só confere, no passo 3c, que o PR é
elegível: melhoria/* da develop, aberto e fora de rascunho, do próprio repositório, de autor que não é bot, sem o rótulo nem a citação
afrouxa-regra no título e sem mudar arquivo do portão (RB4: o `.github/`, os hooks, o próprio forge-fechar, a catraca, as regras e os aceites).
Cada recusa sai com código 1, sem merge, e vai ao caminho manual (sem a opção). Leitura que falha também para (falha fechada).
RB3 (v049 E1.2717, 2º corte): no instante do merge o disparo relê o título, os rótulos, as rodadas em fila e o status mais novo de cada parecer-*.
RB5 (v049 E1.2731, 3º corte): no 3c o disparo lê, no head, o parecer de review, de QA e de segurança e só segue com `parecer: aprovado` puro.
RB6 (v049 E1.2937, 4º corte): do `commit:` de cada um desses pareceres ao head só entrou parecer do pedido (a regra do avancar_so_de_parecer); senão vai ao manual.
Casos de abuso cobertos: CA5 (RB3), CA6 (RB3), CA8 (RB5), CA9 (RB5), CA10 (RB6), CA11 (RB4), CA12 (RB4) e CA15 (RB8).
"""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)
from apoio_forge_fechar_rapido import copiar_modelo  # noqa: E402
from trocar_texto import trocar  # noqa: E402

# um arquivo de cada prefixo do portão (a catraca e os extras do script); o caminho do forge-check vai em dois pedaços, senão o mapa FORGE_CHECK do forge-testes
# trataria este módulo como executor do script
PROTEGIDOS = [".github/workflows/ci.yml", ".github/ISSUE_TEMPLATE/a.md", "hooks/outro.py", ".githooks/pre-push", "hooks/parecer.py", ".claude-plugin/marketplace.json", "bin/forge-" "check",
              "bin/forge-fechar", "bin/forge_pareceres.py", "bin/forge_autorizacao.py", "bin/forge_tamanho.py", "scripts/arvore-testada.py",
              "scripts/conferir-release.py", "scripts/promover-homolog.py", "tests/catraca.py", "tests/neutralidade.py", "tests/config.json",
              "docs/regras/R-QA.md", "docs/security/aceites/p1.md"]


PASTAS = {"reviews": "review", "qa": "qa", "security": "revisao-seguranca"}


def parecer_texto(tipo, **campos):
    """O parecer aprovado puro de um tipo, com os campos trocados (valor None tira a chave)."""
    f = {"tipo": tipo, "contrato": "1", "pedido": "p1", "branch": "melhoria/x", "parecer": "aprovado", "data": "2026-12-18", "commit": "@BASE@"}
    if tipo == "qa":
        f.update(aceite_usuario="nao", bugs_medios="0", bugs_baixos="0")
    f.update(campos)
    return "---\n" + "".join(f"{k}: {v}\n" for k, v in f.items() if v is not None) + "---\n# parecer\n"


CONTEXTOS = ("parecer-review", "parecer-qa", "parecer-seguranca")


def montar_com_pareceres(t):
    """O modelo do repositório de partida com os três pareceres aprovados puros já na melhoria/x."""
    copiar_modelo("fechar", t, base.montar_repositorio)
    t.pareceres()


def publicado(contexto, estado="success", hora="10:00"):
    """O status que o `parecer publicar` da conta dona grava."""
    return {"context": contexto, "state": estado, "creator": {"login": "dona"}, "created_at": f"2026-12-18T{hora}:00Z", "description": "aprovado · sha256 x"}


class Automatico(unittest.TestCase):
    tearDown, git, fechar = base.Fechar.tearDown, base.Fechar.git, base.Fechar.fechar
    chamadas, merges = base.Fechar.chamadas, base.Fechar.merges

    def setUp(self):
        """A base mais os três pareceres aprovados puros no head de melhoria/x (RB5 os lê de lá)."""
        base.Fechar.setUp(self)
        # o que os pareceres põem no modelo vai na chave: quem troca o método, os textos ou o repositório de partida monta o seu
        chave = ("fechar-pareceres", base.montar_repositorio, self.pareceres.__func__, tuple((p, parecer_texto(t)) for p, t in PASTAS.items()))
        copiar_modelo(chave, self, montar_com_pareceres)
        self.botao = self.tmp / ".forge-contrib" / "mescla-automatica"  # o HOME do ambiente de teste é o tmp
        self.botao.parent.mkdir(parents=True, exist_ok=True)
        self.botao.write_text("ligada\n")

    def pareceres(self, nome="x", **por_tipo):
        """Grava (e envia) os pareceres de docs/<pasta>/<nome>.md na melhoria/x; por_tipo: pasta -> texto, ou None para não ter o arquivo."""
        self.git("switch", "-q", "melhoria/x")
        base_sha = self.git("rev-parse", "HEAD")  # o commit: do parecer (RB6): o head de antes do commit dos pareceres
        for pasta, tipo in PASTAS.items():
            alvo = self.proj / "docs" / pasta / f"{nome}.md"
            alvo.parent.mkdir(parents=True, exist_ok=True)
            texto = por_tipo.get(pasta, parecer_texto(tipo))
            if texto is None:
                alvo.unlink(missing_ok=True)
                self.git("add", "-A", "--", f"docs/{pasta}")
                continue
            alvo.write_text(texto.replace("@BASE@", base_sha), encoding="utf-8")
            self.git("add", "-f", f"docs/{pasta}/{nome}.md")
        self.git("commit", "-q", "--allow-empty", "-m", "docs: pareceres")
        self.git("push", "-q", "origin", "melhoria/x")
        self.git("switch", "-q", "develop")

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
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)  # 3: fechado, limpeza pendente (o --disparo não limpa)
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
                r = self.rodar()
                self.parou(r, arquivo)
                self.assertIn("muda arquivo do portão", r.stderr)  # quem para é o RB4: o RB6 também cita o arquivo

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
        casos = (["p1:melhoria/a", "p2:melhoria/b", "--lote"], ["--corte"], ["p1", "--ref", "melhoria/x", "--limpar"],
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
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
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
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertEqual(len(self.merges()), 1)

    def test_parecer_que_virou_failure_depois_da_elegibilidade_para(self):  # CA5
        (self.estado / "statuses.json").write_text(json.dumps([publicado(c) for c in CONTEXTOS]))
        self.depois("statuses.json", json.dumps([publicado("parecer-qa", "failure", "11:00"), *(publicado(c) for c in CONTEXTOS)]))
        self.parou6(self.rodar(), "parecer-qa publicado não está aprovado")

    def test_status_velho_atras_do_novo_nao_conta(self):  # quem decide é a data: um failure antigo não vence o success mais novo
        antigo = [*(publicado(c) for c in CONTEXTOS), publicado("parecer-qa", "failure", "09:00")]
        (self.estado / "statuses.json").write_text(json.dumps(antigo))
        r = self.rodar()
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertEqual(len(self.merges()), 1)

    def test_estado_igual_no_instante_do_merge_mescla(self):
        r = self.rodar()
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertEqual(len(self.merges()), 1)

    def test_leitura_dos_pareceres_que_falha_na_elegibilidade_para(self):
        (self.estado / "falha_statuses").write_text("3\n")
        self.parou(self.rodar(), "não li os pareceres")

    def test_leitura_dos_pareceres_que_falha_no_instante_do_merge_para(self):
        self.depois("falha_statuses", "3\n")
        self.parou6(self.rodar(), "não reli os pareceres publicados")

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

    # RB5 (v049 E1.2731): só aprovado puro, lido no head
    def para_no_parecer(self, pasta, texto, frase):
        self.setUp()
        self.pareceres(**{pasta: texto})
        self.parou(self.rodar(), frase)

    def test_riscos_aceitos_em_qualquer_dos_tres_pareceres_para(self):  # CA8
        for pasta, tipo in PASTAS.items():
            with self.subTest(pasta=pasta):
                self.para_no_parecer(pasta, parecer_texto(tipo, parecer="riscos-aceitos"), "não é aprovado puro")

    def test_outro_veredito_em_qualquer_dos_tres_pareceres_para(self):
        for pasta, tipo in PASTAS.items():
            for veredito in ("reprovado", "Aprovado", ""):  # o valor é aparado como no forge-check: "aprovado " é aprovado
                with self.subTest(pasta=pasta, veredito=veredito):
                    self.para_no_parecer(pasta, parecer_texto(tipo, parecer=veredito), "não é aprovado puro")

    def test_aceite_do_dono_no_parecer_para(self):  # CA9
        for pasta, tipo in PASTAS.items():
            with self.subTest(pasta=pasta):
                self.para_no_parecer(pasta, parecer_texto(tipo, aceite_usuario="sim"), "aceite do dono")

    def test_bug_medio_aberto_de_qa_para(self):  # CA9
        self.para_no_parecer("qa", parecer_texto("qa", aceite_usuario="sim", bugs_medios="1"), "aceite do dono")
        self.para_no_parecer("qa", parecer_texto("qa", bugs_medios="1"), "bugs_medios aberto")

    def test_bug_baixo_aberto_de_qa_para(self):
        self.para_no_parecer("qa", parecer_texto("qa", bugs_baixos="2"), "bugs_baixos aberto")

    def test_contagem_que_nao_e_zero_para(self):
        for valor in ("zero", "00", "-1", ""):
            with self.subTest(valor=valor):
                self.para_no_parecer("qa", parecer_texto("qa", bugs_medios=valor), "bugs_medios aberto")

    def test_parecer_ausente_no_head_para_sem_merge(self):
        for pasta in PASTAS:
            with self.subTest(pasta=pasta):
                self.para_no_parecer(pasta, None, "não li o parecer")

    def test_parecer_sem_frontmatter_para(self):
        self.para_no_parecer("security", "# sem bloco melhoria/x\nparecer: aprovado\n", "não tem frontmatter")
        self.para_no_parecer("security", "---\nbranch: melhoria/x\nparecer: aprovado\n# sem fechar\n", "não tem frontmatter")
        self.para_no_parecer("security", "# titulo antes melhoria/x\n---\nparecer: aprovado\n---\n", "não tem frontmatter")

    def test_veredito_so_no_corpo_nao_vale(self):  # o veredito é o do frontmatter: a linha no corpo não o troca
        self.para_no_parecer("reviews", parecer_texto("review", parecer="riscos-aceitos") + "parecer: aprovado\n", "não é aprovado puro")

    def test_veredito_repetido_no_frontmatter_para(self):
        self.para_no_parecer("reviews", trocar(parecer_texto("review"), "parecer: aprovado\n","parecer: aprovado\nparecer: aprovado\n"), "não é aprovado puro")

    def test_aceite_repetido_no_frontmatter_para(self):
        self.para_no_parecer("qa", trocar(parecer_texto("qa"), "aceite_usuario: nao\n","aceite_usuario: nao\naceite_usuario: nao\n"), "aceite do dono")

    def test_parecer_de_outra_branch_com_o_nome_do_pedido_nao_vale(self):  # review A1/A3, QA A1, segurança A1 (S1)
        self.pareceres(**{p: None for p in PASTAS})  # tira os da branch (x)
        self.pareceres(nome="p1", **{p: parecer_texto(t, branch="melhoria/outro-corte", commit="0" * 40) for p, t in PASTAS.items()})
        self.parou(self.rodar(), "não li o parecer")

    def test_parecer_de_branch_de_nome_parecido_ou_de_outro_pedido_nao_vale(self):  # o grep pelo nome da branch acha o prefixo; quem decide é o frontmatter
        for campos in ({"branch": "melhoria/x-volta"}, {"pedido": "outro"}):
            with self.subTest(campos=campos):
                self.setUp()
                self.pareceres(**{p: None for p in PASTAS})
                self.pareceres(nome="p1", **{p: parecer_texto(t, **campos) + "melhoria/x\n" for p, t in PASTAS.items()})
                self.parou(self.rodar(), "não li o parecer")

    def test_arquivo_vazio_da_branch_nao_cai_no_do_pedido(self):  # QA A1: vazio para
        self.pareceres(nome="p1", **{p: parecer_texto(t, branch="melhoria/outro-corte") for p, t in PASTAS.items()})
        self.pareceres(**{p: "" for p in PASTAS})
        self.parou(self.rodar(), "não li o parecer")

    def test_riscos_aceitos_vigente_noutro_nome_vence_o_aprovado_antigo(self):  # review A2 (S2)
        self.pareceres(nome="vigente", **{p: parecer_texto(t, parecer="riscos-aceitos", data="2026-12-19") for p, t in PASTAS.items()})
        r = self.rodar()
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("não é aprovado puro", r.stderr)
        self.assertEqual(self.merges(), [])

    def test_qa_mais_novo_com_aceite_do_dono_noutro_nome_para(self):  # segurança S1
        self.pareceres(nome="p1", **{p: parecer_texto(t, branch="melhoria/outro-corte", commit="0" * 40) for p, t in PASTAS.items()})
        self.pareceres(nome="x-volta", reviews=None, security=None, qa=parecer_texto("qa", data="2026-12-19", aceite_usuario="sim", bugs_medios="1"))
        self.parou(self.rodar(), "aceite do dono")

    def test_campos_sem_espaco_depois_dos_dois_pontos_valem_como_no_forge_check(self):  # segurança A2 (S2)
        texto = trocar(trocar(parecer_texto("qa"), "aceite_usuario: nao", "aceite_usuario:sim"), "bugs_medios: 0", "bugs_medios:1")
        self.para_no_parecer("qa", texto, "aceite do dono")
        self.para_no_parecer("qa", trocar(parecer_texto("qa", bugs_medios="1"), "bugs_medios: 1","bugs_medios:1"), "bugs_medios aberto")

    def test_aprovado_puro_mescla_e_aceite_nao_ou_ausente_passam(self):
        self.pareceres(qa=parecer_texto("qa", aceite_usuario=None, bugs_medios=None, bugs_baixos=None))
        r = self.rodar()
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertEqual(len(self.merges()), 1)

    def test_sem_o_disparo_o_parecer_riscos_aceitos_segue_o_caminho_manual(self):
        self.pareceres(security=parecer_texto("revisao-seguranca", parecer="riscos-aceitos"))
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(len(self.merges()), 1)

    # volta 3 (review A1, segurança A3 e A4): o parecer é escolhido e lido pelo forge-check, não por uma cópia mais frouxa
    def grava(self, rel, dados):
        """Acrescenta à melhoria/x um commit com o arquivo `rel` (bytes ou texto) e o envia."""
        self.git("switch", "-q", "melhoria/x")
        alvo = self.proj / rel
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_bytes(dados if isinstance(dados, bytes) else dados.encode())
        self.git("add", "-f", rel)
        self.git("commit", "-q", "-m", "docs: parecer")
        self.git("push", "-q", "origin", "melhoria/x")
        self.git("switch", "-q", "develop")

    def test_aprovado_mais_novo_em_subpasta_nao_vence_o_riscos_aceitos_vigente(self):  # review A1, S1: o forge-check pr só lê a raiz
        for pasta, tipo in PASTAS.items():
            with self.subTest(pasta=pasta):
                self.setUp()
                self.pareceres(**{pasta: parecer_texto(tipo, parecer="riscos-aceitos")})
                self.grava(f"docs/{pasta}/sub/z.md", parecer_texto(tipo, data="2026-12-19"))
                self.parou(self.rodar(), "não é aprovado puro")

    def test_aprovado_mais_novo_em_bugs_ou_ameacas_nao_vence_o_qa_com_aceite_do_dono(self):  # segurança A3, S1
        self.pareceres(qa=parecer_texto("qa", aceite_usuario="sim", bugs_medios="1"))
        self.grava("docs/" "qa/bugs/z.md", parecer_texto("qa", data="2026-12-19"))
        self.grava("docs/security/ameacas/z.md", parecer_texto("revisao-seguranca", data="2026-12-19"))
        self.parou(self.rodar(), "aceite do dono")

    def test_modelo_e_readme_da_pasta_nao_valem_como_parecer(self):  # segurança A3: o forge-check pula README e _*
        self.pareceres(qa=parecer_texto("qa", aceite_usuario="sim", bugs_medios="1"))
        self.grava("docs/" "qa/_modelo.md", parecer_texto("qa", data="2026-12-19"))
        self.grava("docs/" "qa/README" ".md", parecer_texto("qa", data="2026-12-19"))
        self.parou(self.rodar(), "aceite do dono")

    def test_vigente_com_crlf_e_aceite_do_dono_nao_cai_no_aprovado_antigo(self):  # segurança A4, S2
        texto = trocar(parecer_texto("qa", data="2026-12-19", aceite_usuario="sim", bugs_medios="1"), "\n", "\r\n")
        self.grava("docs/" "qa/y.md", texto.encode())
        self.parou(self.rodar(), "aceite do dono")

    def test_vigente_com_fecho_de_espaco_no_fim_e_aceite_do_dono_nao_cai_no_aprovado_antigo(self):  # segurança A4, S3
        texto = parecer_texto("qa", data="2026-12-19", aceite_usuario="sim", bugs_medios="1").replace("\n---\n", "\n--- \n", 1)
        self.assertIn("--- \n", texto)
        self.grava("docs/" "qa/y.md", texto)
        self.parou(self.rodar(), "aceite do dono")

    def test_aprovado_contrato_zero_mais_novo_nao_vence_o_vigente_com_aceite_do_dono(self):  # qa A1, segurança A5 (S4): o pr o ignora
        self.pareceres(qa=parecer_texto("qa", aceite_usuario="sim", bugs_medios="1"))
        self.grava("docs/" "qa/z.md", parecer_texto("qa", contrato="0", data="2026-12-19"))
        self.parou(self.rodar(), "aceite do dono")

    def test_pareceres_divergentes_da_mesma_branch_param_como_o_forge_check_pr(self):  # FC-PR-PARECER-FORJADO
        self.grava("docs/" "qa/y.md", parecer_texto("qa", parecer="reprovado", data="2026-12-17"))
        self.parou(self.rodar(), "divergentes")

    # RB6 (v049 E1.2937): do commit: de cada parecer ao head só entrou parecer do pedido
    def apos(self, *mudancas):
        """Depois dos pareceres, um commit por mudança (rel, texto) na melhoria/x, enviado."""
        for rel, texto in mudancas:
            self.grava(rel, texto)

    def rb6_para(self, frase="RB6"):
        r = self.rodar()
        self.parou(r, frase)
        self.assertIn("RB6", r.stderr)

    def test_commit_so_de_parecer_do_pedido_depois_do_parecer_segue(self):  # o nome do pedido e o da branch valem, A e M
        antes = self.git("rev-parse", "melhoria/x~1")  # o commit: dos pareceres
        self.apos(("docs/devops/p1.md", "A: o nome do pedido\n"), ("docs/qa/x.md", parecer_texto("qa", commit=antes) + "M: o da branch\n"))
        r = self.rodar()
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertEqual(len(self.merges()), 1)

    def test_commit_em_aceites_depois_do_parecer_para(self):  # CA10 (AT8): quem para é o RB4 (arquivo do portão), antes do RB6; a guarda do RB6 é provada pelos outros arquivos
        self.apos(("docs/security/aceites/z.md", "aceite\n"))
        r = self.rodar()
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("docs/security/aceites/z.md", r.stderr)
        self.assertEqual(self.merges(), [])

    def test_commit_em_outro_arquivo_depois_do_parecer_para(self):
        for rel in ("bin/x.py", "docs/qa/outro.md", "docs/riscos/x.md", "docs/qa/sub/x.md", "docs/x.md"):
            with self.subTest(rel=rel):
                self.setUp()
                self.apos((rel, "x\n"))
                self.rb6_para("fora de parecer do pedido")

    def test_commit_em_um_parecer_e_noutro_arquivo_no_mesmo_commit_para(self):
        self.git("switch", "-q", "melhoria/x")
        for rel in ("docs/qa/p1.md", "bin/y.py"):
            (self.proj / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.proj / rel).write_text("x\n")
            self.git("add", "-f", rel)
        self.git("commit", "-q", "-m", "docs: misto")
        self.git("push", "-q", "origin", "melhoria/x")
        self.git("switch", "-q", "develop")
        self.rb6_para("fora de parecer do pedido")

    def test_cada_parecer_tem_o_seu_commit_e_o_de_qa_e_o_de_seguranca_tambem_contam(self):
        for pasta, tipo in PASTAS.items():
            with self.subTest(pasta=pasta):
                self.setUp()
                antigo = self.git("rev-parse", "melhoria/x")
                self.apos(("docs/qa/outro.md", "x\n"))
                novo = self.git("rev-parse", "melhoria/x")
                self.pareceres(**{p: parecer_texto(t, commit=(antigo if p == pasta else novo)) for p, t in PASTAS.items()})
                self.rb6_para("fora de parecer do pedido")

    def test_commit_fora_de_parecer_no_meio_de_commits_de_parecer_para(self):  # todos os commits do intervalo contam, não só o último
        self.apos(("docs/qa/p1.md", "x\n"), ("bin/x.py", "y\n"), ("docs/devops/p1.md", "z\n"))
        self.rb6_para("fora de parecer do pedido")

    def test_parecer_apagado_depois_do_parecer_para(self):  # só A e M valem
        self.apos(("docs/devops/p1.md", "x\n"))
        self.git("switch", "-q", "melhoria/x")
        self.git("rm", "-q", "docs/devops/p1.md")
        self.git("commit", "-q", "-m", "docs: apaga")
        self.git("push", "-q", "origin", "melhoria/x")
        self.git("switch", "-q", "develop")
        self.rb6_para("fora de parecer do pedido")

    def test_parecer_de_outro_nome_para(self):  # o nome exato: o do pedido ou o da branch
        self.pareceres(**{p: None for p in PASTAS})
        self.pareceres(nome="outro-nome")
        self.rb6_para("fora de parecer do pedido")

    def test_commit_que_nao_e_ancestral_do_head_para(self):
        self.git("switch", "-q", "--no-track", "-c", "lado", "develop")
        self.git("commit", "-q", "--allow-empty", "-m", "chore: lado")
        lado = self.git("rev-parse", "HEAD")
        self.git("switch", "-q", "develop")
        self.pareceres(**{p: parecer_texto(t, commit=lado) for p, t in PASTAS.items()})
        self.rb6_para("não descende do commit: do parecer")

    def test_commit_inexistente_ou_que_nao_e_commit_para(self):
        for valor in ("0" * 40, self.git("rev-parse", "develop^{tree}")):
            with self.subTest(valor=valor):
                self.setUp()
                self.pareceres(**{p: parecer_texto(t, commit=valor) for p, t in PASTAS.items()})
                self.rb6_para("não descende do commit: do parecer")

    def test_commit_ausente_malformado_ou_repetido_para(self):
        for texto in (parecer_texto("review", commit=None), parecer_texto("review", commit="abc123"), parecer_texto("review", commit="A" * 40),
                      parecer_texto("review", commit=("a" * 40) + " x"),
                      trocar(parecer_texto("review"), "commit: @BASE@\n","commit: @BASE@\ncommit: @BASE@\n")):
            with self.subTest(texto=texto):
                self.setUp()
                self.pareceres(reviews=texto)
                self.rb6_para("não traz commit: de 40 hex único")

    def test_commit_de_merge_no_meio_para(self):
        self.git("switch", "-q", "--no-track", "-c", "lado", "melhoria/x")
        self.git("commit", "-q", "--allow-empty", "-m", "chore: lado")
        self.git("switch", "-q", "melhoria/x")
        self.git("commit", "-q", "--allow-empty", "-m", "chore: x")
        self.git("merge", "-q", "--no-ff", "-m", "merge: lado", "lado")
        self.git("push", "-q", "origin", "melhoria/x")
        self.git("switch", "-q", "develop")
        self.rb6_para("commit de merge")

    def test_modo_do_arquivo_do_parecer_diferente_de_100644_para(self):
        self.git("switch", "-q", "melhoria/x")
        (self.proj / "docs/qa/p1.md").write_text("x\n")
        (self.proj / "docs/qa/p1.md").chmod(0o755)
        self.git("add", "-f", "docs/qa/p1.md")
        self.git("commit", "-q", "-m", "docs: exec")
        self.git("push", "-q", "origin", "melhoria/x")
        self.git("switch", "-q", "develop")
        self.rb6_para("fora de parecer do pedido")

    def git_que_falha(self, marca):
        """Um git à frente no PATH que falha quando a chamada traz `marca` (as demais seguem para o git real)."""
        pasta = self.tmp / "falha"
        pasta.mkdir(exist_ok=True)
        falso = pasta / "git"
        falso.write_text(f'#!/usr/bin/env bash\ncase "$*" in *"{marca}"*) echo "fatal: bad object" >&2; exit 128 ;; esac\nexec "$REAL_GIT_FALSO" "$@"\n', encoding="utf-8")
        falso.chmod(0o755)
        self.env["PATH"] = f"{pasta}:{self.env['PATH']}"

    def test_leitura_dos_commits_que_falha_para_sem_merge(self):  # falha fechada
        self.apos(("docs/qa/p1.md", "x\n"))
        for marca, frase in (("--parents", "não li os commits novos"), ("--no-commit-id", "não li o commit")):
            with self.subTest(marca=marca):
                self.git_que_falha(marca)
                self.rb6_para(frase)

    def test_sem_o_disparo_o_commit_fora_de_parecer_segue_o_caminho_manual(self):
        self.apos(("docs/qa/outro.md", "x\n"))
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(len(self.merges()), 1)


if __name__ == "__main__":
    unittest.main()
