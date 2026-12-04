"""I-241 (v049, E1.97): a reserva de agente gravada noutro namespace de PID (o container recriado) segurava a vaga e a branch até o
prazo (~1h30), porque `sessao_morta` não prova a morte com outro namespace. Agora o hook regrava, a cada evento, a `vida` dos
registros do próprio namespace; o registro de outro namespace cuja `vida` passou de `VIDA_S` conta como de sessão morta (sai de
`agentes` e, com brief, vai a `interrompidos`). Nunca sai: o de `vida` recente, o sem `vida` (registro antigo), o de `vida` fora
da forma, e nenhum quando o `/proc` não é o do próprio namespace (o sandbox do Bash, `proc_proprio`)."""
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI.parent / "hooks"))
import agentes  # noqa: E402
from test_agentes_interrompidos import AID, Base, SESSAO  # noqa: E402

NS_AQUI = "pid:[4026530001]"
NS_VELHO = "pid:[4026532770]"


class Cenario(Base):
    def setUp(self):
        super().setUp()
        for patch in (mock.patch.object(agentes, "namespace_de_pid", return_value=NS_AQUI),
                      mock.patch.object(agentes, "proc_proprio", return_value=True)):
            patch.start()
            self.addCleanup(patch.stop)

    def velho(self, **campos):
        return self.registro(pidns=NS_VELHO, vida=self.agora - agentes.VIDA_S - 60, **campos)

    def sobra(self, registro):
        return agentes.vigentes([registro], self.agora, 2 * 3600)


class OutroNamespace(Cenario):
    def test_outro_namespace_sem_vida_ha_meia_hora_vai_para_interrompidos(self):
        self.semear([self.velho()])
        self.evento()
        estado = self.gravado()
        self.assertEqual(estado["agentes"], [])
        (item,) = estado["interrompidos"]
        self.assertEqual((item["id"], item["sessao"], item["motivo"], item["escrita"]), (AID, SESSAO, "sessao", ["melhoria/x"]))

    def test_vida_recente_de_outro_namespace_fica(self):
        registro = self.registro(pidns=NS_VELHO, vida=self.agora - agentes.VIDA_S + 60)
        self.assertEqual(self.sobra(registro), [registro])

    def test_a_fronteira_do_prazo_da_vida(self):
        self.assertEqual(self.sobra(self.registro(pidns=NS_VELHO, vida=self.agora - agentes.VIDA_S)), [])
        perto = self.registro(pidns=NS_VELHO, vida=self.agora - agentes.VIDA_S + 1)
        self.assertEqual(self.sobra(perto), [perto])

    def test_sem_vida_ou_vida_fora_da_forma_fica(self):
        for vida in (None, True, False, "0", float("nan"), float("inf"), float("-inf"), 10 ** 400, [0]):
            with self.subTest(vida=vida):
                registro = self.registro(pidns=NS_VELHO, vida=vida)
                if vida is None:
                    registro.pop("vida")
                self.assertEqual(self.sobra(registro), [registro])

    def test_vida_no_futuro_fica(self):
        registro = self.registro(pidns=NS_VELHO, vida=self.agora + 3600)
        self.assertEqual(self.sobra(registro), [registro])

    def test_no_sandbox_do_bash_outro_namespace_nunca_sai(self):
        with mock.patch.object(agentes, "proc_proprio", return_value=False):
            registro = self.velho()
            self.assertEqual(self.sobra(registro), [registro])

    def test_sem_namespace_atual_nada_sai(self):
        with mock.patch.object(agentes, "namespace_de_pid", return_value=None):
            registro = self.velho()
            self.assertEqual(self.sobra(registro), [registro])

    def test_registro_sem_namespace_gravado_fica(self):
        registro = self.velho()
        registro.pop("pidns")
        self.assertEqual(self.sobra(registro), [registro])

    def test_mesmo_namespace_com_sessao_viva_fica_mesmo_com_vida_velha(self):
        registro = self.registro(pidns=NS_AQUI, pid=os.getpid(), vida=self.agora - 10 * agentes.VIDA_S)
        self.assertEqual(self.sobra(registro), [registro])


    def test_a_hora_do_evento_vale_para_a_vida(self):
        depois = self.agora + agentes.VIDA_S + 60
        registro = self.registro(pidns=NS_VELHO, vida=self.agora)
        self.assertEqual(agentes.vigentes([registro], depois, 2 * 3600), [])
        self.assertEqual([c["id"] for c in agentes.caidos_da_sessao([registro], depois, 2 * 3600)], [AID])

    def test_sem_hora_vale_o_relogio(self):
        self.assertTrue(agentes.sessao_morta(self.velho()))
        self.assertFalse(agentes.sessao_morta(self.registro(pidns=NS_VELHO, vida=self.agora)))


class Carimbo(Cenario):
    def test_o_evento_regrava_a_vida_so_do_proprio_namespace(self):
        meu = self.registro(id=None, pidns=NS_AQUI, pid=os.getpid(), vida=self.agora - 600, tipo="forge:qa", descricao="meu")
        outro = self.registro(pidns=NS_VELHO, vida=self.agora - 600)
        self.semear([meu, outro])
        self.evento("SubagentStop", agent_id="a" + "1" * 16)
        gravados = {a["pidns"]: a for a in self.gravado()["agentes"]}
        self.assertGreaterEqual(gravados[NS_AQUI]["vida"], self.agora)
        self.assertAlmostEqual(gravados[NS_VELHO]["vida"], self.agora - 600, delta=1)

    def test_a_vida_regravada_segura_o_registro_no_container_novo(self):
        meu = self.registro(id=None, pidns=NS_AQUI, pid=os.getpid(), vida=self.agora - 10 * agentes.VIDA_S)
        self.semear([meu])
        self.evento("SubagentStop", agent_id="a" + "1" * 16)
        with mock.patch.object(agentes, "namespace_de_pid", return_value="pid:[4026539999]"):
            (gravado,) = self.gravado()["agentes"]
            self.assertEqual(self.sobra(gravado), [gravado])


class ProcProprio(unittest.TestCase):
    def pid_do_proc(self):
        return int(Path("/proc/self/stat").read_text(encoding="utf-8").split(" ", 1)[0])

    @unittest.skipUnless(Path("/proc/self/stat").exists(), "sem /proc")
    def test_pid_do_proc_igual_ao_do_processo(self):
        with mock.patch.object(agentes.os, "getpid", return_value=self.pid_do_proc()):
            self.assertTrue(agentes.proc_proprio())

    @unittest.skipUnless(Path("/proc/self/stat").exists(), "sem /proc")
    def test_pid_do_proc_diferente_e_o_sandbox(self):
        with mock.patch.object(agentes.os, "getpid", return_value=self.pid_do_proc() + 1):
            self.assertFalse(agentes.proc_proprio())

    def test_proc_ilegivel_nao_prova(self):
        with mock.patch.object(agentes.Path, "read_text", side_effect=OSError("sem /proc")):
            self.assertFalse(agentes.proc_proprio())


if __name__ == "__main__":
    unittest.main()
