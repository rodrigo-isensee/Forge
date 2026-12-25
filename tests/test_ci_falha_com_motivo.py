"""CI-FALHA-SEM-NOME-DO-TESTE (E900.15): a mutação e a catraca põem o motivo da falha em anotação, sem mudar o resultado.

Os registros são montados com o que as ferramentas imprimem: as mensagens saem de tests/catraca.py e o cabeçalho e as
classes, do formato do bin/forge-mutante."""
import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest import mock

try:
    from tests import catraca
except ImportError:
    import catraca

RAIZ = Path(__file__).resolve().parent.parent


def impresso(chamada, *args):
    """O que a função da catraca imprime, sem gravar no resumo do run."""
    saida = io.StringIO()
    with contextlib.redirect_stdout(saida), mock.patch.dict(os.environ, {"GITHUB_STEP_SUMMARY": os.devnull}):
        chamada(*args)
    return saida.getvalue()


PROTEGIDO = catraca.msg_protegido(".github/workflows/x.yml")
DEFEITO = catraca.msg("R-CONTRIB", "PR sem a seção", "porque", "escreva", "doc")
LISTA = catraca.falta_na_lista("#7 falta na lista do corpo")
ESPERA = impresso(catraca.espera, "só há mudança em arquivo protegido e falta o rótulo do dono", [PROTEGIDO])
NAO_ESPERA = "catraca: só há mudança em arquivo protegido, mas o PR não respondeu: vermelho, não espera\n"  # catraca.py, _main
TRACEBACK = 'Traceback (most recent call last):\n  File "x.py", line 1, in <module>\n    d["motivo-real"]\nKeyError: \'motivo-real\'\n'
CABECALHO = f"forge-mutante: pedido=x rev={'a' * 12} spec={'0' * 64}\n"  # bin/forge-mutante, principal()


def anotar(tipo, log, mutantes=None, resultado="failure", raiz=RAIZ):
    """Roda o anotador sobre `log` (None: registro que não existe); na catraca, o 2.º passo vem pulado e sem registro."""
    with tempfile.TemporaryDirectory() as d:
        if log is not None:
            (Path(d) / "log").write_text(log, encoding="utf-8", newline="")
        (Path(d) / "spec.json").write_text(json.dumps({"mutantes": mutantes or []}), encoding="utf-8")
        extra = ["nao-existe", "--resultados", resultado, "skipped"] if tipo == "catraca" else []
        r = subprocess.run([sys.executable, "-I", str(raiz / "scripts" / "anotar-motivo.py"), tipo, "log", *extra,
                            "--spec", "spec.json"], cwd=d, capture_output=True, text=True, timeout=60, check=True)
    return r.stdout.splitlines()


def erros(saida):
    return [s for s in saida if s.startswith("::error ")]


def avisos(saida):
    return [s for s in saida if s.startswith("::warning ")]


def passo(arquivo, inicio):
    """O bloco `run:` do passo cujo texto contém `inicio`, do workflow de verdade."""
    texto = (RAIZ / ".github" / "workflows" / arquivo).read_text(encoding="utf-8")
    blocos = [textwrap.dedent(m) for m in re.findall(r"(?m)^        run: \|\n((?:          .*\n|\n)+)", texto)]
    return next(b for b in blocos if inicio in b)


def bloco_do_passo(arquivo, chamada):
    """O passo inteiro (nome, id, if, env, run) que contém `chamada`."""
    texto = (RAIZ / ".github" / "workflows" / arquivo).read_text(encoding="utf-8")
    dele = [p for p in re.split(r"(?m)^      - ", texto) if chamada in p]
    if len(dele) != 1:
        raise AssertionError(f"{arquivo}: {len(dele)} passos com {chamada!r}")
    return dele[0]


def executavel(caminho, corpo):
    caminho.write_text(f"#!/bin/sh\n{corpo}\n")
    caminho.chmod(0o755)


def bash(script, pasta, **env):
    ambiente = dict(os.environ, PATH=f"{pasta}:{os.environ['PATH']}", SPEC="s.json", GITHUB_ENV=f"{pasta}/env", **env)
    return subprocess.run(["bash", "-ec", script], cwd=pasta, env=ambiente, capture_output=True, text=True, timeout=60)


