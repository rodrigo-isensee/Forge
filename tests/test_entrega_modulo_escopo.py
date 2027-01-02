"""DIVIDIR-FORGE-CHECK-EM-MODULOS, E3 (v052 E900.1998): o laço do escopo da `entrega` em bin/forge_check_entrega.py.

`Ramos` roda a `linhas_dos_arquivos` com as constantes de verdade e cada pergunta ao git respondida pelo teste: uma linha por ramo e
cada condição que decide. `ModuloAusente`: sem o módulo ao lado, a conferência sai com 2 e nada grava."""
import shutil
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_selo_e_entrega as base  # noqa: E402

COBRE = ("bin/forge_check_entrega.py",)
fc = base.fc
REVIEW, BUG, COMUM = "docs/reviews/x.md", "docs/qa/bugs/b.md", "src/a.py"
REVIEW_COM_CONTROLE, BUG_COM_CONTROLE = "docs/reviews/x\x01.md", "docs/qa/bugs/b\x01.md"
TRAZIDO = "abcdef0" + "1" * 33
DO_PORTAO = "ok (anexo do portão: parecer de tech-lead"
INTEGRADO = "ok (merge-integracao: branch com os pareceres aprovados no head)"
PERGUNTAS = ("modelo_de_ameacas_declarado", "parecer_ancorado", "parecer_publicado_na_volta", "parecer_sem_peso", "parecer_sobre_o_codigo",
             "parecer_trazido", "autoria_do_parecer", "reescrito_por_portao", "anexo_implicito", "parecer_mandado_pelo_portao",
             "parecer_mesclado_na_volta", "bug_do_qa_na_volta", "bug_do_qa_sem_conferida")


