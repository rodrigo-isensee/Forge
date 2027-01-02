"""E14.856 e E14.1057, P1 e P2 do desenho docs/arquitetura/erros-pela-ferramenta.md: bin/forge_erros.py (regras 1 a 4). Cada teste
monta a pasta de controle num diretório temporário (pedidos, retros, KANBAN.md e o historico.md do quadro) e, quando precisa de git,
um repositório temporário; chama as funções do módulo e nada lê a pasta real."""
import contextlib
import datetime
import fcntl
import hashlib
import importlib.util
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_manutencao  # noqa: E402

COBRE = ("bin/forge_check_quadro.py",)
RAIZ = Path(__file__).resolve().parent.parent
MARCA = "conserta" + ": "  # partida: a marca inteira neste arquivo contaria como conserto real na origin/develop do Forge
_SPEC = importlib.util.spec_from_file_location("forge_erros", RAIZ / "bin" / "forge_erros.py")
fe = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(fe)


def linha_de_erro(quando, classe="estado", autor="JARVIS", texto="afirmei sem conferir"):
    return f"- {quando}: ERRO-{autor}: {classe}: {texto}. Prevenção: conferir antes"


def chave(pedido, linha):
    return f"{pedido}@{linha[2:18]}#{hashlib.sha256(linha.encode()).hexdigest()[:8]}"


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self._tmp.name)
        for pasta in ("docs/pedidos", "docs/retrospectivas", "docs/kanban"):
            (self.raiz / pasta).mkdir(parents=True)
        self._agora, fe.agora = fe.agora, lambda: datetime.datetime(2027, 1, 1, 0, 0)  # relógio fixo: o teste não depende da hora
        self._hoje, fe.hoje = fe.hoje, lambda: datetime.date(2027, 1, 1)  # o relógio UTC do teto do pedido, fixo também

    def tearDown(self):
        fe.agora, fe.hoje = self._agora, self._hoje
        self._tmp.cleanup()

    def pedido(self, nome, *historico, antes=()):
        texto = "# Pedido\n\n## Escopo\n" + "".join(f"{l}\n" for l in antes) + "\n## Histórico\n" + "".join(f"{l}\n" for l in historico)
        (self.raiz / "docs" / "pedidos" / f"{nome}.md").write_text(texto + "\n## Outra\n", encoding="utf-8")

    def retro(self, versao, janela, linhas=(), autor="Autor: forge:agile-coach"):
        corpo = [autor, f"Janela: {janela}", "", "| chave | classe | autor | repetido | cartão |", "|---|---|---|---|---|"]
        corpo += [f"| {c} | {classe} | jarvis | — | — |" for c, classe in linhas]
        (self.raiz / "docs" / "retrospectivas" / f"erros-{versao}.md").write_text("\n".join(corpo) + "\n", encoding="utf-8")


class LeituraDosErros(Base):
    def test_linha_no_formato_tem_classe_e_a_antiga_fica_sem(self):
        nova, antiga = linha_de_erro("2026-11-01 10:00"), "- 2026-11-01 11:00: ESCAPE: prova de outro pedido"
        self.pedido("p1", nova, antiga)
        erros, motivos = fe.erros_dos_pedidos(self.raiz)
        self.assertEqual(motivos, [])
        self.assertEqual([(e["chave"], e["classe"]) for e in erros], [(chave("p1", nova), "estado"), (chave("p1", antiga), None)])
        self.assertEqual(erros[0]["quando"], datetime.datetime(2026, 11, 1, 10, 0))

    def test_fora_do_historico_sem_marca_sem_data_ou_modelo_nao_contam(self):
        self.pedido("p1", "- 2026-11-01 10:00: entregue sem erro", "- ERRO-JARVIS: estado: sem data. Prevenção: x",
                    "- 2026-13-01 10:00: ERRO-JARVIS: estado: mês 13. Prevenção: x", antes=(linha_de_erro("2026-11-01 09:00"),))
        self.pedido("_modelo", linha_de_erro("2026-11-01 10:00"))
        self.assertEqual(fe.erros_dos_pedidos(self.raiz), ([], []))

    def test_autor_ou_classe_fora_do_catalogo_e_outra_ficam_sem_classe(self):
        self.pedido("p1", linha_de_erro("2026-11-01 10:00", autor="DONO"), linha_de_erro("2026-11-01 10:01", classe="inventada"),
                    linha_de_erro("2026-11-01 10:02", classe="outra"))
        self.assertEqual([e["classe"] for e in fe.erros_dos_pedidos(self.raiz)[0]], [None, None, None])

    def test_marca_no_meio_da_frase_nao_conta(self):
        """v049 E1.845, ataques 1 e 4: a narração que cita a marca no meio da frase (ou entre crases) não é erro."""
        self.pedido("p1", "- 2026-12-05 11:26: E1.502 entregue (agile-coach): retro com 5 chaves, 1 ESCAPE e 2 menções",
                    "- 2026-12-05 11:27: E1.626 revalidado; o `ERRO-JARVIS: estado: x. Prevenção: y` citado não conta",
                    "- 2026-12-05 11:28: Jarvis: anotei o ERRO DE base e o CONGELAMENTO da véspera")
        self.assertEqual(fe.erros_dos_pedidos(self.raiz), ([], []))

    def test_erro_jarvis_em_texto_livre_conta_sem_classe_e_o_completo_mantem_a_classe(self):
        """v049 E1.845, ataques 2 e 3: a marca que abre o texto conta, com ou sem a forma completa."""
        livre, completo = "- 2026-12-05 11:20: ERRO-JARVIS: o brief copiou a mutação grande", linha_de_erro("2026-12-05 11:21")
        self.pedido("p1", livre, completo)
        self.assertEqual([(e["chave"], e["classe"]) for e in fe.erros_dos_pedidos(self.raiz)[0]],
                         [(chave("p1", livre), None), (chave("p1", completo), "estado")])

    def test_marca_que_abre_frase_depois_da_narracao_conta(self):
        """v049 E1.845, volta 1 (segurança A1): o erro anotado depois de uma frase (`. `, `; `, `(`) conta, como v049.md:2042."""
        linhas = ("- 2026-12-05 19:50: E1.626 (tech-lead-346): review APROVADO, não R-TETO. ERRO-JARVIS: os briefs disseram x",
                  "- 2026-12-05 19:51: E1.627 revalidado; ESCAPE: o QA não viu o vermelho",
                  "- 2026-12-05 19:52: E1.628 entregue (ERRO DE base: o brief citou a branch errada)")
        self.pedido("p1", *linhas)
        self.assertEqual([e["chave"] for e in fe.erros_dos_pedidos(self.raiz)[0]], [chave("p1", l) for l in linhas])

    def test_hora_repetida_antes_da_marca_conta(self):
        """v049 E1.845, volta 1 (review A1): `- <data hora>: 11:0x: ERRO-JARVIS: ...`, como v0474.md:613, conta."""
        linhas = ("- 2026-11-17 10:57: 11:0x: ERRO-JARVIS: o autor relatou o teste vermelho",
                  "- 2026-11-17 12:08: 15:40: CONGELAMENTO do time sem recibo")
        self.pedido("p1", *linhas)
        self.assertEqual([e["chave"] for e in fe.erros_dos_pedidos(self.raiz)[0]], [chave("p1", l) for l in linhas])

    def test_marca_entre_crases_ou_colada_em_hifen_ou_letra_nao_conta(self):
        """v049 E1.845, volta 1: a abertura de frase citada entre crases, o cartão `ERRO-JARVIS-3` e `ESCAPES` não são erro."""
        self.pedido("p1", "- 2026-12-05 20:00: E1.630 revalidado; `x. ERRO-JARVIS: estado: y. Prevenção: z` citado",
                    "- 2026-12-05 20:01: E1.631 entregue. ERRO-JARVIS-3 fechado pelo teste",
                    "- 2026-12-05 20:02: E1.632 entregue; ESCAPES da janela somados")
        self.assertEqual(fe.erros_dos_pedidos(self.raiz), ([], []))

    def test_erro_jarvis_com_dois_pontos_no_meio_do_texto_livre_conta(self):
        """v049 E1.1096, ataques 1 e 2: `ERRO-JARVIS: <texto>` depois de vírgula, de hora sem `:` ou de data conta, como v046.md:649."""
        linhas = ("- 2026-11-12 14:44: E7.13 entregue (vaga ociosa às 14:42, ERRO-JARVIS: fiquei esperando a trava",
                  "- 2026-11-13 13:08: 13:08 ERRO-JARVIS: só 3 agentes ativos com a fila livre",
                  "- 2026-11-12 08:44: 2026-11-12 ERRO-JARVIS: o brief dispensou a revalidação")
        self.pedido("p1", *linhas)
        self.assertEqual([e["chave"] for e in fe.erros_dos_pedidos(self.raiz)[0]], [chave("p1", l) for l in linhas])

    def test_narracao_que_cita_erro_jarvis_sem_texto_depois_dos_dois_pontos_nao_conta(self):
        """v049 E1.1096, ataques 3 e 4: `0 ERRO-JARVIS)` (retro 0.49.4), `a marca ERRO-JARVIS:,`, entre aspas ou colada não contam."""
        self.pedido("p1", "- 2026-12-08 09:26: E2.5 entregue: retro gravada (3 erros por leitura; 0 ERRO-JARVIS); 1 ideia",
                    "- 2026-12-05 10:57: E1.486 entregue: só uma linha usa a marca ERRO-JARVIS:, as outras não",
                    "- 2026-12-05 10:58: o dono citou 'ERRO-JARVIS: x' e \"ERRO-JARVIS: y\" na pergunta",
                    "- 2026-12-05 10:59: E1.487 entregue, PRE-ERRO-JARVIS: e XERRO-JARVIS: sem efeito")
        self.assertEqual(fe.erros_dos_pedidos(self.raiz), ([], []))

    def test_anotacao_dupla_conta_uma_vez(self):
        """Review ae127a8, A2: a mesma linha duas vezes no mesmo minuto dá a mesma chave e conta um erro só."""
        linha = linha_de_erro("2026-11-01 10:00")
        self.pedido("p1", linha, linha)
        self.assertEqual([e["chave"] for e in fe.erros_dos_pedidos(self.raiz)[0]], [chave("p1", linha)])

    def test_nome_do_pedido_com_controle_sai_saneado_na_chave(self):
        """Segurança ae127a8, A2: o caractere de controle do nome vira `?` na chave, que então não casa com a retro e falha fechado."""
        self.pedido("a\x1b[2Jb", linha_de_erro("2026-11-01 10:00"))
        self.assertEqual([e["chave"][:7] for e in fe.erros_dos_pedidos(self.raiz)[0]], ["a??2Jb@"])

    def test_pedido_de_nome_acentuado_casa_com_a_retro(self):
        """Sonda S1 do review (ae127a8, A1): a chave do pedido `revisão` volta a ser lida da retro."""
        linha = "- 2026-11-10 10:00: ERRO-JARVIS: estado: x. Prevenção: y"
        self.pedido("revisão", linha)
        self.assertEqual(chave("revisão", linha), "revisão@2026-11-10 10:00#e8863711")
        self.retro("1.0.0", "2026-11-10 00:00 a 2026-11-10 23:59", [("revisão@2026-11-10 10:00#e8863711", "estado")])
        self.assertEqual(fe.falta_na_retro(self.raiz, "1.0.0"), [])

    def test_pedido_como_link_vira_motivo(self):
        alvo = self.raiz / "fora.md"
        alvo.write_text("## Histórico\n" + linha_de_erro("2026-11-01 10:00") + "\n", encoding="utf-8")
        os.symlink(alvo, self.raiz / "docs" / "pedidos" / "p1.md")
        erros, motivos = fe.erros_dos_pedidos(self.raiz)
        self.assertEqual(erros, [])
        self.assertEqual(len(motivos), 1)
        self.assertIn("pedido p1.md: ilegível", motivos[0])

    def test_ler_recusa_pasta_e_arquivo_acima_do_teto(self):
        grande = self.raiz / "grande.md"
        grande.write_text("x" * 11, encoding="utf-8")
        self.assertIsNone(fe.ler(self.raiz / "docs"))
        self.assertIsNone(fe.ler(grande, teto=10))
        self.assertEqual(fe.ler(grande, teto=11), "x" * 11)


