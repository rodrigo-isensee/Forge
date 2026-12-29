"""VOLTA-BRIEF-SELADO-APAGADO (v048 E14.1231): a contagem das voltas do item (R-QA, 3.a volta em diante) vem das linhas `brief selado`
do `## Histórico` do pedido, não dos arquivos presentes em docs/briefs/. Apagar o brief de volta selado não baixa a contagem: o selado
sem arquivo legível tem a `Branch:` desconhecida e conta como volta do item (falha fechada, nunca zero)."""
import contextlib
import hashlib
import io
import os
import sys
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_brief_volta_selada  # noqa: E402
from test_forge import ambiente_limpo  # noqa: E402
from test_volta_por_delta import carregar_forge_check, selar  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from trocar_texto import trocar  # noqa: E402


class _Base(test_brief_volta_selada._SemTestesHerdados):
    """A base do `BriefDeVolta` com o `gerar_cru` do `VoltaSelada`, sem rodar os testes deles aqui."""

    gerar_cru = test_brief_volta_selada.VoltaSelada.gerar_cru

    def voltas_seladas_apagadas(self, quantas):
        """Sela o anterior e `quantas` voltas em cadeia, uma a partir da outra, e apaga os arquivos delas (o selo fica no Histórico)."""
        selar(self.pedido, self.brief_anterior)
        de, criados = self.rel_anterior, []
        for i in range(quantas):
            rc, saida = self.gerar_cru(volta=de)
            self.assertEqual(rc, 0, saida)
            arq = self.repo / "docs" / "briefs" / f"pedido-sintetico-dev-exemplo-apagado-{i + 1}.md"
            arq.write_text(self.preenchido(saida), encoding="utf-8")
            selar(self.pedido, arq)
            de = f"docs/briefs/{arq.name}"
            criados.append(arq)
        for arq in criados:
            arq.unlink()
        return criados


