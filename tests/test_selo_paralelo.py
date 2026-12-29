"""v049 E1.2678 (SELO-PARALELO-SEM-QUEBRA, 1ª parte): selar briefs de PRs diferentes em paralelo sem que uma etapa acrescentada ao pedido
depois do `brief gerar` quebre o selo (S1, DECISÃO DO DONO de 16/12 10:17, opção D, afrouxa R-BRIEF), com o pedido gravado sob trava e
por temporário e troca (S2, S6), o selo relendo o brief e o pedido sob a trava da gravação (A9, A12) e o id de etapa só com dígito ASCII
(S5). Um teste por ataque A0-A12 e por fluxo L1-L7 de docs/security/ameacas/v049-selo-paralelo-sem-quebra.md (commit a965e460).

As funções puras rodam carregadas; o selo roda pelo `forge-check` com `python -I` e ambiente limpo, sobre o repositório local do
`test_selo_confere_cobre` (sem rede). A injeção entre a avaliação e a gravação (A9, A12) roda num processo que troca a função antes de
chamar o `main`."""
import hashlib
import os
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_selo_confere_cobre as cobre  # noqa: E402
from trocar_texto import trocar  # noqa: E402

fc = cobre.harness.fc
DESTINO = "forge:node-backend"
PEDIDO = """# Pedido P

## Escopo
- E1. Fazer o recurso X

## Etapas
- E1.1 (node-backend): fazer.
- E1.2 (tech-lead): revisar.
- E1.3 (qa-engineer): testar.
- E1.4 (node-backend): outra do destino.

## Etapas arquivadas
- E1.5 (devops-engineer)

## Histórico
- 2026-01-01 09:00: aberto
"""
BRIEF = f"""Agente destino: {DESTINO}
Pedido: selopar
Cobre: E1.1

## Objetivo
Fazer o recurso.

## Entregar
- a função f (E1.1)

{fc.TITULO_DO_FORA}
- E1.2 · outras delegações
- Retira do escopo original: nada.

## Pronto quando
- PQ-1 (cmd): `true` · espera: rc=0
"""
ETAPA_QA = "- E1.4 (qa-engineer): testes do recurso X.\n"  # a etapa nova do pedido do harness, de outro papel
DEPOIS_DA_E1_3 = "- E1.3 (node-backend): ajuste do recurso X.\n"

INJETOR = r"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(sys.argv[1]).parents[1] / "tests"))
from apoio_carregar import carregar
fc = carregar("forge_check_injetado", sys.argv[1])
acao, brief, pedido = sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
gravar, ler = fc.gravar_no_historico, fc.ler_pedido_do_selo
lidos = []

