"""BRIEF-SELAR-CONFERE-PREMISSAS (v049 E1.1274, P1a do desenho E1.1265): o `brief selar` recusa o brief cujo Entregar escreve um
desenho novo em docs/arquitetura/ quando outro desenho já cita um cartão da etapa do `Cobre:` (tirado do pedido, nunca do brief),
salvo se o `## Ler` ou o `## Entregar` o citam pelo nome. A unidade chama `premissa_do_desenho_existente` direto, com o quadro e
as pastas num tmp; o fim a fim roda o `brief selar` com o ambiente limpo e o Python em `-I`."""
import os
import subprocess
import sys
import tempfile
import shutil
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from test_selo_e_entrega import FORGE_CHECK, Repositorio, fc  # noqa: E402
from trocar_texto import trocar  # noqa: E402

PEDIDO = """---
id: exemplo
---
# Pedido EXEMPLO

## Escopo
- E1. Fazer o recurso X · `confirmado`

## Etapas
- E1.1 (software-architect): {etapa}
- E1.2 (tech-lead): review do recurso X.

## Histórico
- 2026-01-01 09:00: aberto
"""

BRIEF = """Agente destino: forge:software-architect
Pedido: exemplo
Branch: melhoria/x   Base: develop
Etapa: codigo   Cobre: E1.1

## Objetivo
{objetivo}

## Ler
{ler}

## Entregar
{entregar}

## Fora do escopo
{fora}
"""

NOVO = "- o desenho em `docs/arquitetura/x-novo.md` (E1.1)"
LINHA = "premissa: o cartão CARD-X já tem desenho em docs/arquitetura/x-antigo.md; evolua-o (cite-o no Ler) ou diga no Entregar por que outro"


