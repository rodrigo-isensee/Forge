"""E1.1385 (v049, PR-0 do SUG-DECISAO-COM-IDS-DE-ITENS; furo A1 dos ataques 298, sonda S1): o `Cobre:` do brief é texto livre e escolhe
as decisões aplicáveis (`conferir_referencia`). Trocar o `Cobre:`, tirá-lo ou apontar para uma etapa inexistente sela o brief sem a
decisão do dono da etapa que ele de fato entrega. O selo passa a conferir o `Cobre:` (a) pela forma da etapa, (b) contra as etapas do
pedido, (c) contra a etapa citada no `## Entregar` e (d) contra o papel do destino; brief de código ou de volta sem `Cobre:` reprova.
O mesmo vale para a volta, cujo `Cobre:` vem do brief anterior (`cobre_anterior`).

Testes escritos antes do código: os da classe `CaemNaBase` reprovam o selo que a base dá; os de `GuardasNaBase` já passam e fixam o
comportamento que a correção não pode perder. A reprova nova cita `Cobre` e o valor lido na linha que a explica. Sem rede: o `origin`
é um repositório nu local; o `forge-check` roda com `python -I` e ambiente limpo."""
import os
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_selo_e_entrega as harness  # noqa: E402
from ambiente_git import sem_manutencao  # noqa: E402
from trocar_texto import trocar  # noqa: E402

DECISAO_DA_E1_1 = '- DECISÃO DO DONO (2026-01-01 10:01): "na E1.1 use a função f".\n'
PEDIDO = trocar(harness.PEDIDO, "- E1.2 (tech-lead): review do recurso X.\n",
                                "- E1.2 (tech-lead): review do recurso X.\n- E1.3 (node-backend): ajuste do recurso X.\n")
BRIEF = "docs/briefs/exemplo-node-backend-1.md"
VOLTA = "docs/briefs/exemplo-node-backend-2.md"