class Ramos(unittest.TestCase):
    def rodar(self, nome, autores=(), isencao=(None, []), **mudancas):
        """As linhas do arquivo `nome`. Em `mudancas`, a resposta de cada pergunta (sem ela, False) ou o valor de uma variável da entrega;
        `self.chamadas` guarda as perguntas e as leituras adiadas que rodaram."""
        self.chamadas = []

        def responde(pergunta, resposta):
            return lambda *_: self.chamadas.append(pergunta) or resposta
        nomes = {p: responde(p, mudancas.pop(p, False)) for p in PERGUNTAS}
        nomes["blob_de"] = lambda _raiz, ref, _nome: ref  # o conteúdo muda com a ref
        nomes["isencao_do_dono"] = responde("isencao_do_dono", isencao)
        nomes["autores_da_volta"] = responde("autores_da_volta", set(autores))
        nomes["revisados_selados"] = responde("revisados_selados", set())
        nomes["regra_do_parecer_de_volta"] = lambda: (types.SimpleNamespace(causa_do_parecer_recusado=lambda ultima, *_: [(f"depois de: {ultima[0]}", False)]), {})
        entrega = dict(raiz=None, pedido_id="p", caminho=None, texto="", branch="melhoria/x", etapa="codigo", base_sha="b", base_ref="origin/develop",
                       head="h", de="d", valido=None, slug="x", contagens={nome: ("3", "0")}, registros={}, ultimos={}, do_dono={}, shas=set(),
                       revisados=False, violacoes=[], declarado=None, reconhecidos=responde("reconhecidos", []),
                       exigidos=responde("exigidos", set()), autores=responde("autores", set(autores))) | mudancas
        linhas = [("antes", False)]
        modulo = fc.modulo_do_bin("forge_check_entrega")
        self.assertIsNone(modulo.linhas_dos_arquivos(types.SimpleNamespace(**(vars(fc) | nomes)), linhas, [nome], **entrega))
        self.assertEqual(linhas[0], ("antes", False))  # a mesma lista, só acrescentada
        self.assertEqual(linhas[-1], (f"depois de: {linhas[-2][0]}", False))  # a causa lê a linha deste arquivo
        return linhas[1:-1]

    def confere(self, nome, veredito, reprova=False, **mudancas):
        """Uma linha só: `escopo: <veredito>`, com o nome impresso no lugar do `@`, ou no fim."""
        mostrado = fc.nome_seguro(nome)
        texto = veredito.replace("@", mostrado) if "@" in veredito else f"{veredito} {mostrado}"
        self.assertEqual(self.rodar(nome, **mudancas), [(f"escopo: {texto}", reprova)])

    FORA, CONFIRA = "fora (parecer não conferido ou superado)", "confira @ +3 -0"
    COM_REMOCAO = "confira @ +3 -1 (anexo com remoção do parecer de tech-lead: reprova se fora do \"Entregar\" da entrega do tech-lead)"

    def test_uma_linha_por_ramo(self):
        com_remocao = {"autoria_do_parecer": True, "contagens": {REVIEW: ("3", "1")}}
        for nome, veredito, reprova, mudancas in (
                (REVIEW, self.FORA, True, {"shas": {"s"}}),
                (REVIEW, "ok (parecer trazido abcdef0 de tech-lead)", False, {"autoria_do_parecer": True, "parecer_trazido": TRAZIDO}),
                (REVIEW, self.COM_REMOCAO, False, com_remocao),
                (REVIEW, "fora do declarado no brief", True, com_remocao | {"declarado": lambda _: None}),
                (REVIEW, "ok (parecer de tech-lead)", False, com_remocao | {"reescrito_por_portao": True}),
                (REVIEW, "ok (parecer de tech-lead)", False, {"autoria_do_parecer": True}),
                (COMUM, INTEGRADO, False, {"etapa": "merge-integracao", "revisados": True}),
                (COMUM, "ok (anexo implícito: fragmento)", False, {"anexo_implicito": "fragmento"}),
                (REVIEW, f"{DO_PORTAO} da própria branch)", False, {"parecer_ancorado": True}),
                (REVIEW, f"{DO_PORTAO} da própria branch)", False, {"parecer_publicado_na_volta": True}),
                (REVIEW, f"{DO_PORTAO} mandado por brief selado do portão da branch)", False, {"parecer_mandado_pelo_portao": True}),
                (REVIEW, f"{DO_PORTAO} commitado na volta só com parecer)", False, {"parecer_mesclado_na_volta": True, "valido": "v"}),
                (BUG, "ok (anexo do portão: registro de bug de qa commitado na volta só com docs/qa)", False,
                 {"bug_do_qa_na_volta": True, "valido": "v"}),
                (BUG, "ok (anexo do portão: registro de bug de qa, cada commit com o parecer sobre um Revisar-sha selado de qa)", False,
                 {"bug_do_qa_sem_conferida": True}),
                (REVIEW, "ok (parecer de tech-lead que a classe não exige: não é escopo do autor)", False, {"parecer_sem_peso": True}),
                (COMUM, "ok (declarado no brief: src/)", False, {"declarado": lambda _: "src/"}),
                (COMUM, "fora do declarado no brief", True, {"declarado": lambda _: None}),
                (COMUM, self.CONFIRA, False, {})):
            with self.subTest(veredito=veredito):
                self.confere(nome, veredito, reprova, **mudancas)

    def test_isencao_do_dono_vem_depois_dos_avisos_e_sem_contagem_sai_interrogacao(self):
        self.assertEqual(self.rodar(COMUM, isencao=(("escopo: ok (dono)", False), [("aviso", False)])), [("aviso", False), ("escopo: ok (dono)", False)])
        self.confere(COMUM, "confira @ +? -?", contagens={})

    def test_pasta_parecida_aceite_e_modelo_nao_sao_parecer(self):
        registrado = {"autoria_do_parecer": True, "parecer_trazido": TRAZIDO}
        self.confere("docs/reviewsx/a.md", self.CONFIRA, **registrado)
        self.confere("docs/security/aceites/a.md", self.CONFIRA, **registrado)
        self.confere(REVIEW, self.CONFIRA, modelo_de_ameacas_declarado=True, **registrado)

    def test_arquivo_comum_nao_roda_as_leituras_adiadas(self):
        self.confere(COMUM, self.CONFIRA, autores={"node-backend"}, parecer_mandado_pelo_portao=True, parecer_mesclado_na_volta=True, valido="v")
        self.assertEqual(self.chamadas, ["modelo_de_ameacas_declarado", "anexo_implicito", "isencao_do_dono"])

    def test_parecer_ancorado_nao_pergunta_pelo_peso(self):
        self.confere(REVIEW, f"{DO_PORTAO} da própria branch)", parecer_ancorado=True, parecer_sem_peso=True)
        self.assertNotIn("parecer_sem_peso", self.chamadas)

    def test_nome_com_controle_nunca_e_anexo_do_portao(self):
        self.confere(REVIEW_COM_CONTROLE, self.CONFIRA, parecer_ancorado=True, parecer_sem_peso=True, parecer_mandado_pelo_portao=True)
        self.confere(REVIEW_COM_CONTROLE, self.CONFIRA, parecer_mesclado_na_volta=True, valido="v")
        self.confere(BUG_COM_CONTROLE, self.CONFIRA, bug_do_qa_na_volta=True, valido="v")
        self.confere(BUG_COM_CONTROLE, self.CONFIRA, bug_do_qa_sem_conferida=True)

    def test_fora_das_etapas_de_codigo_nao_ha_anexo_do_portao(self):
        self.confere(REVIEW, self.CONFIRA, etapa="pr", valido="v", parecer_ancorado=True, parecer_sem_peso=True, parecer_mandado_pelo_portao=True,
                     parecer_mesclado_na_volta=True)
        self.confere(BUG, self.CONFIRA, etapa="pr", valido="v", bug_do_qa_na_volta=True)
        self.confere(BUG, self.CONFIRA, etapa="pr", bug_do_qa_sem_conferida=True)

    def test_a_regra_da_volta_e_a_de_sem_conferida_nao_se_trocam(self):
        self.confere(REVIEW, self.CONFIRA, parecer_mesclado_na_volta=True)
        self.confere(BUG, self.CONFIRA, bug_do_qa_na_volta=True)
        self.confere(BUG, self.CONFIRA, bug_do_qa_sem_conferida=True, valido="v")
        self.confere("docs/qa/x.md", self.CONFIRA, bug_do_qa_na_volta=True, valido="v")
        self.confere("docs/qa/x.md", self.CONFIRA, bug_do_qa_sem_conferida=True)

    def test_parecer_superado_so_sai_isento_com_autoria_ou_sobre_o_codigo(self):
        ancorado = f"{DO_PORTAO} da própria branch)"
        for veredito, reprova, mudancas in (
                (self.FORA, True, {"parecer_sobre_o_codigo": True, "autores": {"node-backend"}}),  # não ancorado
                (self.FORA, True, {"parecer_ancorado": True, "autores": {"node-backend"}}),  # não é sobre o código
                (ancorado, False, {"parecer_ancorado": True, "parecer_sobre_o_codigo": True, "autores": {"node-backend"}}),
                (self.FORA, True, {"parecer_ancorado": True, "parecer_sobre_o_codigo": True}),  # nenhum autor lido: falha fechada
                (self.FORA, True, {"parecer_ancorado": True, "parecer_sobre_o_codigo": True, "autores": {"tech-lead"}}),  # o papel é o do autor
                (ancorado, False, {"parecer_ancorado": True, "parecer_sobre_o_codigo": True, "autores": {"tech-lead"}, "parecer_trazido": TRAZIDO}),
                (self.FORA, True, {"parecer_sem_peso": True}),  # sem autoria registrada
                ("ok (parecer de tech-lead)", False, {"parecer_sem_peso": True, "autoria_do_parecer": True}),
                (self.FORA, True, {"autoria_do_parecer": True}),
                (self.FORA, True, {"ultimos": {REVIEW: "outro"}}),  # o conteúdo não é o do último conferido
                (self.CONFIRA, False, {"ultimos": {REVIEW: "h"}})):
            with self.subTest(**mudancas):
                self.confere(REVIEW, veredito, reprova, shas={"s"}, **mudancas)
        self.confere("docs/qa/x.md", self.CONFIRA, shas={"s"})  # o do próprio QA não é parecer alheio

    def test_merge_integracao_so_com_os_pareceres_e_nunca_o_aceite_nem_o_config(self):
        self.confere(COMUM, self.CONFIRA, violacoes=["v"], revisados=True)
        self.confere("docs/security/aceites/a.md", self.CONFIRA, revisados=True)
        self.confere("tests/config.json", self.CONFIRA, revisados=True)


