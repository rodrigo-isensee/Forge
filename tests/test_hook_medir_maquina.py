"""E14.1484 (decisão do dono de 03/12 (a)): o hook `medir-maquina` anota hora, memória do cgroup e carga a cada chamada de
ferramenta, no máximo a cada 5 min, num arquivo com teto, sem processo em segundo plano; `--quedas` acha as lacunas.
Roda o hook de verdade (subprocesso, ambiente limpo, `python3 -s -E` como no hooks.json), com cgroup e arquivo trocados."""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
HOOK = RAIZ / "hooks" / "medir-maquina.py"


class MedirMaquina(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="forge-medir-")
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)
        self.arquivo = self.tmp / "forge-contrib" / "medidas.tsv"
        self.cgroup = self.tmp / "cgroup"
        self.cgroup.mkdir()
        (self.cgroup / "memory.current").write_text("1234567\n", encoding="utf-8")
        (self.cgroup / "memory.max").write_text("12884901888\n", encoding="utf-8")

    def rodar(self, *args):
        ambiente = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.tmp), "LANG": "C.UTF-8",
                    "FORGE_MEDIDAS": str(self.arquivo), "FORGE_CGROUP": str(self.cgroup)}
        r = subprocess.run([sys.executable, "-s", "-E", str(HOOK), *args], env=ambiente, input=json.dumps({}),
                           capture_output=True, text=True, timeout=30)
        return r

    def linhas(self):
        self.assertTrue(self.arquivo.exists(), "o hook não anotou no arquivo das medidas")
        return self.arquivo.read_text(encoding="utf-8").splitlines()

    def escrever(self, *amostras):
        self.arquivo.parent.mkdir(parents=True, exist_ok=True)
        self.arquivo.write_text("".join(f"{t}\t2026-12-03T00:00:00-0300\t{boot}\t100\t200\t1.0 2.0 3.0\n"
                                        for t, boot in amostras), encoding="utf-8")

    def test_anota_hora_boot_memoria_do_cgroup_e_carga_sem_saida(self):
        r = self.rodar()
        self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""))
        campos = self.linhas()[0].split("\t")
        self.assertEqual(len(campos), 6)
        self.assertTrue(abs(int(campos[0]) - time.time()) < 60)
        self.assertEqual(campos[3:5], ["1234567", "12884901888"])
        self.assertEqual(len(campos[5].split()), 3)
        self.assertEqual(os.stat(self.arquivo).st_mode & 0o777, 0o600)

    def test_cgroup_ausente_anota_traco_e_nao_falha(self):
        (self.cgroup / "memory.current").unlink()
        self.assertEqual(self.rodar().returncode, 0)
        self.assertEqual(self.linhas()[0].split("\t")[3], "-")

    def test_dentro_do_intervalo_nao_anota_e_depois_dele_anota(self):
        self.rodar()
        self.rodar()
        self.assertEqual(len(self.linhas()), 1)
        velho = time.time() - 301
        os.utime(self.arquivo, (velho, velho))
        self.rodar()
        self.assertEqual(len(self.linhas()), 2)

    def test_acima_do_teto_fica_a_metade_mais_nova_em_linhas_inteiras(self):
        agora = int(time.time())
        self.escrever(*[(agora - 9000 + i, "1") for i in range(2500)])
        self.assertGreater(self.arquivo.stat().st_size, 131072)
        velho = time.time() - 301
        os.utime(self.arquivo, (velho, velho))
        self.rodar()
        linhas = self.linhas()
        self.assertLessEqual(self.arquivo.stat().st_size, 131072 // 2 + 200)
        self.assertEqual(linhas[-2].split("\t")[0], str(agora - 9000 + 2499), "a amostra mais nova ficou")
        self.assertTrue(all(len(x.split("\t")) == 6 for x in linhas), "só linhas inteiras")

    def test_link_no_lugar_do_arquivo_nao_e_seguido(self):
        alvo = self.tmp / "alvo"
        alvo.write_text("intacto\n", encoding="utf-8")
        self.arquivo.parent.mkdir(parents=True)
        self.arquivo.symlink_to(alvo)
        velho = time.time() - 301  # o link novo está dentro do intervalo: sem isto o hook sai antes de abrir
        os.utime(self.arquivo, (velho, velho), follow_symlinks=False)
        self.assertEqual(self.rodar().returncode, 0)
        self.assertEqual(alvo.read_text(encoding="utf-8"), "intacto\n")

    def test_erro_interno_sai_0_sem_saida(self):
        (self.tmp / "forge-contrib").write_text("arquivo no lugar da pasta", encoding="utf-8")
        r = self.rodar()
        self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""))

    def test_quedas_lista_so_a_lacuna_acima_de_10_min_com_a_ultima_medida(self):
        self.escrever((1000, "7"), (1600, "7"), (2201, "7"), (2300, "8"))
        saida = self.rodar("--quedas").stdout.splitlines()
        self.assertEqual(len(saida), 1, saida)  # 1000-1600: 600 s não é queda; 1600-2201: 601 s; 2201-2300: 99 s
        self.assertIn("(10 min); antes: ", saida[0])
        self.assertIn("memória 100 de 200, carga 1.0 2.0 3.0", saida[0])
        self.assertNotIn("nó reiniciou", saida[0])

    def test_quedas_marca_o_no_reiniciado_quando_o_boot_muda(self):
        self.escrever((1000, "7"), (2000, "8"))
        self.assertIn("; nó reiniciou", self.rodar("--quedas").stdout)

    def test_quedas_ignora_linha_curta_ou_fora_do_formato(self):
        self.escrever((1000, "7"), (2000, "7"))
        with open(self.arquivo, "a", encoding="utf-8") as f:
            f.write("3000\ncurta\nx\ty\tz\tw\tv\tu\n")
        saida = self.rodar("--quedas")
        self.assertEqual(saida.stdout.count("queda: de "), 1, saida.stdout)

    def test_quedas_sem_arquivo_ou_sem_lacuna_diz_nenhuma(self):
        self.assertEqual(self.rodar("--quedas").stdout, "queda: nenhuma\n")
        self.escrever((1000, "7"), (1300, "7"))
        self.assertEqual(self.rodar("--quedas").stdout, "queda: nenhuma\n")

    def test_o_boot_do_no_vem_do_btime_do_proc_stat(self):  # E14.1494: a guarda do `btime`
        btime = next((l.split()[1] for l in Path("/proc/stat").read_text(encoding="utf-8").splitlines()
                      if l.startswith("btime ")), None) if Path("/proc/stat").exists() else None
        if btime is None:
            self.skipTest("sem btime em /proc/stat")
        self.rodar()
        self.assertEqual(self.linhas()[0].split("\t")[2], btime)

    def test_carga_vazia_anota_traco_e_a_linha_segue_com_seis_campos(self):  # E14.1494: a guarda `or "-"` da carga
        spec = importlib.util.spec_from_file_location("medir_maquina_sob_teste", HOOK)
        modulo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modulo)
        lido = modulo.ler_texto
        modulo.ler_texto = lambda caminho, teto=4096: "" if caminho == "/proc/loadavg" else lido(caminho, teto)
        campos = modulo.linha(1000).rstrip("\n").split("\t")
        self.assertEqual((len(campos), campos[5]), (6, "-"))

    def test_quedas_le_o_arquivo_do_argumento_e_nao_o_padrao(self):  # E14.1494: a guarda do `sys.argv[2]`
        self.escrever((1000, "7"))  # o arquivo padrão (FORGE_MEDIDAS): sem lacuna
        outro = self.tmp / "outro.tsv"
        outro.write_text("1000\t2026-12-03T00:00:00-0300\t7\t100\t200\t1.0 2.0 3.0\n"
                         "3000\t2026-12-03T01:00:00-0300\t7\t100\t200\t1.0 2.0 3.0\n", encoding="utf-8")
        self.assertIn("queda: de ", self.rodar("--quedas", str(outro)).stdout)
        self.assertEqual(self.rodar("--quedas").stdout, "queda: nenhuma\n")

    def test_hooks_json_registra_o_hook_em_toda_chamada_de_ferramenta(self):
        d = json.loads((RAIZ / "hooks" / "hooks.json").read_text(encoding="utf-8"))
        alvo = [g for g in d["hooks"]["PostToolUse"]
                if any("medir-maquina.py" in a for h in g["hooks"] for a in h["args"])]
        self.assertEqual(len(alvo), 1)
        self.assertNotIn("matcher", alvo[0], "sem matcher: toda ferramenta")


if __name__ == "__main__":
    unittest.main()
