"""v051 E2.2: `forge-check arquivar-historico <pedido> --ate 'AAAA-MM-DD HH:MM'` move as linhas fechadas do `## Histórico` para
docs/pedidos/arquivo/<id>-historico-<n>.md (o nome que o `forge_erros` lê com a chave do pedido de origem, E2.1, PR 1404), inteiras e
na ordem, sem perder nem mudar linha; as protegidas pelo hook (`LINHA_PROTEGIDA`) ficam no pedido, que ganha a referência. Sem rede.
v052 E900.1417: `--provas` leva também as provas antigas, e `--voltar` as traz de volta (`ArquivarProvas`)."""
import collections
import datetime
import fcntl
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_manutencao  # noqa: E402
from apoio_carregar import carregar  # noqa: E402

COBRE = ("bin/forge-check", "bin/forge_check_provas.py", "bin/forge_erros.py")
RAIZ = Path(__file__).resolve().parent.parent
fc = carregar("forge_check_arquivar_historico", RAIZ / "bin" / "forge-check")
fe = fc.modulo_do_bin("forge_erros")
provas = fc.modulo_do_bin("forge_check_provas")  # onde o comando mora (v052 E900.1473)

SELO = "- 2026-01-01 09:05: brief selado docs/briefs/exemplo-dev-1.md " + "a" * 64
ERRO_VELHO = "- 2026-01-01 09:10: ERRO-JARVIS: forma: brief sem a marca. Prevenção: conferir antes."
ENTREGA = "- 2026-01-01 09:20: entrega conferida " + "b" * 40
DECISAO = '- 2026-01-01 09:30: DECISÃO DO DONO: "A".'
FECHADAS = ["- 2026-01-01 09:00: pedido aberto.", ERRO_VELHO, "- 2026-01-02: E0.9 entregue."]  # a E0.9 já saiu do ## Etapas
ABERTA = "- 2026-01-03 10:00: ERRO-JARVIS: hora: hora inventada. Prevenção: date na mesma chamada."
# A2 do review: as linhas que dão estado a uma etapa ainda listada (`entregue`, `em curso`) ficam, que o `proximo` as lê no pedido.
DA_ETAPA = ["- 2026-01-01 09:50: E1.1 entregue (dev-exemplo): feito.", "- 2026-01-01 09:55: E1.2 iniciada (dev-exemplo)."]
# A1 da segurança: o `LINHA_PROTEGIDA` casa, desde a linha em branco, a data vazia junto com a `DECISÃO DO DONO` seguinte; ficam.
DATA_VAZIA = ["", "- 2026-01-01 09:40:", "DECISÃO DO DONO: sem marca própria."]
HISTORICO = [FECHADAS[0], SELO, FECHADAS[1], ENTREGA, DECISAO, "  continuação sem marca", *DATA_VAZIA, *DA_ETAPA, FECHADAS[2], ABERTA]
FICAM = [SELO, ENTREGA, DECISAO, "  continuação sem marca", *DATA_VAZIA, *DA_ETAPA, ABERTA]
PEDIDO = ("---\nid: exemplo\n---\n# Pedido EXEMPLO\n\n## Etapas\n- E1.1 (dev-exemplo): o recurso X.\n"
          "- E1.2 (dev-exemplo): o recurso Y.\n\n## Histórico\n"
          + "\n".join(HISTORICO) + "\n\n## Depois\n- 2026-01-01 08:00: fora do Histórico.\n")
ATE = "2026-01-02 23:59"