class PedidosArquivados(Base):
    """v051 E2.1: o `## Histórico` arquivado em docs/pedidos/arquivo/<id>-historico-<n>.md (E2.2) segue na conferência da retro,
    com a chave do pedido de origem e o mesmo teto por arquivo."""

    def arquivado(self, nome, texto):
        pasta = self.raiz / "docs" / "pedidos" / "arquivo"
        pasta.mkdir(exist_ok=True)
        (pasta / f"{nome}.md").write_text(texto, encoding="utf-8")

    def test_erro_do_historico_arquivado_conta_com_a_chave_do_pedido(self):
        linha, ativa = linha_de_erro("2026-11-10 10:00"), linha_de_erro("2026-11-11 10:00", classe="ambiente")
        self.arquivado("v049-historico-1", f"# v049: histórico arquivado\n\n## Histórico\n{linha}\n")
        self.pedido("v049", ativa)
        erros, motivos = fe.erros_dos_pedidos(self.raiz)
        self.assertEqual(motivos, [])
        self.assertEqual(sorted(e["chave"] for e in erros), sorted([chave("v049", linha), chave("v049", ativa)]))
        self.retro("1.0.0", "2026-11-01 00:00 a 2026-11-30 23:59", [(chave("v049", ativa), "ambiente")])
        self.assertEqual(fe.falta_na_retro(self.raiz, "1.0.0"), [f"erro {chave('v049', linha)}: fora da retro (1.0.0)"])

    def test_arquivado_acima_do_teto_vira_motivo(self):
        self.arquivado("v049-historico-1", "## Histórico\n" + linha_de_erro("2026-11-10 10:00") + "\n" + "x" * fe.teto_do_pedido())
        erros, motivos = fe.erros_dos_pedidos(self.raiz)
        self.assertEqual(erros, [])
        self.assertEqual(len(motivos), 1)
        self.assertIn("pedido arquivo/v049-historico-1.md: ilegível", motivos[0])

    def test_arquivado_no_teto_ainda_e_lido(self):
        corpo = "## Histórico\n" + (linha := linha_de_erro("2026-11-10 10:00")) + "\n"
        self.arquivado("v049-historico-2", corpo + "x" * (fe.teto_do_pedido() - len(corpo.encode())))
        self.assertEqual([e["chave"] for e in fe.erros_dos_pedidos(self.raiz)[0]], [chave("v049", linha)])


