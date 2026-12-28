"""E900.556 (v052, cartão PARECER-PUBLICAR-RELEITURA-404): o `publicar` relê o comentário recém-criado enquanto o servidor responde
404, com teto, e aproveita o comentário idêntico que ficou sem status. Casos escritos antes do código:

T1  404 duas vezes e depois a resposta: publica;        T2  404 sempre: recusa no teto, sem status nem registro;
T3  outro erro na releitura: recusa na hora;            T4  404 e depois outro corpo: recusa (M5.3);
T5  404 num POST: recusa na hora, com a chamada;        T6  o comando repetido depois do T2: usa o comentário que ficou;
T7  comentário igual de outra conta: cria outro;        T8  comentário da conta com uma letra diferente: cria outro;
T9  item da lista com a URL de outro PR: cria outro;    T10 parecer já publicado: cria outro, e a leitura vale;
T11 busca que falha: o reprovado sai do mesmo jeito;    T12 comentário apagado, na leitura: recusa na hora.

O clone, a pasta de controle e o `gh` são os de `test_forge_pareceres.GhFalso`; a espera só anota os segundos: nada dorme."""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_forge_pareceres as base  # noqa: E402  (o módulo, não as classes: o unittest não herda os testes dele)

COBRE = ("bin/forge_pareceres.py",)
PR = "https://github.com/dono/repo/pull/7"
RELEITURA = "repos/dono/repo/issues/comments/501"
fp, parecer = base.fp, base.parecer