def rodar_passo(script, rc, temp=""):
    with tempfile.TemporaryDirectory() as d:
        executavel(Path(d) / "python3", f"echo saida; exit {rc}")
        executavel(Path(d) / "git", "[ \"$1\" != cat-file ]")
        return bash(script, d, RUNNER_TEMP=d + temp).returncode


class Mutacao(unittest.TestCase):
    def test_cada_classe_que_reprova_sai_com_id_guarda_spec_e_motivo(self):
        classes = ["sobreviveu", "inválido", "sem veredito", "controle vermelho"]
        log = (CABECALHO + "".join(f"M{n} · {c} · a.py:{n}\n" for n, c in enumerate(classes))
               + "M8 · morreu · a.py:8\nM9 · equivalente · a.py:9\n")
        saida = anotar("mutacao", log, [{"id": f"M{n}", "guarda": f"guarda {n}"} for n in range(10)])
        self.assertEqual(saida, [f"::error title=mutação::M{n} · {c} · guarda: guarda {n} · spec: spec.json · a.py:{n}"
                                 for n, c in enumerate(classes)])

    def test_recusa_do_executor_sem_mutante(self):
        saida = anotar("mutacao", "forge-mutante: spec inválida; nada foi executado.\n  - falta o id\n")
        self.assertEqual(saida, ["::error title=mutação::spec: spec.json · forge-mutante: spec inválida; nada foi executado.%0A- falta o id"])

    def test_cada_recusa_do_executor_chega_na_anotacao(self):
        for linha in ("forge-mutante: nenhum mutante da spec cai no diff da --base; nada foi executado.",
                      "forge-mutante: sem veredito · a rodada parou pelo sinal (saída 143) com 1 de 3 mutantes prontos",
                      "forge-mutante: a árvore de trabalho mudou durante a rodada; parei depois do mutante M1",
                      "forge-mutante: error: unrecognized arguments: --x",
                      "forge-mutante: nenhum teste rodou (spec só de equivalentes sem `testes`); nada provado."):
            with self.subTest(linha=linha):
                saida = anotar("mutacao", f"base=a mb=b rev=c\n{linha}\n{CABECALHO}M1 · morreu · a.py:1\n")
                self.assertEqual(saida, [f"::error title=mutação::spec: spec.json · {linha}"])

    def test_queda_com_o_cabecalho_anota_o_motivo_e_nao_o_ruido(self):
        ruido = (CABECALHO + "base=a mb=b rev=c\napoio de teste no diff: x · todos os mutantes entram\nfora do diff: M2 · a.py\n"
                 "testes fora dos módulos do diff: M1 · t\nsó os ids: M1\nforge-mutante: aviso: árvore de trabalho suja; x\n"
                 "forge-mutante: máquina cheia: a rodada segue sem a vez.\n")
        for log in (CABECALHO + TRACEBACK, TRACEBACK + ruido):  # com o tee, o stdout em buffer sai depois do stderr
            saida = anotar("mutacao", log)
            self.assertEqual(len(saida), 1, saida)
            self.assertIn("KeyError: 'motivo-real'", saida[0])
            for marca in ("pedido=x", "base=a", "apoio de", "fora do", "testes fora", "só os ids", "aviso:", "sem a vez"):
                self.assertNotIn(marca, saida[0])

    def test_sem_motivo_no_registro_ainda_sai_um_erro(self):
        for log in (None, "", CABECALHO + "M1 · morreu · a.py:1\n"):
            with self.subTest(log=log):
                self.assertEqual(anotar("mutacao", log),
                                 ["::error title=mutação::spec: spec.json · o passo reprovou sem linha de motivo no registro"])


