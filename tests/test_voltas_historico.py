"""VOLTAS-NAO-MEDIDO-NO-V049 (v049 E1.950): `forge-check voltas` mede as voltas do pedido pelos briefs de volta selados e provados no
`## Histórico` (linha `voltas: <p> historico: ...`), sem trocar dado ausente por zero e sem contar volta em dobro com a leitura por cartão."""
import hashlib
import importlib.machinery
import importlib.util
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_voltas import HISTORICO, Raiz, SemQueda  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
SHA = "abc1234"
QUADRO_V049 = ("| Data/hora | Cartão | De | Para | Motivo |\n|---|---|---|---|---|\n"
               "| 2026-12-05T10:00:00-03:00 | VOLTAS-NAO-MEDIDO-NO-V049 | — | Pronto para fazer | v049 |\n")


def carregar(nome, arquivo):
    carregador = importlib.machinery.SourceFileLoader(nome, str(RAIZ / "bin" / arquivo))
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader(carregador.name, carregador))
    carregador.exec_module(modulo)
    return modulo


def brief(volta=True, entregar="", cabecalho_extra="", corpo_extra=""):
    volta_de = f"Volta-de: docs/briefs/anterior.md sha256 {'0' * 64}\n" if volta else ""
    return (f"Agente destino: forge:tech-lead\nPedido: v049\nTipo: {'volta' if volta else 'codigo'}\n{cabecalho_extra}{volta_de}\n"
            f"## Objetivo\nx\n{corpo_extra}\n## Entregar (volta 1)\n- Escopo da entrega original.\n{entregar}\n## Relatório\nx\n")