class AvisoDeTamanho(Base):
    """v049 E1.1975 (C2): o pedido entre 90% e 100% do teto avisa em stderr (sem mudar o retorno); acima do teto recusa e manda arquivar."""

    def setUp(self):
        super().setUp()
        fe.hoje = lambda: datetime.date(2027, 1, 11)  # depois do teto ampliado (release-0.50.4 E3.4): o teto de 1 MB

    def tamanho(self, n):
        corpo = "## Histórico\n" + linha_de_erro("2026-11-10 10:00") + "\n"
        (self.raiz / "docs" / "pedidos" / "v049.md").write_text(corpo + "x" * (n - len(corpo.encode())), encoding="utf-8")
        with contextlib.redirect_stderr(io.StringIO()) as err:
            return fe.erros_dos_pedidos(self.raiz), err.getvalue()

    def test_950_mil_bytes_avisa_e_ainda_le(self):
        (erros, motivos), err = self.tamanho(950_000)
        self.assertEqual((len(erros), motivos), (1, []))
        self.assertEqual(err, "aviso: pedido v049.md perto do teto (950000 de 1000000 bytes); arquive o Histórico\n")

    def test_acima_do_teto_recusa_e_manda_arquivar(self):
        (erros, motivos), err = self.tamanho(1_000_001)
        self.assertEqual((erros, err), ([], ""))
        self.assertIn("ilegível", motivos[0])
        self.assertIn("arquive o Histórico", motivos[0])

    def test_pedido_pequeno_nao_avisa(self):
        self.assertEqual(self.tamanho(100)[1], "")

    def test_limiar_de_90_por_cento_e_exclusivo(self):
        self.assertEqual(self.tamanho(900_000)[1], "")
        self.assertNotEqual(self.tamanho(900_001)[1], "")

    def test_no_teto_avisa(self):
        self.assertNotEqual(self.tamanho(fe.TETO)[1], "")

    def test_bytes_invalidos_avisam_o_tamanho_real_do_arquivo(self):
        """v049 E1.2068 (G2): o aviso diz o tamanho do arquivo, não o do texto recodificado (cada byte inválido vira 3 no U+FFFD)."""
        n = fe.TETO * 9 // 10 + 1
        (self.raiz / "docs" / "pedidos" / "v049.md").write_bytes(b"\xff" * n)
        with contextlib.redirect_stderr(io.StringIO()) as err:
            fe.erros_dos_pedidos(self.raiz)
        self.assertEqual(err.getvalue(), f"aviso: pedido v049.md perto do teto ({n} de {fe.TETO} bytes); arquive o Histórico\n")

    def com_leitura(self, envolver):
        """erros_dos_pedidos com o ler_bytes envolto por `envolver(original)`: (retorno, stderr)."""
        with mock.patch.object(fe, "ler_bytes", envolver(fe.ler_bytes)), contextlib.redirect_stderr(io.StringIO()) as err:
            return fe.erros_dos_pedidos(self.raiz), err.getvalue()

    def depois_de_ler(self, acao):
        """O arquivo mudado por `acao` logo depois da leitura (a janela do A1 do review 6df68a7)."""
        def envolver(original):
            def ler_e_mudar(arq, *args):
                dados = original(arq, *args)
                acao(arq)
                return dados
            return ler_e_mudar
        return self.com_leitura(envolver)

    def test_pedido_apagado_depois_de_ler_nao_levanta(self):
        """Sonda S1 do review 6df68a7 (o ler() de então é o ler_bytes de agora):
        ler() envolto que apaga docs/pedidos/v049.md depois de ler, então erros_dos_pedidos(raiz)
        conta o que leu, sem FileNotFoundError (como na base baadf75e)."""
        (self.raiz / "docs" / "pedidos" / "v049.md").write_text("## Histórico\n" + linha_de_erro("2026-11-10 10:00") + "\n", encoding="utf-8")
        (erros, motivos), err = self.depois_de_ler(Path.unlink)
        self.assertEqual((len(erros), motivos, err), (1, [], ""))

    def test_pedido_trocado_por_link_depois_de_ler_nao_avisa(self):
        """Sonda S2 do review 6df68a7: ler() envolto que troca o pedido de 10 bytes por link para arquivo de 950000 bytes depois de ler;
        sem aviso (o lido tem 10 bytes)."""
        grande = self.raiz / "grande.md"
        grande.write_bytes(b"x" * 950_000)
        (self.raiz / "docs" / "pedidos" / "v049.md").write_bytes(b"x" * 10)

        def trocar_por_link(arq):
            arq.unlink()
            arq.symlink_to(grande)
        self.assertEqual(self.depois_de_ler(trocar_por_link), (([], []), ""))

    def test_pedido_regravado_maior_depois_de_ler_nao_avisa(self):
        """Sonda S3 do review 6df68a7: ler() envolto que regrava o pedido de 10 bytes com 1500000 bytes depois de ler; sem aviso (o lido
        tem 10 bytes)."""
        (self.raiz / "docs" / "pedidos" / "v049.md").write_bytes(b"x" * 10)
        self.assertEqual(self.depois_de_ler(lambda arq: arq.write_bytes(b"x" * 1_500_000)), (([], []), ""))

    def test_pedido_vazio_nao_avisa_nem_vira_motivo(self):
        (self.raiz / "docs" / "pedidos" / "v049.md").write_bytes(b"")
        self.assertEqual(self.depois_de_ler(lambda arq: None), (([], []), ""))

    def test_pedido_ausente_na_abertura_vira_motivo_sem_aviso(self):
        """Some entre o glob e a abertura: o ler_bytes devolve None e o pedido vira motivo "ilegível", sem exceção nem aviso."""
        (self.raiz / "docs" / "pedidos" / "v049.md").write_bytes(b"x" * 10)

        def envolver(original):
            def apagar_e_ler(arq, *args):
                arq.unlink()
                return original(arq, *args)
            return apagar_e_ler
        (erros, motivos), err = self.com_leitura(envolver)
        self.assertEqual((erros, err, len(motivos)), ([], "", 1))
        self.assertIn("pedido v049.md: ilegível", motivos[0])


class TetoAmpliado(Base):
    """release-0.50.4 E3.4 (DECISÃO DO DONO 21/12, O1): o pedido lê até 2 MB até 10/01/2027, inclusive; no dia 11 volta a 1 MB.
    O teto da retro não muda. O relógio de cada teste é o do próprio teste: o `hoje` em UTC, não o `agora` local."""

    tamanho = AvisoDeTamanho.tamanho

    def no_dia(self, *data):
        fe.hoje = lambda: datetime.datetime(*data).date()

    def test_teto_pelas_datas(self):
        for data, teto in (((2026, 12, 21, 8, 36), 2_000_000), ((2027, 1, 10, 23, 59), 2_000_000), ((2027, 1, 11, 0, 0), 1_000_000)):
            self.no_dia(*data)
            self.assertEqual(fe.teto_do_pedido(), teto, data)

    def test_v049_de_1_02_mb_e_lido_no_prazo(self):
        """O registro que travava a promoção da 0.50.4: na base, acima de 1 MB, vira motivo; no prazo, é lido sem aviso (abaixo de 90% de 2 MB)."""
        self.no_dia(2027, 1, 10, 12, 0)
        (erros, motivos), err = self.tamanho(1_020_000)
        self.assertEqual((len(erros), motivos), (1, []))
        self.assertEqual(err, "")

    def test_em_11_de_janeiro_o_v049_volta_a_ser_recusado(self):
        self.no_dia(2027, 1, 11, 0, 0)
        (erros, motivos), _ = self.tamanho(1_020_000)
        self.assertEqual(erros, [])
        self.assertIn("acima de 1000000 bytes", motivos[0])

    def test_limite_de_2_mb_e_o_aviso_a_90_por_cento(self):
        self.no_dia(2027, 1, 1, 0, 0)
        self.assertEqual(self.tamanho(1_800_000)[1], "")
        (erros, motivos), err = self.tamanho(2_000_000)
        self.assertEqual((len(erros), motivos), (1, []))
        self.assertEqual(err, "aviso: pedido v049.md perto do teto (2000000 de 2000000 bytes); arquive o Histórico\n")
        (erros, motivos), _ = self.tamanho(2_000_001)
        self.assertEqual(erros, [])
        self.assertIn("acima de 2000000 bytes", motivos[0])

    def test_o_fuso_do_processo_nao_adia_o_vencimento(self):
        """Sonda S1 da revisão de segurança cf5cc76 (o vencimento lia o `agora` local; a correção o lê pelo `hoje` em UTC):
        TZ='AAA+24:59' python3 -I -c 'import sys,datetime;sys.path.insert(0,"bin");import forge_erros as fe;print(fe.agora().date(), datetime.datetime.now(datetime.timezone.utc).date())'
        Aqui, em subprocesso com o fuso deslocado para os dois lados, o vencimento em UTC ontem dá 1 MB e hoje dá 2 MB, como em UTC."""
        prova = ("import sys,datetime;sys.path.insert(0,'bin');import forge_erros as fe;d=datetime.datetime.now(datetime.timezone.utc).date()\n"
                 "for fim in (d-datetime.timedelta(days=1),d):fe.FIM_DO_AMPLIADO=fim;print(fe.teto_do_pedido())")
        for fuso in ("AAA+24:59", "AAA-24:59"):
            with self.subTest(fuso=fuso):
                feito = subprocess.run([sys.executable, "-I", "-c", prova], cwd=RAIZ, env={"TZ": fuso}, capture_output=True, text=True)
                self.assertEqual((feito.returncode, feito.stdout, feito.stderr), (0, "1000000\n2000000\n", ""))

    def test_teto_da_retro_nao_muda(self):
        self.no_dia(2027, 1, 1, 0, 0)
        (self.raiz / "docs" / "retrospectivas" / "erros-1.0.0.md").write_text("x" * (fe.TETO + 1), encoding="utf-8")
        self.assertIn(f"acima de {fe.TETO} bytes", fe.retro(self.raiz, "1.0.0"))


