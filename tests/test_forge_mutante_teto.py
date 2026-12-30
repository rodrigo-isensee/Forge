"""E1.358 (v049, PR 1 do desenho do semáforo, opção C): sem a vez do semáforo (`hooks/pesado.py --rodada` com rc 3 no
sandbox, prazo vencido ou erro), o `bin/forge-mutante` mede a máquina e recusa começar acima do teto do hook `pesado`
(load1/nproc >= CARGA_MAXIMA ou memória disponível abaixo de max(PISO_GB_PADRAO, FOLGA_GB)); com folga, segue com aviso.

Cada teste roda a ferramenta de verdade num repositório descartável com os hooks reais (pasta ligada à do Forge) e o
`--rodada` de verdade, que sai 3 porque a pasta da máquina não grava (FORGE_MAQUINA sob um arquivo, o sandbox). A carga
vem de um /proc simulado (FORGE_PROC, FORGE_NPROC): nada de carga real. A rodada que começa mostra o mutante M1 na saída:
a recusa é rc 2 sem ele. Classe do defeito: o rc 3 ignorado e a rodada que começa sem a vez e sem medir.
"""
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_git_herdado  # noqa: E402
from apoio_copia_forge_check import copiar_forge_check  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
AMBIENTE = sem_git_herdado({k: os.environ[k] for k in ("PATH", "LANG", "LC_ALL", "TMPDIR") if k in os.environ},
                           GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null", GIT_AUTHOR_NAME="t",
                           GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
LIB = "def limite(x):\n    if x > 10:\n        return 2\n    return 0\n"
TESTE = ("import unittest\nimport lib\n\n\nclass T(unittest.TestCase):\n    def test_borda(self):\n"
         "        self.assertEqual(lib.limite(11), 2)\n")
SPEC = {"pedido": "v1", "executor": "unittest", "mutantes": [
    {"id": "M1", "guarda": "limite", "arquivo": "lib.py", "de": "x > 10", "para": "x >= 100", "testes": ["tests.test_lib.T.test_borda"]}]}
GB_KB = 1024 * 1024


class TetoSemAVez(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        base = Path(self._tmp.name)
        self.repo = base / "repo"
        (self.repo / "bin").mkdir(parents=True)
        (self.repo / "tests").mkdir()
        for nome in ("forge-mutante", "forge_apoio_testes.py", "forge_semaforo.py"):
            shutil.copy(RAIZ / "bin" / nome, self.repo / "bin" / nome)
        copiar_forge_check(self.repo / "bin")
        (self.repo / "hooks").symlink_to(RAIZ / "hooks", target_is_directory=True)
        (base / "arquivo").write_text("")
        self.proc = base / "proc"
        self.proc.mkdir()
        self.env = {k: v for k, v in AMBIENTE.items() if not k.startswith("FORGE_")}  # AR-4: nada do ambiente do CI
        self.env.update(HOME=str(base / "home"), XDG_RUNTIME_DIR=str(base), FORGE_MAQUINA=str(base / "arquivo" / "maquina"),
                        FORGE_PROC=str(self.proc), FORGE_NPROC="4")
        (self.repo / ".gitignore").write_text("__pycache__/\n")
        (self.repo / "lib.py").write_text(LIB)
        (self.repo / "tests" / "test_lib.py").write_text(TESTE)
        (self.repo / "spec.json").write_text(json.dumps(SPEC))
        self.git("init", "-q", "-b", "melhoria/x")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "base")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.repo, env=AMBIENTE, capture_output=True, text=True, check=True)

    def maquina(self, load1, gb_livres):
        (self.proc / "loadavg").write_text(f"{load1} {load1} {load1} 1/100 1\n")
        (self.proc / "meminfo").write_text(f"MemTotal: {64 * GB_KB} kB\nMemAvailable: {int(gb_livres * GB_KB)} kB\n")

    def roda(self, **env):
        return subprocess.run([sys.executable, "-I", "bin/forge-mutante", "spec.json"], cwd=self.repo,
                              env={**self.env, **env}, capture_output=True, text=True, timeout=120)

    def recusou(self, r):
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("acima do teto", r.stderr)
        self.assertIn("tente de novo", r.stderr)
        self.assertNotIn("M1", r.stdout, "a rodada não começa")

    def test_rc3_e_carga_alta_recusa(self):
        self.maquina(load1=40.0, gb_livres=32)
        r = self.roda()
        self.recusou(r)
        self.assertIn("saiu 3", r.stderr)
        self.assertIn("acima do teto: load1/nproc 10.00 no teto 0.75 ou acima", r.stderr)
        self.assertNotIn("cgroup", r.stderr, "sem cgroup, a causa é o load do /proc (E1.3532)")

    def test_rc3_e_pouca_memoria_recusa(self):
        self.maquina(load1=0.0, gb_livres=1)
        r = self.roda()
        self.recusou(r)
        self.assertNotRegex(r.stderr.split("acima do teto:")[1], "CPU|load1", "a causa é só a memória")

    def test_semaforo_com_erro_mede_e_recusa(self):
        self.maquina(load1=40.0, gb_livres=32)
        r = self.roda(FORGE_SEMAFORO_ESPERA_S="nao-e-numero")
        self.recusou(r)
        self.assertIn("passou do prazo ou falhou", r.stderr)

    def test_rc3_com_folga_segue_com_aviso(self):
        self.maquina(load1=1.0, gb_livres=32)
        r = self.roda()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("tem folga", r.stderr)
        self.assertIn("M1", r.stdout, "com folga, a rodada segue")

    def test_sem_medida_segue_com_aviso(self):
        """Sem load ou sem memória no /proc simulado: a medida falta e a rodada segue com o aviso, sem quebrar."""
        self.maquina(load1=40.0, gb_livres=1)
        for falta in ("loadavg", "meminfo"):
            with self.subTest(falta=falta):
                guardado = (self.proc / falta).read_text()
                (self.proc / falta).unlink()
                r = self.roda()
                (self.proc / falta).write_text(guardado)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertIn("sem medida da máquina", r.stderr)
                self.assertIn("M1", r.stdout)

    # E1.543 (MUTANTE-SEMAFORO-MEDIDA-NAO-CONFIAVEL): sem a vez, a memória livre é memory.max menos anon + kernel de
    # memory.stat; o cache de arquivo (file) não conta como uso. O cgroup é simulado (FORGE_CGROUP), com o load baixo e o
    # MemAvailable do /proc folgado: só a medida do cgroup decide. Classe do defeito: recusa por "memória cheia" de cache.
    def cgroup(self, anon_gb, kernel_gb, file_gb, stat_sem=None):
        raiz = Path(self._tmp.name) / "cgroup"
        raiz.mkdir(exist_ok=True)
        gib = 1024 ** 3
        (raiz / "memory.max").write_text(f"{12 * gib}\n")
        (raiz / "memory.current").write_text(f"{int((anon_gb + kernel_gb + file_gb) * gib)}\n")
        campos = {"anon": anon_gb, "file": file_gb, "kernel": kernel_gb, "inactive_file": 0.25}
        (raiz / "memory.stat").write_text("".join(f"{k} {int(v * gib)}\n" for k, v in campos.items() if k != stat_sem))
        (raiz / "cpu.stat").write_text("nr_periods 0\nnr_throttled 0\n")
        self.maquina(load1=0.0, gb_livres=32)
        return str(raiz)

    def test_cache_de_arquivo_nao_conta_como_uso(self):
        """memory.current quase no limite por cache (file 6,5 GB), anon + kernel 5 GB: 7 GB de folga, três leituras iguais."""
        raiz = self.cgroup(anon_gb=2.6, kernel_gb=2.4, file_gb=6.5)
        for leitura in range(3):
            with self.subTest(leitura=leitura):
                r = self.roda(FORGE_CGROUP=raiz)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertIn("tem folga", r.stderr)
                self.assertIn("7.0 GB livres", r.stderr)
                self.assertIn("M1", r.stdout, "com folga real, a rodada segue")

    def test_anon_mais_kernel_apertado_recusa_com_a_causa(self):
        """anon + kernel 10,5 GB de 12: a recusa diz que é a memória, o valor medido, a fonte e o mínimo."""
        r = self.roda(FORGE_CGROUP=self.cgroup(anon_gb=6.0, kernel_gb=4.5, file_gb=0.5))
        self.recusou(r)
        self.assertIn("memória 1.5 GB livres (memory.max menos anon + kernel do cgroup) abaixo do mínimo 4.0", r.stderr)
        self.assertNotRegex(r.stderr.split("acima do teto:")[1], "CPU|load1", "a causa é só a memória")

    def test_sem_kernel_no_stat_vale_a_medida_do_hook(self):
        """memory.stat sem o campo kernel (kernel antigo): vale a medida do hook pesado, que aqui recusa pelo cache."""
        r = self.roda(FORGE_CGROUP=self.cgroup(anon_gb=2.6, kernel_gb=2.4, file_gb=6.5, stat_sem="kernel"))
        self.recusou(r)
        self.assertIn("(medida do hook pesado)", r.stderr)

    def test_folga_do_cgroup_nao_passa_do_memavailable(self):
        """Sonda S1 da segurança (A1, ba54f70): memory.max 1 PiB, anon e kernel 1 GiB cada, MemAvailable 0,5 GB e load 0.
        Como no hook, o FORGE_CGROUP só aperta: a folga fica no MemAvailable e a rodada recusa com 0.5 GB livres.
        Sonda S1 da segurança (A2, 284c5f6): FORGE_PROC=proc falso (loadavg 0, MemAvailable 0,5 GB) FORGE_CGROUP=cgroup falso (memory.max 1 PiB, anon 1 GiB, kernel 1 GiB) FORGE_NPROC=4, teto_sem_vez em processo no 0ec4ccae · espera: recusa (0.5 GB livres)."""
        raiz = Path(self._tmp.name) / "cgroup-pib"
        raiz.mkdir()
        (raiz / "memory.max").write_text(f"{1024 ** 5}\n")
        (raiz / "memory.current").write_text(f"{2 * 1024 ** 3}\n")
        (raiz / "memory.stat").write_text(f"anon {1024 ** 3}\nkernel {1024 ** 3}\n")
        (raiz / "cpu.stat").write_text("nr_periods 0\nnr_throttled 0\n")
        self.maquina(load1=0.0, gb_livres=0.5)
        r = self.roda(FORGE_CGROUP=str(raiz))
        self.recusou(r)
        self.assertIn("memória 0.5 GB livres (memory.max menos anon + kernel do cgroup) abaixo do mínimo", r.stderr)

    # E1.3532 (MUTANTE-RECUSA-POR-CARGA-E-SEMAFORO): com o cgroup legível, a carga é o aperto de cpu.stat (tudo ou nada), não
    # o load; a mensagem nomeia essa causa. Classe do defeito: "load1/nproc 1.00" manda procurar a carga errada.
    def estrangulado(self, **env):
        """Roda com o nr_throttled acima da leitura anterior, gravada na pasta da máquina; o semáforo falha pelo prazo."""
        raiz = self.cgroup(anon_gb=1.0, kernel_gb=1.0, file_gb=0.5)
        (Path(raiz) / "cpu.stat").write_text("nr_periods 9\nnr_throttled 5\n")
        maquina = Path(self._tmp.name) / "maquina"
        maquina.mkdir(mode=0o700)
        (maquina / "cpu-anterior.json").write_text(json.dumps({"nr": 0, "t": time.time()}))
        return raiz, lambda: self.roda(FORGE_CGROUP=raiz, FORGE_MAQUINA=str(maquina), FORGE_SEMAFORO_ESPERA_S="nao-e-numero", **env)

    def test_cgroup_estrangulado_recusa_com_a_causa_do_cgroup(self):
        _, roda = self.estrangulado()
        r = roda()
        self.recusou(r)
        self.assertIn("acima do teto: CPU estrangulada no cgroup", r.stderr)
        self.assertNotIn("load1/nproc", r.stderr)

    def test_cgroup_sem_estrangulamento_segue_e_nao_cita_o_load(self):
        """Load alto no /proc e cgroup sem aperto: a rodada segue, como antes, e a folga diz a medida que valeu."""
        raiz = self.cgroup(anon_gb=1.0, kernel_gb=1.0, file_gb=0.5)
        self.maquina(load1=40.0, gb_livres=32)
        r = self.roda(FORGE_CGROUP=raiz)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("tem folga (CPU sem estrangulamento no cgroup, 10.0 GB livres", r.stderr)
        self.assertNotIn("load1/nproc", r.stderr)
        self.assertIn("M1", r.stdout)

    def test_estrangulado_abaixo_do_teto_segue_e_a_folga_diz_o_aperto(self):
        """Uma CPU de cota em 8 núcleos: 1/8 fica abaixo do teto e a rodada segue, como antes; a folga não esconde o aperto."""
        raiz, roda = self.estrangulado(FORGE_NPROC="8")
        (Path(raiz) / "cpu.max").write_text("100000 100000\n")
        r = roda()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("tem folga (CPU estrangulada no cgroup, ", r.stderr)

    def test_cgroup_sem_limite_de_memoria_cita_o_load(self):
        """memory.max "max": o `agentes.medir` cai no /proc, e a causa também, mesmo com a pasta do cgroup presente."""
        raiz = self.cgroup(anon_gb=1.0, kernel_gb=1.0, file_gb=0.5)
        (Path(raiz) / "memory.max").write_text("max\n")
        self.maquina(load1=40.0, gb_livres=32)
        r = self.roda(FORGE_CGROUP=raiz)
        self.recusou(r)
        self.assertIn("acima do teto: load1/nproc 10.00 no teto 0.75 ou acima", r.stderr)

    # E1.3622 (MUTANTE-RECUSA-POR-CARGA-E-SEMAFORO): o conselho da recusa segue a causa medida, e cada causa dá só o seu.
    # Classe do defeito: "quando a carga baixar" com a CPU estrangulada no cgroup ou sem memória, espera que não resolve.
    CARGA = "a carga baixar"
    CGROUP = "os processos deste container usarem menos CPU"
    MEMORIA = "houver ao menos 4.0 GB de memória livres"

    def aconselhou(self, r, *esperas):
        self.recusou(r)
        fim = f". Nada foi executado; tente de novo quando {' e '.join(esperas)}.\n"
        self.assertTrue(r.stderr.endswith(fim), r.stderr)

    def test_conselho_so_carga_fica_como_estava(self):
        self.maquina(load1=40.0, gb_livres=32)
        self.aconselhou(self.roda(), self.CARGA)

    def test_conselho_so_cgroup_nao_manda_esperar_a_carga(self):
        _, roda = self.estrangulado()
        self.aconselhou(roda(), self.CGROUP)

    def test_conselho_so_memoria_nao_manda_esperar_a_carga(self):
        """Memória do /proc e a do cgroup; nesta, o load alto do /proc não foi medido e não entra no conselho."""
        self.maquina(load1=0.0, gb_livres=1)
        self.aconselhou(self.roda(), self.MEMORIA)
        raiz = self.cgroup(anon_gb=6.0, kernel_gb=4.5, file_gb=0.5)
        self.maquina(load1=40.0, gb_livres=32)
        self.aconselhou(self.roda(FORGE_CGROUP=raiz), self.MEMORIA)

    def test_conselho_carga_e_memoria_juntas(self):
        self.maquina(load1=40.0, gb_livres=1)
        self.aconselhou(self.roda(), self.CARGA, self.MEMORIA)

    def test_conselho_cgroup_e_memoria_juntos(self):
        _, roda = self.estrangulado()
        self.maquina(load1=40.0, gb_livres=1)
        self.aconselhou(roda(), self.CGROUP, self.MEMORIA)


