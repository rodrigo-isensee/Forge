"""bin/forge-abrir-pr (O2-ABRIR-PR-UNICO, PR1 a PR3): confere mutantes e catraca e só então cria o PR, sempre em rascunho;
sem --corpo, monta a descrição pelo modelo do PR com as seções dadas."""
import hashlib
import importlib.machinery
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import remoto_sem_manutencao, sem_manutencao  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401  (guarda do .git/config comum)
from trocar_texto import trocar  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
FERRAMENTA = RAIZ / "bin" / "forge-abrir-pr"
CORPO = ("## Projeto de origem\nForge: melhoria da própria fábrica, sem projeto de fora.\n\n"
         "## Como medir\nRodar o teste do comando e ver o código de saída 0 e o rascunho criado.\n")
MODELO = ("## Projeto de origem\n<!-- c -->\n\n## Situação observada\n<!-- c -->\n\n## O que muda\n<!-- c -->\n\n"
          "## Como medir\n<!-- c -->\n\n## Sem teste\n<!-- c -->\n\n## Checklist\n- [ ] a\n")
SECOES = ("antes do primeiro cabeçalho\n## Projeto de origem\nForge: melhoria da própria fábrica, sem projeto de fora.\n\n"
          "## Como medir\nRodar o teste do comando e ver o código de saída 0 e o rascunho criado.\n")
GH_FALSO = "#!/bin/sh\nprintf '%s\\n' \"$*\" >> \"$GH_LOG\"\ncat > \"$GH_CORPO\"\nexit \"${GH_RC:-0}\"\n"


