"""BRIEF-PQ-SEM-VARIAVEL-NEM-RC, PR 1 (v049 E1.1386, testes antes do código): o PQ dos testes afetados no brief de código do Forge
vem do `bin/forge-testes --afetados --base origin/<base do brief>`, e não do `FORGE_PREPUSH_SUITE=afetados .githooks/pre-push`, que
rodado à mão, sem as refs no stdin, sai 0 sem rodar teste (`.githooks/pre-push`, `n_refs=0`: verde falso).
A7 (ataques do security-engineer 297): o brief escrito à mão com essa linha não passa na conferência que o `brief selar` repete
(`avaliar_brief`). A8: a base que vai ao PQ é a da lista fechada (BASES_DO_FLUXO), nunca o texto cru; `$(...)` não chega ao comando.
Sem rede: o gerador roda em processo com o `gh` e o git trocados por falsos; a conferência roda o `bin/forge-check` em subprocesso com
ambiente limpo e `python3 -I`."""
import importlib.machinery
import importlib.util
import io
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

RAIZ = Path(__file__).resolve().parent.parent
FORGE_CHECK = RAIZ / "bin" / "forge-check"


def carregar(nome, rel):
    carregador = importlib.machinery.SourceFileLoader(nome, str(RAIZ / rel))
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader(nome, carregador))
    carregador.exec_module(modulo)
    return modulo


fc = carregar("forge_check_pq_afetados", "bin/forge-check")

PEDIDO = """---
id: exemplo
---
# Pedido EXEMPLO

## Escopo
- E1. Fazer o recurso X · `confirmado`

## Etapas
- E1.1 (dev-exemplo): o recurso X em bin/forge-x e tests/test_x.py.
- E1.2 (dev-exemplo): o guia do recurso X em docs/guia.md.
- E1.3 (revisor-exemplo): review do recurso X.

## Decisões do usuário (registro literal)
DECISÃO DO DONO (2026-01-01): "A".
"""

AFETADOS = "bin/forge-testes --afetados --base origin/"
PRE_PUSH = ".githooks/pre-push"


def linhas_de_pq(saida):
    return [linha for linha in saida.splitlines() if re.match(r"^- PQ-(?:N|\d+) \(", linha)]


class Gerador(unittest.TestCase):
    """O `brief gerar` de código no Forge: a linha dos afetados vem do forge-testes com a base do brief."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-pq-afetados-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        (self.tmp / "docs" / "pedidos").mkdir(parents=True)
        (self.tmp / "docs" / "pedidos" / "exemplo.md").write_text(PEDIDO, encoding="utf-8")

    def gerar(self, base="develop", cobre="E1.1"):
        erro = io.StringIO()
        with mock.patch.object(fc, "e_o_forge", return_value=True), mock.patch.object(fc, "pareceres_da_etapa", return_value=[]), \
                mock.patch.object(fc, "estado_da_branch", return_value=([], [])), mock.patch.object(fc, "pr_da_branch", return_value=({}, None)), \
                mock.patch.object(fc, "base_sha_real", return_value="b" * 40), redirect_stderr(erro):
            saida, rc, erros = fc.montar_brief(self.tmp, "exemplo", "forge:dev-exemplo", "melhoria/x", base, etapa="codigo", cobre=cobre)
        return saida, rc, erros, erro.getvalue()

    def afetados(self, saida):
        return [linha for linha in linhas_de_pq(saida) if AFETADOS in linha]

    def test_codigo_traz_os_afetados_pelo_forge_testes_com_a_base_do_brief(self):  # cai na base: a linha não existe
        saida, rc, erros, _ = self.gerar()
        self.assertEqual(rc, 0, erros)
        linhas = self.afetados(saida)
        self.assertEqual(len(linhas), 1, linhas_de_pq(saida))
        self.assertIn("(cmd, do autor)", linhas[0])
        self.assertIn("`bin/forge-testes --afetados --base origin/develop`", linhas[0])
        self.assertIn("a prova é o CI do PR no head", linhas[0])  # A8 (recomendado): o forge-testes sem teste afetado sai 0

    def test_codigo_nao_manda_rodar_o_pre_push_a_mao(self):  # cai na base: o gerador escreve a linha do pre-push sem stdin
        saida, rc, erros, _ = self.gerar()
        self.assertEqual(rc, 0, erros)
        pqs = "\n".join(linhas_de_pq(saida))
        for velho in (PRE_PUSH, "FORGE_PREPUSH_SUITE", "refs no stdin"):
            self.assertNotIn(velho, pqs)

    def test_a_base_do_brief_decide_o_ramo_da_comparacao(self):  # cai na base; mata o mutante `--base origin/develop` fixo
        for base in ("homolog", "main"):
            with self.subTest(base=base):
                saida, rc, erros, _ = self.gerar(base)
                self.assertEqual(rc, 0, erros)
                linhas = self.afetados(saida)
                self.assertEqual(len(linhas), 1, linhas_de_pq(saida))
                self.assertIn(f"`bin/forge-testes --afetados --base origin/{base}`", linhas[0])
                self.assertNotIn("origin/develop", linhas[0])

    def test_base_fora_da_lista_fechada_nao_vai_ao_pq(self):  # A8: cai na base só pelo aviso; a ausência da injeção é guarda
        for base in ("$(id)", "origin/$(id)", "ramo-estranho", "develop;id", "`id`"):
            with self.subTest(base=base):
                saida, _, _, erro = self.gerar(base)
                pqs = linhas_de_pq(saida)
                self.assertEqual([linha for linha in pqs if "forge-testes" in linha], [], pqs)  # nem com outra grafia da linha
                for linha in pqs:
                    for injecao in ("$(id)", "`id`", ";id"):
                        self.assertNotIn(injecao, linha)
                self.assertRegex(erro, r"aviso:.*afetados")  # o autor sabe por que a linha não veio

    def test_so_texto_fica_sem_os_afetados(self):  # guarda (CAMINHO_DE_CODIGO): passa na base
        saida, rc, erros, _ = self.gerar(cobre="E1.2")
        self.assertEqual(rc, 0, erros)
        self.assertEqual(self.afetados(saida), [])
        self.assertNotIn(PRE_PUSH, "\n".join(linhas_de_pq(saida)))


BRIEF = """Agente destino: forge:dev-exemplo

