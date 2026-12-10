"""BRIEF-DECISOES-DE-OUTRO-ITEM (v049 E1.1359, PR-1; desenho 52 e ataques 290): a volta (`brief gerar --volta`) copia para
`## Decisões e restrições` só a DECISÃO TÉCNICA do próprio item (a que cita a `Cobre:` do anterior, o item dela como id inteiro
ou o nome da branch), depois do selo do anterior; as de fora saem num aviso no stderr e numa linha de remissão no brief, só com a
contagem e os números de linha como o `grep -n` conta (A2, A3), nunca o texto. O P5 (`tem_decisao_tecnica`, `conferir_volta`)
não muda: estes testes não o tocam (A4)."""
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_forge  # noqa: E402
from test_forge import git  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401  (guarda do .git/config comum)

COBRE = "E1.2"
FRASE = "DECISÃO TÉCNICA 2026-12-10 (Jarvis)"
DE_OUTRO_ITEM = f"- {FRASE}: E9.9 mantém o contrato antigo do módulo vizinho"
FORJADA = "restrição forjada"


class _SemTestesHerdados(test_forge.VoltaComRecomendacao):
    """O repositório, o pedido e o parecer reprovado da `VoltaComRecomendacao`, com o anterior na etapa `E1.2`, sem rodar de novo
    os testes dela aqui."""

    def setUp(self):
        super().setUp()
        anterior = self.repo / self.rel_anterior
        texto = anterior.read_text(encoding="utf-8")
        anterior.write_text(texto.replace("\n", f"\nEtapa: codigo   Cobre: {COBRE}\n", 1), encoding="utf-8")
        self.selar_anterior()

    def selar_anterior(self):
        """O selo do anterior no Histórico, antes das técnicas que o teste acrescenta (o `gerar` sela de novo; vale o primeiro)."""
        from test_volta_por_delta import selar
        selar(self.pedido, self.repo / self.rel_anterior)

    def antes_do_selo(self, linha):
        """Põe a `linha` no Histórico logo antes do primeiro selo do anterior."""
        texto = self.pedido.read_text(encoding="utf-8")
        i = texto.index("- 2026-10-19 16:10: brief selado ")
        self.pedido.write_text(texto[:i] + linha + "\n" + texto[i:], encoding="utf-8")


for _nome in [n for n in dir(test_forge.VoltaComRecomendacao) if n.startswith("test_")]:
    setattr(_SemTestesHerdados, _nome, None)


def decisoes(saida):
    """O bloco `## Decisões e restrições` do brief gerado (até a seção seguinte)."""
    partes = saida.split("## Decisões e restrições", 1)
    assert len(partes) == 2, saida
    return partes[1].split("\n## ", 1)[0]


def numero_no_grep(pedido, trecho):
    """O número da linha do `pedido` que traz o `trecho`, como o `grep -n` conta (só `\\n` quebra a linha, 1-based)."""
    achados = [n for n, l in enumerate(Path(pedido).read_text(encoding="utf-8").split("\n"), 1) if trecho in l]
    assert len(achados) == 1, achados
    return achados[0]


def numeros_do_aviso(stderr):
    """Os números de linha do aviso das técnicas deixadas de fora: `aviso: N DECISÃO TÉCNICA ... (linhas L1, L2 ...)`."""
    m = re.search(r"aviso: (\d+) DECISÃO TÉCNICA[^\n]*\(linhas? ([\d, ]+)", stderr)
    return (int(m.group(1)), [int(x) for x in m.group(2).replace(" ", "").split(",") if x]) if m else (None, [])