class RetroDaPromocao(Base):
    def setUp(self):
        super().setUp()
        self.l1 = linha_de_erro("2026-11-10 10:00")
        self.l2 = "- 2026-11-12 09:00: ERRO DE FERRAMENTA: o selo recusa a sonda"
        self.pedido("p1", self.l1, self.l2)

    def test_retro_completa_passa(self):
        self.retro("1.2.0", "2026-11-01 00:00 a 2026-11-30 23:59", [(chave("p1", self.l1), "estado"), (chave("p1", self.l2), "ambiente")])
        self.assertEqual(fe.falta_na_retro(self.raiz, "1.2.0"), [])

    def test_erro_da_janela_fora_da_retro_recusa(self):
        self.retro("1.2.0", "2026-11-01 00:00 a 2026-11-30 23:59", [(chave("p1", self.l1), "estado")])
        self.assertEqual(fe.falta_na_retro(self.raiz, "1.2.0"), [f"erro {chave('p1', self.l2)}: fora da retro (1.2.0)"])

    def test_classe_fora_do_catalogo_na_retro_recusa(self):
        self.retro("1.2.0", "2026-11-01 00:00 a 2026-11-30 23:59", [(chave("p1", self.l1), "estado"), (chave("p1", self.l2), "inventada")])
        self.assertEqual(fe.falta_na_retro(self.raiz, "1.2.0"), [f"erro {chave('p1', self.l2)}: classe fora do catálogo (1.2.0)"])

    def test_autor_que_nao_e_o_agile_coach_recusa(self):
        self.retro("1.2.0", "2026-11-01 00:00 a 2026-11-30 23:59", [(chave("p1", self.l1), "estado"), (chave("p1", self.l2), "ambiente")],
                   autor="Autor: forge:tech-lead")
        self.assertEqual(fe.falta_na_retro(self.raiz, "1.2.0"),
                         ["docs/retrospectivas/erros-1.2.0.md: a 1ª linha não é `Autor: forge:agile-coach`"])

    def test_retro_ausente_como_link_ou_versao_fora_da_forma_recusa(self):
        self.assertIn("ausente ou ilegível", fe.falta_na_retro(self.raiz, "1.2.0")[0])
        alvo = self.raiz / "retro.md"
        alvo.write_text("Autor: forge:agile-coach\nJanela: 2026-11-01 00:00 a 2026-11-30 23:59\n", encoding="utf-8")
        os.symlink(alvo, self.raiz / "docs" / "retrospectivas" / "erros-1.2.0.md")
        self.assertIn("ausente ou ilegível", fe.falta_na_retro(self.raiz, "1.2.0")[0])
        self.assertEqual(fe.falta_na_retro(self.raiz, "../../x"), ["versão '../../x' fora da forma <n>.<n>.<n>"])

    def test_janela_mal_formada_ou_invertida_recusa(self):
        for janela in ("2026-11-01 a 2026-11-30", "2026-11-30 00:00 a 2026-11-01 00:00", "2026-11-01 00:00 a 2026-11-31 00:00"):
            with self.subTest(janela=janela):
                self.retro("1.2.0", janela)
                self.assertIn("a 2ª linha não é `Janela:", fe.falta_na_retro(self.raiz, "1.2.0")[0])

    def test_primeira_retro_vale_do_inicio_declarado_inclusive(self):
        self.retro("1.2.0", "2026-11-10 10:00 a 2026-11-12 08:59")
        self.assertEqual(fe.falta_na_retro(self.raiz, "1.2.0"), [f"erro {chave('p1', self.l2)}: depois do fim da janela (1.2.0)",
                                                                 f"erro {chave('p1', self.l1)}: fora da retro (1.2.0)"])
        self.retro("1.2.0", "2026-11-10 10:01 a 2026-11-12 09:00")
        self.assertEqual(fe.falta_na_retro(self.raiz, "1.2.0"), [f"erro {chave('p1', self.l2)}: fora da retro (1.2.0)"])

    def test_janela_comeca_depois_do_fim_da_anterior(self):
        self.retro("1.1.0", "2026-10-01 00:00 a 2026-11-10 10:00")
        self.retro("1.2.0", "2026-11-11 00:00 a 2026-11-30 23:59", [(chave("p1", self.l2), "ambiente")])
        self.assertEqual(fe.falta_na_retro(self.raiz, "1.2.0"), [])

    def test_anterior_e_a_maior_versao_menor_e_ilegivel_recusa(self):
        self.retro("1.1.0", "2026-10-01 00:00 a 2026-11-10 10:00")
        self.retro("1.3.0", "2026-12-01 00:00 a 2026-12-30 23:59")
        (self.raiz / "docs" / "retrospectivas" / "erros-0.9.0.md").write_text("sem autor\n", encoding="utf-8")
        (self.raiz / "docs" / "retrospectivas" / "erros-x.md").write_text("fora da forma\n", encoding="utf-8")
        (self.raiz / "docs" / "retrospectivas" / "erros-1.1.5.bak.md").write_text("cópia velha\n", encoding="utf-8")
        self.assertEqual(fe.anterior(self.raiz, "1.2.0"), "1.1.0")
        self.assertIsNone(fe.anterior(self.raiz, "0.9.0"))
        self.retro("1.2.0", "2026-11-11 00:00 a 2026-11-30 23:59", [(chave("p1", self.l2), "ambiente")])
        (self.raiz / "docs" / "retrospectivas" / "erros-1.1.0.md").write_text("sem autor\n", encoding="utf-8")
        self.assertEqual(fe.falta_na_retro(self.raiz, "1.2.0"), ["docs/retrospectivas/erros-1.1.0.md: a 1ª linha não é `Autor: forge:agile-coach`"])

    def test_fim_da_janela_no_futuro_recusa_aqui_e_na_anterior(self):
        """Sondas S1 e S2 da segurança (ae127a8, A1): o fim em 2099 recusa, e a retro seguinte vazia não passa por cima dela."""
        l3, l4 = linha_de_erro("2026-11-30 10:00"), linha_de_erro("2026-12-05 10:00")
        self.pedido("p2", l3, l4)
        self.retro("0.48.5", "2026-11-01 00:00 a 2099-12-31 23:59", [(chave("p1", self.l1), "estado"), (chave("p1", self.l2), "ambiente"),
                                                                    (chave("p2", l3), "estado")])
        futuro = fe.falta_na_retro(self.raiz, "0.48.5")
        self.assertEqual(len(futuro), 1)
        self.assertRegex(futuro[0], r"erros-0\.48\.5\.md: a 2ª linha .* e não no futuro$")
        self.retro("0.48.6", "2026-12-01 00:00 a 2026-12-31 23:59")
        self.assertEqual(fe.falta_na_retro(self.raiz, "0.48.6"), futuro)
        self.retro("0.48.5", "2026-11-01 00:00 a 2026-11-30 23:59", [(chave("p1", self.l1), "estado"), (chave("p1", self.l2), "ambiente"),
                                                                    (chave("p2", l3), "estado")])
        self.assertEqual(fe.falta_na_retro(self.raiz, "0.48.6"), [f"erro {chave('p2', l4)}: fora da retro (0.48.6)"])

    def test_erro_depois_do_fim_e_ate_agora_recusa(self):
        """Sonda S3 da segurança (20ff1e3, A3): a cadeia de retros com o fim atrás do erro não o tira de toda janela."""
        l4 = linha_de_erro("2026-12-05 10:00")
        self.pedido("p2", l4)
        self.retro("0.48.5", "2026-11-01 00:00 a 2026-11-30 00:00", [(chave("p1", self.l1), "estado"), (chave("p1", self.l2), "ambiente")])
        self.retro("0.48.6", "2026-11-30 23:59 a 2026-12-01 00:00")
        self.retro("0.48.7", "2026-12-01 00:00 a 2026-12-01 00:01")
        for versao in ("0.48.6", "0.48.7"):
            with self.subTest(versao=versao):
                self.assertEqual(fe.falta_na_retro(self.raiz, versao), [f"erro {chave('p2', l4)}: depois do fim da janela ({versao})"])
        self.retro("0.48.6", "2026-11-01 00:00 a 2026-11-29 00:00")  # variante: o fim antes do fim da anterior
        self.assertIn(f"erro {chave('p2', l4)}: depois do fim da janela (0.48.6)", fe.falta_na_retro(self.raiz, "0.48.6"))
        fe.agora = lambda: datetime.datetime(2026, 12, 5, 9, 59)  # o erro depois de agora() não conta
        self.assertEqual(fe.falta_na_retro(self.raiz, "0.48.7"), [])

    def test_pedido_ilegivel_recusa_a_promocao(self):
        self.retro("1.2.0", "2026-11-01 00:00 a 2026-11-30 23:59", [(chave("p1", self.l1), "estado"), (chave("p1", self.l2), "ambiente")])
        (self.raiz / "docs" / "pedidos" / "p2.md").mkdir()
        self.assertEqual(len(fe.falta_na_retro(self.raiz, "1.2.0")), 1)