class Catraca(unittest.TestCase):
    def test_separa_a_que_so_espera_o_rotulo(self):
        saida = anotar("catraca", f"{PROTEGIDO}\n{DEFEITO}\ncatraca: confira no parecer: x\n")
        self.assertEqual([s.split("::")[1] for s in saida], ["error title=catraca reprovou", "warning title=catraca só espera o rótulo"])
        self.assertIn("PR sem a seção", saida[0])
        self.assertIn(".github/workflows/x.yml", saida[1])

    def test_em_espera_tudo_so_espera_o_rotulo(self):
        regra = catraca.msg("R-TESTE", "marcada no título", "p", "c", "d")
        saida = anotar("catraca", impresso(catraca.espera, "o título declara", [regra]), resultado="success")
        self.assertEqual(len(saida), 1)
        self.assertEqual(avisos(saida), saida)

    def test_falta_na_lista_da_main_depois_da_espera_e_erro(self):
        saida = anotar("catraca", ESPERA + LISTA + "\n")
        self.assertEqual(len(erros(saida)), 1, saida)
        self.assertIn("lista da main", erros(saida)[0])
        self.assertEqual(len(avisos(saida)), 1, saida)

    def test_api_sem_resposta_o_motivo_e_erro(self):
        saida = anotar("catraca", NAO_ESPERA + PROTEGIDO + "\n")
        self.assertEqual(len(erros(saida)), 1, saida)
        self.assertIn("não respondeu: vermelho, não espera", erros(saida)[0])

    def test_reprovou_sem_linha_de_regra_anota_o_fim_do_registro(self):
        usage = "usage: catraca.py [-h]\ncatraca.py: error: unrecognized arguments: --x\n"
        ruido = ("catraca: confira no parecer: x\n" * 9 + "pr-texto: exceção do H1 usada\n" * 9
                 + "lista da main: #1 é issue, não PR\n" * 9)
        for log, motivo in ((TRACEBACK, "KeyError: 'motivo-real'"), (usage, "unrecognized arguments"),
                            (TRACEBACK + ruido, "KeyError: 'motivo-real'"), (None, "sem linha de motivo")):
            with self.subTest(motivo=motivo):
                saida = anotar("catraca", log)
                self.assertEqual(len(saida), 1, saida)
                self.assertEqual(erros(saida), saida)
                self.assertIn(motivo, saida[0])

    def test_passo_vermelho_nunca_sai_so_como_espera_do_rotulo(self):
        for log in (ESPERA, PROTEGIDO + "\n"):  # a consulta do check ou dos eventos falhou depois da catraca
            saida = anotar("catraca", log)
            self.assertEqual(avisos(saida), [], saida)
            self.assertEqual(len(erros(saida)), 1, saida)
            self.assertIn(".github/workflows/x.yml", saida[0])

    def test_passo_que_nao_reprovou_nao_inventa_erro(self):
        for resultado in ("success", "skipped"):
            self.assertEqual(anotar("catraca", "catraca: confira no parecer: x\ntexto solto\n", resultado=resultado), [])

    def test_trecho_parecido_nao_vira_espera_do_rotulo(self):
        primeira = ESPERA.splitlines()[0]
        for log in (catraca.msg("R-X", "o texto diz só passa com o rótulo", "p", "c", "d"), PROTEGIDO + " e mais",
                    f"  {primeira}\n{DEFEITO}", f"{primeira} x\n{DEFEITO}"):
            with self.subTest(log=log):
                saida = anotar("catraca", log, resultado="success")
                self.assertEqual(avisos(saida), [], saida)
                self.assertEqual(len(erros(saida)), 1, saida)

    def test_sem_a_catraca_ao_lado_a_protegida_sai_como_erro(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "scripts").mkdir()
            for nome in ("anotar-motivo.py", "falhas-no-resumo.py"):
                shutil.copy(RAIZ / "scripts" / nome, Path(d) / "scripts")
            saida = anotar("catraca", PROTEGIDO + "\n", resultado="success", raiz=Path(d))
        self.assertEqual(len(erros(saida)), 1, saida)


