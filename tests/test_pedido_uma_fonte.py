"""BRIEF-PEDIDO-UMA-FONTE (v049, E1.1443): o brief de parecer manda gravar um `pedido:` só, e o consumidor só lê `pedido:` entre crases.

Testes escritos antes do código (desenho 64: T7 a T13).
- T7 a T12: o brief de parecer (Etapa review) com o `pedido:` do Entregar e o da linha `envio:`; "sela" é `brief selar` rc 0.
- T13: o consumidor do anexo do portão (`PEDIDO_NO_ENTREGAR`) só ancora o valor entre crases (`pedido: X` dentro de crases).
Os que provam o defeito (T9, T10, T13) caem na base; T7, T8, T11, T12 e os dois casos de guarda do T13 passam nela e seguem passando."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_conferencia_dois_pedidos as dois  # noqa: E402
import test_selo_e_entrega as base  # noqa: E402

REGRA = "BRIEF-PEDIDO-UMA-FONTE"
ENVIO = ("- envio: commit só do parecer (`git add <caminho>`), com `pedido: exemplo` no frontmatter (o id do pedido, nunca o nome da branch, "
         "que o `forge-check docs` recusa); `git push origin melhoria/x`; se o remoto avançou, `git pull --rebase` sobre o commit do parecer "
         "e reenvie (nunca merge nem `--force`; R-VERIFY)")


class PedidoDoParecer(base.Repositorio):
    """Brief de `Etapa: review` gerado por `brief gerar`, com o Entregar e a linha `envio:` editados como o Jarvis faria."""

    def parecer(self, entregar, envios=(ENVIO,), cabecalho=None):
        rc, saida = self.rodar("brief", "gerar", "--pedido", "exemplo", "--destino", "forge:tech-lead", "--branch", "melhoria/x",
                               "--etapa", "review", "--gravar")
        self.assertEqual(rc, 0, saida)
        arq = self.proj / "docs" / "briefs" / "exemplo-tech-lead-1.md"
        texto = arq.read_text(encoding="utf-8").split("\n", 1)[1]  # o comentário do gerador
        linha_preencher = "- PREENCHER: o que esta etapa entrega, cada item citando o ID do pedido\n"
        self.assertIn(linha_preencher, texto)
        texto = texto.replace("\n## Entregar\n", "\n## Objetivo\nFazer X (E1).\n\n## Entregar\n", 1)
        texto = texto.replace(linha_preencher, "".join(f"- {e}\n" for e in entregar))
        self.assertIn(ENVIO, texto)
        texto = texto.replace(ENVIO + "\n", "".join(f"{e}\n" for e in envios))
        if cabecalho:
            texto = texto.replace("Pedido: exemplo\n", f"Pedido: {cabecalho}\n")
        corte, pronto = texto.index("## Marca de corte"), texto.index("## Pronto quando")
        texto = texto[:corte] + texto[pronto:]
        texto = texto.replace("- PQ-N (cmd): `forge-check docs --base develop` · espera: rc=0\n", "").replace(
            "- PQ-N (cmd): `forge-check pr exemplo --previo --base develop` · espera: rc=0, rodado depois do commit do parecer\n", "")
        texto = texto.replace("- PQ-N (cmd): `<comando>` · espera: rc=0 | contém '<t>' | igual '<t>' | linhas=N | linhas>=N · PREENCHER\n",
                              "- PQ-1 (cmd): `git rev-parse HEAD` · espera: rc=0\n")
        texto = texto.replace("- PQ-N (arquivo): `test -e <caminho>` · PREENCHER\n", "").replace(
            "- PQ-N (push): `git ls-remote origin refs/heads/melhoria/x` igual ao head local · PREENCHER\n", "")
        self.assertNotIn("PREENCHER", texto)
        arq.write_text(texto, encoding="utf-8")
        return arq

    def envio_de(self, valor):
        return ENVIO.replace("`pedido: exemplo`", f"`pedido: {valor}`")

    def assert_sela(self, arq):
        rc, saida = self.rodar("brief", "selar", "--arquivo", f"docs/briefs/{arq.name}", "--pedido", "exemplo")
        self.assertEqual(rc, 0, saida)
        self.assertNotIn(REGRA, saida)

    def assert_reprova(self, arq):
        rc, saida = self.rodar("brief", "selar", "--arquivo", f"docs/briefs/{arq.name}", "--pedido", "exemplo")
        self.assertEqual(rc, 1, saida)
        self.assertIn(REGRA, saida)
        self.assertEqual(fc_selos(self), [], "reprovado não grava selo")

    def test_t7_prosa_sem_crase_nao_e_lida(self):
        """L1: 'pedido: do parecer é o id', sem crase, e o envio v048: sela (o consumidor e a guarda só leem entre crases)."""
        arq = self.parecer(["gravar docs/reviews/x.md: o pedido: do parecer é o id (E1.2)"], envios=(self.envio_de("v048"),))
        self.assert_sela(arq)

    def test_t8_dois_pareceres_de_dois_pedidos_pareados_selam(self):
        """L2: cada `pedido:` na linha do caminho do seu parecer e o do envio entre eles: sela."""
        arq = self.parecer(["gravar docs/reviews/release-0.47.16.md com `pedido: release-0.47.16` (E1.2)",
                            "gravar docs/reviews/y.md com `pedido: v048` (E1.2)"], envios=(self.envio_de("v048"),))
        self.assert_sela(arq)

    def test_t9_envio_sem_valor_vale_o_pedido_do_brief_e_o_entregar_diverge(self):
        """B4: a linha `- envio:` sem `pedido:` vale o id do pedido (exemplo); o Entregar manda `v0481` na linha do caminho: rc 1."""
        envio_vazio = "- envio: commit só do parecer (`git add <caminho>`); `git push origin melhoria/x`"
        arq = self.parecer(["gravar docs/reviews/x.md com `pedido: v0481` (E1.2)"], envios=(envio_vazio,))
        self.assert_reprova(arq)

    def test_t10_duas_linhas_envio_com_valores_diferentes_reprovam(self):
        """B5: duas linhas `- envio:` (v048 e v0481), cada uma pareada a um caminho do Entregar: rc 1 (envio-duplo)."""
        arq = self.parecer(["gravar docs/reviews/a.md com `pedido: v048` (E1.2)", "gravar docs/reviews/b.md com `pedido: v0481` (E1.2)"],
                           envios=(self.envio_de("v048"), self.envio_de("v0481")))
        self.assert_reprova(arq)

    def test_t11_sem_envio_o_pedido_do_cabecalho_como_caminho_vale_o_id(self):
        """L5: sem a linha `envio:`, com `Pedido: docs/pedidos/exemplo.md` e o Entregar `exemplo`: sela (a referência é o id, não o texto cru)."""
        arq = self.parecer(["gravar docs/reviews/x.md com `pedido: exemplo` (E1.2)"], envios=(), cabecalho="docs/pedidos/exemplo.md")
        self.assert_sela(arq)

    def test_t12_sufixo_rev_do_envio_nao_diverge(self):
        """G2 ao contrário: o Entregar `exemplo` e o envio `exemplo-REV`: sela."""
        arq = self.parecer(["gravar docs/reviews/x.md com `pedido: exemplo` (E1.2)"], envios=(self.envio_de("exemplo-REV"),))
        self.assert_sela(arq)


def fc_selos(caso):
    return base.fc.selos_do_pedido(caso.pedido())


class ConsumidorSoLeCrase(dois.ParecerMandadoPeloPortao):
    """T13 (B2, B3): o parecer mandado pelo portão só ancora o `pedido:` escrito entre crases no Entregar."""

    def manda_com(self, pedido_do_brief):
        return f"{pedido_do_brief}, branch: melhoria/x, commit: {self.revisado}"

    def test_t13_valor_sem_crase_nao_ancora_o_anexo(self):
        self.portao(manda=self.manda_com(f"pedido: {self.RELEASE}"))
        self.parecer()
        self.assert_fora()

    def test_t13_valor_com_crase_ancora_o_anexo(self):
        self.portao(manda=self.manda_com(f"`pedido: {self.RELEASE}`"))
        self.parecer()
        self.assert_anexo()

    def test_t13_grafia_em_negrito_nao_ancora_o_anexo(self):
        self.portao(manda=self.manda_com("**pedido:** v0481"))
        self.parecer(pedido="v0481")
        self.assert_fora()

    def test_t13c_crase_no_fim_da_linha_e_valor_na_seguinte_nao_ancora_o_anexo(self):
        """A1 (ataques 315): a guarda lê linha por linha; o consumidor lê o Entregar juntado com `\\n`. O `pedido:` entre crase partido
        em duas linhas não pode ser lido só pelo consumidor, ou o valor que a guarda não viu viraria anexo."""
        self.portao(manda=f"`pedido:\nv0481`, branch: melhoria/x, commit: {self.revisado}")
        self.parecer(pedido="v0481")
        self.assert_fora()


for _nome in [n for n in dir(dois.ParecerMandadoPeloPortao) if n.startswith("test_")]:  # os herdados rodam no módulo de origem
    setattr(ConsumidorSoLeCrase, _nome, None)


if __name__ == "__main__":
    unittest.main()
