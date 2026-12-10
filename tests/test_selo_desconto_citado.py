"""I-234 (v049 E1.1291), testes antes do código do PR-1 do desenho E1.1285: o `brief selar` com `Volta-de:` e `--ref` não aplica as
travas EJ 84, 88 e 89 ao que vem da linha de sonda (entrada e espera) ou do achado copiada do parecer conferido do pedido, e as
aplica a todo o resto. Condições do parecer prévio E1.1287: X1 (só o último `parecer conferido` de cada arquivo conta: o parecer
editado depois dele, ou fora dele, segue recusado) e C-B (o texto lido guarda o que vem antes da 1.ª seção e depois de cabeçalho
repetido). Os testes que dependem do PR-1 levam `expectedFailure`; o PR-1 tira a marca. Repositório git temporário, sem rede."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_volta_por_delta as vv2  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

PARECER = ("---\ntipo: revisao-seguranca\ncontrato: 1\npedido: pedido-sintetico\nbranch: melhoria/x\ncommit: SHA7\nparecer: reprovado\n"
           "revisor: forge:security-engineer\ndata: 2026-12-01\n---\n# Parecer\n")
A1 = "## Achados\n- A1 (bloqueante) src/app.txt:3 · a função perde o erro de domínio\n"
ENTRA = " · entra (recomendado junto na volta, ordem do dono)"
VOCABULARIO = 'vocabulário: etapa "zzz" não existe'


class Casos:
    """Os casos de um gatilho; a subclasse traz CORPO (o parecer), MENSAGEM (a trava), EDITA (de, para) e a LINHA copiada."""
    CORPO = MENSAGEM = EDITA = None

    def setUp(self):
        super().setUp()
        self.registrar(self.CORPO)
        self.texto = self.gerado()
        self.linha = next(l for l in self.texto.splitlines() if self.eh_a_linha(l))

    def registrar(self, corpo):
        """Grava o parecer e o dá por `parecer conferido` no Histórico do pedido (o P que o `pr` registra)."""
        self.commitar({"docs/security/s1.md": PARECER.replace("SHA7", self.c1[:7]) + corpo}, "parecer de segurança")
        vv2.no_historico(self.pedido, f"- 2026-12-01 16:00: parecer conferido {self.head()}\n")

    def gerado(self):
        rc, saida = self.gerar()
        self.assertEqual(rc, 0, saida)
        return self.preenchido(saida)

    def recusado(self, texto, *extra, ref="melhoria/x"):
        rc, saida = self.conferir(texto, *extra, ref=ref)
        self.assertEqual(rc, 1, saida)
        self.assertIn(self.MENSAGEM, saida)

    @unittest.expectedFailure  # I-234 PR-1: vermelho na develop e8136320, a trava recusa a linha conferida
    def test_linha_copiada_do_parecer_conferido_sela(self):
        rc, saida = self.conferir(self.texto)
        self.assertNotIn(self.MENSAGEM, saida)
        self.assertEqual(rc, 0, saida)

    def test_linha_com_texto_alterado_segue_recusada(self):  # X2/X3: a tupla é exata, a espera conta
        self.recusado(self.texto.replace(self.linha, self.alterada(self.linha)))

    def test_gatilho_fora_da_linha_copiada_segue_recusado(self):  # X3: a continuação não é linha de sonda
        self.recusado(self.texto.replace(self.linha, self.linha + "\n" + self.gatilho))

    def test_sem_ref_segue_recusado(self):  # X6: sem `--ref` nada é descontado
        self.recusado(self.texto, ref=None)

    def test_parecer_editado_depois_do_conferido_segue_recusado(self):  # X1/C-A: o último `parecer conferido` do arquivo é o que vale
        de, para = self.EDITA
        self.commitar({"docs/security/s1.md": PARECER.replace("SHA7", self.c1[:7]) + self.CORPO.replace(de, para)}, "parecer editado")
        self.recusado(self.gerado())

    def test_parecer_nao_conferido_segue_recusado(self):  # X1/C-A: parecer da ponta que nenhum `parecer conferido` do Histórico cobre
        texto = vv2.Path(self.pedido).read_text(encoding="utf-8")
        vv2.Path(self.pedido).write_text("\n".join(l for l in texto.split("\n") if "parecer conferido" not in l), encoding="utf-8")
        self.recusado(self.texto)

    def test_parecer_de_outro_pedido_segue_recusado(self):  # X7: o `--parecer` de outro pedido não é descontado
        outro = PARECER.replace("pedido: pedido-sintetico", "pedido: outro-pedido").replace("SHA7", self.c1[:7]) + self.CORPO
        self.commitar({"docs/security/outro.md": outro}, "parecer de outro pedido")
        rc, saida = self.conferir(self.texto, "--parecer", "docs/security/outro.md")
        self.assertEqual(rc, 1, saida)
        self.assertIn(self.MENSAGEM, saida)

    def test_cabecalho_repetido_e_texto_antes_da_1a_secao_seguem_lidos(self):  # C-B: o texto lido não é remontado das seções
        antes = self.texto.replace("\n## ", "\n- nota: rode `--etapa zzz`\n\n## ", 1)
        depois = self.texto + "\n## Entregar\n- rode `--etapa zzz`\n"
        for nome, texto in {"antes da 1.ª seção": antes, "cabeçalho repetido": depois}.items():
            with self.subTest(nome):
                rc, saida = self.conferir(texto)
                self.assertEqual(rc, 1, saida)
                self.assertIn(VOCABULARIO, saida)


class SondaComPastaComumEmTmp(Casos, vv2.BriefDeVolta):  # EJ 88, o caso real do I-234: `/tmp/h`
    CORPO = A1 + "\n## Sondas\n- S1 · `ls /tmp/h` · espera: pasta vazia · obtido: pasta vazia\n"
    MENSAGEM = "pasta comum aos agentes em paralelo; ponha o id do pedido no nome (EJ 88)"
    EDITA = ("pasta vazia · obtido", "pasta cheia · obtido")
    gatilho = "- rode `ls /tmp/h`"

    def eh_a_linha(self, l):
        return l.startswith("- (sonda revisao-seguranca ")

    def alterada(self, l):
        return l.replace("pasta vazia", "pasta cheia", 1)


class SondaComCommitDoHead(Casos, vv2.BriefDeVolta):  # EJ 84: `commit:` tirado de `rev-parse HEAD`
    CORPO = A1 + "\n## Sondas\n- S1 · grave `commit: $(git rev-parse HEAD)` no parecer · espera: sha de 40 · obtido: sha de 40\n"
    MENSAGEM = "`commit:` tirado de `rev-parse HEAD`; grave o sha revisado, que o brief cita (EJ 84)"
    EDITA = ("sha de 40 · obtido", "sha de 7 · obtido")
    gatilho = "- grave `commit: $(git rev-parse HEAD)` no parecer"

    def eh_a_linha(self, l):
        return l.startswith("- (sonda revisao-seguranca ")

    def alterada(self, l):
        return l.replace("sha de 40", "sha de 7", 1)


class AchadoRecomendadoCondicional(Casos, vv2.BriefDeVolta):  # EJ 89: "recomendado se couber" no texto do achado do parecer
    CORPO = A1 + "- A2 (recomendado) src/app.txt:7 · renomear a variável, recomendado se couber\n"
    MENSAGEM = "recomendado condicional no Entregar"
    EDITA = ("variável", "função")
    gatilho = "- inclua o recomendado se couber"

    def gerado(self):
        rc, saida = self.gerar()
        self.assertEqual(rc, 0, saida)
        return self.preenchido(saida.replace(" · PREENCHER: entra ou corta", ENTRA))

    def eh_a_linha(self, l):
        return l.startswith("- (revisao-seguranca ") and " A2) " in l

    def alterada(self, l):
        return l.replace("variável", "função", 1)


class ControleSemGatilho(vv2.BriefDeVolta):  # controle verde na develop: a mesma volta, sem gatilho, sela
    def test_volta_com_sonda_sem_gatilho_sela(self):
        corpo = PARECER.replace("SHA7", self.c1[:7]) + A1 + "\n## Sondas\n- S1 · `ls src` · espera: app.txt · obtido: app.txt\n"
        self.commitar({"docs/security/s1.md": corpo}, "parecer de segurança")
        vv2.no_historico(self.pedido, f"- 2026-12-01 16:00: parecer conferido {self.head()}\n")
        rc, saida = self.gerar()
        self.assertEqual(rc, 0, saida)
        rc, saida = self.conferir(self.preenchido(saida))
        self.assertEqual(rc, 0, saida)


for _classe in (SondaComPastaComumEmTmp, SondaComCommitDoHead, AchadoRecomendadoCondicional, ControleSemGatilho):
    for _nome in [n for n in dir(vv2.BriefDeVolta) if n.startswith("test_")]:  # os testes herdados já rodam no módulo deles
        setattr(_classe, _nome, None)


if __name__ == "__main__":
    unittest.main()
