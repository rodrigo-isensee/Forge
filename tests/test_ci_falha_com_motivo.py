"""CI-FALHA-SEM-NOME-DO-TESTE (E900.15): a mutação e a catraca põem o motivo da falha em anotação, sem mudar o resultado."""
import json
import os
import re
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PROTEGIDO = "R-CONFORMIDADE: mudança em .github/x. Por quê: y. Corrigir: só passa com o rótulo `afrouxa-regra` do dono (d)"


def anotar(tipo, log, mutantes=None):
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "log").write_text(log, encoding="utf-8", newline="")
        (Path(d) / "spec.json").write_text(json.dumps({"mutantes": mutantes or []}), encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", str(RAIZ / "scripts" / "anotar-motivo.py"), tipo, "log", "nao-existe",
                            "--spec", "spec.json"], cwd=d, capture_output=True, text=True, timeout=60, check=True)
    return r.stdout.splitlines()


def passo(arquivo, inicio):
    """O bloco `run:` do passo cujo texto contém `inicio`, do workflow de verdade."""
    texto = (RAIZ / ".github" / "workflows" / arquivo).read_text(encoding="utf-8")
    blocos = [textwrap.dedent(m) for m in re.findall(r"(?m)^        run: \|\n((?:          .*\n|\n)+)", texto)]
    return next(b for b in blocos if inicio in b)


def rodar_passo(script, rc, temp=""):
    with tempfile.TemporaryDirectory() as d:
        for nome, corpo in (("python3", f"echo saida; exit {rc}"), ("git", "[ \"$1\" != cat-file ]")):
            (Path(d) / nome).write_text(f"#!/bin/sh\n{corpo}\n")
            (Path(d) / nome).chmod(0o755)
        (Path(d) / "base" / "scripts").mkdir(parents=True)
        (Path(d) / "base" / "scripts" / "anotar-motivo.py").write_text("")
        env = dict(os.environ, PATH=f"{d}:{os.environ['PATH']}", RUNNER_TEMP=d + temp, SPEC="s.json", GITHUB_ENV=f"{d}/env")
        return subprocess.run(["bash", "-ec", script], cwd=d, env=env, capture_output=True, timeout=60).returncode


class Anotacoes(unittest.TestCase):
    def test_mutante_que_nao_morreu_sai_com_id_guarda_spec_e_motivo(self):
        log = "M1 · sobreviveu · a.py:3\nM2 · morreu · a.py:4\nM3 · inválido · a.py · o trecho aparece 0 vezes\n"
        saida = anotar("mutacao", log, [{"id": i, "guarda": f"guarda {i}"} for i in ("M1", "M2", "M3")])
        self.assertEqual(saida, ["::error title=mutação::M1 · sobreviveu · guarda: guarda M1 · spec: spec.json · a.py:3",
                                 "::error title=mutação::M3 · inválido · guarda: guarda M3 · spec: spec.json · a.py · o trecho aparece 0 vezes"])

    def test_recusa_do_executor_sem_mutante(self):
        saida = anotar("mutacao", "forge-mutante: spec inválida; nada foi executado.\n  - falta o id\n")
        self.assertEqual(saida, ["::error title=mutação::spec: spec.json · forge-mutante: spec inválida; nada foi executado.%0A- falta o id"])

    def test_queda_sem_linha_do_executor_anota_o_fim_do_registro(self):
        saida = anotar("mutacao", "Traceback (most recent call last):\n  x\nKeyError: 'id'\n\n")
        self.assertEqual(len(saida), 1)
        self.assertIn("KeyError: 'id'", saida[0])

    def test_catraca_separa_a_que_so_espera_o_rotulo(self):
        saida = anotar("catraca", f"{PROTEGIDO}\nR-CONTRIB: PR sem seção\ncatraca: confira\n")
        self.assertEqual([s.split("::")[1] for s in saida], ["error title=catraca reprovou", "warning title=catraca só espera o rótulo"])
        self.assertIn("R-CONTRIB: PR sem seção", saida[0])
        self.assertIn(".github/x", saida[1])

    def test_em_espera_tudo_so_espera_o_rotulo(self):
        saida = anotar("catraca", "catraca: espera (falta o rótulo); pendente\nR-TESTE: marcada no título\n")
        self.assertEqual(saida, ["::warning title=catraca só espera o rótulo::R-TESTE: marcada no título"])

    def test_conteudo_nao_emite_comando_nem_passa_do_tamanho(self):
        saida = anotar("catraca", "R-X: a%0A:::set-output name=x::y\r::error::z " + "k" * 5000 + "\n")
        self.assertEqual(len(saida), 1)
        self.assertLess(len(saida[0]), 700)
        dado = saida[0].split("::", 2)[2]
        self.assertNotIn("::", dado)
        self.assertIn("a%250A", dado)

    def test_acima_do_teto_de_anotacoes_nenhuma_regra_some(self):
        saida = anotar("catraca", "".join(f"R-X: caso{n:02d}\n" for n in range(15)))
        self.assertEqual(len(saida), 10)
        self.assertTrue(all(f"caso{n:02d}" in "".join(saida) for n in range(15)))


class Passos(unittest.TestCase):
    def test_guardar_o_registro_nao_muda_o_resultado(self):
        for arquivo, inicio in (("ci.yml", "forge-mutante"), ("catraca.yml", 'python3 "$script" --base'),
                                ("catraca.yml", "--modo pr-texto")):
            for rc in (0, 1, 2):
                for temp in ("", "/sem-esta-pasta"):  # a segunda: o registro não pode ser escrito
                    with self.subTest(arquivo=arquivo, passo=inicio, rc=rc, temp=temp):
                        self.assertEqual(rodar_passo(passo(arquivo, inicio), rc, temp), rc)

    def test_condicao_dos_passos_de_anotacao(self):
        for arquivo, chamada, condicao in (("ci.yml", "scripts/anotar-motivo.py mutacao ", "failure()"),
                                           ("catraca.yml", '"$anotador" catraca ', "!cancelled()")):
            texto = (RAIZ / ".github" / "workflows" / arquivo).read_text(encoding="utf-8")
            dele = [p for p in re.split(r"(?m)^      - ", texto) if chamada in p]
            self.assertEqual(len(dele), 1, arquivo)
            self.assertIn("\n        if: ${{ %s }}\n" % condicao, dele[0])

    def test_anotador_da_catraca_vem_da_base_e_o_passo_nao_reprova(self):
        script = passo("catraca.yml", '"$anotador" catraca')
        self.assertIn('anotador="$RUNNER_TEMP/base/scripts/anotar-motivo.py"', script)
        self.assertEqual(rodar_passo(script, 1), 0)


if __name__ == "__main__":
    unittest.main()
