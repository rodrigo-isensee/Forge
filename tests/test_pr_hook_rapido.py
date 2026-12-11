"""PR-HOOK-RAPIDO (E2.117, v047): o hook `parecer` decide o `gh pr ready` (3 s) e o `gh pr merge` (8 s) no prazo com a máquina carregada.

1. O resultado que o `forge-check pr` gravou (PR-HOOK-PRAZO) vale também como atalho no `gh pr ready` e no `gh pr merge`, preso ao head
   e à base: o aprovado do mesmo head libera sem refazer a checagem; o reprovado recusa; head ou base diferente roda a conferência de
   hoje (falha fechada), e o prazo vencido nela diz o comando que grava o resultado.
2. O `forge-check` lê os documentos de uma `ref` em lote (`textos_da_arvore`: um `ls-tree` e um `cat-file --batch`), no lugar de um
   `git show` por arquivo (medido: 3029 chamadas git e 18,6 s antes; 299 e 3,8 s depois, no mesmo `forge-check pr`).

Os testes que provam "só lê" rodam o hook com o `cmd_pr` e o `pedidos_da_branch` trocados por uma saída 97 (`REFEZ`)."""
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_forge import ambiente_limpo, git  # noqa: E402
import apoio_copia_do_plugin as cp  # noqa: E402
import test_hooks  # noqa: E402
from test_hooks import FIXTURES, Fixture, modulos_dos_hooks, montar_proc, rodar  # noqa: E402
import test_pr_hook_prazo  # noqa: E402 - o módulo, não a classe: a classe importada rodaria de novo aqui
from test_pr_hook_prazo import registros  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

READY = FIXTURES / "parecer" / "forge-clone-pr-ready-com-parecer-libera.json"
COMANDOS = {"ready": "gh pr ready feature/x --repo rodrigo-isensee/Forge",
            "merge": "gh pr merge feature/x --repo rodrigo-isensee/Forge --merge"}