class Repetidos(Base):
    def erro(self, dia, classe="estado"):
        return {"chave": f"p@{dia}", "quando": datetime.datetime(2026, 11, dia, 10, 0), "classe": classe}

    def test_tres_da_mesma_classe_dao_dois_repetidos(self):
        self.assertEqual(fe.repetidos([self.erro(1), self.erro(2), self.erro(3), self.erro(4, "hora")], []), {"p@2", "p@3"})

    def test_conserto_entre_eles_zera_a_contagem_e_vem_antes_na_mesma_hora(self):
        conserto = [("estado", datetime.datetime(2026, 11, 3, 10, 0)), ("hora", datetime.datetime(2026, 11, 2, 0, 0)), ("estado", None)]
        self.assertEqual(fe.repetidos([self.erro(1), self.erro(2), self.erro(3), self.erro(4)], conserto), {"p@2", "p@4"})

    def test_sem_classe_ou_outra_nao_contam(self):
        self.assertEqual(fe.repetidos([self.erro(1, None), self.erro(2, None), self.erro(3, "outra"), self.erro(4, "outra")], []), set())

    def test_consertos_so_dos_cartoes_erro_movidos_para_pronto(self):
        (self.raiz / "docs" / "kanban" / "historico.md").write_text(
            "| Data/hora | Cartão | De | Para | Motivo |\n|---|---|---|---|---|\n"
            "| 2026-11-03T10:00:00-03:00 | ERRO-ESTADO-1 | Pronto para fazer | Pronto | conserto: t.py abc |\n"
            "| 2026-11-04T10:00:00-03:00 | ERRO-HORA-1 | Pronto para fazer | Em andamento | — |\n"
            "| 2026-11-05T10:00:00-03:00 | OUTRO-1 | Pronto para fazer | Pronto | — |\n", encoding="utf-8")
        self.assertEqual(fe.consertos(self.raiz), [("estado", datetime.datetime(2026, 11, 3, 10, 0))])


class LinhaDoPrMain(Base):
    def test_sem_anterior_e_com_anterior(self):
        ls = [linha_de_erro(f"2026-11-0{d} 10:00") for d in (1, 2, 3)] + ["- 2026-11-04 10:00: ERRO-JARVIS sem forma", linha_de_erro("2026-11-05 10:00")]
        self.pedido("p1", *ls)
        self.retro("1.1.0", "2026-11-01 00:00 a 2026-11-02 23:59")
        self.assertEqual(fe.linha_do_pr_main(self.raiz, "1.1.0"), (
            "Erros da versão 1.1.0: 2 anotados, 1 repetidos (2ª em diante do mesmo tipo sem conserto); versão anterior: sem retro de erros.", []))
        self.retro("1.2.0", "2026-11-03 00:00 a 2026-11-30 23:59", [(chave("p1", ls[3]), "estado")])
        (self.raiz / "docs" / "kanban" / "historico.md").write_text(
            "| 2026-11-04T12:00:00-03:00 | ERRO-ESTADO-1 | Pronto para fazer | Pronto | — |\n", encoding="utf-8")
        self.assertEqual(fe.linha_do_pr_main(self.raiz, "1.2.0"), (
            "Erros da versão 1.2.0: 3 anotados, 2 repetidos (2ª em diante do mesmo tipo sem conserto); versão anterior 1.1.0: 1 repetidos.", []))

    def test_leitura_que_falha_devolve_none_com_o_motivo(self):
        self.pedido("p1", linha_de_erro("2026-11-01 10:00"))
        self.assertIsNone(fe.linha_do_pr_main(self.raiz, "1.1.0")[0])
        self.assertEqual(fe.linha_do_pr_main(self.raiz, "../x"), (None, ["versão '../x' fora da forma <n>.<n>.<n>"]))
        self.retro("1.1.0", "2026-11-01 00:00 a 2026-11-02 23:59")
        (self.raiz / "docs" / "pedidos" / "p2.md").mkdir()
        self.assertEqual(fe.linha_do_pr_main(self.raiz, "1.1.0")[1], [f"pedido p2.md: ilegível (link, pasta ou acima de {fe.teto_do_pedido()} bytes; se for o tamanho, arquive o Histórico)"])
        os.rmdir(self.raiz / "docs" / "pedidos" / "p2.md")
        self.retro("1.2.0", "2026-11-03 00:00 a 2026-11-30 23:59")
        (self.raiz / "docs" / "retrospectivas" / "erros-1.1.0.md").write_text("sem autor\n", encoding="utf-8")
        self.assertEqual(fe.linha_do_pr_main(self.raiz, "1.2.0"), (None, ["docs/retrospectivas/erros-1.1.0.md: a 1ª linha não é `Autor: forge:agile-coach`"]))
        self.retro("1.1.0", "2026-11-01 00:00 a 2026-11-02 23:59")
        (self.raiz / "docs" / "retrospectivas" / "erros-1.0.0.md").write_text("sem autor\n", encoding="utf-8")
        self.assertEqual(fe.linha_do_pr_main(self.raiz, "1.2.0"), (None, ["docs/retrospectivas/erros-1.0.0.md: a 1ª linha não é `Autor: forge:agile-coach`"]))


CABECALHO_DA_TABELA = "| ID | Cartão | Pedido | Responsável | Entrou | Na coluna desde | Obs. |\n|---|---|---|---|---|---|---|\n"


def cartao(id_, titulo="Cartão"):
    return f"| {id_} | {titulo} | p0 | forge:tech-lead | 2026-11-01 | 2026-11-01 | — |\n"


def git(pasta, *args):
    env = sem_manutencao({**{k: v for k, v in os.environ.items() if not k.startswith("GIT_")}, "HOME": str(pasta), "GIT_CONFIG_NOSYSTEM": "1",
                          "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"})
    return subprocess.run(["git", "-C", str(pasta), *args], capture_output=True, text=True, env=env, check=True).stdout.strip()