class ArquivarHistorico(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp(prefix="forge-arquivar-historico-")).resolve()
        self.addCleanup(shutil.rmtree, self.raiz, True)
        self.pedido = self.raiz / "docs" / "pedidos" / "exemplo.md"
        self.pedido.parent.mkdir(parents=True)
        self.pedido.write_text(PEDIDO, encoding="utf-8")
        self.pasta = self.pedido.parent / "arquivo"

    def arquivar(self, ate=ATE, pedido="exemplo"):
        return fc.cmd_arquivar_historico(self.raiz, pedido, ate)

    def arquivo(self, n=1):
        return (self.pasta / f"exemplo-historico-{n}.md").read_text(encoding="utf-8")

    def historico_do_arquivo(self, n=1):
        return self.arquivo(n).split("## Histórico\n", 1)[1].splitlines()

    def test_move_as_fechadas_e_deixa_protegidas_posteriores_e_referencia(self):
        linhas, rc = self.arquivar()
        self.assertEqual(rc, 0, linhas)
        self.assertEqual(self.historico_do_arquivo(), FECHADAS)
        texto = self.pedido.read_text(encoding="utf-8")
        referencia = "Arquivo: docs/pedidos/arquivo/exemplo-historico-1.md (3 linhas do Histórico até 2026-01-02 23:59)."
        self.assertIn("## Histórico\n" + referencia + "\n" + "\n".join(FICAM), texto)
        self.assertIn("- 2026-01-01 08:00: fora do Histórico.", texto)  # só a seção do Histórico muda
        self.assertIn("arquivo/exemplo-historico-1.md", linhas[0])

    def test_nenhuma_linha_some_nem_muda(self):
        self.arquivar()
        depois = self.pedido.read_text(encoding="utf-8").split("\n")
        depois.remove(next(l for l in depois if l.startswith("Arquivo: ")))
        self.assertEqual(collections.Counter(PEDIDO.split("\n")), collections.Counter(depois + self.historico_do_arquivo()))

    def test_protegidas_pelo_hook_seguem_no_pedido(self):
        self.arquivar("2026-12-31 23:59")
        self.assertEqual(provas.linha_protegida_do_hook().findall(PEDIDO), provas.linha_protegida_do_hook().findall(self.pedido.read_text("utf-8")))
        self.assertEqual(self.historico_do_arquivo(), [*FECHADAS, ABERTA])

    def test_estado_das_etapas_listadas_nao_muda(self):  # A2 do review (S1): `entregue` e `em curso` seguem lidos no pedido
        def estados():
            texto = self.pedido.read_text(encoding="utf-8")
            historico = fc.secoes_por(texto, fc.CABECALHO_PEDIDO).get("Histórico", [])
            return [(e, estado) for e, _, _, estado in fc.etapas_do_proximo(texto, historico)]
        antes = estados()
        self.assertEqual(antes, [("E1.1", "entregue"), ("E1.2", "em curso")])
        self.assertEqual(self.arquivar("2026-12-31 23:59")[1], 0)
        self.assertEqual(estados(), antes)
        self.assertNotIn("E1.1 entregue", self.arquivo())

    def test_falha_ao_gravar_o_arquivo_deixa_o_pedido_igual(self):  # A2 da segurança: o arquivo é gravado e sincronizado antes
        with mock.patch.object(fc.os, "fsync", side_effect=OSError("disco")) as fsync:
            linhas, rc = self.arquivar()
        fsync.assert_called()
        self.assertEqual(rc, 2, linhas)
        self.assertEqual(self.pedido.read_bytes(), PEDIDO.encode())

    def test_erros_lidos_sao_os_mesmos_com_a_chave_do_pedido(self):
        antes, _ = fe.erros_dos_pedidos(self.raiz)
        self.arquivar()
        depois = fe.erros_dos_pedidos(self.raiz)[0]  # o E2.1 já lê docs/pedidos/arquivo com a chave do pedido de origem
        self.assertEqual(len(antes), 2)
        self.assertEqual(sorted(e["chave"] for e in antes), sorted(e["chave"] for e in depois))

    def test_segunda_vez_abre_o_arquivo_seguinte(self):
        self.arquivar()
        primeiro = self.arquivo()
        linhas, rc = self.arquivar("2026-01-03 10:00")
        self.assertEqual(rc, 0, linhas)
        self.assertEqual(self.arquivo(), primeiro)
        self.assertEqual(self.historico_do_arquivo(2), [ABERTA])
        self.assertEqual(self.pedido.read_text(encoding="utf-8").count("Arquivo: docs/pedidos/arquivo/exemplo-historico-"), 2)

    def test_sem_linha_fechada_nada_muda(self):
        linhas, rc = self.arquivar("2025-12-31 23:59")
        self.assertEqual(rc, 1, linhas)
        self.assertEqual(self.pedido.read_text(encoding="utf-8"), PEDIDO)
        self.assertFalse(self.pasta.exists())

    def test_sem_historico_nada_muda(self):
        self.pedido.write_text(PEDIDO.replace("## Histórico", "## Outra"), encoding="utf-8")
        self.assertEqual(self.arquivar()[1], 1)
        self.assertFalse(self.pasta.exists())

    def test_arquivo_acima_do_teto_da_leitura_recusa_e_nada_muda(self):
        with mock.patch.object(fe, "TETO", 100):
            linhas, rc = self.arquivar()
        self.assertEqual(rc, 2, linhas)
        self.assertIn("teto", linhas[0])
        self.assertEqual(self.pedido.read_text(encoding="utf-8"), PEDIDO)
        self.assertFalse((self.pasta / "exemplo-historico-1.md").exists())

    def test_pasta_do_arquivo_que_e_link_recusa(self):
        fora = self.raiz / "fora"
        fora.mkdir()
        self.pasta.symlink_to(fora)
        self.assertEqual(self.arquivar()[1], 2)
        self.assertEqual(self.pedido.read_text(encoding="utf-8"), PEDIDO)
        self.assertEqual(list(fora.iterdir()), [])

    def test_ate_fora_da_forma_recusa(self):
        for ate in ("2026-01-02", "amanhã", "2026-01-02 23:59x", ""):
            with self.subTest(ate=ate):
                self.assertEqual(self.arquivar(ate)[1], 2)
        self.assertEqual(self.pedido.read_text(encoding="utf-8"), PEDIDO)

    def test_pedido_por_caminho_ou_ausente_recusa(self):
        for pedido in ("../exemplo", "docs/pedidos/exemplo.md", "outro"):
            with self.subTest(pedido=pedido):
                self.assertEqual(self.arquivar(pedido=pedido)[1], 2)

    def test_pedido_que_e_link_recusa(self):
        real = self.raiz / "docs" / "pedidos" / "real.md"
        real.write_text(PEDIDO, encoding="utf-8")
        self.pedido.unlink()
        self.pedido.symlink_to(real)
        self.assertEqual(self.arquivar()[1], 2)
        self.assertEqual(real.read_text(encoding="utf-8"), PEDIDO)

    def test_hook_ilegivel_recusa(self):
        with mock.patch.object(provas, "linha_protegida_do_hook", return_value=None):
            self.assertEqual(self.arquivar()[1], 2)
        self.assertEqual(self.pedido.read_text(encoding="utf-8"), PEDIDO)

    def test_hook_que_nao_carrega_da_none_e_nada_muda(self):
        caminhos = list(sys.path)
        with mock.patch.dict(sys.modules, {"conformidade": None}):  # o import do hook falha
            self.assertIsNone(provas.linha_protegida_do_hook())
            self.assertEqual(self.arquivar()[1], 2)
        self.assertEqual(sys.path, caminhos)
        self.assertEqual(self.pedido.read_text(encoding="utf-8"), PEDIDO)

    def test_pela_linha_de_comando(self):
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.raiz), "LANG": "C.UTF-8"}
        r = subprocess.run([sys.executable, "-I", str(RAIZ / "bin" / "forge-check"), "--raiz", str(self.raiz), "arquivar-historico",
                            "exemplo", "--ate", ATE], capture_output=True, text=True, env=env, cwd=self.raiz, timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.historico_do_arquivo(), FECHADAS)