class AtalhoDoReadyEDoMerge(unittest.TestCase):
    _pasta_temporaria = test_hooks.Hooks._pasta_temporaria
    hook_so_lendo = test_pr_hook_prazo.PrHookPrazo.hook_so_lendo
    hook_lento = test_pr_hook_prazo.PrHookPrazo.hook_lento

    def montar(self, acao, com_resultado=True):
        """O clone do Forge com os três pareceres aprovados (review, QA e segurança, E1.363) de feature/x (pedido p1, base develop) e a entrada `gh pr <acao>`."""
        dados = json.loads(READY.read_text(encoding="utf-8"))
        self.assertNotIn("resultado_do_pr", dados)
        if com_resultado:
            dados["resultado_do_pr"] = {"pedido": "p1", "base": "develop"}
        dados["entrada"]["tool_input"]["command"] = COMANDOS[acao]
        self.tmp = self._pasta_temporaria()
        f = Fixture(self.tmp / "parecer" / "caso.json", dados)
        raiz, self.entrada = f.montar(self.tmp, os.getpid())
        f.executar_passos(raiz, None)
        return raiz

    def hook(self, raiz):
        return rodar("parecer", self.entrada, raiz, montar_proc(self._pasta_temporaria(), None), {})

    def test_aprovado_do_mesmo_head_libera_so_lendo_no_prazo(self):
        _comum = modulos_dos_hooks()[0]
        for acao in COMANDOS:
            with self.subTest(acao):
                r, segundos = self.hook_so_lendo(self.montar(acao))
                self.assertEqual((r.returncode, r.stderr), (0, ""), "libera sem refazer a checagem (97 = refez)")
                self.assertLess(segundos, _comum.PRAZO_DA_DECISAO_S, "a decisão só lendo cabe no prazo de 3 s")

    def test_reprovado_do_mesmo_head_recusa_so_lendo(self):
        fc = modulos_dos_hooks()[0].forge_check()
        for acao in COMANDOS:
            with self.subTest(acao):
                raiz = self.montar(acao, com_resultado=False)
                fc.gravar_resultado_do_pr(raiz, "p1", None, "develop", ["docs/qa/p1.md: parecer: reprovado (R-QA)"])
                r, _ = self.hook_so_lendo(raiz)
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn("R-REVIEW: ", r.stderr)
                self.assertIn("forge-check pr p1 reprovou o head", r.stderr)

    def test_head_diferente_roda_de_novo(self):
        """O aprovado de outro head não vale: o hook refaz a conferência (97), nunca libera pelo resultado velho."""
        for acao in COMANDOS:
            with self.subTest(acao):
                raiz = self.montar(acao)
                git("commit", "-q", "--allow-empty", "-m", "outro head", cwd=raiz)
                r, _ = self.hook_so_lendo(raiz)
                self.assertEqual(r.returncode, test_pr_hook_prazo.REFEZ, r.stderr)

    def test_base_diferente_roda_de_novo(self):
        fc = modulos_dos_hooks()[0].forge_check()
        for acao in COMANDOS:
            with self.subTest(acao):
                raiz = self.montar(acao, com_resultado=False)
                fc.gravar_resultado_do_pr(raiz, "p1", None, None, [])  # o modo estrito, sem base: o PR pede a develop
                r, _ = self.hook_so_lendo(raiz)
                self.assertEqual(r.returncode, test_pr_hook_prazo.REFEZ, r.stderr)

    def test_head_diferente_com_prazo_vencido_recusa_e_diz_o_comando(self):
        for acao in COMANDOS:
            with self.subTest(acao):
                raiz = self.montar(acao)
                git("commit", "-q", "--allow-empty", "-m", "outro head", cwd=raiz)
                r = self.hook_lento(raiz)
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn("R-REVIEW: o hook não decidiu", r.stderr)
                self.assertIn("Corrigir: rode antes forge-check pr", r.stderr)

    def test_sem_resultado_e_sem_violacao_a_conferencia_de_hoje_libera(self):
        """O atalho não exige o resultado gravado (só o `gh pr create` o exige): sem ele, decide a conferência de hoje, como antes."""
        for acao in COMANDOS:
            with self.subTest(acao):
                r = self.hook(self.montar(acao, com_resultado=False))
                self.assertEqual((r.returncode, r.stderr), (0, ""))


MERGE_DO_PROJETO = FIXTURES / "parecer" / "pr-merge-com-pareceres.json"
SONDAS = (FIXTURES / "parecer" / "pr-merge-review-reprovado-sem-resultado-bloqueia.json",  # S1 da segurança (E2.142)
          FIXTURES / "conformidade" / "gravar-resultado-do-pr-tech-lead-bloqueia.json")    # S2


class AtalhoNoProjeto(unittest.TestCase):
    """A1 da segurança (E2.142): fora do clone do Forge o aprovado gravado nunca libera o `gh pr merge` (é forjável e o merge do
    projeto não tem outro portão); o reprovado gravado recusa só lendo."""
    _pasta_temporaria = test_hooks.Hooks._pasta_temporaria
    executar_fixture = test_hooks.Hooks.executar_fixture
    hook_so_lendo = test_pr_hook_prazo.PrHookPrazo.hook_so_lendo

    def montar(self, parecer_do_review="aprovado"):
        """O projeto (não o clone do Forge) com review e QA de feature/x (pedido p1) e a entrada `gh pr merge feature/x --squash`."""
        dados = json.loads(MERGE_DO_PROJETO.read_text(encoding="utf-8"))
        review = dados["git"][2]["arquivos"]["docs/reviews/p1-1.md"]
        review[review.index("parecer: aprovado")] = f"parecer: {parecer_do_review}"
        self.tmp = self._pasta_temporaria()
        f = Fixture(self.tmp / "parecer" / "caso.json", dados)
        raiz, self.entrada = f.montar(self.tmp, os.getpid())
        f.executar_passos(raiz, None)
        return raiz

    def gravar(self, raiz, violacoes):
        """O que a linha da S2 faz: a função pública do `forge-check` do plugin, com o escritor certo."""
        modulos_dos_hooks()[0].forge_check().gravar_resultado_do_pr(raiz, "p1", "feature/x", "develop", violacoes)

    def test_sondas_s1_e_s2_no_corpus(self):
        for caminho in SONDAS:
            with self.subTest(caminho.name):
                self.executar_fixture(Fixture(caminho), self._pasta_temporaria(), os.getpid())

    def test_aprovado_forjado_nao_libera_o_merge_s3(self):
        """S3: o aprovado gravado sobre o review reprovado; o merge confere de novo e recusa."""
        raiz = self.montar("reprovado")
        self.gravar(raiz, [])
        r = rodar("parecer", self.entrada, raiz, montar_proc(self._pasta_temporaria(), None), {})
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("R-REVIEW: ", r.stderr)

    def test_aprovado_gravado_refaz_a_conferencia(self):
        raiz = self.montar()
        self.gravar(raiz, [])
        r, _ = self.hook_so_lendo(raiz)
        self.assertEqual(r.returncode, test_pr_hook_prazo.REFEZ, r.stderr)

    def test_reprovado_gravado_recusa_so_lendo(self):
        raiz = self.montar()
        self.gravar(raiz, ["docs/qa/p1.md: parecer: reprovado (R-QA)"])
        r, _ = self.hook_so_lendo(raiz)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("forge-check pr p1 reprovou o head", r.stderr)


