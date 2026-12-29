"""Corpus das formas de linha do transcript (SIMPLIFICA-HOOKS, v052 E900.781): `tests/corpus/transcript-formas.json` guarda, por
forma, o que `hooks/vigia.py` e `hooks/segundo_plano.py` decidem hoje, para simplificar a leitura dos dois sem mudar o resultado.

Toda forma leva o mesmo texto, que serviria aos dois hooks (três itens de lista e o bloco de término do shell vivo): quem decide é a
forma da linha, não o texto. As linhas de partida vêm dos testes de cada hook, que provam o resto (campo a campo, caminho, válvula).
Os campos são os que o cliente grava; o texto é inventado. Item com `defeito`: o resultado de hoje está guardado, não aprovado."""
import copy
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_hook_segundo_plano as do_segundo_plano  # noqa: E402  (pelo módulo: a classe importada pelo nome rodaria aqui de novo)
import test_vigia as do_vigia  # noqa: E402

COBRE = ("hooks/segundo_plano.py", "hooks/vigia.py")
FORMAS = json.loads((Path(__file__).resolve().parent / "corpus" / "transcript-formas.json").read_text(encoding="utf-8"))["formas"]
TEXTO = "Anota:\n- a\n- b\n- c\n\n" + do_segundo_plano.bloco()
DIGITADO = do_vigia.FalaDoDono.DIGITADO
PARTIDA = {"digitado": DIGITADO, "terminado": do_segundo_plano.terminado(), "anexo": do_segundo_plano.terminado_anexo(), "vazio": {}}


def montar(forma):
    """A linha da forma: a de partida com `campos` e `anexo` trocados (null tira o campo) e o TEXTO no lugar do texto dela."""
    linha = copy.deepcopy({**PARTIDA[forma["de"]], **forma["campos"]})
    linha = {campo: valor for campo, valor in linha.items() if valor is not None}
    if "attachment" in linha:
        linha["attachment"].update(forma.get("anexo", {}), prompt=TEXTO)
    elif "content" in linha:
        linha["content"] = TEXTO
    elif isinstance(linha["message"]["content"], str):
        linha["message"]["content"] = TEXTO
    return linha


def no_vigia(linha):
    """`conta`: é fala do dono com lista por registrar; `registra`: baixa a lista que veio antes dela; `nada`: nem uma nem outra."""
    pendentes = do_vigia.vigia.entradas_sem_registro
    if pendentes([json.dumps(linha)]):
        return "conta"
    return "nada" if pendentes([json.dumps(DIGITADO), json.dumps(linha)]) else "registra"


class CorpusDoTranscript(do_segundo_plano.Base):
    def no_segundo_plano(self, linha):
        """`termina`: com a linha depois do shell lançado, a entrega passa calada; `nada`: a entrega segue recusada."""
        self.limpar_log()
        r = self.rodar(self.transcript([do_segundo_plano.lancado(), linha]))
        if r.returncode == 0:
            self.assertEqual((r.stderr, self.log()), ("", ""), "dúvida ou erro não é término")
            return "termina"
        self.recusa(r)
        return "nada"

    def test_vigia_decide_como_hoje(self):
        for forma in FORMAS:
            with self.subTest(forma=forma["nome"]):
                self.assertEqual(no_vigia(montar(forma)), forma["vigia"])

    def test_segundo_plano_decide_como_hoje(self):
        for forma in FORMAS:
            with self.subTest(forma=forma["nome"]):
                self.assertEqual(self.no_segundo_plano(montar(forma)), forma["segundo_plano"])

    def test_corpus_inteiro_e_com_as_duas_respostas(self):
        """Corpus esvaziado, forma repetida ou só com `nada` deixaria os outros testes verdes sem provar nada."""
        self.assertGreaterEqual(len({json.dumps(montar(f), sort_keys=True) for f in FORMAS}), 15)
        self.assertEqual({f["vigia"] for f in FORMAS}, {"conta", "registra", "nada"})
        self.assertEqual({f["segundo_plano"] for f in FORMAS}, {"termina", "nada"})


if __name__ == "__main__":
    unittest.main()