class ModuloAusente(base.Repositorio):
    def test_copia_sem_o_modulo_sai_com_2_e_nao_grava_a_conferida(self):
        self.brief()
        self.assertEqual(self.selar()[0], 0)
        head = self.entregar()
        self.enviar()
        antes, copia = self.pedido(), self.tmp / "copia"
        shutil.copytree(base.RAIZ / "bin", copia / "bin", ignore=shutil.ignore_patterns("forge_check_entrega.py", "__pycache__"))
        conferir = ("entrega", "--pedido", "exemplo", "--branch", "melhoria/x", "--etapa", "codigo")
        direta = ("entrega", "exemplo", *conferir[3:], "--base", "develop", "--base-sha", self.base)
        with mock.patch.object(base, "FORGE_CHECK", copia / "bin" / "forge-check"):
            for forma in (conferir, direta):
                with self.subTest(forma=forma):
                    rc, saida = self.rodar(*forma)
                    self.assertEqual(rc, 2, saida)
                    self.assertTrue(saida.endswith("forge-check: bin/forge_check_entrega.py ausente ao lado do forge-check; nada feito\n"), saida)
                    self.assertEqual(self.pedido(), antes)
        rc, saida = self.rodar(*conferir)  # o controle: a mesma entrega, com o módulo, cumpre e grava
        self.assertEqual(rc, 0, saida)
        self.assertEqual(fc.entregas_conferidas(self.pedido()), [head])


if __name__ == "__main__":
    unittest.main()