class SeladoSemProva(_Base):
    """E14.1265 (review A1, segurança A1 e A2): o selado com sha256 fora dos selos dele, ou trocado por link simbólico, conta como o
    apagado: volta do item, sem ser lido nem virar sucessor. A numeração subida por ele diz na conferência a saída (review A2)."""

    def test_sobrescrita_com_qualquer_texto_conta_como_volta(self):  # sonda review S1: "rascunho qualquer" na volta 1 selada
        volta1, = self.voltas_seladas_apagadas(1)
        volta1.write_text("rascunho qualquer\n", encoding="utf-8")
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 0, saida)
        self.assertNotIn("## Entregar (volta 1)\n", saida)
        self.assertIn("## Entregar (volta 2)\n", saida)

    def test_volta_sem_volta_de_ou_vazia_conta(self):  # sonda segurança S1: a volta 1 selada sem a linha `Volta-de:` ou com 0 bytes
        selar(self.pedido, self.brief_anterior)
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 0, saida)
        volta1 = self.repo / "docs" / "briefs" / "pedido-sintetico-dev-exemplo-v1.md"
        texto = self.preenchido(saida)
        volta1.write_text(texto, encoding="utf-8")
        selar(self.pedido, volta1)
        for adulterado in ("".join(l for l in texto.splitlines(keepends=True) if not l.startswith("Volta-de:")), ""):
            volta1.write_text(adulterado, encoding="utf-8")
            rc, saida = self.gerar_cru()
            self.assertEqual(rc, 0, saida)
            self.assertIn("## Entregar (volta 2)\n", saida)

    def test_volta_trocada_por_link_conta(self):  # sonda segurança S2: a volta 1 selada vira link simbólico para o pedido
        volta1, = self.voltas_seladas_apagadas(1)
        volta1.symlink_to(self.pedido)
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 0, saida)
        self.assertIn("## Entregar (volta 2)\n", saida)

    def test_link_para_o_proprio_nao_sai_da_contagem(self):  # sonda segurança S4: as duas apagadas viram link para o brief conferido
        criados = self.voltas_seladas_apagadas(2)
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 0, saida)
        a_mao = trocar(self.preenchido(saida), "## Entregar (volta 3)\n","## Entregar (volta 1)\n")
        a_mao = "".join(l for l in a_mao.splitlines(keepends=True) if "Restrição da volta" not in l)
        nome = "pedido-sintetico-dev-exemplo-a-mao.md"
        for arq in criados:
            arq.symlink_to(self.repo / "docs" / "briefs" / nome)
        rc, conferencia = self.conferir(a_mao, nome=nome)
        self.assertNotEqual(rc, 0, conferencia)
        self.assertIn("(volta 3 do item) sem", conferencia)

    def test_a_mao_no_nome_de_volta_selada_conta(self):  # sonda segurança S6 (A4): o brief à mão gravado sobre a 2.a volta selada
        criados = self.voltas_seladas_apagadas(2)
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 0, saida)
        a_mao = trocar(self.preenchido(saida), "## Entregar (volta 3)\n","## Entregar (volta 1)\n")
        a_mao = "".join(l for l in a_mao.splitlines(keepends=True) if "Restrição da volta" not in l)
        rc, conferencia = self.conferir(a_mao, nome=criados[-1].name)
        self.assertNotEqual(rc, 0, conferencia)
        self.assertIn("volta: Entregar (volta 3 do item) sem", conferencia)

    def selado_acima_e_no_teto(self, sobra):
        """Sela o brief de outro item preenchido até o teto (1 MiB) mais `sobra` bytes; devolve a saída do `gerar --volta`."""
        outro, texto = self.selado_de_outro_item()
        cru = texto.encode("utf-8")
        outro.write_bytes(cru + b"\n" * ((1 << 20) - len(cru) + sobra))
        selar(self.pedido, outro)
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 0, saida)
        return saida

    def test_selado_acima_do_teto_conta_sem_ser_lido(self):  # review A3: acima de 1 MiB, volta sem prova
        self.assertIn("## Entregar (volta 2)\n", self.selado_acima_e_no_teto(1))

    def test_selado_no_teto_e_lido(self):  # controle da borda: com 1 MiB exato, o de outro item é lido e fica fora
        self.assertIn("## Entregar (volta 1)\n", self.selado_acima_e_no_teto(0))

    def selado_de_outro_item(self):
        """Sela o original e um brief sem `Volta-de:` com `Branch: melhoria/outro-item`; devolve (arquivo, texto) dele."""
        selar(self.pedido, self.brief_anterior)
        outro = self.repo / "docs" / "briefs" / "pedido-sintetico-dev-exemplo-outro-item.md"
        texto = self.brief_anterior.read_text(encoding="utf-8").replace("Branch: melhoria/x ", "Branch: melhoria/outro-item ")
        self.assertIn("Branch: melhoria/outro-item ", texto)
        outro.write_text(texto, encoding="utf-8")
        selar(self.pedido, outro)
        return outro, texto

    def test_selado_de_outro_item_apagado_diz_a_saida(self):  # sonda review S2 e review A2: o impasse tem saída escrita
        outro, _ = self.selado_de_outro_item()
        outro.unlink()
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 0, saida)
        self.assertIn("## Entregar (volta 2)\n", saida)  # falha fechada: o apagado não prova que é de outro item
        rc, conferencia = self.conferir(self.preenchido(saida), nome="pedido-sintetico-dev-exemplo-v2.md")
        self.assertNotEqual(rc, 0, conferencia)
        self.assertIn("numeração contornada", conferencia)
        self.assertIn("pedido-sintetico-dev-exemplo-outro-item.md\"), que pode(m) ser de outro item; Corrigir: restaure", conferencia)

    def test_selado_de_outro_item_restaurado_sai_do_impasse(self):  # controle da saída: restaurado, volta 1 e conferência sem recusa
        outro, texto = self.selado_de_outro_item()
        outro.unlink()
        outro.write_text(texto, encoding="utf-8")
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 0, saida)
        self.assertIn("## Entregar (volta 1)\n", saida)
        _, conferencia = self.conferir(self.preenchido(saida), nome="pedido-sintetico-dev-exemplo-v2.md")
        self.assertNotIn("numeração contornada", conferencia)

    def test_numeracao_a_mao_sem_selado_sumido_manda_gerar(self):  # o Corrigir antigo segue quando nada sumiu
        selar(self.pedido, self.brief_anterior)
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 0, saida)
        a_mao = trocar(self.preenchido(saida), "## Entregar (volta 1)\n","## Entregar (volta 2)\n")
        rc, conferencia = self.conferir(a_mao, nome="pedido-sintetico-dev-exemplo-v2.md")
        self.assertNotEqual(rc, 0, conferencia)
        self.assertIn("(volta 0); Corrigir: gere com `forge-check brief gerar --volta`", conferencia)


