"""GIT-FORA-DO-PONTO-UNICO (v048 E14.427): `pesado.branch_de` lê a branch pelo ponto único do git (`_comum.git`).

Fora dele, um GIT_DIR herdado fazia o hook ler a branch de outro repositório (a prioridade na fila e o "Aguardando o
dono" saíam da branch errada); falha do git devolve vazio, não o que ele escreveu.
"""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import types
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "tests"))
sys.path.insert(0, str(RAIZ / "hooks"))
import pesado  # noqa: E402
from ambiente_git import sem_manutencao  # noqa: E402
import test_hooks  # noqa: E402
import test_semaforo_carga  # noqa: E402
from test_pesado_v046 import HookFalso, pasta_temporaria  # noqa: E402


def repositorio(branch):
    """Repositório novo com um commit na `branch`."""
    pasta = Path(tempfile.mkdtemp())
    env = sem_manutencao({k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
                         | {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                            "GIT_COMMITTER_EMAIL": "t@t"})
    for args in (["init", "-q", "-b", branch], ["commit", "-q", "--allow-empty", "-m", "x"]):
        subprocess.run(["git", "-C", str(pasta), *args], check=True, capture_output=True, env=env)
    return pasta


class BranchDe(unittest.TestCase):
    def setUp(self):
        self.pasta = repositorio("melhoria/v0481-daqui")
        self.outra = repositorio("melhoria/v0470-de-outro")
        for p in (self.pasta, self.outra):
            self.addCleanup(shutil.rmtree, p, True)

    def test_le_a_branch_da_pasta(self):
        self.assertEqual(pesado.branch_de(self.pasta), "melhoria/v0481-daqui")

    def test_git_dir_herdado_nao_troca_o_repositorio(self):
        with mock.patch.dict(os.environ, {"GIT_DIR": str(self.outra / ".git")}):
            self.assertEqual(pesado.branch_de(self.pasta), "melhoria/v0481-daqui")

    def test_falha_do_git_devolve_vazio(self):
        with mock.patch.object(pesado, "git", return_value=(128, "HEAD")):
            self.assertEqual(pesado.branch_de(self.pasta), "")

    def test_pasta_fora_de_repositorio_devolve_vazio(self):
        fora = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, fora, True)
        self.assertEqual(pesado.branch_de(fora), "")


class CasamentoPeloPath(unittest.TestCase):
    """E14.1511 C4: as formas que o agente digita e passavam sem a vez; citar a ferramenta continua não contando."""

    def test_formas_do_path_do_python_e_do_bash_c_pesam(self):
        for comando in ("forge-mutante x.json", "python3 bin/forge-mutante x.json", "python3 -I -s bin/forge-testes --completa",
                        'bash -c "bin/forge-mutante x.json"', "sh -c 'cd /tmp && forge-mutante x.json'",
                        "TMPDIR=/t nohup forge-mutante x.json &", "bin/forge-mutante x.json"):
            with self.subTest(comando=comando):
                self.assertTrue(pesado.pesado(comando, pesado.PESADOS_DO_FORGE))

    def test_python_so_com_opcoes_nao_estoura(self):
        """E14.1522 PF-M11: `python3 -I` sem script termina a leitura das opções sem IndexError."""
        for comando in ("echo forge-mutante; python3 -I", "echo forge-mutante && python3 -I -s"):
            with self.subTest(comando=comando):
                self.assertFalse(pesado.pesado(comando, pesado.PESADOS_DO_FORGE))

    def test_citar_ou_usar_a_forma_leve_nao_pesa(self):
        for comando in ("echo forge-mutante", "grep forge-mutante x.py", "forge-mutante --listar", "python3 -c 'print(1)'",
                        "python3 bin/forge-testes --afetados", 'bash -c "echo forge-mutante"', "forge-mutante-x y"):
            with self.subTest(comando=comando):
                self.assertFalse(pesado.pesado(comando, pesado.PESADOS_DO_FORGE))