class Historico(SemQueda, Raiz):
    def selar(self, nome, texto, sha=None, gravar=True):
        if gravar:
            self.gravar(f"docs/briefs/{nome}", texto)
        sha = sha or hashlib.sha256(texto.encode("utf-8")).hexdigest()
        return f"- 2026-12-05 10:00: brief selado docs/briefs/{nome} {sha}\n"

    def pedido(self, selos, nome="v049", antes=""):
        self.gravar(f"docs/pedidos/{nome}.md", f"# p\n\n## Etapas\n{antes}\n## Histórico\n- 2026-12-05 09:00: aberto\n" + "".join(selos))

    def medir(self, pedido="v049"):
        cod, linhas, erro = self.rodar("voltas", "--pedido", pedido)
        self.assertEqual(cod, 0, erro)
        return [l for l in linhas if " historico: " in l], linhas[-1]

    def test_ataque1_mede_o_pedido_sem_cartao_com_o_nome_dele(self):
        self.gravar("docs/kanban/historico.md", QUADRO_V049)
        self.pedido([self.selar("v049-tech-lead-1.md", brief(volta=False)),
                     self.selar("v049-tech-lead-2.md", brief(entregar=f"- (review {SHA} A1) x\n- (qa {SHA} A1) y\n")),
                     self.selar("v049-tech-lead-3.md", brief(entregar=f"- (revisao-seguranca {SHA} A1) z\n"))])
        historico, total = self.medir()
        self.assertEqual(historico, ["voltas: v049 historico: voltas=2 review=1 qa=1 seguranca=1 devops=0 sem-origem=0 ci=nao-medido "
                                     "selos=3 sem-prova=0"])
        self.assertEqual(total, "voltas: total: pedidos=1 voltas=2 minutos=nao-medido historico=1")

    def test_ataque1_sonda_e_incluido_e_devops_contam_a_origem(self):
        self.pedido([self.selar("a.md", brief(entregar=f"- (sonda review {SHA} S1) grave\n- (incluído revisao-devops {SHA} R1 de x) y\n"))])
        self.assertEqual(self.medir()[0], ["voltas: v049 historico: voltas=1 review=1 qa=0 seguranca=0 devops=1 sem-origem=0 "
                                           "ci=nao-medido selos=1 sem-prova=0"])

    def test_ataque2_texto_livre_e_selo_fora_do_historico_nunca_contam(self):
        livre = ("- 2026-12-01 10:00: tech-lead: E1.24 review do PR 1161 REPROVADO; Volta ao autor espera o QA\n"
                 f"- 2026-12-01 10:05: parecer conferido {'a' * 40} (review do PR 1161, reprovado no head 300ad7e8)\n"
                 "- 2026-12-01 10:10: Jarvis: volta 2 ao autor (E1.60)\n"
                 "- 2026-12-01 10:20: brief 231 é a volta 1 do PR 1217, gerada por brief gerar --volta\n"
                 "- 2026-12-01 10:30: DEVOLVIDA: não era isso\n- 2026-12-01 10:40: devolvido às ideias\n"
                 f"- 2026-12-01 10:50 2026-12-01 10:51: brief selado docs/briefs/b.md {'b' * 64}\n"
                 f"- brief selado docs/briefs/b.md {'b' * 64}\n")
        self.pedido([livre], antes=self.selar("b.md", brief(entregar=f"- (review {SHA} A1) x\n")))
        historico, total = self.medir()
        self.assertEqual(historico, [])
        self.assertEqual(total, "voltas: total: pedidos=0 voltas=nao-medido minutos=nao-medido nao-medidos=1")

    def test_ataque3_selado_sem_prova_sai_em_sem_prova(self):
        provada = self.selar("ok.md", brief(entregar=f"- (qa {SHA} A1) x\n"))
        apagado = self.selar("apagado.md", brief(), gravar=False)
        alterado = self.selar("alterado.md", brief())
        self.gravar("docs/briefs/alterado.md", brief() + "mudou\n")
        self.gravar("docs/briefs/alvo.md", brief(entregar=f"- (qa {SHA} A1) x\n"))
        os.symlink(self.tmp / "docs/briefs/alvo.md", self.tmp / "docs/briefs/link.md")
        link = self.selar("link.md", brief(entregar=f"- (qa {SHA} A1) x\n"), gravar=False)
        grande = self.selar("grande.md", brief(corpo_extra="x" * (1 << 20)))
        self.pedido([provada, apagado, alterado, link, grande])
        self.assertEqual(self.medir()[0], ["voltas: v049 historico: voltas=1 review=0 qa=1 seguranca=0 devops=0 sem-origem=0 "
                                           "ci=nao-medido selos=5 sem-prova=4"])

    def test_ataque3_so_sem_prova_e_nao_medido(self):
        self.pedido([self.selar("apagado.md", brief(), gravar=False), self.selar("pasta.md", brief(), gravar=False)])
        (self.tmp / "docs/briefs/pasta.md").mkdir(parents=True)
        historico, total = self.medir()
        self.assertEqual(historico, ["voltas: v049 historico: voltas=nao-medido review=nao-medido qa=nao-medido seguranca=nao-medido "
                                     "devops=nao-medido sem-origem=nao-medido ci=nao-medido selos=2 sem-prova=2"])
        self.assertEqual(total, "voltas: total: pedidos=0 voltas=nao-medido minutos=nao-medido nao-medidos=1")

    def test_ataque3_teto_exato_prova_e_um_byte_acima_nao(self):
        base = brief(entregar=f"- (qa {SHA} A1) x\n")
        texto = base + "x" * ((1 << 20) - len(base.encode("utf-8")))
        self.pedido([self.selar("teto.md", texto), self.selar("acima.md", texto + "x")])  # o selo bate com os bytes do acima também
        self.assertEqual(self.medir()[0], ["voltas: v049 historico: voltas=1 review=0 qa=1 seguranca=0 devops=0 sem-origem=0 "
                                           "ci=nao-medido selos=2 sem-prova=1"])

    def test_ataque4_nome_selado_duas_vezes_e_uma_volta_e_o_primeiro_sha_tambem_prova(self):
        primeiro, segundo = brief(entregar=f"- (review {SHA} A1) x\n"), brief(entregar=f"- (review {SHA} A1) y\n")
        selos = [self.selar("v.md", primeiro), self.selar("v.md", segundo)]
        self.pedido(selos)
        esperado = ["voltas: v049 historico: voltas=1 review=1 qa=0 seguranca=0 devops=0 sem-origem=0 ci=nao-medido selos=1 sem-prova=0"]
        self.assertEqual(self.medir()[0], esperado)
        self.gravar("docs/briefs/v.md", primeiro)
        self.assertEqual(self.medir()[0], esperado)

    def test_ataque5_cabecalho_origem_e_recomendados(self):
        sem_volta_de = brief(volta=False).replace("Tipo: codigo", "Tipo: volta")
        no_corpo = brief(volta=False, corpo_extra=f"Volta-de: docs/briefs/x.md sha256 {'0' * 64}\n")
        sem_marca = brief(entregar="- PREENCHER: redigida à mão\n")
        sem_n = brief(entregar=f"- (qa {SHA} A1) x\n").replace("## Entregar (volta 1)", "## Entregar")
        recomendado = brief(entregar=f"- (qa {SHA} A1) x\nRecomendados (cada um entra):\n- (review {SHA} A2) y\n")
        self.pedido([self.selar(n, t) for n, t in (("a.md", sem_volta_de), ("b.md", no_corpo), ("c.md", sem_marca),
                                                   ("d.md", sem_n), ("e.md", recomendado))])
        self.assertEqual(self.medir()[0], ["voltas: v049 historico: voltas=3 review=0 qa=2 seguranca=0 devops=0 sem-origem=1 "
                                           "ci=nao-medido selos=5 sem-prova=0"])

    def test_ataque5_selos_provados_sem_volta_sao_zero_medido(self):
        self.pedido([self.selar("a.md", brief(volta=False))])
        historico, total = self.medir()
        self.assertEqual(historico, ["voltas: v049 historico: voltas=0 review=0 qa=0 seguranca=0 devops=0 sem-origem=0 ci=nao-medido "
                                     "selos=1 sem-prova=0"])
        self.assertEqual(total, "voltas: total: pedidos=1 voltas=0 minutos=nao-medido historico=1")

    def test_ataque6_convive_com_o_quadro_sem_volta_em_dobro(self):
        self.gravar("docs/kanban/historico.md", HISTORICO)
        self.pedido([self.selar("a.md", brief(entregar=f"- (review {SHA} A1) x\n")),
                     self.selar("b.md", brief(entregar=f"- (qa {SHA} A1) x\n"))], nome="XPTO")
        cod, linhas, _ = self.rodar("voltas", "--pedido", "xpto")
        self.assertEqual(cod, 0)
        self.assertEqual(linhas[-3:], [
            "voltas: XPTO resumo: brief=0 conferencia=1 review=1 revalidacao=1 barrada=1 nao-classificado=1 "
            "minutos=66 construcao=10 razao=6.60",
            "voltas: XPTO historico: voltas=2 review=1 qa=1 seguranca=0 devops=0 sem-origem=0 ci=nao-medido selos=2 sem-prova=0",
            "voltas: total: pedidos=1 voltas=5 minutos=66",
        ])

    def test_ataque6_lista_sem_pedido_inclui_o_que_so_tem_historico(self):
        self.gravar("docs/kanban/historico.md", HISTORICO)
        self.pedido([self.selar("a.md", brief(entregar=f"- (review {SHA} A1) x\n"))])
        self.pedido([], nome="vazio")
        self.pedido([self.selar("sumiu.md", brief(), gravar=False)], nome="sumido")
        cod, linhas, _ = self.rodar("voltas")
        self.assertEqual(cod, 0)
        self.assertIn("voltas: v049 historico: voltas=1 review=1 qa=0 seguranca=0 devops=0 sem-origem=0 ci=nao-medido selos=1 sem-prova=0",
                      linhas)
        self.assertFalse([l for l in linhas if l.startswith("voltas: vazio")], linhas)
        self.assertEqual(linhas[-1], "voltas: total: pedidos=2 voltas=6 minutos=66 historico=1 nao-medidos=1")

    def test_ataque7_so_leitura(self):
        self.pedido([self.selar("a.md", brief(entregar=f"- (review {SHA} A1) x\n"))])
        arquivos = [self.tmp / "docs/briefs/a.md", self.tmp / "docs/pedidos/v049.md"]
        antes = [(a.stat().st_mtime_ns, a.read_bytes()) for a in arquivos]
        self.medir()
        self.assertEqual([(a.stat().st_mtime_ns, a.read_bytes()) for a in arquivos], antes)


class SemDeriva(unittest.TestCase):
    def test_ataque7_regex_iguais_as_do_forge_check(self):
        fc, fv = carregar("forge_check_deriva", "forge-check"), carregar("forge_voltas_deriva", "forge_voltas.py")
        self.assertEqual(fv.SELO.pattern, fc.BRIEF_SELADO.pattern)
        self.assertEqual(fv.VOLTA_DE.pattern, fc.VOLTA_DE.pattern)
        self.assertEqual(fv.VOLTA_DE.flags, fc.VOLTA_DE.flags)
        self.assertEqual(fv.TETO_DO_BRIEF, fc.TETO_DO_BRIEF_SELADO)


if __name__ == "__main__":
    unittest.main()
