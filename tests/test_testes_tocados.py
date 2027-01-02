"""`bin/forge-testes` (TA-3): teste dirigido na iteração do autor; filtro do pre-push (EST-M8), nunca portão de CI."""
import ast
import contextlib
import functools
import importlib.machinery
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import ligar_git_neutro, remoto_sem_manutencao, sem_manutencao  # noqa: E402
from apoio_copia_forge_check import copiar_forge_check  # noqa: E402
from apoio_sandbox import exigir  # noqa: E402  (ENVIO-DO-SANDBOX: pula só no sandbox fora do CI)
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401  (guarda do .git/config comum)

RAIZ = Path(__file__).resolve().parent.parent
FERRAMENTA = RAIZ / "bin" / "forge-testes"
# sem o `GIT_*` herdado: um hook exporta `GIT_DIR` e `GIT_INDEX_FILE`, e o git do repositório de brinquedo cairia no do clone
AMBIENTE = sem_manutencao({**{k: v for k, v in os.environ.items() if not k.startswith("GIT_")},
                           "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
                           "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                           "GIT_COMMITTER_EMAIL": "t@t"})


def carregar():
    carregador = importlib.machinery.SourceFileLoader("forge_testes", str(FERRAMENTA))
    spec = importlib.util.spec_from_loader("forge_testes", carregador)
    modulo = importlib.util.module_from_spec(spec)
    carregador.exec_module(modulo)
    return modulo


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, env=AMBIENTE, capture_output=True, text=True, check=True).stdout


def na_raiz(f):
    """TESTES-TOCADOS-LENTO-NO-SANDBOX (v049 E1.204): a cópia carregada guarda os textos de tests/ só da árvore real,
    que nenhum teste muda; a raiz de brinquedo, que o teste muda entre dois planos, é relida a cada chamada. Os
    importados são função pura do texto (E14.783)."""
    original = f.textos_dos_testes
    da_raiz = functools.cache(lambda: original(RAIZ))
    f.textos_dos_testes = lambda raiz=Path("."): da_raiz() if Path(raiz) == RAIZ else original(raiz)
    f.importados = functools.cache(f.importados)
    return f


PLANOS_DA_RAIZ = {}  # v049 E1.204: o plano de um caminho na árvore real, um por execução do módulo, entre as classes


def plano_na_raiz(f, caminho):
    """O `planejar([caminho], RAIZ)`, calculado uma vez: a árvore e o script não mudam durante a execução."""
    if caminho not in PLANOS_DA_RAIZ:
        PLANOS_DA_RAIZ[caminho] = f.planejar([caminho], RAIZ)
    return PLANOS_DA_RAIZ[caminho]


def com_oraculos(f, modulos):
    """EXT-1: o oráculo do portão entra em todo plano dirigido; o esperado o soma, sem afrouxar a igualdade."""
    return ("dirigido", sorted(set(modulos) | set(f.oraculos(RAIZ))))


class Mapa(unittest.TestCase):
    """O mapa de caminhos conhecidos e a falha fechada."""

    @classmethod
    def setUpClass(cls):
        cls.f = na_raiz(carregar())

    def plano(self, *caminhos):
        return self.f.planejar(list(caminhos), RAIZ)

    def test_caminhos_conhecidos_rodam_so_os_modulos_do_mapa(self):
        casos = {
            "bin/forge-changelog": ["evals.test_erros_por_papel", "evals.test_regressao_forma", "test_changelog", "test_changelog_guarda",
                                    "test_conferir_release", "test_forge",
                                    "test_indice_forge", "test_pre_push_afetados", "test_predicado_parecer", "test_changelog_contagens",
                                    "test_promover_nome_com_acento"],
            "bin/forge-placar": ["evals.test_placar", "test_forge", "test_indice_forge", "test_json_raso", "test_placar_prometido", "test_provas_arquivadas"],  # 0.43.1, frente I; v0478 E44.1, E110.5
            ".devcontainer/devcontainer.json": ["test_ambiente_recriacao", "test_forge"],  # 0.43.1, frente A; v0478 E119.1: o teste lê o postStart
            "bin/forge-doutor": ["test_atualizar", "test_doutor", "test_doutor_branch_atrasada", "test_doutor_custo", "test_doutor_protecao_gh", "test_doutor_relogio",
                                 "test_forge", "test_medidas_m14b", "test_novo_projeto", "test_qa_doutor_f8", "test_doutor_objetos_vazios"],  # v046 E22.1
            "bin/forge-sugerir": ["test_forge", "test_sugerir"],
            "scripts/ci-local": ["test_ci_local", "test_ci_local_rede_neutra", "test_forge", "test_testes_tocados"],
            "bin/forge": ["test_atualizar", "test_atualizar_tropecos", "test_doutor", "test_forge", "test_novo_projeto", "test_salvar_desfazer", "test_sempre_atual"],  # v047 E2.532
            "bin/forge-upgrade": ["test_atualizar", "test_atualizar_git_neutro", "test_atualizar_grava_git_neutro", "test_doutor", "test_forge", "test_migracao_0_50_5", "test_sempre_atual"],  # v0474: review A1
            "bin/forge-copia": ["test_agentes_copia_por_link", "test_brief_scratchpad_proprio", "test_copia_base_em_uso", "test_copia_conteudo_no_servidor", "test_copia_criacao_desfaz","test_copia_diz_e_confere", "test_copia_ensaio_e_sinal", "test_copia_limpar_corrida", "test_copia_limpar_trava", "test_copia_parada", "test_forge", "test_forge_copia", "test_forge_copia_base", "test_forge_copia_deps", "test_forge_copia_em_uso", "test_forge_copia_branch_padrao", "test_forge_copia_gc", "test_forge_copia_gerados", "test_forge_copia_interrompida", "test_forge_copia_local", "test_forge_copia_nome", "test_forge_copia_rele_status", "test_forge_copia_tmp_pack", "test_forge_copia_unir", "test_forge_copia_unir_deps",
                                "test_forge_copia_limpar_worktree", "test_forge_copia_varrer", "test_forge_copia_worktree_link", "test_forge_copia_worktree_msg",
                                "test_fechar_ensaio_mostra", "test_fechar_limpar_corrida", "test_jarvis_forge_limpeza", "test_salvar_clone_forge_copia"],  # v049 E1.2949: o _limpar_worktree; v049 E1.1405: o test_salvar_clone_forge_copia roda o forge-copia clone
        }
        # v0478 (review A2): todo arquivo do primeiro nível de bin/, hooks/ e scripts/ leva também o teste do índice
        casos = {c: e + (["test_indice_forge"] if c.split("/")[0] in ("bin", "scripts") else []) for c, e in casos.items()}
        for caminho, esperado in casos.items():
            with self.subTest(caminho):
                self.assertEqual(self.plano(caminho), com_oraculos(self.f, esperado))

    def test_forge_dono_roda_quem_roda_os_hooks(self):  # v049 E1.2757 (S1): o hook conformidade carrega o forge_dono
        modo, modulos = self.plano("bin/forge_dono.py")
        self.assertEqual(modo, "dirigido")
        for modulo in sorted(set(self.f.RODAM_OS_HOOKS) | {"test_forge_dono", "test_decisao_a_mao_recusada", "test_forge"}):
            with self.subTest(modulo):
                self.assertIn(modulo, modulos)

    def test_forge_semaforo_roda_quem_o_carrega(self):  # v049 E1.3011: o teste sob carga e os que copiam o módulo com o mutante
        modo, modulos = self.plano("bin/forge_semaforo.py")
        self.assertEqual(modo, "dirigido")
        for modulo in ("test_forge_semaforo", "test_semaforo_carga", "test_semaforo_rodada", "test_mutante_vez_na_pasta",
                       "test_forge_mutante_teto", "test_pre_push_patch", "test_indice_forge", "test_esperar_a_vez_unica",
                       "test_forge_testes", "test_forge_testes_corte_barato", "test_pre_push_afetados", "test_pre_push_parecer_curto",
                       "test_pre_push_link_apoio"):
            with self.subTest(modulo):
                self.assertIn(modulo, modulos)

    def test_forge_check_roda_os_modulos_dele(self):
        modo, modulos = self.plano("bin/forge-check")
        self.assertEqual(modo, "dirigido")
        self.assertIn("test_indice_forge", modulos)  # v0478 (review A2): fora da contagem, que é a dos módulos do forge-check
        # DEFEITO-CONTAGEM-FIXA-FORGE-CHECK (v0478 E18.1): conjunto mínimo em vez da contagem fixa (99), que dava conflito a
        # cada duas branches que somavam módulo ao FORGE_CHECK. Prova o mesmo: todo módulo do FORGE_CHECK e dos evals de forma
        # está no plano (assertIn um a um) e nada além deles, dos oráculos e do teste do índice entra; o piso barra a lista vazia.
        minimo = set(self.f.FORGE_CHECK) | set(self.f.EVALS_DE_FORMA)
        self.assertGreaterEqual(len(minimo), 90)
        for modulo in sorted(minimo):
            with self.subTest(modulo):
                self.assertIn(modulo, modulos)
        extras = set(modulos) - minimo - set(self.f.oraculos(RAIZ)) - {"test_indice_forge"}
        self.assertEqual(sorted(extras), [], "módulo fora do FORGE_CHECK no plano do forge-check")
        for modulo in ("test_hooks_volta_corpus", "test_hooks_volta_lancador", "test_hooks_volta_propriedades",
                       "test_doutor_relogio", "test_erros_no_brief", "test_conferencia_base_dono", "test_anotar", "test_arquivar_historico", "test_isencoes", "test_citacao", "test_medidas_m14b", "test_forge_medidas", "test_medida_cpu", "test_hook_ansi_c", "test_parecer_fora_do_delta"):
            self.assertIn(modulo, modulos)

    def test_modulos_do_forge_check_rodam_os_testes_dele(self):  # FILA-31 F6: bin/forge_provas.py entra com os outros módulos
        esperado = ("dirigido", sorted(set(self.f.FORGE_CHECK) | set(self.f.oraculos(RAIZ)) | {"test_indice_forge"}))
        for caminho in ("bin/forge_governanca.py", "bin/forge_run.py", "bin/forge_meta.py", "bin/forge_provas.py"):
            with self.subTest(caminho):
                self.assertEqual(self.plano(caminho), esperado)

    def test_forge_decisor_roda_tambem_o_teste_da_leitura_do_git(self):  # v049 E1.3928: lê o git pelo bin/forge_controle.py
        esperado = set(self.f.FORGE_CHECK) | set(self.f.oraculos(RAIZ)) | {"test_indice_forge", "test_controle_git_neutro"}
        self.assertEqual(self.plano("bin/forge_decisor.py"), ("dirigido", sorted(esperado)))

    def test_evals_de_forma_rodam_com_a_ferramenta_que_exercitam(self):  # 0.43.1, frentes I e D: módulo em pacote
        for caminho in ("bin/forge-check", "hooks/conformidade.py", "bin/forge-changelog"):
            with self.subTest(caminho):
                modo, modulos = self.plano(caminho)
                self.assertEqual(modo, "dirigido")
                self.assertIn("evals.test_regressao_forma", modulos)
        self.assertTrue(self.f.arquivo_do_modulo("evals.test_placar", RAIZ).is_file())

    def test_modulos_que_rodam_o_forge_doutor_estao_na_regra_dele(self):  # MAPA-FORGE-DOUTOR (v046 E22.1)
        regra = next(destino for padrao, destino in self.f.MAPA if padrao == r"bin/forge-doutor")
        modulos = sorted(RAIZ.glob("tests/test_*doutor*.py"))
        self.assertGreaterEqual(len(modulos), 6)  # a varredura achou os módulos do doutor
        rodam = {p.stem for p in modulos if re.search(r"\bself\.doutor\(|\bDOUTOR\b", p.read_text(encoding="utf-8"))}
        self.assertGreaterEqual(len(rodam), 5)
        self.assertLessEqual(rodam, set(regra))

    def test_os_casos_de_comportamento_rodam_so_o_modulo_deles(self):  # L36
        self.assertEqual(self.plano("tests/comportamento/casos.json"), com_oraculos(self.f, ["test_comportamento"]))

    def test_modulos_da_volta_unica_rodam_onde_o_test_hooks_roda(self):  # HOOKS-CORPUS-RAPIDO
        volta = {"test_hooks_volta_corpus", "test_hooks_volta_lancador", "test_hooks_volta_propriedades"}
        for caminho in ("hooks/doutor.py", "hooks/conformidade.py", "stacks/exemplo/seguranca.md", ".claude-plugin/plugin.json",
                        "bin/forge-check"):
            with self.subTest(caminho):
                modo, modulos = self.plano(caminho)
                self.assertEqual(modo, "dirigido")
                self.assertLessEqual(volta, set(modulos))

    def test_hooks_incluem_hooks_e_catraca(self):
        modo, modulos = self.plano("hooks/conformidade.py")
        self.assertEqual(modo, "dirigido")
        self.assertIn("test_hooks", modulos)
        self.assertIn("test_catraca", modulos)

    def test_conteudo_da_fabrica_roda_test_forge(self):
        for caminho in ("agents/jarvis.md", "skills/kanban-scrum/SKILL.md", "docs/economia-de-tokens.md",
                        "templates/projeto/CLAUDE.md", "stacks/x/pronto.md"):
            with self.subTest(caminho):
                modo, modulos = self.plano(caminho)
                self.assertEqual(modo, "dirigido")
                self.assertIn("test_forge", modulos)

    def test_caminhos_do_forge_publicado_incluem_test_atualizar(self):
        for caminho in ("migrations/0.7.0/migrar", "templates/projeto/CLAUDE.md", ".claude-plugin/plugin.json",
                        "bin/forge-doutor", "bin/forge", "hooks/doutor.py", "bin/forge-upgrade"):
            with self.subTest(caminho):
                modo, modulos = self.plano(caminho)
                self.assertEqual(modo, "dirigido")
                self.assertIn("test_atualizar", modulos)

    def test_stacks_incluem_test_hooks(self):
        modo, modulos = self.plano("stacks/node-react/pesados.json")
        self.assertEqual(modo, "dirigido")
        self.assertIn("test_hooks", modulos)

    # AFETADOS-LOCAIS (no lugar da opção C da M8): o módulo de teste no diff roda ele, quem o importa e quem varre tests/;
    # o apagado segue na suíte completa.
    def test_modulo_de_teste_no_diff_roda_o_plano_dele_e_o_apagado_cai_na_completa(self):
        varrem = {"test_ambiente_git", "test_forge", "test_testes_tocados"}
        for caminho, esperados in (("tests/test_fechar.py", {"test_fechar", "test_fechar_corte"}),  # importado pelos test_fechar_*
                                   ("tests/test_sugerir.py", {"test_sugerir"}), ("tests/test_forge.py", {"test_forge"})):
            with self.subTest(caminho):
                modo, modulos = self.plano(caminho)
                self.assertEqual(modo, "dirigido")
                self.assertLessEqual(esperados | varrem, set(modulos))
        caminho = "tests/test_modulo_novo_que_nao_existe.py"
        self.assertEqual(self.plano(caminho), ("completo", [f"{caminho} sem mapa"]))

    def test_com_a_lista_sem_mapa_o_caminho_vai_para_ela_e_nao_para_a_completa(self):  # FORGE-TESTES-SEM-MAPA
        sem_mapa = []
        modo, modulos = self.f.planejar(["LICENSE", "bin/forge-mutante"], RAIZ, sem_mapa)
        self.assertEqual((modo, sem_mapa), ("dirigido", ["LICENSE"]))
        self.assertIn("test_forge_mutante", modulos)
        self.assertEqual(self.f.planejar(["LICENSE"], RAIZ), ("completo", ["LICENSE sem mapa"]))  # sem a lista, como antes
        apagado = "tests/test_modulo_apagado_que_nao_existe.py"  # AFETADOS-LOCAIS: o apagado segue na completa
        self.assertEqual(self.f.planejar([apagado, "LICENSE"], RAIZ, []), ("completo", [f"{apagado} sem mapa"]))

    def test_com_a_lista_sem_mapa_o_diretorio_pedido_segue_na_completa(self):  # revisao-seguranca f1824d6 A1
        for pasta in ("bin", "tests", "."):
            with self.subTest(pasta):
                sem_mapa = []
                self.assertEqual(self.f.planejar([pasta, "LICENSE"], RAIZ, sem_mapa), ("completo", [f"{pasta} sem mapa"]))
        sem_mapa = []  # a pasta que casa com o mapa segue o plano dela, sem cair na completa
        self.assertEqual((self.f.planejar(["skills/qa-testing"], RAIZ, sem_mapa)[0], sem_mapa), ("dirigido", []))

    def test_com_a_lista_sem_mapa_o_caminho_que_nao_e_arquivo_no_disco_segue_na_completa(self):  # segurança 6d3297c A3
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        raiz = Path(t.name)
        (raiz / "LICENSE").write_text("x\n", encoding="utf-8")
        for pedido in ("tests/evals", "pasta-que-nunca-existiu", "bin/sub-inexistente"):  # apagada ou inexistente
            with self.subTest(pedido):
                sem_mapa = []
                self.assertEqual(self.f.planejar([pedido, "LICENSE"], raiz, sem_mapa), ("completo", [f"{pedido} sem mapa"]))
                self.assertEqual(sem_mapa, [])
        sem_mapa = []  # o arquivo que existe e não tem mapa segue no aviso (FORGE-TESTES-SEM-MAPA)
        self.assertEqual(self.f.planejar(["LICENSE"], raiz, sem_mapa), ("dirigido", []))
        self.assertEqual(sem_mapa, ["LICENSE"])

    def test_com_a_lista_sem_mapa_o_modulo_de_teste_fora_do_discover_segue_na_completa(self):  # M2, com a guarda da A3
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        raiz = Path(t.name)
        (raiz / "LICENSE").write_text("x\n", encoding="utf-8")
        (raiz / "tests" / "sem_pacote").mkdir(parents=True)  # sem __init__.py: o discover não o acha, existe no disco
        modulo = "tests/sem_pacote/test_fora.py"
        (raiz / modulo).write_text("import unittest\n", encoding="utf-8")
        sem_mapa = []
        self.assertEqual(self.f.planejar([modulo, "LICENSE"], raiz, sem_mapa), ("completo", [f"{modulo} sem mapa"]))
        self.assertEqual(sem_mapa, [])

    def test_caminho_sem_mapa_cai_na_completa(self):
        for caminho in ("coisa-nova/x.py", ".githooks/pre-push", "LICENSE",
                        "tests/catraca.py", "tests/fixtures/a.txt", "bin/forge-inexistente"):
            with self.subTest(caminho):
                self.assertEqual(self.plano("bin/forge-sugerir", caminho)[0], "completo")

    def test_workflow_roda_so_os_testes_que_o_leem(self):  # E14.789 (FORGE-TESTES-MAPA-WORKFLOWS)
        for caminho in (".github/workflows/ci.yml", ".github/workflows/catraca.yml"):
            with self.subTest(caminho):
                modo, modulos = self.plano(caminho)
                self.assertEqual(modo, "dirigido")
                self.assertLessEqual({"test_pre_envio_brief", "test_modelos_projeto"}, set(modulos))
                self.assertLess(len(modulos), 80)  # não é a suíte inteira
        self.assertIn("test_ci_workflow", self.plano(".github/workflows/ci.yml")[1])  # quem cita o arquivo
        # E14.819: quem varre .github/workflows sem citar o nome entra no plano de todo workflow mapeado
        self.assertLessEqual({"test_changelog", "test_ci_local", "test_forge", "test_forge_pareceres", "test_suite_partes"},
                             set(self.plano(".github/workflows/ci.yml")[1]))
        self.assertNotIn("test_ci_workflow", self.plano(".github/workflows/diario.yml")[1])  # só quem cita o arquivo
        # E14.924: quem valida o workflow por script (sem citar a pasta) entra no plano de todo workflow
        self.assertIn("test_validar_yaml_workflow", self.plano(".github/workflows/ci.yml")[1])

    def test_workflow_novo_sem_leitor_cai_na_completa(self):  # E14.789: falha fechada
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / "tests").mkdir()
            (Path(t) / "tests" / "test_pre_envio_brief.py").write_text("x = 1\n", encoding="utf-8")
            (Path(t) / "tests" / "test_modelos_projeto.py").write_text("x = 1\n", encoding="utf-8")
            (Path(t) / "tests" / "test_validar_yaml_workflow.py").write_text("x = 1\n", encoding="utf-8")  # E14.924: leitor por script
            (Path(t) / "tests" / "test_um.py").write_text("x = '.github/workflows/lido.yml .github/workflows/lido.txt'\n", encoding="utf-8")
            self.assertEqual(self.f.planejar([".github/workflows/novo.yml"], Path(t)),
                             ("completo", [".github/workflows/novo.yml sem mapa"]))
            self.assertEqual(self.f.planejar([".github/workflows/lido.yml"], Path(t)),
                             ("dirigido", ["test_modelos_projeto", "test_pre_envio_brief", "test_um", "test_validar_yaml_workflow"]))
            self.assertEqual(self.f.planejar([".github/workflows/lido.txt"], Path(t))[0], "completo")  # só .yml/.yaml
            # E14.819: o leitor por varredura (sem citar o nome) entra; o que só varre outra pasta, não
            (Path(t) / "tests" / "test_varre.py").write_text("for p in W.glob('*.yml'): pass  # workflows\n", encoding="utf-8")
            (Path(t) / "tests" / "test_outra.py").write_text("for p in D.glob('*.md'): pass\n", encoding="utf-8")
            self.assertEqual(self.f.planejar([".github/workflows/lido.yml"], Path(t)),
                             ("dirigido", ["test_modelos_projeto", "test_pre_envio_brief", "test_um", "test_validar_yaml_workflow", "test_varre"]))
            (Path(t) / "tests" / "test_modelos_projeto.py").unlink()  # LEEM_OS_JOBS ausente do repositório não entra no plano
            self.assertEqual(self.f.planejar([".github/workflows/lido.yml"], Path(t)),
                             ("dirigido", ["test_pre_envio_brief", "test_um", "test_validar_yaml_workflow", "test_varre"]))
            (Path(t) / "tests" / "test_um.py").unlink()  # só o varredor: nenhum leitor do nome, completa (falha fechada)
            self.assertEqual(self.f.planejar([".github/workflows/lido.yml"], Path(t))[0], "completo")

    def test_config_e_o_proprio_mapa_caem_na_completa(self):
        for caminho in ("tests/config.json", "bin/forge-testes"):
            with self.subTest(caminho):
                self.assertEqual(self.plano("bin/forge-sugerir", caminho)[0], "completo")

    def test_modulo_mapeado_sem_arquivo_cai_na_completa(self):
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / "tests").mkdir()
            self.assertEqual(self.f.planejar(["bin/forge-sugerir"], Path(t))[0], "completo")

    def test_modelos_de_parecer_rodam_os_testes_que_os_leem(self):  # MP-1: devops com o mesmo destino de security
        guardas = {"test_volta_por_delta", "test_modelos_parecer_avisos_2", "test_textos_034"}
        for caminho in ("docs/devops/_modelo.md", "templates/projeto/docs/devops/_modelo.md",
                        "docs/security/_modelo.md", "templates/projeto/docs/security/_modelo.md"):
            with self.subTest(caminho):
                modo, modulos = self.plano(caminho)
                self.assertEqual(modo, "dirigido")
                self.assertLessEqual(guardas, set(modulos))

    def test_promover_e_apoio_seguem_na_completa(self):  # MP-1: adendo 2, ponto 3 (decisão 7 do dono)
        for caminho in ("scripts/promover-homolog.py", "tests/apoio_volta_unica.py"):
            with self.subTest(caminho):
                self.assertEqual(self.plano(caminho), ("completo", [f"{caminho} sem mapa"]))

    def test_todo_modulo_do_mapa_existe(self):
        modulos = {m for _, destino in self.f.MAPA if destino for m in destino}
        self.assertGreaterEqual(len(modulos), 10)
        for m in sorted(modulos):
            with self.subTest(m):
                self.assertTrue(self.f.arquivo_do_modulo(m, RAIZ).is_file())  # `evals.test_x` é tests/evals/test_x.py