SELO_2 = "- 2026-01-02 08:00: brief selado docs/briefs/exemplo-qa-1.md " + "c" * 64
PARECER = "- 2026-01-01 23:00: PR 7 parecer conferido " + "d" * 40 + " (review)"  # fora da ordem de data: vem depois do SELO_2
PARECER_NOVO = "- 2026-01-05 09:00: PR 8 parecer conferido " + "e" * 40
ENTREGA_VELHA = "- 2026-01-01 07:00: entrega conferida " + "f" * 40  # data antiga abaixo de uma prova posterior ao --ate: fica
NOTA = "- 2026-01-01 09:15: nota livre"
DAS_PROVAS = [FECHADAS[0], SELO, NOTA, ENTREGA, DECISAO, SELO_2, PARECER, ABERTA, PARECER_NOVO, ENTREGA_VELHA]
SAEM = [SELO, ENTREGA, SELO_2, PARECER]
CONTAGEM = ["brief selado: 2 antes, 2 depois", "entrega conferida: 2 antes, 2 depois", "parecer conferido: 2 antes, 2 depois"]


class ArquivarProvas(unittest.TestCase):
    """v052 E900.1417 (corte 3): `--provas` leva as provas antigas para a parte e `--voltar` as traz, sem perder nem mudar nenhuma."""

    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp(prefix="forge-arquivar-provas-")).resolve()
        self.addCleanup(shutil.rmtree, self.raiz, True)
        self.pedido = self.raiz / "docs" / "pedidos" / "exemplo.md"
        self.pedido.parent.mkdir(parents=True)
        self.pasta = self.pedido.parent / "arquivo"
        self.gravar(DAS_PROVAS)
        isola = mock.patch.object(fc, "RAIZES_DE_BRIEF", ())  # nenhum pedido de verdade ao alcance
        isola.start()
        self.addCleanup(isola.stop)

    def gravar(self, historico, depois="\n## Depois\n" + SELO.replace("dev-1", "dev-9") + "\n"):
        self.original = "# Pedido\n\n## Histórico\n" + "".join(linha + "\n" for linha in historico) + depois
        self.pedido.write_text(self.original, encoding="utf-8")

    def mover(self, ate=ATE, **opcoes):
        return fc.cmd_arquivar_historico(self.raiz, "exemplo", ate, **(opcoes or {"provas": True}))

    def voltar(self):
        return self.mover("", voltar=True)

    def texto(self):
        return self.pedido.read_text(encoding="utf-8")

    def parte(self, n=1):
        return self.pasta / f"exemplo-historico-{n}.md"

    def linhas_da_parte(self, n=1):
        return self.parte(n).read_text(encoding="utf-8").split("\n## Histórico\n", 1)[1].splitlines()

    def provas_lidas(self, texto=None):
        """As provas do `## Histórico` na ordem em que o leitor as dá, pelas formas do próprio forge-check."""
        historico = fc.secoes_por(texto or fc.ler_pedido_inteiro(self.pedido), fc.CABECALHO_PEDIDO)["Histórico"]
        return [linha for linha in historico if any(f.match(linha) for f in (fc.BRIEF_SELADO, fc.ENTREGA_CONFERIDA, fc.PARECER_CONFERIDO))]

    def assert_recusa(self, resposta, motivo):
        linhas, rc = resposta
        self.assertEqual(rc, 2, linhas)
        self.assertIn(motivo, linhas[0])
        self.assertIn("nada movido", linhas[0])
        self.assertEqual(self.texto(), self.original)

    def test_provas_mantem_sequencia_e_conjunto(self):
        linhas, rc = self.mover()
        self.assertEqual(rc, 0, linhas)
        self.assertEqual(linhas[1:], CONTAGEM)
        self.assertEqual(self.linhas_da_parte(), SAEM)  # por posição: o PARECER vai junto e a ENTREGA_VELHA, abaixo do corte, fica
        self.assertNotIn(SELO, self.texto())
        self.assertIn(f"{FECHADAS[0]}\nProvas arquivadas: docs/pedidos/arquivo/exemplo-historico-1.md ", self.texto())
        self.assertIn(f"\n{ABERTA}\n{PARECER_NOVO}\n{ENTREGA_VELHA}\n\n## Depois\n", self.texto())
        self.assertEqual(self.provas_lidas(), self.provas_lidas(self.original))
        self.assertEqual(collections.Counter(fc.ler_pedido_inteiro(self.pedido).split("\n")), collections.Counter(self.original.split("\n")))

    def test_segunda_vez_abre_a_parte_seguinte_e_mantem_a_sequencia(self):
        self.assertEqual(self.mover("2026-01-01 09:30")[1], 0)
        self.assertEqual(self.linhas_da_parte(), [SELO, ENTREGA])
        self.assertEqual(self.mover()[1], 0)
        self.assertEqual(self.linhas_da_parte(2), [SELO_2, PARECER])
        self.assertEqual(self.provas_lidas(), self.provas_lidas(self.original))

    def test_numero_ja_usado_pelo_arquivar_comum_nao_se_reusa(self):
        self.assertEqual(self.mover(provas=False)[1], 0)
        comum = self.parte().read_bytes()
        self.assertEqual(self.mover()[1], 0)
        self.assertEqual(self.parte().read_bytes(), comum)
        self.assertEqual(self.linhas_da_parte(2), SAEM)

    def test_falha_em_cada_passo_deixa_o_pedido_igual(self):
        passos, real = [], {nome: getattr(os, nome) for nome in ("fsync", "replace")}

        def ate_o_passo(limite):
            def falso(nome):
                def chamar(*args):
                    passos.append(nome)
                    if len(passos) == limite:
                        raise OSError(5, "disco")
                    return real[nome](*args)
                return chamar
            return mock.patch.multiple(os, fsync=falso("fsync"), replace=falso("replace"))
        with ate_o_passo(0):
            self.assertEqual(self.mover()[1], 0)
        # a parte (arquivo, nome, as duas pastas) chega ao disco antes de o pedido (arquivo, nome) mudar
        self.assertEqual(passos, ["fsync", "replace", "fsync", "fsync", "fsync", "replace"])
        for passo in range(1, 7):
            with self.subTest(passo=passo):
                shutil.rmtree(self.pasta)
                self.gravar(DAS_PROVAS)
                passos.clear()
                with ate_o_passo(passo):
                    self.assert_recusa(self.mover(), "disco")
                self.assertEqual([a.name for a in self.pedido.parent.glob(".regravar-*")], [])
                self.assertEqual(self.mover()[1], 0)  # repetir termina o que parou
                self.assertEqual(self.linhas_da_parte(), SAEM)
                self.assertFalse(self.parte(2).exists())

    def test_parte_relida_diferente_deixa_o_pedido_igual(self):
        real = os.replace

        def troca_e_estraga(de, para):
            real(de, para)
            if Path(para) == self.parte():
                self.parte().write_bytes(self.parte().read_bytes().replace(b"brief selado", b"brief Selado"))
        with mock.patch.object(os, "replace", troca_e_estraga):
            self.assert_recusa(self.mover(), "o sha256 não confere")

    def test_sequencia_ou_conjunto_diferente_nada_muda(self):
        """A conferência não confia em quem montou o pedido novo: prova fora de ordem ou linha a menos recusa."""
        real = provas.tirar_provas
        for nome, estraga in (("sequência", lambda t: t.replace(f"{PARECER_NOVO}\n{ENTREGA_VELHA}", f"{ENTREGA_VELHA}\n{PARECER_NOVO}")),
                              ("conjunto", lambda t: t.replace(NOTA + "\n", ""))):
            with self.subTest(nome=nome), mock.patch.object(provas, "tirar_provas", lambda *a, estraga=estraga: estraga(real(*a))):
                self.assert_recusa(self.mover(), "mudaria")

    def test_bases_da_conferencia_mudariam_recusa(self):
        """E900.1653 (A1 das três revisões): a entrega movida não passa para antes da `conferida` solta nem da base do dono."""
        entrega = "- 2026-01-02 08:00: entrega conferida " + "a" * 40
        for nome, entre in (("solta", "- 2026-01-02 07:00: E1 conferida " + "b" * 40),
                            ("dono", "- 2026-01-02 07:00: base do delta fixada pelo dono " + "b" * 40)):
            with self.subTest(nome=nome):
                self.gravar([DECISAO, SELO, entre, entrega])
                bases = fc.bases_do_pedido(self.original)
                self.assertEqual([sha[0] for sha, _ in bases], ["b", "a"])
                self.assert_recusa(self.mover(), "o ponto de partida da próxima conferência mudaria")
                self.assertFalse(self.pasta.exists())  # nem parte solta, que travaria o --ate seguinte
                # o caminho que a mensagem dá: antes dela, e depois o resto
                self.assertEqual([self.mover(ate)[1] for ate in ("2026-01-02 06:59", ATE)], [0, 0])
                self.assertEqual(self.linhas_da_parte(2), [entrega])
                self.assertEqual(fc.bases_do_pedido(fc.ler_pedido_inteiro(self.pedido)), bases)
                self.assertEqual(self.voltar()[1], 0)
                self.assertEqual(fc.bases_do_pedido(self.texto()), bases)
                shutil.rmtree(self.pasta)

    def test_bases_trocadas_por_quem_montou_o_texto_recusa_nos_dois_sentidos(self):
        """A conferência final não confia no texto montado: com as bases noutra ordem, nem mover nem voltar grava."""
        solta = "- 2026-01-05 10:00: E1 conferida " + "b" * 40
        self.gravar([SELO, ENTREGA, PARECER_NOVO, solta, ENTREGA_VELHA])

        def estraga(texto):
            return texto.replace(f"{solta}\n{ENTREGA_VELHA}", f"{ENTREGA_VELHA}\n{solta}")
        tirar, expandir, vezes = provas.tirar_provas, provas.expandir, []

        def expandir_uma_vez_errado(*args):
            vezes.append(1)
            return estraga(expandir(*args)) if len(vezes) == 1 else expandir(*args)
        with mock.patch.object(provas, "tirar_provas", lambda *a: estraga(tirar(*a))):
            self.assert_recusa(self.mover(), "o ponto de partida da próxima conferência mudaria")
        self.assertEqual(self.mover()[1], 0)
        self.original = self.texto()
        with mock.patch.object(provas, "expandir", expandir_uma_vez_errado):
            self.assert_recusa(self.voltar(), "o ponto de partida da próxima conferência mudaria")

    def test_repetir_depois_da_queda_reusa_a_parte(self):
        self.assertEqual(self.mover()[1], 0)
        movido, parte = self.texto(), self.parte().stat()
        self.pedido.write_text(self.original, encoding="utf-8")  # a queda: a parte no disco e o pedido de antes
        self.assertEqual(self.mover()[1], 0)
        self.assertEqual((self.texto(), self.parte().stat().st_ino, self.parte().stat().st_mtime_ns), (movido, parte.st_ino, parte.st_mtime_ns))
        self.assertFalse(self.parte(2).exists())

    def test_parte_solta_e_diferente_recusa_e_nao_muda(self):
        self.pasta.mkdir()
        self.parte().write_text("outra\n", encoding="utf-8")
        self.assert_recusa(self.mover(), "exemplo-historico-1.md já existe sem referência e com outro conteúdo")
        self.assertEqual(self.parte().read_text(encoding="utf-8"), "outra\n")

    def test_outro_ate_depois_do_voltar_diz_a_sequencia_a_repetir(self):
        """E900.1653 (A2 do QA): com mais de uma parte solta, a recusa diz que os --ate se repetem na ordem, e isso funciona."""
        ates = ("2026-01-01 09:10", "2026-01-01 09:30")
        self.assertEqual([self.mover(ate)[1] for ate in ates], [0, 0])
        self.assertEqual(self.voltar()[1], 0)
        self.original = self.texto()
        self.assert_recusa(self.mover(), "repita, na ordem, o --ate de cada parte solta")
        self.assertEqual([self.mover(ate)[1] for ate in (*ates, ATE)], [0, 0, 0])
        self.assertEqual(self.linhas_da_parte(3), [SELO_2, PARECER])

    def test_temporario_com_outro_nome_recusa(self):
        """E900.1653 (A3 da segurança): o temporário que é link físico não é truncado, e o outro arquivo fica como estava."""
        fora = self.raiz / "fora.txt"
        fora.write_text("de outro dono\n", encoding="utf-8")
        self.pasta.mkdir()
        os.link(fora, self.pasta / ".parte.tmp")
        self.assert_recusa(self.mover(), "o temporário da parte é link")
        self.assertEqual(fora.read_text(encoding="utf-8"), "de outro dono\n")
        self.assertFalse(self.parte().exists())

    def test_sobra_do_temporario_nao_entra_na_parte(self):
        self.pasta.mkdir()
        (self.pasta / ".parte.tmp").write_text("sobra de uma queda\n" * 100, encoding="utf-8")
        self.assertEqual(self.mover()[1], 0)
        self.assertEqual(self.linhas_da_parte(), SAEM)
        self.assertEqual([a.name for a in self.pasta.iterdir()], ["exemplo-historico-1.md"])

    def test_pasta_ou_parte_por_link_recusa(self):
        fora = self.raiz / "fora"
        fora.mkdir()
        self.pasta.symlink_to(fora)
        self.assert_recusa(self.mover(), "não é pasta real")
        self.assertEqual(list(fora.iterdir()), [])
        self.pasta.unlink()
        self.pasta.mkdir()
        self.parte().symlink_to(fora / "x.md")
        self.assert_recusa(self.mover(), "nada movido")
        self.assertEqual(list(fora.iterdir()), [])

    def test_voltar_devolve_as_mesmas_provas(self):
        self.mover("2026-01-01 09:30")
        self.mover()
        partes = [self.parte(n).read_bytes() for n in (1, 2)]
        linhas, rc = self.voltar()
        self.assertEqual(rc, 0, linhas)
        self.assertEqual(linhas[1:], CONTAGEM)
        self.assertNotIn(provas.MARCA, self.texto())
        self.assertEqual(self.provas_lidas(self.texto()), self.provas_lidas(self.original))
        self.assertEqual(collections.Counter(self.texto().split("\n")), collections.Counter(self.original.split("\n")))
        self.assertEqual([self.parte(n).read_bytes() for n in (1, 2)], partes)  # as partes ficam no lugar
        self.assertEqual(self.mover("2026-01-01 09:30")[1], 0)  # e o mesmo --ate as reusa
        self.assertFalse(self.parte(3).exists())

    def test_voltar_sem_parte_ou_com_parte_trocada_recusa(self):
        self.assert_recusa(self.voltar(), "nenhuma prova arquivada")
        self.mover()
        self.original = self.texto()
        self.parte().write_bytes(self.parte().read_bytes() + b"\n")
        self.assert_recusa(self.voltar(), "o sha256 não confere")

    def test_decisao_do_dono_nao_sai(self):
        com_parecer = "- 2026-01-01 10:00: DECISÃO DO DONO: vale o parecer conferido " + "9" * 40
        self.gravar([SELO, DECISAO, ENTREGA, com_parecer, SELO_2])
        self.assertEqual(self.mover()[1], 0)
        self.assertEqual(self.linhas_da_parte(), [SELO, ENTREGA])  # o corte para na decisão que também é lida como parecer
        self.assertIn(f"\n{DECISAO}\n{com_parecer}\n{SELO_2}\n", self.texto())

    def test_decisao_em_forma_que_so_um_leitor_aceita_nao_sai(self):
        """E900.1653 (A2 do review e da segurança): o corte para em toda linha que algum leitor conta como decisão do dono."""
        decisao = "DECISÃO DO DONO: vale o parecer conferido " + "9" * 40
        for nome, linha in (("quebra Unicode", f"{ENTREGA}\u2028- 2026-01-01 10:00: DECISÃO DO DONO: fica"),
                            ("segundos", f"- 2026-01-01 10:00:30: {decisao}"),
                            ("fuso", f"- 2026-01-01 10:00-03:00: {decisao}"),
                            ("til", f"- 2026-01-01 ~10:00: {decisao}"),
                            ("hora com h", f"- 2026-01-01 10h00: {decisao}"),
                            ("sem dois-pontos", f"- 2026-01-01 10:00: {decisao.replace('DONO:', 'DONO')}")):
            with self.subTest(nome=nome):
                shutil.rmtree(self.pasta, True)
                self.gravar([SELO, linha, SELO_2])
                self.assertEqual(self.mover()[1], 0)
                self.assertEqual(self.linhas_da_parte(), [SELO])
                self.assertIn(f"\n{linha}\n{SELO_2}\n", self.texto())

    def test_prova_que_so_cita_a_frase_ou_abre_pergunta_sai(self):
        cita = f"{PARECER}, conforme a DECISÃO DO DONO de 01/01"
        pergunta = "- 2026-01-01 10:00: PERGUNTA AO DONO: vale o parecer conferido " + "9" * 40 + "?"
        self.gravar([SELO, cita, pergunta, SELO_2])
        self.assertEqual(self.mover()[1], 0)
        self.assertEqual(self.linhas_da_parte(), [SELO, cita, pergunta, SELO_2])

    def test_prova_sem_data_conta_como_posterior(self):
        sem_hora, sem_data = (f"- {data}PR 9 parecer conferido {'9' * 40}" for data in ("2026-01-02: ", ""))
        self.gravar([SELO, sem_hora, sem_data, SELO_2])
        self.assertEqual(self.mover()[1], 0)
        self.assertEqual(self.linhas_da_parte(), [SELO, sem_hora])  # a data sem hora vale 00:00, como no arquivar comum

    def test_so_as_provas_do_historico(self):
        # para os leitores, o `###` fecha a seção e o título repetido não a reabre
        self.gravar([SELO], f"\n### Notas\n{SELO_2}\n\n## Histórico\n{PARECER}\n")
        linhas, rc = self.mover()
        self.assertEqual(rc, 0, linhas)
        self.assertEqual(self.linhas_da_parte(), [SELO])
        self.pedido.write_text("# Pedido\n\n## Notas\n" + SELO + "\n", encoding="utf-8")
        self.original = self.texto()
        self.assert_recusa(self.mover(), "nenhuma prova")

    def test_parte_no_limite(self):
        self.mover()
        tamanho = self.parte().stat().st_size
        shutil.rmtree(self.pasta)
        self.gravar(DAS_PROVAS)
        with mock.patch.object(provas, "TETO_DA_PARTE", tamanho - 1):
            self.assert_recusa(self.mover(), "o --ate que cabe é '2026-01-01 09:20'")  # o SELO_2 e o PARECER saem juntos ou não saem
            self.assertFalse(self.pasta.exists())
            self.assertEqual(self.mover("2026-01-01 09:20")[1], 0)  # o sugerido cabe mesmo
        self.assertEqual(self.linhas_da_parte(), [SELO, ENTREGA])  # a marca igual ao --ate sai
        exato = self.parte().stat().st_size
        shutil.rmtree(self.pasta)
        self.gravar(DAS_PROVAS)
        with mock.patch.object(provas, "TETO_DA_PARTE", exato):
            self.assert_recusa(self.mover(), "o --ate que cabe é '2026-01-01 09:20'")
        self.gravar([SELO, ENTREGA, ENTREGA_VELHA.replace("07:00", "09:20")])  # no mesmo minuto, a terceira não se separa da segunda
        with mock.patch.object(provas, "TETO_DA_PARTE", exato):
            self.assert_recusa(self.mover(), "o --ate que cabe é '2026-01-01 09:05'")
        self.gravar(DAS_PROVAS)
        with mock.patch.object(provas, "TETO_DA_PARTE", tamanho):
            self.assertEqual(self.mover()[1], 0)
        self.assertEqual(self.linhas_da_parte(), SAEM)

    def test_ate_a_menos_de_tres_dias_recusa(self):
        def ha(**tempo):
            return (datetime.datetime.now() - datetime.timedelta(**tempo)).strftime("%Y-%m-%d %H:%M")
        self.assert_recusa(self.mover(ha(days=3, minutes=-5)), "a menos de 3 dias")
        self.assert_recusa(self.mover("2999-01-01 00:00"), "a menos de 3 dias")
        self.assertEqual(self.mover(ha(days=3, minutes=5))[1], 0)

    def test_ate_e_voltar_fora_da_forma_recusam(self):
        for ate in ("", "2026-01-02", "2026-01-02 23:59x"):
            with self.subTest(ate=ate):
                self.assert_recusa(self.mover(ate), "--provas pede --ate")
        self.assert_recusa(self.mover(ATE, voltar=True), "--voltar não aceita --ate")
        self.assert_recusa(self.mover("", provas=False), "--ate na forma")

    def test_pedido_ausente_ou_por_link_recusa(self):
        real = self.pedido.with_name("real.md")
        self.pedido.rename(real)
        self.assertEqual(self.mover()[1], 2)
        self.pedido.symlink_to(real)
        self.assert_recusa(self.mover(), "ou link")

    def test_mesma_trava_do_selo(self):
        """Com a trava da pasta do pedido na mão de outro escritor, o comando espera; solta, move sem perder a linha que entrou."""
        fd, nova = os.open(self.pedido.parent, os.O_RDONLY), "- 2026-01-06 09:00: linha de outro escritor"
        self.addCleanup(os.close, fd)
        fcntl.flock(fd, fcntl.LOCK_EX)
        respostas = []
        outro = threading.Thread(target=lambda: respostas.append(self.mover()))
        outro.start()
        outro.join(0.3)
        self.assertEqual((respostas, self.texto()), ([], self.original))
        self.pedido.write_text(self.original.replace("\n\n## Depois", f"\n{nova}\n\n## Depois"), encoding="utf-8")
        fcntl.flock(fd, fcntl.LOCK_UN)
        outro.join(60)
        self.assertEqual(respostas[0][1], 0, respostas)
        self.assertIn(f"\n{nova}\n", self.texto())
        self.assertNotIn(SELO + "\n", self.texto())

    def test_pela_linha_de_comando(self):
        env = sem_manutencao({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.raiz), "LANG": "C.UTF-8"})

        def rodar(*opcoes):
            return subprocess.run([sys.executable, "-I", str(RAIZ / "bin" / "forge-check"), "--raiz", str(self.raiz), "arquivar-historico",
                                   "exemplo", *opcoes], capture_output=True, text=True, env=env, cwd=self.raiz, timeout=120)
        r = rodar("--provas", "--ate", ATE)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.linhas_da_parte(), SAEM)
        self.assertEqual(rodar("--provas", "--voltar").returncode, 2)
        r = rodar("--voltar")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.provas_lidas(self.texto()), self.provas_lidas(self.original))
        self.assertEqual(rodar().returncode, 2)  # sem opção nenhuma, o --ate segue obrigatório


if __name__ == "__main__":
    unittest.main()
