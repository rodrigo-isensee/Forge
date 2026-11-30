"""JARVIS-SO-COORDENA (v048 E14.831): no `Stop` da sessão do Jarvis, o vigia conta as leituras e os comandos do turno e
avisa acima do teto, sem bloquear. Em processo: `verificar` e `principal` reais sobre uma transcrição numa pasta temporária."""
import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "hooks"))
import vigia  # noqa: E402


class Hook:
    """O mínimo do `Hook` que `verificar` e `principal` usam; `run` e a raiz são a pasta temporária."""
    def __init__(self, pasta, **entrada):
        self.entrada, self.pasta = entrada, pasta

    def campo(self, chave):
        return self.entrada.get(chave)

    def run(self):
        return self.pasta

    def expira_s(self):
        return 12 * 3600

    def cwd(self):
        return str(self.pasta)

    def projeto(self, _inicio, clone_do_forge=False):
        return self.pasta

    @contextlib.contextmanager
    def trava(self):
        yield


def chamadas(**por_ferramenta):
    """Linhas da transcrição com uma chamada `tool_use` por unidade de cada ferramenta."""
    blocos = [{"type": "tool_use", "id": f"{nome}{n}", "name": nome, "input": {}}
              for nome, quantas in por_ferramenta.items() for n in range(quantas)]
    return [json.dumps({"type": "assistant", "message": {"role": "assistant", "content": [b]}}) for b in blocos]


class TetoDoTurno(unittest.TestCase):
    def setUp(self):
        self.pasta = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.pasta, True)
        self.transcricao = self.pasta / "t.jsonl"
        self.transcricao.write_text(json.dumps({"type": "user", "message": {"content": "oi"}}) + "\n", encoding="utf-8")

    def hook(self, evento="Stop", agente="forge:jarvis"):
        entrada = {"hook_event_name": evento, "session_id": "s1", "transcript_path": str(self.transcricao)}
        return Hook(self.pasta, **entrada, **({"agent_type": agente} if agente else {}))

    def turno(self, linhas, **como):
        """Um Stop marca o começo do turno; as linhas entram; o Stop seguinte devolve os achados do turno."""
        vigia.verificar(self.hook(**como), self.pasta)
        with open(self.transcricao, "a", encoding="utf-8") as f:
            f.write("".join(linha + "\n" for linha in linhas))
        return [a for a in vigia.verificar(self.hook(**como), self.pasta) if a[0] == "teto-do-turno"]

    def test_leituras_acima_do_teto_avisam_com_as_contagens(self):
        achados = self.turno(chamadas(Read=10, Grep=4, Glob=2, Bash=3))
        self.assertEqual(achados, [("teto-do-turno", "16 leituras e 3 comandos no turno (teto 15 e 15); "
                                                     "diagnóstico vira tarefa delegada")])
        registro = (self.pasta / "violacoes.jsonl").read_text(encoding="utf-8")
        self.assertIn('"tipo": "teto-do-turno"', registro)

    def test_comandos_acima_do_teto_avisam(self):
        self.assertEqual(len(self.turno(chamadas(Bash=16))), 1)

    def test_no_teto_nao_avisa(self):
        self.assertEqual(self.turno(chamadas(Read=15, Bash=15, Agent=9, Edit=9)), [])

    def test_so_a_chamada_conta_e_nao_o_resultado(self):
        resultados = [json.dumps({"type": "user", "message": {"content": [
            {"type": "tool_result", "tool_use_id": f"Read{n}", "name": "Read", "content": "x"}]}}) for n in range(30)]
        fora_da_forma = ["{quebrada", "[]", '{"message": "x"}', '{"message": {"content": null}}']
        self.assertEqual(self.turno(chamadas(Read=15) + resultados + fora_da_forma), [])

    def test_outra_sessao_nao_avisa(self):
        self.assertEqual(self.turno(chamadas(Read=30, Bash=30), agente="forge:developer"), [])
        self.assertEqual(self.turno(chamadas(Read=30, Bash=30), agente=None), [])

    def test_subagent_stop_nao_avisa(self):
        self.assertEqual(self.turno(chamadas(Read=30, Bash=30), evento="SubagentStop"), [])

    def test_cada_turno_conta_do_zero(self):
        self.assertEqual(len(self.turno(chamadas(Read=16))), 1)
        self.assertEqual(self.turno(chamadas(Read=2)), [])

    def test_aviso_ao_dono_sem_bloqueio(self):
        vigia.verificar(self.hook(), self.pasta)
        with open(self.transcricao, "a", encoding="utf-8") as f:
            f.write("".join(linha + "\n" for linha in chamadas(Bash=20)))
        saida = io.StringIO()
        with mock.patch.object(vigia, "versao_sumiu", lambda: False), \
                mock.patch.object(vigia, "aviso_time_parado", lambda _h, _r: None), contextlib.redirect_stdout(saida):
            vigia.principal(self.hook())
        mensagem = json.loads(saida.getvalue())
        self.assertNotIn("decision", mensagem)
        self.assertIn("teto-do-turno: 0 leituras e 20 comandos", mensagem["systemMessage"])
        self.assertIn("diagnóstico vira tarefa delegada", mensagem["systemMessage"])


if __name__ == "__main__":
    unittest.main()