## Objetivo
Exemplo.

## Ler
- o pedido.

## Entregar
- "E1.1 (dev-exemplo): o recurso X em bin/forge-x e tests/test_x.py." (E1.1)

## Fora do escopo
- "E1.2 (dev-exemplo): o guia do recurso X em docs/guia.md." · outra etapa do pedido; continua nele
- "E1.3 (revisor-exemplo): review do recurso X." · outra etapa do pedido; continua nele

## Decisões e restrições
- DECISÃO DO DONO (2026-01-01): "A".

## Pronto quando
- PQ-1 (cmd): `true` · espera: rc=0
- PQ-2 (cmd, do autor): `{comando}` · espera: rc=0

## Relatório
Até 8 linhas.
"""


class Selo(unittest.TestCase):
    """A7: a conferência do brief (a mesma `avaliar_brief` que o `brief selar` roda antes de gravar o selo) reprova o PQ `cmd`
    escrito à mão que roda o pre-push sem `--suite`, e aponta o forge-testes; os controles legítimos seguem aprovados."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-pq-selo-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.pedido = self.tmp / "docs" / "pedidos" / "exemplo.md"
        self.pedido.parent.mkdir(parents=True)
        self.pedido.write_text(PEDIDO, encoding="utf-8")

    def conferir(self, comando):
        arquivo = self.tmp / "b.md"
        arquivo.write_text(BRIEF.format(comando=comando), encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", str(FORGE_CHECK), "--raiz", str(self.tmp), "brief", str(arquivo), "--pedido", str(self.pedido)],
                           capture_output=True, text=True, timeout=60,
                           env={"PATH": "/usr/bin:/bin", "HOME": str(self.tmp / "home"), "LANG": "C.UTF-8"})
        return r.returncode, r.stdout + r.stderr

    def test_pre_push_sem_suite_escrito_a_mao_reprova(self):  # cai na base: os quatro saem `resultado: aprovado`
        for comando in ("FORGE_PREPUSH_SUITE=afetados .githooks/pre-push", "FORGE_PREPUSH_SUITE=1 .githooks/pre-push",
                        ".githooks/pre-push", "bash .githooks/pre-push"):
            with self.subTest(comando=comando):
                rc, saida = self.conferir(comando)
                self.assertNotEqual(rc, 0, saida)
                self.assertNotIn("resultado: aprovado", saida)
                self.assertRegex(saida, r"(?m)^(?:pq|forma): PQ-2\b.*bin/forge-testes --afetados")

    def test_controles_legitimos_aprovam(self):  # guarda contra a superdetecção (A4): passa na base e tem de seguir passando
        for comando in (".githooks/pre-push --suite", "bin/forge-testes --afetados --base origin/develop",
                        "python3 -m unittest tests.test_x", "git diff --stat origin/develop -- .githooks/pre-push"):
            with self.subTest(comando=comando):
                rc, saida = self.conferir(comando)
                self.assertEqual(rc, 0, saida)
                self.assertIn("resultado: aprovado", saida)
                self.assertNotRegex(saida, r"(?m)^(?:pq|forma): PQ-2\b")


if __name__ == "__main__":
    unittest.main()