class Convencao(unittest.TestCase):
    """O2 (0.44.1): o teste se acha pela convenção de nome (bin/forge-x -> tests/test_forge_x.py, hooks/x.py e scripts/x.py ->
    tests/test_x.py); o MAPA fica só para as exceções, e sem o arquivo do teste o caminho segue na suíte completa."""

    @classmethod
    def setUpClass(cls):
        cls.f = carregar()

    def brinquedo(self, *arquivos):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        raiz = Path(t.name)
        for rel in ("tests/test_forge.py", "tests/test_testes_tocados.py") + arquivos:
            (raiz / rel).parent.mkdir(parents=True, exist_ok=True)
            (raiz / rel).write_text("x = 1\n", encoding="utf-8")
        return raiz

    def test_bin_scripts_e_hooks_pela_convencao(self):
        raiz = self.brinquedo("tests/test_forge_novo.py", "tests/test_coisa_nova.py", "tests/test_gancho.py")
        self.assertEqual(self.f.planejar(["bin/forge-novo"], raiz), ("dirigido", ["test_forge", "test_forge_novo"]))
        self.assertEqual(self.f.planejar(["scripts/coisa-nova.py"], raiz),
                         ("dirigido", ["test_coisa_nova", "test_forge", "test_testes_tocados"]))
        self.assertEqual(self.f.modulos_da_convencao("hooks/gancho.py", raiz), ("test_gancho", "test_forge"))
        self.assertIn("test_forge_novo", self.f.planejar_afetados(["bin/forge-novo"], raiz)[0])

    def test_sem_o_arquivo_do_teste_ou_fora_das_pastas_segue_na_completa(self):
        raiz = self.brinquedo("tests/test_x_y.py")
        for caminho in ("bin/forge-sem-teste", "outra/x_y.py", "bin/sub/forge-x", "scripts/x-y.sh.py"):
            with self.subTest(caminho):
                self.assertEqual(self.f.planejar([caminho], raiz), ("completo", [f"{caminho} sem mapa"]))
        self.assertIsNone(self.f.modulos_da_convencao("scripts/promover-homolog.py", RAIZ))  # decisão 7: exceção à convenção
        for caminho in ("outra/x_y.py", "bin/sub/forge-x"):  # fora das pastas: None, sem levantar
            with self.subTest(caminho):
                try:
                    achado = self.f.modulos_da_convencao(caminho, raiz)
                except AttributeError as e:
                    achado = f"levantou {e}"
                self.assertIsNone(achado)

    def test_o_mapa_nao_repete_o_que_a_convencao_ja_acha(self):  # some o conflito C8: a entrada do mapa vira exceção de verdade
        repetidas = []
        for padrao, destino in self.f.MAPA:
            convencao = self.f.modulos_da_convencao(padrao.replace("\\", ""), RAIZ)
            if convencao is not None and sorted(convencao) == sorted(destino):
                repetidas.append(padrao)
        self.assertEqual(repetidas, [])
        for caminho in ("scripts/arvore-testada.py", "scripts/ci-local", "scripts/conferir-reversao.py"):
            with self.subTest(caminho):
                self.assertFalse(any(re.fullmatch(p, caminho) for p, _ in self.f.MAPA))
                self.assertEqual(self.f.planejar([caminho], RAIZ)[0], "dirigido")

    def test_o_patch_do_pre_push_e_o_comum_dos_hooks_levam_ao_test_pre_push_patch(self):  # v047 E2.567
        for caminho in ("docs/devops/pp1-pre-push.patch", "hooks/_comum.py"):
            with self.subTest(caminho):
                modo, plano = self.f.planejar([caminho], RAIZ)
                self.assertEqual(modo, "dirigido")
                self.assertIn("test_pre_push_patch", plano)


class MapaDosNovos(unittest.TestCase):
    """E14.1 (FORGE-TESTES-MAPA): comando, módulo do bin/ e spec de mutantes novos, sem regra no MAPA nem teste pela
    convenção O2, levam aos testes deles em vez de cair na suíte completa; o que não se resolve segue na completa."""

    SPEC_REAL = ('{"pedido": "varredura-caminho-pessoal", "executor": "unittest", "mutantes": ['
                 '{"id": "P1", "testes": ["tests.test_forge.VerificarContribuicao.test_home_com_ponto_no_nome_falha"]},'
                 '{"id": "P2", "testes": ["tests.evals.test_placar.Placar.test_x"]}]}')

    @classmethod
    def setUpClass(cls):
        cls.f = carregar()

    def brinquedo(self, **arquivos):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        raiz = Path(t.name)
        base = {"tests/test_forge.py": "x = 1\n", "tests/evals/__init__.py": "", "tests/evals/test_placar.py": "x = 1\n",
                "tests/test_forge_mutante.py": "x = 1\n"}
        for rel, texto in {**base, **arquivos}.items():
            (raiz / rel).parent.mkdir(parents=True, exist_ok=True)
            (raiz / rel).write_text(texto, encoding="utf-8")
        return raiz

    def test_comando_novo_leva_ao_teste_dele_ao_test_forge_e_a_quem_o_cita(self):
        raiz = self.brinquedo(**{"tests/test_ritmo.py": "x = 1\n", "tests/test_cita.py": "RAIZ / 'bin/forge-ritmo'\n",
                                 "tests/test_outro.py": "'forge-ritmo-x' 'meu-forge-ritmo' 'forge-ritmox'\n"})
        self.assertEqual(self.f.planejar(["bin/forge-ritmo"], raiz), ("dirigido", ["test_cita", "test_forge", "test_ritmo"]))
        self.assertIn("test_ritmo", self.f.planejar_afetados(["bin/forge-ritmo"], raiz)[0])

    def test_comando_novo_sem_o_teste_dele_segue_na_completa(self):
        raiz = self.brinquedo(**{"tests/test_cita.py": "'bin/forge-ritmo'\n"})
        self.assertEqual(self.f.planejar(["bin/forge-ritmo"], raiz), ("completo", ["bin/forge-ritmo sem mapa"]))

    def test_modulo_novo_do_bin_leva_a_quem_o_importa_e_ao_test_forge(self):
        raiz = self.brinquedo(**{"tests/test_leitor.py": "import forge_fontes\n",
                                 "tests/test_outro.py": "'forge_fontes_x' 'o_forge_fontes'\n"})
        self.assertEqual(self.f.planejar(["bin/forge_fontes.py"], raiz), ("dirigido", ["test_forge", "test_leitor"]))
        self.assertEqual(self.f.planejar(["bin/forge_outro.py"], raiz), ("dirigido", ["test_forge"]))

    def test_spec_nova_leva_aos_modulos_do_campo_testes_e_ao_test_forge_mutante(self):  # que varre toda spec (--todas)
        raiz = self.brinquedo(**{"tests/mutantes/varredura-caminho-pessoal.json": self.SPEC_REAL})
        caminho = "tests/mutantes/varredura-caminho-pessoal.json"
        self.assertEqual(self.f.planejar([caminho], raiz), ("dirigido", ["evals.test_placar", "test_forge", "test_forge_mutante"]))
        self.assertIn("evals.test_placar", self.f.planejar_afetados([caminho], raiz)[0])

    def test_spec_ilegivel_sem_teste_ou_com_teste_de_fora_segue_na_completa(self):
        casos = {"quebrada": "{", "nula": '{"mutantes": null}', "vazia": '{"mutantes": []}',
                 "fora": '{"mutantes": [{"testes": ["test_forge.X.y"]}]}', "numero": '{"mutantes": [{"testes": [1]}]}',
                 "uma-fora": '{"mutantes": [{"testes": ["tests.test_forge.X.y", "outro.test_x"]}]}'}
        raiz = self.brinquedo(**{f"tests/mutantes/{nome}.json": texto for nome, texto in casos.items()})
        for nome in (*casos, "ausente"):
            caminho = f"tests/mutantes/{nome}.json"
            with self.subTest(nome):
                try:
                    plano = self.f.planejar([caminho], raiz)
                except Exception as e:  # noqa: BLE001  levantar é falha do caso, não erro do teste
                    plano = f"levantou {type(e).__name__}"
                self.assertEqual(plano, ("completo", [f"{caminho} sem mapa"]))

    def test_spec_sem_nenhum_teste_declarado_nao_tem_modulo_nenhum(self):
        """v049 E1.2182 (M8): `modulos_da_spec` falha fechada (None, nunca uma tupla vazia) na spec sem mutante ou sem teste."""
        raiz = self.brinquedo(**{"vazia.json": '{"mutantes": []}', "sem-teste.json": '{"mutantes": [{"testes": []}]}',
                                 "boa.json": '{"mutantes": [{"testes": ["tests.test_forge.X.y"]}]}'})
        self.assertEqual([self.f.modulos_da_spec(raiz / n) for n in ("vazia.json", "sem-teste.json")], [None, None])
        self.assertEqual(self.f.modulos_da_spec(raiz / "boa.json"), ("test_forge",))

    def test_o_modulo_comum_do_bin_segue_com_os_testes_do_forge_mutante(self):
        self.assertIn("test_forge_mutante", self.f.planejar(["bin/forge_apoio_testes.py"], RAIZ)[1])