class FormasComOpcaoComArgumento(unittest.TestCase):
    """E1.12 (A2 da segurança, A3 do review, A1 do QA): `-W`, `-X`, `bash -ec` e `bash --norc -c` pesam; o legítimo não."""

    def test_python_com_opcao_que_leva_argumento_pesa(self):
        for comando in ("python3 -W ignore bin/forge-mutante x.json", "python3 -X dev bin/forge-mutante x.json",
                        "python3 -W error -X dev -I bin/forge-testes --completa", "python3 -x bin/forge-mutante x.json",
                        "python3 -Wignore bin/forge-mutante x.json"):
            with self.subTest(comando=comando):
                self.assertTrue(pesado.pesado(comando, pesado.PESADOS_DO_FORGE))

    def test_casca_com_opcao_junta_ou_longa_pesa(self):
        for comando in ('bash -ec "bin/forge-mutante x.json"', 'bash --norc -c "bin/forge-mutante x.json"',
                        "sh -ec 'forge-mutante x.json'", 'bash --norc --noprofile -c "bin/forge-testes --completa"',
                        'bash -o pipefail -c "bin/forge-mutante x.json"', 'bash -e -c "cd /tmp && forge-mutante x.json"'):
            with self.subTest(comando=comando):
                self.assertTrue(pesado.pesado(comando, pesado.PESADOS_DO_FORGE))

    def test_casca_com_opcao_mais_ou_junta_antes_do_c_pesa(self):
        """Review e QA A1, segurança A1-A4 (S1-S6): `+o`, `+e`, `-eo`, `-euo`, `-C`, `-c --` e `-c -e` rodam o texto."""
        for comando in ('bash +o posix -c "bin/forge-mutante x.json"', 'bash +o pipefail -c "bin/forge-mutante x.json"',
                        'bash +O extglob -c "bin/forge-mutante x.json"', 'bash +e -c "bin/forge-mutante x.json"',
                        'bash -euo pipefail -c "bin/forge-mutante x.json"', 'bash -eo pipefail -c "bin/forge-mutante x.json"',
                        'bash -C -c "bin/forge-mutante x.json"', 'bash -c -- "bin/forge-mutante x.json"',
                        'bash -c -e "bin/forge-mutante x.json"', 'bash -oO pipefail extglob -c "bin/forge-mutante x.json"',
                        'bash --rcfile /dev/null -c "bin/forge-mutante x.json"',
                        "python3 --check-hash-based-pycs default bin/forge-mutante x.json"):
            with self.subTest(comando=comando):
                self.assertTrue(pesado.pesado(comando, pesado.PESADOS_DO_FORGE))

    def test_casca_sem_texto_do_c_segue_leve(self):
        for comando in ("bash +c 'forge-mutante x.json'", "bash -e 'forge-mutante x.json'", "bash -C 'forge-mutante x.json'",
                        "bash -- 'forge-mutante x.json'", "echo x; bash -c --", "echo x; bash -c -e", "bash +o posix run.sh"):
            with self.subTest(comando=comando):
                self.assertFalse(pesado.pesado(comando, pesado.PESADOS_DO_FORGE))
        self.assertIsNone(pesado.texto_do_c(["-c", "--"], 0))
        self.assertIsNone(pesado.texto_do_c(["-c"], 0))

    def test_o_legitimo_segue_leve(self):
        for comando in ("python3 -W ignore bin/forge-mutante --listar", "python3 -X dev bin/forge-testes --afetados",
                        "python3 -W ignore -c 'print(1)'", "python3 -X dev -m unittest tests.test_forge",
                        'bash -ec "echo forge-mutante"', 'bash --norc -c "forge-mutante --listar"',
                        "bash -e bin/forge-mutante-x.sh", "bash --norc script.sh forge-mutante", "echo forge-mutante; bash -ec",
                        "echo forge-mutante; bash --norc -c", "echo forge-mutante; python3 -W ignore",
                        "echo forge-mutante; bash -o", "bash -- -c 'forge-mutante x.json'",
                        "bash run.sh -c 'forge-mutante x.json'"):
            with self.subTest(comando=comando):
                self.assertFalse(pesado.pesado(comando, pesado.PESADOS_DO_FORGE))


