"""SEMAFORO-UNICO-PARA-QUALQUER-SUITE (E1.3011, PR-1): `bin/forge_semaforo.esperar_a_vez`, a função única do pedido da vez.

Cada ramo do contrato com um hook `pesado.py` de brinquedo que grava o argv e o cwd: "pega" (rc SAIDA_VEZ), "sem_vez" (outro
rc, prazo vencido, OSError, FORGE_SEMAFORO_ESPERA_S inválido) e "dispensada" (envio, hook ausente, link simbólico). O hook
vem sempre do plugin, nunca da pasta (E1.1457), e roda com o cwd na pasta (E1.1490). Ambiente montado do zero (AR-4).
"""
import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
_SPEC = importlib.util.spec_from_file_location("forge_semaforo_teste", RAIZ / "bin" / "forge_semaforo.py")
semaforo = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(semaforo)

HOOK = ("import json, os, pathlib, sys, time\n"
        "pathlib.Path(os.environ['REGISTRO']).write_text(json.dumps(dict(quem={quem!r}, argv=sys.argv[1:], cwd=os.getcwd())))\n"
        "time.sleep({dorme})\nsys.exit({rc})\n")


class EsperarAVez(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        self.plugin, self.pasta, self.registro = base / "plugin", base / "pasta", base / "registro.json"
        (self.plugin / "hooks").mkdir(parents=True)
        (self.pasta / "hooks").mkdir(parents=True)
        self.hook(self.pasta / "hooks" / "pesado.py", quem="pasta")
        ambiente = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(base / "home"),
                    "FORGE_MAQUINA": str(base / "maquina"), "XDG_RUNTIME_DIR": str(base), "REGISTRO": str(self.registro)}
        patcher = mock.patch.dict(os.environ, ambiente, clear=True)  # sem FORGE_ENTRADA nem FORGE_SEMAFORO_ESPERA_S herdados
        patcher.start()
        self.addCleanup(patcher.stop)

    def hook(self, caminho, quem="plugin", rc=0, dorme=0):
        caminho.write_text(HOOK.format(quem=quem, rc=rc, dorme=dorme))

    def chamado(self):
        return json.loads(self.registro.read_text()) if self.registro.exists() else None

    def vez(self, **env):
        with mock.patch.dict(os.environ, env):
            return semaforo.esperar_a_vez(self.plugin, self.pasta)

    def test_rc_saida_vez_e_pega_com_o_hook_do_plugin_na_pasta(self):
        self.hook(self.plugin / "hooks" / "pesado.py")
        self.assertEqual(self.vez(), semaforo.Vez("pega", ""))
        chamado = self.chamado()
        self.assertEqual(chamado["quem"], "plugin", "o hook vem do plugin, nunca da pasta (E1.1457)")
        self.assertEqual(chamado["argv"], ["--rodada"])
        self.assertEqual(Path(chamado["cwd"]).resolve(), self.pasta.resolve(), "a vez fica no registro da pasta (E1.1490)")

    def test_outro_rc_e_sem_vez_com_o_rc_na_causa(self):
        self.hook(self.plugin / "hooks" / "pesado.py", rc=semaforo.SAIDA_SANDBOX)
        self.assertEqual(self.vez(), semaforo.Vez("sem_vez", "saiu 3"))

    def test_prazo_vencido_e_sem_vez(self):
        self.hook(self.plugin / "hooks" / "pesado.py", dorme=30)
        self.assertEqual(self.vez(FORGE_SEMAFORO_ESPERA_S="0.5"), semaforo.Vez("sem_vez", "passou do prazo ou falhou"))

    def test_erro_ao_chamar_e_sem_vez(self):
        self.hook(self.plugin / "hooks" / "pesado.py")
        self.pasta = self.pasta / "nao-existe"  # cwd inexistente: OSError no subprocess
        self.assertEqual(self.vez(), semaforo.Vez("sem_vez", "passou do prazo ou falhou"))
        self.assertIsNone(self.chamado())

    def test_espera_invalida_e_sem_vez_sem_rodar_o_hook(self):
        self.hook(self.plugin / "hooks" / "pesado.py")
        self.assertEqual(self.vez(FORGE_SEMAFORO_ESPERA_S="x"), semaforo.Vez("sem_vez", "passou do prazo ou falhou"))
        self.assertIsNone(self.chamado())

    def test_sob_o_envio_e_dispensada_sem_rodar_o_hook(self):
        self.hook(self.plugin / "hooks" / "pesado.py", rc=4)
        self.assertEqual(self.vez(FORGE_ENTRADA="push"), semaforo.Vez("dispensada", ""))
        self.assertIsNone(self.chamado())

    def test_hook_ausente_e_dispensada(self):
        self.assertEqual(self.vez(), semaforo.Vez("dispensada", ""))
        self.assertIsNone(self.chamado(), "nem o da pasta roda")

    def test_hook_link_simbolico_e_dispensada_sem_rodar(self):
        real = self.plugin / "real.py"
        self.hook(real, rc=4)
        (self.plugin / "hooks" / "pesado.py").symlink_to(real)
        self.assertEqual(self.vez(), semaforo.Vez("dispensada", ""))
        self.assertIsNone(self.chamado())

    def test_contrato_do_modo_rodada(self):
        self.assertEqual((semaforo.SAIDA_VEZ, semaforo.SAIDA_SANDBOX, semaforo.SAIDA_SEM_VEZ), (0, 3, 4))
        self.assertEqual(semaforo.Vez._fields, ("estado", "causa"))


if __name__ == "__main__":
    unittest.main()
