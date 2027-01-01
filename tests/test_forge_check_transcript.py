"""v052 E900.1238: a leitura de cada linha do `transcricao custo` mora em `bin/forge_check_transcript.py`, e o `ler_uso` do forge-check
responde o mesmo de antes. Transcrições sintéticas; as somas e a saída do comando são do `CustoDeTokens` (test_forge.py). Sem rede."""
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "bin"))
import forge_check_transcript as transcript  # noqa: E402

DATA = re.compile(r"\d{4}-\d{2}-\d{2}T")
USO = {"input_tokens": 1}


class LerObjeto(unittest.TestCase):
    def ler(self, *objetos):
        """Os acumuladores depois de ler os objetos, na ordem."""
        r = {"sessoes": {}, "mensagens": {}, "lancamentos": {}, "compactacoes": {"quantidade": 0, "tokens_antes": 0}, "datas": [],
             "tipo_do_uso": {}, "tipo_do_agente": {}}
        for pos, o in enumerate(objetos, 1):
            transcript.ler_objeto(o, "arquivo", pos, *r.values(), DATA, lambda tipo: f"[{tipo}]")
        return r

    def mensagem(self, **campos):
        return {"type": "assistant", "sessionId": "a", "requestId": "r", "message": {"id": "m", "model": "x-1", "usage": USO}, **campos}

    def lancamento(self, id_="u1", nome="Agent", entrada=None, **campos):
        entrada = {"subagent_type": "dev", "prompt": "p"} if entrada is None else entrada
        return {"message": {"content": [{"type": "tool_use", "id": id_, "name": nome, "input": entrada}]}, **campos}

    def resultado(self, id_="u1", **campos):
        return {"message": {"content": [{"type": "tool_result", "tool_use_id": id_}]}, "toolUseResult": {"agentId": "ag"}, **campos}

    def test_sessao_pelo_id_ou_pelo_nome_do_arquivo(self):
        self.assertEqual(self.ler({"sessionId": "a"}, {"sessionId": 7}, {"sessionId": "a"})["sessoes"], {"a": "s1", "arquivo": "s2"})

    def test_so_a_data_na_forma_entra(self):
        self.assertEqual(self.ler({"timestamp": "2026-01-02T03:04:05Z"}, {"timestamp": "ontem"}, {})["datas"], ["2026-01-02"])

    def test_compactacao_soma_so_o_numero_valido(self):
        def compacta(meta, tipo="system", subtipo="compact_boundary"):
            return {"type": tipo, "subtype": subtipo, "compactMetadata": meta}
        r = self.ler(compacta({"preTokens": 5}), compacta({"preTokens": True}), compacta({"preTokens": -3}), compacta({"preTokens": "9"}),
                     compacta(None), compacta({"preTokens": 7}, tipo="user"), compacta({"preTokens": 7}, subtipo="outro"))
        self.assertEqual(r["compactacoes"], {"quantidade": 5, "tokens_antes": 5})

    def test_lancamento_do_principal_conta_e_o_do_subagente_so_da_o_tipo(self):
        r = self.ler(self.lancamento(), self.lancamento("u2", "Task"), self.lancamento("u3", isSidechain=True), self.lancamento("u4", "Bash"),
                     self.lancamento("u5", entrada="texto"),
                     {"message": {"content": [{"type": "outro", "id": "u6", "name": "Agent", "input": {}}]}})
        self.assertEqual(r["tipo_do_uso"], {"u1": "[dev]", "u2": "[dev]", "u3": "[dev]"})
        self.assertEqual(sorted(r["lancamentos"]), ["u1", "u2"])
        self.assertEqual(r["lancamentos"]["u1"], r["lancamentos"]["u2"])  # mesmo tipo e prompt: mesmo resumo
        self.assertRegex(r["lancamentos"]["u1"][0], r"^[0-9a-f]{8}$")

    def test_o_resultado_liga_o_agente_ao_tipo(self):
        self.assertEqual(self.ler(self.lancamento(), self.resultado())["tipo_do_agente"], {"ag": "[dev]"})
        for nome, o in (("sem lançamento", self.resultado("outro")), ("resultado em texto", self.resultado(toolUseResult="ag")),
                        ("agente sem id", self.resultado(toolUseResult={"agentId": 3})),
                        ("bloco de outro tipo", self.resultado(message={"content": [{"type": "outro", "tool_use_id": "u1"}]}))):
            with self.subTest(nome):
                self.assertEqual(self.ler(self.lancamento(), o)["tipo_do_agente"], {})

    def test_conteudo_fora_da_forma_e_pulado(self):
        r = self.ler({"message": "texto"}, {"message": {"content": "texto"}}, {"message": {"content": ["texto", None]}})
        self.assertEqual((r["tipo_do_uso"], r["mensagens"]), ({}, {}))

    def test_mensagem_com_uso_vale_a_ultima_do_mesmo_id(self):
        r = self.ler(self.mensagem(), self.mensagem(agentId="z"))
        self.assertEqual(r["mensagens"], {("m", "r"): ("s1", False, "z", "", "x-1", USO)})

    def test_mensagem_sem_id_nao_se_junta_com_outra(self):
        sem_id = self.mensagem(message={"usage": USO})
        self.assertEqual(list(self.ler(sem_id, sem_id)["mensagens"]), [("#", 1), ("#", 2)])

    def test_sem_uso_ou_de_outro_tipo_nao_entra(self):
        self.assertEqual(self.ler(self.mensagem(type="user"), self.mensagem(message={"id": "m"}))["mensagens"], {})

    def test_marca_do_subagente(self):
        for campos, marca in (({}, "<agente>"), ({"agentType": "dev"}, "[dev]")):
            with self.subTest(marca):
                self.assertEqual(self.ler(self.mensagem(isSidechain=True, **campos))["mensagens"]["m", "r"][3], marca)

    def test_modelo_fora_da_forma_vira_marcador(self):
        for modelo, esperado in (("claude-x_1.0", "claude-x_1.0"), ("um texto", "<modelo>"), ("x" * 61, "<modelo>"), (None, "<modelo>")):
            with self.subTest(modelo):
                self.assertEqual(transcript.marcar_modelo(modelo), esperado)


if __name__ == "__main__":
    unittest.main()