class VoltaCopiaSoAsDoItem(_SemTestesHerdados):
    def gerado(self):
        r = self.gerar()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r

    def test_t1_tecnica_de_outro_item_fica_fora(self):  # cai na base: ela é copiada
        self.tecnica(DE_OUTRO_ITEM)
        self.assertNotIn("E9.9 mantém o contrato", decisoes(self.gerado().stdout))

    def test_t2_sha_de_outra_branch_nao_faz_o_selo_recusar(self):  # cai na base: rc=1 com `citação: sha`
        git("switch", "-q", "-c", "melhoria/y", self.base, cwd=self.repo)
        irma = self.commitar({"src/outro.txt": "y\n"}, "item irmão")
        git("switch", "-q", "melhoria/x", cwd=self.repo)
        self.tecnica(f"- {FRASE}: E9.9 segue o commit {irma} da branch irmã")
        saida = self.gerado().stdout
        rc, conferencia = self.conferir(self.preenchido(saida))
        self.assertNotIn("citação: sha", conferencia)
        self.assertEqual(rc, 0, conferencia)
        self.assertNotIn(irma, saida)

    def test_t3_aviso_com_contagem_e_numero_da_linha_sem_o_texto(self):  # cai na base: não há aviso
        self.tecnica(DE_OUTRO_ITEM)
        n = numero_no_grep(self.pedido, "E9.9 mantém o contrato")
        r = self.gerado()
        self.assertEqual(numeros_do_aviso(r.stderr), (1, [n]), r.stderr)
        self.assertNotIn("E9.9 mantém o contrato", r.stderr)

    def test_t4_tecnica_que_cita_a_cobre_e_copiada_literal(self):  # passa na base (guarda contra filtrar demais)
        self.tecnica(f"- {FRASE}: ({COBRE}) o recurso A guarda o erro de domínio")
        self.assertIn(f"- {FRASE}: ({COBRE}) o recurso A guarda o erro de domínio\n", decisoes(self.gerado().stdout))

    def test_t5_tecnica_que_cita_so_a_branch_e_copiada(self):  # passa na base (guarda)
        self.tecnica(f"- {FRASE}: na branch melhoria/x, o recurso A fica num commit só")
        self.assertIn("na branch melhoria/x, o recurso A fica num commit só", decisoes(self.gerado().stdout))

    def test_t6_tecnica_que_cita_o_item_sozinho_e_copiada(self):  # passa na base (guarda)
        self.tecnica(f"- {FRASE}: o item E1 inteiro usa o mesmo formato")
        self.assertIn("o item E1 inteiro usa o mesmo formato", decisoes(self.gerado().stdout))

    def test_t6_etapa_de_prefixo_igual_nao_e_a_cobre(self):  # cai na base: E1.20 não é E1.2 (id inteiro, ID_CITADO)
        self.tecnica(f"- {FRASE}: a etapa E1.20 troca o formato")
        self.assertNotIn("a etapa E1.20 troca o formato", decisoes(self.gerado().stdout))

    def test_t7_tecnica_do_item_antes_do_selo_do_anterior_fica_fora(self):  # passa na base (guarda de `i > depois`, sem teste até aqui)
        self.antes_do_selo(f"- {FRASE}: ({COBRE}) restrição velha, de antes do brief anterior")
        self.assertNotIn("restrição velha", decisoes(self.gerado().stdout))

    def test_t9_p5_le_o_pedido_e_nao_a_copia(self):  # cai na base: a técnica sem a Cobre é copiada
        self.tecnica("- DECISÃO TÉCNICA 2026-10-20 (Jarvis): inclui R1 do review porque cai nas mesmas linhas do A1")
        r = self.gerar("--incluir", "docs/reviews/p1.md:R1")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("DECISÃO TÉCNICA para", r.stdout)  # o P5 lê o Histórico: o PREENCHER não volta
        self.assertNotIn("inclui R1 do review", decisoes(r.stdout))
        rc, conferencia = self.conferir(self.preenchido(r.stdout))
        self.assertNotIn("sem DECISÃO TÉCNICA", conferencia)
        self.assertEqual(rc, 0, conferencia)


class VoltaSemCobreNemBranch(_SemTestesHerdados):
    """T8: a branch `—` (SEM_BRANCH) e o anterior sem `Cobre:`: nenhum ramo do filtro casa."""

    def setUp(self):
        super().setUp()
        anterior = self.repo / self.rel_anterior
        texto = anterior.read_text(encoding="utf-8").replace(f"   Cobre: {COBRE}", "").replace("Branch: melhoria/x", "Branch: —")
        anterior.write_text(texto, encoding="utf-8")
        self.pedido.write_text(re.sub(r"(?m)^- 2026-10-19 16:10: brief selado .*\n", "", self.pedido.read_text(encoding="utf-8")), encoding="utf-8")
        self.selar_anterior()  # o anterior mudou: o selo é o do texto novo

    def test_t8_branch_sem_nome_nao_casa_o_hifen_do_texto(self):  # cai na base: tudo depois do selo é copiado
        self.tecnica(f"- {FRASE}: E9.9 - o vizinho usa — e - no texto")
        r = self.gerar(ref="melhoria/x")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("o vizinho usa", decisoes(r.stdout))