class VoltaContaPeloHistorico(_Base):
    def test_volta_apagada_nao_baixa_a_contagem_no_gerar(self):  # abuso: apagar a volta 1 selada e gerar de novo a partir do original
        self.voltas_seladas_apagadas(1)
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 0, saida)
        self.assertNotIn("## Entregar (volta 1)\n", saida)
        self.assertIn("## Entregar (volta 2)\n", saida)

    def test_duas_voltas_apagadas_trazem_a_restricao_da_terceira(self):
        self.voltas_seladas_apagadas(2)
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 0, saida)
        self.assertIn("## Entregar (volta 3)\n", saida)
        self.assertIn("Restrição da volta 3 (R-QA)", saida)

    def test_conferencia_conta_as_voltas_apagadas(self):  # o brief à mão "volta 1" depois de duas apagadas é a 3.a do item
        self.voltas_seladas_apagadas(2)
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 0, saida)
        a_mao = trocar(self.preenchido(saida), "## Entregar (volta 3)\n","## Entregar (volta 1)\n")
        a_mao = "".join(l for l in a_mao.splitlines(keepends=True) if "Restrição da volta" not in l)
        rc, conferencia = self.conferir(a_mao, nome="pedido-sintetico-dev-exemplo-a-mao.md")
        self.assertNotEqual(rc, 0, conferencia)
        self.assertIn("(volta 3 do item) sem", conferencia)

    def test_selado_ilegivel_conta_como_volta(self):  # falha fechada: o nome selado que não é arquivo legível não some da contagem
        selar(self.pedido, self.brief_anterior)
        pasta = self.repo / "docs" / "briefs" / "pedido-sintetico-dev-exemplo-pasta.md"
        selar(self.pedido, self.brief_anterior, rel=f"docs/briefs/{pasta.name}", sha="1" * 64)
        pasta.mkdir()
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 0, saida)
        self.assertIn("## Entregar (volta 2)\n", saida)

    def test_selado_presente_de_outra_branch_segue_fora(self):  # controle: só o desconhecido conta; o legível de outra branch não
        selar(self.pedido, self.brief_anterior)
        outro = self.repo / "docs" / "briefs" / "pedido-sintetico-dev-exemplo-outra.md"
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 0, saida)
        texto = trocar(self.preenchido(saida), "Branch: melhoria/x ","Branch: melhoria/outra ")  # volta de outro item, outro anterior
        texto = "".join("Volta-de: docs/briefs/outro-anterior.md sha256 " + "3" * 64 + "\n" if l.startswith("Volta-de:") else l
                        for l in texto.splitlines(keepends=True))
        outro.write_text(texto, encoding="utf-8")
        selar(self.pedido, outro)
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 0, saida)
        self.assertIn("## Entregar (volta 1)\n", saida)

    def test_nome_repetido_no_historico_conta_uma_vez(self):  # o brief selado de novo depois de editado é uma volta só
        self.voltas_seladas_apagadas(1)
        selar(self.pedido, self.brief_anterior, rel="docs/briefs/pedido-sintetico-dev-exemplo-apagado-1.md", sha="2" * 64)
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 0, saida)
        self.assertIn("## Entregar (volta 2)\n", saida)