class FolgaRealSemCgroupReal(unittest.TestCase):
    """E1.543: com o /proc simulado (FORGE_PROC) e sem FORGE_CGROUP, a folga não lê o cgroup da máquina (padrao), que
    tornaria os testes de memória dependentes do container onde rodam; com FORGE_CGROUP, lê o simulado."""

    def setUp(self):
        import importlib.machinery
        import importlib.util
        carregador = importlib.machinery.SourceFileLoader("forge_mutante_teto", str(RAIZ / "bin" / "forge-mutante"))
        self.modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader("forge_mutante_teto", carregador))
        carregador.exec_module(self.modulo)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = tmp.name
        (Path(self.tmp) / "memory.max").write_text(f"{12 * 1024 ** 3}\n")
        (Path(self.tmp) / "memory.stat").write_text(f"anon {1024 ** 3}\nkernel {1024 ** 3}\n")
        self.limpo = {k: v for k, v in os.environ.items() if not k.startswith("FORGE_")}

    def folga(self, padrao, **env):
        from unittest import mock
        with mock.patch.dict(os.environ, {**self.limpo, **env}, clear=True):
            return self.modulo.folga_real_do_cgroup(padrao=padrao)

    def test_origem_da_carga_avisa_o_proc_simulado(self):
        """E1.3532: a origem usa a condição do `agentes.medir`: `limites_do_cgroup(simulado)`, com o /proc real ou outro."""
        from unittest import mock
        agentes = types.SimpleNamespace(limites_do_cgroup=lambda simulado: (None if simulado else 1.0, None, None))
        for proc, esperado in ((None, True), ("/proc", True), (self.tmp, False)):
            env = {**self.limpo, **({"FORGE_PROC": proc} if proc else {})}
            with self.subTest(proc=proc), mock.patch.dict(os.environ, env, clear=True):
                self.assertIs(self.modulo.carga_do_cgroup(agentes), esperado)

    def test_proc_simulado_nao_le_o_cgroup_real(self):
        self.assertIsNone(self.folga(self.tmp, FORGE_PROC=self.tmp))
        self.assertAlmostEqual(self.folga("/nao/existe", FORGE_PROC=self.tmp, FORGE_CGROUP=self.tmp), 10.0)

    def test_caminho_padrao_sem_variaveis_le_o_padrao(self):
        """O caminho de produção: sem FORGE_PROC nem FORGE_CGROUP, a folga vem do `padrao` (o cgroup real)."""
        self.assertAlmostEqual(self.folga(self.tmp), 10.0)

    def test_linha_vazia_no_stat_nao_derruba_a_leitura(self):
        """Linha vazia ou fora do formato `chave valor` no memory.stat é pulada: a folga sai dos campos anon e kernel."""
        (Path(self.tmp) / "memory.stat").write_text(f"anon {1024 ** 3}\n\nkernel {1024 ** 3}\nfile 5 extra\n")
        self.assertAlmostEqual(self.folga("/nao/existe", FORGE_CGROUP=self.tmp, FORGE_PROC=self.tmp), 10.0)

    # Sem skipUnless: CI e máquina dos agentes são Linux com /proc/meminfo. Sonda S2 da segurança (A2, 284c5f6):
    # job catraca (conferência) da run 47574385313 no head 0ec4ccae · espera: verde (o decorador subia os pulos de 41 para 43).
    def test_sem_forge_proc_o_teto_le_o_proc_real(self):
        """Com FORGE_CGROUP e sem FORGE_PROC, o teto é o MemAvailable do /proc real: memory.max de 1 PiB não vira folga."""
        (Path(self.tmp) / "memory.max").write_text(f"{1024 ** 5}\n")
        self.assertLess(self.folga("/nao/existe", FORGE_CGROUP=self.tmp), 1024 ** 2 - 2)


if __name__ == "__main__":
    unittest.main()