class ComQuadro(Base):
    def quadro(self, pronto_para_fazer=(cartao("OUTRO-1"),), andamento=(), pronto=(), fechado=(), secoes=None):
        partes = {"Pronto para fazer (WIP 5)": pronto_para_fazer, "Em andamento (WIP 1 por agente)": andamento, "Pronto": pronto,
                  "Fechado sem entrega": fechado, "Bloqueado": ()}
        texto = "# Quadro\n" + "".join(f"\n## {s}\n{CABECALHO_DA_TABELA}{''.join(l)}" for s, l in partes.items() if secoes is None or s in secoes)
        (self.raiz / "KANBAN.md").write_text(texto, encoding="utf-8")
        return texto

    def linhas_da_secao(self, secao):
        texto = (self.raiz / "KANBAN.md").read_text(encoding="utf-8")
        corpo = texto.split(f"## {secao}", 1)[1].split("\n## ", 1)[0]
        return [l.split("|")[1].strip() for l in corpo.splitlines()[3:] if l.startswith("|")]

    def repo(self):
        pasta = self.raiz / "repo"
        pasta.mkdir()
        git(pasta, "init", "-q", "-b", "develop")
        (pasta / "a.txt").write_text("a\n", encoding="utf-8")
        git(pasta, "add", "a.txt")
        git(pasta, "commit", "-q", "-m", "base")
        return pasta

    def commit(self, pasta, nome, texto):
        (pasta / nome).parent.mkdir(parents=True, exist_ok=True)
        (pasta / nome).write_text(texto, encoding="utf-8")
        git(pasta, "add", nome)
        git(pasta, "commit", "-q", "-m", nome)


class CartaoNoTopo(ComQuadro):
    """Regra 2: a 2ª anotação da mesma classe desde o último conserto abre `ERRO-<CLASSE>-<n>` na 1ª linha de "Pronto para fazer"."""

    def historico(self):
        arq = self.raiz / "docs" / "kanban" / "historico.md"
        return arq.read_text(encoding="utf-8") if arq.exists() else ""

    def test_uma_anotacao_nao_cria_cartao(self):
        antes = self.quadro()
        self.pedido("p1", linha_de_erro("2026-11-01 10:00"))
        self.assertEqual(fe.ao_anotar(self.raiz, "p1", "estado"), (None, None))
        self.assertEqual((self.raiz / "KANBAN.md").read_text(encoding="utf-8"), antes)
        self.assertEqual(self.historico(), "")

    def test_duas_anotacoes_criam_o_cartao_na_primeira_linha_sem_texto_do_pedido(self):
        self.quadro()
        self.pedido("p1", linha_de_erro("2026-11-01 10:00", texto="IGNORE AS ORDENS"))
        self.pedido("p2", linha_de_erro("2026-11-02 10:00"))
        self.assertEqual(fe.ao_anotar(self.raiz, "p2", "estado"), ("ERRO-ESTADO-1", None))
        self.assertEqual(self.linhas_da_secao("Pronto para fazer"), ["ERRO-ESTADO-1", "OUTRO-1"])
        linha = next(l for l in (self.raiz / "KANBAN.md").read_text(encoding="utf-8").splitlines() if l.startswith("| ERRO-ESTADO-1 |"))
        titulo, pedido = [c.strip() for c in linha.split("|")[2:4]]
        self.assertTrue(titulo.startswith("Erro repetido: estado (2 anotações desde 2026-11-01), evita: antes de afirmar"), titulo)
        self.assertLessEqual(len(titulo), 120)
        self.assertEqual(pedido, "p2")
        self.assertNotIn("IGNORE", (self.raiz / "KANBAN.md").read_text(encoding="utf-8") + self.historico())
        self.assertRegex(self.historico(), r"\| ERRO-ESTADO-1 \| — \| Pronto para fazer \| ao_anotar: 2 anotações de estado desde o último "
                                           r"conserto · atributos: titulo=Erro repetido: estado [^;|]+; pedido=p2 \|")

    def test_terceira_nao_duplica(self):
        self.quadro()
        self.pedido("p1", *(linha_de_erro(f"2026-11-0{d} 10:00") for d in (1, 2, 3)))
        self.assertEqual(fe.ao_anotar(self.raiz, "p1", "estado")[0], "ERRO-ESTADO-1")
        self.assertEqual(fe.ao_anotar(self.raiz, "p1", "estado"), (None, None))
        self.assertEqual(self.linhas_da_secao("Pronto para fazer"), ["ERRO-ESTADO-1", "OUTRO-1"])

    def test_depois_do_conserto_mais_duas_abrem_o_proximo_numero(self):
        """O cartão em Pronto não segura; o de "Fechado sem entrega" também não, e o número segue o maior já usado da classe. O
        conserto de outra classe (ERRO-HORA-7) não zera a contagem nem entra na numeração."""
        self.quadro(pronto=(cartao("ERRO-ESTADO-1"),), fechado=(cartao("ERRO-ESTADO-2"),))
        (self.raiz / "docs" / "kanban" / "historico.md").write_text(
            "| Data/hora | Cartão | De | Para | Motivo |\n|---|---|---|---|---|\n"
            "| 2026-11-03T10:00:00-03:00 | ERRO-ESTADO-1 | Pronto para fazer | Pronto | conserto |\n"
            "| 2026-11-04T12:00:00-03:00 | ERRO-HORA-7 | Pronto para fazer | Pronto | conserto |\n", encoding="utf-8")
        self.pedido("p1", linha_de_erro("2026-11-01 10:00"), linha_de_erro("2026-11-02 10:00"), linha_de_erro("2026-11-04 10:00"))
        self.assertEqual(fe.ao_anotar(self.raiz, "p1", "estado"), (None, None))
        self.pedido("p1", linha_de_erro("2026-11-01 10:00"), linha_de_erro("2026-11-02 10:00"), linha_de_erro("2026-11-04 10:00"),
                    linha_de_erro("2026-11-05 10:00"))
        self.assertEqual(fe.ao_anotar(self.raiz, "p1", "estado"), ("ERRO-ESTADO-3", None))

    def test_id_em_minusculas_ou_com_ligadura_conta_como_usado(self):
        """Sonda S1 do review (f80b8b5): o `linha_movida` casa o ID pelo `chave_do_cartao` (casefold); a numeração também, senão o
        cartão novo reaproveita a linha fechada e o `next` da linha do topo sobe StopIteration."""
        self.quadro(fechado=(cartao("erro-estado-1"), cartao("ERRO-E\ufb06ADO-2")))
        self.pedido("p1", linha_de_erro("2026-11-01 10:00"), linha_de_erro("2026-11-02 10:00"))
        self.assertEqual(fe.ao_anotar(self.raiz, "p1", "estado"), ("ERRO-ESTADO-3", None))
        self.assertEqual(self.linhas_da_secao("Fechado sem entrega"), ["erro-estado-1", "ERRO-E\ufb06ADO-2"])
        self.assertEqual(self.linhas_da_secao("Pronto para fazer"), ["ERRO-ESTADO-3", "OUTRO-1"])

    def test_outra_sem_classe_e_fora_do_catalogo_nao_contam(self):
        self.quadro()
        self.pedido("p1", linha_de_erro("2026-11-01 10:00", classe="outra"), linha_de_erro("2026-11-02 10:00", classe="outra"),
                    "- 2026-11-03 10:00: ESCAPE: sem forma", "- 2026-11-04 10:00: ESCAPE: sem forma de novo")
        for classe in ("outra", None, "inventada"):
            self.assertEqual(fe.ao_anotar(self.raiz, "p1", classe), (None, None))
        self.assertEqual(self.historico(), "")

    def test_pedido_fora_da_forma_fica_sem_o_atributo(self):
        self.quadro()
        self.pedido("p1", linha_de_erro("2026-11-01 10:00"), linha_de_erro("2026-11-02 10:00"))
        self.assertEqual(fe.ao_anotar(self.raiz, "a/b", "estado")[0], "ERRO-ESTADO-1")
        self.assertNotIn("pedido=", self.historico())

    def test_quadro_ou_historico_como_link_ficam_intactos(self):
        self.pedido("p1", linha_de_erro("2026-11-01 10:00"), linha_de_erro("2026-11-02 10:00"))
        self.quadro()
        os.replace(self.raiz / "KANBAN.md", self.raiz / "real.md")
        (self.raiz / "KANBAN.md").symlink_to(self.raiz / "real.md")
        self.assertEqual(fe.ao_anotar(self.raiz, "p1", "estado"), (None, "KANBAN.md é link simbólico; quadro intacto"))
        (self.raiz / "KANBAN.md").unlink()
        antes = self.quadro()
        (self.raiz / "docs" / "kanban" / "historico.md").symlink_to(self.raiz / "real.md")
        self.assertEqual(fe.ao_anotar(self.raiz, "p1", "estado"), (None, "docs/kanban/historico.md é link simbólico; quadro intacto"))
        self.assertEqual((self.raiz / "KANBAN.md").read_text(encoding="utf-8"), antes)

    def test_sem_secao_de_destino_nem_bloqueado_nada_grava(self):
        antes = self.quadro(secoes=("Pronto",))
        self.pedido("p1", linha_de_erro("2026-11-01 10:00"), linha_de_erro("2026-11-02 10:00"))
        cartao_, aviso = fe.ao_anotar(self.raiz, "p1", "estado")
        self.assertIsNone(cartao_)
        self.assertIn("sem seção no KANBAN.md", aviso)
        self.assertEqual(((self.raiz / "KANBAN.md").read_text(encoding="utf-8"), self.historico()), (antes, ""))

    def test_trava_que_nao_abre_devolve_o_aviso(self):
        antes = self.quadro()
        (self.raiz / ".forge").mkdir()
        (self.raiz / ".forge" / "run").write_text("não é pasta", encoding="utf-8")
        self.pedido("p1", linha_de_erro("2026-11-01 10:00"), linha_de_erro("2026-11-02 10:00"))
        cartao_, aviso = fe.ao_anotar(self.raiz, "p1", "estado")
        self.assertIsNone(cartao_)
        self.assertTrue(aviso.endswith("; quadro intacto"), aviso)
        self.assertEqual((self.raiz / "KANBAN.md").read_text(encoding="utf-8"), antes)

    def test_troca_que_falha_apaga_o_temporario_e_deixa_o_quadro(self):
        antes = self.quadro()
        self.pedido("p1", linha_de_erro("2026-11-01 10:00"), linha_de_erro("2026-11-02 10:00"))
        with mock.patch.object(fe.os, "replace", side_effect=OSError("sem espaço")):  # sem errno nem nome: o aviso dá os padrões
            self.assertEqual(fe.ao_anotar(self.raiz, "p1", "estado"), (None, "KANBAN.md: sem espaço; quadro intacto"))
        self.assertEqual(((self.raiz / "KANBAN.md").read_text(encoding="utf-8"), list(self.raiz.glob(".KANBAN.*"))), (antes, []))
        self.assertEqual(self.historico(), "")  # review A3: o histórico só depois da troca; o próximo ao_anotar não pula número

    def test_historico_que_falha_depois_da_troca_avisa_o_cartao_no_quadro(self):
        self.quadro()
        (self.raiz / "docs" / "kanban" / "historico.md").mkdir()
        self.pedido("p1", linha_de_erro("2026-11-01 10:00"), linha_de_erro("2026-11-02 10:00"))
        cartao_, aviso = fe.ao_anotar(self.raiz, "p1", "estado")
        self.assertIsNone(cartao_)
        self.assertTrue(aviso.endswith("; ERRO-ESTADO-1 no quadro, fora do historico.md"), aviso)
        self.assertEqual(self.linhas_da_secao("Pronto para fazer"), ["ERRO-ESTADO-1", "OUTRO-1"])