class ProprioPelosBytesConferidos(_Base):
    """E14.1292 (segurança no #1127): a contagem tira o próprio brief pelo sha256 dos bytes que a conferência leu, não pela releitura
    do arquivo. A troca entre as duas leituras (à mão na primeira, o selado na segunda) é simulada sem laço: o texto conferido é o à
    mão e o disco guarda o selado quando `conferir_volta` conta."""

    def duas_voltas_seladas(self):
        """Sela o anterior e duas voltas em cadeia, sem apagar; devolve [(arquivo, bytes selados)] das duas."""
        selar(self.pedido, self.brief_anterior)
        de, criados = self.rel_anterior, []
        for i in range(2):
            rc, saida = self.gerar_cru(volta=de)
            self.assertEqual(rc, 0, saida)
            arq = self.repo / "docs" / "briefs" / f"pedido-sintetico-dev-exemplo-corrida-{i + 1}.md"
            arq.write_text(self.preenchido(saida), encoding="utf-8")
            selar(self.pedido, arq)
            de = f"docs/briefs/{arq.name}"
            criados.append((arq, arq.read_bytes()))
        return criados

    def contar(self, texto, alvo):
        modulo = carregar_forge_check()
        pedido_txt = self.pedido.read_text(encoding="utf-8")
        st = alvo.stat()  # I-231: o próprio é a identidade do arquivo lido e o sha256 vem do chamador
        return [l for l, r in modulo.conferir_volta(self.repo, texto, pedido_txt, "pedido-sintetico", None, None, proprio=(st.st_dev, st.st_ino),
                                                    sha_conferido=hashlib.sha256(texto.encode("utf-8")).hexdigest()) if r]

    def test_a_mao_conferido_com_o_selado_no_disco_conta(self):  # a sonda da corrida: 6 de 20 aprovavam antes
        (volta1, _), (alvo, selado) = self.duas_voltas_seladas()
        volta1.unlink()  # como na sonda: o à mão parte do original, sem sucessor presente
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 0, saida)
        a_mao = trocar(self.preenchido(saida), "## Entregar (volta 3)\n","## Entregar (volta 1)\n")
        a_mao = "".join(l for l in a_mao.splitlines(keepends=True) if "Restrição da volta" not in l)
        self.assertEqual(alvo.read_bytes(), selado)  # 2.a leitura: o selado; 1.a (o texto conferido): o à mão
        linhas = self.contar(a_mao, alvo)
        self.assertTrue([l for l in linhas if "(volta 3 do item) sem" in l], linhas)

    def test_selado_conferido_segue_fora_da_contagem(self):  # controle: os bytes conferidos são os selados, o próprio sai
        _, (alvo, selado) = self.duas_voltas_seladas()
        linhas = self.contar(selado.decode("utf-8"), alvo)
        self.assertFalse([l for l in linhas if "(volta 3 do item) sem" in l], linhas)


