"""PR-HOOK-RAPIDO (E2.117, v047): o hook `parecer` decide o `gh pr ready` (3 s) e o `gh pr merge` (8 s) no prazo com a máquina carregada.

1. O resultado que o `forge-check pr` gravou (PR-HOOK-PRAZO) vale também como atalho no `gh pr ready` e no `gh pr merge`, preso ao head
   e à base: o aprovado do mesmo head libera sem refazer a checagem; o reprovado recusa; head ou base diferente roda a conferência de
   hoje (falha fechada), e o prazo vencido nela diz o comando que grava o resultado.
2. O `forge-check` lê os documentos de uma `ref` em lote (`textos_da_arvore`: um `ls-tree` e um `cat-file --batch`), no lugar de um
   `git show` por arquivo (medido: 3029 chamadas git e 18,6 s antes; 299 e 3,8 s depois, no mesmo `forge-check pr`).

Os testes que provam "só lê" rodam o hook com o `cmd_pr` e o `pedidos_da_branch` trocados por uma saída 97 (`REFEZ`)."""
import json
import os
import shutil
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from apoio_carregar import carregar  # noqa: E402
from test_forge import RAIZ, git  # noqa: E402
import test_hooks  # noqa: E402
from test_hooks import FIXTURES, Fixture, modulos_dos_hooks, montar_proc, rodar  # noqa: E402
import test_pr_hook_prazo  # noqa: E402 - o módulo, não a classe: a classe importada rodaria de novo aqui
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

READY = FIXTURES / "parecer" / "forge-clone-pr-ready-com-parecer-libera.json"
COMANDOS = {"ready": "gh pr ready feature/x --repo rodrigo-isensee/Forge",
            "merge": "gh pr merge feature/x --repo rodrigo-isensee/Forge --merge"}


class AtalhoDoReadyEDoMerge(unittest.TestCase):
    _pasta_temporaria = test_hooks.Hooks._pasta_temporaria
    hook_so_lendo = test_pr_hook_prazo.PrHookPrazo.hook_so_lendo
    hook_lento = test_pr_hook_prazo.PrHookPrazo.hook_lento

    def montar(self, acao, com_resultado=True):
        """O clone do Forge com os três pareceres aprovados (review, QA e segurança, E1.363) de feature/x (pedido p1, base develop) e a
        entrada `gh pr <acao>`: na área do Forge de uma casa fictícia, com a sessão no próprio clone (`self.ambiente`)."""
        dados = json.loads(READY.read_text(encoding="utf-8"))
        self.assertNotIn("resultado_do_pr", dados)
        if com_resultado:
            dados["resultado_do_pr"] = {"pedido": "p1", "base": "develop"}
        dados["entrada"]["tool_input"]["command"] = COMANDOS[acao]
        self.tmp = self._pasta_temporaria()
        f = Fixture(self.tmp / "parecer" / "caso.json", dados)
        montada, self.entrada = f.montar(self.tmp, os.getpid())
        f.executar_passos(montada, None)
        casa = self.tmp / "casa"
        area = casa / ".forge-contrib" / "wt"
        area.mkdir(parents=True)
        raiz = montada.rename(area / "clone")
        self.entrada["cwd"] = str(raiz)
        self.ambiente = {"CASA_DO_TESTE": str(casa), "HOME": str(casa), "CLAUDE_PROJECT_DIR": str(raiz)}
        return raiz

    def hook(self, raiz):
        """O hook na casa fictícia: a área do Forge sai do `pwd`, e com a casa da máquina o clone ficaria fora dela."""
        with mock.patch.object(test_hooks, "LANCADOR", test_pr_hook_prazo.CASA_FICTICIA + test_hooks.LANCADOR):
            return rodar("parecer", self.entrada, raiz, montar_proc(self._pasta_temporaria(), None), self.ambiente)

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
                # HOOK-PARECER-SEM-BINARIO-DO-PLUGIN (v049): o comando inteiro, com o forge-check do plugin, depois do corte
                self.assertIn(f"Corrigir: rode antes {RAIZ}/bin/forge-check pr p1 --ref feature/x --base develop (em `",
                              r.stderr)

    def test_sem_resultado_e_sem_violacao_a_conferencia_de_hoje_libera(self):
        """O atalho não exige o resultado gravado (só o `gh pr create` o exige): sem ele, decide a conferência de hoje, como antes."""
        for acao in COMANDOS:
            with self.subTest(acao):
                r = self.hook(self.montar(acao, com_resultado=False))
                self.assertEqual((r.returncode, r.stderr), (0, ""))