class EsperaPeloRelogio(unittest.TestCase):
    """E1.12 (A1 da segurança): o prazo da espera é o do relógio, abaixo do timeout do hooks.json; vencido, recusa (exit 2)."""

    def relogio(self, passo):
        """Um `time` falso: cada `sleep` adianta o `monotonic` em `passo` s, sem esperar de verdade."""
        agora = [1000.0]
        return types.SimpleNamespace(time=time.time, time_ns=time.time_ns, monotonic=lambda: agora[0],
                                     sleep=lambda s: agora.__setitem__(0, agora[0] + passo))

    def esperar(self, comando, espera, passo):
        pasta = pasta_temporaria(self)
        voltas = []
        real = pesado.fila_viva

        def fila(p):
            voltas.append(1)
            return real(p)
        env = {"FORGE_PESADO_ESPERA_S": str(espera), "FORGE_MAQUINA": str(pasta / "maquina")}
        with mock.patch.dict(os.environ, env), mock.patch.object(pesado, "time", self.relogio(passo)), \
                mock.patch.object(pesado, "ocupada", return_value=True), mock.patch.object(pesado, "fila_viva", fila), \
                contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            try:
                pesado.esperar_na_fila(HookFalso(pasta), pasta / "pesado.json", comando, "toolu_1")
            except SystemExit as erro:
                return erro.code, len(voltas)
        return 0, len(voltas)

    def test_a_volta_lenta_nao_estende_o_prazo(self):
        """Cada volta custa 100 s de relógio (flock e carga): com prazo de 1 s, só a primeira e a seguinte rodam; a conta de
        voltas de 0,5 s rodaria três."""
        codigo, voltas = self.esperar("bin/forge-testes --completa", 1, 100)
        self.assertEqual(codigo, 2, "o mutante e a suíte dirigida recusam ao passar do prazo")
        self.assertEqual(voltas, 2)

    def test_prazo_vencido_recusa_pelo_hook_e_o_comum_segue(self):
        codigo, _ = self.esperar("docker compose up -d", 1, 100)
        self.assertEqual(codigo, 0, "fora de PELOS_ARGUMENTOS segue com o aviso (REMOVER-TRAVA-PESADO)")

    def test_o_prazo_nunca_passa_do_timeout_menos_a_margem(self):
        with mock.patch.object(pesado, "ESPERA_S", 10_000), mock.patch.dict(os.environ, {"FORGE_PESADO_ESPERA_S": "10000"}):
            self.assertEqual(pesado.espera_s(), 10_000)
            self.assertEqual(pesado.prazo_s(), pesado.TIMEOUT_DO_HOOK_S - pesado.MARGEM_S)
        with mock.patch.dict(os.environ, {"FORGE_PESADO_ESPERA_S": "1"}):
            self.assertEqual(pesado.prazo_s(), 1)

    def test_o_espelho_do_timeout_e_o_do_hooks_json(self):
        d = json.loads((test_hooks.HOOKS / "hooks.json").read_text(encoding="utf-8"))  # o mapa de testes já roda test_hooks com o hooks.json
        limites = [h["timeout"] for g in d["hooks"]["PreToolUse"] for h in g["hooks"]
                   if any(a.endswith("/hooks/pesado.py") for a in h.get("args", []))]
        self.assertEqual(limites, [pesado.TIMEOUT_DO_HOOK_S])
        self.assertLessEqual(pesado.ESPERA_S, pesado.TIMEOUT_DO_HOOK_S - pesado.MARGEM_S)
        self.assertGreater(pesado.MARGEM_S, 0)

    def test_o_texto_nao_diz_que_o_hook_nunca_recusa(self):
        for arquivo in ("hooks/pesado.py", "tests/test_hooks.py"):
            texto = (RAIZ / arquivo).read_text(encoding="utf-8")
            with self.subTest(arquivo=arquivo):
                self.assertNotIn("o hook nunca recusa", texto)
                self.assertNotIn("pesado nunca recusa", texto)
                self.assertNotIn("e o pesado (E14.588: espera e segue) avisam, nunca bloqueiam", texto)