class Repo(unittest.TestCase):
    """Repositório temporário com origin, modelo do PR e um gh falso que grava as chamadas e o corpo."""
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.dir = Path(t.name) / "repo"
        falsos = Path(t.name) / "falsos"
        falsos.mkdir()
        (falsos / "gh").write_text(GH_FALSO, encoding="utf-8")
        (falsos / "gh").chmod(0o755)
        self.log = Path(t.name) / "gh.log"
        self.corpo_gh = Path(t.name) / "gh.corpo"
        self.origem = Path(t.name) / "origem.git"
        self.env = sem_manutencao({"PATH": f"{falsos}:{os.environ.get('PATH', '/usr/bin:/bin')}", "HOME": t.name,
                                   "LANG": "C.UTF-8", "GH_LOG": str(self.log), "GH_CORPO": str(self.corpo_gh), "GIT_CONFIG_GLOBAL": "/dev/null",
                                   "GIT_CONFIG_SYSTEM": "/dev/null", "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                                   "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"})
        self.dir.mkdir()
        self.git("init", "-q", "-b", "develop")
        (self.dir / ".github").mkdir()
        (self.dir / ".github" / "pull_request_template.md").write_text(MODELO, encoding="utf-8")
        self.git("add", ".github")
        self.git("commit", "-q", "-m", "base")
        subprocess.run(["git", "init", "-q", "--bare", str(self.origem)], env=self.env, capture_output=True, check=True)
        remoto_sem_manutencao(self.origem)
        self.git("remote", "add", "origin", str(self.origem))
        self.git("switch", "-q", "-c", "melhoria/x")
        (self.dir / "corpo.md").write_text(CORPO, encoding="utf-8")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.dir, env=self.env, capture_output=True, check=True)

    def salvar(self, de):
        (self.dir / "tests" / "mutantes").mkdir(parents=True, exist_ok=True)
        (self.dir / "lib.py").write_text("x = 1\nif x > 9:\n    x = 2\n", encoding="utf-8")
        spec = {"pedido": "x", "mutantes": [{"id": "M1", "guarda": "o limite de x", "arquivo": "lib.py", "de": de,
                                             "para": "if x > 1:", "testes": ["tests.test_x.T.test_a"]}]}
        (self.dir / "tests" / "mutantes" / "x.json").write_text(json.dumps(spec), encoding="utf-8")
        self.git("add", "lib.py", "tests")
        self.git("commit", "-qm", "c")
        self.git("push", "-q", "origin", "melhoria/x")

    def abrir(self, *extra, rc_gh="0", cwd=None, env=None, entrada=None, corpo=("--corpo", "corpo.md")):
        return subprocess.run([sys.executable, "-I", str(FERRAMENTA), "x", *corpo, "--titulo", "feat: x", *extra], cwd=cwd or self.dir, env={**self.env, "GH_RC": rc_gh, **(env or {})},
                              capture_output=True, text=True, timeout=300, input=entrada)

    def chamadas_do_gh(self):
        return self.log.read_text(encoding="utf-8").splitlines() if self.log.exists() else []


class AbrirPr(Repo):
    def test_tudo_verde_cria_o_pr_sempre_em_rascunho(self):
        self.salvar("if x > 9:")
        r = self.abrir()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.chamadas_do_gh(), ["pr create --draft --base develop --head melhoria/x --title feat: x "
                                                 "--body-file -"])
        self.assertEqual(self.corpo_gh.read_text(encoding="utf-8"), CORPO)
        self.assertIn("PR em rascunho aberto para melhoria/x", r.stdout)

    def test_de_subpasta_o_gh_recebe_o_corpo_conferido(self):
        self.salvar("if x > 9:")
        (self.dir / "corpo.md").write_text(CORPO.split("## Como medir")[0], encoding="utf-8")  # o da raiz reprova
        (self.dir / "sub").mkdir()
        (self.dir / "sub" / "corpo.md").write_text(CORPO, encoding="utf-8")
        r = self.abrir(cwd=self.dir / "sub")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.corpo_gh.read_text(encoding="utf-8"), CORPO)

    def test_corpo_traco_e_recusado_sem_gh(self):
        self.salvar("if x > 9:")
        (self.dir / "-").write_text(CORPO, encoding="utf-8")
        r = self.abrir("--corpo", "-", entrada=CORPO.split("## Como medir")[0])
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("--corpo - não vale", r.stderr)
        self.assertEqual(self.chamadas_do_gh(), [])

    def test_catraca_roda_sem_github_token(self):
        self.test_catraca_regras_vermelha_sai_1_sem_gh(env={"GITHUB_TOKEN": "t", "GITHUB_REPOSITORY": "d/r", "PR_NUMBER": "1",
                                                            "HEAD_SHA": "0" * 40, "HTTPS_PROXY": "http://127.0.0.1:9"})
        r = self.ultimo
        self.assertNotIn("API do GitHub", r.stdout + r.stderr)  # com o token, a catraca consultaria a API do rótulo

    def test_remoto_diferente_do_head_sai_1_sem_gh(self):
        self.salvar("if x > 9:")
        self.git("push", "-q", "origin", "melhoria/x:refs/heads/a/refs/heads/melhoria/x")  # o ls-remote casa pelo fim
        casos = {"ausente no origin, só a ref que termina igual e aponta o HEAD":
                 lambda: self.git("push", "-q", "origin", "--delete", "melhoria/x"),
                 "push pendente": lambda: (self.git("push", "-q", "origin", "melhoria/x"),
                                           self.git("commit", "-q", "--allow-empty", "-m", "novo"))}
        for nome, preparar in casos.items():
            with self.subTest(nome):
                preparar()
                r = self.abrir()
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn("remoto: origin/melhoria/x", r.stdout)
                self.assertEqual(self.chamadas_do_gh(), [])

    def test_fora_de_repositorio_sai_2_sem_gh(self):
        fora = self.dir.parent / "fora"
        fora.mkdir()
        (fora / "corpo.md").write_text(CORPO, encoding="utf-8")
        r = self.abrir(cwd=fora)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("fora de um repositório git", r.stderr)
        self.assertEqual(self.chamadas_do_gh(), [])

    def test_spec_de_mutante_desatualizada_sai_1_com_a_linha_mutante_e_sem_gh(self):
        self.salvar("if x > 8:")
        r = self.abrir()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("mutante: tests/mutantes/x.json: M1 · o trecho aparece 0 vezes em lib.py", r.stdout)
        self.assertIn("nada foi criado", r.stdout)
        self.assertEqual(self.chamadas_do_gh(), [])

    def test_spec_quebrada_no_commit_e_mexida_so_na_arvore_sai_1_sem_gh(self):
        """Sondas S2 e S3 da segurança (v049): o portão julga o commit do PR (--rev HEAD), não a árvore de trabalho."""
        self.salvar("if x > 8:")
        spec = self.dir / "tests" / "mutantes" / "x.json"  # S1 (o --rev HEAD do forge-mutante): Conferir, test_forge_mutante
        casos = {"S2: spec corrigida só na árvore": lambda: spec.write_text(trocar(
                     spec.read_text(encoding="utf-8"), "if x > 8:", "if x > 9:"), encoding="utf-8"),
                 "S3: spec apagada só na árvore": spec.unlink}
        for nome, mexer in casos.items():
            with self.subTest(nome):
                self.git("checkout", "--", "tests")
                mexer()
                r = self.abrir()
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn("mutante: tests/mutantes/x.json: M1 · o trecho aparece 0 vezes em lib.py", r.stdout)
                self.assertEqual(self.chamadas_do_gh(), [])

    def test_corpo_sem_como_medir_sai_1_com_r_contrib_e_sem_gh(self):
        self.salvar("if x > 9:")
        (self.dir / "corpo.md").write_text(CORPO.split("## Como medir")[0], encoding="utf-8")
        r = self.abrir()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("catraca pr-texto: R-CONTRIB: PR sem a seção 'Como medir' preenchida", r.stdout)
        self.assertNotIn("catraca regras:", r.stdout)
        self.assertEqual(self.chamadas_do_gh(), [])

    def test_catraca_regras_vermelha_sai_1_sem_gh(self, env=None):
        self.salvar("if x > 9:")
        (self.dir / "bin").mkdir()
        chave = "ANTHROPIC_" + "API_KEY"  # custo em bin/: a catraca reprova sem liberação
        (self.dir / "bin" / "x").write_text(f"#!/bin/sh\necho ${chave}\n", encoding="utf-8")
        self.git("add", "bin")
        self.git("commit", "-qm", "custo")
        self.git("push", "-q", "origin", "melhoria/x")
        r = self.ultimo = self.abrir(env=env)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("catraca regras: R-CUSTO", r.stdout)
        self.assertEqual(self.chamadas_do_gh(), [])

    def test_gh_que_falha_sai_1(self):
        self.salvar("if x > 9:")
        r = self.abrir(rc_gh="1")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("o gh pr create saiu com 1", r.stderr)

    def test_entrada_invalida_sai_2_sem_gh(self):
        self.salvar("if x > 9:")
        casos = {"base que não existe": ("--base", "nao-existe"), "corpo ausente": ("--corpo", "nada.md")}
        for nome, extra in casos.items():
            with self.subTest(nome):
                r = self.abrir(*extra)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        r = subprocess.run([sys.executable, "-I", str(FERRAMENTA), "X Y", "--corpo", "corpo.md", "--titulo", "t"],
                           cwd=self.dir, env=self.env, capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("pedido inválido", r.stderr)
        self.git("switch", "-q", "--detach")
        r = self.abrir()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("ou a branch atual", r.stderr)
        self.assertEqual(self.chamadas_do_gh(), [])


class CorpoPeloModelo(Repo):
    """PR2: sem --corpo, as seções dadas (--secoes ARQUIVO e --secao TÍTULO=TEXTO) preenchem o modelo do PR."""
    def setUp(self):
        super().setUp()
        (self.dir / "secoes.md").write_text(SECOES, encoding="utf-8")

    def test_sem_corpo_o_rascunho_sai_com_o_modelo_preenchido(self):
        self.salvar("if x > 9:")
        r = self.abrir("--etapa", "E1", "--secao", "Situação observada= nada montava o corpo ",
                       "--secao", "O que muda=o corpo sai do modelo", corpo=("--secoes", "secoes.md"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.corpo_gh.read_text(encoding="utf-8"),
                         "## Projeto de origem\nForge: melhoria da própria fábrica, sem projeto de fora.\n\n"
                         "## Situação observada\nnada montava o corpo\n\n"
                         "## O que muda\no corpo sai do modelo\n\nPedido: x · etapa E1\n\n- `lib.py`\n- `tests/mutantes/x.json`\n\n"
                         "## Como medir\nRodar o teste do comando e ver o código de saída 0 e o rascunho criado.\n\n"
                         "## Checklist\n- [ ] a\n")

    def test_modelo_do_forge_sem_texto_nas_secoes_opcionais_abre_o_pr(self):
        """PR-REVERSAO-E-CANO (v049 C1): `Critério de reversão` e `O que não foi verificado` vazias não barram a abertura."""
        modelo = (RAIZ / ".github" / "pull_request_template.md").read_text(encoding="utf-8")
        (self.dir / ".github" / "pull_request_template.md").write_text(modelo, encoding="utf-8")
        self.git("commit", "-qam", "modelo do Forge")
        self.salvar("if x > 9:")
        r = self.abrir("--secao", "Situação observada=nada montava", corpo=("--secoes", "secoes.md"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        corpo = self.corpo_gh.read_text(encoding="utf-8")
        for t in ("Critério de reversão", "O que não foi verificado"):
            self.assertRegex(corpo, rf"(?m)^## {t}\n\s*^## ")  # fica vazia, sem o comentário do modelo

    def test_sem_etapa_o_que_muda_traz_so_o_pedido_e_os_arquivos(self):
        self.salvar("if x > 9:")
        r = self.abrir("--secao", "Situação observada=nada montava", corpo=("--secoes", "secoes.md"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("## O que muda\nPedido: x\n\n- `lib.py`\n", self.corpo_gh.read_text(encoding="utf-8"))

    def test_so_a_opcao_sem_arquivo_de_secoes_basta(self):
        self.salvar("if x > 9:")
        r = self.abrir("--secao", "Projeto de origem=Forge: melhoria da própria fábrica, sem projeto de fora.",
                       "--secao", "Situação observada=nada", "--secao", "Como medir=Rodar o teste do comando e ver o rc 0.",
                       corpo=())
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("## Situação observada\nnada\n", self.corpo_gh.read_text(encoding="utf-8"))

    def test_secao_que_falta_sai_1_com_a_lista_sem_gh(self):
        self.salvar("if x > 9:")
        casos = {"vazia pela opção": (("--secao", "Situação observada= "), "Situação observada"),
                 "sem igual": (("--secao", "Situação observada"), "Situação observada"),
                 "nenhuma dada": ((), "Projeto de origem, Situação observada, Como medir")}
        for nome, (extra, lista) in casos.items():
            with self.subTest(nome):
                r = self.abrir(*extra, corpo=("--secoes", "secoes.md") if extra else ())
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn(f"forge-abrir-pr: x: faltam seções do modelo (--secoes ou --secao): {lista}", r.stdout)
                self.assertEqual(self.chamadas_do_gh(), [])

    def test_corpo_junto_de_secoes_sai_2_sem_gh(self):
        self.salvar("if x > 9:")
        for extra in (("--secoes", "secoes.md"), ("--secao", "Como medir=algo")):
            with self.subTest(extra):
                r = self.abrir(*extra)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("--corpo não se junta", r.stderr)
        self.assertEqual(self.chamadas_do_gh(), [])

    def test_sem_modelo_ou_sem_arquivo_de_secoes_sai_2_sem_gh(self):
        self.salvar("if x > 9:")
        r = self.abrir("--secao", "Situação observada=nada", corpo=("--secoes", "nada.md"))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("não li o corpo nada.md", r.stderr)
        (self.dir / ".github" / "pull_request_template.md").unlink()
        r = self.abrir("--secao", "Situação observada=nada", corpo=("--secoes", "secoes.md"))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("não li o modelo .github/pull_request_template.md", r.stderr)
        self.assertEqual(self.chamadas_do_gh(), [])



class CartaoNoCorpo(Repo):
    """QUADRO-ATUALIZADO-PELO-MERGE (b): cada --cartao vira a linha `Cartão: <ID>` que o forge-fechar lê no corpo do PR."""
    def test_pelo_modelo_o_que_muda_traz_a_linha_do_cartao_sem_repetir(self):
        self.salvar("if x > 9:")
        (self.dir / "secoes.md").write_text(SECOES, encoding="utf-8")
        r = self.abrir("--etapa", "E1", "--cartao", "C-1", "--cartao", "C-1", "--cartao", "D.2",
                       "--secao", "Situação observada=nada", corpo=("--secoes", "secoes.md"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("## O que muda\nPedido: x · etapa E1\nCartão: C-1\nCartão: D.2\n\n- `lib.py`\n",
                      self.corpo_gh.read_text(encoding="utf-8"))

    def test_com_corpo_a_linha_entra_no_fim_so_se_falta(self):
        self.salvar("if x > 9:")
        (self.dir / "corpo.md").write_text(CORPO + "\nCartão: C-1\n", encoding="utf-8")
        r = self.abrir("--cartao", "C-1", "--cartao", "D-2")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.corpo_gh.read_text(encoding="utf-8"), CORPO + "\nCartão: C-1\n\nCartão: D-2\n")

    def test_sem_cartao_o_corpo_dado_segue_igual(self):
        self.salvar("if x > 9:")
        r = self.abrir()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.corpo_gh.read_text(encoding="utf-8"), CORPO)

    def test_cartao_fora_da_forma_sai_2_sem_gh(self):
        self.salvar("if x > 9:")
        for ruim in ("-C", "C 1", "C/1", "a" * 81, ""):
            with self.subTest(ruim):
                r = self.abrir(f"--cartao={ruim}")
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("cartão fora da forma", r.stderr)
        self.assertEqual(self.chamadas_do_gh(), [])
        self.assertEqual(self.abrir("--cartao", "a" * 80).returncode, 0)


BRIEF = "Pedido: x\n\n## Entregar\n- o item (E1)\n- arquivos: lib.py, bin/\n\n## Pronto quando\n- PQ-1 (cmd): `true`\n"
ACEITOS = ("tests/test_a.py", "tests/mutantes/x-2.json", "changelog.d/x.md", "docs/reviews/x.md", "docs/qa/x.md",
           "docs/security/x.md", "docs/devops/x.md", "docs/indice-forge.md", "docs/hooks-fixtures.md", "bin/y")
FORA = ("outro.py", "tests/mutantes/y.json", "tests/test_dir/b.py", "docs/reviewsx/x.md", "docs/indice-forge.md.bak",
        "docs/devops/run.sh", "docs/reviews/x.py", "docs/security/sub/x.md", "tests/mutantes/x0-y.json")


def carregar(nome, caminho):
    carregador = importlib.machinery.SourceFileLoader(nome, str(caminho))
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader(nome, carregador))
    carregador.exec_module(modulo)
    return modulo


class BriefSelado(Repo):
    """Base sem casos: o brief selado em `<fábrica>/docs/briefs/`, com o selo no pedido `x` da mesma fábrica, fora do repositório."""
    def setUp(self):
        super().setUp()
        fabrica = self.dir.parent / "fabrica"
        (fabrica / "docs" / "briefs").mkdir(parents=True)
        (fabrica / "docs" / "pedidos").mkdir()
        self.brief = fabrica / "docs" / "briefs" / "x-tech-lead-1.md"
        self.selar(BRIEF)

    def selar(self, texto):
        self.brief.write_text(texto, encoding="utf-8")
        sha = hashlib.sha256(texto.encode("utf-8")).hexdigest()
        (self.brief.parent.parent / "pedidos" / "x.md").write_text(
            f"# Pedido x\n\n## Histórico\n- 2026-11-29 10:00: brief selado docs/briefs/x-tech-lead-1.md {sha}\n", encoding="utf-8")

    def commitar(self, nomes):
        for i, nome in enumerate(nomes, 2):
            (self.dir / nome).parent.mkdir(parents=True, exist_ok=True)
            spec = json.loads((self.dir / "tests" / "mutantes" / "x.json").read_text(encoding="utf-8"))  # spec válida:
            spec["mutantes"][0]["id"] = f"M{i}"  # o --conferir lê todas e acusa id repetido no pedido (v049 E1.878)
            (self.dir / nome).write_text(json.dumps(spec) if nome.endswith(".json") else "x\n", encoding="utf-8")
        self.git("add", *nomes)
        self.git("commit", "-qm", "arquivos")
        self.git("push", "-q", "origin", "melhoria/x")

REMEDIO_DO_ORACULO = "; é o oráculo do portão e só entra declarado no brief"


class ArquivosDoBrief(BriefSelado):
    """PR3: com --brief selado, o diff tem de caber na linha `arquivos:` do brief, fora testes, mutantes, fragmento, pareceres e
    derivados."""
    def test_tudo_declarado_ou_aceito_cria_o_rascunho(self):
        self.salvar("if x > 9:")
        self.commitar(ACEITOS)
        r = self.abrir("--brief", str(self.brief))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(len(self.chamadas_do_gh()), 1)

    def test_arquivo_fora_da_linha_sai_1_com_a_lista_sem_gh(self):
        self.salvar("if x > 9:")
        self.commitar(ACEITOS + FORA)
        r = self.abrir("--brief", str(self.brief))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        acusados = sorted(ln.split()[1] for ln in r.stdout.splitlines() if ln.startswith("brief: "))
        self.assertEqual(acusados, sorted(FORA))
        self.assertIn("brief: outro.py fora da linha arquivos: do brief", r.stdout)
        self.assertEqual(self.chamadas_do_gh(), [])

    def test_oraculo_fora_da_linha_sai_1_sem_gh(self):
        """O oráculo é do portão: como no `forge-check entrega`, só entra declarado, mesmo presente no head."""
        self.salvar("if x > 9:")
        self.commitar(("tests/test_a.py", "tests/test_oraculo_x.py"))
        r = self.abrir("--brief", str(self.brief))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual([ln for ln in r.stdout.splitlines() if ln.startswith("brief: ")],
                         [f"brief: tests/test_oraculo_x.py fora da linha arquivos: do brief{REMEDIO_DO_ORACULO}"])
        self.assertEqual(self.chamadas_do_gh(), [])

    def test_renomeacao_acusa_a_origem_fora_da_linha_sem_gh(self):
        """Sonda S1 da revisão de segurança (05c0896): repo do teste com fora.py na base; na branch `git mv fora.py bin/fora.py`, commit, push; `forge-abrir-pr x --corpo corpo.md --titulo 'feat: x' --brief brief.md` (arquivos: lib.py, bin/)"""
        self.git("switch", "-q", "develop")
        (self.dir / "fora.py").write_text("x = 1\n", encoding="utf-8")
        self.git("add", "fora.py")
        self.git("commit", "-qm", "fora na base")
        self.git("switch", "-q", "melhoria/x")
        self.git("merge", "-q", "develop")
        self.salvar("if x > 9:")
        (self.dir / "bin").mkdir()
        self.git("mv", "fora.py", "bin/fora.py")
        self.git("commit", "-qm", "renomeia")
        self.git("push", "-q", "origin", "melhoria/x")
        r = self.abrir("--brief", str(self.brief))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("brief: fora.py fora da linha arquivos:", r.stdout)
        self.assertNotIn("brief: bin/fora.py", r.stdout)
        self.assertEqual(self.chamadas_do_gh(), [])

    def test_brief_fora_de_docs_briefs_sai_1_sem_gh(self):
        (self.dir / "brief.md").write_text("Pedido: x\n\n## Entregar\n- o item (E1)\n- arquivos: *\n", encoding="utf-8")
        self.salvar("if x > 9:")
        self.commitar(("outro.py",))
        r = self.abrir("--brief", "brief.md")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("brief: o brief não está em docs/briefs/", r.stdout)
        self.assertEqual(self.chamadas_do_gh(), [])

    def test_brief_mudado_depois_do_selo_sai_1_sem_gh(self):
        self.brief.write_text(trocar(BRIEF, "lib.py, bin/", "*"), encoding="utf-8")
        self.salvar("if x > 9:")
        self.commitar(("outro.py",))
        r = self.abrir("--brief", str(self.brief))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("mudou depois do selo", r.stdout)
        self.assertNotIn("brief: outro.py", r.stdout)
        self.assertEqual(self.chamadas_do_gh(), [])

    def test_sem_brief_o_diff_nao_e_conferido(self):
        self.salvar("if x > 9:")
        self.commitar(FORA)
        r = self.abrir()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("brief:", r.stdout)

    def test_arquivo_aplicado_pelo_dono_nao_acusa_e_mudado_depois_acusa(self):
        """ABRIR-PR-ROTULO-ANTES-DO-PR (v048 E14.1396): a linha `patch do dono aplicado` do Histórico isenta como no `forge-check entrega`."""
        self.salvar("if x > 9:")
        self.commitar(("outro.py",))
        sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.dir, env=self.env, capture_output=True, text=True,
                             check=True).stdout.strip()
        pedido = self.brief.parent.parent / "pedidos" / "x.md"
        selo = pedido.read_text(encoding="utf-8").split("## Histórico\n")[1]
        pedido.write_text(f"# Pedido x\n\n## Decisões\n- DECISÃO DO DONO: aplicar outro.py do commit {sha}.\n\n## Histórico\n{selo}"
                          f"- 2026-12-02 11:35: patch do dono aplicado outro.py commit {sha}\n", encoding="utf-8")
        r = self.abrir("--brief", str(self.brief))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("brief:", r.stdout)
        (self.dir / "outro.py").write_text("y\n", encoding="utf-8")
        self.git("commit", "-qam", "muda depois do dono")
        self.git("push", "-q", "origin", "melhoria/x")
        r = self.abrir("--brief", str(self.brief))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("brief: outro.py fora da linha arquivos: do brief", r.stdout)
        self.assertEqual(len(self.chamadas_do_gh()), 1)

    def test_brief_ilegivel_sai_2_sem_gh(self):
        self.salvar("if x > 9:")
        r = self.abrir("--brief", "nada.md")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("ou o brief: FileNotFoundError", r.stderr)
        self.assertEqual(self.chamadas_do_gh(), [])


FORA_DO_UTF8 = os.fsdecode(b"bin/a\xff.py")
INVISIVEL = "tem caractere de controle, separador Unicode ou byte fora do UTF-8: renomeie o arquivo"


class NomesDoDiff(BriefSelado):
    """v052 E900.252: a abertura lê os nomes do diff separados por NUL, como a entrega. Nome com acento, aspas ou barra invertida
    que o brief declara passa; nome com controle, separador Unicode ou byte fora do UTF-8 é falta mesmo em pasta declarada."""

    def setUp(self):
        super().setUp()
        self.salvar("if x > 9:")

    def head(self):
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.dir, env=self.env, capture_output=True, text=True,
                              check=True).stdout.strip()

    def abrir_declarando(self, declarados, nomes):
        self.selar(trocar(BRIEF, "lib.py, bin/", declarados))
        self.commitar(nomes)
        return self.abrir("--brief", str(self.brief))

    def abrir_pelo_modelo(self):
        (self.dir / "secoes.md").write_text(SECOES, encoding="utf-8")
        r = self.abrir("--secao", "Situação observada=nada", corpo=("--secoes", "secoes.md"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return self.corpo_gh.read_text(encoding="utf-8")

    def faltas_do_brief(self, r):
        """As linhas `brief:` da recusa, partidas só na quebra de linha; confere que o gh não foi chamado."""
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(self.chamadas_do_gh(), [])
        return [x for x in r.stdout.split("\n") if x.startswith("brief: ")]

    def recusados(self, declarados, faltas):
        """Cada nome é o único caso no diff e a recusa traz só a linha `brief:` dele, sem chamar o gh."""
        inicio = self.head()
        for nome, falta in faltas.items():
            with self.subTest(ascii(nome)):
                self.assertEqual(self.faltas_do_brief(self.abrir_declarando(declarados, (nome,))), [falta])
            self.git("reset", "-q", "--hard", inicio)
            self.git("push", "-qf", "origin", "melhoria/x")

    def test_b1_nome_declarado_com_acento_aspas_ou_barra_invertida_abre(self):
        nomes = ("ação.py", "bin/ação.py", 'a"b.py', "a\\b.py")
        r = self.abrir_declarando('lib.py, bin/, ação.py, a"b.py, a\\b.py', nomes)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(len(self.chamadas_do_gh()), 1)
        corpo = self.abrir_pelo_modelo()
        for nome in nomes:
            self.assertIn(f"- `{nome}`\n", corpo)

    def test_b2_parte_do_nome_declarada_nao_libera_o_nome(self):
        nfd = unicodedata.normalize("NFD", "ação.py")
        nomes = ('a"b.py', '"lib.py"', "a b.py", nfd)
        self.recusados(f"lib.py, a, b.py, {unicodedata.normalize('NFC', nfd)}", {n: f"brief: {n} fora da linha arquivos: do brief" for n in nomes})

    def test_b3_espaco_na_ponta_do_nome_nao_some(self):
        self.git("config", "core.quotePath", "false")
        self.recusados("lib.py, zz.py", {n: f"brief: {n} fora da linha arquivos: do brief" for n in ("zz.py ", " zz.py", "zz.py\u00a0")})

    def test_b4_b5_separador_quebra_ou_tabulacao_nao_parte_o_nome(self):
        self.git("config", "core.quotePath", "false")
        separadores = ("\u2028", "\u2029", "\u0085", "\n", "\t")
        self.recusados("lib.py, zz.py, bin/", {f"zz.py{x}bin/y": f"brief: zz.py\\u{ord(x):04x}bin/y {INVISIVEL}" for x in separadores})

    def test_b6_b7_controle_em_pasta_declarada_parecer_ou_teste_e_falta(self):
        casos = {"bin/a\nb.py": "bin/a\\u000ab.py", "bin/a\u2028b.py": "bin/a\\u2028b.py", "bin/a\u2029b.py": "bin/a\\u2029b.py",
                 "bin/a\u202eb.py": "bin/a\\u202eb.py", "tests/test_a\nb.py": "tests/test_a\\u000ab.py",
                 "docs/qa/a\nb.md": "docs/qa/a\\u000ab.md"}
        self.recusados("lib.py, bin/", {n: f"brief: {m} {INVISIVEL}" for n, m in casos.items()})

    def test_b8_byte_fora_do_utf8_em_pasta_declarada_e_falta_legivel(self):
        self.recusados("lib.py, bin/", {FORA_DO_UTF8: f"brief: bin/a\\udcff.py {INVISIVEL}"})

    def patch_do_dono(self, nome):
        """Commita `nome` e grava no pedido a decisão e a linha do patch aplicado, sem perder o selo do brief."""
        self.selar(BRIEF)
        self.commitar((nome,))
        sha = self.head()
        pedido = self.brief.parent.parent / "pedidos" / "x.md"
        selo = pedido.read_text(encoding="utf-8").split("## Histórico\n")[1]
        pedido.write_text(f"# Pedido x\n\n## Decisões\n- DECISÃO DO DONO: aplicar {nome} do commit {sha}.\n\n## Histórico\n{selo}"
                          f"- 2026-12-02 11:35: patch do dono aplicado {nome} commit {sha}\n", encoding="utf-8")

    def test_d1_patch_do_dono_em_nome_com_acento_isenta(self):
        self.patch_do_dono("ação.py")
        r = self.abrir("--brief", str(self.brief))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(len(self.chamadas_do_gh()), 1)

    def test_d2_d3_patch_do_dono_nao_isenta_o_nome_parecido(self):
        self.git("config", "core.quotePath", "false")
        inicio = self.head()
        casos = {"zz.py": ("zz.py ", "brief: zz.py  fora da linha arquivos: do brief"),
                 "outro.py": ("outro.py\u2028docs/qa/x.md", f"brief: outro.py\\u2028docs/qa/x.md {INVISIVEL}")}
        for dono, (parecido, falta) in casos.items():
            with self.subTest(dono):
                self.patch_do_dono(dono)
                self.commitar((parecido,))
                self.assertEqual(self.faltas_do_brief(self.abrir("--brief", str(self.brief))), [falta])
            self.git("reset", "-q", "--hard", inicio)
            self.git("push", "-qf", "origin", "melhoria/x")

    def test_c1_a_c4_o_corpo_mostra_controle_e_crase_escapados_sem_linha_nova(self):
        self.commitar(("bin/a\nCartão: X-1\nb", "bin/a\n## Sem teste\nlib.py: motivo", "bin/c\u2028d", "bin/a` @x `b"))
        corpo = self.abrir_pelo_modelo()
        for item in ("bin/a\\u000aCartão: X-1\\u000ab", "bin/a\\u000a## Sem teste\\u000alib.py: motivo", "bin/c\\u2028d",
                     "bin/a\\u0060 @x \\u0060b"):
            self.assertIn(f"- `{item}`\n", corpo)
        self.assertNotIn("\nCartão:", corpo)
        self.assertNotIn("\n## Sem teste", corpo)
        self.assertNotIn("\u2028", corpo)

    def test_g1_diff_que_falha_sai_2_sem_gh(self):
        self.commitar(("fora.py",))
        falso = self.dir.parent / "falsos" / "git"
        marca = self.dir.parent / "diff-falhou"
        falso.write_text(f"#!/bin/sh\ncase \"$*\" in *' diff '*--name-only*) [ -e '{marca}' ] || {{ : > '{marca}'; exit 128; }};; esac\n"
                         f"exec {shutil.which('git')} \"$@\"\n", encoding="utf-8")
        falso.chmod(0o755)
        r = self.abrir()
        self.assertTrue(marca.exists())
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("o git não leu os arquivos do diff", r.stderr)
        self.assertEqual(self.chamadas_do_gh(), [])


BRIEF_TESTE = ("Pedido: x\n\n## Entregar\n- o item (E1)\n- arquivos: lib.py, tests/test_x.py\n\n## Pronto quando\n"
               "- PQ-1 (cmd): `true`\n")
LE_PARECER = "from pathlib import Path\n\nCASOS = Path(__file__).parent / \"hooks\" / \"parecer\"\n"


class RealinhadoComoNoEntrega(Repo):
    """O2 PR4c (v049 E1.456): o `escopo_declarado` recebe a raiz, o head e o merge-base, como no `forge-check entrega`: a spec de outro
    pedido realinhada e o caso de hook que o teste declarado lê entram; a spec nova de outro pedido e o caso de outra pasta seguem faltas."""
    def setUp(self):
        super().setUp()
        fabrica = self.dir.parent / "fabrica"
        (fabrica / "docs" / "briefs").mkdir(parents=True)
        (fabrica / "docs" / "pedidos").mkdir()
        self.brief = fabrica / "docs" / "briefs" / "x-tech-lead-2.md"
        self.brief.write_text(BRIEF_TESTE, encoding="utf-8")
        sha = hashlib.sha256(BRIEF_TESTE.encode("utf-8")).hexdigest()
        (fabrica / "docs" / "pedidos" / "x.md").write_text(
            f"# Pedido x\n\n## Histórico\n- 2026-12-05 10:00: brief selado docs/briefs/x-tech-lead-2.md {sha}\n", encoding="utf-8")
        self.git("switch", "-q", "develop")
        (self.dir / "tests" / "mutantes").mkdir(parents=True)
        (self.dir / "lib.py").write_text("x = 1\nif x > 9:\n    x = 2\n", encoding="utf-8")
        self.spec_y(["tests.test_x.T.test_a"])
        self.git("add", "lib.py", "tests")
        self.git("commit", "-qm", "spec de outro pedido na base")
        self.git("switch", "-q", "melhoria/x")
        self.git("merge", "-q", "develop")
        self.salvar("if x > 9:")

    def spec_y(self, testes, nome="v048-y.json"):
        spec = {"pedido": "v048", "mutantes": [{"id": "M1", "guarda": "o limite de x", "arquivo": "lib.py", "de": "if x > 9:",
                                                "para": "if x > 1:", "testes": testes}]}
        (self.dir / "tests" / "mutantes" / nome).write_text(json.dumps(spec), encoding="utf-8")

    def enviar(self, *nomes):
        self.git("add", *nomes)
        self.git("commit", "-qm", "realinha")
        self.git("push", "-q", "origin", "melhoria/x")

    def test_sonda_da_e1_454_spec_realinhada_e_caso_lido_criam_o_rascunho(self):
        """Sonda da E1.454 (triagem v049, item 2): spec `tests/mutantes/v048-y.json` realinhada e `tests/hooks/parecer/c1.json` lido
        pelo teste declarado; o `entrega` aceita os dois e o `forge-abrir-pr` dava `brief: ... fora da linha arquivos:`."""
        self.spec_y(["tests.test_x.T.test_b"])
        (self.dir / "tests" / "test_x.py").write_text(LE_PARECER, encoding="utf-8")
        (self.dir / "tests" / "hooks" / "parecer").mkdir(parents=True)
        (self.dir / "tests" / "hooks" / "parecer" / "c1.json").write_text("{}\n", encoding="utf-8")
        self.enviar("tests")
        r = self.abrir("--brief", str(self.brief))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("brief:", r.stdout)
        self.assertEqual(len(self.chamadas_do_gh()), 1)

    def test_spec_nova_de_outro_pedido_e_caso_de_outra_pasta_seguem_faltas(self):
        """Ataque A1: o merge-base, não o head, é a base da spec realinhada; a spec que só existe no head não entra. A2: só a pasta lida."""
        self.spec_y(["tests.test_x.T.test_a"], "v048-z.json")
        (self.dir / "tests" / "test_x.py").write_text(LE_PARECER, encoding="utf-8")
        (self.dir / "tests" / "hooks" / "outra").mkdir(parents=True)
        (self.dir / "tests" / "hooks" / "outra" / "c1.json").write_text("{}\n", encoding="utf-8")
        self.enviar("tests")
        r = self.abrir("--brief", str(self.brief))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        acusados = sorted(ln.split()[1] for ln in r.stdout.splitlines() if ln.startswith("brief: "))
        self.assertEqual(acusados, ["tests/hooks/outra/c1.json", "tests/mutantes/v048-z.json"])
        self.assertEqual(self.chamadas_do_gh(), [])


    def commitar_na_base(self, nome):
        """`tests/<nome>` commitado na develop e trazido para a branch, com outro módulo que fica."""
        self.git("switch", "-q", "develop")
        for arquivo in (nome, "test_fica.py"):
            (self.dir / "tests" / arquivo).write_text("x = 1\n", encoding="utf-8")
        self.git("add", "tests")
        self.git("commit", "-qm", "teste na base")
        self.git("switch", "-q", "melhoria/x")
        self.git("merge", "-q", "develop")

    def apagar(self, nome):
        self.commitar_na_base(nome)
        self.git("rm", "-q", f"tests/{nome}")
        (self.dir / "tests" / "test_novo.py").write_text("x = 1\n", encoding="utf-8")  # a catraca recusa o total de módulos cair
        self.git("add", "tests/test_novo.py")
        self.git("commit", "-qm", "troca")
        self.git("push", "-q", "origin", "melhoria/x")
        return self.abrir("--brief", str(self.brief))

    def test_teste_removido_fora_do_brief_e_falta(self):
        """v052 E900.181: o `entrega` recusa o teste que sumiu do head sem a linha `arquivos:`; a abertura diz o mesmo."""
        r = self.apagar("test_velho.py")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual([ln for ln in r.stdout.splitlines() if ln.startswith("brief: ")],
                         ["brief: tests/test_velho.py fora da linha arquivos: do brief; o teste saiu ou mudou de nome: devolva-o ou peça "
                          "um brief selado que declare este nome"])
        self.assertEqual(self.chamadas_do_gh(), [])

    def test_teste_removido_declarado_no_brief_passa(self):
        r = self.apagar("test_x.py")  # o BRIEF_TESTE o declara
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("brief:", r.stdout)
        self.assertEqual(len(self.chamadas_do_gh()), 1)

    def test_teste_novo_ou_alterado_fora_do_brief_segue_aceito(self):
        self.commitar_na_base("test_velho.py")
        for nome in ("test_velho.py", "test_novo.py"):
            (self.dir / "tests" / nome).write_text("x = 2\n", encoding="utf-8")
        self.enviar("tests")
        r = self.abrir("--brief", str(self.brief))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("brief:", r.stdout)
        self.assertEqual(len(self.chamadas_do_gh()), 1)

    def test_so_o_teste_removido_exige_declaracao(self):
        """Parecer e spec do pedido que o HEAD não tem seguem sempre aceitos (v052 E900.181: a exceção é só do `tests/test_*.py`)."""
        fc = carregar("forge_check", RAIZ / "bin" / "forge-check")
        fora_do_brief = carregar("forge_abrir_pr", FERRAMENTA).fora_do_brief
        self.assertEqual(fora_do_brief(fc, BRIEF_TESTE, "melhoria/x", "x", ["docs/reviews/sumiu.md", "tests/mutantes/x-sumiu.json"],
                                       raiz=self.dir, mb="HEAD"), [])


class ForaDoBriefDireto(unittest.TestCase):
    """Sonda S1 do review (05c0896), chamada direto na função: código sob pasta de parecer e spec de outro pedido são faltas."""
    def test_sonda_s1_do_review(self):
        fc = carregar("forge_check", RAIZ / "bin" / "forge-check")
        fora_do_brief = carregar("forge_abrir_pr", FERRAMENTA).fora_do_brief
        faltas = fora_do_brief(fc, "## Entregar\n- x (E1)\n- arquivos: lib.py\n", "melhoria/x", "v048",
                              ["docs/devops/run.sh", "docs/reviews/x.py", "tests/mutantes/v0480-y.json", "bin/z"])
        self.assertEqual(faltas, [f"brief: {n} fora da linha arquivos: do brief"
                                  for n in ("docs/devops/run.sh", "docs/reviews/x.py", "tests/mutantes/v0480-y.json", "bin/z")])

    def faltas_dos_testes(self, arquivos):
        """As faltas de um oráculo e de dois outros testes (um só com nome parecido), com a linha `arquivos:` dada."""
        fc = carregar("forge_check", RAIZ / "bin" / "forge-check")
        return carregar("forge_abrir_pr", FERRAMENTA).fora_do_brief(
            fc, f"## Entregar\n- x (E1)\n- arquivos: {arquivos}\n", "melhoria/x", "v052",
            ["tests/test_oraculo_x.py", "tests/test_a.py", "tests/test_oraculos.py"])

    def test_oraculo_fora_do_brief_e_falta_e_outro_teste_nao(self):
        self.assertEqual(self.faltas_dos_testes("lib.py"),
                         [f"brief: tests/test_oraculo_x.py fora da linha arquivos: do brief{REMEDIO_DO_ORACULO}"])

    def test_oraculo_declarado_no_brief_passa(self):
        self.assertEqual(self.faltas_dos_testes("lib.py, tests/test_oraculo_x.py"), [])

    def test_git_que_falha_na_isencao_do_dono_nao_isenta(self):
        """A isenção que volta com o git falho (`escopo: o git falhou`, bloqueante) não tira o arquivo do brief: falha fechada."""
        aplicados_pelo_dono = carregar("forge_abrir_pr", FERRAMENTA).aplicados_pelo_dono

        class FcFalso:
            def __init__(self, isencao):
                self.isencao = isencao

            def patches_do_dono(self, texto):
                return {"a.py": ["0" * 40], "b.py": ["1" * 40]}, []

            def git(self, raiz, *args):
                return 0, "f" * 40

            def isencao_do_dono(self, raiz, pid, texto, shas, nome, base_sha, head, base_ref):
                return (self.isencao(nome) if shas else None), []

        def ok(nome):
            return f"escopo: ok (patch do dono) {nome}", False

        def falhou(nome):
            return f"escopo: o git falhou (patch do dono) {nome}", True

        self.assertEqual(aplicados_pelo_dono(FcFalso(ok), ".", "x", "", ["a.py", "b.py", "c.py"], "m", "origin/develop"), {"a.py", "b.py"})
        self.assertEqual(aplicados_pelo_dono(FcFalso(falhou), ".", "x", "", ["a.py", "b.py", "c.py"], "m", "origin/develop"), set())


FALTA_UTF8 = "catraca regras: não li um nome ou arquivo do diff fora do UTF-8"
LATIN1 = "# ação\n".encode("latin-1")


class FaltaForaDoUtf8(Repo):
    """v052 E900.299: a falta por conteúdo fora do UTF-8 diz qual arquivo do diff corrigir."""

    def setUp(self):
        super().setUp()
        self.salvar("if x > 9:")

    def commitar_bytes(self, conteudos):
        for nome, conteudo in conteudos.items():
            (self.dir / nome).write_bytes(conteudo)
            self.git("add", nome)
        self.git("commit", "-qm", "bytes")
        self.git("push", "-q", "origin", "melhoria/x")

    def falta(self):
        r = self.abrir()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(self.chamadas_do_gh(), [])
        return [x for x in r.stdout.split("\n") if x.startswith(FALTA_UTF8)]

    def test_arquivo_latin1_sai_nomeado_e_o_utf8_nao(self):
        self.commitar_bytes({"latin.txt": LATIN1, "certo.txt": "ação\n".encode()})
        self.assertEqual(self.falta(), [f"{FALTA_UTF8}: latin.txt"])

    def test_nome_com_caractere_oculto_sai_escapado(self):
        self.commitar_bytes({"a\u202eb.txt": LATIN1})
        self.assertEqual(self.falta(), [f"{FALTA_UTF8}: a\\u202eb.txt"])

    def test_latin1_apagado_que_so_existe_na_base_tambem_e_nomeado(self):
        self.git("switch", "-q", "develop")
        (self.dir / "agents").mkdir()
        (self.dir / "agents" / "antigo.md").write_bytes(LATIN1)
        self.git("add", "agents")
        self.git("commit", "-qm", "latin-1 na base")
        self.git("switch", "-q", "melhoria/x")
        self.git("merge", "-q", "--no-edit", "develop")
        self.git("rm", "-q", "agents/antigo.md")
        self.commitar_bytes({})
        self.assertEqual(self.falta(), [f"{FALTA_UTF8}: agents/antigo.md"])

    def test_a_lista_para_em_cinco_arquivos(self):
        self.commitar_bytes({f"l{i}.txt": LATIN1 for i in range(7)})
        self.assertEqual(self.falta(), [f"{FALTA_UTF8}: l0.txt, l1.txt, l2.txt, l3.txt, l4.txt (e mais 2)"])

    def test_sem_arquivo_achado_a_falta_continua(self):
        class Quebra:
            def main(self, argv):
                b"\xe7".decode("utf-8")

        abrir = carregar("forge_abrir_pr", FERRAMENTA)
        fc = carregar("forge_check", RAIZ / "bin" / "forge-check")
        with unittest.mock.patch.dict(os.environ):
            faltas = abrir.rodar_catraca(Quebra(), "regras", self.dir, "HEAD", "", fc, ["lib.py"])
        self.assertEqual(faltas, [FALTA_UTF8])


class RotuloDepoisDoPr(Repo):
    """ABRIR-PR-ROTULO-ANTES-DO-PR (v048 E14.1396): mudança em arquivo protegido só espera o rótulo do dono, que só existe com o PR:
    abre em rascunho com aviso; a catraca do CI segue esperando o rótulo. Outra violação junto segue barrando."""
    def setUp(self):
        super().setUp()
        self.git("switch", "-q", "develop")
        (self.dir / "tests").mkdir()
        (self.dir / "tests" / "catraca.py").write_text("x = 1\n", encoding="utf-8")  # na base: a regra dos protegidos vale
        (self.dir / ".githooks").mkdir()
        (self.dir / ".githooks" / "pre-push").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        self.git("add", "tests", ".githooks")
        self.git("commit", "-qm", "catraca na base")
        self.git("switch", "-q", "melhoria/x")
        self.git("merge", "-q", "develop")
        self.salvar("if x > 9:")
        (self.dir / ".githooks" / "pre-push").write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        self.git("commit", "-qam", "protegido")
        self.git("push", "-q", "origin", "melhoria/x")

    def test_so_o_rotulo_ausente_abre_em_rascunho_com_aviso(self):
        r = self.abrir()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("só falta o rótulo `afrouxa-regra` do dono (.githooks/pre-push)", r.stdout)
        self.assertIn("a catraca do CI espera o rótulo antes do merge", r.stdout)
        self.assertEqual(self.chamadas_do_gh(), ["pr create --draft --base develop --head melhoria/x --title feat: x "
                                                 "--body-file -"])

    def test_linha_de_aviso_da_catraca_nao_conta_como_violacao(self):
        catraca = carregar("catraca", RAIZ / "tests" / "catraca.py")
        so_falta_o_rotulo = carregar("forge_abrir_pr", FERRAMENTA).so_falta_o_rotulo
        protegido = catraca.msg_protegido(".githooks/pre-push")
        self.assertEqual(so_falta_o_rotulo(catraca, ["catraca: confira no parecer (valor esperado trocado)", protegido]),
                         [".githooks/pre-push"])
        self.assertEqual(so_falta_o_rotulo(catraca, [protegido, catraca.msg_falha_git("diff")]), [])
        self.assertEqual(so_falta_o_rotulo(catraca, ["catraca: saiu vermelha sem violação listada"]), [])

    def test_outra_violacao_junto_do_protegido_barra_sem_gh(self):
        (self.dir / "bin").mkdir()
        chave = "ANTHROPIC_" + "API_KEY"  # custo em bin/: o rótulo não libera
        (self.dir / "bin" / "x").write_text(f"#!/bin/sh\necho ${chave}\n", encoding="utf-8")
        self.git("add", "bin")
        self.git("commit", "-qm", "custo")
        self.git("push", "-q", "origin", "melhoria/x")
        r = self.abrir()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("catraca regras: R-CONFORMIDADE: mudança em .githooks/pre-push", r.stdout)
        self.assertIn("catraca regras: R-CUSTO", r.stdout)
        self.assertNotIn("só falta o rótulo", r.stdout)
        self.assertEqual(self.chamadas_do_gh(), [])


class ConflitoComABase(Repo):
    """ABRIR-PR-E-ENVIO-COM-CONFLITO-SEM-CI (v049 E1.846): a branch que conflita com a base não vira PR (o GitHub não dispara o
    CI de PR em conflito); o `git merge-tree --write-tree` que falha não vira conflito falso, mas também não deixa abrir."""
    def em_conflito(self, nomes=("c.txt",)):
        for n in nomes:
            (self.dir / n).write_text("da branch\n", encoding="utf-8")
        self.git("add", "--", *nomes)
        self.git("commit", "-qm", "branch")
        self.git("switch", "-q", "develop")
        for n in nomes:
            (self.dir / n).write_text("da base\n", encoding="utf-8")
        self.git("add", "--", *nomes)
        self.git("commit", "-qm", "base andou")
        self.git("switch", "-q", "melhoria/x")

    def git_falso(self, rc, erro):
        """`git` no PATH que responde ao merge-tree com o código dado e repassa o resto ao git de verdade."""
        falso = Path(self.env["PATH"].split(":")[0]) / "git"
        falso.write_text(f"#!/bin/sh\nfor a in \"$@\"; do [ \"$a\" = merge-tree ] && {{ echo '{erro}' >&2; exit {rc}; }}; done\n"
                         f"exec {shutil.which('git')} \"$@\"\n", encoding="utf-8")
        falso.chmod(0o755)

    def test_branch_em_conflito_sai_1_com_os_arquivos_e_sem_gh(self):
        self.em_conflito()
        self.salvar("if x > 9:")
        r = self.abrir()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("conflito com develop: c.txt", r.stdout)
        self.assertEqual(self.chamadas_do_gh(), [])

    def test_base_andada_sem_conflito_abre_o_rascunho(self):
        self.salvar("if x > 9:")
        self.git("switch", "-q", "develop")
        (self.dir / "outro.txt").write_text("só na base\n", encoding="utf-8")
        self.git("add", "outro.txt")
        self.git("commit", "-qm", "base andou")
        self.git("switch", "-q", "melhoria/x")
        r = self.abrir()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("conflito", r.stdout)
        self.assertEqual(len(self.chamadas_do_gh()), 1)

    def test_merge_tree_que_falha_nao_vira_conflito_e_nao_abre(self):
        self.salvar("if x > 9:")
        casos = {"git sem --write-tree": ("129", "usage: git merge-tree"), "erro de leitura com rc 1": ("1", "fatal: not something")}
        for nome, (rc, erro) in casos.items():
            with self.subTest(nome):
                self.git_falso(rc, erro)
                r = self.abrir()
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn("não consegui provar o conflito com develop", r.stdout)
                self.assertNotIn("conflito com develop:", r.stdout)
                self.assertEqual(self.chamadas_do_gh(), [])

    def test_nomes_sem_controle_e_cortados_em_5(self):
        self.em_conflito(("a\x1bb\nc", "f1", "f2", "f3", "f4", "f5"))
        self.salvar("if x > 9:")
        r = self.abrir()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        linha = next(ln for ln in r.stdout.splitlines() if ln.startswith("conflito com develop:"))
        self.assertIn("conflito com develop: a?b?c, f1, f2, f3, f4 (e mais 1)", linha)
        self.assertNotIn("\x1b", r.stdout)
        self.assertEqual(self.chamadas_do_gh(), [])

    def test_nome_com_c1_e_formato_invisivel_sai_sem_eles(self):
        """Sonda S1 da segurança (d59b376): o CSI de 8 bits (U+009B, C1) e a inversão bidi (U+202E, Cf) viram `?`."""
        self.em_conflito(("a\u009b31mB‮C",))
        self.salvar("if x > 9:")
        r = self.abrir()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("conflito com develop: a?31mB?C:", r.stdout)
        self.assertNotIn("\u009b", r.stdout)
        self.assertNotIn("‮", r.stdout)
        self.assertEqual(self.chamadas_do_gh(), [])

    def test_merge_tree_recebe_end_of_options_antes_da_base_e_do_head(self):
        """A1 do review (82317aa9): a base e o HEAD vão ao merge-tree depois do `--end-of-options`, que os impede de virar opção."""
        self.salvar("if x > 9:")
        registro = self.dir.parent / "merge-tree.args"
        falso = Path(self.env["PATH"].split(":")[0]) / "git"
        falso.write_text(f"#!/bin/sh\nfor a in \"$@\"; do [ \"$a\" = merge-tree ] && printf '%s\\n' \"$@\" > '{registro}'; done\n"
                         f"exec {shutil.which('git')} \"$@\"\n", encoding="utf-8")
        falso.chmod(0o755)
        r = self.abrir()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        args = registro.read_text(encoding="utf-8").splitlines()
        self.assertEqual(args[-3:], ["--end-of-options", "develop", "HEAD"])

    def test_merge_union_da_branch_nao_esconde_o_conflito(self):
        """E1.1377 (A1 e S7 dos ataques 295): o `.gitattributes` da branch com `merge=union` não torna limpo o conflito; os atributos
        da mescla vêm da árvore vazia (`--attr-source`)."""
        (self.dir / ".gitattributes").write_text("c.txt merge=union\n", encoding="utf-8")
        self.git("add", ".gitattributes")
        self.em_conflito()
        self.salvar("if x > 9:")
        r = self.abrir()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("conflito com develop: c.txt", r.stdout)
        self.assertEqual(self.chamadas_do_gh(), [])

    def test_merge_union_sem_conflito_abre_o_rascunho(self):
        """Controle do E1.1377: o `--attr-source` da árvore vazia não inventa conflito na branch com `merge=union`."""
        (self.dir / ".gitattributes").write_text("c.txt merge=union\n", encoding="utf-8")
        self.git("add", ".gitattributes")
        self.git("commit", "-qm", "atributos")
        self.salvar("if x > 9:")
        self.git("switch", "-q", "develop")
        (self.dir / "outro.txt").write_text("só na base\n", encoding="utf-8")
        self.git("add", "outro.txt")
        self.git("commit", "-qm", "base andou")
        self.git("switch", "-q", "melhoria/x")
        r = self.abrir()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("conflito", r.stdout)
        self.assertEqual(len(self.chamadas_do_gh()), 1)

    def test_base_que_comeca_por_traco_nao_vira_opcao(self):
        self.salvar("if x > 9:")
        r = self.abrir("--base=-x")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertEqual(self.chamadas_do_gh(), [])

    def test_mutante_e_catraca_seguem_na_frente_do_conflito(self):
        self.em_conflito()
        self.salvar("if x > 8:")
        r = self.abrir()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        linhas = r.stdout.splitlines()
        mutante = next(i for i, ln in enumerate(linhas) if ln.startswith("mutante:"))
        conflito = next(i for i, ln in enumerate(linhas) if ln.startswith("conflito com develop:"))
        self.assertLess(mutante, conflito)
        self.assertEqual(self.chamadas_do_gh(), [])


TESTE_Y = ("import unittest\n\n\nclass T(unittest.TestCase):\n    def test_a(self):\n        self.assertEqual(1, 1)\n\n"
           "    def test_c(self):\n        self.assertEqual(3, 3)\n")


SEM_BRIEF = "forge-abrir-pr: aviso: nenhum brief selado de código para melhoria/x; o escopo do diff não foi conferido"  # v052 E900.860


def aviso_do_rascunho(motivos):
    return (f"forge-abrir-pr: aviso: só falta o rótulo `afrouxa-regra` do dono ({motivos}), que só existe com o PR; "
            "abre em rascunho e a catraca do CI espera o rótulo antes do merge")


class TesteApagadoDepoisDoPr(Repo):
    """E1.1974: teste apagado ou renomeado também só espera o rótulo `afrouxa-regra` do dono, que só existe com o PR: abre em
    rascunho com aviso, e a catraca do CI segue esperando o rótulo. Outra violação junto segue barrando (ataques A1 a A6)."""
    def setUp(self):
        super().setUp()
        self.git("switch", "-q", "develop")
        (self.dir / "tests").mkdir()
        (self.dir / "tests" / "test_y.py").write_text(TESTE_Y, encoding="utf-8")
        self.git("add", "tests")
        self.git("commit", "-qm", "teste na base")
        self.git("switch", "-q", "melhoria/x")
        self.git("merge", "-q", "develop")
        self.salvar("if x > 9:")

    def mudar_teste(self, de, para):
        arq = self.dir / "tests" / "test_y.py"
        arq.write_text(trocar(arq.read_text(encoding="utf-8"), de, para), encoding="utf-8")
        self.git("commit", "-qam", "teste mudado")
        self.git("push", "-q", "origin", "melhoria/x")

    def avisos(self, r):
        return [ln for ln in r.stdout.splitlines() if ln.startswith("forge-abrir-pr: aviso:")]

    def test_a1_so_o_teste_renomeado_abre_em_rascunho_com_aviso(self):
        self.mudar_teste("def test_a(self):\n        self.assertEqual(1, 1)", "def test_b(self):\n        self.assertEqual(2, 2)")
        r = self.abrir()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("só falta o rótulo `afrouxa-regra` do dono (tests/test_y.py::T.test_a)", r.stdout)
        self.assertEqual(self.avisos(r), [aviso_do_rascunho("tests/test_y.py::T.test_a"), SEM_BRIEF])  # sem queda, igual ao de antes (E1.2083)
        self.assertEqual(self.chamadas_do_gh(), ["pr create --draft --base develop --head melhoria/x --title feat: x "
                                                 "--body-file -"])

    def test_a2_teste_apagado_com_as_quedas_da_contagem_abre_em_rascunho(self):
        self.mudar_teste("    def test_c(self):\n        self.assertEqual(3, 3)\n", "")
        r = self.abrir()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("só falta o rótulo `afrouxa-regra` do dono (tests/test_y.py::T.test_c)", r.stdout)
        quedas = ("testes `test_*` caíram de 2 para 1; asserções em tests/ caíram de 2 para 1; "
                  "testes `test_*` que o `discover` da suíte vê caíram de 2 para 1")
        self.assertEqual(self.avisos(r), [aviso_do_rascunho("tests/test_y.py::T.test_c")  # as 3 quedas, na ordem (E1.2083)
                                          + f"; o rótulo cobre também as quedas de contagem: {quedas}", SEM_BRIEF])
        self.assertEqual(len(self.chamadas_do_gh()), 1)

    def test_a3_outra_violacao_junto_do_teste_apagado_barra_sem_gh(self):
        (self.dir / "bin").mkdir()
        chave = "ANTHROPIC_" + "API_KEY"  # custo em bin/: o rótulo não libera
        (self.dir / "bin" / "x").write_text(f"#!/bin/sh\necho ${chave}\n", encoding="utf-8")
        self.git("add", "bin")
        self.mudar_teste("    def test_c(self):\n        self.assertEqual(3, 3)\n", "")
        r = self.abrir()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("catraca regras: R-CONFORMIDADE: o teste tests/test_y.py::T.test_c foi apagado ou renomeado", r.stdout)
        self.assertIn("catraca regras: R-CUSTO", r.stdout)
        self.assertNotIn("só falta o rótulo", r.stdout)
        self.assertEqual(self.chamadas_do_gh(), [])

    def test_a4_teste_afrouxado_sem_apagar_barra_sem_gh(self):
        self.mudar_teste("        self.assertEqual(3, 3)\n", "        pass\n")
        r = self.abrir()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("catraca regras: R-CONFORMIDADE: asserções em tests/ caíram de", r.stdout)
        self.assertNotIn("só falta o rótulo", r.stdout)
        self.assertEqual(self.chamadas_do_gh(), [])

    def test_a5_linha_parecida_ou_queda_sem_teste_apagado_nao_libera(self):
        catraca = carregar("catraca", RAIZ / "tests" / "catraca.py")
        so_falta_o_rotulo = carregar("forge_abrir_pr", FERRAMENTA).so_falta_o_rotulo
        apagado = catraca._msg_afrouxado("tests/test_y.py", "T.test_c", ["foi apagado ou renomeado"])
        queda = ("R-CONFORMIDADE: testes `test_*` caíram de 2 para 1. Por quê: teste que some deixa a regra sem proteção. "
                 "Corrigir: restaure os testes ou peça o rótulo ao dono (docs/regras/R-CONFORMIDADE.md)")
        assercoes = trocar(queda, "testes `test_*` caíram", "asserções em tests/ caíram")
        self.assertEqual(so_falta_o_rotulo(catraca, [queda, apagado, assercoes]), ["tests/test_y.py::T.test_c"])
        self.assertEqual(so_falta_o_rotulo(catraca, [queda]), [])
        self.assertEqual(so_falta_o_rotulo(catraca, [assercoes]), [])
        protegido = catraca.msg_protegido(".githooks/pre-push")
        self.assertEqual(so_falta_o_rotulo(catraca, [protegido, queda]), [])  # a queda sem teste apagado que a explique
        self.assertEqual(so_falta_o_rotulo(catraca, [protegido, assercoes]), [])
        self.assertEqual(so_falta_o_rotulo(catraca, [trocar(apagado, "Corrigir: restaure", "Corrigir: apague")]), [])
        afrouxado = catraca._msg_afrouxado("tests/test_y.py", "T.test_c", ["foi apagado ou renomeado", "perdeu asserção"])
        self.assertEqual(so_falta_o_rotulo(catraca, [afrouxado]), [])

    def test_a6_queda_maior_que_os_testes_apagados_barra(self):
        catraca = carregar("catraca", RAIZ / "tests" / "catraca.py")
        so_falta_o_rotulo = carregar("forge_abrir_pr", FERRAMENTA).so_falta_o_rotulo
        apagado = catraca._msg_afrouxado("tests/test_y.py", "T.test_c", ["foi apagado ou renomeado"])
        queda = ("R-CONFORMIDADE: testes `test_*` que o `discover` da suíte vê caíram de 3 para 1. Por quê: x. Corrigir: y "
                 "(docs/regras/R-CONFORMIDADE.md)")
        self.assertEqual(so_falta_o_rotulo(catraca, [apagado, queda]), [])
        self.assertEqual(so_falta_o_rotulo(catraca, [apagado, trocar(queda, "de 3 para", "de 2 para")]), ["tests/test_y.py::T.test_c"])
        assercoes = trocar(trocar(queda, "testes `test_*` que o `discover` da suíte vê", "asserções em tests/"), "de 3 para", "de 9 para")
        self.assertEqual(so_falta_o_rotulo(catraca, [apagado, assercoes]), ["tests/test_y.py::T.test_c"])  # sem teto por teste

    def test_a7_teste_renomeado_junto_do_protegido_abre_com_os_dois_no_aviso(self):
        catraca = carregar("catraca", RAIZ / "tests" / "catraca.py")
        so_falta_o_rotulo = carregar("forge_abrir_pr", FERRAMENTA).so_falta_o_rotulo
        linhas = [catraca.msg_protegido(".githooks/pre-push"),
                  catraca._msg_afrouxado("tests/test_y.py", "T.test_a", ["foi apagado ou renomeado"])]
        self.assertEqual(so_falta_o_rotulo(catraca, linhas), [".githooks/pre-push", "tests/test_y.py::T.test_a"])


if __name__ == "__main__":
    unittest.main()
