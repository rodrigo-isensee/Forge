"""VD3-GUARDA-SEM-PROVA-FORA-DE-WT, corte 1: o doutor guarda em `~/.forge/maquina/versao-nova.json` a prova de atraso da consulta
do dia, uma entrada por versão do plugin. S5, S9, S10, S11 e S17 são os ataques da lista da segurança.
A pasta da máquina é sempre uma temporária (`FORGE_MAQUINA`), nunca a real; a consulta é trocada, sem rede."""
import contextlib
import fcntl
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
HOOKS, BIN = RAIZ / "hooks", RAIZ / "bin"
DIA, VELHA, NOVA = "2026-12-28", "0.50.7", "0.50.9"
ENTRADA = {"defasado": True, "atual": VELHA, "ultima": NOVA}
DE_OUTRA = {"0.49.0": {"defasado": True, "atual": "0.49.0", "ultima": NOVA}}
# Outra sessão, noutro processo: grava e apaga a prova da versão que recebe, muitas vezes, e termina gravando.
OUTRA_SESSAO = """import sys
sys.path[:0] = sys.argv[1:3]
import _maquina
import doutor
class Hook:
    def registrar_erro(self, erro):
        raise erro
doutor.ESPERA_DA_MAQUINA = 60
atraso = {"estado": "defasada", "atual": sys.argv[3], "ultima": "0.50.9"}
print("pronta", flush=True)
sys.stdin.readline()
for _ in range(50):
    doutor.gravar_prova_na_maquina(Hook(), atraso)
    if sys.argv[3] not in _maquina.ler(doutor.PROVA_DA_MAQUINA):
        sys.exit("a outra sessão apagou a entrada desta")
    doutor.gravar_prova_na_maquina(Hook(), {**atraso, "estado": "em_dia"})
doutor.gravar_prova_na_maquina(Hook(), atraso)
"""


class HookFalso:
    """O `hook` do doutor no mesmo processo, com o `.forge/run` do projeto numa pasta temporária."""
    def __init__(self, run):
        self._run, self.travado, self.erros = run, False, []

    def run(self):
        return self._run

    @contextlib.contextmanager
    def trava(self):
        self.travado = True
        try:
            yield
        finally:
            self.travado = False

    def registrar_erro(self, erro):
        self.erros.append(erro)