class SeloCobreOsModulos(unittest.TestCase):
    """v052 E900.952: o selo do resultado cobre o `bin/forge-check`, cada `bin/forge_check_*` e a pasta de mesmo nome, que o Python
    carrega no lugar do `.py`. Quem grava é uma cópia de `bin/`; quem lê é o hook do plugin, com os módulos de verdade."""
    MODULO = "forge_check_brief_cache"
    _pasta_temporaria = test_hooks.Hooks._pasta_temporaria
    hook_so_lendo = test_pr_hook_prazo.PrHookPrazo.hook_so_lendo
    montar = AtalhoDoReadyEDoMerge.montar

    def copiar(self):
        """(o `forge-check` da cópia nova, a pasta `bin` dela), igual à do plugin e sem o bytecode."""
        pasta = self._pasta_temporaria() / "bin"
        shutil.copytree(RAIZ / "bin", pasta, ignore=shutil.ignore_patterns("__pycache__"))
        self.addCleanup(sys.modules.pop, "forge_check_do_selo", None)
        return carregar("forge_check_do_selo", pasta / "forge-check"), pasta

    def pacote(self, pasta):
        (pasta / self.MODULO).mkdir()
        (pasta / self.MODULO / "__init__.py").write_text("", encoding="utf-8")

    def mudar(self, arquivo):
        arquivo.write_text(arquivo.read_text(encoding="utf-8") + "\n# outro\n", encoding="utf-8")

    def mudancas(self):
        return {"nada": lambda pasta: None,
                "o arquivo principal mudado": lambda pasta: self.mudar(pasta / "forge-check"),
                "módulo mudado": lambda pasta: self.mudar(pasta / f"{self.MODULO}.py"),
                "módulo a menos": lambda pasta: (pasta / f"{self.MODULO}.py").unlink(),
                "módulo a mais": lambda pasta: (pasta / "forge_check_novo.py").write_text("", encoding="utf-8"),
                "pasta de mesmo nome": self.pacote}

    def test_o_hook_so_libera_pelo_resultado_dos_mesmos_modulos(self):
        raiz = self.montar("merge", com_resultado=False)
        for nome, mudanca in self.mudancas().items():
            with self.subTest(nome):
                fc, pasta = self.copiar()
                mudanca(pasta)
                fc.gravar_resultado_do_pr(raiz, "p1", None, "develop", [])
                self.assertEqual(len(test_pr_hook_prazo.registros(raiz)[1]), 1, "o resultado foi gravado")
                r, _ = self.hook_so_lendo(raiz)
                self.assertEqual(r.returncode, 0 if nome == "nada" else test_pr_hook_prazo.REFEZ, r.stderr)

    def test_a_pasta_entra_inteira_e_pelo_link(self):
        """O arquivo de dentro da pasta, o da subpasta e o da pasta que é link mudam o selo; a pasta vazia também."""
        fc, pasta = self.copiar()
        fora = self._pasta_temporaria()
        (fora / "sub").mkdir()
        (fora / "sub" / "b.py").write_text("", encoding="utf-8")
        vistos = [fc.escritor_do_resultado()]
        for passo in (lambda: (pasta / self.MODULO).mkdir(),
                      lambda: (pasta / self.MODULO / "__init__.py").write_text("", encoding="utf-8"),
                      lambda: self.mudar(pasta / self.MODULO / "__init__.py"),
                      lambda: (pasta / self.MODULO / "sub").symlink_to(fora / "sub"),
                      lambda: self.mudar(fora / "sub" / "b.py"),
                      lambda: (pasta / self.MODULO / "sub" / "c").mkdir()):
            passo()
            vistos.append(fc.escritor_do_resultado())
            self.assertEqual(vistos[-1], fc.escritor_do_resultado(), "sem mudança, o mesmo selo")
        self.assertEqual(len(set(vistos)), len(vistos), vistos)

    def test_trocar_o_conteudo_de_dois_modulos_muda_o_selo_e_a_ordem_da_pasta_nao(self):
        fc, pasta = self.copiar()
        a, b = pasta / "forge_check_a.py", pasta / "forge_check_b.py"
        a.write_text("A = 1\n", encoding="utf-8")
        b.write_text("B = 1\n", encoding="utf-8")
        antes, listar = fc.escritor_do_resultado(), os.listdir
        for ordem in (sorted, lambda nomes: sorted(nomes, reverse=True)):
            with mock.patch.object(fc.os, "listdir", lambda p: ordem(listar(p))):
                self.assertEqual(fc.escritor_do_resultado(), antes)
        a.write_text("B = 1\n", encoding="utf-8")
        b.write_text("A = 1\n", encoding="utf-8")
        self.assertNotEqual(fc.escritor_do_resultado(), antes)

    def test_so_renomear_um_modulo_muda_o_selo(self):
        """Mesmo conteúdo e mesma posição na ordem: só o nome muda (com o conteúdo ou a ordem junto, o teste não provaria o nome)."""
        fc, pasta = self.copiar()
        antigo, novo = pasta / "forge_check_a.py", pasta / "forge_check_aa.py"
        antigo.write_text("A = 1\n", encoding="utf-8")
        antes, posicao = fc.escritor_do_resultado(), sorted(pasta.glob("forge_check_*")).index(antigo)
        antigo.rename(novo)
        self.assertEqual(sorted(pasta.glob("forge_check_*")).index(novo), posicao)
        self.assertNotEqual(fc.escritor_do_resultado(), antes)

    def test_chamado_por_link_o_selo_cobre_os_modulos_do_arquivo_real(self):
        fc, pasta = self.copiar()
        link = self._pasta_temporaria() / "forge-check"
        link.symlink_to(pasta / "forge-check")
        antes = fc.escritor_do_resultado()
        pelo_link = carregar("forge_check_do_selo", link)
        self.assertEqual(Path(pelo_link.__file__), link)
        self.assertEqual(pelo_link.escritor_do_resultado(), antes)
        self.mudar(pasta / f"{self.MODULO}.py")
        self.assertNotEqual(pelo_link.escritor_do_resultado(), antes)

    def test_o_pycache_da_pasta_nao_muda_o_selo(self):
        """O import do pacote cria o `__pycache__`: o mesmo `forge-check` não pode recusar o próprio resultado por isso."""
        fc, pasta = self.copiar()
        self.pacote(pasta)
        antes = fc.escritor_do_resultado()
        (pasta / self.MODULO / "__pycache__").mkdir()
        (pasta / self.MODULO / "__pycache__" / "__init__.cpython-312.pyc").write_bytes(b"x")
        self.assertEqual(fc.escritor_do_resultado(), antes)

    def test_outro_arquivo_de_bin_nao_muda_o_selo(self):
        fc, pasta = self.copiar()
        antes = fc.escritor_do_resultado()
        self.mudar(pasta / "forge-copia")
        self.assertEqual(fc.escritor_do_resultado(), antes)

    def test_modulo_ilegivel_nunca_da_um_selo_que_vale(self):
        """O hook libera em erro interno (ADR 0003): o módulo que não se lê não pode virar exceção nem um selo que se repete."""
        fc, pasta = self.copiar()
        (pasta / "forge_check_quebrado.py").symlink_to(pasta / "nao-existe")
        selos = [fc.escritor_do_resultado(), fc.escritor_do_resultado()]
        self.assertNotEqual(*selos)
        for selo in selos:
            self.assertRegex(selo, r"\A[0-9a-f]{64}\Z")

    def test_pasta_que_nao_se_lista_nunca_da_um_selo_que_vale(self):
        """Falha simulada (o root lista qualquer pasta): sem o erro, o selo se repetiria, igual ao da pasta vazia."""
        fc, pasta = self.copiar()
        self.pacote(pasta)
        listar = os.scandir

        def negar(caminho):
            if Path(caminho).name == self.MODULO:
                raise PermissionError(13, "negado", str(caminho))
            return listar(caminho)

        with mock.patch.object(fc.os, "scandir", negar):
            selos = [fc.escritor_do_resultado(), fc.escritor_do_resultado()]
        self.assertNotEqual(*selos)
        for selo in selos:
            self.assertRegex(selo, r"\A[0-9a-f]{64}\Z")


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


if __name__ == "__main__":
    unittest.main()