class AtaquesDaContagem(ProprioPelosBytesConferidos):
    """I-231 (AT1 a AT3 de docs/security/ameacas/v049-i231-ataques.md): de ponta a ponta pelo `brief selar` e pelo `brief`, no
    processo, com a troca injetada entre a leitura do brief e a contagem das voltas (sem dormir)."""
    test_a_mao_conferido_com_o_selado_no_disco_conta = test_selado_conferido_segue_fora_da_contagem = None

    def a_mao(self):
        """(volta 2 selada, bytes dela, à mão): o à mão é a volta 1 renumerada, sem a "Restrição da volta", para o nome da selada."""
        (volta1, self.bytes_da_volta1), (alvo, selado) = self.duas_voltas_seladas()
        volta1.unlink()
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 0, saida)
        a_mao = trocar(self.preenchido(saida), "## Entregar (volta 3)\n","## Entregar (volta 1)\n")
        return alvo, selado, "".join(l for l in a_mao.splitlines(keepends=True) if "Restrição da volta" not in l).encode("utf-8")

    def rodar(self, troca, *args, lidos=None):
        """(rc, saída) do forge-check no processo; `troca` roda antes da contagem, e `lidos` guarda o sha256 conferido de cada uma."""
        with mock.patch.dict(os.environ, dict(ambiente_limpo(), HOME=str(self.home)), clear=True):  # AR-4; RAIZES_DE_BRIEF sai do HOME
            modulo = carregar_forge_check()
            contar = modulo.voltas_da_branch

            def trocado(*a, **kw):
                troca()
                (lidos if lidos is not None else []).append(a[5])
                return contar(*a, **kw)
            argv = ["forge-check", "--raiz", str(self.repo), "brief", *map(str, args), "--pedido", str(self.pedido),
                    "--destino", "forge:dev-exemplo", "--ref", "melhoria/x"]
            with mock.patch.object(modulo, "voltas_da_branch", trocado), mock.patch.object(sys, "argv", argv), \
                    contextlib.redirect_stdout(io.StringIO()) as saida:
                rc = modulo.main()
        return rc, saida.getvalue()

    def trocar(self, alvo, dado):
        (alvo.parent / ".troca").write_bytes(dado)
        os.replace(alvo.parent / ".troca", alvo)

    def test_troca_entre_conferencia_e_contagem_reprova(self):  # AT1
        alvo, selado, a_mao = self.a_mao()
        alvo.write_bytes(a_mao)
        rc, saida = self.rodar(lambda: alvo.write_bytes(selado), "selar", "--arquivo", f"docs/briefs/{alvo.name}")
        self.assertEqual(rc, 1, saida)
        self.assertIn("(volta 3 do item) sem", saida)
        self.assertIn("resultado: reprovado (sem selo)", saida)
        self.assertNotIn(f"{alvo.name} {hashlib.sha256(a_mao).hexdigest()}", self.pedido.read_text(encoding="utf-8"))

    def test_troca_em_laco_nunca_aprova_o_a_mao(self):  # AT2: os.replace numa thread durante até 40 conferências e 10 s
        alvo, selado, a_mao = self.a_mao()
        parar, sha_a_mao, aprovados, leram_o_a_mao = threading.Event(), hashlib.sha256(a_mao).hexdigest(), 0, 0

        def alternar():
            while not parar.is_set():
                self.trocar(alvo, a_mao)
                self.trocar(alvo, selado)
        thread, fim = threading.Thread(target=alternar), time.monotonic() + 10
        thread.start()
        try:
            for _ in range(40):
                lidos = []
                _, saida = self.rodar(lambda: None, "selar", "--arquivo", f"docs/briefs/{alvo.name}", lidos=lidos)
                leram_o_a_mao += sha_a_mao in lidos
                aprovados += sha_a_mao in lidos and "(volta 3 do item) sem" not in saida
                if time.monotonic() > fim:
                    break
        finally:
            parar.set()
            thread.join()
        self.assertEqual(aprovados, 0)
        self.assertNotIn(f"{alvo.name} {sha_a_mao}", self.pedido.read_text(encoding="utf-8"))  # o à mão é a volta 1, selada com outro nome
        self.assertGreater(leram_o_a_mao, 0)

    def test_link_para_o_selado_nao_tira_o_proprio(self):  # AT3: o link fixo, a troca por link e a cópia de outra pasta
        alvo, selado, a_mao = self.a_mao()
        fora = self.tmp / "fora" / alvo.name
        fora.parent.mkdir()
        casos = (("link fixo", lambda: (alvo.write_bytes(a_mao), fora.symlink_to(alvo)), lambda: self.trocar(alvo, selado)),
                 ("troca por link", lambda: fora.write_bytes(a_mao), lambda: (fora.unlink(), fora.symlink_to(alvo))))
        for caso, preparo, troca in casos:
            with self.subTest(caso):
                preparo()
                _, saida = self.rodar(troca, fora)
                self.assertIn("(volta 3 do item) sem", saida)
                self.assertEqual(alvo.read_bytes(), selado)
                fora.unlink()
        (self.repo / "docs" / "briefs" / "pedido-sintetico-dev-exemplo-corrida-1.md").write_bytes(self.bytes_da_volta1)
        fora.write_bytes(selado)  # os bytes selados em outra pasta: o selado do nome não é o próprio, segue sucessor
        _, saida = self.rodar(lambda: None, fora)
        self.assertIn("já tem volta", saida)


if __name__ == "__main__":
    unittest.main()
