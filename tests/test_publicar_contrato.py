"""v052 E900.902: o `parecer publicar` e a leitura do parecer publicado no `forge-check pr` conferem o campo
`contrato:` pela mesma função e dão a mesma resposta: só a linha `contrato: 1`, uma vez no cabeçalho, vale. O branco a mais, que o
publicar já aceitava, segue aceito. A casa, o clone e o `gh` falso são os de `test_forge_pareceres`."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_forge_pareceres as base  # noqa: E402  (o módulo, não as classes: o unittest não herda os testes dele)
from trocar_texto import trocar  # noqa: E402

LINHA = "contrato: 1\n"
RECUSADAS = {
    "zero": "contrato: 0\n", "zero sem espaço": "contrato:0\n", "dois zeros": "contrato: 00\n", "vazio": "contrato:\n",
    "ausente": "", "sem espaço": "contrato:1\n", "acima do conhecido": "contrato: 2\n", "lista": "contrato: [1]\n",
    "texto": "contrato: um\n", "entre aspas": 'contrato: "1"\n', "repetido, vale o último": "contrato: 0\ncontrato: 1\n",
    "repetido, vale o primeiro": "contrato: 1\ncontrato: 0\n", "repetido igual": LINHA * 2,
    "repetido sem espaço": "contrato: 1\ncontrato:0\n", "repetido com recuo": " contrato: 0\ncontrato: 1\n",
    "repetido em maiúscula": "Contrato: 0\ncontrato: 1\n",
}
ACEITAS = {"a de hoje": LINHA, "dois espaços": "contrato:  1\n", "espaço no fim": "contrato: 1 \n", "tab no fim": "contrato: 1\t\n"}
MOTIVO = "contrato: esperada a linha `contrato: 1`, uma vez no cabeçalho (ADR-0004)"


def com(texto, linha):
    return trocar(texto, LINHA, linha, 1)


class NoPublicar(base.GhFalso):
    grava, roda, recusa = base.Comando.grava, base.Comando.roda, base.Comando.recusa

    def test_fora_do_aceito_recusa_sem_chamar_o_gh(self):
        for veredito, achados in (("aprovado", ""), ("reprovado", "## Achados\n- A1 (bloqueante) bin/x:1 · defeito\n\n")):
            for nome, linha in RECUSADAS.items():
                with self.subTest(nome, veredito=veredito):
                    texto = com(base.parecer(self.sha, veredito, achados=achados), linha)
                    self.recusa(self.grava(texto), MOTIVO)

    def test_todo_tipo_de_parecer(self):
        for tipo, papel in base.fc().PAPEL_DO_PARECER.items():
            with self.subTest(tipo):
                texto = com(base.parecer(self.sha, tipo=tipo), RECUSADAS["zero"])
                self.recusa(self.grava(texto, papel=papel, tipo=tipo), MOTIVO)

    def test_aceito_publica(self):
        for nome, linha in ACEITAS.items():
            with self.subTest(nome):
                self.estado(statuses=[])
                rc, saida = self.roda(self.grava(com(base.parecer(self.sha), linha)))
                self.assertEqual(rc, 0, saida)
                self.assertEqual(self.estado()["statuses"][1]["state"], "success")

    def test_o_corpo_nao_conta(self):
        """O texto depois do cabeçalho pode citar o campo."""
        rc, saida = self.roda(self.grava(base.parecer(self.sha, achados="contrato: 0\n\n")))
        self.assertEqual(rc, 0, saida)


class NoPr(base.GhFalso):
    URL, publicado, registrar = base.PrPeloStatus.URL, base.PrPeloStatus.publicado, base.PrPeloStatus.registrar
    em, commit, pr, limpo = base.PrPeloStatus.em, base.PrPeloStatus.commit, base.PrPeloStatus.pr, base.PrPeloStatus.limpo

    def setUp(self):
        super().setUp()
        self.a = self.sha
        self.b = self.commit("b")
        base.autoria(self, "forge:dev")

    def linhas(self, n, texto):
        self.limpo()
        return self.pr(self.b, frozenset(), self.em(self.a, n, texto=texto))

    def test_fora_do_aceito_nao_vale(self):
        for n, (nome, linha) in enumerate(RECUSADAS.items(), 1):
            with self.subTest(nome):
                self.assertEqual(self.linhas(n, com(base.parecer(self.a), linha)),
                                 [f"docs/reviews: review: status parecer-review de {self.a[:7]}: {MOTIVO}"])

    def test_aceito_vale(self):
        textos = [com(base.parecer(self.a), linha) for linha in ACEITAS.values()]
        for n, texto in enumerate([*textos, base.parecer(self.a, achados="contrato: 0\n\n")], 1):
            with self.subTest(n):
                self.assertEqual(self.linhas(n, texto), [])


if __name__ == "__main__":
    unittest.main()