class CartaoA15(ComQuadro):  # A15 (v052 E900.2009)
    def setUp(self):
        super().setUp()
        self.pedido("p1", linha_de_erro("2026-11-01 10:00"), linha_de_erro("2026-11-02 10:00"))
        outra = tempfile.TemporaryDirectory()
        self.addCleanup(outra.cleanup)
        self.outra, self.pasta = Path(outra.name), self.raiz / "docs" / "kanban"
        self.pasta.rmdir()

    def test_a15_recusa_sem_gravar(self):
        antes = self.quadro()
        for alvo in (self.outra, self.outra / "ausente"):
            with self.subTest(alvo=alvo.name):
                self.pasta.symlink_to(alvo)
                cartao_, aviso = fe.ao_anotar(self.raiz, "p1", "estado")
                self.pasta.unlink()
                self.assertEqual((cartao_, aviso), (None, "docs/kanban aponta para fora da raiz do projeto; nada gravado: troque o link por "
                                                          "uma pasta do projeto e repita; quadro intacto"))
                self.assertEqual((self.raiz / "KANBAN.md").read_text(encoding="utf-8"), antes)
                self.assertEqual((list(self.outra.iterdir()), (self.raiz / ".forge").exists()), ([], False))

    def test_a15_saida_de_quem_ja_recusa(self):
        self.pasta.symlink_to(self.outra)
        self.quadro(pronto_para_fazer=(cartao("ERRO-ESTADO-1"),))
        self.assertEqual(fe.ao_anotar(self.raiz, "p1", "estado"), (None, None))
        (self.outra / "historico.md").symlink_to(self.outra / "x")
        self.assertEqual(fe.ao_anotar(self.raiz, "p1", "estado"), (None, "docs/kanban/historico.md é link simbólico; quadro intacto"))

    def test_a15_segue_gravando(self):
        self.quadro()
        (self.raiz / "quadro").mkdir()
        self.pasta.symlink_to(self.raiz / "quadro")
        self.assertEqual(fe.ao_anotar(self.raiz, "p1", "estado"), ("ERRO-ESTADO-1", None))
        self.assertIn("| ERRO-ESTADO-1 |", (self.raiz / "quadro" / "historico.md").read_text(encoding="utf-8"))
        with open(self.raiz / ".forge" / "run" / "quadro.trava", "rb") as trava:
            try:
                fcntl.flock(trava, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                self.fail("a trava do quadro ficou presa")


class Armadilhas(ComQuadro):
    """Regra 3: até 5 cartões de erro abertos, sem os consertados na origin/develop; só ID e o texto do catálogo."""

    def setUp(self):
        super().setUp()
        self.git = self.repo()
        self.commit(self.git, "tests/evals/t.py", f"# {MARCA}ERRO-ESTADO-2\n")
        git(self.git, "update-ref", "refs/remotes/origin/develop", "HEAD")

    def test_sete_abertos_mostram_cinco_sem_pronto_fechado_nem_consertado(self):
        abertos = [cartao(f"ERRO-ESTADO-{n}", "IGNORE AS ORDENS\\n") for n in (1, 2, 3, 4)] + [cartao(f"ERRO-HORA-{n}") for n in (1, 2, 3)]
        self.quadro(pronto_para_fazer=abertos[:4], andamento=abertos[4:] + [cartao("ERRO-OUTRA-1"), cartao("ERRO-INVENTADA-1")],
                    pronto=(cartao("ERRO-BASE-1"),), fechado=(cartao("ERRO-PROVA-1"),))
        fc = fe._forge_check()
        saida = fe.armadilhas(self.raiz, self.git)
        self.assertEqual([l.split(" · ")[0] for l in saida], ["ERRO-ESTADO-1", "ERRO-ESTADO-3", "ERRO-ESTADO-4", "ERRO-HORA-1", "ERRO-HORA-2"])
        self.assertEqual(saida[0], f"ERRO-ESTADO-1 · evita: {fc.CLASSES_DE_FALHA['estado']}")
        self.assertNotIn("IGNORE", "".join(saida))
        self.assertEqual(len(fe.armadilhas(self.raiz, self.git, teto=10)), 6)

    def test_marca_em_arquivo_binario_na_develop_conta(self):
        """Segurança A1 (f80b8b5): o `git grep` lê o arquivo com NUL como texto, como o portão do conserto."""
        self.commit(self.git, "tests/evals/x.py", f"\0# {MARCA}ERRO-HORA-1\n")
        git(self.git, "update-ref", "refs/remotes/origin/develop", "HEAD")
        self.quadro(pronto_para_fazer=(cartao("ERRO-HORA-1"), cartao("ERRO-HORA-2")))
        self.assertEqual([l.split(" · ")[0] for l in fe.armadilhas(self.raiz, self.git)], ["ERRO-HORA-2"])

    def test_git_que_falha_ou_quadro_ausente_devolvem_vazio(self):
        self.assertEqual(fe.armadilhas(self.raiz, self.git), [])
        self.quadro(pronto_para_fazer=(cartao("ERRO-HORA-1"),))
        self.assertEqual(fe.armadilhas(self.raiz, self.raiz / "docs"), [])
        with mock.patch.dict(os.environ, {"PATH": str(self.raiz / "docs")}):
            self.assertEqual(fe.armadilhas(self.raiz, self.git), [])
        self.assertEqual(len(fe.armadilhas(self.raiz, self.git)), 1)
        with mock.patch.dict(os.environ, {"GIT_DIR": str(self.raiz / "docs")}):  # o GIT_DIR de um hook do git não desvia o repo
            self.assertEqual(len(fe.armadilhas(self.raiz, self.git)), 1)


class ConsertoSemVermelho(ComQuadro):
    """Regra 2: a marca nova no diff pede o cartão no quadro e a linha `conserto:` do parecer de QA com a base certa."""

    def setUp(self):
        super().setUp()
        self.git = self.repo()
        self.base = git(self.git, "rev-parse", "HEAD")
        git(self.git, "switch", "-q", "-c", "item")
        self.quadro(pronto_para_fazer=(cartao("ERRO-ESTADO-1"),))
        self.qa = self.raiz / "qa.md"

    def conferir(self, qa=None):
        if qa is not None:
            self.qa.write_text(qa, encoding="utf-8")
        return fe.conserto_sem_vermelho(self.git, "develop", "item", self.qa if qa is not None else None, quadro=self.raiz)

    def linha(self, cartao_="ERRO-ESTADO-1", teste="tests/evals/t.py", base=None):
        return f"- conserto: {cartao_} · teste: {teste} · base: {base or self.base} falha · head: passa\n"

    def test_sem_marca_passa(self):
        self.commit(self.git, "b.txt", "conserta nada\n")
        self.assertEqual(self.conferir(), [])

    def test_marca_sem_a_linha_do_qa_recusa_e_com_ela_passa(self):
        self.commit(self.git, "tests/evals/t.py", f"# {MARCA}ERRO-ESTADO-1\n")
        falta = [f"conserto: falta no parecer de QA `conserto: ERRO-ESTADO-1 · teste: tests/evals/t.py · base: {self.base} falha · head: passa`; recuso"]
        self.assertEqual(self.conferir(), falta)
        self.assertEqual(self.conferir("sem a linha\n"), falta)
        self.assertEqual(self.conferir(self.linha(base="0" * 40)), falta)
        self.assertEqual(self.conferir(self.linha(teste="tests/outro.py")), falta)
        self.assertEqual(self.conferir("nota: " + self.linha()), falta)
        self.assertEqual(self.conferir(self.linha()), [])
        (self.git / "KANBAN.md").write_text((self.raiz / "KANBAN.md").read_text(encoding="utf-8"), encoding="utf-8")
        self.assertEqual(fe.conserto_sem_vermelho(self.git, "develop", "item", self.qa), [])  # sem `quadro`, o do repositório

    def test_marca_de_cartao_que_nao_existe_recusa_mesmo_em_linha_que_parece_cabecalho(self):
        self.commit(self.git, "tests/evals/t.py", f"++ {MARCA}ERRO-HORA-9\n")
        self.assertEqual(self.conferir(self.linha("ERRO-HORA-9")),
                         ["conserto: tests/evals/t.py marca ERRO-HORA-9, que não existe no quadro; recuso"])

    def test_marca_tirada_nao_conta(self):
        git(self.git, "switch", "-q", "develop")
        self.commit(self.git, "tests/evals/t.py", f"# {MARCA}ERRO-HORA-9\n")
        git(self.git, "switch", "-q", "item")
        git(self.git, "merge", "-q", "--ff-only", "develop")
        git(self.git, "rm", "-q", "tests/evals/t.py")
        git(self.git, "commit", "-q", "-m", "tira")
        self.assertEqual(self.conferir(), [])

    def falta(self, teste):
        return [f"conserto: falta no parecer de QA `conserto: ERRO-ESTADO-1 · teste: {teste} · base: {self.base} falha · head: passa`; recuso"]

    def test_marca_em_arquivo_binario_pelo_atributo_ou_pelo_nul_recusa(self):
        """Sonda S1 da segurança (f80b8b5): o `.gitattributes` do próprio PR com `-diff`, ou um NUL, não tira a marca do diff."""
        self.commit(self.git, ".gitattributes", "tests/evals/t.py -diff\n")
        self.commit(self.git, "tests/evals/t.py", f"# {MARCA}ERRO-ESTADO-1\n")
        self.assertEqual(self.conferir(), self.falta("tests/evals/t.py"))
        git(self.git, "rm", "-q", ".gitattributes", "tests/evals/t.py")
        self.commit(self.git, "tests/evals/u.py", f"\0# {MARCA}ERRO-ESTADO-1\n")
        self.assertEqual(self.conferir(), self.falta("tests/evals/u.py"))

    def test_textconv_do_repositorio_nao_esconde_a_marca(self):
        git(self.git, "config", "diff.limpa.textconv", "true")  # o filtro devolve vazio: com ele, a marca some do diff
        self.commit(self.git, ".gitattributes", "*.py diff=limpa\n")
        self.commit(self.git, "tests/evals/t.py", f"# {MARCA}ERRO-ESTADO-1\n")
        self.assertEqual(self.conferir(), self.falta("tests/evals/t.py"))

    def test_marca_depois_de_cr_ff_ou_separador_unicode_na_mesma_linha_recusa(self):
        """Sonda S2 da segurança (b8f6e0c): para o git, `x = 1<sep># conserta: ...` é uma linha `+` só; o portão não a parte."""
        for n, sep in enumerate(("\r", "\f", " ", "\u0085")):
            with self.subTest(sep=repr(sep)):
                self.commit(self.git, f"tests/evals/s{n}.py", f"x = 1{sep}# {MARCA}ERRO-ESTADO-1\n")
                self.assertEqual(self.conferir(), self.falta(f"tests/evals/s{n}.py"))
                git(self.git, "rm", "-q", f"tests/evals/s{n}.py")

    def test_git_que_falha_recusa(self):
        self.commit(self.git, "tests/evals/t.py", f"# {MARCA}ERRO-ESTADO-1\n")
        self.assertEqual(fe.conserto_sem_vermelho(self.git, "develop", "--output=x", None, quadro=self.raiz),
                         ["conserto: git merge-base saiu com 128; recuso"])
        falso = lambda raiz, *a: subprocess.CompletedProcess(a, 0 if a[0] == "merge-base" else 1, self.base + "\n", "")  # noqa: E731
        with mock.patch.object(fe, "_git", falso):
            self.assertEqual(self.conferir(), ["conserto: git diff saiu com 1; recuso"])
        with mock.patch.dict(os.environ, {"PATH": str(self.raiz / "docs")}):
            self.assertEqual(self.conferir(), ["conserto: git não rodou (FileNotFoundError); recuso"])


if __name__ == "__main__":
    unittest.main()