class Unidade(unittest.TestCase):
    """A função sobre um tmp sem git (a cópia principal é a própria raiz) e `RAIZES_DE_BRIEF` apontada para um `home` do tmp."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-desenho-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.raiz, self.contrib = self.tmp / "proj", self.tmp / "home" / ".forge-contrib"
        self.raiz.mkdir()
        self.contrib.mkdir(parents=True)
        for alvo, valor in (("RAIZES_DE_BRIEF", (self.contrib,)), ("raiz_principal", Path)):
            p = mock.patch.object(fc, alvo, valor)
            p.start()
            self.addCleanup(p.stop)
        self.quadro("CARD-X", "CARD-Z", "EXT-1")
        self.gravar("docs/arquitetura/x-antigo.md", "# Desenho\nO cartão CARD-X entra assim.\n")

    def gravar(self, rel, texto, base=None):
        arq = (base or self.raiz) / rel
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_text(texto, encoding="utf-8")
        return arq

    def quadro(self, *ids):
        self.gravar("KANBAN.md", "# Quadro\n| ID | Título |\n|---|---|\n" + "".join(f"| {i} | t |\n" for i in ids))

    def premissas(self, etapa="desenho do cartão CARD-X.", entregar=NOVO, ler="- nada", fora="- nada", objetivo="Fazer X (E1)."):
        texto = BRIEF.format(objetivo=objetivo, ler=ler, entregar=entregar, fora=fora)
        try:  # pasta ausente ou cartão sem desenho nunca derruba o selo: exceção aqui é falha do comportamento, não do teste
            saida = fc.premissa_do_desenho_existente(self.raiz, texto, fc.secoes_por(texto, fc.CABECALHO_BRIEF), PEDIDO.format(etapa=etapa))
        except Exception as erro:  # noqa: BLE001 - qualquer exceção é o selo caído
            self.fail(f"a premissa derrubou o selo: {erro!r}")
        return [(linha, reprova) for linha, reprova in saida if "premissa:" in linha]

    def test_t1_desenho_novo_de_cartao_com_desenho_reprova(self):
        self.assertEqual(self.premissas(), [(LINHA, True)])

    def test_t2_desenho_citado_no_ler_ou_no_entregar_dispensa(self):
        self.assertEqual(self.premissas(ler="- docs/arquitetura/x-antigo.md: o desenho anterior"), [])
        self.assertEqual(self.premissas(entregar=NOVO + "\n- outro desenho porque x-antigo.md trata de Y (E1.1)"), [])

    def test_t3_o_entregar_que_regrava_o_proprio_desenho_nao_reprova(self):
        self.assertEqual(self.premissas(entregar="- o desenho em `docs/arquitetura/x-antigo.md` (E1.1)"), [])

    def test_t3_o_proprio_desenho_nao_e_lido(self):
        outro = self.gravar("docs/arquitetura/y.md", "nada\n")
        with mock.patch.object(fc, "_ler_regular", wraps=fc._ler_regular) as ler:
            self.premissas(entregar="- o desenho em `docs/arquitetura/x-antigo.md` (E1.1)")
        lidos = {Path(c.args[0]) for c in ler.call_args_list}
        self.assertIn(outro, lidos)
        self.assertNotIn(self.raiz / "docs/arquitetura/x-antigo.md", lidos)

    def test_t4_brief_que_nao_escreve_desenho_nao_e_tocado(self):
        self.assertEqual(self.premissas(entregar="- a função f em `bin/app` (E1.1)"), [])

    def test_t5_familia_do_id_nao_casa(self):
        self.gravar("docs/arquitetura/x-antigo.md", "O cartão EXT-10 e o EXT-1-B entram assim.\n")
        self.assertEqual(self.premissas(etapa="desenho do cartão EXT-1."), [])

    def test_t6_link_no_lugar_do_desenho_nao_e_lido(self):
        fora = self.gravar("fora/x.md", "O cartão CARD-X.\n", base=self.tmp)
        (self.raiz / "docs/arquitetura/x-antigo.md").unlink()
        (self.raiz / "docs/arquitetura/x-antigo.md").symlink_to(fora)
        self.assertEqual(self.premissas(), [])

    def test_t6_pasta_de_desenho_que_e_link_para_fora_nao_e_lida(self):
        self.gravar("fora/x-antigo.md", "O cartão CARD-X.\n", base=self.tmp)
        shutil.rmtree(self.raiz / "docs/arquitetura")
        (self.raiz / "docs/arquitetura").symlink_to(self.tmp / "fora", target_is_directory=True)
        self.assertEqual(self.premissas(), [])

    def test_t7_desenho_so_na_raiz_de_brief_reprova(self):
        (self.raiz / "docs/arquitetura/x-antigo.md").unlink()
        self.gravar("docs/arquitetura/y.md", "CARD-X\n", base=self.contrib)
        self.assertEqual(self.premissas(), [(trocar(LINHA, "docs/arquitetura/x-antigo.md", f"{self.contrib}/docs/arquitetura/y.md"), True)])

    def test_t8_citacao_so_no_fora_do_escopo_nao_dispensa(self):
        self.assertEqual(self.premissas(fora="- docs/arquitetura/x-antigo.md fica para outro"), [(LINHA, True)])

    def test_id_fora_do_quadro_nao_conta(self):
        self.gravar("docs/arquitetura/x-antigo.md", "O cartão CARD-Y.\n")
        self.assertEqual(self.premissas(etapa="desenho do cartão CARD-Y."), [])

    def test_id_so_no_brief_nao_conta(self):
        self.gravar("docs/arquitetura/x-antigo.md", "O cartão CARD-Z.\n")
        self.assertEqual(self.premissas(etapa="desenho do recurso.", objetivo="Desenho do cartão CARD-Z (E1)."), [])

    def test_mais_de_10_cartoes_avisa_e_confere_os_10_primeiros(self):
        ids = [f"CARD-{n}" for n in range(1, 12)]
        self.quadro(*ids)
        self.gravar("docs/arquitetura/x-antigo.md", "O cartão CARD-11.\n")
        self.assertEqual(self.premissas(etapa="cartões " + ", ".join(ids) + "."),
                         [("aviso: premissa: mais de 10 cartões no Cobre; conferidos os 10 primeiros", False)])

    def test_pasta_alem_do_teto_avisa_e_nao_le_o_excedente(self):
        for n in range(400):
            self.gravar(f"docs/arquitetura/a{n:03}.md", "nada\n")
        (self.raiz / "docs/arquitetura/x-antigo.md").rename(self.raiz / "docs/arquitetura/zz.md")
        self.assertEqual(self.premissas(), [("aviso: premissa: desenhos além do teto de 400 por pasta não conferidos", False)])

    def test_pasta_alem_do_teto_avisa_mesmo_com_pasta_lida_depois(self):
        for n in range(400):
            self.gravar(f"docs/arquitetura/a{n:03}.md", "nada\n")
        (self.raiz / "docs/arquitetura/x-antigo.md").rename(self.raiz / "docs/arquitetura/zz.md")
        self.gravar("docs/architecture/b.md", "nada\n")  # pasta lida depois da que excedeu não apaga o aviso
        self.assertEqual(self.premissas(), [("aviso: premissa: desenhos além do teto de 400 por pasta não conferidos", False)])


class FimAFim(Repositorio):
    """O `brief selar` liga a premissa em `avaliar_brief`: reprova e sela; FIFO na pasta de desenho não trava o selo."""

    def setUp(self):
        super().setUp()
        self.gravar("docs/pedidos/exemplo.md", PEDIDO.format(etapa="desenho do cartão CARD-X."))
        self.gravar("KANBAN.md", "# Quadro\n| ID | Título |\n|---|---|\n| CARD-X | t |\n")
        self.gravar("docs/arquitetura/x-antigo.md", "O cartão CARD-X entra assim.\n")

    def rodar(self, *args):  # AR-4 e AR-5: ambiente limpo (o do Repositorio) e Python isolado
        r = subprocess.run([sys.executable, "-I", str(FORGE_CHECK), "--raiz", str(self.proj), *map(str, args)], capture_output=True,
                           text=True, env=self.env, timeout=120)
        return r.returncode, r.stdout + r.stderr

    def selar_com(self, linhas):
        """O brief do arquiteto que o `brief gerar` monta, completado como o Jarvis faria (o de `Repositorio.brief` é do dev)."""
        rc, saida = self.rodar("brief", "gerar", "--pedido", "exemplo", "--destino", "forge:software-architect", "--branch", "melhoria/x",
                               "--etapa", "codigo", "--gravar")
        self.assertEqual(rc, 0, saida)
        arq = self.proj / "docs" / "briefs" / "exemplo-software-architect-1.md"
        texto = arq.read_text(encoding="utf-8").split("\n", 1)[1]  # sem o comentário do gerador
        texto = trocar(texto, "Cobre: E1.1\n", "Cobre: E1.1\n\n## Objetivo\nDesenhar X (E1).\n")
        texto = trocar(texto, "- PREENCHER: o que esta etapa entrega, cada item citando o ID do pedido\n", f"{linhas}\n")
        texto = trocar(texto, "- arquivos: PREENCHER: caminhos, pastas/ ou globs que esta etapa toca, tirados do desenho",
                              "- arquivos: docs/arquitetura/x-novo.md")
        texto = texto[:texto.index("## Marca de corte")] + texto[texto.index("## Pronto quando"):]
        pronto = texto.index("## Pronto quando")  # o arquiteto não tem Bash: só a prova de arquivo (v049 E1.3096)
        texto = (texto[:pronto] + "## Pronto quando\n- PQ-1 (arquivo): `test -e docs/arquitetura/x-novo.md` · desenho gravado\n\n"
                 + texto[texto.index("## ", pronto + 1):])
        arq.write_text(texto, encoding="utf-8")
        return self.selar(arq)

    def test_desenho_novo_reprova(self):
        rc, saida = self.selar_com("- o desenho `docs/arquitetura/x-novo.md` (E1.1)")
        self.assertEqual(rc, 1, saida)
        self.assertIn(LINHA, saida)
        self.assertIn("resultado: reprovado (sem selo)", saida)

    def test_desenho_citado_no_entregar_sela(self):
        rc, saida = self.selar_com("- o desenho `docs/arquitetura/x-novo.md`, que substitui x-antigo.md (E1.1)")
        self.assertNotIn("premissa:", saida)
        self.assertEqual(rc, 0, saida)

    def test_fifo_na_pasta_de_desenho_nao_trava(self):
        os.mkfifo(self.proj / "docs/arquitetura/fifo.md")
        (self.proj / "docs/arquitetura/zero.md").symlink_to("/dev/zero")
        rc, saida = self.selar_com("- o desenho `docs/arquitetura/x-novo.md` (E1.1)")  # o timeout do subprocesso é o limite
        self.assertEqual(rc, 1, saida)
        self.assertIn(LINHA, saida)


if __name__ == "__main__":
    unittest.main()
