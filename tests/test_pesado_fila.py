"""Orkastery 5 (0.44.2): o hook `pesado` espera a vez numa fila flock em vez de bloquear na hora; a versão em curso (a menor)
passa na frente; o teto vencido segue sem a vez, com um aviso que diz a posição (E14.588; fixtures em tests/hooks/pesado)."""
import contextlib
import fcntl
import io
import json
import os
import subprocess
import sys
import threading
import time
import types
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "hooks"))
sys.path.insert(0, str(RAIZ / "tests"))
import _comum  # noqa: E402
import _maquina  # noqa: E402
import pesado  # noqa: E402
import test_semaforo_carga  # noqa: E402 - o módulo, não a classe: importada, ela rodaria aqui de novo
from test_hooks import PESADOS_DA_STACK, Fixture, ambiente_limpo, lancador  # noqa: E402


class Fila(unittest.TestCase):
    def test_prioridade_pela_versao_da_branch(self):
        self.assertLess(pesado.prioridade("melhoria/v0442"), pesado.prioridade("melhoria/v0450"))
        self.assertLess(pesado.prioridade("melhoria/v0450-adotar"), pesado.prioridade("melhoria/sem-versao"))
        self.assertEqual(pesado.prioridade("develop"), pesado.SEM_VERSAO)
        self.assertLess(pesado.prioridade("melhoria/v045"), pesado.prioridade("melhoria/v0451"))

    def test_fila_anda_pela_prioridade_e_descarta_a_morta(self):
        import tempfile
        pasta = Path(tempfile.mkdtemp(prefix="forge-fila-")) / "pesado.fila"
        tarde, f1 = pesado.entrar_na_fila(pasta, pesado.prioridade("melhoria/v0450"))
        cedo, f2 = pesado.entrar_na_fila(pasta, pesado.prioridade("melhoria/v0442"))
        morta = pasta / "000001-1-1"
        morta.write_text("")
        self.assertEqual(pesado.fila_viva(pasta), [cedo, tarde], "a versão em curso na frente; a sem flock sai")
        self.assertFalse(morta.exists())
        f1.close()
        f2.close()

    def test_quem_esta_na_fila_tem_a_vez_mesmo_livre(self):
        import tempfile
        tmp = Path(tempfile.mkdtemp(prefix="forge-pesado-fila-"))
        dados = json.loads((RAIZ / "tests/hooks/pesado/teto-diz-a-posicao.json").read_text(encoding="utf-8"))
        raiz, entrada = Fixture(RAIZ / "tests/hooks/pesado/teto-diz-a-posicao.json", dados).montar(tmp, os.getpid())
        trava = next(p for p in (raiz / ".forge" / "run", raiz / ".git" / "forge" / "run") if (p / "pesado.json").exists())
        (trava / "pesado.json").unlink()
        env = dict(ambiente_limpo(), FORGE_PESADO_ESPERA_S="1")
        _, preso = pesado.entrar_na_fila(Path(env["FORGE_MAQUINA"]) / "pesado.fila", 0)  # MP4: a fila é da máquina
        self.addCleanup(preso.close)
        r = subprocess.run(lancador("pesado"), input=json.dumps(entrada), cwd=raiz, env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, "livre, mas outro está na fila na frente: espera o teto e segue (E14.588)")
        self.assertIn("segue sem a vez", r.stderr)
        self.assertIn("posição 2 de 2", r.stderr)

    def test_espera_a_vez_e_pega_quando_solta(self):
        import tempfile
        tmp = Path(tempfile.mkdtemp(prefix="forge-pesado-espera-"))
        outro = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
        self.addCleanup(outro.kill)
        dados = json.loads((RAIZ / "tests/hooks/pesado/teto-diz-a-posicao.json").read_text(encoding="utf-8"))
        raiz, entrada = Fixture(RAIZ / "tests/hooks/pesado/teto-diz-a-posicao.json", dados).montar(tmp, outro.pid)
        trava = next(p for p in (raiz / ".forge" / "run", raiz / ".git" / "forge" / "run") if (p / "pesado.json").exists()) / "pesado.json"
        env = dict(ambiente_limpo(), FORGE_PESADO_ESPERA_S="20")
        threading.Timer(1.5, trava.unlink).start()
        t0 = time.monotonic()
        r = subprocess.run(lancador("pesado"), input=json.dumps(entrada), cwd=raiz, env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertGreater(time.monotonic() - t0, 1.0, "esperou a vez em vez de recusar")
        self.assertIn("toolu_9", trava.read_text(encoding="utf-8"))


class TravaDeVinteMinutos(unittest.TestCase):
    """MAQ-I9 (fatia 2): com o PID vivo, a trava de outra sessão vale até TRAVA_S = 1.200 s (a suíte em série vai a 693 s);
    ocupada, a vez é pela fila (Orkastery 5), e `expiracao_horas` menor ainda limita."""

    def rodar(self, idade, horas=None):
        import tempfile
        outro = subprocess.Popen([sys.executable, "-I", "-c", "import time; time.sleep(60)"], env=ambiente_limpo())
        self.addCleanup(outro.wait)
        self.addCleanup(outro.kill)
        caminho = RAIZ / "tests/hooks/pesado/teto-diz-a-posicao.json"
        dados = json.loads(caminho.read_text(encoding="utf-8"))
        dados["estado"]["pesado.json"]["desde"] = f"{{agora-{idade}}}"
        if horas is not None:
            dados["config"] = {"pesados": PESADOS_DA_STACK, "expiracao_horas": horas}
        raiz, entrada = Fixture(caminho, dados).montar(Path(tempfile.mkdtemp(prefix="forge-pesado-1200-")), outro.pid)
        env = dict(ambiente_limpo(), FORGE_PESADO_ESPERA_S="1")
        r = subprocess.run(lancador("pesado"), input=json.dumps(entrada), cwd=raiz, env=env, capture_output=True, text=True, timeout=60)
        trava = next(p for p in (raiz / ".forge" / "run", raiz / ".git" / "forge" / "run") if (p / "pesado.json").exists())
        return r, (trava / "pesado.json").read_text(encoding="utf-8")

    def test_pid_vivo_ha_mais_de_10_min_segue_ocupado_e_vai_para_a_fila(self):
        r, trava = self.rodar(700)
        self.assertEqual(r.returncode, 0, r.stderr)  # E14.588: espera o teto e segue sem a vez
        self.assertIn("segue sem a vez", r.stderr)
        self.assertIn("há 11 min", r.stderr)
        self.assertIn("posição 1 de 1", r.stderr)
        self.assertNotIn("toolu_9", trava)

    def test_pid_vivo_ha_mais_de_20_min_solta(self):
        r, trava = self.rodar(1300)
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        self.assertIn("toolu_9", trava)

    def test_expiracao_menor_limita_os_20_min(self):
        r, trava = self.rodar(1000, horas=0.25)  # 900 s de `expiracao_horas` valem sobre os 1.200 s
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        self.assertIn("toolu_9", trava)


class FilaDeVerdade(unittest.TestCase):
    """E14.1511 C1 (ordem do dono 03/12): o mutante e a suíte dirigida, vencido o teto, recusam (exit 2, com a posição); não passam."""

    def rodar(self, comando):
        import tempfile
        outro = subprocess.Popen([sys.executable, "-I", "-c", "import time; time.sleep(60)"], env=ambiente_limpo())
        self.addCleanup(outro.wait)
        self.addCleanup(outro.kill)
        caminho = RAIZ / "tests/hooks/pesado/teto-diz-a-posicao.json"
        dados = json.loads(caminho.read_text(encoding="utf-8"))
        dados["config"] = {"pesados": ["bin/forge-mutante", "npx playwright"]}
        dados["entrada"]["tool_input"]["command"] = comando
        raiz, entrada = Fixture(caminho, dados).montar(Path(tempfile.mkdtemp(prefix="forge-pesado-fila-")), outro.pid)
        env = dict(ambiente_limpo(), FORGE_PESADO_ESPERA_S="1")
        return subprocess.run(lancador("pesado"), input=json.dumps(entrada), cwd=raiz, env=env, capture_output=True, text=True, timeout=60)

    def test_mutante_na_fila_recusa_no_teto(self):
        r = self.rodar("bin/forge-mutante x.json")
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("R-TETO: na fila, posição 1 de 1", r.stderr)
        self.assertIn("tente de novo", r.stderr)

    def test_mutante_pelo_path_tambem_recusa(self):
        self.assertEqual(self.rodar("forge-mutante x.json").returncode, 2)

    def test_outra_tarefa_pesada_segue_com_o_aviso(self):
        r = self.rodar("npx playwright test")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("segue sem a vez", r.stderr)


class TravaInternaComPrazo(test_semaforo_carga.PastaDeBrinquedo):
    """E900.1364 (decisão do dono): a trava interna presa por outro processo além do prazo da fila recusa a tarefa pesada, em vez
    de prender o hook até o runtime o matar e o comando rodar sem a vez."""
    COMUM = "python3 scripts/suite-paralela.py"  # pesada fora de PELOS_ARGUMENTOS: no teto da fila segue com aviso

    def setUp(self):
        super().setUp()
        self.env["FORGE_PESADO_ESPERA_S"] = "240"
        self.agora = 1000.0
        self.ao_dormir = lambda: None
        self.presa = None
        self.saida, self.erro = io.StringIO(), io.StringIO()

    def evento(self, nome="PreToolUse", comando=COMUM):
        return {"tool_name": "Bash", "hook_event_name": nome, "tool_use_id": "toolu_1", "cwd": str(self.pasta),
                "tool_input": {"command": comando}}

    def dormir(self, s):
        self.agora += s
        self.ao_dormir()

    @contextlib.contextmanager
    def relogio_falso(self):
        """O hook no mesmo processo: cada `sleep` adianta o relógio sem esperar. O flock é por arquivo aberto, então a trava
        que o teste segura prende o hook como a de outro processo."""
        falso = types.SimpleNamespace(time=time.time, time_ns=time.time_ns, monotonic=lambda: self.agora, sleep=self.dormir)
        with mock.patch.dict(os.environ, self.env, clear=True), mock.patch.object(pesado, "time", falso), \
                contextlib.redirect_stdout(self.saida), contextlib.redirect_stderr(self.erro):
            yield

    def novo_hook(self, **evento):
        hook = _comum.Hook("pesado")
        hook.entrada = self.evento(**evento)
        hook.projeto(hook.cwd(), clone_do_forge=True)
        return hook

    def prender(self, sim):
        """Prende (ou solta) a trava da máquina agora; repetir não muda nada."""
        if sim and self.presa is None:
            self.presa = open(_maquina.pasta() / ".trava", "a", encoding="utf-8")  # noqa: SIM115 - fica preso até soltar
            self.addCleanup(self.presa.close)
            fcntl.flock(self.presa, fcntl.LOCK_EX | fcntl.LOCK_NB)
        elif not sim and self.presa is not None:
            self.presa.close()
            self.presa = None

    def principal(self, **evento):
        """(código de saída, segundos do relógio falso)."""
        partida = self.agora
        try:
            pesado.principal(self.novo_hook(**evento))
        except SystemExit as fim:
            return fim.code, self.agora - partida
        return 0, self.agora - partida

    def vez(self):
        arquivo = self.novo_hook().run() / "pesado.json"
        return arquivo.read_text(encoding="utf-8") if arquivo.exists() else ""

    def segurar(self, caminho):
        """Outro processo segura o flock de `caminho`; volta depois de ele o ter."""
        codigo = ("import fcntl, sys, time; f = open(sys.argv[1], 'a'); fcntl.flock(f, fcntl.LOCK_EX); "
                  "print('presa', flush=True); time.sleep(120)")
        p = subprocess.Popen([sys.executable, "-I", "-c", codigo, str(caminho)], env=self.env, stdout=subprocess.PIPE, text=True)
        self.addCleanup(p.stdout.close)
        self.addCleanup(p.wait)
        self.addCleanup(p.kill)
        self.assertEqual(p.stdout.readline(), "presa\n")
        return p

    def rodar_hook(self):
        return subprocess.run([sys.executable, "-s", "-E", str(RAIZ / "hooks" / "pesado.py")], cwd=self.pasta, text=True,
                              env={**self.env, "FORGE_PESADO_ESPERA_S": "0"}, input=json.dumps(self.evento()),
                              capture_output=True, timeout=30)

    def test_presa_por_processo_vivo_recusa_e_por_morto_nao_prende(self):
        maquina = Path(self.env["FORGE_MAQUINA"])
        maquina.mkdir(mode=0o700)
        dono = self.segurar(maquina / ".trava")
        try:
            r = self.rodar_hook()
        except subprocess.TimeoutExpired:
            self.fail("o hook ficou preso na trava interna")
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("R-TETO: sem a vez, a tarefa pesada não roda: trava interna da fila presa por outro processo; tente de novo.",
                      r.stderr)
        self.assertIn(f"({maquina / '.trava'})", r.stderr)
        self.assertNotIn("toolu_1", self.vez_no_disco())
        dono.kill()
        dono.wait()
        r = self.rodar_hook()
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        self.assertIn("toolu_1", self.vez_no_disco())

    def vez_no_disco(self):
        with mock.patch.dict(os.environ, self.env, clear=True):
            return self.vez()

    def test_cada_uma_das_duas_travas_presa_recusa_no_prazo(self):
        with self.relogio_falso():
            for nome, trava in (("projeto", self.novo_hook().trava), ("maquina", _maquina.trava)):
                with self.subTest(trava=nome), trava():
                    codigo, passou = self.principal()
                    self.assertEqual(codigo, 2)
                    self.assertGreaterEqual(passou, 240, "o prazo é o da fila")
                    self.assertLess(passou, 240 + pesado.FOLGA_DA_TRAVA_S + 1)
            self.assertEqual(self.vez(), "")

    def test_solta_no_ultimo_instante_pega_a_vez(self):
        with self.relogio_falso():
            self.prender(True)
            fim = self.agora + 240 + pesado.FOLGA_DA_TRAVA_S
            self.ao_dormir = lambda: self.prender(self.agora < fim)
            self.assertEqual(self.principal()[0], 0, self.erro.getvalue())
            self.assertGreaterEqual(self.agora, fim, "controle: a trava só saiu no fim do prazo")
            self.assertIn("toolu_1", self.vez())

    def test_ocupada_um_instante_na_ultima_volta_nao_vira_recusa(self):
        """O prazo da fila acabou, e outro hook segura a trava por 1 s: a comum segue com o aviso, como antes."""
        with self.relogio_falso(), mock.patch.object(pesado, "ocupada", return_value=True):
            fim = self.agora + 240
            self.ao_dormir = lambda: self.prender(fim <= self.agora < fim + 1)
            codigo, passou = self.principal()
        self.assertEqual(codigo, 0, self.erro.getvalue())
        self.assertGreaterEqual(passou, 241)
        self.assertIn("segue sem a vez", self.erro.getvalue())

    def test_senha_mais_trava_dividem_um_prazo_so_abaixo_do_timeout(self):
        """A trava da entrada demora 100 s, a fila anda mais 100 s e a trava prende de novo: a soma não passa do prazo."""
        with self.relogio_falso(), mock.patch.object(pesado, "ocupada", return_value=True), \
                mock.patch.object(pesado, "ESPERA_S", 10_000):
            os.environ["FORGE_PESADO_ESPERA_S"] = "10000"  # o `patch.dict` do relógio falso desfaz
            partida = self.agora
            self.prender(True)
            self.ao_dormir = lambda: self.prender(not 100 <= self.agora - partida < 200)
            codigo, passou = self.principal()
            self.assertEqual(codigo, 2, self.erro.getvalue())
            self.assertIn("trava interna da fila presa", self.erro.getvalue())
            self.assertGreater(passou, 200)
            self.assertLess(passou, pesado.TIMEOUT_DO_HOOK_S - 10, "sobra tempo para sair antes de o runtime matar o hook")
            self.assertEqual(list((_maquina.pasta() / "pesado.fila").iterdir()), [], "a recusa tira a senha da fila")

    def test_na_rodada_sai_sem_vez(self):
        contrato = types.SimpleNamespace(SAIDA_SEM_VEZ=4)
        with self.relogio_falso(), mock.patch.object(pesado, "RODADA", True), mock.patch.object(pesado, "CONTRATO", contrato), \
                _maquina.trava():
            self.assertEqual(self.principal()[0], 4)
        self.assertIn("R-TETO: sem a vez: trava interna da fila presa por outro processo. Saída 4", self.erro.getvalue())

    def test_ao_soltar_a_vez_avisa_registra_e_nao_recusa(self):
        with self.relogio_falso():
            self.assertEqual(self.principal()[0], 0)
            self.assertIn("toolu_1", self.vez(), "controle: a vez foi pega")
            with _maquina.trava():
                codigo, passou = self.principal(nome="PostToolUse")
            self.assertEqual(codigo, 0, "o comando já rodou: não há o que recusar")
            self.assertGreaterEqual(passou, pesado.PRAZO_DO_POST_S)
            self.assertLess(passou, pesado.PRAZO_DO_POST_S + 1)
            self.assertIn("a vez não foi solta", json.loads(self.saida.getvalue())["systemMessage"])
            self.assertEqual(self.erro.getvalue(), "")
            self.assertIn("TimeoutError: trava interna", (self.novo_hook().run() / "erros.log").read_text(encoding="utf-8"))
            self.assertIn("toolu_1", self.vez())
            self.assertEqual(self.principal(nome="PostToolUse"), (0, 0.0))
            self.assertNotIn("toolu_1", self.vez(), "com a trava livre, solta como antes")

    def test_prazo_de_soltar_cabe_no_timeout_do_hooks_json(self):
        grupos = json.loads((RAIZ / "hooks" / "hooks.json").read_text(encoding="utf-8"))["hooks"]
        limites = [h["timeout"] for e in pesado.EVENTOS - {"PreToolUse"} for g in grupos[e] for h in g["hooks"]
                   if any(a.endswith("/hooks/pesado.py") for a in h.get("args", []))]
        self.assertEqual(len(limites), 3)
        self.assertLessEqual(pesado.PRAZO_DO_POST_S, min(limites) - 3)

    def test_o_caminho_na_recusa_sai_sem_caractere_de_controle(self):
        with self.relogio_falso(), self.assertRaises(SystemExit):
            pesado.sem_a_trava(self.novo_hook(), "/a\x1b[2Jb/.trava", False)
        self.assertIn("(/a[2Jb/.trava)", self.erro.getvalue())

    def test_comando_leve_nao_espera_a_trava(self):
        with self.relogio_falso(), _maquina.trava():
            self.assertEqual(self.principal(comando="git status"), (0, 0.0))


if __name__ == "__main__":
    unittest.main()