class Releitura(base.GhFalso):
    def setUp(self):
        super().setUp()
        self.esperas = []
        espera = mock.patch.object(fp(), "time", SimpleNamespace(sleep=self.esperas.append))  # só o do módulo: o subprocess usa o real
        espera.start()
        self.addCleanup(espera.stop)

    def publicar(self, veredito="aprovado"):
        return fp().publicar(str(self.repo), "review", veredito, parecer(self.sha, veredito), self.sha, base.BRANCH, 0, 0, ["review"])

    def recusa(self, trecho):
        with self.assertRaisesRegex(fp().Recusa, trecho):
            self.publicar()

    def leituras(self, rota=RELEITURA):
        return len([c for c in self.chamadas() if c[-1] == rota])

    def criados(self):
        return self.estado().get("criados", 0)

    def assert_sem_status_nem_registro(self):
        self.assertEqual(self.gravou_status(), [])
        self.assertFalse((self.controle / "pareceres-publicados.jsonl").exists(), "gravou no registro")

    def ja_no_pr(self, **mudar):
        """O comentário 400 no PR, igual ao parecer a publicar e da conta aceita, salvo o que `mudar` troca."""
        igual = {"id": 400, "body": parecer(self.sha), "html_url": f"{PR}#issuecomment-400", "user": {"login": "dono"}}
        self.estado(comentarios={"400": igual | mudar})

    def test_t1_404_passageiro_publica(self):
        self.estado(quedas=[["GET", RELEITURA, 2, 404]])
        self.assertEqual(self.publicar(), (f"{PR}#issuecomment-501", ("success", "todos os exigidos")))
        self.assertEqual((self.criados(), self.leituras(), self.esperas), (1, 3, [1, 2]))

    def test_t2_404_sempre_recusa_no_teto(self):
        self.estado(quedas=[["GET", RELEITURA, 6, 404], ["GET", RELEITURA, 99, 500]])  # sem o teto, a 7.ª leitura dá outro erro
        self.recusa(rf"gh api GET {RELEITURA} saiu com 1: .*HTTP 404.*; 6 leituras em 30 s; rode o mesmo comando de novo, o "
                    r"comentário será aproveitado; já gravado: o comentário no PR #7$")
        self.assertEqual((self.leituras(), self.esperas), (6, [1, 2, 4, 8, 15]))
        self.assert_sem_status_nem_registro()

    def test_t3_outro_erro_nao_repete(self):
        for codigo in (500, 403):
            with self.subTest(codigo):
                antes = self.leituras()
                self.estado(quedas=[["GET", "/issues/comments/", 1, codigo]], comentarios={}, criados=0)
                self.recusa(rf"HTTP {codigo}\); já gravado")
                self.assertEqual((self.leituras() - antes, self.esperas), (1, []))
        self.assert_sem_status_nem_registro()

    def test_t4_corpo_diferente_depois_da_espera(self):
        self.estado(quedas=[["GET", RELEITURA, 1, 404]], sujar="x")
        self.recusa("M5.3")
        self.assertEqual((self.leituras(), self.esperas), (2, [1]))
        self.assert_sem_status_nem_registro()

    def test_t5_404_num_post_nao_repete(self):
        rota = f"repos/dono/repo/statuses/{self.sha}"
        self.estado(quedas=[["POST", rota, 1, 404]])
        self.recusa(f"gh api POST {rota} saiu com 1: ")
        self.assertEqual((len(self.gravou_status()), self.esperas), (1, []))

    def test_t5_chamada_sem_rota_do_repositorio(self):
        for args, nome in ((["pr", "list", "--head", "repos/x"], "gh pr list"), (["api", "user"], "gh api user")):
            with self.subTest(nome):
                self.assertEqual(fp().chamada(args), nome)

    def test_t6_o_comando_repetido_aproveita_o_comentario(self):
        self.estado(quedas=[["GET", RELEITURA, 6, 404]])
        self.recusa("6 leituras")
        self.estado(statuses=[{"context": "pareceres", "state": "pending", "creator": {"login": "dono"}}])  # sem target_url
        self.assertEqual(self.publicar(), (f"{PR}#issuecomment-501", ("success", "todos os exigidos")))
        self.assertEqual(self.criados(), 1)
        self.assertEqual({r[3] for r in fp().publicados(str(self.repo))}, {501})

    def test_t7_comentario_de_outra_conta(self):
        self.ja_no_pr(user={"login": "outra"})
        self.assertEqual((self.publicar()[0], self.criados()), (f"{PR}#issuecomment-501", 1))

    def test_t8_comentario_com_uma_letra_diferente(self):
        self.ja_no_pr(body=parecer(self.sha).replace("Síntese", "Sintese"))
        self.assertEqual((self.publicar()[0], self.criados()), (f"{PR}#issuecomment-501", 1))
        # sem comentário idêntico a busca não lê os statuses: só a conferência do veredito anterior e o agregado
        self.assertEqual(self.leituras(f"repos/dono/repo/commits/{self.sha}/statuses"), 2)

    def test_t9_comentario_de_outro_pr(self):
        self.ja_no_pr(html_url="https://github.com/dono/repo/pull/8#issuecomment-400")
        self.assertEqual((self.publicar()[0], self.criados()), (f"{PR}#issuecomment-501", 1))

    def test_t10_parecer_ja_publicado_ganha_outro_comentario(self):
        urls = [self.publicar()[0], self.publicar()[0]]
        self.assertEqual(urls, [f"{PR}#issuecomment-501", f"{PR}#issuecomment-502"])
        statuses = self.estado()["statuses"]
        datados = [s | {"id": n, "created_at": f"2026-12-28T10:00:{n:02}Z"} for n, s in zip(range(len(statuses), 0, -1), statuses)]
        self.estado(statuses=datados, pr_view={"number": 7, "headRefName": base.BRANCH, "url": PR, "commits": [{"oid": self.sha}]})
        self.assertEqual(fp().vigentes(str(self.repo), 7, self.sha, base.PEDIDO)["review"][:2], ("aprovado", urls[1]))

    def test_t11_busca_que_falha_nao_segura_o_reprovado(self):
        for rota in ("/issues/7/comments?", "/statuses"):
            with self.subTest(rota):
                self.ja_no_pr(body=parecer(self.sha, "reprovado"))
                self.estado(quedas=[["GET", rota, 1, 500]], statuses=[], criados=0)
                self.assertEqual(self.publicar("reprovado")[0], f"{PR}#issuecomment-501")
                self.assertEqual(self.estado()["quedas"][0][2], 0, "a busca não passou pela rota")
                self.assertEqual([s["state"] for s in self.estado()["statuses"] if s["context"] == "parecer-review"], ["failure"])

    def test_t12_comentario_apagado_na_leitura(self):
        self.publicar()
        antes = self.leituras()
        self.estado(quedas=[["GET", RELEITURA, 1, 404]])
        with self.assertRaisesRegex(fp().Recusa, "HTTP 404"):
            fp().ler(str(self.repo), base.BRANCH, self.sha, base.PEDIDO)
        self.assertEqual((self.leituras() - antes, self.esperas), (1, []))


if __name__ == "__main__":
    unittest.main()