class ErroInternoNaRodada(test_semaforo_carga.PastaDeBrinquedo):
    """E1.3553 (PESADO-RODADA-ERRO-INTERNO-LIBERA): o erro interno do `--rodada` saía 0, o código da vez pega, e duas rodadas
    corriam juntas. O erro é de verdade: a trava do projeto ilegível ou a pasta da máquina aberta ao grupo."""

    def quebrar(self, onde, conteudo="{"):
        if onde == "trava":
            run = self.pasta / ".forge" / "run"
            run.mkdir(parents=True)
            (run / "pesado.json").write_text(conteudo)
        else:
            Path(self.env["FORGE_MAQUINA"]).mkdir(exist_ok=True)
            Path(self.env["FORGE_MAQUINA"]).chmod(0o755)

    def hook(self, *args, plugin=RAIZ, entrada="", prazo=60):
        return subprocess.run([sys.executable, "-s", "-E", str(plugin / "hooks" / "pesado.py"), *args], cwd=self.pasta,
                              env=self.env, input=entrada, capture_output=True, text=True, timeout=prazo)

    def erros(self):
        log = self.pasta / ".forge" / "run" / "erros.log"
        return log.read_text(encoding="utf-8").splitlines() if log.exists() else []

    def test_controle_sem_erro_a_rodada_pega_a_vez(self):
        r = self.hook("--rodada")
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        self.assertEqual(self.erros(), [])

    def test_erro_no_meio_da_rodada_sai_sem_vez(self):
        for vezes, (onde, erro) in enumerate((("trava", "JSONDecodeError"), ("maquina", "não é só do usuário")), 1):
            with self.subTest(onde=onde):
                self.quebrar(onde)
                r = self.hook("--rodada")
                self.assertEqual(r.returncode, test_semaforo_carga.semaforo.SAIDA_SEM_VEZ, r.stderr)
                self.assertIn("R-TETO: sem a vez: erro interno", r.stderr)
                self.assertEqual(len(self.erros()), vezes, "o erro fica no erros.log")
                self.assertIn(erro, self.erros()[-1])

    def test_erro_de_outra_classe_tambem_sai_sem_vez(self):
        """A captura vale para qualquer `Exception`: a trava com um pid que não cabe no `pid_t` faz o `os.kill` levantar
        OverflowError, nem ValueError nem OSError."""
        self.quebrar("trava", '{"pid": 100000000000000000000000000000}')
        r = self.hook("--rodada")
        self.assertEqual(r.returncode, test_semaforo_carga.semaforo.SAIDA_SEM_VEZ, r.stderr)
        self.assertIn("sem a vez: erro interno (OverflowError)", r.stderr)
        self.assertEqual(len(self.erros()), 1, "o erro fica no erros.log, uma vez só")

    def test_registro_que_nao_termina_nao_segura_a_rodada(self):
        """O erros.log é um FIFO sem leitor: abri-lo para escrita espera para sempre, e só o vigia do registro o corta."""
        self.quebrar("trava")
        os.mkfifo(self.pasta / ".forge" / "run" / "erros.log")
        try:
            r = self.hook("--rodada", prazo=15)
        except subprocess.TimeoutExpired:
            self.fail("a rodada ficou presa no registro do erro")
        self.assertEqual(r.returncode, test_semaforo_carga.semaforo.SAIDA_SEM_VEZ, r.stderr)
        self.assertIn("sem a vez: erro interno (JSONDecodeError)", r.stderr)

    def test_aviso_que_nao_grava_nao_devolve_o_erro_ao_executar(self):
        """O rc não separa os casos: com o stderr cheio, o Python sai 120 ao esvaziá-lo. O 2.º registro no erros.log separa."""
        self.quebrar("trava")
        with open("/dev/full", "w", encoding="utf-8") as cheio:
            r = subprocess.run([sys.executable, "-s", "-E", str(RAIZ / "hooks" / "pesado.py"), "--rodada"], cwd=self.pasta,
                               env=self.env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=cheio, timeout=60)
        self.assertNotEqual(r.returncode, test_semaforo_carga.semaforo.SAIDA_VEZ)
        self.assertEqual(len(self.erros()), 1, "o erro do aviso chegou ao executar, que libera")
        self.assertIn("JSONDecodeError", self.erros()[0])

    def test_o_cliente_le_o_erro_como_sem_vez(self):
        self.quebrar("trava")
        saidas, _ = self.rodar(clientes=2)
        self.assertEqual([(estado, causa) for _, estado, causa, _ in saidas], [("sem_vez", "saiu 4")] * 2, saidas)
        self.assertEqual(self.intervalos(), [], "rodada começada sem a vez")

    def test_o_hook_comum_com_o_mesmo_erro_segue_liberando(self):
        self.quebrar("trava")
        evento = {"tool_name": "Bash", "hook_event_name": "PreToolUse", "tool_use_id": "toolu_1", "cwd": str(self.pasta),
                  "tool_input": {"command": "bin/forge-testes --completa"}}
        r = self.hook(entrada=json.dumps(evento))
        self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""))
        self.assertEqual(len(self.erros()), 1, "controle: o erro aconteceu, e uma vez só")

    def test_contrato_sem_uma_saida_falha_antes_de_pedir_a_vez(self):
        """O plugin é uma cópia dos hooks com um módulo do contrato de brinquedo, uma pasta por caso (sem `.pyc` do anterior)."""
        saidas = {"SAIDA_VEZ": 0, "SAIDA_SANDBOX": 3, "SAIDA_SEM_VEZ": 4}
        for falta in saidas:
            with self.subTest(falta=falta):
                self.plugin = self.pasta.parent / falta
                shutil.copytree(RAIZ / "hooks", self.plugin / "hooks", ignore=shutil.ignore_patterns("__pycache__"))
                contrato = self.plugin / "bin" / "forge_semaforo.py"
                contrato.parent.mkdir()
                contrato.write_text("".join(f"{nome} = {rc}\n" for nome, rc in saidas.items() if nome != falta))
                r = self.hook("--rodada", plugin=self.plugin)
                self.assertEqual(r.returncode, 1, r.stderr)
                self.assertIn(f"contrato do --rodada sem {falta} em", r.stderr)
                self.assertFalse(Path(self.env["FORGE_MAQUINA"]).exists(), "a vez nem chegou a ser pedida")


if __name__ == "__main__":
    unittest.main()