class ProvaNaMaquina(unittest.TestCase):
    def setUp(self):
        sys.path[:0] = [str(HOOKS), str(BIN)]
        self.addCleanup(lambda: [sys.path.remove(str(p)) for p in (HOOKS, BIN)])
        import _maquina
        import doutor
        import forge_versoes
        self.modulo, self.doutor, self.versoes = _maquina, doutor, forge_versoes
        self.tmp = Path(tempfile.mkdtemp(prefix="vd3-prova-maquina-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.maquina = self.tmp / "maquina"
        self.maquina.mkdir(mode=0o700)
        self.arquivo = self.maquina / "versao-nova.json"
        self.ambiente = {"PATH": os.environ["PATH"], "HOME": str(self.tmp), "FORGE_MAQUINA": str(self.maquina)}
        self.trocar(mock.patch.dict(os.environ, self.ambiente, clear=True))
        self.trocar(mock.patch.object(doutor, "hoje", lambda: DIA))
        self.trocar(mock.patch.object(forge_versoes, "patch_sem_guarda", return_value=(False, None)))
        self.hook = self.projeto("a")

    def trocar(self, alvo):
        alvo.start()
        self.addCleanup(alvo.stop)

    def projeto(self, nome):
        run = self.tmp / nome
        run.mkdir()
        return HookFalso(run)

    def stop(self, estado, atual=VELHA, ultima=NOVA, hook=None):
        """O aviso do Stop com a consulta do dia trocada pelo resultado dado."""
        resultado = {"estado": estado, "atual": atual, "ultima": ultima}
        with mock.patch.object(self.versoes, "consultar_versao", return_value=resultado):
            return self.doutor.aviso_de_versao_nova(hook or self.hook)

    def prova(self):
        return json.loads(self.arquivo.read_text(encoding="utf-8")) if self.arquivo.exists() else None

    def plantar(self, dados):
        self.arquivo.write_text(json.dumps(dados), encoding="utf-8")

    def confere_aviso_e_cache(self, aviso):
        """O que o doutor já fazia antes desta prova: diz a versão nova e grava o atraso no projeto."""
        self.assertIn(NOVA, aviso or "")
        cache = json.loads((self.hook.run() / "versao-nova").read_text(encoding="utf-8"))
        self.assertEqual({k: cache[k] for k in ("data", *ENTRADA)}, {"data": DIA, **ENTRADA})

    # A tabela "Quem grava" do desenho ------------------------------------------------------------
    def test_defasada_grava_a_entrada_da_versao_atual(self):
        self.confere_aviso_e_cache(self.stop("defasada"))
        self.assertEqual((self.prova(), self.hook.erros), ({VELHA: ENTRADA}, []))
        self.assertEqual(self.arquivo.stat().st_mode & 0o777, 0o600)

    def test_defasada_de_novo_atualiza_a_ultima(self):
        self.plantar({VELHA: {**ENTRADA, "ultima": "0.50.8"}})
        self.stop("defasada")
        self.assertEqual(self.prova(), {VELHA: ENTRADA})

    def test_em_dia_com_ultima_apaga_so_a_entrada_da_versao_atual(self):
        self.plantar({VELHA: ENTRADA, **DE_OUTRA})
        self.stop("em_dia", ultima=VELHA)
        self.assertEqual(self.prova(), DE_OUTRA)

    def test_em_dia_sem_prova_anterior_nao_cria_o_arquivo(self):
        self.stop("em_dia", ultima=VELHA)
        self.assertIsNone(self.prova())

    def test_em_dia_sem_tag_desligada_e_falhou_nao_tocam(self):
        for estado in ("em_dia", "desligada", "falhou"):
            for antes in (None, {VELHA: ENTRADA}):
                with self.subTest(estado=estado, antes=antes):
                    self.arquivo.unlink(missing_ok=True)
                    if antes:
                        self.plantar(antes)
                    self.stop(estado, ultima="", hook=self.projeto(f"{estado}-{bool(antes)}"))
                    self.assertEqual(self.prova(), antes)

    def test_grava_fora_da_trava_do_projeto_e_antes_de_marcar_o_dia(self):
        visto, gravar = [], self.modulo.gravar

        def espiar(*args):
            visto.append((self.hook.travado, (self.hook.run() / "versao-nova").exists()))
            return gravar(*args)
        with mock.patch.object(self.modulo, "gravar", espiar):
            self.stop("defasada")
        self.assertEqual(visto, [(False, False)])

    # Os ataques ----------------------------------------------------------------------------------
    def test_s5_com_forge_repo_url_nem_grava_nem_apaga(self):
        os.environ["FORGE_REPO_URL"] = "https://forge.exemplo.test/f"
        self.confere_aviso_e_cache(self.stop("defasada"))
        self.assertIsNone(self.prova())
        self.plantar({VELHA: ENTRADA})
        self.stop("em_dia", ultima=VELHA, hook=self.projeto("b"))
        self.assertEqual(self.prova(), {VELHA: ENTRADA})

    def test_s9_projeto_em_dia_noutra_versao_nao_apaga_a_prova_do_atrasado(self):
        self.stop("defasada")
        self.stop("em_dia", atual=NOVA, hook=self.projeto("b"))
        self.assertEqual(self.prova(), {VELHA: ENTRADA})

    def test_s10_duas_sessoes_juntas_deixam_as_duas_entradas(self):
        versoes = ["0.50.1", "0.50.2"]
        sessoes = [subprocess.Popen([sys.executable, "-I", "-c", OUTRA_SESSAO, str(HOOKS), str(BIN), v], env=self.ambiente,
                                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                   for v in versoes]
        for s in sessoes:
            self.addCleanup(s.communicate)
            self.addCleanup(s.kill)
        for s in sessoes:  # as duas de pé antes da largada
            self.assertEqual(s.stdout.readline(), "pronta\n")
        for s in sessoes:
            s.stdin.write("vai\n")
            s.stdin.flush()
        for s in sessoes:
            self.assertEqual(s.wait(90), 0, s.stderr.read())
        self.assertEqual(sorted(self.prova()), versoes)

    def test_s11_cache_forjado_do_projeto_nao_chega_a_maquina(self):
        forjado = {"data": "2026-12-27", "defasado": True, "atual": VELHA, "ultima": "99.0.0"}
        for estado in ("falhou", "desligada"):
            with self.subTest(estado):
                hook = self.projeto(f"forjado-{estado}")
                (hook.run() / "versao-nova").write_text(json.dumps(forjado), encoding="utf-8")
                self.stop(estado, ultima="", hook=hook)
                self.assertIsNone(self.prova())

    def test_s17_trava_da_maquina_presa_nao_cala_o_doutor(self):
        """Quem ataca só lê a pasta: um descritor de leitura já segura a trava. Se o doutor esperasse sem prazo, só o `soltar` o
        livraria, aos 20 s; nenhuma duração é medida, e a carga da máquina não muda o resultado."""
        (self.maquina / ".trava").touch(mode=0o600)
        fd = os.open(self.maquina / ".trava", os.O_RDONLY)
        self.addCleanup(os.close, fd)
        fcntl.flock(fd, fcntl.LOCK_EX)
        esperou = threading.Event()

        def soltar():
            esperou.set()
            fcntl.flock(fd, fcntl.LOCK_UN)
        solta = threading.Timer(20, soltar)
        solta.daemon = True
        solta.start()
        self.addCleanup(solta.join)
        self.addCleanup(solta.cancel)
        aviso = self.stop("defasada")
        self.assertFalse(esperou.is_set(), "o doutor esperou a trava da máquina sem prazo")
        self.confere_aviso_e_cache(aviso)
        self.assertIsNone(self.prova(), "gravou sem a trava")
        self.assertEqual([type(e) for e in self.hook.erros], [TimeoutError])

    def test_s17_trava_solta_dentro_do_prazo_grava(self):
        tentativas, flock = [], fcntl.flock

        def ocupada_uma_vez(f, modo):
            tentativas.append(modo)
            if len(tentativas) == 1:
                raise BlockingIOError
            return flock(f, modo)
        with mock.patch.object(self.doutor, "ESPERA_DA_MAQUINA", 60), mock.patch.object(fcntl, "flock", ocupada_uma_vez):
            self.stop("defasada")
        self.assertEqual((len(tentativas), self.prova(), self.hook.erros), (2, {VELHA: ENTRADA}, []))

    # A pasta da máquina ruim não derruba o aviso --------------------------------------------------
    def test_pasta_em_link_ou_aberta_ao_grupo_nao_derruba_o_aviso(self):
        alvo, link, aberta = self.tmp / "alvo", self.tmp / "link", self.tmp / "aberta"
        alvo.mkdir(mode=0o700)
        link.symlink_to(alvo)
        aberta.mkdir()
        aberta.chmod(0o770)
        for pasta in (link, aberta):
            with self.subTest(pasta.name):
                self.hook = self.projeto(f"p-{pasta.name}")
                os.environ["FORGE_MAQUINA"] = str(pasta)
                self.confere_aviso_e_cache(self.stop("defasada"))
                self.assertEqual(list(pasta.iterdir()), [])
                self.assertEqual([type(e) for e in self.hook.erros], [OSError])


if __name__ == "__main__":
    unittest.main()