def gravar_com_troca(arq, texto, conferir=None):
    if acao == "brief":
        brief.write_text(brief.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    elif acao == "decisao":
        atual = pedido.read_text(encoding="utf-8")
        pedido.write_text(atual.replace("## Histórico", 'DECISÃO DO DONO (2026-01-02 10:00): "nova".\n\n## Histórico'), encoding="utf-8")
    elif acao == "historico":
        gravar(arq, "acionada outra etapa")
    elif acao == "dec_hist":  # S1 da segurança (v049): a decisão gravada no Histórico durante o selo
        gravar(arq, "DECISÃO DO DONO: nova regra sem conferência")
    elif acao == "nota":  # só o texto fora do Histórico muda: nem decisão nem menção da frase
        atual = pedido.read_text(encoding="utf-8")
        pedido.write_text(atual.replace("## Histórico", "Nota nova do escopo.\n\n## Histórico", 1), encoding="utf-8")
    elif acao == "sem_hist":
        atual = pedido.read_text(encoding="utf-8")
        pedido.write_text(atual[:atual.index("## Histórico")], encoding="utf-8")
    return gravar(arq, texto, conferir)

def ler_cortado(caminho):
    texto = ler(caminho)
    lidos.append(caminho)
    return texto.split("- E1.4 (node-backend)")[0] if len(lidos) == 1 else texto

fc.gravar_no_historico = gravar_com_troca
if acao == "truncado":
    fc.ler_pedido_do_selo = ler_cortado
sys.argv = ["forge-check", *sys.argv[5:]]
sys.exit(fc.main())
"""


def completar(brief=BRIEF, pedido=PEDIDO, destino=DESTINO):
    return fc.completar_fora(brief, pedido, destino)


def corte(texto, pedido=PEDIDO):
    return [linha for linha, reprova in fc.conferir_corte(fc.secoes_por(texto, fc.CABECALHO_BRIEF), fc.ler_pedido_brief(pedido),
                                                          DESTINO, "E1.1") if reprova]


class Completar(unittest.TestCase):
    """A0 a A6: a completação do Fora (`completar_fora`), sobre pedido e brief sintéticos."""

    def test_completa_so_a_etapa_nova_de_outro_papel(self):
        texto, ids, reprova = completar()
        self.assertEqual((ids, reprova), (["E1.3"], None))
        self.assertIn("- E1.3 · outras delegações", texto.split("\n"))

    def test_etapa_nova_do_destino_continua_reprovando(self):
        """A1: a E1.4 é do node-backend, o destino; fica fora da completação e o corte reprova como antes."""
        texto, ids, _ = completar()
        self.assertNotIn("E1.4", ids)
        self.assertTrue(any('"E1.4"' in linha and "etapa do papel do destino fora do Entregar" in linha for linha in corte(texto)))

    def test_id_citado_fora_do_entregar_nao_completa(self):
        """A2: o id citado em qualquer lugar do brief não entra, um caso por seção."""
        casos = {"cabeçalho": ("Cobre: E1.1\n", "Cobre: E1.1\nEtapa: depois da E1.3\n"),
                 "objetivo": ("Fazer o recurso.\n", "Fazer o recurso, sem a E1.3.\n"),
                 "ler": ("## Pronto quando\n", "## Ler\n- o parecer x/E1.3\n\n## Pronto quando\n"),
                 "decisões": ("## Pronto quando\n", "## Decisões e restrições\n- a E1.3 decide\n\n## Pronto quando\n"),
                 "aspas": ("Fazer o recurso.\n", 'Fazer o recurso "E1.3".\n'),
                 "pq": ("rc=0\n", "rc=0\n- PQ-2 (cmd): `grep E1.3 x` · espera: rc=0\n")}
        for secao, (de, para) in casos.items():
            with self.subTest(secao=secao):
                self.assertIn(de, BRIEF)
                self.assertEqual(completar(BRIEF.replace(de, para, 1))[1], [])

    def test_completar_so_acrescenta(self):
        """A3: o brief antigo é o novo sem as linhas acrescentadas, linha a linha (Entregar, marca de corte e cabeçalho intactos)."""
        texto, _, _ = completar()
        novo, antigo = texto.split("\n"), BRIEF.split("\n")
        k = novo.index("- E1.3 · outras delegações")
        self.assertEqual(novo[:k] + novo[k + 1:], antigo)
        self.assertEqual(novo[k - 1], "- Retira do escopo original: nada.")

    def test_titulo_parecido_nao_completa(self):
        """A3 e L6: só o título exato do `brief gerar`; parecido, sem `R-BRIEF` ou fora de linha própria não completa."""
        for titulo in ("## Fora do escopo", fc.TITULO_DO_FORA + " ", trocar(fc.TITULO_DO_FORA, "; R-BRIEF", ""),
                       "## Fora do escopo  (outras etapas do pedido, sem a marca; R-BRIEF)", "nota: " + fc.TITULO_DO_FORA):
            with self.subTest(titulo=titulo):
                brief = trocar(BRIEF, fc.TITULO_DO_FORA, titulo)
                self.assertEqual(completar(brief), (brief, [], None))

    def test_id_com_digito_unicode_nao_completa(self):
        """A5: `E1.٣` não é etapa nem citação; paridade das quatro formas de id da ferramenta."""
        pedido = trocar(PEDIDO, "- E1.3 (qa-engineer)", "- E1.\u0663 (qa-engineer)")
        self.assertNotIn("E1.\u0663", fc.ler_pedido_brief(pedido)["etapas"])
        self.assertEqual(completar(pedido=pedido)[1], [])
        for forma, unicode, ascii_ in ((fc.ETAPA_DO_PEDIDO.search, "E1.\u0663 (qa): x E\u0661.2 (qa): x", "E1.3 (qa): x"),
                                       (fc.re.compile(fc.ID_INTEIRO).search, "x E1.\u0663 E\u0661.2", "x E1.3"),
                                       (fc.ID_CITADO.fullmatch, "E\u0661.2", "E1.3"), (fc.CITACAO.search, "(E1.\u0663) (E\u0661.2)", "(E1.3)")):
            with self.subTest(forma=forma):
                self.assertIsNone(forma(unicode))
                self.assertIsNotNone(forma(ascii_))

    # S2: `conferir_corte` do brief (Fora E1.2, E1.3) contra o pedido com `- E1.٤ (<papel do destino>): x`, com o destino nesse papel
    def test_etapa_com_digito_unicode_do_destino_reprova(self):
        """S2 da segurança (v049): `- E1.٤ (node-backend): x` não é etapa (S5), mas o corte reprova como na base, que a lia como
        etapa do destino fora do Entregar; com o id ASCII, o pedido não reprova por isso."""
        pedido = trocar(PEDIDO, "- E1.4 (node-backend): outra do destino.\n", "- E1.\u0664 (node-backend): x\n")
        brief = trocar(BRIEF, "- E1.2 · outras delegações", "- E1.2, E1.3 · outras delegações")
        self.assertNotIn("E1.\u0664", fc.ler_pedido_brief(pedido)["etapas"])
        self.assertTrue(any("E1.\u0664" in linha and "dígito não ASCII" in linha for linha in corte(brief, pedido)))
        self.assertFalse(any("dígito não ASCII" in linha for linha in corte(brief)))
        so_unicode = "# Pedido P\n\n## Etapas\n- E1.\u0664 (node-backend): x\n"  # nenhum id ASCII: não vira "não verificável"
        self.assertEqual(corte(brief, so_unicode), ['corte: "E1.\u0664" (id de etapa com dígito não ASCII; escreva o id com 0-9) (R-BRIEF)'])
        sem_ids = fc.ler_pedido_brief("# Pedido P\n\n## Etapas\n- nada\n")
        self.assertEqual(fc.conferir_corte(fc.secoes_por(brief, fc.CABECALHO_BRIEF), sem_ids, DESTINO, "E1.1"),
                         [("corte: não verificável (pedido sem IDs)", False)])

    def test_item_de_escopo_com_digito_unicode_nao_sobrescreve(self):
        """A1 do review (v049): o item `E٣.` não sobrescreve o item real `E3.` do `## Escopo` e reprova no corte."""
        pedido = trocar(PEDIDO, "- E1. Fazer o recurso X\n", "- E1. Fazer o recurso X\n- E3. Real\n- E\u0663. Falso\n")
        lido = fc.ler_pedido_brief(pedido)
        self.assertEqual(lido["escopo"][3], "E3. Real")
        self.assertEqual(lido["nao_ascii"], ["E\u0663."])
        self.assertTrue(any("E\u0663." in linha and "dígito não ASCII" in linha for linha in corte(BRIEF, pedido)))

    def test_completar_respeita_teto(self):
        """A6: acima de `IDS_POR_LINHA_DO_FORA` × 15 ids, ou do `TETO_DO_BRIEF` no texto completado, reprova sem completar; 5 mil
        etapas em menos de 2 s."""
        pedido = trocar(PEDIDO, "## Etapas arquivadas", "".join(f"- E2.{n} (qa-engineer): x.\n" for n in range(1, 5001))
                                + "\n## Etapas arquivadas")
        inicio = time.monotonic()
        texto, ids, reprova = completar(pedido=pedido)
        self.assertLess(time.monotonic() - inicio, 2)
        self.assertEqual((texto, ids), (BRIEF, []))
        self.assertIn("A6", reprova)
        cheio = BRIEF + "x" * (fc.TETO_DO_BRIEF - len(BRIEF.encode()) - 5)
        texto, ids, reprova = completar(cheio)
        self.assertEqual((texto, ids), (cheio, []))
        self.assertIn(str(fc.TETO_DO_BRIEF), reprova)

    def test_item_novo_de_escopo_continua_reprovando(self):
        """A0: o item `E2` de `## Escopo` sem etapa não entra; o corte o reprova como antes."""
        pedido = trocar(PEDIDO, "- E1. Fazer o recurso X\n", "- E1. Fazer o recurso X\n- E2. Outro recurso\n")
        texto, ids, _ = completar(pedido=pedido)
        self.assertNotIn("E2", ids)
        self.assertTrue(any('"E2"' in linha for linha in corte(texto, pedido)))

    def test_arquivada_nao_completa(self):
        """A0: a etapa arquivada (E1.5) não entra."""
        self.assertNotIn("E1.5", completar()[1])

    def test_junta_delegacoes_continua(self):
        """A0: a etapa nova citada só no Entregar não entra no Fora, e a junção de delegações reprova."""
        brief = trocar(BRIEF, "- a função f (E1.1)\n", "- a função f (E1.1)\n- o teste (E1.3)\n")
        texto, ids, _ = completar(brief)
        self.assertEqual(ids, [])
        self.assertTrue(any("junta delegações" in linha for linha in corte(texto)))


class Pasta(unittest.TestCase):
    """Um `docs/` sintético com o pedido `selopar` e um brief, para o selo do hook e a escrita do pedido."""

    def setUp(self):
        self.raiz = Path(os.path.realpath(tempfile.mkdtemp(prefix="forge-selo-paralelo-")))
        self.addCleanup(cobre.harness.shutil.rmtree, self.raiz, True)
        (self.raiz / "docs/briefs").mkdir(parents=True)
        (self.raiz / "docs/pedidos").mkdir()
        self.pedido = self.raiz / "docs/pedidos/selopar.md"
        self.pedido.write_text(PEDIDO, encoding="utf-8")
        self.brief = self.raiz / "docs/briefs/selopar-node-backend-1.md"

    def selar_com(self, arq, conteudo):
        """Grava `conteudo` em `arq` e a linha de selo dele no Histórico."""
        arq.write_bytes(conteudo)
        fc.gravar_no_historico(self.pedido, f"brief selado docs/briefs/{arq.name} {hashlib.sha256(conteudo).hexdigest()}")


class SeloDoHook(Pasta):
    """A7 e A8: o `selo_do_brief`, que o hook `agentes` chama antes de todo disparo."""

    def test_brief_mudado_depois_do_selo_barra(self):
        self.selar_com(self.brief, BRIEF.encode())
        self.assertIsNone(fc.selo_do_brief(self.brief))
        self.brief.write_text(BRIEF + "\n", encoding="utf-8")
        self.assertIn("mudou depois do selo", fc.selo_do_brief(self.brief))

    def test_conteudo_de_outro_brief_selado_barra(self):
        outro = self.raiz / "docs/briefs/selopar-node-backend-2.md"
        self.selar_com(self.brief, BRIEF.encode())
        self.selar_com(outro, (BRIEF + "outro\n").encode())
        self.brief.write_bytes(outro.read_bytes())
        self.assertIsNotNone(fc.selo_do_brief(self.brief))

    def test_selo_antigo_do_mesmo_nome_barra(self):
        """A8: com dois selos do mesmo nome, só o último vale; o conteúdo antigo posto de volta barra."""
        antigo = BRIEF.encode()
        self.selar_com(self.brief, antigo)
        self.selar_com(self.brief, (BRIEF + "novo\n").encode())
        self.assertIsNone(fc.selo_do_brief(self.brief))
        self.brief.write_bytes(antigo)
        self.assertIn("mudou depois do selo", fc.selo_do_brief(self.brief))

    def test_selo_antigo_nao_conta_na_entrega(self):
        """A3 da segurança (v049): o conteúdo do selo antigo, posto de volta, não conta como selado para a entrega."""
        antigo, novo = BRIEF.encode(), (BRIEF + "novo\n").encode()
        self.selar_com(self.brief, antigo)
        self.selar_com(self.brief, novo)
        selados = lambda: [sha for _, _, sha in fc.briefs_selados(self.raiz, self.pedido, self.pedido.read_text(encoding="utf-8"))]
        self.assertEqual(selados(), [hashlib.sha256(novo).hexdigest()])
        self.brief.write_bytes(antigo)
        self.assertEqual(selados(), [])


ESCRITOR = r"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(sys.argv[1]).parents[1] / "tests"))
from apoio_carregar import carregar
fc = carregar("forge_check_escritor", sys.argv[1])
for n in range(int(sys.argv[4])):
    linhas, rc = fc.cmd_anotar(sys.argv[2], sys.argv[3], "historico", f"linha {n} do anotar")
    assert rc == 0, linhas
"""


class EscritaDoPedido(Pasta):
    """A11, A12 (a) e L5: todo escritor da ferramenta grava o pedido sob a trava da pasta, por temporário e troca."""

    def test_escrita_do_pedido_troca_o_arquivo(self):
        """A12 (a): o `gravar_no_historico` e o `anotar` trocam o arquivo (inode novo), com o mesmo modo; nunca o truncam no lugar."""
        os.chmod(self.pedido, 0o640)
        for gravar in (lambda: fc.gravar_no_historico(self.pedido, "uma linha"),
                       lambda: fc.cmd_anotar(self.raiz, "selopar", "historico", "outra linha")):
            antes = os.stat(self.pedido).st_ino
            gravar()
            self.assertNotEqual(os.stat(self.pedido).st_ino, antes)
            self.assertEqual(os.stat(self.pedido).st_mode & 0o777, 0o640)
        texto = self.pedido.read_text(encoding="utf-8")
        self.assertIn(": uma linha", texto)
        self.assertIn(": outra linha", texto)

    def test_regravar_que_falha_nao_deixa_temporario(self):
        """A2 do review (v049): a escrita ou a troca que falha (disco cheio) propaga o erro, não muda o pedido e apaga o temporário."""
        falhas = {"escrita": ("\ud800", mock.patch.object(fc.os, "fstat", wraps=os.fstat)),
                  "troca": ("novo", mock.patch.object(fc.os, "replace", side_effect=OSError(28, "No space left on device")))}
        for falha, (texto, trava) in falhas.items():
            with self.subTest(falha=falha), trava, self.assertRaises((OSError, UnicodeEncodeError)):
                fc.regravar_arquivo(self.pedido, texto)
            self.assertEqual(self.pedido.read_text(encoding="utf-8"), PEDIDO)
            self.assertEqual(sorted(p.name for p in self.pedido.parent.iterdir()), ["selopar.md"])

    def test_anotar_de_pedido_ausente_recusa(self):
        """O `anotar` de pedido que não existe recusa com rc 2, sem trava e sem gravar nada."""
        linhas, rc = fc.cmd_anotar(self.raiz, "nao-existe", "historico", "linha")
        self.assertEqual(rc, 2, linhas)
        self.assertEqual(self.pedido.read_text(encoding="utf-8"), PEDIDO)

    def test_anotar_nao_perde_selo_concorrente(self):
        """A11 (S2): um selo gravado entre a leitura e a escrita do `anotar` fica no Histórico, ao lado da linha do anotar."""
        selo = f"brief selado docs/briefs/{self.brief.name} {'a' * 64}"
        regravar, outro = fc.regravar_arquivo, threading.Thread(target=fc.gravar_no_historico, args=(self.pedido, selo))

        def regravar_com_selo_no_meio(arq, texto):
            if not outro.is_alive() and outro.ident is None:
                outro.start()
                outro.join(1.5)  # sem a trava, o selo é gravado aqui, antes da escrita do anotar
            return regravar(arq, texto)
        with mock.patch.object(fc, "regravar_arquivo", regravar_com_selo_no_meio):
            linhas, rc = fc.cmd_anotar(self.raiz, "selopar", "historico", "linha do anotar")
        outro.join(10)
        self.assertEqual(rc, 0, linhas)
        texto = self.pedido.read_text(encoding="utf-8")
        self.assertIn(": linha do anotar", texto)
        self.assertIn(selo, texto)

    def test_hook_durante_anotar_nao_barra(self):
        """L5 (S6): o selo do hook lido em laço durante 60 `anotar` de outro processo, sobre um pedido de 3 mil etapas: 0 falhas."""
        etapas = "".join(f"- E2.{n} (qa-engineer): {'x' * 150}.\n" for n in range(1, 3001))
        self.pedido.write_text(trocar(PEDIDO, "## Etapas arquivadas", etapas + "\n## Etapas arquivadas"), encoding="utf-8")
        self.selar_com(self.brief, BRIEF.encode())
        escritor = subprocess.Popen([sys.executable, "-I", "-c", ESCRITOR, str(cobre.harness.FORGE_CHECK), str(self.raiz), "selopar", "60"],
                                    env={"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.raiz), "LANG": "C.UTF-8"},
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        falhas, leituras = [], 0
        while escritor.poll() is None and leituras < 200:
            motivo = fc.selo_do_brief(self.brief)
            leituras += 1
            if motivo:
                falhas.append(motivo)
        saida = escritor.communicate(timeout=120)[0].decode()
        self.assertEqual(escritor.returncode, 0, saida)
        self.assertGreater(leituras, 0)
        self.assertEqual(falhas, [])


class Selo(cobre.Base):
    """O `brief selar` de ponta a ponta, no repositório local do `test_selo_confere_cobre` (destino node-backend, Cobre E1.1)."""

    def acrescentar(self, linha=ETAPA_QA, depois=DEPOIS_DA_E1_3):
        texto = self.pedido()
        self.assertIn(depois, texto)
        self.gravar("docs/pedidos/exemplo.md", texto.replace(depois, depois + linha, 1))

    def selos_de(self, arq):
        return [sha for rel, sha in self.selos() if rel == f"docs/briefs/{arq.name}"]

    def selar_injetado(self, acao, arq):
        pedido = self.proj / "docs/pedidos/exemplo.md"
        r = subprocess.run([sys.executable, "-I", "-c", INJETOR, str(cobre.harness.FORGE_CHECK), acao, str(arq), str(pedido),
                            "--raiz", str(self.proj), "brief", "selar", "--arquivo", f"docs/briefs/{arq.name}", "--pedido", "exemplo"],
                           capture_output=True, text=True, env=self.env, timeout=300)
        return r.returncode, r.stdout + r.stderr

    def test_etapa_nova_de_outro_papel_completa_e_sela(self):
        """L2: o pedido ganha E1.4 (qa-engineer) depois do `gerar`; o selo completa o Fora, sela o texto completado e o hook o aceita."""
        arq = self.brief_da()
        self.acrescentar()
        saida = self.assert_selado(arq)
        self.assertIn("corrigido: Fora do escopo +1 etapas acrescentadas ao pedido depois do brief (E1.4)", saida)
        self.assertIn("- E1.4 · outras delegações", arq.read_text(encoding="utf-8").split("\n"))
        self.assertEqual(self.selos_de(arq), [hashlib.sha256(arq.read_bytes()).hexdigest()])
        self.assertIsNone(fc.selo_do_brief(arq))

    def test_reselar_em_dia_nao_regrava(self):
        """L3: o segundo selo do brief em dia diz `já gravado`, não muda o arquivo nem o Histórico."""
        arq = self.brief_da()
        self.acrescentar()
        self.assert_selado(arq)
        dados, pedido = arq.read_bytes(), self.pedido()
        self.assertIn("selo: já gravado", self.assert_selado(arq))
        self.assertEqual((arq.read_bytes(), self.pedido()), (dados, pedido))

    def test_brief_vencido_nao_muda_com_etapa_nova(self):
        """A4: a completação fica fora do `corrigir_derivados`; o aviso do hook não muda quando o pedido ganha etapa."""
        arq = self.brief_da()
        self.assert_selado(arq)
        antes = fc.brief_vencido(self.proj, arq, arq.read_bytes())
        self.acrescentar()
        self.assertEqual(fc.brief_vencido(self.proj, arq, arq.read_bytes()), antes)

    def test_selo_acima_do_teto_reprova_sem_regravar(self):
        """A6: acima do teto de etapas acrescentadas, o selo reprova e o brief não muda."""
        arq = self.brief_da()
        dados = arq.read_bytes()
        self.acrescentar("".join(f"- E2.{n} (qa-engineer): x.\n" for n in range(1, fc.TETO_DA_COMPLETACAO + 2)))
        self.assert_reprovado(arq, "A6")
        self.assertEqual(arq.read_bytes(), dados)

    def test_brief_sem_o_titulo_gerado_continua_reprovando(self):
        """L6: brief sem o título gerado do Fora segue reprovando a etapa nova por corte."""
        arq = self.brief_da(trocas=[(fc.TITULO_DO_FORA, "## Fora do escopo")])
        self.acrescentar()
        self.assert_reprovado(arq, '"E1.4"', "etapa sem menção")

    def test_brief_sem_selar_so_le_e_reprova(self):
        """L7: o `forge-check brief` (sem selar) não completa: reprova a etapa nova e não muda o arquivo."""
        arq = self.brief_da()
        dados = arq.read_bytes()
        self.acrescentar()
        rc, saida = self.rodar("brief", str(arq), "--pedido", "exemplo")
        self.assertEqual(rc, 1, saida)
        self.assertIn('"E1.4" (etapa sem menção)', saida)
        self.assertEqual(arq.read_bytes(), dados)

    def test_cobre_apagado_do_pedido_reprova(self):
        """A10: a etapa do Cobre some do `## Etapas` entre o `gerar` e o selo; a completação não a conserta."""
        arq = self.brief_da()
        self.gravar("docs/pedidos/exemplo.md", trocar(self.pedido(), "- E1.1 (node-backend): implementação do recurso X.\n", ""))
        self.assert_reprovado(arq, "E1.1")

    def test_etapa_do_entregar_muda_de_papel_reprova(self):
        arq = self.brief_da()
        self.gravar("docs/pedidos/exemplo.md", trocar(self.pedido(), "- E1.1 (node-backend)", "- E1.1 (qa-engineer)"))
        self.assert_reprovado(arq, "E1.1")

    def test_arquivada_citada_continua_valendo(self):
        """A10 e L4: a E1.2, citada no Fora, é arquivada entre o `gerar` e o selo; o brief sela."""
        arq = self.brief_da()
        texto = trocar(self.pedido(), "- E1.2 (tech-lead): review do recurso X.\n", "")
        self.gravar("docs/pedidos/exemplo.md", trocar(texto, "## Decisões", "## Etapas arquivadas\n- E1.2 (tech-lead)\n\n## Decisões", 1))
        self.assert_selado(arq)

    def test_brief_mudado_durante_o_selo_nao_sela(self):
        """A9: o brief muda entre a avaliação e a gravação; o selo relê sob a trava e não grava."""
        arq = self.brief_da()
        rc, saida = self.selar_injetado("brief", arq)
        self.assertEqual(rc, 1, saida)
        self.assertIn("selo: o brief mudou durante o selo", saida)
        self.assertIn("resultado: reprovado (sem selo)", saida)
        self.assertEqual(self.selos_de(arq), [])

    def test_dois_selos_do_mesmo_brief_um_so_grava(self):
        arq = self.brief_da()
        comando = [sys.executable, "-I", str(cobre.harness.FORGE_CHECK), "--raiz", str(self.proj), "brief", "selar", "--arquivo",
                   f"docs/briefs/{arq.name}", "--pedido", "exemplo"]
        dois = [subprocess.Popen(comando, env=self.env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT) for _ in range(2)]
        saidas = [p.communicate(timeout=300)[0].decode() for p in dois]
        self.assertEqual([p.returncode for p in dois], [0, 0], saidas)
        self.assertEqual(len(self.selos_de(arq)), 1, saidas)

    def test_pedido_truncado_nao_sela(self):
        """A12 (b): a primeira leitura é um prefixo sem a E1.4 do destino; o selo relê sob a trava e reprova."""
        arq = self.brief_da()
        self.acrescentar("- E1.4 (node-backend): outra do destino.\n")
        rc, saida = self.selar_injetado("truncado", arq)
        self.assertEqual(rc, 1, saida)
        self.assertIn("o pedido mudou durante o selo", saida)
        self.assertEqual(self.selos_de(arq), [])

    def test_pedido_mudou_entre_as_leituras_reprova(self):
        """A12 (b): uma decisão gravada entre a avaliação e a gravação reprova; uma linha a mais no Histórico (outro selo) não."""
        arq = self.brief_da()
        rc, saida = self.selar_injetado("decisao", arq)
        self.assertEqual(rc, 1, saida)
        self.assertIn("o pedido mudou durante o selo; sele de novo", saida)
        self.assertEqual(self.selos_de(arq), [])
        rc, saida = self.selar_injetado("historico", arq)
        self.assertEqual(rc, 0, saida)
        self.assertEqual(len(self.selos_de(arq)), 1, saida)

    # S1: `brief selar` com `gravar_no_historico(arq, "DECISÃO DO DONO: nova regra sem conferência")` injetado antes da gravação (INJETOR do teste)
    def test_decisao_no_historico_durante_o_selo_reprova(self):
        """S1 da segurança (v049): uma DECISÃO DO DONO gravada no `## Histórico` entre a avaliação e a gravação reprova; sem o
        `## Histórico` na releitura também, e a nota nova fora do Histórico, sem decisão."""
        arq, pedido = self.brief_da(), self.pedido()
        for acao in ("dec_hist", "sem_hist", "nota"):
            with self.subTest(acao=acao):
                self.gravar("docs/pedidos/exemplo.md", pedido)
                rc, saida = self.selar_injetado(acao, arq)
                self.assertEqual(rc, 1, saida)
                self.assertIn("o pedido mudou durante o selo", saida)
                self.assertEqual(self.selos_de(arq), [])

    def test_dois_briefs_em_paralelo_com_etapa_entre_os_gerar(self):
        """L1: dois briefs de etapas diferentes, com uma etapa acrescentada entre os dois `gerar`, selados em processos paralelos:
        os dois saem selados e o Histórico tem as duas linhas."""
        primeiro = self.brief_da()
        self.acrescentar()
        segundo = self.proj / "docs/briefs/exemplo-node-backend-9.md"
        segundo.write_text(trocar(primeiro.read_text(encoding="utf-8"), "Fazer X (E1).", "Fazer X (E1), segunda via."), encoding="utf-8")
        comandos = [[sys.executable, "-I", str(cobre.harness.FORGE_CHECK), "--raiz", str(self.proj), "brief", "selar", "--arquivo",
                     f"docs/briefs/{arq.name}", "--pedido", "exemplo"] for arq in (primeiro, segundo)]
        dois = [subprocess.Popen(c, env=self.env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT) for c in comandos]
        saidas = [p.communicate(timeout=300)[0].decode() for p in dois]
        self.assertEqual([p.returncode for p in dois], [0, 0], saidas)
        for arq in (primeiro, segundo):
            self.assertEqual(self.selos_de(arq), [hashlib.sha256(arq.read_bytes()).hexdigest()], saidas)


if __name__ == "__main__":
    unittest.main()