class LeitoresSemLista(unittest.TestCase):
    """v049 E1.1276 (FORGE-TESTES-MAPA-DE-LEITORES-E-NOVOS): o teste novo que lê um arquivo de agents/ ou skills/ entra
    no plano dirigido e no afetado sem lista à mão, e o scripts/promover-homolog.py leva aos testes que o leem."""

    LEITORES = {
        "tests/test_novo_leitor.py": 'from pathlib import Path\nRAIZ = Path(__file__).parent.parent\nA = RAIZ / "agents" / "qa.md"\nN = 1\n',  # N: literal que não é texto
        "tests/test_ler_skill.py": 'def ler(rel):\n    return rel\nB = ler("skills/x/SKILL.md")\n',
        "tests/test_outra_pasta.py": 'C = ("templates", "qa.md", "agents-x")\n',  # tem o nome, mas não o caminho
        "tests/test_quebrado.py": '"qa.md" (\n',  # o ast não lê e cita o nome: entra (na dúvida, o módulo entra)
        "tests/test_quebrado_sem_nome.py": 'def (\n',  # o ast não lê e não cita o nome: fica de fora
        "tests/test_le_docs.py": 'D = RAIZ / "docs" / "qa.md"\n',
        "tests/test_joinpath.py": 'E = RAIZ.joinpath("skills", "x", "SKILL.md")\n',
        "tests/test_partido.py": 'F = {"agents/" + "qa.md": False}\n',  # o nome partido de propósito não lê o arquivo
    }

    @classmethod
    def setUpClass(cls):
        cls.f = carregar()

    def brinquedo(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        raiz = Path(t.name)
        arquivos = {**{f"tests/{m}.py": "x = 1\n" for m in self.f.CONTEUDO}, **self.LEITORES}
        for rel, texto in arquivos.items():
            (raiz / rel).parent.mkdir(parents=True, exist_ok=True)
            (raiz / rel).write_text(texto, encoding="utf-8")
        return raiz

    def test_teste_novo_que_le_agents_ou_skills_entra_no_plano_dirigido_e_no_afetado(self):
        raiz = self.brinquedo()
        for caminho, leitores in (("agents/qa.md", {"test_novo_leitor", "test_quebrado"}),
                                  ("skills/x/SKILL.md", {"test_ler_skill", "test_joinpath"})):
            with self.subTest(caminho):
                self.assertEqual(self.f.planejar([caminho], raiz), ("dirigido", sorted({*self.f.CONTEUDO, *leitores})))
                self.assertLessEqual(leitores, set(self.f.planejar_afetados([caminho], raiz)[0]))

    def test_quem_nao_le_o_caminho_e_o_caminho_fora_das_duas_pastas_nao_mudam(self):
        raiz = self.brinquedo()
        self.assertEqual(self.f.leem_o_caminho("agents/qa.md", raiz), {"test_novo_leitor", "test_quebrado"})
        self.assertEqual(self.f.leem_o_caminho("docs/qa.md", raiz), set())
        self.assertEqual(self.f.planejar(["docs/qa.md"], raiz), ("dirigido", sorted(self.f.CONTEUDO)))

    def test_promover_homolog_leva_aos_testes_que_o_leem_no_plano_afetado(self):  # I-093, sem lista à mão
        leitores = {"test_promover_homolog", "test_qa_lote_l08", "test_reval_delta", "test_fechar"}
        self.assertLessEqual(leitores, set(na_raiz(carregar()).planejar_afetados(["scripts/promover-homolog.py"], RAIZ)[0]))


class QuemImporta(unittest.TestCase):
    """E1.253 (v047, TESTE-RITMO-SEM-MAPA): o hook leva a quem o importa, lido do texto, pelo fecho (hook, apoio e módulo
    de teste que importa outro); o apoio de tests/ no diff segue na suíte completa (decisão 7 do dono)."""

    brinquedo = MapaDosNovos.brinquedo

    @classmethod
    def setUpClass(cls):
        cls.f = na_raiz(carregar())

    def test_hook_leva_a_quem_o_importa_pelo_fecho_no_plano_e_nos_afetados(self):
        raiz = self.brinquedo(**{
            "hooks/agentes.py": "", "hooks/pesado.py": "def f():\n    from agentes import g\n",
            "tests/apoio_a.py": "import pesado\n", "tests/test_um.py": "import agentes  # noqa\n",
            "tests/test_dois.py": "from agentes import f\n", "tests/test_tres.py": "import apoio_a\n",
            "tests/test_filho.py": "import test_tres as base\n", "tests/test_lista.py": "import json, test_um as u\n",
            "tests/test_sub.py": "codigo = 'import sys; import agentes; agentes.f()'\n", "tests/test_hooks.py": "x = 1\n",
            "tests/test_do_lote.py": "from test_hooks import Lote\n",
            "tests/test_outro.py": "import agentes_x\nimport json as agentes\n'agentes'\nreimport agentes\n"})
        (raiz / "hooks" / "pasta.py").mkdir()  # pasta com nome de módulo: não é lida
        esperado = {"test_um", "test_dois", "test_tres", "test_filho", "test_lista", "test_sub"}
        try:
            achados = self.f.quem_importa("hooks/agentes.py", raiz)
        except Exception as e:  # noqa: BLE001  levantar é falha do caso, não erro do teste
            achados = f"levantou {type(e).__name__}"
        self.assertEqual(achados, esperado)
        self.assertEqual(self.f.quem_importa("hooks/agentes.py", raiz, ("test_hooks",)),
                         esperado | {"test_hooks", "test_do_lote"})
        self.assertLessEqual(esperado | {"test_do_lote"}, set(self.f.planejar_afetados(["hooks/agentes.py"], raiz)[0]))

    def test_hooks_que_se_importam_em_ciclo_terminam(self):
        raiz = self.brinquedo(**{"hooks/a.py": "import b\n", "hooks/b.py": "import a\n", "tests/test_um.py": "import b\n"})
        codigo = ("import importlib.machinery as m, importlib.util as u, sys; c = m.SourceFileLoader('f', sys.argv[1]); "
                  "f = u.module_from_spec(u.spec_from_loader('f', c)); c.exec_module(f); "
                  "print(sorted(f.quem_importa('hooks/a.py', __import__('pathlib').Path(sys.argv[2]))))")
        try:  # num processo à parte: o ciclo sem a guarda não termina, e o prazo o derruba
            saida = subprocess.run([sys.executable, "-I", "-c", codigo, str(FERRAMENTA), str(raiz)], env={"PATH": os.defpath},
                                   capture_output=True, text=True, timeout=30)
        except subprocess.TimeoutExpired:
            self.fail("o ciclo entre hooks não terminou")
        self.assertEqual(saida.stdout.strip(), "['test_um']", saida.stderr)

    def test_apoio_de_tests_importado_segue_na_completa(self):  # decisão 7 do dono (M8, opção C)
        raiz = self.brinquedo(**{"tests/apoio_a.py": "x = 1\n", "tests/test_um.py": "import apoio_a\n"})
        self.assertEqual(self.f.quem_importa("tests/apoio_a.py", raiz), set())
        self.assertEqual(self.f.planejar(["tests/apoio_a.py"], raiz), ("completo", ["tests/apoio_a.py sem mapa"]))

    def test_no_repositorio_o_plano_do_hook_traz_todo_teste_que_importa_um_modulo_do_plano(self):
        """A sonda do A2 do review (v047): para cada hook, nenhum tests/test_*.py que importa (pela árvore sintática, não
        pela expressão do script) o hook ou um módulo do plano fica de fora."""
        grafo = {}
        for p in sorted((RAIZ / "tests").glob("test_*.py")):
            nomes = set()
            for no in ast.walk(ast.parse(p.read_text(encoding="utf-8"))):
                if isinstance(no, ast.Import):
                    nomes |= {a.name for a in no.names}
                elif isinstance(no, ast.ImportFrom) and no.module and not no.level:
                    nomes.add(no.module)
            grafo[p.stem] = nomes
        hooks = sorted((RAIZ / "hooks").glob("*.py"))
        self.assertGreaterEqual(len(hooks), 9)
        for hook in hooks:
            with self.subTest(hook.name):
                modo, plano = self.f.planejar([f"hooks/{hook.name}"], RAIZ)
                self.assertEqual(modo, "dirigido")
                alvo = set(plano) | {hook.stem}
                self.assertEqual(sorted(t for t, nomes in grafo.items() if nomes & alvo and t not in plano), [])
        self.assertIn("test_ritmo", self.f.planejar(["hooks/agentes.py"], RAIZ)[1])
        saida = subprocess.run([sys.executable, "-I", str(FERRAMENTA), "--listar", "hooks/agentes.py"], cwd=RAIZ,
                               env={"PATH": os.defpath, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"},
                               capture_output=True, text=True)
        self.assertEqual(saida.returncode, 0, saida.stderr)
        self.assertTrue(saida.stdout.startswith("forge-testes: dirigido ("), saida.stdout)


class MapaCobreOQueOsTestesLeem(unittest.TestCase):
    """Cada arquivo do Forge que um tests/test_*.py lê ou executa tem de levar a esse módulo (o pre-push filtra por isto).

    Formas reconhecidas (ast, não regex): `RAIZ / "a" / "b"`, `RAIZ.joinpath(...)`, uma variável de módulo que guarda
    um caminho (`HOOKS = RAIZ / "hooks"` ou `...parent.parent / "hooks"`) usada como `HOOKS / "x.py"`, e `ler("...")`.
    Quando o módulo monta o caminho com uma variável (`RAIZ / rel`), todo literal do módulo que é um arquivo do
    Forge conta: falha fechada, o mapa tem de ser tão largo quanto o que o teste pode ler."""

    # Este próprio módulo só passa caminhos como texto para `planejar`: não os lê.
    SO_CITA = {"test_testes_tocados"}

    @classmethod
    def setUpClass(cls):
        cls.f = na_raiz(carregar())

    @classmethod
    def partes(cls, no, vars_):
        """Caminho relativo à raiz (tupla) de uma expressão de caminho, ou None; "*" marca a parte dada por variável."""
        if isinstance(no, ast.Constant) and isinstance(no.value, str):
            return tuple(p for p in no.value.split("/") if p)
        if isinstance(no, ast.Name):
            return vars_.get(no.id)
        if isinstance(no, ast.BinOp) and isinstance(no.op, ast.Div):
            esq = cls.partes(no.left, vars_)
            if esq is None:
                return None
            direita = cls.partes(no.right, vars_) if isinstance(no.right, ast.Constant) else None
            return esq + (direita if direita is not None else ("*",))
        if isinstance(no, ast.Call) and isinstance(no.func, ast.Attribute) and no.func.attr == "joinpath":
            base = cls.partes(no.func.value, vars_)
            if base is None:
                return None
            for arg in no.args:
                p = cls.partes(arg, vars_) if isinstance(arg, ast.Constant) else None
                base = base + (p if p is not None else ("*",))
            return base
        if isinstance(no, ast.Attribute) and no.attr == "parent":  # Path(__file__).resolve().parent[.parent]
            dentro = no.value
            if isinstance(dentro, ast.Attribute) and dentro.attr == "parent":
                return () if ast.unparse(dentro.value) in ("Path(__file__).resolve()", "Path(__file__)") else None
            return ("tests",) if ast.unparse(dentro) in ("Path(__file__).resolve()", "Path(__file__)") else None
        return None

    @classmethod
    def variaveis(cls, arvore):
        """Variáveis de módulo que guardam um caminho fixo (tupla relativa à raiz)."""
        vars_ = {"RAIZ": ()}
        for no in arvore.body:
            if isinstance(no, ast.Assign) and len(no.targets) == 1 and isinstance(no.targets[0], ast.Name):
                p = cls.partes(no.value, vars_)
                if p is not None and "*" not in p:
                    vars_.setdefault(no.targets[0].id, p)
        return vars_

    def lidos(self, modulo):
        return self.lidos_do_texto(modulo, (RAIZ / "tests" / f"{modulo}.py").read_text(encoding="utf-8"))

    def lidos_do_texto(self, modulo, texto):
        arvore = ast.parse(texto)
        vars_ = self.variaveis(arvore)
        achados, dinamico = set(), False
        for no in ast.walk(arvore):
            candidato = None
            if isinstance(no, ast.Call) and isinstance(no.func, ast.Name) and no.func.id == "ler":
                if no.args and isinstance(no.args[0], ast.Constant) and isinstance(no.args[0].value, str):
                    candidato = tuple(p for p in no.args[0].value.split("/") if p)
            elif (isinstance(no, ast.BinOp) and isinstance(no.op, ast.Div)) or isinstance(no, ast.Call):
                candidato = self.partes(no, vars_)
            if candidato is None:
                continue
            if "*" in candidato:
                dinamico = True
                candidato = candidato[:candidato.index("*")]
            if candidato and (RAIZ / Path(*candidato)).is_file():
                achados.add("/".join(candidato))
        if dinamico and modulo not in self.SO_CITA:
            for no in ast.walk(arvore):
                if isinstance(no, ast.Constant) and isinstance(no.value, str) and "/" in no.value \
                        and "\n" not in no.value and (RAIZ / no.value).is_file():
                    achados.add(no.value)
        return achados

    def test_todo_arquivo_lido_por_um_modulo_roda_esse_modulo(self):
        modulos = sorted(p.stem for p in (RAIZ / "tests").glob("test_*.py"))
        total = 0
        for modulo in modulos:
            for caminho in sorted(self.lidos(modulo)):
                total += 1
                with self.subTest(modulo=modulo, caminho=caminho):
                    modo, planejados = plano_na_raiz(self.f, caminho)
                    self.assertTrue(modo == "completo" or modulo in planejados, f"{caminho} -> {planejados}")
        self.assertGreaterEqual(total, 40)

    def test_a_conferencia_enxerga_as_formas_de_citar_um_caminho(self):  # LOTE-M8-PREPUSH (seg A1)
        fonte = (
            "from pathlib import Path\n"
            "RAIZ = Path(__file__).resolve().parent.parent\n"
            "HOOKS = Path(__file__).resolve().parent.parent / 'hooks'\n"
            "def ler(rel):\n    return (RAIZ / rel).read_text()\n"
            "a = HOOKS / 'agentes.py'\n"
            "b = ler('hooks/vigia.py')\n"
            "c = RAIZ.joinpath('bin', 'forge-changelog')\n"
            "def f(rel):\n    return RAIZ / rel\n"
            "d = ('docs/regras/R-BRIEF.md',)\n"
        )
        self.assertEqual(self.lidos_do_texto("test_x", fonte),
                         {"hooks/agentes.py", "hooks/vigia.py", "bin/forge-changelog", "docs/regras/R-BRIEF.md"})

    def test_a_familia_dos_testes_que_executam_hooks_e_bin_roda_no_envio_dirigido(self):  # LOTE-M8-PREPUSH (seg A1)
        for caminho, modulo in (("hooks/agentes.py", "test_agentes_hash_brief"), ("hooks/agentes.py", "test_agentes_clone"),
                                ("hooks/_comum.py", "test_agentes_hash_brief"), ("hooks/_comum.py", "test_agentes_clone"),
                                ("hooks/vigia.py", "test_textos_dono_f10"), ("bin/forge-changelog", "test_conferir_release"),
                                ("agents/jarvis.md", "test_clareza")):
            with self.subTest(caminho=caminho, modulo=modulo):
                self.assertIn(modulo, self.f.planejar([caminho], RAIZ)[1])

    def test_manifesto_do_plugin_de_dev_tem_regra_no_mapa_e_nao_cai_na_suite_completa(self):  # FORGE-TESTES-CAMINHOS
        modo, modulos = self.f.planejar(["dev/.claude-plugin/plugin.json"], RAIZ)
        self.assertEqual(modo, "dirigido")
        self.assertEqual(modulos, self.f.planejar([".claude-plugin/plugin.json"], RAIZ)[1])

    def test_conferir_reversao_tem_regra_no_mapa_e_nao_cai_na_suite_completa(self):  # REVERSAO-MAPA (A5)
        self.assertEqual(self.f.planejar(["scripts/conferir-reversao.py"], RAIZ),
                         com_oraculos(self.f, ["test_conferir_reversao", "test_forge", "test_indice_forge", "test_testes_tocados"]))

    def test_forge_mutante_tem_regra_no_mapa_e_nao_cai_na_suite_completa(self):
        self.assertEqual(self.f.planejar(["bin/forge-mutante"], RAIZ), com_oraculos(self.f, ["test_cobertura_por_operando", "test_ferramentas_git_neutro", "test_forge", "test_forge_mutante", "test_forge_mutante_log_branch",
                                                                                     "test_abrir_pr_create_sem_dica", "test_forge_abrir_pr", "test_diario_mutantes_prazo", "test_suite_partes",
                                                                                     "test_forge_mutante_teto", "test_indice_forge", "test_placar_duracao", "test_placar_recusa_folga",
                                                                                     "test_mutante_compilado_velho", "test_mutante_controle_nomeia", "test_mutante_diz_a_verdade", "test_mutante_escape_registrado", "test_mutante_import_da_copia", "test_mutante_leitura_de_teste", "test_mutante_nomes_e_saida", "test_mutante_tres_casos", "test_mutante_vez_na_pasta", "test_prazo_do_git_sem_veredito", "test_pre_push_patch", "test_semaforo_carga", "test_semaforo_rodada"]))


class Execucao(unittest.TestCase):
    """Roda o script de verdade num repositório de brinquedo."""

    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.dir = Path(self._t.name)
        git(self.dir, "init", "-q", "-b", "develop")
        (self.dir / "tests").mkdir()
        (self.dir / "tests" / "test_sugerir.py").write_text(
            "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self):\n        pass\n", encoding="utf-8")
        for modulo in ("test_outro", "test_forge"):
            (self.dir / "tests" / f"{modulo}.py").write_text(
                "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self):\n        pass\n", encoding="utf-8")
        (self.dir / "bin").mkdir()
        (self.dir / "bin" / "forge-sugerir").write_text("x = 1\n", encoding="utf-8")  # o mapa leva a test_forge e test_sugerir
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-qm", "base")
        git(self.dir, "switch", "-q", "-c", "melhoria/x")

    def rodar(self, *args):
        return subprocess.run([sys.executable, str(FERRAMENTA), "--base", "develop", *args], cwd=self.dir,
                              env=AMBIENTE, capture_output=True, text=True)

    def log(self):
        return (self.dir / ".forge" / "run" / "testes.log").read_text(encoding="utf-8")

    def test_dirigido_roda_so_os_modulos_do_mapa_e_anota_o_log(self):
        (self.dir / "bin" / "forge-sugerir").write_text("x = 2\n", encoding="utf-8")
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("dirigido (test_forge, test_sugerir)", r.stdout)
        self.assertNotIn("test_outro", r.stdout)
        linha = self.log().strip().splitlines()[-1]
        for trecho in ("modo=dirigido", "modulos=test_forge,test_sugerir", "duracao=", "saida=0", "Z "):
            self.assertIn(trecho, linha)

    def test_arquivo_novo_nao_versionado_conta(self):
        (self.dir / "tests" / "test_novo.py").write_text("x = 1\n", encoding="utf-8")
        r = self.rodar("--listar")
        self.assertIn("test_novo", r.stdout)  # o teste novo entra no plano (AFETADOS-LOCAIS)
        self.assertNotIn("nada alterado", r.stdout)

    def test_sem_mapa_cai_na_completa_e_o_script_de_outra_copia_nao_a_roda(self):  # MAQ-I9 (C-1)
        (self.dir / "novo.txt").write_text("x\n", encoding="utf-8")
        r = self.rodar()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("suíte completa (novo.txt sem mapa)", r.stdout)
        self.assertFalse((self.dir / ".forge").exists())

    def test_completa_pedida_e_listar_nao_roda_nada(self):
        self.assertEqual(self.rodar("--listar", "--completa").returncode, 0)
        self.assertFalse((self.dir / ".forge").exists())
        self.assertEqual(self.rodar("--completa").returncode, 2)  # MAQ-I9: só pela trava do pre-push da própria cópia
        self.assertFalse((self.dir / ".forge").exists())

    def test_falha_de_teste_devolve_codigo_e_anota(self):
        (self.dir / "tests" / "test_sugerir.py").write_text(
            "import unittest\nclass T(unittest.TestCase):\n    def test_ruim(self):\n        self.fail('x')\n",
            encoding="utf-8")
        r = self.rodar("tests/test_sugerir.py")  # dirigido: o módulo no diff cairia na completa (MAQ-I9)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("saida=1", self.log())

    def test_base_ilegivel_cai_na_completa(self):
        r = subprocess.run([sys.executable, str(FERRAMENTA), "--base", "nao-existe"], cwd=self.dir, env=AMBIENTE,
                           capture_output=True, text=True)
        self.assertIn("suíte completa (não consegui ler o git", r.stdout)

    def test_arquivo_protegido_renomeado_cai_na_completa(self):
        (self.dir / "tests" / "config.json").write_text("{}\n", encoding="utf-8")
        (self.dir / "docs").mkdir()
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-qm", "config")
        git(self.dir, "switch", "-q", "-c", "melhoria/y")
        git(self.dir, "mv", "tests/config.json", "docs/config.json")
        git(self.dir, "commit", "-qm", "move")
        r = subprocess.run([sys.executable, str(FERRAMENTA), "--base", "melhoria/x", "--listar"], cwd=self.dir,
                           env=AMBIENTE, capture_output=True, text=True)
        self.assertIn("suíte completa (tests/config.json altera o mapa ou a configuração)", r.stdout)

    def test_arquivo_mapeado_renomeado_inclui_os_modulos_do_caminho_antigo(self):
        for modulo in ("test_forge_mutante", "test_pre_push_patch", "test_semaforo_rodada", "test_forge_mutante_teto",
                       "test_forge_mutante_log_branch", "test_placar_recusa_folga", "test_cobertura_por_operando",
                       "test_mutante_vez_na_pasta", "test_placar_duracao", "test_semaforo_carga", "test_ferramentas_git_neutro",
                       "test_forge_abrir_pr", "test_abrir_pr_create_sem_dica", "test_diario_mutantes_prazo", "test_suite_partes"):  # o mapa os cita
            (self.dir / "tests" / f"{modulo}.py").write_text("x = 1\n", encoding="utf-8")
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-qm", "bin")
        git(self.dir, "switch", "-q", "-c", "melhoria/z")
        git(self.dir, "mv", "bin/forge-sugerir", "bin/forge-mutante")
        r = subprocess.run([sys.executable, str(FERRAMENTA), "--base", "melhoria/x", "--listar"], cwd=self.dir,
                           env=AMBIENTE, capture_output=True, text=True)
        self.assertIn("dirigido (test_abrir_pr_create_sem_dica, test_cobertura_por_operando, test_diario_mutantes_prazo, test_ferramentas_git_neutro, test_forge, test_forge_abrir_pr, test_forge_mutante, test_forge_mutante_log_branch, test_forge_mutante_teto, test_mutante_vez_na_pasta, "
                      "test_placar_duracao, test_placar_recusa_folga, test_pre_push_patch, test_semaforo_carga, test_semaforo_rodada, test_sugerir, test_suite_partes)", r.stdout)  # test_sugerir vem do caminho antigo

    # FORGE-TESTES-CAMINHOS: classe "a ferramenta recusa a forma de chamada que os briefs mandam usar". Variantes:
    # caminho relativo, absoluto, com `..`, a partir de subpasta, vários, fora do repositório, junto de opção
    # incompatível e caminho começado por `-` (depois de `--`).
    def rodar_com(self, *args, cwd=None):
        return subprocess.run([sys.executable, str(FERRAMENTA), *args], cwd=cwd or self.dir, env=AMBIENTE,
                              capture_output=True, text=True)

    def test_caminhos_dirigem_o_plano_sem_olhar_o_git(self):
        r = self.rodar_com("--listar", "bin/forge-sugerir", "bin/forge-sugerir")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("dirigido (test_forge, test_sugerir)", r.stdout)
        self.assertFalse((self.dir / ".forge").exists())

    # Nome da base, guardado pela catraca; desde a E1.2229 (FORGE-TESTES-SEM-MAPA, decisão do dono de 10/12) o caminho
    # pedido sem mapa avisa e não cai mais na completa.
    def test_caminho_sem_mapa_cai_na_completa_e_o_alterado_no_git_nao_conta(self):
        (self.dir / "novo.txt").write_text("x\n", encoding="utf-8")  # existe no disco: o que não existe vai à completa (A3)
        (self.dir / "tests" / "test_sugerir.py").write_text("x = 1\n", encoding="utf-8")  # alterado, mas não citado
        r = self.rodar_com("--listar", "novo.txt")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("sem teste no mapa: novo.txt", r.stderr)
        self.assertNotIn("suíte completa", r.stdout)
        self.assertNotIn("test_sugerir", r.stdout)

    def test_caminho_absoluto_com_ponto_ponto_e_de_subpasta_valem(self):
        (self.dir / "sub").mkdir()
        absoluto = str(self.dir / "bin" / "forge-sugerir")
        for args, cwd in (((absoluto,), None), (("sub/../bin/forge-sugerir",), None),
                          (("../bin/forge-sugerir",), self.dir / "sub")):
            with self.subTest(args=args, cwd=cwd):
                r = self.rodar_com("--listar", *args, cwd=cwd)
                self.assertIn("dirigido (test_forge, test_sugerir)", r.stdout, r.stdout + r.stderr)

    def test_caminho_fora_do_repositorio_e_recusado(self):
        r = self.rodar_com("--listar", "../fora.py")
        self.assertEqual(r.returncode, 2)
        self.assertIn("fora do repositório", r.stderr)
        self.assertNotIn("dirigido", r.stdout)

    def test_caminhos_nao_combinam_com_completa_nem_com_vermelho(self):
        for opcao in (("--completa",), ("--vermelho", "HEAD")):  # o `--vermelho` consome o argumento seguinte como base
            with self.subTest(opcao):
                r = self.rodar_com(*opcao, "tests/test_sugerir.py")
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("caminhos não combinam", r.stderr)

    def test_caminho_comecado_por_hifen_so_depois_de_dois_hifens(self):
        (self.dir / "-x.py").write_text("x\n", encoding="utf-8")  # existe no disco: o que não existe vai à completa (A3)
        r = self.rodar_com("--listar", "--", "-x.py")
        self.assertIn("sem teste no mapa: -x.py", r.stderr)

    # FORGE-TESTES-SEM-MAPA (v049 E1.2229, decisão do dono de 10/12 18:45: sem mapa não roda a suíte inteira).
    def test_caminho_sem_mapa_avisa_e_roda_so_o_que_os_outros_acham(self):
        (self.dir / "novo.txt").write_text("x\n", encoding="utf-8")  # existe no disco: o que não existe vai à completa (A3)
        r = self.rodar_com("--listar", "novo.txt", "bin/forge-sugerir")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("dirigido (test_forge, test_sugerir)", r.stdout)
        self.assertIn("sem teste no mapa: novo.txt", r.stderr)
        self.assertNotIn("suíte completa", r.stdout)

    def test_so_caminho_sem_mapa_pedido_avisa_e_sai_com_zero_sem_rodar(self):
        (self.dir / "novo.txt").write_text("x\n", encoding="utf-8")  # existe no disco: o que não existe vai à completa (A3)
        r = self.rodar_com("novo.txt")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)  # sem --listar: a completa daria 2 (MAQ-I9)
        self.assertIn("sem teste no mapa: novo.txt", r.stderr)
        self.assertIn("nada a rodar", r.stdout)
        self.assertNotIn("nada alterado", r.stdout)
        self.assertFalse((self.dir / ".forge").exists())

    def test_diff_sem_caminho_pedido_segue_na_completa(self):  # o plano do scripts/conferir-reversao.py, como antes
        (self.dir / "novo.txt").write_text("x\n", encoding="utf-8")
        (self.dir / "bin" / "forge-sugerir").write_text("x = 2\n", encoding="utf-8")
        r = self.rodar("--listar")
        self.assertIn("suíte completa (novo.txt sem mapa)", r.stdout)
        self.assertNotIn("sem teste no mapa", r.stderr)

    # revisao-seguranca f1824d6 A1 (sondas S1 a S3): o diretório pedido segue na completa, como na base 614739fa.
    def test_diretorio_pedido_segue_na_completa(self):
        for pedido, nome in (("bin", "bin"), ("bin/", "bin"), (".", ".")):
            with self.subTest(pedido):
                r = self.rodar_com("--listar", "--", pedido)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertIn(f"suíte completa ({nome} sem mapa)", r.stdout)
                self.assertNotIn("sem teste no mapa", r.stderr)
        r = self.rodar_com("bin")  # S2, sem --listar: a completa daria 2 (MAQ-I9), nunca rc 0 sem teste
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertNotIn("nada a rodar", r.stdout)
        self.assertFalse((self.dir / ".forge").exists())

    # revisao-seguranca 6d3297c A3 (sonda S4): a pasta apagada da árvore e a que nunca existiu, pedidas, seguem na
    # completa, como na base 8790562b; o módulo apagado dentro dela também. Nunca "nada a rodar" com rc 0.
    def test_pasta_apagada_ou_inexistente_pedida_segue_na_completa(self):
        (self.dir / "tests" / "evals").mkdir()
        (self.dir / "tests" / "evals" / "__init__.py").write_text("", encoding="utf-8")
        (self.dir / "tests" / "evals" / "test_erros_por_papel.py").write_text("x = 1\n", encoding="utf-8")
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-qm", "evals")
        shutil.rmtree(self.dir / "tests" / "evals")
        for pedido in ("tests/evals", "tests/evals/", "pasta-que-nunca-existiu", "tests/evals/test_erros_por_papel.py"):
            nome = pedido.rstrip("/")
            with self.subTest(pedido):
                r = self.rodar_com("--listar", "--", pedido)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertIn(f"suíte completa ({nome} sem mapa)", r.stdout)
                self.assertNotIn("sem teste no mapa", r.stderr)
                self.assertNotIn("nada a rodar", r.stdout)
        for pedido in ("tests/evals", "pasta-que-nunca-existiu"):  # sem --listar: a completa daria 2 (MAQ-I9), nunca rc 0
            with self.subTest(sem_listar=pedido):
                r = self.rodar_com(pedido)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertNotIn("nada a rodar", r.stdout)
                self.assertFalse((self.dir / ".forge").exists())

    def test_caminho_com_mapa_nao_avisa(self):
        r = self.rodar_com("--listar", "bin/forge-sugerir")
        self.assertIn("dirigido (test_forge, test_sugerir)", r.stdout)
        self.assertNotIn("sem teste no mapa", r.stderr)

    def test_altera_o_mapa_segue_na_completa_junto_de_caminho_sem_mapa(self):
        (self.dir / "novo.txt").write_text("x\n", encoding="utf-8")  # existe no disco: o que não existe vai à completa (A3)
        for protegido in ("tests/config.json", "bin/forge-testes"):
            for caminhos in ((protegido, "novo.txt"), ("novo.txt", protegido)):
                with self.subTest(caminhos=caminhos):
                    r = self.rodar_com("--listar", *caminhos)
                    self.assertIn(f"suíte completa ({protegido} altera o mapa ou a configuração)", r.stdout)
                    self.assertNotIn("sem teste no mapa", r.stderr)

    def test_nada_alterado_nao_roda(self):
        r = self.rodar()
        self.assertIn("nada alterado", r.stdout)
        self.assertFalse((self.dir / ".forge").exists())


class PlanoAfetados(unittest.TestCase):
    """SUITE-NO-CI: o plano `--afetados` do pre-push, conferido no repositório real. Conservador: nunca menos que o mapa,
    todo módulo que cita o caminho entra e os arquivos de controle levam todo módulo que os exercita."""

    @classmethod
    def setUpClass(cls):
        cls.f = na_raiz(carregar())
        cls.textos = cls.f.textos_dos_testes(RAIZ)

    def plano(self, *caminhos):
        return self.f.planejar_afetados(list(caminhos), RAIZ)

    def citam(self, *agulhas):
        return {m for m, texto in self.textos.items() if any(a in texto for a in agulhas)}

    def test_nunca_menos_que_o_mapa(self):
        rastreados = git(RAIZ, "ls-files").splitlines()
        conferidos = 0
        for padrao, _ in self.f.MAPA:
            for caminho in [c for c in rastreados if re.fullmatch(padrao, c)][:2]:
                modo, mapa = self.f.planejar([caminho], RAIZ)
                if modo != "dirigido":
                    continue
                conferidos += 1
                with self.subTest(caminho):
                    self.assertLessEqual(set(mapa), set(self.plano(caminho)[0]))
        self.assertGreaterEqual(conferidos, 20)

    def test_quem_cita_o_caminho_entra(self):
        for caminho in ("bin/forge-sugerir", "scripts/ci-local", "docs/economia-de-tokens.md"):
            with self.subTest(caminho):
                self.assertLessEqual(self.citam(caminho), set(self.plano(caminho)[0]))

    def test_forge_mutante_leva_os_testes_que_o_rodam_pelo_forge_abrir_pr(self):  # v049 E1.4224: eles não citam o caminho
        planos = {"dirigido": self.f.planejar(["bin/forge-mutante"], RAIZ)[1], "afetados": self.plano("bin/forge-mutante")[0],
                  "corte local": self.f.corte_local(["bin/forge-mutante"], (), RAIZ)}
        for nome, modulos in planos.items():
            for modulo in ("test_forge_abrir_pr", "test_abrir_pr_create_sem_dica"):
                with self.subTest(plano=nome, modulo=modulo):
                    self.assertIn(modulo, modulos)

    def test_arquivos_de_controle_levam_todo_modulo_que_os_exercita(self):
        casos = {"hooks/_comum.py": ("_comum", "hooks/"), "bin/forge-check": ("forge-check", "forge_check"),
                 ".githooks/pre-push": (".githooks", "pre-push", "pre_push"),
                 "scripts/suite-paralela.py": ("suite-paralela", "suite_paralela"), "scripts/suite-partes.py": ("suite-partes",)}
        for caminho, agulhas in casos.items():
            with self.subTest(caminho):
                modulos = set(self.plano(caminho)[0])
                exercitam = self.citam(*agulhas)
                self.assertGreaterEqual(len(exercitam), 2)
                self.assertLessEqual(exercitam, modulos)
        self.assertLessEqual(set(self.f.FORGE_CHECK), set(self.plano("bin/forge-check")[0]))
        self.assertLessEqual({"test_hooks", "test_catraca"} | set(self.f.VOLTA_UNICA), set(self.plano("hooks/_comum.py")[0]))
        self.assertLessEqual({"test_pre_push_afetados", "test_pre_push_trava", "test_pre_push_shellcheck", "test_prepush_so_docs"},
                             set(self.plano(".githooks/pre-push")[0]))
        self.assertLessEqual({"test_suite_paralela", "test_suite_partes"}, set(self.plano("scripts/suite-paralela.py")[0]))
        # 0.45.4: o módulo comum dos dois scripts leva quem roda o forge-testes de verdade (o repositório falso do pre-push)
        self.assertLessEqual({"test_pre_push_afetados", "test_pre_push_parecer_curto", "test_forge_mutante", "test_testes_tocados",
                              "test_folga_anon_kernel", "test_apoio_testes_cgroup"},
                             set(self.plano("bin/forge_apoio_testes.py")[0]))

    def test_modulo_de_teste_roda_ele_quem_o_importa_e_quem_varre_tests(self):
        modulos = set(self.plano("tests/test_fechar.py")[0])
        importam = {m for m, texto in self.textos.items() if "from test_fechar import" in texto or "import test_fechar" in texto}
        self.assertTrue(importam)
        self.assertLessEqual({"test_fechar", "test_testes_tocados", "test_forge"} | importam, modulos)
        self.assertNotIn("test_hooks", modulos)  # não é a suíte inteira

    def test_apoio_de_tests_roda_quem_o_importa(self):
        modulos, notas = self.plano("tests/apoio_volta_unica.py")
        self.assertLessEqual(self.citam("apoio_volta_unica"), set(modulos))
        self.assertTrue(modulos)
        self.assertEqual(notas, [])

    def test_caminho_sem_leitor_vira_nota_e_nao_suite_completa(self):
        caminho = "coisa-" + "nova/" + "ninguem" + "-le.txt"  # montado: o texto deste módulo não pode citá-lo
        modulos, notas = self.plano(caminho)
        self.assertEqual(modulos, [])
        self.assertEqual(notas, [f"{caminho}: nenhum teste o lê; fica para o CI"])

    def test_caminho_sem_mapa_nas_pastas_varridas_leva_test_forge(self):
        self.assertIn("test_forge", self.plano("scripts/script-novo-sem-leitor.py")[0])

    def test_modulo_de_pacote_mudado_roda_ele(self):  # tests/evals/ é pacote: o discover o acha
        modulos = set(self.plano("tests/evals/test_placar.py")[0])
        self.assertIn("evals.test_placar", modulos)
        self.assertIn("evals.test_regressao_forma", self.textos)
        self.assertLessEqual({"evals.test_placar", "test_forge"}, set(self.plano("bin/forge-placar")[0]))

    def test_modulo_do_mapa_sem_arquivo_sai_com_nota(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "tests").mkdir()
            (Path(d) / "tests" / "test_sugerir.py").write_text("x = 1\n", encoding="utf-8")
            modulos, notas = self.f.planejar_afetados(["bin/forge-sugerir"], Path(d))
        self.assertEqual(modulos, ["test_sugerir"])
        self.assertIn("test_forge", notas[0])


class ExecucaoAfetados(Execucao):
    """`--afetados` de verdade: os módulos rodam em paralelo pelo `scripts/suite-partes.py` quando ele existe."""

    def setUp(self):
        super().setUp()
        (self.dir / "scripts").mkdir()
        for origem in ("scripts/suite-paralela.py", "scripts/suite-partes.py", "tests/guarda_git.py", "tests/ambiente_git.py"):
            (self.dir / origem).write_bytes((RAIZ / origem).read_bytes())
        ligar_git_neutro(self.dir)
        (self.dir / ".gitignore").write_text("__pycache__/\n/.forge\n", encoding="utf-8")
        git(self.dir, "switch", "-q", "develop")  # o mecanismo está na base: fora do diff da branch
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-qm", "mecanismo paralelo")
        git(self.dir, "switch", "-q", "-C", "melhoria/x")

    # Os testes herdados de Execucao continuam valendo com os scripts no repositório: o modo padrão não mudou.

    def test_afetados_com_head_na_base_diz_que_nao_rodou_e_por_que(self):  # E1.563 PREPUSH-AFETADOS-NO-OP-SEM-AVISO
        for extra in ((), ("--listar",)):
            with self.subTest(extra=extra):
                r = self.rodar("--afetados", *extra)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                primeira = r.stdout.splitlines()[0]
                self.assertTrue(primeira.startswith("forge-testes: nada a rodar"), primeira)  # contrato do .githooks/pre-push
                self.assertIn("nenhum teste rodou", primeira)
                self.assertIn("nenhum arquivo mudou desde o ancestral comum com develop", primeira)
                self.assertFalse((self.dir / ".forge" / "run" / "testes.log").exists())

    def test_afetados_sem_teste_mapeado_diz_que_nao_rodou_e_por_que(self):  # E1.563
        (self.dir / "novo.txt").write_text("x\n", encoding="utf-8")
        for args in (("--afetados",), ("--afetados", "--", "novo.txt")):
            with self.subTest(args=args):
                r = self.rodar(*args)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertIn("nenhum teste rodou; 1 arquivo(s) mudado(s) e nenhum teste os lê", r.stdout)
                self.assertNotIn("nenhum arquivo mudou", r.stdout)

    def test_afetados_rodam_em_paralelo_e_anotam_o_log(self):
        (self.dir / "bin" / "forge-sugerir").write_text("x = 2\n", encoding="utf-8")
        r = self.rodar("--afetados")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("dirigido (test_forge, test_sugerir)", r.stdout)
        self.assertIn("suite-partes: afetados: 2 testes em 2 módulos", r.stderr)
        self.assertIn("modo=dirigido", self.log())

    def test_afetados_paralelo_reprova_a_falha(self):
        (self.dir / "tests" / "test_sugerir.py").write_text(
            "import unittest\nclass T(unittest.TestCase):\n    def test_ruim(self):\n        self.fail('x')\n", encoding="utf-8")
        r = self.rodar("--afetados")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("FAILED", r.stdout)
        self.assertIn("saida=1", self.log())

    def test_com_k_roda_em_serie(self):
        (self.dir / "bin" / "forge-sugerir").write_text("x = 2\n", encoding="utf-8")
        r = self.rodar("--afetados", "-k", "test_ok")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("suite-partes", r.stderr)

    def test_afetados_nunca_a_completa_e_sem_nada_nao_roda(self):
        (self.dir / "novo.txt").write_text("x\n", encoding="utf-8")
        r = self.rodar("--afetados")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("nada a rodar", r.stdout)
        self.assertIn("novo.txt: nenhum teste o lê; fica para o CI", r.stderr)
        self.assertNotIn("suíte completa", r.stdout)

    def test_afetados_nao_combina_com_completa_nem_vermelho(self):
        for opcao in (("--completa",), ("--vermelho",)):
            with self.subTest(opcao):
                self.assertEqual(self.rodar("--afetados", *opcao).returncode, 2)


VARREDURAS = {"test_ambiente_git.LeituraEstatica", "test_reval_delta.Guarda", "test_forge_mutante.SpecsDoForge",
              "test_forge_mutante.ConferirTodas", "test_testes_tocados.CobreDeclarado"}


class VarredurasNoPlano(unittest.TestCase):
    """AFETADOS-ESCAPAM-VARREDURAS (v049 E1.1990): o diff de teste ou de spec de mutante leva ao plano (e ao corte) as
    classes que varrem tests/ e as specs; só o CI as pegava (PR 1430, 1439, 1445). O diff só de docs/ não as traz."""

    @classmethod
    def setUpClass(cls):
        cls.f = na_raiz(carregar())
        cls.spec = "tests/mutantes/v049-afetados-varreduras.json"  # a spec deste item (sem varrer a pasta)

    def planos(self, caminho):
        return {"--listar": set(plano_na_raiz(self.f, caminho)[1]),
                "--afetados": set(self.f.planejar_afetados([caminho], RAIZ)[0])}

    def test_diff_de_spec_ou_de_teste_traz_as_quatro_varreduras(self):
        for caminho in (self.spec, "tests/test_changelog.py"):
            for opcao, plano in self.planos(caminho).items():
                with self.subTest(caminho=caminho, opcao=opcao):
                    rodam = {v for v in VARREDURAS if v in plano or v.split(".")[0] in plano}  # a classe ou o módulo
                    self.assertEqual(rodam, VARREDURAS, sorted(plano))
                    self.assertFalse({v for v in VARREDURAS & plano if v.split(".")[0] in plano})  # nem os dois
        self.assertIn("test_ambiente_git.LeituraEstatica", self.planos(self.spec)["--listar"])

    def test_diff_so_de_docs_nao_traz_as_varreduras(self):
        for opcao, plano in self.planos("docs/economia-de-tokens.md").items():
            with self.subTest(opcao=opcao):
                self.assertFalse(VARREDURAS & plano)
                self.assertNotIn("test_ambiente_git", plano)

    def test_o_corte_do_plano_grande_mantem_as_varreduras(self):
        plano = set(self.f.corte_local(["tests/test_changelog.py"], (), RAIZ))
        self.assertLessEqual(VARREDURAS, plano)
        self.assertEqual(self.f.contar_testes(["test_reval_delta.Guarda"], RAIZ), 2)  # só os testes da classe


class VarredurasNaExecucao(unittest.TestCase):
    """A classe do plano roda depois dos módulos, no `unittest` (o suite-partes só aceita módulo), e só ela."""

    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.dir = Path(self._t.name)
        git(self.dir, "init", "-q", "-b", "develop")
        (self.dir / "tests").mkdir()
        (self.dir / "scripts").mkdir()
        for origem in ("scripts/suite-paralela.py", "scripts/suite-partes.py", "tests/guarda_git.py", "tests/ambiente_git.py"):
            (self.dir / origem).write_bytes((RAIZ / origem).read_bytes())
        ligar_git_neutro(self.dir)
        (self.dir / ".gitignore").write_text("__pycache__/\n/.forge\n", encoding="utf-8")
        (self.dir / "tests" / "test_sugerir.py").write_text(
            "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self):\n        pass\n", encoding="utf-8")
        (self.dir / "tests" / "test_reval_delta.py").write_text(
            "import unittest\nclass Guarda(unittest.TestCase):\n    def test_v(self):\n        self.fail('varredura')\n"
            "class Outra(unittest.TestCase):\n    def test_o(self):\n        self.fail('outra')\n", encoding="utf-8")
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-qm", "base")
        git(self.dir, "switch", "-q", "-c", "melhoria/x")
        (self.dir / "tests" / "test_sugerir.py").write_text(
            "import unittest\nclass T(unittest.TestCase):\n    def test_ok2(self):\n        pass\n", encoding="utf-8")

    def test_a_classe_roda_depois_dos_modulos_e_reprova(self):
        r = subprocess.run([sys.executable, "-I", str(FERRAMENTA), "--base", "develop", "--afetados"], cwd=self.dir,
                           env=AMBIENTE, capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("dirigido (test_reval_delta.Guarda, test_sugerir)", r.stdout)
        self.assertIn("suite-partes: afetados: 1 testes em 1 módulos", r.stderr)  # o módulo segue em paralelo
        self.assertIn("varredura", r.stdout + r.stderr)
        self.assertNotIn("outra", r.stdout + r.stderr)  # a classe, não o módulo


class NaoEPortao(unittest.TestCase):
    """Decisão do dono: "A, desde que para main rode tudo." O CI e os hooks do Claude não chamam o script; o único
    portão local que o chama é o pre-push (M8, decisões do dono de 2026-10-23 e 2026-10-24: A), que recua para a
    suíte inteira quando o plano não é dirigido."""

    def test_nenhum_portao_cita_o_script(self):
        alvos = [RAIZ / ".github", RAIZ / "hooks", RAIZ / "scripts" / "ci-local", RAIZ / "bin" / "forge-check"]
        arquivos = []
        for alvo in alvos:
            # __pycache__ fica de fora: o .pyc guarda o caminho da worktree, que pode se chamar forge-testes-*
            arquivos += [alvo] if alvo.is_file() else [p for p in alvo.rglob("*")
                                                       if p.is_file() and "__pycache__" not in p.parts]
        self.assertGreaterEqual(len(arquivos), 4)
        for arquivo in arquivos:
            with self.subTest(str(arquivo.relative_to(RAIZ))):
                texto = arquivo.read_text(encoding="utf-8", errors="replace")
                if arquivo == RAIZ / "hooks" / "pesado.py":
                    # Exceção única (maq-a1b-classe, 0.45.1): o pesado não roda o script, só classifica a carga do comando
                    # (R-TETO); o nome entra numa linha só, a constante PELOS_ARGUMENTOS, e nada no hook o executa.
                    linhas = [l for l in texto.splitlines() if "forge-testes" in l]
                    self.assertEqual([l.split(" =", 1)[0] for l in linhas], ["PELOS_ARGUMENTOS"], linhas)
                    continue
                self.assertNotIn("forge-testes", texto)

    # REVERSAO-MAPA (A6): script de aviso chama o forge-testes e não é portão; a lista é fechada. Script novo que o
    # cite sem entrar aqui reprova, e a entrada na lista é a decisão consciente de que ele só avisa.
    # H7 (v0478 E8.1): o índice do Forge só cita o `--listar` no cabeçalho do índice; não roda teste nem decide nada.
    AVISOS = {"scripts/conferir-reversao.py", "scripts/indice-forge.py"}

    def test_so_script_de_aviso_cita_o_script_em_scripts(self):
        citam = set()
        arquivos = [p for p in (RAIZ / "scripts").rglob("*") if p.is_file() and "__pycache__" not in p.parts]
        self.assertGreaterEqual(len(arquivos), 5)
        for arquivo in arquivos:
            if "forge-testes" in arquivo.read_text(encoding="utf-8", errors="replace"):
                citam.add(arquivo.relative_to(RAIZ).as_posix())
        self.assertEqual(citam, self.AVISOS)

    def test_so_o_pre_push_cita_o_script_em_githooks(self):
        citam = {p.relative_to(RAIZ).as_posix() for p in (RAIZ / ".githooks").rglob("*")
                 if p.is_file() and "forge-testes" in p.read_text(encoding="utf-8", errors="replace")}
        self.assertEqual(citam, {".githooks/pre-push"})

    def test_pre_push_recua_para_a_suite_inteira(self):
        self.assertIn("python3 -m unittest discover -s tests",
                      (RAIZ / ".githooks" / "pre-push").read_text(encoding="utf-8"))

    def test_regra_5_cita_o_script_e_a_decisao_do_dono(self):
        texto = (RAIZ / "docs" / "economia-de-tokens.md").read_text(encoding="utf-8")
        self.assertIn("bin/forge-testes", texto)
        self.assertIn("M8", texto)
        self.assertIn("2026-10-24", texto)  # a decisão do dono que substitui a de 2026-10-15
        self.assertNotIn("pre-push, review, QA, CI e o caminho para a main rodam a suíte inteira", texto)
        self.assertIn("CI de todo PR", texto)

    def test_docstring_cita_a_decisao_m8_de_2026_10_24(self):  # COMENTARIOS-PREPUSH
        doc = ast.get_docstring(ast.parse(FERRAMENTA.read_text(encoding="utf-8")))
        self.assertIn("M8", doc)
        self.assertIn("2026-10-24", doc)
        self.assertIn("substitui", doc)

    def test_docstring_nao_manda_review_e_qa_rodarem_a_suite_inteira(self):  # COMENTARIOS-PREPUSH, review A4
        doc = ast.get_docstring(ast.parse(FERRAMENTA.read_text(encoding="utf-8"))).replace("\n", " ")
        self.assertNotIn("Review, QA, o CI do PR", doc)
        self.assertIn("autor e os revisores rodam só os testes do item", doc)
        self.assertIn("a suíte inteira fica no pre-push e no CI", doc)

    def test_log_fica_fora_do_git(self):
        self.assertIn("/.forge", (RAIZ / ".gitignore").read_text(encoding="utf-8").splitlines())


class MapaCobreImportacaoEVarredura(unittest.TestCase):
    """Importação entre testes e varredura de pasta (`glob`, `rglob`, `iterdir`): o módulo de teste no diff leva quem o
    importa e quem varre tests/ ao plano (AFETADOS-LOCAIS, no lugar da opção C da M8, que rodava a suíte inteira)."""

    @classmethod
    def setUpClass(cls):
        # E14.783: um plano por caminho relia e reanalisava tests/ inteiro (a parte 1/5 do CI passou do teto de 15 min);
        # a árvore não muda durante a classe, e os dois são funções puras dela: a cópia carregada aqui guarda o resultado
        cls.f = na_raiz(carregar())
        cls.testes = sorted(p.stem for p in (RAIZ / "tests").glob("test_*.py"))

    def importados(self, texto):
        """Módulos de teste importados por nome (`import`, `from ... import`, `import_module` com literal)."""
        achados = set()
        for no in ast.walk(ast.parse(texto)):
            if isinstance(no, ast.Import):
                nomes = [a.name for a in no.names]
            elif isinstance(no, ast.ImportFrom) and not no.level:
                nomes = [no.module or ""]
            elif isinstance(no, ast.Call) and getattr(no.func, "attr", "") == "import_module" and no.args \
                    and isinstance(no.args[0], ast.Constant):
                nomes = [str(no.args[0].value).split(".")[-1]]
            else:
                continue
            achados.update(n for n in nomes if re.fullmatch(r"test_[a-z0-9_]+", n))
        return achados

    def varridos(self, texto):
        """Arquivos do Forge que um `glob`, `rglob` ou `iterdir` sobre caminho conhecido alcança, e a pasta varrida."""
        arvore = ast.parse(texto)
        vars_ = MapaCobreOQueOsTestesLeem.variaveis(arvore)
        achados, pastas = set(), set()
        for no in ast.walk(arvore):
            if not (isinstance(no, ast.Call) and isinstance(no.func, ast.Attribute)
                    and no.func.attr in ("glob", "rglob", "iterdir")):
                continue
            base = MapaCobreOQueOsTestesLeem.partes(no.func.value, vars_)
            if base is None or "*" in base or not (RAIZ / Path(*base)).is_dir():
                continue
            pasta = RAIZ / Path(*base)
            casados = pasta.iterdir() if no.func.attr == "iterdir" else getattr(pasta, no.func.attr)(getattr(no.args[0], "value", "*"))
            pastas.add("/".join(base))
            achados.update(c.relative_to(RAIZ).as_posix() for c in casados if c.is_file() and "__pycache__" not in c.parts)
        return achados, pastas

    def cobre(self, caminho, modulo):
        modo, planejados = plano_na_raiz(self.f, caminho)  # o plano do módulo de teste lê tests/ inteiro: um por caminho
        return modo == "completo" or modulo in planejados

    def test_todo_teste_importado_por_outro_leva_quem_importa_a_suite_inteira_ou_ao_plano(self):  # critério C.1
        arestas = 0
        for modulo in self.testes:
            importados = self.importados((RAIZ / "tests" / f"{modulo}.py").read_text(encoding="utf-8"))
            for importado in sorted(importados & set(self.testes)):
                arestas += 1
                with self.subTest(modulo=modulo, importado=importado):
                    self.assertTrue(self.cobre(f"tests/{importado}.py", modulo))
        self.assertGreaterEqual(arestas, 31)  # as 31 linhas de `import`/`from` entre testes na varredura da segurança

    def test_todo_teste_rodado_pelo_nome_leva_quem_o_roda_ao_plano(self):  # A2 do review (v048 E14.375)
        """`python -m unittest test_x.Classe.test_y` num subprocesso: o literal que começa pelo nome de outro módulo de
        teste seguido de ponto leva quem o escreve ao plano desse módulo (o test_fechar_tmp ao do test_fechar_pr_numero)."""
        rodados = 0
        for modulo in self.testes:
            for no in ast.walk(ast.parse((RAIZ / "tests" / f"{modulo}.py").read_text(encoding="utf-8"))):
                achado = isinstance(no, ast.Constant) and isinstance(no.value, str) \
                    and re.match(r"(?:tests\.)?(test_[a-z0-9_]+)\.[A-Z]", no.value)
                if not achado or achado[1] == modulo or achado[1] not in self.testes:
                    continue
                rodados += 1
                with self.subTest(modulo=modulo, rodado=achado[1]):
                    self.assertTrue(self.cobre(f"tests/{achado[1]}.py", modulo))
        self.assertGreaterEqual(rodados, 1)  # o LACOS do test_fechar_tmp

    def test_toda_varredura_de_pasta_conhecida_leva_o_modulo_a_suite_inteira_ou_ao_plano(self):  # critério C.2
        total, varrem_tests = 0, set()
        for modulo in self.testes:
            achados, pastas = self.varridos((RAIZ / "tests" / f"{modulo}.py").read_text(encoding="utf-8"))
            if "tests" in pastas:
                varrem_tests.add(modulo)
            for caminho in sorted(achados):
                total += 1
                with self.subTest(modulo=modulo, caminho=caminho):
                    self.assertTrue(self.cobre(caminho, modulo))
        self.assertGreaterEqual(total, 1000)
        # quem varre `tests/` entra no plano de todo módulo de teste que muda (C.1 e `Mapa`, AFETADOS-LOCAIS)
        self.assertLessEqual({"test_ambiente_git", "test_testes_tocados", "test_forge"}, varrem_tests)


class MapaDoForgeCheck(unittest.TestCase):
    """O mapa de `bin/forge-check` lista todo módulo que importa ou executa o script (FORGE-TESTES-MAPA)."""

    # CITA-BIN-BARRA (v0478 E18.1): também `BIN / "forge-check"`, a constante da pasta bin/ dividida pelo nome do script
    CITA = re.compile(r'bin/forge-check|"bin"\s*[,/]\s*"forge-check"|joinpath\("bin",\s*"forge-check"\)'
                      r'|\bBIN\s*/\s*["\']forge-check["\']')
    IMPORTA = re.compile(r"^\s*(?:from|import)\s+(test_[a-z0-9_]+)\b", re.M)
    IMPORTA_APOIO = re.compile(r"^\s*(?:from|import)\s+(apoio_[a-z0-9_]+)\b", re.M)

    def modulos_que_usam(self):
        textos = {p.stem: p.read_text(encoding="utf-8") for p in (RAIZ / "tests").glob("test_*.py")}
        apoios = {p.stem: p.read_text(encoding="utf-8") for p in (RAIZ / "tests").glob("apoio_*.py")}
        # `tests/apoio_*.py` importado por um módulo de teste conta como parte dele: o que o apoio cita ou importa de
        # `test_*` vale para quem o importa (HOOKS-CORPUS-RAPIDO: os `test_hooks_volta_*` rodam o script pelo apoio).
        for modulo, texto in textos.items():
            for apoio in self.IMPORTA_APOIO.findall(texto):
                textos[modulo] += "\n" + apoios.get(apoio, "")
        usam = {m for m, t in textos.items() if self.CITA.search(t)}
        usam.discard("test_doutor")  # só grava um `bin/forge-check` falso na semente; não executa o real
        usam.discard("test_hook_estado")  # só grava um `bin/forge-check` falso na cópia do plugin; não executa o real
        usam.add("test_catraca")  # carrega o script por `catraca.forge_check()`, sem citar o caminho
        mudou = True
        while mudou:  # quem importa um módulo que usa o script também o executa
            mudou = False
            for m, t in textos.items():
                if m not in usam and usam & set(self.IMPORTA.findall(t)):
                    usam.add(m)
                    mudou = True
        return usam

    def test_mapa_lista_todo_modulo_que_usa_o_forge_check(self):
        usam = {m for m in self.modulos_que_usam() if not m.startswith("test_oraculo_")}  # EXT-1: entram por oraculos()
        self.assertGreaterEqual(len(usam), 8)
        listados = set(carregar().FORGE_CHECK)
        self.assertEqual(sorted(usam - listados), [], "faltam no mapa FORGE_CHECK")
        self.assertEqual(sorted(listados - usam), [], "sobram no mapa FORGE_CHECK")

    def test_cita_reconhece_as_formas_do_caminho_do_script(self):  # CITA-BIN-BARRA (v0478 E18.1)
        for texto in ('BIN / "forge-check"', "BIN/'forge-check'", 'RAIZ / "bin/forge-check"', 'RAIZ / "bin" / "forge-check"',
                      'RAIZ.joinpath("bin", "forge-check")'):
            with self.subTest(texto):
                self.assertTrue(self.CITA.search(texto))
        for texto in ('BIN / "forge-changelog"', 'SBIN / "forge-check"', 'BIN / "forge_check.py"'):
            with self.subTest(texto):
                self.assertIsNone(self.CITA.search(texto))

    def test_erros_no_brief_roda_quando_so_o_forge_check_muda(self):
        modo, modulos = carregar().planejar(["bin/forge-check"], RAIZ)
        self.assertEqual(modo, "dirigido")
        self.assertIn("test_erros_no_brief", modulos)


class CobreDeclarado(unittest.TestCase):
    """v052 E900.93: a declaração `COBRE` de cada módulo de teste é bem formada e só cita arquivo que existe, escrito como o
    git o lista; o caminho errado não casaria com nada e o módulo sairia do plano em silêncio."""

    def erros(self, f, raiz):
        achados = []
        for modulo, caminhos in f.cobre_declarado(f.textos_dos_testes(raiz)).items():
            achados += [f"{modulo}: COBRE malformado; use COBRE = (\"bin/x\",), uma vez, no nível do módulo"] if caminhos is None else []
            achados += [f"{modulo}: {c} não é arquivo do repositório, escrito a partir da raiz" for c in sorted(caminhos or ())
                        if c != os.path.normpath(c) or c.startswith(("/", "../")) or not (raiz / c).is_file()]
        return achados

    def test_toda_declaracao_do_repositorio_aponta_para_arquivo_que_existe(self):
        f = carregar()
        self.assertGreaterEqual(len(f.textos_dos_testes(RAIZ)), 90)
        self.assertEqual(self.erros(f, RAIZ), [])

    def test_a_conferencia_acusa_o_malformado_e_o_caminho_errado(self):
        with tempfile.TemporaryDirectory() as t:
            raiz = Path(t) / "copia"
            (raiz / "tests").mkdir(parents=True)
            (raiz / "bin").mkdir()
            for arquivo in (raiz / "bin" / "x", raiz.parent / "fora"):
                arquivo.touch()
            errados = ["../fora", "./bin/x", str(raiz / "bin" / "x"), "bin", "bin/ausente"]
            (raiz / "tests" / "test_certo.py").write_text('COBRE = ("bin/x",)\n', encoding="utf-8")
            (raiz / "tests" / "test_errado.py").write_text(f"COBRE = {tuple(errados)!r}\n", encoding="utf-8")
            (raiz / "tests" / "test_torto.py").write_text('COBRE = "bin/x"\n', encoding="utf-8")
            self.assertEqual(self.erros(carregar(), raiz),
                             [*(f"test_errado: {c} não é arquivo do repositório, escrito a partir da raiz" for c in sorted(errados)),
                              'test_torto: COBRE malformado; use COBRE = ("bin/x",), uma vez, no nível do módulo'])


class Oraculos(unittest.TestCase):
    """EXT-1: o teste-oráculo do portão (`tests/test_oraculo_<pedido>.py`) entra em todo plano dirigido; nome fora do
    padrão, link ou pasta faz o `forge-testes` falhar, nunca sumir do plano (C-5); o oráculo não se pula (C-4)."""
    TRIVIAL = "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self):\n        pass\n"
    PULA = re.compile(r"\bskip(If|Unless)?\b|SkipTest|expectedFailure")

    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.dir = Path(self._t.name)
        (self.dir / "tests").mkdir()
        self.f = carregar()

    def gravar(self, nome, texto=TRIVIAL):
        alvo = self.dir / "tests" / nome
        alvo.parent.mkdir(parents=True, exist_ok=True)  # módulo de pacote (evals/test_x.py)
        alvo.write_text(texto, encoding="utf-8")

    def test_oraculo_entra_no_plano_sem_mudar_a_contagem(self):
        self.gravar("test_oraculo_x.py")
        for p in [*(RAIZ / "hooks").glob("*.py"), *(RAIZ / "tests").glob("*.py")]:  # o fecho de imports do hook (E1.278)
            if not p.name.startswith("test_"):
                (self.dir / p.parent.name).mkdir(exist_ok=True)
                (self.dir / p.parent.name / p.name).write_text(p.read_text(encoding="utf-8"), encoding="utf-8")
        for caminho in ("bin/forge-check", "hooks/conformidade.py"):
            with self.subTest(caminho):
                _, real = self.f.planejar([caminho], RAIZ)
                for m in real:
                    self.gravar(m.replace(".", "/") + ".py", self.f.arquivo_do_modulo(m, RAIZ).read_text(encoding="utf-8"))
                modo, modulos = self.f.planejar([caminho], self.dir)
                self.assertEqual(modo, "dirigido")
                self.assertIn("test_oraculo_x", modulos)
                self.assertEqual(sorted(set(modulos) - {"test_oraculo_x"}), sorted(set(real) - {"test_oraculo_x"}))
        self.assertEqual(self.f.planejar([], self.dir), ("dirigido", []), "nada alterado, nada a rodar")

    def test_nome_fora_do_padrao_link_ou_pasta_falha(self):
        alvo = self.dir / "fora.py"
        alvo.write_text(self.TRIVIAL, encoding="utf-8")
        casos = {"maiuscula": lambda: self.gravar("test_oraculo_X.py"), "ponto": lambda: self.gravar("test_oraculo_a.b.py"),
                 "link": lambda: (self.dir / "tests" / "test_oraculo_l.py").symlink_to(alvo),
                 "pasta": lambda: (self.dir / "tests" / "test_oraculo_p.py").mkdir()}
        for nome, criar in casos.items():
            with self.subTest(nome):
                for p in (self.dir / "tests").glob("test_oraculo_*"):
                    p.rmdir() if p.is_dir() and not p.is_symlink() else p.unlink()
                criar()
                with self.assertRaises(ValueError):
                    self.f.oraculos(self.dir)

    def test_forge_testes_sai_com_erro_e_o_nome_saneado(self):
        git(self.dir, "init", "-q", "-b", "develop")
        self.gravar("test_oraculo_a\x1b.py")
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-qm", "base")
        r = subprocess.run([sys.executable, str(FERRAMENTA), "--base", "develop", "--listar"], cwd=self.dir, env=AMBIENTE,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("test_oraculo_a\\x1b.py", r.stderr)
        self.assertNotIn("\x1b", r.stderr)

    def test_oraculo_do_repositorio_nao_se_pula(self):
        self.assertTrue(self.PULA.search("@unittest.skipIf(True, 'x')") and self.PULA.search("@unittest.expectedFailure"))
        for p in sorted((RAIZ / "tests").glob("test_oraculo_*.py")):
            with self.subTest(p.name):
                self.assertIsNone(self.PULA.search(p.read_text(encoding="utf-8")), "oráculo sem skip nem expectedFailure (C-4)")


class ClassificacaoDoVermelho(unittest.TestCase):
    """A classe de cada teste vem do resultado por teste (falha × erro), nunca do código de saída do processo."""

    @classmethod
    def setUpClass(cls):
        cls.f = carregar()

    def classe(self, h, b, mudou=False, removidos=()):
        def entrada(res, tipo=None, nome=None):
            return {"id": "tests.m.T.t", "res": res, "tipo": tipo, "nome": nome}
        return self.f.classificar(entrada(*h), None if b is None else entrada(*b), mudou, set(removidos))

    def test_falha_por_asserção_na_base_e_prova(self):
        self.assertEqual(self.classe(("ok",), ("falha", "AssertionError")), "prova (asserção)")

    def test_api_ausente_e_prova(self):
        for tipo in ("AttributeError", "NameError", "ImportError"):
            with self.subTest(tipo):
                self.assertEqual(self.classe(("ok",), ("erro", tipo)), "prova (API ausente)")

    def test_modulo_que_a_diff_cria_e_api_ausente(self):
        self.assertEqual(self.classe(("ok",), ("erro", "ModuleNotFoundError", "pacote.apoio"), removidos=["apoio"]),
                         "prova (API ausente)")

    def test_erro_de_carga_na_base_e_sem_veredito_e_nunca_vermelho(self):  # CA-4 e VERMELHO-ERRO-NA-BASE
        for b in (("erro", "ModuleNotFoundError", "nao_existe"), ("erro", "SyntaxError"), ("erro", "IndentationError")):
            with self.subTest(b):
                self.assertEqual(self.classe(("ok",), b, removidos=["apoio"]), "sem veredito")

    def test_excecao_do_proprio_teste_na_base_e_prova(self):  # VERMELHO-ERRO-NA-BASE (E14.701)
        for tipo in ("ValueError", "KeyError", "TypeError", "OSError"):
            with self.subTest(tipo):
                self.assertEqual(self.classe(("ok",), ("erro", tipo)), "prova (exceção)")

    def test_excecao_herdada_do_modulo_ou_do_setup_segue_sem_veredito(self):  # VERMELHO-ERRO-NA-BASE (E14.701)
        for chave in ("tests.m", "setUpClass (tests.m.T)", "setUpModule (tests.m)"):
            with self.subTest(chave):
                erro = {"id": chave, "res": "erro", "tipo": "ValueError", "nome": None}
                b = self.f.da_base({chave: erro}, "tests.m.T.t")
                self.assertEqual(self.f.classificar({"id": "tests.m.T.t", "res": "ok"}, b, False, set()), "sem veredito")

    def test_passa_nos_dois_nao_prova(self):
        self.assertEqual(self.classe(("ok",), ("ok",)), "não prova (passa na base)")

    def test_cai_no_head_e_passa_na_base_e_regressao(self):
        self.assertEqual(self.classe(("falha", "AssertionError"), ("ok",)), "regressão")

    def test_divida_so_vale_com_modulo_sem_mudanca_e_falha_por_asserção_na_base(self):  # CA-6 e CA-7
        falha = ("falha", "AssertionError")
        self.assertEqual(self.classe(falha, falha, mudou=False), "dívida pré-existente")
        self.assertEqual(self.classe(falha, falha, mudou=True), self.f.ENTREGA)
        self.assertEqual(self.classe(falha, ("erro", "ImportError"), mudou=False), self.f.ENTREGA)
        self.assertEqual(self.classe(falha, None), self.f.ENTREGA)

    def test_sem_registro_na_base_e_sem_veredito(self):
        self.assertEqual(self.classe(("ok",), None), "sem veredito")

    def test_erro_de_setup_da_classe_na_base_vale_para_os_testes_da_classe(self):  # A3 do review
        erro = {"id": "setUpClass (tests.m.T)", "res": "erro", "tipo": "FileNotFoundError", "nome": "novo"}
        self.assertIs(self.f.da_base({erro["id"]: erro}, "tests.m.T.test_a"), erro)
        outra = {"id": "setUpClass (tests.m.U)", "res": "erro", "tipo": "ValueError", "nome": None}
        self.assertIsNone(self.f.da_base({outra["id"]: outra}, "tests.m.T.test_a"))

    def test_erro_de_setup_do_modulo_na_base_vale_para_os_testes_do_modulo(self):  # A3 do review
        erro = {"id": "setUpModule (tests.m)", "res": "erro", "tipo": "ImportError", "nome": None}
        self.assertIs(self.f.da_base({erro["id"]: erro}, "tests.m.T.test_a"), erro)

    def test_entrada_herdada_de_teste_que_ja_existia_na_base_vira_herdada_e_nao_prova(self):  # A1 do review e da segurança
        erro = {"id": "setUpModule (tests.m)", "res": "erro", "tipo": "ImportError", "nome": "novo"}
        b = self.f.da_base({erro["id"]: erro}, "tests.m.T.test_a", {"T.test_a"})
        self.assertTrue(b["herdada"])
        self.assertEqual(self.classe(("ok",), (b["res"], b["tipo"], b["nome"]), removidos=["novo"]), "prova (API ausente)")
        self.assertEqual(self.f.classificar({"res": "ok"}, b, False, {"novo"}), "não prova (herdada da base)")
        self.assertIs(self.f.da_base({erro["id"]: erro}, "tests.m.T.test_b", {"T.test_a"}), erro)

    def test_base_ilegivel_do_modulo_nao_da_prova_herdada(self):
        erro = {"id": "setUpModule (tests.m)", "res": "erro", "tipo": "ImportError", "nome": "novo"}
        self.assertTrue(self.f.da_base({erro["id"]: erro}, "tests.m.T.test_a", self.f.TodosExistiam())["herdada"])

    def test_a_entrada_do_proprio_teste_vence_a_do_setup(self):
        proprio = {"id": "tests.m.T.test_a", "res": "ok", "tipo": None, "nome": None}
        erro = {"id": "setUpClass (tests.m.T)", "res": "erro", "tipo": "ImportError", "nome": None}
        self.assertIs(self.f.da_base({proprio["id"]: proprio, erro["id"]: erro}, proprio["id"]), proprio)

    def test_arquivo_que_o_diff_cria_e_o_setup_nao_achou_na_base_e_api_ausente(self):  # A3 do review
        erro = ("erro", "FileNotFoundError", "novo.txt")
        self.assertEqual(self.classe(("ok",), erro, removidos=["novo"]), "prova (API ausente)")
        do_setup = {"id": "setUpClass (tests.m.T)", "res": "erro", "tipo": "FileNotFoundError", "nome": "novo.txt"}
        b = self.f.da_base({do_setup["id"]: do_setup}, "tests.m.T.t")
        self.assertEqual(self.f.classificar({"id": "tests.m.T.t", "res": "ok"}, b, False, {"outro"}), "sem veredito")


class Vermelho(unittest.TestCase):
    """`--vermelho BASE` num repositório de brinquedo: duas cópias em $TMPDIR, a árvore real intacta."""

    LIB = "def dobro(x):\n    return x\n"
    BASE_TESTE = ("import unittest\nimport lib\n\n\nclass T(unittest.TestCase):\n"
                  "    def test_um(self):\n        self.assertEqual(lib.dobro(0), 0)\n")

    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.dir = Path(self._t.name) / "repo"
        self.tmp = Path(self._t.name) / "tmp"
        self.dir.mkdir()
        self.tmp.mkdir()
        git(self.dir, "init", "-q", "-b", "develop")
        self.gravar("lib.py", self.LIB)
        self.gravar("tests/test_lib.py", self.BASE_TESTE)
        self.gravar(".gitignore", ".forge\n")
        self.salvar("base")
        git(self.dir, "switch", "-q", "-c", "melhoria/x")

    def gravar(self, nome, texto):
        alvo = self.dir / nome
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(texto, encoding="utf-8")

    def salvar(self, mensagem):
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-qm", mensagem)

    def metodo(self, nome, corpo):
        return f"\n    def {nome}(self):\n        {corpo}\n"

    def env(self, **extra):
        return {**AMBIENTE, "TMPDIR": str(self.tmp), **extra}

    def rodar(self, *args, **extra):
        return subprocess.run([sys.executable, str(FERRAMENTA), *args], cwd=self.dir, env=self.env(**extra),
                              capture_output=True, text=True)

    def vermelho(self, *args, **extra):
        return self.rodar("--vermelho", "develop", *args, **extra)

    def corrigir_lib(self):
        self.gravar("lib.py", "def dobro(x):\n    return x * 2\n")

    TRIVIAL = "import unittest\n\n\nclass T(unittest.TestCase):\n    def test_ok(self):\n        pass\n"

    def com_modulos_do_mapa(self):
        """Base do vermelho: `bin/forge-sugerir` (o mapa leva a test_forge e test_sugerir) e test_outro (fora do mapa)."""
        self.gravar("bin/forge-sugerir", "x = 1\n")
        for modulo in ("test_forge", "test_sugerir", "test_outro"):
            self.gravar(f"tests/{modulo}.py", self.TRIVIAL)
        self.salvar("apoio")

    def modulos_do_vermelho(self, r):
        linhas = [l for l in r.stdout.splitlines() if l.startswith("vermelho: base=")]
        self.assertTrue(linhas, f"sem a linha do plano (rc={r.returncode}):\n{r.stdout}{r.stderr}")
        linha = linhas[0]
        return linha.split("módulos=")[1].split(" ")[0].split(","), linha

    # M8, opção C (critério de fim, item 4): o `--vermelho` sem `--modulos` não manda módulo de teste ao `planejar`.
    def test_vermelho_usa_o_modulo_de_teste_do_diff_mais_o_plano_dos_outros_caminhos(self):
        self.com_modulos_do_mapa()
        self.gravar("bin/forge-sugerir", "x = 2\n")
        self.gravar("tests/test_sugerir.py", self.TRIVIAL + "# mudou\n")
        self.gravar("tests/test_outro.py", self.TRIVIAL + "# mudou\n")
        self.salvar("muda")
        r = self.rodar("--vermelho", "HEAD~1")
        modulos, linha = self.modulos_do_vermelho(r)
        self.assertEqual(modulos, ["test_forge", "test_outro", "test_sugerir"], r.stdout + r.stderr)
        self.assertNotIn("restrito", linha)

    # VERMELHO-COM-PROGRESSO (v0478 E18.1): o teto e uma linha por módulo no stderr; os módulos de teste do diff primeiro.
    def test_vermelho_escreve_progresso_com_o_teto_e_os_modulos_do_diff_primeiro(self):
        self.com_modulos_do_mapa()
        self.gravar("bin/forge-sugerir", "x = 2\n")
        self.gravar("tests/test_sugerir.py", self.TRIVIAL + "# mudou\n")
        self.salvar("muda")
        r = self.rodar("--vermelho", "HEAD~1", "--prazo", "30")
        progresso = [l for l in r.stderr.splitlines() if l.startswith("vermelho: ")]
        self.assertEqual(progresso[0], "vermelho: 2 módulos em duas cópias, em série; prazo de 30 s por módulo e cópia "
                                       "(teto 120 s)", r.stderr)
        self.assertRegex(progresso[1], r"^vermelho: \[1/2\] test_sugerir H \d+\.\d s, B \d+\.\d s; \d+ s no total$")
        self.assertRegex(progresso[2], r"^vermelho: \[2/2\] test_forge H ")
        self.assertEqual(len(progresso), 3, r.stderr)
        modulos, _ = self.modulos_do_vermelho(r)
        self.assertEqual(modulos, ["test_forge", "test_sugerir"])  # a linha da saída segue em ordem alfabética

    # VERMELHO-FILTRO: os dados de teste do diff (a spec de mutantes de todo item) não levam à suíte completa.
    def test_vermelho_com_spec_e_fixture_no_diff_roda_so_o_plano_do_mapa(self):
        self.com_modulos_do_mapa()
        self.gravar("bin/forge-sugerir", "x = 2\n")
        self.gravar("tests/mutantes/x.json", "{}\n")
        self.gravar("tests/fixtures/y.txt", "y\n")
        self.salvar("muda")
        r = self.rodar("--vermelho", "HEAD~1")
        modulos, _ = self.modulos_do_vermelho(r)
        self.assertEqual(modulos, ["test_forge", "test_sugerir"], r.stdout + r.stderr)
        self.assertNotIn("o mapa não sabe", r.stdout)

    def test_vermelho_com_caminho_sem_mapa_avisa_e_roda_a_suite_completa(self):
        self.com_modulos_do_mapa()
        self.gravar("lib.py", "def dobro(x):\n    return x\n# mudou\n")
        self.gravar("tests/mutantes/x.json", "{}\n")
        self.salvar("muda")
        r = self.rodar("--vermelho", "HEAD~1")
        modulos, _ = self.modulos_do_vermelho(r)
        self.assertEqual(modulos, ["test_forge", "test_lib", "test_outro", "test_sugerir"], r.stdout + r.stderr)
        self.assertIn("vermelho: o mapa não sabe (lib.py sem mapa); suíte completa.", r.stdout)

    def test_vermelho_com_config_no_diff_segue_na_suite_completa(self):
        self.com_modulos_do_mapa()
        self.gravar("bin/forge-sugerir", "x = 2\n")
        self.gravar("tests/config.json", "{}\n")
        self.salvar("muda")
        r = self.rodar("--vermelho", "HEAD~1")
        modulos, _ = self.modulos_do_vermelho(r)
        self.assertEqual(modulos, ["test_forge", "test_lib", "test_outro", "test_sugerir"], r.stdout + r.stderr)
        self.assertIn("tests/config.json altera o mapa", r.stdout)

    def test_vermelho_com_modulos_ignora_o_mapa_e_nao_avisa(self):
        self.com_modulos_do_mapa()
        self.gravar("lib.py", "def dobro(x):\n    return x\n# mudou\n")
        self.salvar("muda")
        r = self.rodar("--vermelho", "HEAD~1", "--modulos", "test_outro")
        modulos, linha = self.modulos_do_vermelho(r)
        self.assertEqual(modulos, ["test_outro"], r.stdout + r.stderr)
        self.assertIn("(restrito por --modulos)", linha)
        self.assertNotIn("o mapa não sabe", r.stdout)

    def test_vermelho_aceita_o_modulo_pelo_nome_com_o_pacote(self):  # FORGE-TESTES-MODULOS-NOME
        """`tests.test_outro` (a forma do `unittest`) dá o mesmo plano que `test_outro`; outra grafia segue rc 2, sem cópia."""
        self.com_modulos_do_mapa()
        self.gravar("lib.py", "def dobro(x):\n    return x\n# mudou\n")
        self.salvar("muda")
        curto = self.modulos_do_vermelho(self.rodar("--vermelho", "HEAD~1", "--modulos", "test_outro"))
        r = self.rodar("--vermelho", "HEAD~1", "--modulos", "tests.test_outro,test_lib")
        self.assertIn("vermelho: base=", r.stdout, r.stderr)
        self.assertEqual(self.modulos_do_vermelho(r)[0], ["test_outro", "test_lib"], r.stdout + r.stderr)
        r = self.rodar("--vermelho", "HEAD~1", "--modulos", "tests.test_outro")
        self.assertEqual(self.modulos_do_vermelho(r), curto, r.stdout + r.stderr)
        for grafia in ("tests.tests.test_outro", "tests.", "test_a,,test_b", "tests.test_a;b",
                       "Tests.test_outro", "tests.test_outro.py"):
            with self.subTest(grafia):
                r = self.rodar("--vermelho", "HEAD~1", "--modulos", grafia)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("test_<nome> ou tests.test_<nome>", r.stderr)
                self.assertEqual(list(self.tmp.iterdir()), [])

    def com_teste_em_pacote(self):
        """Base com `tests/evals/test_novo.py` (pacote); o diff corrige `lib.py` e acrescenta o teste que o prova."""
        self.gravar("tests/evals/__init__.py", "")
        self.gravar("tests/evals/test_novo.py", self.BASE_TESTE)
        self.salvar("pacote")
        self.corrigir_lib()
        self.gravar("tests/evals/test_novo.py", self.BASE_TESTE.replace("lib.dobro(0), 0", "lib.dobro(2), 4"))
        self.gravar("tests/evals/test_novo.py", (self.dir / "tests/evals/test_novo.py").read_text(encoding="utf-8")
                    + self.metodo("test_dois", "self.assertTrue(True)"))
        self.salvar("corrige")

    def test_vermelho_sem_modulos_roda_o_modulo_de_pacote_do_diff(self):  # VERMELHO-TESTS-EVALS
        self.com_teste_em_pacote()
        r = self.rodar("--vermelho", "HEAD~1")
        self.assertIn("evals.test_novo", self.modulos_do_vermelho(r)[0], r.stdout + r.stderr)

    def test_vermelho_aceita_modulo_de_pacote_e_caminho_com_o_mesmo_veredito(self):  # VERMELHO-TESTS-EVALS
        """`evals.test_novo` e `tests/evals/test_novo.py` dão o veredito por teste (prova) que o módulo da raiz daria."""
        self.com_teste_em_pacote()
        for forma in ("evals.test_novo", "tests.evals.test_novo", "tests/evals/test_novo.py"):
            with self.subTest(forma):
                r = self.rodar("--vermelho", "HEAD~1", "--modulos", forma)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertEqual(self.modulos_do_vermelho(r)[0], ["evals.test_novo"], r.stdout)
                self.assertIn("tests.evals.test_novo.T.test_um · H=ok · B=falha · prova (asserção)", r.stdout)
                self.assertIn("tests.evals.test_novo.T.test_dois · H=ok · B=ok · não prova (passa na base)", r.stdout)
        revertidos = [l for l in r.stdout.splitlines() if l.startswith("revertidos à base:")]
        self.assertEqual(len(revertidos), 1, r.stdout + r.stderr)
        self.assertNotIn("tests/evals/test_novo.py", revertidos[0])

    def com_duas_classes(self):
        """Base com as classes T e U em tests/test_lib.py; o diff corrige `lib.py` e acrescenta a classe N, nova."""
        base = self.BASE_TESTE + self.metodo("test_dois", "self.assertTrue(True)") + "\n\nclass U(unittest.TestCase):\n    def test_u(self):\n        self.assertEqual(lib.dobro(0), 0)\n"
        self.gravar("tests/test_lib.py", base)
        self.salvar("duas")
        self.corrigir_lib()
        self.gravar("tests/test_lib.py", base.replace("lib.dobro(0), 0", "lib.dobro(2), 4")
                    + "\n\nclass N(unittest.TestCase):\n    def test_n(self):\n        self.assertEqual(lib.dobro(3), 6)\n")
        self.salvar("corrige")

    def test_vermelho_por_classe_roda_so_a_classe_pedida_e_da_o_veredito_dela(self):  # VERMELHO-POR-CLASSE
        """`test_lib.T` e `tests.test_lib.U` rodam só aquela classe; `test_lib.N` (nova no diff) prova pela asserção."""
        self.com_duas_classes()
        for forma, ident, classe in (("test_lib.T", "T.test_um", "prova (asserção)"),
                                     ("tests.test_lib.U", "U.test_u", "prova (asserção)"),
                                     ("test_lib.N", "N.test_n", "prova (asserção)")):
            with self.subTest(forma):
                r = self.rodar("--vermelho", "HEAD~1", "--modulos", forma)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertIn(f"tests.test_lib.{ident} · ", r.stdout)
                self.assertIn(classe, r.stdout)
                # só os testes da classe pedida; os que passam na base aparecem porque o módulo está no diff
                self.assertEqual(r.stdout.count(" · H="), 2 if forma == "test_lib.T" else 1, r.stdout)
                self.assertEqual(self.modulos_do_vermelho(r)[0], [forma.removeprefix("tests.")])
        r = self.rodar("--vermelho", "HEAD~1", "--modulos", "test_lib.Inexistente")
        self.assertNotEqual(r.returncode, 0, r.stdout)  # classe que nem o HEAD tem: sem teste, sem prova
        r = self.rodar("--vermelho", "HEAD~1", "--modulos", "test_semmodulo.T")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("módulo sem arquivo em tests/: test_semmodulo.T", r.stderr)

    def test_vermelho_por_classe_trata_a_classe_do_modulo_do_diff_como_mudada(self):  # VERMELHO-POR-CLASSE
        """Teste que cai no HEAD e na base, em módulo que o diff mudou, é falha da entrega (e não dívida pré-existente)."""
        quebrado = "\n\nclass V(unittest.TestCase):\n    def test_v(self):\n        self.assertEqual(1, 2)\n"
        self.gravar("tests/test_lib.py", self.BASE_TESTE + quebrado)
        self.salvar("quebrado")
        self.gravar("tests/test_lib.py", self.BASE_TESTE + quebrado + "# mudou\n")
        self.salvar("muda")
        r = self.rodar("--vermelho", "HEAD~1", "--modulos", "test_lib.V")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("tests.test_lib.V.test_v · H=falha · B=falha · falha da entrega", r.stdout)

    def test_vermelho_por_classe_aceita_modulo_de_pacote(self):  # VERMELHO-POR-CLASSE, VERMELHO-TESTS-EVALS
        self.com_teste_em_pacote()
        r = self.rodar("--vermelho", "HEAD~1", "--modulos", "evals.test_novo.T")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("tests.evals.test_novo.T.test_um · H=ok · B=falha · prova (asserção)", r.stdout)

    def test_vermelho_por_classe_marca_herdada_o_teste_que_a_base_ja_tinha(self):  # VERMELHO-POR-CLASSE
        self.gravar("tests/test_novo.py", "import unittest\nimport lib\n\n\nclass T(unittest.TestCase):\n"
                    "    @classmethod\n    def setUpClass(cls):\n        cls.v = lib.ALVO\n\n"
                    "    def test_um(self):\n        self.assertTrue(self.v)\n")
        self.salvar("modulo")
        self.gravar("lib.py", self.LIB + "ALVO = 1\n")
        self.salvar("alvo")
        r = self.rodar("--vermelho", "HEAD~1", "--modulos", "test_novo.T")
        self.assertIn("tests.test_novo.T.test_um · H=ok · B=erro · não prova (herdada da base)", r.stdout, r.stdout + r.stderr)

    def test_vermelho_de_modulo_de_pacote_marca_herdada_o_teste_que_a_base_ja_tinha(self):  # VERMELHO-TESTS-EVALS
        self.gravar("tests/evals/__init__.py", "")
        self.gravar("tests/evals/test_novo.py", "import unittest\nimport lib\n\n\nclass T(unittest.TestCase):\n"
                    "    @classmethod\n    def setUpClass(cls):\n        cls.v = lib.ALVO\n\n"
                    "    def test_um(self):\n        self.assertTrue(self.v)\n")
        self.salvar("pacote")
        self.gravar("lib.py", self.LIB + "ALVO = 1\n")
        self.salvar("alvo")
        r = self.rodar("--vermelho", "HEAD~1", "--modulos", "evals.test_novo")
        self.assertIn("tests.evals.test_novo.T.test_um · H=ok · B=erro · não prova (herdada da base)", r.stdout,
                      r.stdout + r.stderr)

    def test_vermelho_recusa_modulo_de_pacote_sem_arquivo_e_grafia_torta(self):  # VERMELHO-TESTS-EVALS
        self.com_teste_em_pacote()
        r = self.rodar("--vermelho", "HEAD~1", "--modulos", "evals.test_falta")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("módulo sem arquivo em tests/: evals.test_falta", r.stderr)
        r = self.rodar("--vermelho", "HEAD~1", "--modulos", "xtests.test_novo")  # pacote que não existe: sem arquivo
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        for grafia in ("evals.novo", "tests/evals/novo.py", "evals/test_novo", "Evals.test_novo"):
            with self.subTest(grafia):
                r = self.rodar("--vermelho", "HEAD~1", "--modulos", grafia)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("test_<nome> ou tests.test_<nome>", r.stderr)

    def test_vermelho_aceita_o_caminho_de_teste_da_raiz(self):  # VERMELHO-TESTS-EVALS
        self.com_modulos_do_mapa()
        self.gravar("lib.py", "def dobro(x):\n    return x\n# mudou\n")
        self.salvar("muda")
        r = self.rodar("--vermelho", "HEAD~1", "--modulos", "tests/test_outro.py")
        self.assertEqual(self.modulos_do_vermelho(r)[0], ["test_outro"], r.stdout + r.stderr)

    def test_vermelho_com_modulo_de_teste_apagado_no_diff_nao_o_roda(self):
        self.com_modulos_do_mapa()
        (self.dir / "tests" / "test_outro.py").unlink()
        self.gravar("bin/forge-sugerir", "x = 2\n")
        self.salvar("apaga")
        r = self.rodar("--vermelho", "HEAD~1")
        modulos, _ = self.modulos_do_vermelho(r)
        self.assertEqual(modulos, ["test_forge", "test_sugerir"], r.stdout + r.stderr)
        self.assertNotIn("sem veredito", r.stdout)

    def test_producao_mudada_e_teste_novo_que_a_cobre_e_prova_por_asserção(self):  # lib.py sem mapa: todos os módulos
        self.corrigir_lib()
        self.gravar("tests/test_lib.py", self.BASE_TESTE + self.metodo("test_dobro", "self.assertEqual(lib.dobro(2), 4)"))
        self.salvar("corrige")
        antes = git(self.dir, "status", "--porcelain")
        r = self.vermelho()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("vermelho: base=", r.stdout)
        self.assertIn("revertidos à base: lib.py", r.stdout)
        self.assertIn("tests.test_lib.T.test_dobro · H=ok · B=falha · prova (asserção)", r.stdout)
        self.assertEqual(git(self.dir, "status", "--porcelain"), antes)
        self.assertEqual(list(self.tmp.iterdir()), [], "sobrou cópia em $TMPDIR")
        self.assertIn("modo=vermelho", (self.dir / ".forge" / "run" / "testes.log").read_text(encoding="utf-8"))

    def test_teste_que_chama_funcao_que_a_base_nao_tem_e_prova_de_api_ausente(self):
        self.gravar("lib.py", self.LIB + "\n\ndef triplo(x):\n    return x * 3\n")
        self.gravar("tests/test_lib.py", self.BASE_TESTE + self.metodo("test_triplo", "self.assertEqual(lib.triplo(2), 6)"))
        self.salvar("triplo")
        r = self.vermelho()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("B=erro · prova (API ausente)", r.stdout)

    def test_teste_novo_que_cai_na_base_por_excecao_e_prova(self):  # VERMELHO-ERRO-NA-BASE (E14.701)
        self.gravar("lib.py", self.LIB + "\n\ndef ler(t):\n    return int(t)\n")
        self.salvar("ler sem guarda")
        git(self.dir, "branch", "-q", "-f", "develop", "HEAD")
        self.gravar("lib.py", self.LIB + "\n\ndef ler(t):\n    return int(t) if t.isdigit() else None\n")
        self.gravar("tests/test_lib.py", self.BASE_TESTE + self.metodo("test_ler", "self.assertIsNone(lib.ler('x'))"))
        self.salvar("guarda")
        r = self.vermelho()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("tests.test_lib.T.test_ler · H=ok · B=erro · prova (exceção)", r.stdout)
        self.assertNotIn("sem veredito", r.stdout)

    def test_teste_novo_que_nao_carrega_na_base_segue_sem_veredito(self):  # VERMELHO-ERRO-NA-BASE (E14.701)
        self.gravar("apoio.py", "VALOR = (\n")  # sintaxe quebrada na base: o import do teste é erro de carga
        self.salvar("apoio quebrado")
        git(self.dir, "branch", "-q", "-f", "develop", "HEAD")
        self.gravar("apoio.py", "VALOR = 1\n")
        self.gravar("tests/test_apoio.py", "import unittest\n\n\nclass T(unittest.TestCase):\n"
                    "    def test_um(self):\n        import apoio\n        self.assertEqual(apoio.VALOR, 1)\n")
        self.salvar("apoio")
        r = self.vermelho()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("tests.test_apoio.T.test_um · H=ok · B=erro · sem veredito", r.stdout)

    def test_arquivo_de_apoio_de_tests_e_producao_e_volta_a_base(self):  # CA-3
        self.gravar("tests/apoio.py", "VALOR = 1\n")
        self.gravar("tests/test_lib.py", "import os\n" + self.BASE_TESTE + self.metodo("test_apoio", "import sys; sys.path.insert(0, os.path.dirname(__file__)); import apoio; self.assertEqual(apoio.VALOR, 1)"))
        self.salvar("apoio")
        r = self.vermelho()
        self.assertIn("revertidos à base: tests/apoio.py", r.stdout)
        self.assertIn("mantidos no HEAD: tests/test_lib.py", r.stdout)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("prova (API ausente)", r.stdout)

    def test_setup_da_classe_que_carrega_o_arquivo_novo_prova_e_nao_vira_sem_veredito(self):  # A3 do review
        self.gravar("novo.py", "VALOR = 1\n")
        self.gravar("tests/test_novo.py", "import unittest\nfrom pathlib import Path\n\n\nclass T(unittest.TestCase):\n"
                    "    @classmethod\n    def setUpClass(cls):\n        cls.texto = Path('novo.py').read_text()\n\n"
                    "    def test_um(self):\n        self.assertIn('VALOR', self.texto)\n\n"
                    "    def test_dois(self):\n        self.assertTrue(self.texto)\n")
        self.salvar("novo")
        r = self.vermelho()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("tests.test_novo.T.test_um · H=ok · B=erro · prova (API ausente)", r.stdout)
        self.assertIn("tests.test_novo.T.test_dois · H=ok · B=erro · prova (API ausente)", r.stdout)
        self.assertNotIn("sem veredito", r.stdout)

    def test_setup_do_modulo_que_importa_o_arquivo_novo_prova_e_nao_vira_sem_veredito(self):  # A3 do review
        self.gravar("novo.py", "VALOR = 1\n")
        self.gravar("tests/test_novo.py", "import unittest\n\n\ndef setUpModule():\n    global novo\n    import novo\n\n\n"
                    "class T(unittest.TestCase):\n    def test_um(self):\n        self.assertEqual(novo.VALOR, 1)\n")
        self.salvar("novo")
        r = self.vermelho()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("tests.test_novo.T.test_um · H=ok · B=erro · prova (API ausente)", r.stdout)

    def test_modulo_que_importa_o_arquivo_novo_no_topo_prova_e_nao_vira_sem_veredito(self):  # R3 da segurança
        self.gravar("novo.py", "VALOR = 1\n")
        self.gravar("tests/test_novo.py", "import unittest\n\nimport novo\n\n\nclass T(unittest.TestCase):\n"
                    "    def test_um(self):\n        self.assertEqual(novo.VALOR, 1)\n")
        self.salvar("novo")
        r = self.vermelho()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("tests.test_novo.T.test_um · H=ok · B=erro · prova (API ausente)", r.stdout)
        self.assertNotIn("sem veredito", r.stdout)

    def modulo_existente_com_entrada_nova(self, antes, depois=""):
        """Entrega que cria `novo.py` e só acrescenta ao módulo que já existia na base uma entrada que o importa."""
        self.gravar("novo.py", "VALOR = 1\n")
        self.gravar("tests/test_lib.py", antes + self.BASE_TESTE + depois)
        self.salvar("so entrada")
        return self.vermelho()

    def confere_sem_prova_herdada(self, r):
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("tests.test_lib.T.test_um · H=ok · B=erro · não prova (herdada da base)", r.stdout)
        self.assertNotIn("prova (API ausente)", r.stdout)
        self.assertNotIn("sem veredito", r.stdout)

    def test_import_novo_no_topo_de_modulo_existente_sem_teste_novo_sai_1(self):  # A1 do review e da segurança
        self.confere_sem_prova_herdada(self.modulo_existente_com_entrada_nova("import novo  # noqa: F401\n"))

    def test_setup_da_classe_novo_em_modulo_existente_sem_teste_novo_sai_1(self):  # A1 do review e da segurança
        self.gravar("novo.py", "VALOR = 1\n")
        self.gravar("tests/test_lib.py", self.BASE_TESTE.replace(
            "    def test_um", "    @classmethod\n    def setUpClass(cls):\n        import novo  # noqa: F401\n\n    def test_um"))
        self.salvar("so setup")
        self.confere_sem_prova_herdada(self.vermelho())

    def test_setup_do_modulo_novo_em_modulo_existente_sem_teste_novo_sai_1(self):  # A1 do review e da segurança
        self.confere_sem_prova_herdada(self.modulo_existente_com_entrada_nova(
            "def setUpModule():\n    import novo  # noqa: F401\n\n\n"))

    def test_teste_novo_ao_lado_do_existente_prova_e_o_existente_continua_neutro(self):
        r = self.modulo_existente_com_entrada_nova(
            "import novo\n", self.metodo("test_novo", "self.assertEqual(novo.VALOR, 1)"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("tests.test_lib.T.test_novo · H=ok · B=erro · prova (API ausente)", r.stdout)
        self.assertIn("tests.test_lib.T.test_um · H=ok · B=erro · não prova (herdada da base)", r.stdout)

    def test_setup_da_classe_que_falha_por_outro_motivo_nao_vira_vermelho(self):  # a ampliação tem o alvo do diff
        self.gravar("novo.py", "VALOR = 1\n")
        self.gravar("tests/test_novo.py", "import unittest\nfrom pathlib import Path\n\n\nclass T(unittest.TestCase):\n"
                    "    @classmethod\n    def setUpClass(cls):\n        cls.texto = Path('faltando.txt').read_text()\n\n"
                    "    def test_um(self):\n        self.assertTrue(True)\n")
        self.salvar("novo")
        r = self.vermelho()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertNotIn("prova (API ausente)", r.stdout)

    def test_teste_mudado_que_passa_na_base_nao_prova_e_sai_1(self):
        self.gravar("tests/test_lib.py", self.BASE_TESTE + self.metodo("test_novo", "self.assertTrue(True)"))
        self.salvar("so teste")
        r = self.vermelho("--modulos", "test_lib")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("não prova (passa na base)", r.stdout)
        self.assertIn("nenhum teste prova a mudança", r.stdout)
        self.assertIn("(restrito por --modulos)", r.stdout)

    def test_teste_sem_mudanca_que_cai_no_head_e_regressao(self):
        self.gravar("lib.py", "def dobro(x):\n    return 2\n")
        self.salvar("quebra")
        r = self.vermelho()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("H=falha · B=ok · regressão", r.stdout)

    def test_teste_sem_mudanca_que_ja_caia_na_base_e_divida_e_continua_bloqueando(self):  # CA-7
        self.gravar("tests/test_lib.py", self.BASE_TESTE + self.metodo("test_ruim", "self.assertEqual(lib.dobro(1), 5)"))
        self.salvar("divida")
        git(self.dir, "switch", "-q", "-c", "melhoria/y")
        self.gravar("lib.py", self.LIB + "\n\ndef outro():\n    return 0\n")
        self.salvar("outro")
        r = self.rodar("--vermelho", "melhoria/x")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("dívida pré-existente", r.stdout)
        self.assertIn("há teste que falha no HEAD", r.stdout)

    def test_teste_alterado_que_falha_na_base_e_no_head_nao_e_divida(self):  # CA-6
        self.gravar("tests/test_lib.py", self.BASE_TESTE + self.metodo("test_ruim", "self.fail('x')"))
        self.salvar("ruim")
        r = self.vermelho()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("regressão ou sem veredito", r.stdout)
        self.assertNotIn("dívida", r.stdout)

    def test_teste_que_estoura_o_prazo_e_sem_veredito_e_sai_2(self):  # CA-9
        self.corrigir_lib()
        self.gravar("tests/test_lib.py", self.BASE_TESTE + self.metodo("test_lento", "__import__('time').sleep(60)"))
        self.salvar("lento")
        r = self.vermelho("--prazo", "2")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("sem veredito", r.stdout)
        self.assertEqual(list(self.tmp.iterdir()), [])

    def test_arvore_suja_sai_2_e_nao_cria_copia(self):  # CA-1
        self.corrigir_lib()
        r = self.vermelho()
        self.assertEqual(r.returncode, 2)
        self.assertIn("mudança não commitada", r.stderr)
        self.assertEqual((self.dir / "lib.py").read_text(encoding="utf-8"), "def dobro(x):\n    return x * 2\n")
        self.assertEqual(list(self.tmp.iterdir()), [])

    def test_base_invalida_sai_2_sem_criar_arquivo_nem_recuar(self):  # CA-8
        self.corrigir_lib()
        self.salvar("corrige")
        for args in (["--vermelho=--output=gravado.txt"], ["--base=--output=gravado.txt", "--vermelho"],
                     ["--vermelho", "nao-existe"]):
            with self.subTest(args):
                r = self.rodar(*args)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertFalse((self.dir / "gravado.txt").exists())
                self.assertNotIn("suíte completa", r.stdout)

    def test_uso_invalido_sai_2(self):
        for args in (["--vermelho", "develop", "--completa"], ["--modulos", "test_lib"], ["--prazo", "5"],
                     ["--vermelho", "develop", "--modulos", "a;b"], ["--vermelho", "develop", "--prazo", "0"]):
            with self.subTest(args):
                self.assertEqual(self.rodar(*args).returncode, 2)

    def test_sinal_no_meio_da_rodada_deixa_a_arvore_intacta_e_apaga_as_copias(self):  # CA-2
        self.corrigir_lib()
        corpo = "open(os.environ['MARCA'], 'w').close(); __import__('time').sleep(60)"
        self.gravar("tests/test_lib.py", "import os\n" + self.BASE_TESTE + self.metodo("test_dorme", corpo))
        self.salvar("dorme")
        antes = git(self.dir, "status", "--porcelain")
        marca = Path(self._t.name) / "marca"
        processo = subprocess.Popen([sys.executable, str(FERRAMENTA), "--vermelho", "develop"], cwd=self.dir,
                                    env=self.env(MARCA=str(marca)), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.addCleanup(processo.kill)
        for _ in range(300):
            if marca.exists():
                break
            time.sleep(0.1)
        self.assertTrue(marca.exists(), "o teste lento não começou")
        processo.terminate()
        processo.wait(timeout=60)
        self.assertEqual(git(self.dir, "status", "--porcelain"), antes)
        self.assertEqual(list(self.tmp.iterdir()), [])

    def test_ambiente_da_copia_nao_herda_git_nem_forge(self):
        self.corrigir_lib()
        corpo = "self.assertEqual([k for k in os.environ if k.startswith(('GIT_DIR', 'GIT_WORK_TREE', 'FORGE_'))], [])"
        self.gravar("tests/test_lib.py", "import os\n" + self.BASE_TESTE + self.metodo("test_ambiente", corpo)
                    + self.metodo("test_dobro", "self.assertEqual(lib.dobro(2), 4)"))
        self.salvar("ambiente")
        r = self.vermelho(GIT_DIR=str(self.dir / ".git"), GIT_WORK_TREE=str(self.dir), FORGE_X="1")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("H=falha", r.stdout)
        self.assertNotIn("H=erro", r.stdout)


class CaminhoFiltroEAviso(unittest.TestCase):
    """CAMINHO de módulo sem mapa (FORGE-TESTES-SEM-MAPA), aviso cedo do MAPA (MAPA-TESTES-AVISO-CEDO) e `-k`
    (TESTES-DO-ITEM-FILTRO), num repositório de brinquedo."""

    CORPO = ("import unittest\n{leitura}class Rapido(unittest.TestCase):\n    def test_a(self):\n        pass\n"
             "class Lento(unittest.TestCase):\n    def test_b(self):\n        pass\n")

    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.dir = Path(self._t.name)
        git(self.dir, "init", "-q", "-b", "develop")
        (self.dir / "tests").mkdir()
        (self.dir / "bin").mkdir()
        (self.dir / "bin" / "forge-sugerir").write_text("x = 1\n", encoding="utf-8")
        for modulo in ("test_forge", "test_sugerir", "test_novo", "test_outro"):
            self.escrever(modulo)
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-qm", "base")
        git(self.dir, "switch", "-q", "-c", "melhoria/x")

    def escrever(self, modulo, leitura=""):
        (self.dir / "tests" / f"{modulo}.py").write_text(self.CORPO.format(leitura=leitura), encoding="utf-8")

    def rodar(self, *args):
        return subprocess.run([sys.executable, str(FERRAMENTA), "--base", "develop", *args], cwd=self.dir,
                              env=AMBIENTE, capture_output=True, text=True)

    def test_caminho_de_modulo_de_teste_roda_so_esse_modulo_e_avisa(self):  # FORGE-TESTES-SEM-MAPA
        r = self.rodar("tests/test_novo.py")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("sem mapa para tests/test_novo.py; roda só test_novo", r.stderr)
        self.assertIn("dirigido (test_novo)", r.stdout)
        self.assertNotIn("suíte completa", r.stdout)
        self.assertIn("modulos=test_novo ", (self.dir / ".forge" / "run" / "testes.log").read_text(encoding="utf-8"))

    def test_test_hooks_pelo_caminho_roda_quem_reaproveita_o_lote_dele(self):  # E1.120 (v047)
        f = carregar()
        reaproveitam = set()
        for p in sorted((RAIZ / "tests").glob("test_*.py")):
            texto = p.read_text(encoding="utf-8")
            if re.search(r"^ +executar_em_lote = (?:test_hooks\.)?Hooks\.executar_em_lote$|^class \w+\(BaseVoltaUnica\b", texto, re.M):
                reaproveitam.add(p.stem)
        self.assertGreaterEqual(len(reaproveitam), 8)
        modulos = set(f.modulos_sem_mapa(["tests/test_hooks.py"], RAIZ))
        self.assertLessEqual(reaproveitam | {"test_hooks"}, modulos)
        self.assertEqual(f.modulos_sem_mapa(["tests/test_testes_tocados.py"], RAIZ), ["test_testes_tocados"])

    def test_caminho_de_modulo_inexistente_ou_misturado_com_outro_arquivo_segue_o_mapa(self):
        self.assertIn("suíte completa", self.rodar("tests/test_nao_existe.py").stdout)
        self.assertIn("suíte completa", self.rodar("tests/test_novo.py", "docs/sem-regra.txt").stdout)

    def test_teste_que_le_bin_fora_do_mapa_avisa_cedo(self):  # MAPA-TESTES-AVISO-CEDO
        self.escrever("test_novo", 'RAIZ = None\nx = RAIZ / "bin" / "forge-sugerir"\n')
        r = self.rodar("--listar", "tests/test_novo.py")
        self.assertIn("tests/test_novo.py lê bin/forge-sugerir, mas o MAPA não leva a test_novo", r.stderr)

    def test_sem_aviso_quando_o_mapa_ja_leva_o_modulo_ou_so_cita_o_caminho(self):
        self.escrever("test_sugerir", 'RAIZ = None\nx = RAIZ / "bin" / "forge-sugerir"\n')
        self.escrever("test_novo", 'CITA = "bin/forge-sugerir"\n')
        r = self.rodar("--listar", "tests/test_sugerir.py", "tests/test_novo.py")
        self.assertNotIn("o MAPA não leva", r.stderr)

    def test_sem_aviso_quando_o_teste_passa_bin_x_como_argumento_ou_dado(self):  # bug forge-testes-034-aviso-falso-chamada
        self.escrever("test_novo", 'def plano(c):\n    return c\nx = plano("bin/forge-sugerir")\ny = ("bin/forge-sugerir", 1)\n')
        r = self.rodar("--listar", "tests/test_novo.py")
        self.assertNotIn("o MAPA não leva", r.stderr)

    def test_aviso_vale_tambem_no_diff_sem_caminho(self):
        self.escrever("test_novo", 'RAIZ = None\nx = RAIZ.joinpath("bin", "forge-sugerir")\n')
        self.assertIn("o MAPA não leva a test_novo", self.rodar("--listar").stderr)

    def test_k_filtra_os_testes_do_modulo(self):  # TESTES-DO-ITEM-FILTRO
        r = self.rodar("-k", "Lento", "tests/test_novo.py")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("Ran 1 test", r.stderr)
        self.assertIn("Ran 2 tests", self.rodar("tests/test_novo.py").stderr)

    def test_k_repetido_soma_os_padroes_e_nao_combina_com_vermelho(self):
        self.assertIn("Ran 2 tests", self.rodar("-k", "test_a", "-k", "test_b", "tests/test_novo.py").stderr)
        r = self.rodar("--vermelho", "-k", "x")
        self.assertEqual(r.returncode, 2)
        self.assertIn("-k não combina com --vermelho", r.stderr)


def proc_falso(pasta, quem=b"bin/forge-testes"):
    """/proc de brinquedo: 10 é quem anota, 5 o ancestral pesado, 20 a outra pesada, 40 sumiu no meio da leitura."""
    for pid, pai, linha in ((10, 5, quem), (5, 1, b"suite-paralela.py"), (20, 1, b"-m\0unittest\0discover"), (40, 1, b"")):
        (pasta / str(pid)).mkdir(parents=True)
        (pasta / str(pid) / "stat").write_text(f"{pid} (a b) S {pai} 0", encoding="utf-8")
        (pasta / str(pid) / ("cmdline" if linha else "outro")).write_bytes(linha)
    (pasta / "self").mkdir()
    return pasta


class MedidaDaVagaPesada(unittest.TestCase):
    """MAQ-A7: a linha do testes.log guarda os campos de hoje e ganha entrada, load1, nproc e outras."""
    setUp, log = Execucao.setUp, Execucao.log

    def rodar_com(self, **env):
        limpo = {k: v for k, v in AMBIENTE.items() if k not in ("FORGE_ENTRADA", "CI")}
        return subprocess.run([sys.executable, "-I", str(FERRAMENTA), "--base", "develop", "--completa", "-k", "test_ok"],
                              cwd=self.dir,
                              env={**limpo, **env}, capture_output=True, text=True)

    def test_a_linha_mantem_o_formato_de_hoje_e_so_aceita_entrada_valida(self):
        for valor, esperado in ((None, "autor"), ("push", "push"), ("push\n", "?"), ("push\nmodo=x", "?")):
            with self.subTest(valor):
                self.assertEqual(self.rodar_com(**({} if valor is None else {"FORGE_ENTRADA": valor})).returncode, 0)
                self.assertRegex(self.log().splitlines()[-1], r"^\S+Z modo=completo modulos=- duracao=[0-9.]+s saida=0 "
                                 rf"entrada={re.escape(esperado)} load1=[0-9.]+ nproc=\d+ outras=(\d+|\?)$")
        self.assertEqual(len(self.log().splitlines()), 4)  # a quebra de linha no valor não abre linha nova

    def test_conta_a_pesada_viva_sem_gravar_a_linha_de_comando_dela(self):
        exigir(self, "proc")
        falso = self.dir / "marca-a7" / "suite-paralela.py"
        falso.parent.mkdir()
        falso.write_text("import time\ntime.sleep(120)\n", encoding="utf-8")
        processo = subprocess.Popen([sys.executable, "-I", str(falso)])
        self.addCleanup(processo.wait)
        self.addCleanup(processo.kill)
        cmdline = Path("/proc") / str(processo.pid) / "cmdline"
        fim = time.monotonic() + 30  # espera o estado (a pesada já aparece no /proc), não uma janela fixa
        lido = lambda: cmdline.read_bytes() if cmdline.exists() else b""
        while b"suite-paralela.py" not in lido() and time.monotonic() < fim:
            time.sleep(0.1)
        self.assertIn(b"suite-paralela.py", lido())
        self.rodar_com()
        self.assertGreaterEqual(int(re.search(r"outras=(\d+)", self.log()).group(1)), 1)
        self.assertNotIn("marca-a7", self.log())

    def test_outras_e_contexto_toleram_falha_de_leitura(self):
        f = carregar()
        self.assertEqual(f.outras(proc_falso(self.dir / "proc"), eu=10), 1)  # nem a própria, nem o ancestral, nem a 40
        self.assertEqual(f.outras(self.dir / "sem-proc", eu=10), "?")
        with mock.patch("os.getloadavg", side_effect=OSError), mock.patch.dict(os.environ, {"FORGE_ENTRADA": "push\n"}):
            self.assertRegex(f.contexto(), r"^ entrada=\? load1=\? nproc=")

    def test_fila31_forge_testes_e_forge_mutante_usam_o_mesmo_modulo_comum(self):
        """FILA-31 F1: a linha de contexto do log (MAQ-A7) vem de bin/forge_apoio_testes.py nos dois scripts."""
        from test_forge_mutante import carregar as carregar_mutante  # noqa: PLC0415
        testes, mutante = carregar(), carregar_mutante()
        comum = str(Path(testes.__file__).resolve().parent / "forge_apoio_testes.py")
        for nome in ("outras", "contexto"):
            with self.subTest(nome=nome):
                self.assertEqual(getattr(testes, nome).__code__.co_filename, comum)
                self.assertEqual(getattr(mutante, nome).__code__.co_filename, comum)
        self.assertEqual((testes.ENTRADA.pattern, testes.PESADA.pattern), (mutante.ENTRADA.pattern, mutante.PESADA.pattern))
        with mock.patch.dict(os.environ, {"FORGE_ENTRADA": "push"}):
            self.assertRegex(mutante.contexto(), r"^ entrada=push load1=")


def sem_git(**extra):
    """os.environ sem `GIT_*` herdado (um hook exporta `GIT_DIR`), mais `extra`."""
    return {**{k: v for k, v in os.environ.items() if not k.startswith("GIT_")}, **extra}


class GitDaCopia(unittest.TestCase):
    """FILA-31 F2: `git_da_copia`, `resolver` e `montar_copia` vêm de bin/forge_apoio_testes.py nos dois scripts, cada um
    com o próprio `ambiente_da_copia` (o do forge-mutante também tira o PYTHONPYCACHEPREFIX)."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.raiz = self.dir / "raiz"
        self.raiz.mkdir()
        git(self.raiz, "init", "-q", "-b", "main")
        (self.raiz / "a.txt").write_text("a\n", encoding="utf-8")
        git(self.raiz, "add", "a.txt")
        git(self.raiz, "commit", "-qm", "a")
        self.sha = git(self.raiz, "rev-parse", "HEAD").strip()

    def test_fila31_f2_os_dois_scripts_usam_o_git_da_copia_comum_com_o_proprio_ambiente(self):
        from test_forge_mutante import carregar as carregar_mutante  # noqa: PLC0415
        testes, mutante = carregar(), carregar_mutante()
        comum = str(Path(testes.__file__).resolve().parent / "forge_apoio_testes.py")
        for script in (testes, mutante):
            with self.subTest(script=script.__name__):
                for nome in ("git_da_copia", "montar_copia"):
                    parcial = getattr(script, nome)
                    self.assertEqual(parcial.func.__code__.co_filename, comum)
                    self.assertEqual(parcial.args, (script.ambiente_da_copia,))
                self.assertEqual(script.resolver.__code__.co_filename, comum)

    def test_fila31_f2_copia_isolada_do_git_dir_herdado_e_erro_do_git_levanta(self):
        for script in (carregar(), __import__("test_forge_mutante").carregar()):
            with self.subTest(script=script.__name__):
                destino = self.dir / script.__name__
                with mock.patch.dict(os.environ, sem_git(GIT_DIR=str(self.dir / "nao-existe")), clear=True):
                    try:
                        script.montar_copia(self.raiz, destino, self.sha)
                    except RuntimeError as erro:
                        self.fail(f"o GIT_DIR herdado venceu a cópia: {erro}")
                    with self.assertRaisesRegex(RuntimeError, "^git rev-parse"):
                        script.git_da_copia("rev-parse", "--verify", "--quiet", "refs/nao/existe", cwd=destino)
                self.assertEqual(git(destino, "rev-parse", "HEAD").strip(), self.sha)

    def test_fila31_f2_resolver_da_o_sha_ou_none(self):
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.raiz)  # E1.3700: lê a pasta atual, sem o GIT_DIR herdado
        for script in (carregar(), __import__("test_forge_mutante").carregar()):
            with self.subTest(script=script.__name__), \
                    mock.patch.dict(os.environ, sem_git(GIT_DIR=str(self.dir / "nao-existe")), clear=True):
                self.assertEqual(script.resolver("HEAD"), self.sha)
                self.assertIsNone(script.resolver("refs/nao/existe"))
                self.assertIsNone(script.resolver("-h"))


# MAQ-I9 (fatia 3): a suíte completa sem `-k` roda só pelo `.githooks/pre-push --suite` da própria cópia (trava e fila,
# R-TETO). O pre-push falso registra cada chamada; o `--suite` sai 7 para provar o `execv` (o código chega inteiro).
LIMPO = {k: v for k, v in AMBIENTE.items()
         if k not in ("CI", "GITHUB_ACTIONS", "PYTHONPATH") and not k.startswith(("FORGE_", "GIT_DIR", "GIT_INDEX"))}
PRE_PUSH_FALSO = ('#!/bin/sh\nprintf \'%s|%s\\n\' "$#" "$*" >> "$FALSO_REGISTRO"\n'
                  '[ "$1" = --status ] || exit 7\n[ "$FALSO_STATUS" = sinal ] && kill -KILL $$\nexit "$FALSO_STATUS"\n')


class TravaDoForgeTestes(unittest.TestCase):
    """C-1 (raiz do script = raiz do git, `+x`), C-4 (só o `--status` 1 é livre), C-5 e T-2 (sem recuo ao `discover`)."""

    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.dir = Path(self._t.name) / "repo"
        self.registro = Path(self._t.name) / "chamadas"
        for pasta in ("tests", "bin", ".githooks"):
            (self.dir / pasta).mkdir(parents=True)
        git(self.dir, "init", "-q", "-b", "develop")
        (self.dir / "tests" / "test_x.py").write_text(
            "import pathlib, unittest\nclass T(unittest.TestCase):\n    def test_a(self):\n"
            "        pathlib.Path('rodou').write_text('x')\n", encoding="utf-8")
        for nome in ("forge-testes", "forge_apoio_testes.py", "forge_semaforo.py"):
            shutil.copy(FERRAMENTA.parent / nome, self.dir / "bin" / nome)
        copiar_forge_check(self.dir / "bin")
        self.hook = self.dir / ".githooks" / "pre-push"
        self.hook.write_text(PRE_PUSH_FALSO, encoding="utf-8")
        self.hook.chmod(0o755)
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-qm", "base")
        git(self.dir, "switch", "-q", "-c", "melhoria/x")

    def rodar(self, *args, status="1", ferramenta=None):
        env = {**LIMPO, "PATH": "/usr/bin:/bin", "FALSO_REGISTRO": str(self.registro), "FALSO_STATUS": status}
        return subprocess.run([sys.executable, "-I", str(ferramenta or self.dir / "bin" / "forge-testes"), *args],
                              cwd=self.dir, env=env, capture_output=True, text=True, timeout=60)

    def chamadas(self):
        return self.registro.read_text(encoding="utf-8").splitlines() if self.registro.exists() else []

    def nao_rodou(self, r):
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertFalse((self.dir / "rodou").exists(), "a suíte rodou fora da trava")

    def test_completa_pedida_vira_o_pre_push_da_copia_com_suite(self):
        r = self.rodar("--completa")
        self.assertEqual(r.returncode, 7, r.stdout + r.stderr)
        self.assertEqual(self.chamadas(), ["1|--suite"])  # argv fixo, sem consultar o --status
        self.assertFalse((self.dir / "rodou").exists())

    def test_completa_com_k_segue_como_antes(self):
        r = self.rodar("--completa", "-k", "test_a")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.chamadas(), [])
        self.assertTrue((self.dir / "rodou").exists())

    def test_afetados_nao_passa_pela_trava(self):  # o plano do pre-push nunca é a completa: nada de --status nem --suite
        (self.dir / "tests" / "test_x.py").write_text(
            (self.dir / "tests" / "test_x.py").read_text(encoding="utf-8") + "\n", encoding="utf-8")
        r = self.rodar("--afetados", "--base", "develop", status="0")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.chamadas(), [])
        self.assertTrue((self.dir / "rodou").exists())

    def test_pre_push_sem_x_ou_ausente_sai_2_sem_recuo_para_o_discover(self):
        self.hook.chmod(0o644)
        r = self.rodar("--completa")
        self.nao_rodou(r)
        self.assertIn("executável", r.stderr)
        self.hook.unlink()
        self.nao_rodou(self.rodar("--completa"))
        self.assertEqual(self.chamadas(), [])

    def test_script_de_outra_copia_sai_2_no_completo(self):
        outra = Path(self._t.name) / "outra"
        shutil.copytree(self.dir / "bin", outra / "bin")
        shutil.copytree(self.dir / ".githooks", outra / ".githooks")  # pre-push falso também: o mutante sairia 7
        r = self.rodar("--completa", ferramenta=outra / "bin" / "forge-testes")
        self.nao_rodou(r)
        self.assertIn("não é a raiz do repositório", r.stderr)
        self.assertEqual(self.chamadas(), [])

    def test_completo_por_plano_so_roda_com_o_status_livre(self):  # C-4: 0, 2, outro código e sinal = ocupado
        (self.dir / "novo.txt").write_text("x\n", encoding="utf-8")
        for status in ("0", "2", "3", "sinal"):
            with self.subTest(status=status):
                self.registro.unlink(missing_ok=True)
                r = self.rodar("--base", "develop", status=status)
                self.nao_rodou(r)
                self.assertIn("com a suíte rodando", r.stderr)
                self.assertEqual(self.chamadas(), ["1|--status"])
        self.registro.unlink(missing_ok=True)
        self.assertEqual(self.rodar("--base", "develop").returncode, 7)
        self.assertEqual(self.chamadas(), ["1|--status", "1|--suite"])


class Registros(unittest.TestCase):
    """PR-VERDE B1 (v0478 E57.2): `--registros` roda os testes do CI dos registros e o changelog, só lendo; o módulo novo
    sem peso não reprova (E19.1). Repositório de brinquedo com um teste que passa para cada nome de `REGISTROS`; ambiente limpo e `python3 -I`."""

    @classmethod
    def setUpClass(cls):
        cls.f = carregar()

    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.dir = Path(self._t.name) / "repo"
        self.env = sem_manutencao({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": self._t.name, "LANG": "C.UTF-8",
                                   "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
                                   "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                                   "GIT_COMMITTER_EMAIL": "t@t", "FORGE_HERDADO": "1"})
        (self.dir / "tests").mkdir(parents=True)
        self.git("init", "-q", "-b", "develop")
        self.modulos = {}
        for _, testes in self.f.REGISTROS:
            for nome in testes:
                modulo, *resto = nome.split(".")[1:]
                metodos = self.modulos.setdefault(modulo, {}).setdefault(resto[0] if resto else "T", set())
                metodos.add(resto[1] if len(resto) > 1 else "test_ok")
        for modulo in self.modulos:
            self.escrever_modulo(modulo)
        self.changelog("sys.exit(0 if sys.argv[1:] == ['conferir', '--base', 'develop'] else 3)")
        self.pesos({m: 1.0 for m in self.modulos})
        self.git("add", "-A")
        self.git("commit", "-qm", "base")
        self.git("switch", "-q", "-c", "melhoria/x")

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.dir, env=self.env, capture_output=True, text=True, check=True).stdout

    def escrever_modulo(self, modulo, corpo=None):
        # todo teste do brinquedo reprova se o ambiente herdado chega a ele (AR-4: o `GIT_*` de um hook, o `FORGE_*` da sessão)
        corpo = corpo or 'self.assertEqual([k for k in os.environ if k.startswith(("GIT_", "FORGE_"))], [])'
        texto = "import os\nimport unittest\n"
        for classe, metodos in self.modulos[modulo].items():
            texto += f"class {classe}(unittest.TestCase):\n" + "".join(f"    def {m}(self):\n        {corpo}\n" for m in sorted(metodos))
        (self.dir / "tests" / f"{modulo}.py").write_text(texto, encoding="utf-8")

    def changelog(self, linha):
        (self.dir / "bin").mkdir(exist_ok=True)
        (self.dir / "bin" / "forge-changelog").write_text(f"import sys\n{linha}\n", encoding="utf-8")

    def pesos(self, dados):
        (self.dir / "tests" / "pesos-d4.json").write_text(json.dumps(dados), encoding="utf-8")

    def rodar(self, *args, base="develop"):
        return subprocess.run([sys.executable, "-I", str(FERRAMENTA), "--registros", "--base", base, *args], cwd=self.dir,
                              env=self.env, capture_output=True, text=True, timeout=300)

    def test_em_dia_sai_0_sem_gravar_nada_e_sem_o_ambiente_herdado(self):
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("forge-testes: registros rc=0 em ", r.stdout)
        self.assertIn(f"({len(self.f.REGISTROS) + 1} conferências)", r.stdout)
        self.assertEqual(self.git("status", "--porcelain", "--ignored"), "")  # nem bytecode, nem log em .forge/run

    def test_grupo_do_ci_vermelho_sai_1_com_o_nome_do_registro(self):
        for nome, testes in self.f.REGISTROS:
            modulo = testes[0].split(".")[1]
            with self.subTest(nome=nome):
                self.escrever_modulo(modulo, corpo="self.fail('registro velho')")
                r = self.rodar()
                self.escrever_modulo(modulo)
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn(f"forge-testes: registro desatualizado: {nome} (rc=1)", r.stderr)
                self.assertIn("forge-testes: registros rc=1", r.stdout)

    def test_changelog_reprovado_sai_1(self):
        self.changelog("sys.exit(1)")
        r = self.rodar()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("forge-testes: registro desatualizado: changelog (rc=1)", r.stderr)

    def test_modulo_de_teste_novo_sem_peso_sai_0(self):
        """E19.1: o módulo novo vale a mediana até a marca de versão regerar os pesos; o PR não edita os pesos."""
        (self.dir / "tests" / "test_novo.py").write_text("import unittest\n", encoding="utf-8")
        r = self.rodar()  # não versionado
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("sem peso", r.stderr)
        self.git("add", "-A")
        self.git("commit", "-qm", "novo")
        r = self.rodar()  # commitado na branch
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_modulo_antigo_sem_peso_nao_e_do_pr(self):
        self.pesos({})
        self.git("commit", "-qam", "pesos vazios")
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_base_que_nao_resolve_sai_2(self):
        r = self.rodar(base="nao-existe")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("registros sem veredito (git merge-base", r.stderr)

    def test_busca_a_origin_antes_e_sem_rede_avisa_e_confere_a_local(self):
        remoto, outro = Path(self._t.name) / "remoto.git", Path(self._t.name) / "outro"
        subprocess.run(["git", "clone", "-q", "--bare", str(self.dir), str(remoto)], env=self.env, check=True, capture_output=True)
        remoto_sem_manutencao(remoto)
        self.git("remote", "add", "origin", str(remoto))
        self.git("fetch", "-q", "origin")
        subprocess.run(["git", "clone", "-q", "-b", "develop", str(remoto), str(outro)], env=self.env, check=True, capture_output=True)
        for args in (("commit", "-q", "--allow-empty", "-m", "a develop andou"), ("push", "-q", "origin", "develop")):
            subprocess.run(["git", *args], cwd=outro, env=self.env, check=True, capture_output=True)
        andou = subprocess.run(["git", "rev-parse", "HEAD"], cwd=outro, env=self.env, capture_output=True, text=True).stdout
        self.changelog("sys.exit(0)")
        r = self.rodar(base="origin/develop")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("aviso", r.stderr)
        self.assertEqual(self.git("rev-parse", "origin/develop"), andou)
        shutil.rmtree(remoto)
        r = self.rodar(base="origin/develop")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("forge-testes: aviso: não busquei origin/develop (", r.stderr)
        self.assertIn("conferi contra a base local (o CI confere)", r.stderr)

    def test_a_busca_usa_o_git_config_da_sessao(self):
        """O proxy e a credencial da sessão chegam ao git por `GIT_CONFIG_*`: a busca que os tira nunca acha a origin."""
        remoto = Path(self._t.name) / "remoto.git"
        subprocess.run(["git", "clone", "-q", "--bare", str(self.dir), str(remoto)], env=self.env, check=True, capture_output=True)
        remoto_sem_manutencao(remoto)
        self.git("remote", "add", "origin", "falso:remoto")
        self.changelog("sys.exit(0)")
        self.env.update({"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": f"url.{remoto}.insteadOf",
                         "GIT_CONFIG_VALUE_0": "falso:remoto"})
        r = self.rodar(base="origin/develop")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("aviso", r.stderr)

    def test_ramo_que_seria_opcao_ou_refspec_e_recusado_sem_buscar(self):
        """Segurança A1 (E57.19): o ramo de `--base` vai ao `git fetch`; opção (`--upload-pack` executa comando) e refspec
        (`+x:refs/heads/y` grava ramo local) são recusados antes da busca, com o aviso, e a base que não resolve sai 2."""
        remoto = Path(self._t.name) / "remoto.git"
        subprocess.run(["git", "clone", "-q", "--bare", str(self.dir), str(remoto)], env=self.env, check=True, capture_output=True)
        remoto_sem_manutencao(remoto)
        self.git("remote", "add", "origin", str(remoto))
        self.changelog("sys.exit(0)")
        prova = Path(self._t.name) / "PWNED"
        for ramo in (f"--upload-pack=touch {prova};git-upload-pack", "+develop:refs/heads/sobrescrita", "-x", "a..b"):
            with self.subTest(ramo=ramo):
                r = self.rodar(base=f"origin/{ramo}")
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn(f"forge-testes: aviso: ramo inválido em origin/{ramo} (", r.stderr)
                self.assertFalse(prova.exists())
                self.assertEqual(self.git("branch", "--list", "sobrescrita"), "")
                self.assertEqual(self.git("for-each-ref", "refs/remotes"), "")  # nada foi buscado

    def test_registros_so_combina_com_base(self):
        for extra in (["--texto"], ["--listar"], ["--afetados"], ["--completa"], ["-k", "x"], ["--vermelho"],
                      ["--modulos", "test_x"], ["--prazo", "5"], ["bin/x"]):
            with self.subTest(extra=extra):
                r = self.rodar(*extra)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("--registros só combina com --base", r.stderr)

    def test_todo_registro_do_forge_e_um_teste_que_existe(self):
        """Nome que some do CI reprovaria o `unittest` do grupo; aqui sai antes, com o nome."""
        self.assertGreaterEqual(len(self.f.REGISTROS), 8)
        self.assertTrue((RAIZ / self.f.CHANGELOG[0]).is_file())
        for _, testes in self.f.REGISTROS:
            for nome in testes:
                modulo, *resto = nome.split(".")[1:]
                with self.subTest(teste=nome):
                    arvore = ast.parse((RAIZ / "tests" / f"{modulo}.py").read_text(encoding="utf-8"))
                    classes = {n.name: n for n in arvore.body if isinstance(n, ast.ClassDef)}
                    if resto:
                        self.assertIn(resto[0], classes)
                    if len(resto) > 1:
                        self.assertIn(resto[1], {n.name for n in classes[resto[0]].body if isinstance(n, ast.FunctionDef)})


# Geradores falsos do brinquedo: reprovam o ambiente herdado (AR-4) e só aceitam os argumentos exatos do script real.
INDICE_FALSO = ("import os, pathlib, sys\n"
                "sys.exit(9) if sys.argv[1:] or [k for k in os.environ if k.startswith(('GIT_', 'FORGE_'))] else None\n"
                "pathlib.Path('docs/indice-forge.md').write_text('regerado\\n')\n")
MEDIDOR_FALSO = ("import json, os, pathlib, sys\n"
                 "sys.exit(9) if len(sys.argv) != 3 or sys.argv[1] != '--medir' or "
                 "[k for k in os.environ if k.startswith(('GIT_', 'FORGE_'))] else None\n"
                 "p = pathlib.Path('tests/pesos-d4.json')\n"
                 "p.write_text(json.dumps({**json.loads(p.read_text()), sys.argv[2]: 0.5}))\n")


class Regerar(unittest.TestCase):
    """PR-VERDE B2 (v0478 E57.38; GERADOR-UNICO-JUNTAR-REGERAR): `--regerar` chama o gerador único (a cópia real de
    `scripts/gerar-derivados.py`) quando o diff toca a fonte de um derivado, na lista fechada (os derivados do gerador
    único; os pesos da suíte ficam fora, E19.1); não segue link e sai 2 se algo fora da lista mudou."""

    @classmethod
    def setUpClass(cls):
        cls.f = carregar()

    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.dir = Path(self._t.name) / "repo"
        self.env = sem_manutencao({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": self._t.name, "LANG": "C.UTF-8",
                                   "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
                                   "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                                   "GIT_COMMITTER_EMAIL": "t@t", "FORGE_HERDADO": "1"})
        for pasta in ("tests", "scripts", "docs/regras", "bin"):
            (self.dir / pasta).mkdir(parents=True)
        self.git("init", "-q", "-b", "develop")
        self.escrever("scripts/indice-forge.py", INDICE_FALSO)
        self.escrever("scripts/suite-paralela.py", MEDIDOR_FALSO)
        shutil.copy(RAIZ / "scripts" / "gerar-derivados.py", self.dir / "scripts" / "gerar-derivados.py")
        self.escrever("docs/indice-forge.md", "antigo\n")
        self.escrever("docs/regras/r.md", "regra\n")
        self.escrever("tests/config.json", "{}")
        self.escrever("tests/test_a.py", "import unittest\n")
        self.escrever("tests/pesos-d4.json", json.dumps({"test_a": 1.0}))
        self.git("add", "-A")
        self.git("commit", "-qm", "base")
        self.git("switch", "-q", "-c", "melhoria/x")

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.dir, env=self.env, capture_output=True, text=True, check=True).stdout

    def escrever(self, relativo, texto):
        (self.dir / relativo).write_text(texto, encoding="utf-8")

    def ler(self, relativo):
        return (self.dir / relativo).read_text(encoding="utf-8")

    def rodar(self, *args, base="develop"):
        return subprocess.run([sys.executable, "-I", str(FERRAMENTA), "--regerar", "--base", base, *args], cwd=self.dir,
                              env=self.env, capture_output=True, text=True, timeout=300)

    def mudados(self):
        return sorted(linha[3:] for linha in self.git("status", "--porcelain", "-uall").splitlines())

    def test_nada_tocado_nada_a_regerar(self):
        self.escrever("docs/nota.md", "fora das fontes\n")
        (self.dir / "docs" / "regras" / "r.md").unlink()  # o apagado entra na fotografia sem ser lido
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("forge-testes: regerar rc=0 (nada a regerar)", r.stdout)
        self.assertEqual(self.mudados(), ["docs/nota.md", "docs/regras/r.md"])

    def test_bin_tocado_regera_so_o_indice(self):
        self.escrever("bin/forge-x", "#!/bin/sh\n")
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("forge-testes: regerar rc=0 (scripts/gerar-derivados.py)", r.stdout)
        self.assertEqual(self.ler("docs/indice-forge.md"), "regerado\n")
        self.assertEqual(self.mudados(), ["bin/forge-x", "docs/indice-forge.md"])

    def test_pasta_funda_de_bin_nao_e_fonte_do_indice(self):
        (self.dir / "bin" / "sub").mkdir()
        self.escrever("bin/sub/x", "x\n")
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.ler("docs/indice-forge.md"), "antigo\n")

    def test_modulo_novo_sem_peso_nao_e_medido(self):
        """E19.1: o medidor não roda e os pesos ficam como na base; só a marca de versão os regera."""
        self.escrever("tests/test_novo.py", "import unittest\n")
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("forge-testes: regerar rc=0 (nada a regerar)", r.stdout)
        self.assertEqual(json.loads(self.ler("tests/pesos-d4.json")), {"test_a": 1.0})

    def test_dois_prs_paralelos_com_modulo_novo_se_juntam_sem_conflito(self):
        """E19.1: duas branches da mesma base, cada uma com um módulo de teste novo e o `--regerar` commitado, entram na
        develop uma depois da outra sem conflito, e os pesos seguem os da base (antes, cada uma gravava a sua linha)."""
        for ramo in ("melhoria/a", "melhoria/b"):
            self.git("switch", "-q", "-c", ramo, "develop")
            self.escrever(f"tests/test_novo_{ramo[-1]}.py", "import unittest\n")
            r = self.rodar()
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.git("add", "-A")
            self.git("commit", "-qm", ramo)
        self.git("switch", "-q", "develop")
        for ramo in ("melhoria/a", "melhoria/b"):
            junta = subprocess.run(["git", "merge", "-q", "--no-edit", ramo], cwd=self.dir, env=self.env,
                                   capture_output=True, text=True)
            self.assertEqual(junta.returncode, 0, junta.stdout + junta.stderr)
        self.assertEqual(json.loads(self.ler("tests/pesos-d4.json")), {"test_a": 1.0})
        self.assertTrue((self.dir / "tests" / "test_novo_a.py").is_file())
        self.assertTrue((self.dir / "tests" / "test_novo_b.py").is_file())

    def test_gerador_vermelho_sai_1(self):
        self.escrever("bin/forge-x", "#!/bin/sh\n")
        self.escrever("scripts/indice-forge.py", "import sys\nsys.exit(1)\n")
        r = self.rodar()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("forge-testes: gerador vermelho: scripts/gerar-derivados.py", r.stderr)
        self.assertIn("forge-testes: regerar rc=1", r.stdout)

    def test_escrita_fora_da_lista_fechada_sai_2(self):
        """Arquivo de controle limpo, ou arquivo já alterado na árvore que o gerador muda de novo: os dois saem 2."""
        self.escrever("bin/forge-x", "#!/bin/sh\n")
        for alvo in ("tests/config.json", "docs/regras/r.md", "bin/forge-x", "tests/pesos-d4.json"):
            with self.subTest(alvo=alvo):
                self.escrever("scripts/indice-forge.py", INDICE_FALSO + f"pathlib.Path({alvo!r}).write_text('mexido')\n")
                r = self.rodar()
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn(f"forge-testes: regerar: mudança fora da lista fechada ({alvo}", r.stderr)
                self.assertNotIn("regerar rc=", r.stdout)
                self.git("checkout", "-q", "--", "tests/config.json", "docs/regras/r.md", "tests/pesos-d4.json")
                self.escrever("bin/forge-x", "#!/bin/sh\n")

    def test_escrita_em_caminho_ignorado_sai_2_e_o_bytecode_nao(self):
        """A1 da segurança: o ignorado (`.forge/`), já existente ou novo, sai 2; o `__pycache__` não conta."""
        self.escrever(".gitignore", "/.forge\n__pycache__/\n")
        self.git("add", ".gitignore")
        self.git("commit", "-qm", "ignorados")
        (self.dir / ".forge").mkdir()
        self.escrever(".forge/agentes.json", "{}")
        self.escrever("bin/forge-x", "#!/bin/sh\n")
        for alvo in (".forge/agentes.json", ".forge/novo.json"):
            with self.subTest(alvo=alvo):
                self.escrever("scripts/indice-forge.py", INDICE_FALSO + f"pathlib.Path({alvo!r}).write_text('mexido')\n")
                r = self.rodar()
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn(f"forge-testes: regerar: mudança fora da lista fechada ({alvo})", r.stderr)
                self.assertNotIn("regerar rc=", r.stdout)
                self.escrever(".forge/agentes.json", "{}")
        self.escrever("scripts/indice-forge.py", INDICE_FALSO + "pathlib.Path('bin/__pycache__').mkdir()\n"
                      "pathlib.Path('bin/__pycache__/x.pyc').write_bytes(b'x')\n")
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("forge-testes: regerar rc=0 (scripts/gerar-derivados.py)", r.stdout)

    def test_link_no_derivado_ou_na_pasta_recusa_sem_rodar_o_gerador(self):
        self.escrever("bin/forge-x", "#!/bin/sh\n")
        fora = Path(self._t.name) / "fora"
        fora.mkdir()
        (fora / "indice-forge.md").write_text("de fora\n", encoding="utf-8")
        for link, alvo in (("docs/indice-forge.md", fora / "indice-forge.md"), ("docs", fora)):
            with self.subTest(link=link):
                caminho = self.dir / link
                original = Path(self._t.name) / "guardado"
                caminho.rename(original)
                caminho.symlink_to(alvo)
                r = self.rodar()
                caminho.unlink()
                original.rename(caminho)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn(f"forge-testes: regerar recusado: link simbólico em {link} (não sigo link)", r.stderr)
                self.assertEqual((fora / "indice-forge.md").read_text(encoding="utf-8"), "de fora\n")

    def test_sem_veredito_sai_2_e_a_busca_que_falha_avisa(self):
        r = self.rodar(base="origin/develop")  # sem remoto: a busca falha e a base não resolve
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("forge-testes: aviso: não busquei origin/develop (", r.stderr)
        self.assertIn("forge-testes: regerar sem veredito (git merge-base", r.stderr)

    def test_git_ilegivel_depois_do_gerador_sai_2(self):
        self.escrever("bin/forge-x", "#!/bin/sh\n")
        self.escrever("scripts/indice-forge.py", INDICE_FALSO + "os.rename('.git', 'sem-git')\n")
        r = self.rodar()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("forge-testes: regerar sem veredito depois dos geradores (git status", r.stderr)
        self.assertNotIn("regerar rc=", r.stdout)

    def preparar_hooks(self):
        """Hooks do repositório de brinquedo (nunca o real): um para alterar, um para apagar, um para o bit de execução."""
        self.escrever("bin/forge-x", "#!/bin/sh\n")
        self.hooks = self.dir.resolve() / ".git" / "hooks"
        shutil.rmtree(self.hooks, ignore_errors=True)
        self.hooks.mkdir()
        for nome in ("altera", "apaga", "modo"):
            (self.hooks / nome).write_text("antes\n", encoding="utf-8")
            (self.hooks / nome).chmod(0o644)

    def rodar_gerador(self, codigo, cwd=None):
        """O `--regerar` com um gerador que, além do índice, roda `codigo`."""
        cwd = cwd or self.dir
        (cwd / "scripts" / "indice-forge.py").write_text(INDICE_FALSO + codigo + "\n", encoding="utf-8")
        return subprocess.run([sys.executable, "-I", str(FERRAMENTA), "--regerar", "--base", "develop"], cwd=cwd,
                              env=self.env, capture_output=True, text=True, timeout=60)

    def acusa(self, r, *caminhos):
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn(f"forge-testes: regerar: mudança fora da lista fechada ({', '.join(map(str, caminhos))})", r.stderr)
        self.assertNotIn("regerar rc=", r.stdout)

    def test_escrita_nos_hooks_ou_no_config_do_git_sai_2(self):
        """E1.3446 (I-137): o `git status` não vê dentro do `.git`; hook criado (também em subpasta), alterado, apagado ou
        só com o modo mudado, e o `config` alterado, saem 2 com o caminho."""
        for caso, codigo, alvos in (
                ("criado", "pathlib.Path('.git/hooks/novo').write_text('x')", ("hooks/novo",)),
                ("subpasta", "os.mkdir('.git/hooks/d'); pathlib.Path('.git/hooks/d/n').write_text('x')", ("hooks/d", "hooks/d/n")),
                ("alterado", "pathlib.Path('.git/hooks/altera').write_text('depois')", ("hooks/altera",)),
                ("apagado", "os.unlink('.git/hooks/apaga')", ("hooks/apaga",)),
                ("modo", "os.chmod('.git/hooks/modo', 0o755)", ("hooks/modo",)),
                ("config", "open('.git/config', 'a').write('[core]\\n\\thooksPath = /x\\n')", ("config",))):
            with self.subTest(caso=caso):
                self.preparar_hooks()
                self.acusa(self.rodar_gerador(codigo), *(self.hooks.parent / a for a in alvos))

    def test_link_nos_hooks_do_git_nao_e_seguido(self):
        """O link dentro de `hooks/` vale pelo destino escrito nele: trocá-lo sai 2 mesmo com conteúdo igual; o que muda do
        outro lado, em arquivo ou em pasta, não é lido. Com o próprio `hooks` sendo link, a pasta real é lida: escrever
        nela ou tirar o link sai 2."""
        fora = Path(self._t.name).resolve() / "fora"
        fora.mkdir()
        for nome in ("a", "b"):
            (fora / nome).write_text("igual\n", encoding="utf-8")
        self.preparar_hooks()
        (self.hooks / "arquivo").symlink_to(fora / "a")
        (self.hooks / "pasta").symlink_to(fora)
        escreve_fora = f"pathlib.Path({str(fora / 'a')!r}).write_text(str(os.getpid()))"
        r = self.rodar_gerador(escreve_fora)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        r = self.rodar_gerador(f"os.unlink('.git/hooks/arquivo'); os.symlink({str(fora / 'b')!r}, '.git/hooks/arquivo')")
        self.acusa(r, self.hooks / "arquivo")
        shutil.rmtree(self.hooks)
        self.hooks.symlink_to(fora)
        r = self.rodar_gerador("")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.acusa(self.rodar_gerador(escreve_fora), fora / "a")
        self.acusa(self.rodar_gerador("os.unlink('.git/hooks')"), fora, fora / "a", fora / "b", self.hooks)

    def test_escrita_atraves_da_pasta_de_hooks_que_e_link_sai_2(self):
        """REGERAR-HOOKS-POR-LINK: o git roda os hooks da pasta real, então ela entra na fotografia junto com o link."""
        self.preparar_hooks()
        fora = Path(self._t.name).resolve() / "fora"
        self.hooks.rename(fora)
        self.hooks.symlink_to(fora)
        r = self.rodar_gerador("")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.acusa(self.rodar_gerador("pathlib.Path('.git/hooks/altera').write_text('depois')"), fora / "altera")
        self.acusa(self.rodar_gerador("os.unlink('.git/hooks'); os.symlink('sumiu', '.git/hooks')"),
                   *(fora / n for n in ("", "altera", "apaga", "modo")), self.hooks)

    def test_hooks_sem_permissao_de_entrar_nao_passa_por_vazia(self):
        """REGERAR-GIT-PONTOS-CEGOS: a pasta em 0644 lista os nomes, mas não deixa ler cada um; não é arquivo ausente."""
        self.preparar_hooks()
        real = os.lstat

        def negado(caminho, *args, **kw):
            if Path(caminho).parent == self.hooks:
                raise PermissionError(13, "negado", str(caminho))
            return real(caminho, *args, **kw)
        with mock.patch.object(self.f.os, "lstat", negado), self.assertRaises(PermissionError):
            self.f.fotografia_do_git(self.hooks.parent)

    def test_escrita_no_config_worktree_sai_2(self):
        """REGERAR-GIT-PONTOS-CEGOS: o do repositório principal e o de cada worktree."""
        self.preparar_hooks()
        copia = Path(self._t.name).resolve() / "copia"
        self.git("worktree", "add", "-q", "--no-track", "-b", "melhoria/w", str(copia), "develop")
        for alvo in (self.hooks.parent / "config.worktree", self.hooks.parent / "worktrees" / "copia" / "config.worktree"):
            with self.subTest(alvo=str(alvo.parent.name)):
                self.acusa(self.rodar_gerador(f"open({str(alvo)!r}, 'a').write('# x\\n')"), alvo)

    def test_escrita_em_arquivo_que_o_indice_esconde_sai_2(self):
        """REGERAR-GIT-PONTOS-CEGOS: o `git status` cala o marcado `assume-unchanged` ou `skip-worktree`; a fotografia o lê."""
        self.preparar_hooks()
        for marca in ("assume-unchanged", "skip-worktree"):
            with self.subTest(marca=marca):
                self.git("update-index", f"--{marca}", "tests/config.json")
                r = self.rodar_gerador("")
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.acusa(self.rodar_gerador("open('tests/config.json', 'a').write(' ')"), "tests/config.json")
                self.git("update-index", f"--no-{marca}", "tests/config.json")
                self.git("checkout", "-q", "--", "tests/config.json")

    def test_esconder_no_indice_arquivo_ja_alterado_sai_2(self):
        """O gerador que marca um arquivo já alterado o tira do `git status` sem mudar o conteúdo: também é mudança."""
        self.preparar_hooks()
        for marca in ("assume-unchanged", "skip-worktree"):
            with self.subTest(marca=marca):
                self.escrever("tests/config.json", "{ }")
                r = self.rodar_gerador(f"__import__('subprocess').run(['git', 'update-index', '--{marca}', 'tests/config.json'], check=True)")
                self.git("update-index", f"--no-{marca}", "tests/config.json")
                self.acusa(r, "tests/config.json")

    def test_nome_com_controle_sai_escapado_na_mensagem(self):
        """REGERAR-GIT-PONTOS-CEGOS: quebra de linha e ESC no nome não forjam linha nem cor no terminal; o acento fica."""
        self.preparar_hooks()
        r = self.rodar_gerador("pathlib.Path('docs/é\\nfalso\\x1b[31m').write_text('x')")
        self.acusa(r, "docs/é\\nfalso\\x1b[31m")
        self.assertNotIn("\x1b", r.stderr)

    def test_mensagem_da_escrita_diz_as_causas_e_manda_conferir_antes(self):
        """REGERAR-MENSAGEM-CULPA-GERADOR: pode ter sido outro processo; desfazer sem conferir apagaria o trabalho dele."""
        self.preparar_hooks()
        r = self.rodar_gerador("pathlib.Path('tests/config.json').write_text('mexido')")
        self.acusa(r, "tests/config.json")
        self.assertIn("pode ter sido o gerador ou outro processo", r.stderr)
        self.assertIn("confira quem escreveu antes de desfazer", r.stderr)

    def sem_veredito(self, causa, **trocas):
        """O `regerar` com `trocas` no módulo sai 2, com a causa na linha e sem traceback."""
        f, erro = carregar(), io.StringIO()
        trocas = {"buscar_base": lambda base: None, "caminhos_alterados": lambda base: [], **trocas}
        with mock.patch.multiple(f, **trocas), contextlib.redirect_stderr(erro):
            self.assertEqual(f.regerar("develop"), 2)
        self.assertIn("forge-testes: regerar sem veredito (", erro.getvalue())
        self.assertIn(causa, erro.getvalue())

    def test_gerador_unico_que_nao_carrega_sai_2_com_a_causa(self):
        """I-139: erro de sintaxe, lista ausente ou fora do formato, ou `sys.exit` ao carregar, no gerador único da cópia."""
        quebrado = Path(self._t.name) / "gerar-derivados.py"
        for texto, causa in (("def (\n", "SyntaxError"), ("X = 1\n", "GERADORES"), ("GERADORES = (1,)\n", "TypeError"),
                             ("import sys\nsys.exit(0)\n", "SystemExit: 0")):
            with self.subTest(causa=causa):
                quebrado.write_text(texto, encoding="utf-8")
                self.sem_veredito(causa, COPIA_DO_GERADOR=quebrado)
                self.sem_veredito(f"({quebrado} não carrega: ", COPIA_DO_GERADOR=quebrado)
                self.sem_veredito("; conserte esse arquivo e rode de novo)", COPIA_DO_GERADOR=quebrado)

    def sem_permissao(self, caminho, *funcoes):
        """Cada função do `os` nega `caminho` (simulado: o root ignora o modo); o `regerar` no brinquedo sai sem veredito."""
        def negar(real):
            def negada(alvo=".", *args, **kw):
                if alvo == caminho or str(alvo) == str(caminho):
                    raise PermissionError(13, "negado", str(alvo))
                return real(alvo, *args, **kw)
            return negada
        with contextlib.ExitStack() as pilha:
            pilha.enter_context(mock.patch.dict(os.environ, self.env, clear=True))
            pilha.enter_context(contextlib.chdir(self.dir))
            pilha.enter_context(contextlib.redirect_stdout(io.StringIO()))
            for nome in funcoes:
                pilha.enter_context(mock.patch.object(os, nome, negar(getattr(os, nome))))
            self.sem_veredito("negado")

    def test_worktrees_sem_permissao_nao_passa_por_vazia(self):
        """A pasta das worktrees que não se lista e a de uma worktree em que não se entra saem 2, nunca 0."""
        self.git("worktree", "add", "-q", "--no-track", "-b", "melhoria/w", str(Path(self._t.name) / "copia"), "develop")
        worktrees = self.dir.resolve() / ".git" / "worktrees"
        for caso, caminho, funcoes in (("listar", worktrees, ("listdir", "scandir")),
                                       ("entrar", worktrees / "copia" / "config.worktree", ("lstat", "stat"))):
            with self.subTest(caso=caso):
                self.sem_permissao(caminho, *funcoes)

    def test_escondido_pelo_indice_em_pasta_sem_permissao_sai_2(self):
        """O arquivo que o índice esconde e a que não se chega não vale como ausente: a escrita nele sumiria."""
        self.git("update-index", "--skip-worktree", "tests/config.json")
        self.sem_permissao("tests/config.json", "stat")

    def test_o_que_nao_tem_arquivo_para_ler_nao_tira_o_veredito(self):
        """Arquivo solto em `worktrees/`, link para pasta, link em círculo e link que passa por dentro de um arquivo."""
        self.preparar_hooks()
        worktrees = self.hooks.parent / "worktrees"
        worktrees.mkdir()
        (worktrees / "solto").write_text("x\n", encoding="utf-8")
        for nome, destino in (("pasta", "regras"), ("circulo", "circulo"), ("dentro", "indice-forge.md/x")):
            (self.dir / "docs" / nome).symlink_to(destino)
        r = self.rodar_gerador("")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("forge-testes: regerar rc=0 (scripts/gerar-derivados.py)", r.stdout)

    def test_nome_fora_de_utf8_nao_derruba(self):
        """Versionado e limpo, sai 0; escrito pelo gerador, sai 2 com o byte escapado."""
        self.preparar_hooks()
        Path(os.fsdecode(os.fsencode(self.dir) + b"/docs/limpo-\xe9.md")).write_text("x\n", encoding="utf-8")
        self.git("add", "docs")
        self.git("commit", "-qm", "nome fora de UTF-8")
        r = self.rodar_gerador("")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.acusa(self.rodar_gerador("open(b'docs/novo-\\xe9.md', 'w').close()"), "docs/novo-\\udce9.md")

    def test_nome_fora_de_utf8_sai_escapado_no_plano(self):
        """Com `core.quotePath=false` o git dá o byte cru: o plano que imprime o nome no stdout não cai."""
        self.git("config", "core.quotePath", "false")
        Path(os.fsdecode(os.fsencode(self.dir) + b"/novo-\xe9.zzz")).write_text("x\n", encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", str(FERRAMENTA), "--listar", "--base", "develop"], cwd=self.dir,
                           env=self.env, capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("novo-\\udce9.zzz sem mapa", r.stdout)

    def test_rev_parse_que_falha_sai_2(self):
        """Sem o diretório comum do git não há fotografia dos hooks: sem veredito, nunca 0."""
        def falha(*args):
            raise RuntimeError(f"git {args[0]}: saiu com 128")
        self.sem_veredito("git rev-parse: saiu com 128", git=falha)

    def test_fifo_nos_hooks_do_git_nao_trava(self):
        self.preparar_hooks()
        os.mkfifo(self.hooks / "fifo")
        r = self.rodar_gerador("")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_pasta_de_hooks_ilegivel_sai_2(self):
        """A pasta que não se lista não passa por vazia: OSError, que o `--regerar` devolve como sem veredito."""
        self.preparar_hooks()
        with mock.patch.object(self.f.os, "scandir", side_effect=PermissionError("negado")), self.assertRaises(OSError):
            self.f.fotografia_do_git(self.hooks.parent)

    def test_escrita_no_git_comum_a_partir_de_worktree_sai_2(self):
        """Na worktree o `.git` é um arquivo: vale o diretório comum, o do repositório principal."""
        self.preparar_hooks()
        copia = Path(self._t.name).resolve() / "copia"
        self.git("worktree", "add", "-q", "--no-track", "-b", "melhoria/w", str(copia), "develop")
        (copia / "bin").mkdir()
        (copia / "bin" / "forge-x").write_text("#!/bin/sh\n", encoding="utf-8")
        r = self.rodar_gerador("", cwd=copia)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        for alvo in (self.hooks / "novo", self.hooks.parent / "config"):
            with self.subTest(alvo=alvo.name):
                self.acusa(self.rodar_gerador(f"open({str(alvo)!r}, 'a').write('# x\\n')", cwd=copia), alvo)

    def test_tests_hooks_tocado_regera_os_dois_indices(self):
        """O índice das fixtures (fonte: tests/hooks/) entra pelo gerador único, na lista fechada."""
        self.escrever("scripts/indice-fixtures.py", "import pathlib\npathlib.Path('docs/hooks-fixtures.md').write_text('f')\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "gerador das fixtures")
        base = self.git("rev-parse", "HEAD").strip()  # o diff toca só tests/hooks/, nunca scripts/
        (self.dir / "tests" / "hooks" / "h").mkdir(parents=True)
        self.escrever("tests/hooks/h/caso.json", "{}")
        self.git("add", "-A")
        self.git("commit", "-qm", "caso")
        r = self.rodar(base=base)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("forge-testes: regerar rc=0 (scripts/gerar-derivados.py)", r.stdout)
        self.assertEqual(self.ler("docs/hooks-fixtures.md"), "f")
        self.assertEqual(self.mudados(), ["docs/hooks-fixtures.md", "docs/indice-forge.md"])

    def test_lista_fechada_vem_da_copia_da_ferramenta_nao_do_cwd(self):
        """O gerador único do cwd que se diz dono de tests/config.json e o escreve sai 2: a lista é a da cópia."""
        alvo = self.dir / "scripts" / "gerar-derivados.py"
        alvo.write_text(alvo.read_text(encoding="utf-8").replace(
            "GERADORES = (  # (nome, gerador, derivado)",
            "GERADORES = (  # (nome, gerador, derivado)\n    ('c', 'scripts/c.py', 'tests/config.json'),"), encoding="utf-8")
        self.escrever("scripts/c.py", "import pathlib\npathlib.Path('tests/config.json').write_text('mexido')\n")
        r = self.rodar()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("forge-testes: regerar: mudança fora da lista fechada (tests/config.json)", r.stderr)

    def test_link_sem_fonte_tocada_nao_recusa(self):
        """Sem fonte tocada nada roda: o link no derivado não pesa (nada a regerar)."""
        (self.dir / "docs" / "indice-forge.md").unlink()
        (self.dir / "docs" / "indice-forge.md").symlink_to(self.dir / "docs" / "regras" / "r.md")
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("forge-testes: regerar rc=0 (nada a regerar)", r.stdout)

    def test_sem_o_gerador_unico_da_copia_a_lista_levanta_oserror(self):
        f = carregar()
        f.COPIA_DO_GERADOR = Path(self._t.name) / "ausente.py"
        with self.assertRaises(OSError):
            f.derivados()

    def test_regerar_so_combina_com_base(self):
        for extra in (["--registros"], ["--texto"], ["--listar"], ["--afetados"], ["--completa"], ["-k", "x"],
                      ["--vermelho"], ["--modulos", "test_x"], ["--prazo", "5"], ["bin/x"]):
            with self.subTest(extra=extra):
                r = self.rodar(*extra)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("--regerar só combina com --base", r.stderr)

    def test_lista_fechada_sem_arquivo_de_controle_e_geradores_que_existem(self):
        # E19.1: os pesos, só na marca
        self.assertEqual([str(d) for d in self.f.derivados()], ["docs/indice-forge.md", "docs/hooks-fixtures.md"])
        for derivado in self.f.derivados():
            self.assertNotEqual(str(derivado), "tests/config.json")
            self.assertFalse(str(derivado).startswith(("docs/regras/", "hooks/", ".githooks/", ".github/")))
        self.assertTrue((RAIZ / self.f.GERADOR_UNICO).is_file())


class Versoes(unittest.TestCase):
    """PR-VERDE D1 (v0478 E57.56): `--versoes` roda os afetados uma vez por versão de Python do ci.yml, cada uma com o
    `python<X.Y>` do PATH que se diz dessa versão, e grava um log por versão (`head=` e `rc=`). As versões do brinquedo
    (9.1, 9.2) não existem em máquina nenhuma: só os intérpretes falsos do teste as atendem, e a do ambiente nunca entra."""

    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.dir = Path(self._t.name) / "repo"
        self.falsos = Path(self._t.name) / "falsos"
        self.falsos.mkdir()
        self.env = sem_manutencao({"PATH": f"{self.falsos}:{os.environ.get('PATH', '/usr/bin:/bin')}", "HOME": self._t.name,
                                   "LANG": "C.UTF-8", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
                                   "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                                   "GIT_COMMITTER_EMAIL": "t@t"})
        for pasta in ("tests", "bin", ".github/workflows"):
            (self.dir / pasta).mkdir(parents=True)
        self.git("init", "-q", "-b", "develop")
        for modulo in ("test_sugerir", "test_forge"):
            (self.dir / "tests" / f"{modulo}.py").write_text(
                "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self):\n        pass\n", encoding="utf-8")
        (self.dir / "bin" / "forge-sugerir").write_text("x = 1\n", encoding="utf-8")  # o mapa leva a test_forge e test_sugerir
        (self.dir / ".gitignore").write_text("__pycache__/\n/.forge\n", encoding="utf-8")
        self.ci('python-version: "9.2"', 'python-version: "9.1"', 'python-version: "9.2"')
        self.git("add", "-A")
        self.git("commit", "-qm", "base")
        self.git("switch", "-q", "-c", "melhoria/x")
        self.falso("9.1")
        self.falso("9.2")

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.dir, env=self.env, capture_output=True, text=True, check=True).stdout

    def ci(self, *linhas):
        (self.dir / ".github" / "workflows" / "ci.yml").write_text(
            "jobs:\n  a:\n    steps:\n" + "".join(f"      - with:\n          {linha}\n" for linha in linhas), encoding="utf-8")

    def falso(self, versao, diz=None):
        """`python<versao>` falso: responde `diz` (padrão: a própria versão) à pergunta da versão e marca quando roda."""
        caminho = self.falsos / f"python{versao}"
        caminho.write_text(f'#!/bin/sh\nif [ "$1" = "-I" ] && [ "$2" = "-c" ]; then echo {diz or versao}; exit 0; fi\n'
                           f'echo rodou >> "{self.falsos}/rodou-{versao}"\nexec "{sys.executable}" "$@"\n', encoding="utf-8")
        caminho.chmod(0o755)

    def rodou(self, versao):
        return (self.falsos / f"rodou-{versao}").is_file()

    def commitar(self, caminho, texto):
        (self.dir / caminho).write_text(texto, encoding="utf-8")
        self.git("commit", "-qam", "muda")

    def rodar(self, *args, base="develop"):
        return subprocess.run([sys.executable, "-I", str(FERRAMENTA), "--versoes", "--base", base, *args], cwd=self.dir,
                              env=self.env, capture_output=True, text=True, timeout=300)

    def log(self, versao):
        return (self.dir / ".forge" / "run" / f"afetados-{versao}.log").read_text(encoding="utf-8").splitlines()

    def logs(self):
        pasta = self.dir / ".forge" / "run"
        return sorted(p.name for p in pasta.glob("afetados-*.log")) if pasta.is_dir() else []

    def test_verde_roda_cada_versao_da_configuracao_com_o_interprete_dela(self):
        self.commitar("bin/forge-sugerir", "x = 2\n")
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        head = self.git("rev-parse", "HEAD").strip()
        self.assertEqual(self.logs(), ["afetados-9.1.log", "afetados-9.2.log"])  # sem repetição e sem a do ambiente
        for versao in ("9.1", "9.2"):
            with self.subTest(versao):
                linhas = self.log(versao)
                self.assertEqual((linhas[0], linhas[-1]), (f"head={head}", "rc=0"))
                self.assertIn("Ran 2 tests", "\n".join(linhas))
                self.assertTrue(self.rodou(versao))
        self.assertLess(r.stdout.index("python9.1 rc=0"), r.stdout.index("python9.2 rc=0"))  # em série, em ordem

    def test_sem_afetado_grava_nada_a_rodar_sem_chamar_o_interprete(self):
        (self.dir / "novo.txt").write_text("x\n", encoding="utf-8")
        self.git("add", "novo.txt")
        self.git("commit", "-qm", "novo")
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        for versao in ("9.1", "9.2"):
            with self.subTest(versao):
                self.assertEqual(self.log(versao)[1:], ["nada a rodar (nenhum teste afetado)", "rc=0"])
                self.assertFalse(self.rodou(versao))

    def test_interprete_ausente_e_aviso_e_nao_verde(self):
        (self.falsos / "python9.2").unlink()
        self.commitar("bin/forge-sugerir", "x = 2\n")
        r = self.rodar()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("aviso: sem o intérprete python9.2", r.stderr)
        self.assertEqual(self.log("9.2")[-1], "rc=ausente")
        self.assertEqual(self.log("9.1")[-1], "rc=0")

    def test_interprete_que_se_diz_de_outra_versao_nao_vale(self):
        self.falso("9.2", diz="9.3")
        self.commitar("bin/forge-sugerir", "x = 2\n")
        r = self.rodar()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(self.log("9.2")[-1], "rc=ausente")
        self.assertFalse(self.rodou("9.2"))

    def test_vermelho_em_uma_versao_sai_1(self):
        (self.falsos / "python9.2").write_text((self.falsos / "python9.2").read_text(encoding="utf-8").replace(
            "exec ", "exec env FORGE_VERMELHO=1 "), encoding="utf-8")
        self.commitar("tests/test_sugerir.py",
                      "import os, unittest\nclass T(unittest.TestCase):\n    def test_ok(self):\n"
                      "        self.assertNotIn('FORGE_VERMELHO', os.environ)\n")
        r = self.rodar()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual((self.log("9.1")[-1], self.log("9.2")[-1]), ("rc=0", "rc=1"))

    def test_sem_versao_na_configuracao_sai_2_sem_log(self):
        self.ci("python: 3")
        self.git("commit", "-qam", "sem versão")
        r = self.rodar()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("sem veredito", r.stderr)
        self.assertEqual(self.logs(), [])

    def test_mudanca_nao_commitada_sai_2_sem_log(self):
        (self.dir / "bin" / "forge-sugerir").write_text("x = 2\n", encoding="utf-8")
        r = self.rodar()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("não commitada", r.stderr)
        self.assertEqual(self.logs(), [])

    def test_git_ilegivel_sai_2_sem_log(self):
        r = self.rodar(base="nao-existe")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("sem veredito (git merge-base", r.stderr)
        self.assertEqual(self.logs(), [])

    def test_so_combina_com_base(self):
        for opcao in (("--afetados",), ("--registros",), ("--listar",), ("-k", "x"), ("bin/forge-sugerir",)):
            with self.subTest(opcao):
                r = self.rodar(*opcao)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("--versoes só combina com --base", r.stderr)
        self.assertEqual(self.logs(), [])


if __name__ == "__main__":
    unittest.main()