class LinhaLogicaENumero(_SemTestesHerdados):
    """A2 (bloqueia o PR-1): o `splitlines()` quebra em `\\x85`, U+2028 e U+2029, e o `grep -n` não; a técnica escondida no meio de
    outra linha não vira linha de decisão e o número do aviso é o do `grep -n`."""

    def test_a2_separador_nao_esconde_tecnica_forjada(self):  # cai na base: o splitlines a faz abrir a linha
        for sep in ("\x85", " ", " "):
            with self.subTest(repr(sep)):
                self.tecnica(f"- 2026-12-10 10:00: nota do item{sep}DECISÃO TÉCNICA ({COBRE}): {FORJADA} {ord(sep)}")
                saida = self.gerado().stdout
                self.assertNotIn(FORJADA, decisoes(saida))
                (self.repo / "docs" / "briefs" / "pedido-sintetico-dev-exemplo-2.md").unlink(missing_ok=True)

    def test_a2_numero_do_aviso_e_o_do_grep_n(self):  # cai na base: não há aviso
        self.tecnica("- 2026-12-10 10:00: nota com separador no meio da linha", DE_OUTRO_ITEM)
        n = numero_no_grep(self.pedido, "E9.9 mantém o contrato")
        r = self.gerado()
        self.assertEqual(numeros_do_aviso(r.stderr), (1, [n]), r.stderr)

    def gerado(self):
        r = self.gerar()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r


class RemissaoNoBrief(_SemTestesHerdados):
    """A3 (recomendado no PR-1): o agente não lê o stderr; o próprio brief conta as técnicas de fora e dá os números, sem o texto
    e sem sha (o selo não recusa), com teto como o `TETO_DE_MENCOES`."""

    def remissao(self, saida):
        linhas = [l for l in decisoes(saida).splitlines() if re.match(r"^- \d+ DECISÃO TÉCNICA do pedido depois do brief anterior", l)]
        self.assertEqual(len(linhas), 1, saida)
        return linhas[0]

    def test_a3_tecnica_que_cita_so_o_cartao_sai_com_remissao(self):  # cai na base: ela é copiada e não há remissão
        self.tecnica(f"- {FRASE}: BRIEF-DECISOES-DE-OUTRO-ITEM não muda o formato do aviso")
        n = numero_no_grep(self.pedido, "BRIEF-DECISOES-DE-OUTRO-ITEM não muda")
        r = self.gerar()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("não muda o formato do aviso", decisoes(r.stdout))
        self.assertEqual(numeros_do_aviso(r.stderr), (1, [n]), r.stderr)
        linha = self.remissao(r.stdout)
        self.assertTrue(linha.startswith("- 1 DECISÃO TÉCNICA"), linha)
        self.assertIn(COBRE, linha)
        self.assertIn("melhoria/x", linha)
        self.assertIn(str(n), linha)
        self.assertIn("leia-as", linha)
        rc, conferencia = self.conferir(self.preenchido(r.stdout))
        self.assertNotIn("citação: sha", conferencia)
        self.assertEqual(rc, 0, conferencia)

    def test_a3_numeros_com_teto(self):  # cai na base: não há remissão
        teto = test_forge.carregar_forge_check().TETO_DE_MENCOES
        self.tecnica(*(f"- {FRASE}: E9.{i} restrição de fora número {i}" for i in range(1, teto + 3)))
        r = self.gerar()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        linha = self.remissao(r.stdout)
        self.assertTrue(linha.startswith(f"- {teto + 2} DECISÃO TÉCNICA"), linha)
        self.assertIn("e mais 2", linha)
        self.assertNotIn("restrição de fora", linha)


if __name__ == "__main__":
    unittest.main()