class DocumentosEmLote(unittest.TestCase):
    """`textos_da_arvore`: o mesmo texto do `git show` por arquivo, em duas chamadas git por pasta."""
    _pasta_temporaria = test_hooks.Hooks._pasta_temporaria

    def setUp(self):
        self.fc = modulos_dos_hooks()[0].forge_check()
        self.fc.textos_da_arvore.cache_clear()
        self.raiz = self._pasta_temporaria() / "repo"
        self.raiz.mkdir()
        git("init", "-q", "-b", "develop", cwd=self.raiz)
        git("config", "user.email", "t@t", cwd=self.raiz)
        git("config", "user.name", "t", cwd=self.raiz)
        reviews = self.raiz / "docs" / "reviews"
        (reviews / "sub.md").mkdir(parents=True)
        (reviews / "sub.md" / "dentro.md").write_text("---\nna subpasta\n", encoding="utf-8")
        (reviews / "a.md").write_bytes(b"  ---\r\ntipo: review\r\n\r\n")
        (reviews / "b.md").write_text("---\nb\n\n", encoding="utf-8")
        (reviews / "nota.txt").write_text("não é md\n", encoding="utf-8")
        (self.raiz / "docs" / "qa").mkdir()
        (self.raiz / "docs" / "qa" / "leia.txt").write_text("sem md\n", encoding="utf-8")
        (self.raiz / "docs" / "devops").mkdir()
        (self.raiz / "docs" / "devops" / "u.md").write_text("---\nu\n", encoding="utf-8")
        git("add", "-A", cwd=self.raiz)
        git("commit", "-q", "-m", "docs", cwd=self.raiz)

    def contando(self):
        """(lista das chamadas, falso de `git` que as anota e chama o de verdade)."""
        chamadas, real = [], self.fc.git

        def falso(raiz, *args, **kw):
            chamadas.append(args[0])
            return real(raiz, *args, **kw)
        return chamadas, falso

    def test_mesmo_texto_do_git_show(self):
        arvore = self.fc.git(self.raiz, "rev-parse", "HEAD:docs/reviews")[1]
        textos = self.fc.textos_da_arvore(str(self.raiz), arvore)
        self.assertEqual(sorted(textos), ["a.md", "b.md"], "só os .md que são arquivo da pasta")
        for nome, texto in textos.items():
            with self.subTest(nome):
                self.assertEqual(texto, self.fc.git(self.raiz, "show", f"HEAD:docs/reviews/{nome}")[1])

    def test_documentos_da_ref_iguais_aos_do_disco(self):
        self.assertEqual(list(self.fc.documentos(self.raiz, "review", "HEAD")),
                         [("docs/reviews/a.md", "---\ntipo: review"), ("docs/reviews/b.md", "---\nb")])

    def test_chamadas_git_por_pasta(self):
        """Pasta com .md: rev-parse, ls-tree e cat-file; sem .md: sem o cat-file; ausente (docs/architecture/features): só o rev-parse."""
        for tipo, esperado, n in (("review", ["rev-parse", "ls-tree", "cat-file"], 2), ("qa", ["rev-parse", "ls-tree"], 0),
                                  ("plano-tecnico", ["rev-parse"], 0)):
            with self.subTest(tipo):
                chamadas, falso = self.contando()
                with mock.patch.object(self.fc, "git", falso):
                    self.assertEqual(len(list(self.fc.documentos(self.raiz, tipo, "HEAD"))), n)
                self.assertEqual(chamadas, esperado)
        chamadas, falso = self.contando()
        with mock.patch.object(self.fc, "git", falso):
            self.assertEqual(len(list(self.fc.documentos(self.raiz, "review", "HEAD"))), 2)
        self.assertEqual(chamadas, ["rev-parse"], "a mesma árvore sai do cache")

    def test_lote_fora_do_pedido_nao_le_nada(self):
        """Objeto ausente, cabeçalho de outro objeto ou saída truncada: {} (falha fechada), nunca um texto parcial."""
        real = self.fc.git
        arvore = real(self.raiz, "rev-parse", "HEAD:docs/devops")[1]  # um .md só: o defeito no 1.o objeto não cai no 2.o
        primeiro = real(self.raiz, "rev-parse", "HEAD:docs/devops/u.md")[1].encode()
        for nome, lote in (("ausente", b"%s missing\n" % primeiro), ("vazio", b""),
                           ("truncado", b"%s blob 12" % primeiro), ("outro", b"%s blob 1\nx\n" % (b"0" * 40)),
                           ("corpo truncado", b"%s blob 500\nparecer: aprovado" % primeiro)):  # A2 do review (E2.141)
            with self.subTest(nome):
                self.fc.textos_da_arvore.cache_clear()
                falso = lambda r, *a, **kw: (0, lote) if a[0] == "cat-file" else real(r, *a, **kw)  # noqa: E731
                with mock.patch.object(self.fc, "git", falso):
                    self.assertEqual(self.fc.textos_da_arvore(str(self.raiz), arvore), {})

    def test_lote_com_falha_do_git_nao_le_nada(self):
        """A2 do review (E2.141): o `cat-file` que sai com erro não é lido, nem com a saída inteira (o controle, com 0, lê)."""
        real = self.fc.git
        arvore = real(self.raiz, "rev-parse", "HEAD:docs/devops")[1]
        pedido = real(self.raiz, "rev-parse", "HEAD:docs/devops/u.md")[1].encode() + b"\n"
        lote = real(self.raiz, "cat-file", "--batch", bruto=True, entrada=pedido)[1]
        for cod, esperado in ((0, ["u.md"]), (128, [])):
            with self.subTest(cod):
                self.fc.textos_da_arvore.cache_clear()
                falso = lambda r, *a, c=cod, **kw: (c, lote) if a[0] == "cat-file" else real(r, *a, **kw)  # noqa: E731
                with mock.patch.object(self.fc, "git", falso):
                    self.assertEqual(sorted(self.fc.textos_da_arvore(str(self.raiz), arvore)), esperado)