class Limites(unittest.TestCase):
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
        self.assertNotIn("e mais", saida[-1])

    def test_o_que_nao_cabe_na_decima_e_contado(self):
        saida = anotar("mutacao", "".join(f"M{n:02d} · sobreviveu · {'a' * 200}\n" for n in range(40)))
        ultima = saida[-1].split("::", 2)[2].split("%0A")
        mais = re.fullmatch(r"e mais (\d+) no registro", ultima[-1])
        self.assertIsNotNone(mais, ultima[-1])
        self.assertEqual(9 + len(ultima) - 1 + int(mais[1]), 40)
        self.assertLessEqual(len("\n".join(ultima)), 2000)

    def test_a_decima_limpa_antes_de_cortar(self):
        segredo = "ghp_" + "A" * 30  # valor falso; o corte em 150 cairia no meio dele
        log = "".join(f"R-X: caso{n:02d}\n" for n in range(9)) + f"R-X: {'k' * 130} {segredo}\nR-X: fim\n"
        self.assertNotIn("ghp_", "".join(anotar("catraca", log)))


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
            self.assertIn("\n        if: ${{ %s }}\n" % condicao, bloco_do_passo(arquivo, chamada))

    def test_o_resultado_de_cada_passo_chega_ao_anotador(self):
        anotacao = bloco_do_passo("catraca.yml", '"$anotador" catraca ')
        for variavel, ident, comando in (("REGRAS", "regras", 'python3 "$script" --base'), ("TEXTO", "texto", "--modo pr-texto")):
            self.assertIn("\n          %s: ${{ steps.%s.outcome }}\n" % (variavel, ident), anotacao)
            self.assertIn("\n        id: %s\n" % ident, bloco_do_passo("catraca.yml", comando))

    def test_anotador_da_catraca_vem_da_base_e_o_passo_nao_reprova(self):
        script = passo("catraca.yml", '"$anotador" catraca')
        self.assertIn('anotador="$RUNNER_TEMP/base/scripts/anotar-motivo.py"', script)
        for existe, rc in ((True, 0), (True, 1), (False, 1)):
            with self.subTest(existe=existe, rc=rc), tempfile.TemporaryDirectory() as d:
                executavel(Path(d) / "python3", f"echo \"$@\" > chamada; exit {rc}")
                if existe:
                    (Path(d) / "base" / "scripts").mkdir(parents=True)
                    (Path(d) / "base" / "scripts" / "anotar-motivo.py").write_text("")
                self.assertEqual(bash(script, d, RUNNER_TEMP=d, REGRAS="failure", TEXTO="success").returncode, 0)
                chamada = Path(d) / "chamada"
                self.assertEqual(chamada.exists(), existe)
                if existe:
                    self.assertIn("--resultados failure success", chamada.read_text())

    def test_o_anotador_le_o_registro_que_o_passo_gravou(self):
        """Os dois passos em sequência: o motivo sai no stderr da ferramenta e tem de chegar à anotação."""
        casos = (("ci.yml", "forge-mutante", "scripts/anotar-motivo.py mutacao", "", "success", "success"),
                 ("catraca.yml", 'python3 "$script" --base', '"$anotador" catraca', "base", "failure", "skipped"),
                 ("catraca.yml", "--modo pr-texto", '"$anotador" catraca', "base", "success", "failure"))
        for arquivo, ferramenta, anotacao, onde, regras, texto in casos:
            with self.subTest(passo=ferramenta), tempfile.TemporaryDirectory() as d:
                executavel(Path(d) / "python3", f'[ "$1" = -I ] && exec "{sys.executable}" "$@"; echo motivo-no-stderr >&2; exit 1')
                executavel(Path(d) / "git", "[ \"$1\" != cat-file ]")
                (Path(d) / onde / "scripts").mkdir(parents=True)
                for nome in ("anotar-motivo.py", "falhas-no-resumo.py"):
                    shutil.copy(RAIZ / "scripts" / nome, Path(d) / onde / "scripts")
                self.assertEqual(bash(passo(arquivo, ferramenta), d, RUNNER_TEMP=d).returncode, 1)
                script = (passo(arquivo, anotacao) if onde else
                          re.search(r"run: (python3 .*)", bloco_do_passo(arquivo, anotacao))[1])
                r = bash(script, d, RUNNER_TEMP=d, REGRAS=regras, TEXTO=texto)
                self.assertEqual(len(erros(r.stdout.splitlines())), 1, r.stdout + r.stderr)
                self.assertIn("motivo-no-stderr", r.stdout)


if __name__ == "__main__":
    unittest.main()