class Base(harness.Repositorio):
    """O repositório do `test_selo_e_entrega` com a etapa E1.3 (node-backend) a mais e o `forge-check` isolado."""

    def setUp(self):
        super().setUp()
        self.env = sem_manutencao({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.home), "LANG": "C.UTF-8",
                                   "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull})
        self.gravar("docs/pedidos/exemplo.md", PEDIDO)

    def rodar(self, *args):
        r = harness.subprocess.run([sys.executable, "-I", str(harness.FORGE_CHECK), "--raiz", str(self.proj), *map(str, args)],
                                   capture_output=True, text=True, env=self.env, timeout=300)
        return r.returncode, r.stdout + r.stderr

    def brief_da(self, cobre="E1.1", entregar="E1.1", trocas=()):
        """O brief que o `brief gerar --cobre <cobre>` monta, completado como no harness; `entregar` é a etapa que o Entregar cita e
        `trocas` são pares (de, para) aplicados depois, cada um conferido no texto."""
        rc, saida = self.rodar("brief", "gerar", "--pedido", "exemplo", "--destino", "forge:node-backend", "--branch", "melhoria/x",
                               "--etapa", "codigo", "--cobre", cobre, "--gravar")
        self.assertEqual(rc, 0, saida)
        arq = self.proj / BRIEF
        texto = arq.read_text(encoding="utf-8").split("\n", 1)[1]
        texto = trocar(texto, f"Cobre: {cobre}\n", f"Cobre: {cobre}\n\n## Objetivo\nFazer X (E1).\n")
        texto = re.sub(r'^- "E1\.\d+ \([^)]*\): [^"]*" \(E1\.\d+\)\n', "", texto, flags=re.M)  # a etapa citada fica só na linha abaixo
        texto = trocar(texto, "- PREENCHER: o que esta etapa entrega, cada item citando o ID do pedido\n", f"- a função f em bin/app ({entregar})\n")
        texto = trocar(texto, "- arquivos: PREENCHER: caminhos, pastas/ ou globs que esta etapa toca, tirados do desenho", "- arquivos: bin/app, docs/notas/")
        corte, pronto = texto.index("## Marca de corte"), texto.index("## Pronto quando")
        texto = texto[:corte] + texto[pronto:]
        pronto, autor = texto.index("## Pronto quando"), texto.index("- PQ-N (cmd, do autor)")
        texto = (texto[:pronto] + "## Pronto quando\n- PQ-1 (cmd): `git rev-parse HEAD` · espera: rc=0\n- PQ-2 (arquivo): `test -e bin/app` · existe\n"
                 + trocar(texto[autor:], "PQ-N", "PQ-3", 1))
        for de, para in trocas:
            self.assertIn(de, texto)
            texto = texto.replace(de, para)
        arq.write_text(texto, encoding="utf-8")
        return arq

    def volta_de(self, trocas=()):
        """A volta 1 do brief 1 selado: `Tipo: volta`, `Volta-de:` com o sha256 do anterior e o `Cobre:` copiado dele (`cobre_anterior`),
        com `trocas` aplicadas."""
        anterior = self.proj / BRIEF
        rc, saida = self.selar(anterior)
        self.assertEqual(rc, 0, saida)
        texto = anterior.read_text(encoding="utf-8")
        sha = harness.hashlib.sha256(anterior.read_bytes()).hexdigest()
        cabecalho = re.search(r"^Etapa: .*\n", texto, re.M).group(0)
        texto = trocar(trocar(texto, "Tipo: codigo\n", "Tipo: volta\n"), cabecalho, f"{cabecalho}Volta-de: {BRIEF} sha256 {sha}\n")
        texto = trocar(texto, "## Entregar\n", "## Entregar (volta 1)\n")
        for de, para in trocas:
            self.assertIn(de, texto)
            texto = texto.replace(de, para)
        return self.gravar(VOLTA, texto)

    def selos(self):
        return harness.fc.selos_do_pedido(self.pedido())

    def assert_selado(self, arq):
        rc, saida = self.selar(arq)
        self.assertEqual(rc, 0, saida)
        self.assertIn("resultado: selado", saida)
        return saida

    def assert_reprovado(self, arq, *cita):
        """Reprova sem gravar o selo do arquivo; cada texto de `cita` aparece numa mesma linha da saída."""
        antes = self.selos()
        rc, saida = self.selar(arq)
        self.assertEqual(rc, 1, saida)
        self.assertIn("resultado: reprovado (sem selo)", saida)
        self.assertEqual(self.selos(), antes, saida)
        if cita:
            self.assertTrue(any(all(c in linha for c in cita) for linha in saida.splitlines()), f"nenhuma linha com {cita}:\n{saida}")
        return saida


SEM_COBRE = ("   Cobre: E1.1\n", "\n")


class CaemNaBase(Base):
    """Reprovam na correção; na base (261ce0da) o selo é gravado."""

    def test_s1_cobre_de_outra_etapa_esconde_a_decisao(self):
        """S1 (b): brief da E1.1 sem a decisão dela, com `Cobre: E1.2`: a base confere as aplicáveis da E1.2 e sela."""
        self.assert_reprovado(self.brief_da(trocas=[(DECISAO_DA_E1_1, ""), ("Cobre: E1.1", "Cobre: E1.2")]))

    def test_s1_sem_cobre_esconde_a_decisao(self):
        """S1 (c): sem `Cobre:`, a base confere as aplicáveis da branch e sela."""
        self.assert_reprovado(self.brief_da(trocas=[(DECISAO_DA_E1_1, ""), SEM_COBRE]))

    def test_s1_cobre_inexistente_esconde_a_decisao(self):
        """S1 (d): `Cobre: E1.99` não é etapa do pedido; a base sela."""
        self.assert_reprovado(self.brief_da(trocas=[(DECISAO_DA_E1_1, ""), ("Cobre: E1.1", "Cobre: E1.99")]))

    def test_brief_de_codigo_sem_cobre_reprova_mesmo_com_a_decisao(self):
        self.assert_reprovado(self.brief_da(trocas=[SEM_COBRE]), "Cobre")

    def test_cobre_com_forma_de_item_e_nao_de_etapa_reprova(self):
        """(a) isolado: `Cobre: E1` é o item, nunca a etapa (`ETAPA_DO_BRIEF`)."""
        self.assert_reprovado(self.brief_da(trocas=[("Cobre: E1.1", "Cobre: E1")]), "Cobre", "E1")

    def test_volta_com_cobre_trocado_ausente_ou_inexistente_nao_sela(self):
        """A volta (`cobre_anterior`): o `Cobre:` copiado do anterior trocado, tirado ou inexistente, sem a decisão da E1.1."""
        self.brief_da()
        for troca in (("Cobre: E1.1", "Cobre: E1.2"), SEM_COBRE, ("Cobre: E1.1", "Cobre: E1.99")):
            with self.subTest(troca=troca):
                self.assert_reprovado(self.volta_de(trocas=[(DECISAO_DA_E1_1, ""), troca]))

    def test_volta_sem_cobre_reprova_mesmo_com_a_decisao(self):
        self.brief_da()
        self.assert_reprovado(self.volta_de(trocas=[SEM_COBRE]), "Cobre")

    def reprova_sem_cobre_com_o_tipo(self, tipo):
        """E1.1518 (segurança): sem `Cobre:`, o Entregar que cita a E1.1 do papel do destino reprova qualquer que seja o `Tipo:`."""
        self.assert_reprovado(self.brief_da(trocas=[(DECISAO_DA_E1_1, ""), ("Tipo: codigo\n", tipo), SEM_COBRE]), "Cobre")

    def test_sem_cobre_e_sem_tipo_reprova(self):
        self.reprova_sem_cobre_com_o_tipo("")

    def test_sem_cobre_com_tipo_qa_reprova(self):
        self.reprova_sem_cobre_com_o_tipo("Tipo: qa\n")

    def test_sem_cobre_com_tipo_review_reprova(self):
        self.reprova_sem_cobre_com_o_tipo("Tipo: review\n")

    def test_sem_cobre_com_tipo_maiusculo_reprova(self):
        self.reprova_sem_cobre_com_o_tipo("Tipo: Codigo\n")


class GuardasNaBase(Base):
    """Passam na base e continuam passando com a correção."""

    def test_controle_cobre_certo_sem_a_decisao_reprova_pela_decisao(self):
        self.assert_reprovado(self.brief_da(trocas=[(DECISAO_DA_E1_1, "")]), "decisões: falta a aplicável")

    def test_volta_com_cobre_certo_sem_a_decisao_reprova_pela_decisao(self):
        self.brief_da()
        self.assert_reprovado(self.volta_de(trocas=[(DECISAO_DA_E1_1, "")]), "decisões: falta a aplicável")

    def test_cobre_fora_das_etapas_do_pedido_citado_no_entregar_reprova(self):
        """(b): o Entregar cita a E1.1 e também a E1.99 do `Cobre:`, com a decisão presente; a `citação` já reprova a E1.99 (sem a E1.1
        no Entregar, o `corte` reprova). O furo de (b) é o S1 (d), com a E1.99 só no `Cobre:`."""
        f = "- a função f em bin/app (E1.1)\n"
        self.assert_reprovado(self.brief_da(trocas=[("Cobre: E1.1", "Cobre: E1.99"), (f, f + "- o teste da f (E1.99)\n")]), "E1.99")

    def test_cobre_diferente_da_etapa_do_entregar_reprova(self):
        """(c): E1.3 é do mesmo papel e existe no pedido, mas o Entregar cita a E1.1; o G1 do `corte` (a etapa do `Cobre:` no Fora do
        escopo sem a marca) já reprova."""
        self.assert_reprovado(self.brief_da(trocas=[("Cobre: E1.1", "Cobre: E1.3")]), "Cobre", "E1.3")

    def test_volta_com_cobre_diferente_do_entregar_reprova(self):
        self.brief_da()
        self.assert_reprovado(self.volta_de(trocas=[("Cobre: E1.1", "Cobre: E1.3")]), "Cobre", "E1.3")

    def test_cobre_de_etapa_de_outro_papel_reprova(self):
        """(d): `Cobre: E1.2` (tech-lead) com o Entregar citando a E1.2, para o node-backend."""
        self.assert_reprovado(self.brief_da(entregar="E1.2", trocas=[("Cobre: E1.1", "Cobre: E1.2")]), "E1.2")

    def test_controle_legitimo_sela(self):
        self.assertIn("aplicáveis a E1.1: presentes", self.assert_selado(self.brief_da()))

    def test_controle_de_outra_etapa_do_mesmo_papel_sela(self):
        """A E1.3 (do node-backend), com o Entregar e o `Cobre:` nela: a decisão da E1.1 não se aplica e pode faltar."""
        arq = self.brief_da(cobre="E1.3", entregar="E1.3")
        self.assertNotIn("na E1.1 use", arq.read_text(encoding="utf-8"))
        self.assertIn("aplicáveis a E1.3: presentes", self.assert_selado(arq))

    def test_volta_legitima_sela(self):
        self.brief_da()
        self.assert_selado(self.volta_de())


class Unidade(unittest.TestCase):
    """`conferir_cobre` sozinho: cada guarda com o ramo de falha que o `corte` não cobre no fim a fim (E1.1495)."""

    def conferir(self, cabecalho, entregar="E1.1", destino="forge:node-backend"):
        texto = f"Agente destino: {destino}\n{cabecalho}\n\n## Entregar\n- a função f em bin/app ({entregar})\n"
        pedido = harness.fc.ler_pedido_brief(PEDIDO)
        return harness.fc.conferir_cobre(texto, harness.fc.secoes_por(texto, harness.fc.CABECALHO_BRIEF), pedido, destino)

    def reprovas(self, saida):
        return [linha for linha, reprova in saida if reprova]

    def test_legitimo_nao_reprova(self):
        self.assertEqual(self.reprovas(self.conferir("Tipo: codigo\nEtapa: codigo   Cobre: E1.1")), [])

    def test_c_cobre_do_papel_fora_do_entregar_reprova(self):
        """(c) isolado: E1.3 é do node-backend, mas o Entregar cita só a E1.1."""
        self.assertEqual(self.reprovas(self.conferir("Tipo: codigo\nEtapa: codigo   Cobre: E1.3")),
                         ['Cobre: "E1.3" não é a etapa citada no Entregar (R-BRIEF)'])

    def test_d_cobre_de_outro_papel_citado_reprova(self):
        """(d) isolado: E1.2 é do tech-lead, citada no Entregar, para o node-backend."""
        saida = self.reprovas(self.conferir("Tipo: codigo\nEtapa: codigo   Cobre: E1.2", entregar="E1.2"))
        self.assertEqual(len(saida), 1, saida)
        self.assertIn('Cobre: "E1.2" é etapa de outro papel', saida[0])

    def test_d_sem_destino_nao_confere_o_papel(self):
        self.assertEqual(self.reprovas(self.conferir("Tipo: codigo\nEtapa: codigo   Cobre: E1.2", entregar="E1.2", destino="")), [])

    def test_a_forma_de_item_reprova(self):
        self.assertEqual(len(self.reprovas(self.conferir("Tipo: codigo\nEtapa: codigo   Cobre: E1"))), 1)

    def test_review_sem_cobre_nao_reprova(self):
        self.assertEqual(self.reprovas(self.conferir("Tipo: review\nEtapa: codigo", destino="forge:tech-lead")), [])

    def test_volta_sem_cobre_reprova(self):
        self.assertEqual(len(self.reprovas(self.conferir("Tipo: volta\nEtapa: codigo"))), 1)

    def test_sem_cobre_com_etapa_do_destino_no_entregar_reprova_em_qualquer_tipo(self):
        for tipo in ("", "Tipo: qa\n", "Tipo: review\n", "Tipo: Codigo\n"):
            with self.subTest(tipo=tipo):
                self.assertEqual(len(self.reprovas(self.conferir(f"{tipo}Etapa: codigo"))), 1)

    def test_sem_cobre_com_etapa_de_outro_papel_no_entregar_nao_reprova(self):
        """A E1.2 é do tech-lead; o brief de QA para o node-backend que só a cita não exige o Cobre."""
        self.assertEqual(self.reprovas(self.conferir("Tipo: qa\nEtapa: codigo", entregar="E1.2")), [])

    def test_volta_sem_cobre_de_etapa_de_outro_papel_reprova(self):
        """A volta exige o Cobre pelo tipo, mesmo sem etapa do destino no Entregar."""
        self.assertEqual(len(self.reprovas(self.conferir("Tipo: volta\nEtapa: codigo", entregar="E1.2"))), 1)

    def test_sem_cobre_com_etapa_fora_do_pedido_no_entregar_nao_reprova_aqui(self):
        """A E1.99 não é etapa do pedido (a `citação` a reprova em outra linha); aqui ela não decide o Cobre nem quebra a conferência."""
        self.assertEqual(self.reprovas(self.conferir("Tipo: qa\nEtapa: codigo", entregar="E1.99")), [])

    def test_pedido_sem_etapas_nao_confere(self):
        texto = "Tipo: codigo\nEtapa: codigo\n\n## Entregar\n- f\n"
        pedido = harness.fc.ler_pedido_brief("## Escopo\n- E1. X\n")
        self.assertEqual(harness.fc.conferir_cobre(texto, {}, pedido, "forge:node-backend"), [])


if __name__ == "__main__":
    unittest.main()