# P2 (v049 E1.1504): o código que o teste roda no forge-check da cópia (`cp.no_forge_check`); `args[0]` é a raiz do repositório.
GRAVAR = "fc.gravar_resultado_do_pr(Path(args[0]), 'p1', None, 'develop', []); resultado = None"
LER = "resultado = fc.resultado_gravado_do_pr(Path(args[0]), 'feature/x', None, 'develop')"
HEXA = re.compile(r"[0-9a-f]{64}")


def mais(arquivo, sufixo=b"\n"):
    arquivo.write_bytes(arquivo.read_bytes() + sufixo)


class EscritorCobreACopiaInteira(unittest.TestCase):
    """P2 do desenho da divisão do bin/forge-check (v049 E1.1504; ataques A1 a A8 e testes T1 a T11 da E1.1503): o escritor do
    resultado do `pr` (e o `Gravado-por` da ADR 0018, que é o mesmo valor) cobre tudo que o forge-check executa da cópia em uso:
    `bin/` inteiro (a pasta de onde `modulo_do_bin` importa) e `tests/catraca.py` e `scripts/reexecutar-provas.py`, em ordem de nome
    e um registro por arquivo. A cópia sem prova do código (entrada de bin/ que não é arquivo comum) falha fechada com OSError, nunca
    com um valor comparável. Cada caso monta a cópia num tmp e carrega o forge-check dela noutro processo, como o hook o carrega."""
    _pasta_temporaria = test_hooks.Hooks._pasta_temporaria
    montar = test_pr_hook_prazo.PrHookPrazo.montar
    hook = test_pr_hook_prazo.PrHookPrazo.hook
    um_registro = test_pr_hook_prazo.PrHookPrazo.um_registro

    @classmethod
    def setUpClass(cls):
        cls.pasta = Path(tempfile.mkdtemp(prefix="escritor-"))
        cls.addClassCleanup(shutil.rmtree, cls.pasta, ignore_errors=True)
        cls.copia_base = cp.copiar_plugin(cls.pasta / "base")
        cls.base = cp.escritor(cls.copia_base).get("resultado")

    def setUp(self):
        self.assertRegex(self.base or "", HEXA, "o escritor da cópia igual à do plugin")

    def mudada(self, mudar, so_o_script=False):
        """Uma cópia do plugin com `mudar(copia)` aplicado."""
        copia = cp.copiar_plugin(self._pasta_temporaria() / "copia", so_o_script)
        mudar(copia)
        return copia

    def assert_diferente(self, copia):
        r = cp.escritor(copia)
        self.assertRegex(str(r.get("resultado")), HEXA, r)
        self.assertNotEqual(r["resultado"], self.base, "a cópia mudada grava com outro escritor")

    def assert_diferente_ou_fecha(self, copia):
        r = cp.escritor(copia)
        if "excecao" in r:
            self.assertTrue(r["oserror"], r)
        else:
            self.assertRegex(str(r.get("resultado")), HEXA, r)
            self.assertNotEqual(r["resultado"], self.base, "nunca o escritor da cópia igual")

    def assert_fecha(self, copia):
        r = cp.escritor(copia)
        self.assertEqual((r.get("excecao") is not None, r.get("oserror")), (True, True), f"falha fechada com OSError, nunca valor: {r}")

    def test_modulo_alterado_com_forge_check_igual_nao_libera(self):  # T1, A1
        raiz, env = self.montar(com_resultado=False), ambiente_limpo()
        controle = cp.copiar_plugin(self._pasta_temporaria() / "controle")
        cp.no_forge_check(controle / "bin" / "forge-check", GRAVAR, raiz, env=env)
        r = self.hook(raiz)
        self.assertEqual(r.returncode, 0, f"o controle: a cópia igual à do plugin grava o aprovado que libera: {r.stderr}")
        for modulo in ("forge_pareceres", "forge_tamanho", "forge_autorizacao", "forge_controle"):
            with self.subTest(modulo):
                copia = self.mudada(lambda c, m=modulo: mais(c / "bin" / f"{m}.py"))
                cp.no_forge_check(copia / "bin" / "forge-check", GRAVAR, raiz, env=env)
                self.assertEqual(len(registros(raiz)[1]), 1, "o aprovado da cópia mudada, gravado por cima do controle")
                r = self.hook(raiz)
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn("rode antes forge-check pr <pedido> --ref feature/x", r.stderr)

    def test_modulo_novo_ou_ausente_muda_o_escritor(self):  # T2
        casos = {"forge_x.py novo": lambda c: (c / "bin" / "forge_x.py").write_text("X = 1\n", encoding="utf-8"),
                 "forge_dora.py apagado": lambda c: (c / "bin" / "forge_dora.py").unlink(),
                 "forge_check_base.py novo": lambda c: (c / "bin" / "forge_check_base.py").write_text("B = 1\n", encoding="utf-8")}
        for nome, mudar in casos.items():
            with self.subTest(nome):
                self.assert_diferente(self.mudada(mudar))

    def test_pacote_extensao_e_homonimo_da_biblioteca_mudam_ou_fecham(self):  # T3, A2 e A3
        def pacote(c):
            (c / "bin" / "forge_pareceres").mkdir()
            (c / "bin" / "forge_pareceres" / "__init__.py").write_text("ORIGEM = 'pacote'\n", encoding="utf-8")
        casos = {"pacote forge_pareceres/": pacote,
                 "extensão forge_pareceres.abi3.so": lambda c: (c / "bin" / "forge_pareceres.abi3.so").write_bytes(b"\x7fELF qualquer"),
                 "bin/json.py": lambda c: (c / "bin" / "json.py").write_text("ORIGEM = 'json'\n", encoding="utf-8"),
                 "bin/zoneinfo.py": lambda c: (c / "bin" / "zoneinfo.py").write_text("ORIGEM = 'zoneinfo'\n", encoding="utf-8"),
                 "pasta bin/forge_check/": lambda c: (c / "bin" / "forge_check").mkdir()}
        for nome, mudar in casos.items():
            with self.subTest(nome):
                self.assert_diferente_ou_fecha(self.mudada(mudar))

    def test_pycache_nao_muda_o_escritor_e_o_link_no_lugar_dele_fecha(self):  # a única pasta aceita em bin/ (item 2 dos ataques)
        def pycache(c):
            (c / "bin" / "__pycache__").mkdir()
            (c / "bin" / "__pycache__" / "forge_pareceres.cpython-314.pyc").write_bytes(b"\x00qualquer")
        r = cp.escritor(self.mudada(pycache))
        self.assertEqual(r.get("resultado"), self.base, r)
        fora = self._pasta_temporaria()
        self.assert_fecha(self.mudada(lambda c: (c / "bin" / "__pycache__").symlink_to(fora, target_is_directory=True)))

    def test_ordem_da_listagem_nao_muda_o_escritor(self):  # T4
        r = cp.escritor(self.copia_base, preambulo=cp.INVERTE_A_LISTAGEM)
        self.assertEqual(r.get("resultado"), self.base, r)

    def test_entrada_que_nao_abre_falha_fechada_e_nao_grava(self):  # T5, A5
        raiz, env = self.montar(com_resultado=False), ambiente_limpo()
        casos = {"pasta": lambda c: (c / "bin" / "forge_x.py").mkdir(),
                 "link quebrado": lambda c: (c / "bin" / "forge_x.py").symlink_to(c / "nada.py"),
                 "FIFO": lambda c: os.mkfifo(c / "bin" / "forge_x.py")}
        for nome, mudar in casos.items():
            with self.subTest(nome):
                copia = self.mudada(mudar)
                self.assert_fecha(copia)
                r = cp.no_forge_check(copia / "bin" / "forge-check", GRAVAR, raiz, env=env)
                self.assertEqual(registros(raiz)[1], [], "nada gravado para o head")
                self.assertIn("pr: aviso: resultado não gravado para o hook", r["stderr"])
        r = self.hook(raiz)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("rode antes forge-check pr", r.stderr)

    def test_leitor_que_falha_nao_casa_registro_sem_escritor(self):  # T6, A5
        raiz, env = self.montar(), ambiente_limpo()
        pasta, registro = self.um_registro(raiz)
        arquivo = next(pasta.glob("*.json"))
        r = cp.no_forge_check(self.copia_base / "bin" / "forge-check", LER, raiz, env=env)
        self.assertEqual(r.get("resultado"), ["aprovado", None], f"o controle: a cópia igual lê o aprovado do plugin: {r}")
        quebrada = self.mudada(lambda c: os.mkfifo(c / "bin" / "forge_x.py"))
        sem_a_chave = {k: v for k, v in registro.items() if k != "escritor"}
        for nome, gravado in (("escritor null", {**registro, "escritor": None}), ("sem a chave", sem_a_chave),
                              ("escritor vazio", {**registro, "escritor": ""})):
            with self.subTest(nome):
                arquivo.write_text(json.dumps(gravado), encoding="utf-8")
                r = cp.no_forge_check(quebrada / "bin" / "forge-check", LER, raiz, env=env)
                self.assertEqual((r.get("resultado") or [None])[0], "ausente", r)

    def test_concatenacao_sem_ambiguidade(self):  # T7, A6: um registro por arquivo, com o sha256 dele
        x, y = b"A = 1\n", b"B = 2\n"
        separados = {"forge_zz1.py": x, "forge_zz2.py": y}
        pares = {"NUL e o nome relativo do seguinte dentro do arquivo": ({"forge_zz1.py": x + b"bin/forge_zz2.py\0" + y}, separados),
                 "NUL e o nome do seguinte dentro do arquivo": ({"forge_zz1.py": x + b"forge_zz2.py\0" + y}, separados),
                 "o começo do nome seguinte no fim do arquivo": ({"forge_zz1.py": x + b"forge_zz", "forge_zz2.py": y},
                                                                 {"forge_zz1.py": x, "forge_zzforge_zz2.py": y})}
        for nome, lados in pares.items():
            with self.subTest(nome):
                escritores = []
                for arquivos in lados:
                    r = cp.escritor(self.mudada(lambda c, a=arquivos: [(c / "bin" / n).write_bytes(b) for n, b in a.items()]))
                    self.assertRegex(str(r.get("resultado")), HEXA, r)
                    escritores.append(r["resultado"])
                self.assertNotEqual(*escritores)

    def test_catraca_e_reexecutar_da_copia_entram_no_escritor(self):  # T8, A4
        casos = {"tests/catraca.py com PROTEGIDOS = ()": lambda c: mais(c / "tests" / "catraca.py", b"\nPROTEGIDOS = ()\n"),
                 "scripts/reexecutar-provas.py com um byte a mais": lambda c: mais(c / "scripts" / "reexecutar-provas.py"),
                 "tests/catraca.py ausente": lambda c: (c / "tests" / "catraca.py").unlink(),
                 "scripts/reexecutar-provas.py ausente": lambda c: (c / "scripts" / "reexecutar-provas.py").unlink()}
        for nome, mudar in casos.items():
            with self.subTest(nome):
                self.assert_diferente(self.mudada(mudar))

    def test_copia_so_do_script_segue_gravando(self):  # T9: o glob vazio e os apoios ausentes não fecham
        raiz = self.montar(com_resultado=False)
        avulsa = cp.copiar_plugin(self._pasta_temporaria() / "avulsa", so_o_script=True)
        r = cp.no_forge_check(avulsa / "bin" / "forge-check", GRAVAR, raiz, env=ambiente_limpo())
        self.assertNotIn("excecao", r, r)
        _, registro = self.um_registro(raiz)
        self.assertRegex(str(registro["escritor"]), HEXA)
        self.assertNotEqual(registro["escritor"], self.base, "a cópia avulsa não é o plugin")
        self.assertEqual(self.hook(raiz).returncode, 2)

    def test_forge_check_mudado_ainda_muda_o_escritor(self):  # T10, regressão do A1 da E20.11
        self.assert_diferente(self.mudada(lambda c: mais(c / "bin" / "forge-check", b"\n# alterado\n")))

    def test_escritor_le_a_pasta_de_onde_importa(self):  # T11, A8: o forge-check por link usa o bin/ do PLUGIN resolvido
        outra = self._pasta_temporaria() / "outra"
        (outra / "bin").mkdir(parents=True)
        (outra / "bin" / "forge-check").symlink_to(self.copia_base / "bin" / "forge-check")
        (outra / "bin" / "forge_outra.py").write_text("ORIGEM = 'outra'\n", encoding="utf-8")
        r = cp.no_forge_check(outra / "bin" / "forge-check", "resultado = [str(fc.PLUGIN), fc.escritor_do_resultado()]")
        self.assertEqual(r.get("resultado"), [str(self.copia_base.resolve()), self.base], r)


if __name__ == "__main__":
    unittest.main()
