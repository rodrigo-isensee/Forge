"""PR-HOOK-PRAZO (E20.1, v046): o `forge-check pr` grava o resultado por head em `<diretório comum do git>/forge/pr/<head>/`, e o
hook `parecer` decide o `gh pr create` só lendo esse resultado (antes, refazia a checagem: 26 s com carga 22, e o prazo de 3 s recusava).
Sem o aprovado do mesmo head, branch e base, recusa e diz o comando a rodar antes.

Os testes que provam "só lê" rodam o hook com o `cmd_pr` e o `pedidos_da_branch` do `forge-check` trocados por uma saída 97: se o hook
refizesse a checagem, sairia 97 em vez de 0 ou 2."""
import contextlib
import io
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_forge import RAIZ, ambiente_limpo, git  # noqa: E402
import test_hooks  # noqa: E402
from test_hooks import (FIXTURES, FOLGA_DE_PAREDE_S, HOOKS, Fixture, RelogioFalso,  # noqa: E402
                        modulos_dos_hooks, montar_proc, rodar)
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

BASE = FIXTURES / "parecer" / "pr-com-pareceres-aprovados.json"
REFEZ = 97
# O hook como o Claude Code o roda (vigia de prazo de produção), com a checagem cara trocada por `os._exit(97)` e o tempo da decisão
# (do início do processo, com a carga do `forge-check` como módulo, até a saída) gravado no arquivo do 3.o argumento.
LANCADOR_SO_LE = """
import atexit, os, runpy, sys, time
inicio = time.monotonic()
sys.path.insert(0, sys.argv[1])
import _comum
fc = _comum.forge_check()
def refez(*args, **kwargs):
    os._exit(97)
fc.cmd_pr = fc.pedidos_da_branch = refez
destino = sys.argv[3]
atexit.register(lambda: open(destino, "w").write(str(time.monotonic() - inicio)))
sys.argv = [sys.argv[2]]
runpy.run_path(sys.argv[0], run_name="__main__")
"""
# A1 do review (E20.11): o mesmo hook com a conferência de hoje (`cmd_pr`) lenta, para o vigia de produção vencer nela.
LANCADOR_LENTO = """
import runpy, sys, time
sys.path.insert(0, sys.argv[1])
import _comum
_comum.forge_check().cmd_pr = lambda *args, **kwargs: time.sleep(60)
sys.argv = [sys.argv[2]]
runpy.run_path(sys.argv[0], run_name="__main__")
"""


# E3.185: o gh do runner do CI (sem GH_TOKEN) e o da máquina (com login) respondem diferente ao `gh pr view`; um falso no PATH responde
# como o do runner, sem rede, e o resultado gravado não depende de onde a suíte roda.
GH_DO_RUNNER = ("#!/bin/sh\necho 'gh: To use GitHub CLI in a GitHub Actions workflow, set the GH_TOKEN environment variable. Example:' >&2\n"
                "exit 4\n")


def forge_check(raiz, *args):
    pasta = raiz.parent / "gh-falso"
    pasta.mkdir(exist_ok=True)
    (pasta / "gh").write_text(GH_DO_RUNNER, encoding="utf-8")
    (pasta / "gh").chmod(0o755)
    env = ambiente_limpo()
    env["PATH"] = f"{pasta}{os.pathsep}{env.get('PATH', '')}"
    return subprocess.run([sys.executable, "-I", str(RAIZ / "bin" / "forge-check"), *args], cwd=raiz, env=env,
                          capture_output=True, text=True, timeout=300)


def registros(raiz):
    head = git("rev-parse", "HEAD", cwd=raiz).stdout.strip()
    pasta = raiz / ".git" / "forge" / "pr" / head
    return pasta, [json.loads(p.read_text(encoding="utf-8")) for p in sorted(pasta.glob("*.json"))] if pasta.is_dir() else []


class PrHookPrazo(unittest.TestCase):
    _pasta_temporaria = test_hooks.Hooks._pasta_temporaria

    def montar(self, com_resultado=True):
        """O fixture de review e QA aprovados (feature/x, pedido p1); com `com_resultado`, o aprovado gravado (`resultado_do_pr`)."""
        dados = json.loads(BASE.read_text(encoding="utf-8"))
        self.assertEqual(dados.pop("resultado_do_pr"), {"pedido": "p1", "base": "develop"})
        if com_resultado:
            dados["resultado_do_pr"] = {"pedido": "p1", "base": "develop"}
        self.tmp = self._pasta_temporaria()
        f = Fixture(self.tmp / "parecer" / "caso.json", dados)
        raiz, self.entrada = f.montar(self.tmp, os.getpid())
        f.executar_passos(raiz, None)
        return raiz

    def hook(self, raiz, comando=None):
        entrada = dict(self.entrada, tool_input={"command": comando}) if comando else self.entrada
        return rodar("parecer", entrada, raiz, montar_proc(self._pasta_temporaria(), None), {})

    def hook_so_lendo(self, raiz):
        """(resultado, segundos da decisão) com a checagem cara proibida e o prazo de produção."""
        tempo = self._pasta_temporaria() / "tempo"
        lancador = [sys.executable, "-c", LANCADOR_SO_LE, str(HOOKS), str(HOOKS / "parecer.py"), str(tempo)]
        with mock.patch.object(test_hooks, "lancador", lambda *a: lancador):
            r = rodar("parecer", self.entrada, raiz, montar_proc(self._pasta_temporaria(), None), {}, producao=True)
        return r, float(tempo.read_text(encoding="utf-8")) if tempo.exists() else None

    def hook_lento(self, raiz):
        """O hook com o vigia de produção e o `cmd_pr` lento: o prazo vence na conferência de hoje."""
        lancador = [sys.executable, "-I", "-c", LANCADOR_LENTO, str(HOOKS), str(HOOKS / "parecer.py")]
        with mock.patch.object(test_hooks, "lancador", lambda *a: lancador):
            return rodar("parecer", self.entrada, raiz, montar_proc(self._pasta_temporaria(), None), {}, producao=True)

    def um_registro(self, raiz):
        """(pasta, o registro do head): conta antes de desempacotar, para a base sem gravação falhar por asserção (A1 do QA, E20.11)."""
        pasta, lista = registros(raiz)
        self.assertEqual(len(lista), 1, "um registro gravado para o head")
        return pasta, lista[0]

    def test_aprovado_do_head_libera_so_lendo_dentro_do_prazo(self):
        raiz = self.montar()
        r, segundos = self.hook_so_lendo(raiz)
        self.assertEqual((r.returncode, r.stderr), (0, ""), "libera sem refazer a checagem (97 = refez)")
        _comum = modulos_dos_hooks()[0]
        self.assertLess(segundos, _comum.PRAZO_DA_DECISAO_S, "a decisão só lendo cabe no prazo de produção")

    def test_reprovado_do_head_recusa_so_lendo(self):
        raiz = self.montar()
        fc = modulos_dos_hooks()[0].forge_check()
        fc.gravar_resultado_do_pr(raiz, "p1", None, "develop", ["docs/qa/p1.md: parecer: reprovado (R-QA)"])
        r, _ = self.hook_so_lendo(raiz)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("R-REVIEW: forge-check pr p1 reprovou o head", r.stderr)
        self.assertIn("docs/qa/p1.md: parecer: reprovado", r.stderr)

    def test_head_diferente_recusa_e_diz_o_comando(self):
        raiz = self.montar()
        git("commit", "-q", "--allow-empty", "-m", "outro head", cwd=raiz)
        r = self.hook(raiz)
        self.assertEqual(r.returncode, 2, r.stderr)
        novo = git("rev-parse", "--short=7", "HEAD", cwd=raiz).stdout.strip()
        self.assertIn(f"sem resultado aprovado do forge-check pr para o head {novo}", r.stderr)
        self.assertIn("rode antes forge-check pr <pedido> --ref feature/x --base develop", r.stderr)

    def test_sem_resultado_recusa_mesmo_sem_violacao(self):
        raiz = self.montar(com_resultado=False)
        r = self.hook(raiz)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("R-REVIEW: sem resultado aprovado do forge-check pr", r.stderr)

    def test_resultado_de_outra_base_recusa(self):
        raiz = self.montar(com_resultado=False)
        fc = modulos_dos_hooks()[0].forge_check()
        fc.gravar_resultado_do_pr(raiz, "p1", None, None, [])  # o modo estrito, sem base: o PR pede a develop
        self.assertEqual([r["resultado"] for r in registros(raiz)[1]], ["aprovado"])
        r = self.hook(raiz)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("sem resultado aprovado do forge-check pr", r.stderr)

    def test_ilegivel_de_outra_branch_ou_de_outro_head_nao_vale(self):
        raiz = self.montar()
        pasta, registro = self.um_registro(raiz)
        aprovado = next(pasta.glob("*.json"))
        for nome, mudanca in (("outra branch", {"branch": "feature/y"}), ("outro head", {"head": "0" * 40}),
                              ("resultado estranho", {"resultado": "sim"}), ("outro escritor", {"escritor": "0" * 64}),
                              ("sem escritor", {"escritor": None})):
            with self.subTest(nome):
                aprovado.write_text(json.dumps({**registro, **mudanca}), encoding="utf-8")
                self.assertEqual(self.hook(raiz).returncode, 2)
        (pasta / "lixo.json").write_text("{", encoding="utf-8")
        aprovado.write_text(json.dumps(registro), encoding="utf-8")
        self.assertEqual(self.hook(raiz).returncode, 0, "o ilegível ao lado não derruba o aprovado")

    def test_pedido_da_branch_sem_resultado_recusa(self):
        raiz = self.montar()
        pasta, registro = self.um_registro(raiz)
        next(pasta.glob("*.json")).write_text(json.dumps({**registro, "pedidos_da_branch": ["p1", "p2"]}), encoding="utf-8")
        r = self.hook(raiz)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("sem resultado aprovado", r.stderr)

    def test_branch_sem_pedido_gravado_recusa(self):
        raiz = self.montar()
        pasta, registro = self.um_registro(raiz)
        next(pasta.glob("*.json")).write_text(json.dumps({**registro, "pedidos_da_branch": []}), encoding="utf-8")
        r, _ = self.hook_so_lendo(raiz)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("nenhum parecer com `branch: feature/x`", r.stderr)

    def test_pedidos_da_branch_malformado_nao_derruba_a_leitura(self):
        """`pedidos_da_branch` que não é lista vale como sem pedido (recusa); o item que não é texto é ignorado."""
        raiz = self.montar()
        pasta, registro = self.um_registro(raiz)
        for nome, pedidos, codigo, trecho in (("nulo", None, 2, "R-REVIEW: nenhum parecer com `branch: feature/x`"),
                                              ("item numérico", [1, "p1"], 0, "")):
            with self.subTest(nome):
                next(pasta.glob("*.json")).write_text(json.dumps({**registro, "pedidos_da_branch": pedidos}), encoding="utf-8")
                r = self.hook(raiz)
                self.assertEqual(r.returncode, codigo, r.stderr)
                self.assertTrue(r.stderr.startswith(trecho) and (codigo or not r.stderr), r.stderr)

    def test_merge_segue_a_conferencia_de_sempre(self):
        """O resultado gravado só decide o `gh pr create`: o `git merge` na develop confere como antes (com a checagem proibida, 97)."""
        raiz = self.montar()
        self.entrada = dict(self.entrada, tool_input={"command": "git merge feature/x"})
        git("switch", "-q", "develop", cwd=raiz)
        r, _ = self.hook_so_lendo(raiz)
        self.assertEqual(r.returncode, REFEZ, r.stderr)

    def test_merge_nao_le_o_reprovado_gravado(self):  # v049 E1.1782 (M17): o gravado é do `gh pr create`; o merge refaz a conferência
        """Com o reprovado gravado para o head, o `git merge` na develop não recusa por ele: confere como antes (97 = refez);
        lido, o reprovado recusaria com rc 2 sem conferir."""
        raiz = self.montar()
        fc = modulos_dos_hooks()[0].forge_check()
        fc.gravar_resultado_do_pr(raiz, "p1", None, "develop", ["docs/qa/p1.md: parecer: reprovado (R-QA)"])
        self.entrada = dict(self.entrada, tool_input={"command": "git merge feature/x"})
        git("switch", "-q", "develop", cwd=raiz)
        r, _ = self.hook_so_lendo(raiz)
        self.assertEqual(r.returncode, REFEZ, r.stderr)

    def test_prazo_vencido_diz_rode_antes_so_no_pr_create_sem_resultado(self):
        """A1 do review (E20.11): o prazo vencido na conferência de hoje do `gh pr create` sem resultado diz o comando que o grava;
        no merge, que não lê o resultado gravado, segue o contorno de sempre."""
        raiz = self.montar(com_resultado=False)
        r = self.hook_lento(raiz)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("R-REVIEW: o hook não decidiu", r.stderr)
        self.assertIn("Corrigir: rode antes forge-check pr", r.stderr)
        self.entrada = dict(self.entrada, tool_input={"command": "git merge feature/x"})
        git("switch", "-q", "develop", cwd=raiz)
        r = self.hook_lento(raiz)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn(f"Corrigir: {modulos_dos_hooks()[0].CONTORNO_DO_TETO[:20]}", r.stderr)  # a recusa corta em 200 caracteres
        self.assertNotIn("rode antes", r.stderr)


class GravacaoDoForgeCheck(unittest.TestCase):
    _pasta_temporaria = test_hooks.Hooks._pasta_temporaria
    montar = PrHookPrazo.montar
    hook_so_lendo = PrHookPrazo.hook_so_lendo
    um_registro = PrHookPrazo.um_registro

    def test_pr_grava_o_reprovado_e_o_hook_o_le(self):
        raiz = self.montar(com_resultado=False)
        r = forge_check(raiz, "pr", "p1", "--base", "develop")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)  # sem a conferência de entrega do pedido
        pasta, registro = self.um_registro(raiz)
        head = git("rev-parse", "HEAD", cwd=raiz).stdout.strip()
        develop = git("rev-parse", "develop", cwd=raiz).stdout.strip()
        self.assertEqual({k: registro[k] for k in ("contrato", "resultado", "pedido", "branch", "head", "base_sha", "pedidos_da_branch")},
                         {"contrato": 1, "resultado": "reprovado", "pedido": "p1", "branch": "feature/x", "head": head,
                          "base_sha": develop, "pedidos_da_branch": ["p1"]})
        self.assertTrue(str(registro["violacao"]).startswith("pr: conferência:"), registro["violacao"])
        self.assertEqual(pasta.stat().st_mode & 0o777, 0o700)
        r, _ = self.hook_so_lendo(raiz)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("reprovou o head", r.stderr)

    def test_pr_aprovado_grava_e_o_hook_libera_so_lendo(self):
        raiz = self.montar(com_resultado=False)
        conferido = git("rev-parse", "HEAD~1", cwd=raiz).stdout.strip()  # o commit do código; depois dele, só os pareceres
        pedido = raiz / "docs" / "pedidos" / "p1.md"
        pedido.parent.mkdir(parents=True)
        pedido.write_text(f"# p1\n\n## Histórico\n- 2026-11-11 10:00: entrega conferida {conferido}\n", encoding="utf-8")
        r = forge_check(raiz, "pr", "p1", "--base", "develop")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual([x["resultado"] for x in registros(raiz)[1]], ["aprovado"])
        r, _ = self.hook_so_lendo(raiz)
        self.assertEqual((r.returncode, r.stderr), (0, ""))

    def test_previo_e_head_sem_branch_nao_gravam(self):
        raiz = self.montar(com_resultado=False)
        forge_check(raiz, "pr", "p1", "--base", "develop", "--previo")
        self.assertEqual(registros(raiz)[1], [], "o pré-voo não é veredito")
        git("switch", "-q", "--detach", cwd=raiz)
        r = forge_check(raiz, "pr", "p1", "--base", "develop")
        self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(registros(raiz)[1], [], "sem branch, o hook não teria o que casar")

    def test_ref_ou_base_que_nao_resolvem_sao_ausentes(self):
        raiz = self.montar(com_resultado=False)
        fc = modulos_dos_hooks()[0].forge_check()
        fc.gravar_resultado_do_pr(raiz, "p1", None, None, [])  # aprovado no modo estrito: base_sha nulo

        def estado(ref, base):  # a exceção vira valor: o ramo de falha é conferido por asserção, não por erro do teste
            try:
                return fc.resultado_gravado_do_pr(raiz, "feature/x", ref, base)[0]
            except Exception as erro:  # noqa: BLE001
                return repr(erro)
        self.assertEqual(estado(None, None), "aprovado")
        self.assertEqual(estado(None, "refs/heads/nao-existe"), "ausente")
        self.assertEqual(estado("nao-existe", None), "ausente")
        motivo = fc.resultado_gravado_do_pr(raiz, "feature/x", "nao-existe", None)[1]  # sem head nem base dada: o comando sem --base
        self.assertIn("para o head ? da branch feature/x", motivo)
        self.assertTrue(motivo.endswith("rode antes forge-check pr <pedido> --ref feature/x"), motivo)

    def test_falha_ao_gravar_avisa_e_nao_muda_o_codigo(self):
        raiz = self.montar(com_resultado=False)
        (raiz / ".git" / "forge").write_text("não é pasta\n", encoding="utf-8")
        r = forge_check(raiz, "pr", "p1", "--base", "develop")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("pr: aviso: resultado não gravado para o hook", r.stderr)
        self.assertRegex(r.stderr, r"resultado não gravado para o hook \([^)\[]+\)")  # o motivo curto do sistema, sem o caminho
        self.assertNotIn("resultados antigos", r.stderr, "sem gravar, não poda")

    def test_gravar_poda_os_heads_que_nao_sao_mais_ponta(self):
        """A3 do review (E20.11): gravar apaga a pasta do head que deixou de ser ponta de branch; ficam a gravada, a de ponta de outra
        branch e o que não é pasta de head. Sem a lista das pontas, nada se apaga; a falha ao apagar só avisa."""
        raiz = self.montar(com_resultado=False)
        fc = modulos_dos_hooks()[0].forge_check()
        fc.gravar_resultado_do_pr(raiz, "p1", None, "develop", [])
        velha, _ = self.um_registro(raiz)
        develop = git("rev-parse", "develop", cwd=raiz).stdout.strip()
        orfa, ponta, alheia = velha.parent / ("0" * 40), velha.parent / develop, velha.parent / "nao-e-head"
        for pasta in (orfa, ponta, alheia):
            pasta.mkdir()
            (pasta / "x.json").write_text("{}", encoding="utf-8")
        git("commit", "-q", "--allow-empty", "-m", "outro head", cwd=raiz)
        git_de_verdade = fc.git
        sem_pontas = lambda r, *args, **kw: (1, "") if args[0] == "for-each-ref" else git_de_verdade(r, *args, **kw)  # noqa: E731
        with mock.patch.object(fc, "git", sem_pontas):
            fc.gravar_resultado_do_pr(raiz, "p1", None, "develop", [])
        self.assertTrue(orfa.is_dir() and velha.is_dir(), "sem a lista das pontas, não apaga")
        (orfa / "sub").mkdir()
        erro = io.StringIO()
        with contextlib.redirect_stderr(erro):
            try:  # a exceção vira texto: o ramo de falha é conferido por asserção, não por erro do teste
                fc.gravar_resultado_do_pr(raiz, "p1", None, "develop", [])
            except OSError as e:
                erro.write(f"exceção: {e!r}")
        self.assertRegex(erro.getvalue(), r"pr: aviso: resultados antigos não apagados \([^)\[]+\)")  # o motivo curto, sem o caminho
        (orfa / "sub").rmdir()
        fc.gravar_resultado_do_pr(raiz, "p1", None, "develop", [])
        nova, _ = self.um_registro(raiz)
        self.assertEqual(sorted(p.name for p in velha.parent.iterdir()), sorted([nova.name, develop, "nao-e-head"]))

    def test_poda_nao_segue_link_nem_abre_arquivo_nem_apaga_a_gravada(self):
        """A2 e A3 do QA (E20.25): o link com nome de sha para uma pasta de fora não é seguido (nada lá se apaga), o arquivo com nome
        de sha não é aberto como pasta (sem aviso) e a pasta recém-gravada fica mesmo com o head fora da lista das pontas."""
        raiz = self.montar(com_resultado=False)
        fc = modulos_dos_hooks()[0].forge_check()
        fc.gravar_resultado_do_pr(raiz, "p1", None, "develop", [])
        pasta, _ = self.um_registro(raiz)
        fora = self._pasta_temporaria() / "fora"
        fora.mkdir()
        (fora / "alvo.json").write_text("{}", encoding="utf-8")
        link, arquivo = pasta.parent / ("1" * 40), pasta.parent / ("2" * 40)
        link.symlink_to(fora, target_is_directory=True)
        arquivo.write_text("{}", encoding="utf-8")
        git_de_verdade = fc.git
        sem_o_head = lambda r, *args, **kw: (0, "") if args[0] == "for-each-ref" else git_de_verdade(r, *args, **kw)  # noqa: E731
        erro = io.StringIO()
        with mock.patch.object(fc, "git", sem_o_head), contextlib.redirect_stderr(erro):
            fc.gravar_resultado_do_pr(raiz, "p1", None, "develop", [])
        self.assertTrue((fora / "alvo.json").is_file(), "o link não é seguido: nada na pasta apontada se apaga")
        self.assertTrue(link.is_symlink() and arquivo.is_file(), "o link e o arquivo ficam")
        self.assertNotIn("resultados antigos", erro.getvalue(), "o arquivo com nome de sha não é aberto como pasta")
        self.assertEqual(self.um_registro(raiz)[0], pasta, "a pasta recém-gravada fica, mesmo fora das pontas")



# HOOK-PRAZO-SOB-CARGA (v049 E1.195; ideias I-298, I-197, I-185): o prazo da decisão dos hooks cresce com a carga de 1 min
# por núcleo, lida do kernel, até `PRAZO_DO_MERGE_S`, abaixo do `timeout` do hooks.json com folga; nunca encurta; o prazo
# vencido segue recusando (VIGIA-PRAZO-TRAVA). Os ataques do PR, um teste cada: carga forjada pelo ambiente, leitura que
# falha ou demora, Windows sem a leitura, prazo acima do teto do hooks.json.
_comum = modulos_dos_hooks()[0]


def com_carga(carga, nucleos=4):
    """Os patches de `os` que fazem a leitura da carga devolver `carga` (1 min) sobre `nucleos` núcleos da afinidade do
    processo (o `cpu_count` da máquina, 1000, não conta onde há afinidade)."""
    return (mock.patch.object(_comum.os, "getloadavg", lambda: (carga, 0.0, 0.0)),
            mock.patch.object(_comum.os, "sched_getaffinity", lambda _pid: set(range(nucleos)), create=True),
            mock.patch.object(_comum.os, "cpu_count", lambda: 1000))


class CalculoDoPrazo(unittest.TestCase):
    def prazo(self, carga, nucleos=4):
        leitura, afinidade, maquina = com_carga(carga, nucleos)
        with leitura, afinidade, maquina:
            return _comum.prazo_da_decisao()

    def test_cresce_com_a_carga_por_nucleo_ate_o_teto(self):
        base, teto = _comum.PRAZO_DA_DECISAO_S, _comum.PRAZO_DO_MERGE_S
        self.assertEqual(self.prazo(0.0), base, "máquina livre: o prazo comum")
        self.assertEqual(self.prazo(4.0), base, "carga igual aos núcleos: o prazo comum")
        self.assertEqual(self.prazo(6.0), round(base * 1.5, 1))
        self.assertEqual(self.prazo(6.0, nucleos=2), teto, "a mesma carga em menos núcleos pesa mais, até o teto")
        self.assertEqual(self.prazo(1e9), teto)

    def test_nunca_encurta_nem_o_prazo_largo_dos_testes(self):
        self.assertEqual(self.prazo(0.5), _comum.PRAZO_DA_DECISAO_S)
        with mock.patch.object(_comum, "PRAZO_DA_DECISAO_S", 120.0):
            self.assertEqual(self.prazo(1e9), 120.0)

    def test_ataque_carga_forjada_pelo_ambiente_nao_alonga(self):
        """As variáveis que o `agentes` lê nos testes (`FORGE_NPROC`, `FORGE_PROC`) e a do dono não entram na conta: com
        a carga real zerada, o prazo é o comum, e com qualquer carga, no máximo o teto."""
        proc = Path(self.id().replace(".", "-"))
        forjado = {"FORGE_NPROC": "1", "FORGE_PROC": str(proc), "FORGE_CARGA_LIVRE": "1", "FORGE_CARGA": "999"}
        with mock.patch.dict(os.environ, forjado):
            self.assertEqual(self.prazo(0.0), _comum.PRAZO_DA_DECISAO_S)
            self.assertEqual(self.prazo(1e12, nucleos=1), _comum.PRAZO_DO_MERGE_S)

    def test_ataque_leitura_que_falha_ou_valor_invalido_fica_no_prazo_comum(self):
        for erro in (OSError("sem /proc/loadavg"), ValueError("x"), TypeError("x")):
            with self.subTest(erro=type(erro).__name__), \
                    mock.patch.object(_comum.os, "getloadavg", mock.Mock(side_effect=erro)):
                self.assertEqual(_comum.carga_por_nucleo(), 0.0)
                self.assertEqual(_comum.prazo_da_decisao(), _comum.PRAZO_DA_DECISAO_S)
        for carga in (float("nan"), float("inf"), -5.0):
            with self.subTest(carga=carga):
                self.assertEqual(self.prazo(carga), _comum.PRAZO_DA_DECISAO_S)

    def test_ataque_windows_sem_a_leitura_da_carga_nem_a_afinidade(self):
        """Sem `os.getloadavg` (Windows nativo), o prazo comum; sem `sched_getaffinity` (macOS), conta `cpu_count`, e o
        `cpu_count` desconhecido vale 1 núcleo."""
        with mock.patch.object(_comum, "os", mock.Mock(spec=["cpu_count"], cpu_count=lambda: 4)):
            self.assertEqual(_comum.carga_por_nucleo(), 0.0)
        for nucleos, esperado in ((4, 2.0), (None, 8.0)):
            sem_afinidade = mock.Mock(spec=["cpu_count", "getloadavg"], cpu_count=lambda n=nucleos: n,
                                      getloadavg=lambda: (8.0, 0.0, 0.0))
            with self.subTest(nucleos=nucleos), mock.patch.object(_comum, "os", sem_afinidade):
                self.assertEqual(_comum.carga_por_nucleo(), esperado)

    def test_ataque_teto_cabe_no_timeout_do_hooks_json_com_folga(self):
        """O maior prazo da decisão, mais a sessão e o registro depois dele (`PRAZO_DA_SESSAO_S` cada), cabe no menor
        `timeout` dos hooks com vigia no hooks.json, com a folga de parede: senão o Claude Code mata o hook e libera."""
        d = json.loads((HOOKS / "hooks.json").read_text(encoding="utf-8"))
        limites = [h["timeout"] for grupos in d["hooks"].values() for g in grupos for h in g["hooks"]
                   if any(a.endswith(("/hooks/conformidade.py", "/hooks/parecer.py")) for a in h.get("args", []))]
        self.assertGreaterEqual(len(limites), 2, "o conformidade e o parecer no hooks.json")
        self.assertLessEqual(self.prazo(1e12, nucleos=1) + 2 * _comum.PRAZO_DA_SESSAO_S, min(limites) - FOLGA_DE_PAREDE_S)


class PrazoSobCargaNoVigia(unittest.TestCase):
    """O `executar` com o relógio falso (BP1): a carga alonga o vigia já armado no prazo comum, e o vencido recusa."""
    # pelo módulo, e não pelo nome: a classe importada no módulo rodaria aqui também (a soma do discover)
    setUp = test_hooks.SondaS1ComRelogioFalso.setUp
    decidir = test_hooks.SondaS1ComRelogioFalso.decidir
    CREATE = "gh pr create --draft --base develop --title x --body y"

    def test_carga_alta_libera_o_que_cabe_e_recusa_o_vencido(self):
        """Com carga 2 por núcleo, o prazo vai a 6 s: o git de 4 s, que recusava em 3 s, libera; o de 6 s recusa, com
        os 6 s no texto (VIGIA-PRAZO-TRAVA). O vigia arma 3 s, a carga o rearma, e a saída o desarma."""
        prazo = round(_comum.PRAZO_DA_DECISAO_S * 2.0, 1)
        saiu, erro, relogio = self.decidir(self.CREATE, (4.0,), carga=2.0)
        self.assertEqual((saiu, erro), (0, ""))
        self.assertEqual(relogio.armados, [_comum.PRAZO_DA_DECISAO_S, prazo, 0])
        saiu, erro, relogio = self.decidir(self.CREATE, (prazo,), carga=2.0)
        self.assertEqual(saiu, 2, erro)
        self.assertRegex(erro, f"^R-REVIEW: o hook não decidiu em {prazo:g} s ")
        self.assertEqual(relogio.armados, [_comum.PRAZO_DA_DECISAO_S, prazo, 0, *[_comum.PRAZO_DA_SESSAO_S, 0] * 2])

    def test_carga_conta_da_partida_do_processo(self):
        """A idade do processo sai do prazo alongado, como do comum (A6 no #888)."""
        saiu, erro, _ = self.decidir(self.CREATE, (3.9,), carga=2.0, idade=2.0)
        self.assertEqual((saiu, erro), (0, ""))
        saiu, erro, relogio = self.decidir(self.CREATE, (4.0,), carga=2.0, idade=2.0)
        self.assertEqual(saiu, 2, erro)
        self.assertEqual(relogio.armados[:2], [_comum.PRAZO_DA_DECISAO_S - 2.0, round(_comum.PRAZO_DA_DECISAO_S * 2.0, 1) - 2.0])

    def test_merge_sob_carga_nao_encurta(self):
        """O `gh pr merge` sob carga fica com o prazo longo: a carga no teto não o rearma para baixo."""
        for carga in (2.0, 1e9):
            with self.subTest(carga=carga):
                saiu, erro, relogio = self.decidir("gh pr merge feature/x --squash", (_comum.PRAZO_DO_MERGE_S - 0.1,), carga=carga)
                self.assertEqual((saiu, erro), (0, ""))
                self.assertEqual(relogio.armados[-2:], [_comum.PRAZO_DO_MERGE_S, 0])

    def test_prazo_no_teto_do_merge_nao_le_a_carga(self):
        """CORPUS-CUSTO-CONTADOR: com o prazo do hook já no teto do merge (o largo dos testes), a carga não alonga e não
        se lê; logo abaixo dele, lê."""
        for prazo, lidas in ((_comum.PRAZO_DO_MERGE_S, 0), (120.0, 0), (_comum.PRAZO_DO_MERGE_S - 0.1, 1)):
            chamadas = []
            with self.subTest(prazo=prazo), mock.patch.object(_comum, "PRAZO_DA_DECISAO_S", prazo):
                saiu, erro, _ = self.decidir(self.CREATE, (), carga=lambda: chamadas.append(1) or 0.0)
                self.assertEqual((saiu, erro, len(chamadas)), (0, "", lidas))

    def test_ataque_leitura_da_carga_que_demora_recusa_no_prazo_comum(self):
        """A leitura que trava (um `/proc` lento) roda sob o vigia já armado: o prazo comum vence e recusa, em vez de o
        corte de 10 s do Claude Code liberar."""
        relogio = RelogioFalso(_comum.PrazoVencido)

        def lenta():
            relogio.dormir(60.0)
            return 9.0
        saiu, erro, relogio = self.decidir(self.CREATE, (), relogio=relogio, carga=lenta)
        self.assertEqual(saiu, 2, erro)
        self.assertRegex(erro, f"^R-REVIEW: o hook não decidiu em {_comum.PRAZO_DA_DECISAO_S:g} s ")
        self.assertEqual(relogio.agora, _comum.PRAZO_DA_DECISAO_S)
        self.assertEqual(relogio.armados, [_comum.PRAZO_DA_DECISAO_S, 0, *[_comum.PRAZO_DA_SESSAO_S, 0] * 2])


class LancadorDosTestes(unittest.TestCase):
    def test_producao_fixa_a_carga_e_producao_carga_usa_a_real(self):
        """O lançador dos fixtures: `producao` fixa a carga em 0 (a fronteira dos 3 s não depende da máquina); com
        `carga_real`, o hook lê a carga real, como no Claude Code."""
        modo = [test_hooks.lancador("conformidade", producao=p, carga_real=c)[6] for p, c in
                ((True, False), (True, True), (False, True))]
        self.assertEqual(modo, ["producao", "producao-carga", str(test_hooks.PRAZO_DA_DECISAO_NOS_TESTES)])


class RegistroDoPrazoVencido(unittest.TestCase):
    """v049 E1.449 (PR-1 de HOOK-PRAZO-3S-CLONE-RECEM, `docs/arquitetura/v049-hook-prazo-clone-recem.md`): a linha do erros.log do
    prazo vencido diz a carga lida, os núcleos, a CPU do processo e o passo em que o hook parou, e existe também na cópia do
    Forge sem `.forge/`. É o oráculo das hipóteses H1 a H3 (carga atrasada, núcleos do container, git frio). O relógio é o
    falso (BP1) e a leitura do sistema (`os.getloadavg`, `sched_getaffinity`, `os.times`) é trocada, sem depender da máquina.
    Cada campo é `nome=valor` na linha (carga = a de 1 min lida; nucleos = os da afinidade; cpu = s de CPU do processo e dos
    filhos); o texto antigo ("prazo de N s da decisão vencido") continua nela."""
    CREATE = "gh pr create --draft --base develop --title x --body y"
    LINHA = r"prazo de 3 s da decisão vencido"

    def criar_raiz(self, forge_sem_estado=False):
        raiz = Path(tempfile.mkdtemp(prefix="forge-registro-"))
        self.addCleanup(shutil.rmtree, raiz, ignore_errors=True)
        git("init", "-q", "-b", "develop", cwd=raiz)
        if forge_sem_estado:  # a cópia do Forge: o manifesto e nenhum `.forge/`
            (raiz / ".claude-plugin").mkdir()
            (raiz / ".claude-plugin" / "plugin.json").write_text('{"name": "forge"}', encoding="utf-8")
        else:
            (raiz / ".forge").mkdir()
            (raiz / ".forge" / "versao").write_text("0.0.0\n", encoding="utf-8")
        return raiz

    def decidir(self, raiz, funcao, carga=8.0, nucleos=4, cpu=0.5, relogio=None):
        """Roda o `executar` do `parecer` no relógio falso, com a carga de 1 min `carga` sobre `nucleos` núcleos e `cpu` s de
        CPU do processo e dos filhos; devolve (código, stderr). A `funcao` recebe o hook e o relógio."""
        _comum, _, parecer = modulos_dos_hooks()
        relogio = relogio or RelogioFalso(_comum.PrazoVencido)
        entrada = {"tool_name": "Bash", "tool_input": {"command": self.CREATE}, "hook_event_name": "PreToolUse", "cwd": str(raiz)}
        ambiente = {k: v for k, v in os.environ.items() if k != "FORGE_GUARDA_ABERTA"}
        leitura, afinidade, maquina = com_carga(carga, nucleos)
        tempos = mock.patch.object(_comum.os, "times", lambda: os.times_result((cpu, 0.0, 0.0, 0.0, 5.0)))
        with mock.patch.dict(os.environ, {**ambiente, "CLAUDE_PROJECT_DIR": str(raiz)}, clear=True), \
                mock.patch("sys.stdin", io.StringIO(json.dumps(entrada))), leitura, afinidade, maquina, tempos, \
                contextlib.redirect_stderr(io.StringIO()) as erro, self.assertRaises(SystemExit) as saida:
            _comum.executar("parecer", lambda hook: funcao(hook, relogio), parecer.CriticoOuAlias, clone_do_forge=True,
                            regra_do_prazo="R-REVIEW", prazo_longo=parecer.MERGE_DE_PR, relogio=relogio, armar=relogio.armar,
                            idade=0.0)
        return saida.exception.code, erro.getvalue()

    def linhas(self, raiz):
        """As linhas do erros.log do prazo vencido: `.forge/run/` da raiz declarada ou, no recuo do clone, o diretório comum."""
        achadas = []
        for log in (raiz / ".forge" / "run" / "erros.log", raiz / ".git" / "forge" / "run" / "erros.log"):
            if log.is_file():
                achadas += [x for x in log.read_text(encoding="utf-8").splitlines() if "da decisão vencido" in x]
        return achadas

    def campo(self, linha, nome):
        achado = re.search(rf"\b{nome}=(\S+)", linha)
        self.assertIsNotNone(achado, f"`{nome}=` na linha: {linha!r}")
        return achado.group(1).rstrip(",;")

    def test_a_linha_do_prazo_vencido_traz_carga_nucleos_cpu_e_passo(self):
        """Carga 2 sobre 4 núcleos (0,5 por núcleo) deixa o prazo em 3 s: o git de 4 s vence, e a linha traz o lido (o clone
        H1: carga baixa, CPU baixa). Quebra se qualquer dos quatro campos sumir ou vier com valor que não é o lido."""
        raiz = self.criar_raiz()
        saiu, erro = self.decidir(raiz, lambda hook, relogio: relogio.dormir(4.0), carga=2.0, nucleos=4, cpu=0.5)
        self.assertEqual(saiu, 2, erro)
        linhas = self.linhas(raiz)
        self.assertEqual(len(linhas), 1, linhas)
        self.assertRegex(linhas[0], self.LINHA)
        self.assertEqual(float(self.campo(linhas[0], "carga")), 2.0)
        self.assertEqual(float(self.campo(linhas[0], "nucleos")), 4.0)
        self.assertEqual(float(self.campo(linhas[0], "cpu")), 0.5)
        self.assertTrue(self.campo(linhas[0], "passo"))

    def test_os_campos_sao_os_da_hora_do_vencimento_e_nao_valores_fixos(self):
        """Carga 8 sobre 4 núcleos alonga o prazo a 6 s; com 9 s de git vence aí, e a CPU é 2,5 s: a linha traz 8, 4 e 2,5."""
        raiz = self.criar_raiz()
        saiu, erro = self.decidir(raiz, lambda hook, relogio: relogio.dormir(9.0), carga=8.0, nucleos=4, cpu=2.5)
        self.assertEqual(saiu, 2, erro)
        linhas = self.linhas(raiz)
        self.assertEqual(len(linhas), 1, linhas)
        self.assertRegex(linhas[0], r"prazo de 6 s da decisão vencido")
        self.assertEqual(float(self.campo(linhas[0], "carga")), 8.0)
        self.assertEqual(float(self.campo(linhas[0], "nucleos")), 4.0)
        self.assertEqual(float(self.campo(linhas[0], "cpu")), 2.5)

    def test_o_passo_diz_onde_o_hook_parou(self):
        """Vencer na leitura da carga e vencer na decisão do hook dão passos diferentes: o `passo=` distingue as paradas
        (a H3, git frio, só se separa das outras se o passo for o da decisão)."""
        _comum, _, _ = modulos_dos_hooks()
        raiz_carga, raiz_funcao = self.criar_raiz(), self.criar_raiz()
        relogio = RelogioFalso(_comum.PrazoVencido)

        def lenta():  # a leitura da carga (um `/proc` lento) vence o vigia já armado
            relogio.dormir(60.0)
            return 9.0
        with mock.patch.object(_comum, "carga_por_nucleo", lenta):
            saiu, erro = self.decidir(raiz_carga, lambda hook, rel: None, relogio=relogio)
        self.assertEqual(saiu, 2, erro)
        saiu, erro = self.decidir(raiz_funcao, lambda hook, rel: rel.dormir(4.0), carga=0.0)
        self.assertEqual(saiu, 2, erro)
        na_carga, na_funcao = self.linhas(raiz_carga), self.linhas(raiz_funcao)
        self.assertEqual((len(na_carga), len(na_funcao)), (1, 1))
        self.assertNotEqual(self.campo(na_carga[0], "passo"), self.campo(na_funcao[0], "passo"))

    def test_copia_do_forge_sem_estado_a_linha_existe(self):
        """O vigia vence antes de o hook achar a raiz (a leitura do git, o caso do clone recém-feito): na cópia do Forge sem
        `.forge/`, hoje não há onde gravar e a linha se perde. O registro recua para `.forge/run` da raiz declarada."""
        raiz = self.criar_raiz(forge_sem_estado=True)
        saiu, erro = self.decidir(raiz, lambda hook, relogio: relogio.dormir(4.0), carga=0.0, cpu=0.1)
        self.assertEqual(saiu, 2, erro)
        linhas = self.linhas(raiz)
        self.assertEqual(len(linhas), 1, linhas)
        self.assertRegex(linhas[0], self.LINHA)
        for campo in ("carga", "nucleos", "cpu", "passo"):
            self.campo(linhas[0], campo)

    def test_controle_o_registro_novo_nao_muda_a_decisao(self):
        """Passa antes e depois: o prazo vencido recusa com a mesma mensagem, com ou sem estado para gravar."""
        for forge_sem_estado in (False, True):
            with self.subTest(forge_sem_estado=forge_sem_estado):
                raiz = self.criar_raiz(forge_sem_estado)
                saiu, erro = self.decidir(raiz, lambda hook, relogio: relogio.dormir(4.0), carga=0.0)
                self.assertEqual(saiu, 2, erro)
                self.assertRegex(erro, r"^R-REVIEW: o hook não decidiu em 3 s ")

    def test_controle_dentro_do_prazo_nao_registra_nada(self):
        """Passa antes e depois: o git de 2 s cabe no prazo de 3 s, libera e não grava linha de prazo vencido."""
        raiz = self.criar_raiz()
        saiu, erro = self.decidir(raiz, lambda hook, relogio: relogio.dormir(2.0), carga=0.0)
        self.assertEqual((saiu, erro), (0, ""))
        self.assertEqual(self.linhas(raiz), [])

    def test_raiz_declarada_que_nao_e_projeto_nem_clone_fica_sem_erros_log(self):
        """Desvio 3 do desenho: o recuo do registro só vale para a raiz declarada que é projeto ou clone do Forge. Uma pasta
        qualquer (git sem `.forge/` nem manifesto) vence o prazo e não ganha `.forge/` nem erros.log: o hook não
        escreve onde a sessão apontar. Quebra se o recuo aceitar a raiz declarada sem a conferência de `raiz_de_estado`."""
        raiz = Path(tempfile.mkdtemp(prefix="forge-registro-"))
        self.addCleanup(shutil.rmtree, raiz, ignore_errors=True)
        git("init", "-q", "-b", "develop", cwd=raiz)
        saiu, erro = self.decidir(raiz, lambda hook, relogio: relogio.dormir(4.0), carga=0.0)
        self.assertIn(saiu, (0, 2), erro)
        achados = [str(x) for x in raiz.rglob("erros.log*")] + [str(x) for x in raiz.rglob(".forge")]
        self.assertEqual(achados, [])

    def test_erro_interno_comum_nao_leva_a_medida_da_maquina(self):
        """A medida (`carga=`, `nucleos=`, `cpu=`, `passo=`) é só da linha do prazo vencido: o erro interno comum (ADR 0003)
        grava a linha de sempre, sem os campos. Quebra se a medida passar a sair em toda linha do erros.log."""
        raiz = self.criar_raiz()

        def falha(hook, relogio):
            raise RuntimeError("falha interna de teste")
        self.decidir(raiz, falha, carga=2.0)
        log = (raiz / ".forge" / "run" / "erros.log").read_text(encoding="utf-8").splitlines()
        comuns = [x for x in log if "RuntimeError: falha interna de teste" in x]
        self.assertEqual(len(comuns), 1, log)
        for campo in ("carga=", "nucleos=", "cpu=", "passo="):
            self.assertNotIn(campo, comuns[0])

    def test_leitura_que_falha_fica_com_ponto_de_interrogacao(self):
        """O ramo `=?` de `medida_da_maquina` (A3 do review): `os.getloadavg` que levanta `OSError` deixa `carga=?` e
        mantém `nucleos=` e `cpu=` lidos, sem exceção. Quebra se a leitura que falha derrubar a linha ou sumir com o campo."""
        _comum, _, _ = modulos_dos_hooks()
        _, afinidade, maquina = com_carga(0.0, 4)
        with mock.patch.object(_comum.os, "getloadavg", mock.Mock(side_effect=OSError("sem /proc/loadavg"))), \
                afinidade, maquina, mock.patch.object(_comum.os, "times", lambda: os.times_result((0.5, 0.0, 0.0, 0.0, 5.0))):
            self.assertEqual(_comum.medida_da_maquina(), "carga=? nucleos=4 cpu=0.50")


class RelogioDoSinal(RelogioFalso):
    """O relógio falso (BP1) cujo vencimento chama o tratador do SIGALRM que o vigia instalou, como o alarme real: o
    tratador lança `PrazoVencido` ou rearma, e o sono segue até o fim (o `git` que o sinal interrompe e o Python retoma)."""

    def dormir(self, segundos):
        fim = self.agora + segundos
        while self.prazo is not None and fim >= self.prazo:
            self.agora, self.prazo = self.prazo, None
            signal.getsignal(signal.SIGALRM)(signal.SIGALRM, None)
        self.agora = fim


class PrazoDoGitFrio(unittest.TestCase):
    """HOOK-PRAZO-3S-CLONE-RECEM (v049 E1.1261). A medida do E1.449 na cópia recém-criada (`carga=11.39 nucleos=12 cpu=2.58`,
    1 min e 23 s depois da cópia) e as das outras cópias (cpu de 1,1 a 3,5 s em 3 s) mostram o hook trabalhando no
    vencimento, não parado. O vencimento do prazo comum com a CPU dos `git` filhos (`os.times`, contada pelo kernel) em pelo
    menos metade da parede rearma uma vez até o teto (`PRAZO_DO_MERGE_S`); o `git` parado (FIFO, sono, rede) e a CPU do
    próprio hook recusam no prazo comum, como antes. O relógio é o falso que chama o tratador do sinal (`RelogioDoSinal`),
    e `os.times` devolve a CPU dos filhos (ou a do próprio processo) como fração da parede."""
    setUp = test_hooks.SondaS1ComRelogioFalso.setUp
    CREATE = PrazoSobCargaNoVigia.CREATE
    FRIO = 2.58 / 3.0  # a fração de CPU medida na cópia recém-criada (E1.449)

    def decidir(self, passos, fracao, comando=None, carga=0.0, idade=0.0, proprio=False):
        """`fracao` da parede em CPU dos filhos (`proprio`: do próprio processo, a busca do `re`)."""
        _comum, _, _ = modulos_dos_hooks()
        relogio = RelogioDoSinal(_comum.PrazoVencido)

        def vezes():
            cpu = relogio.agora * fracao
            return os.times_result((cpu, 0.0, 0.0, 0.0, relogio.agora) if proprio else (0.0, 0.0, cpu, 0.0, relogio.agora))
        tempos = mock.patch.object(_comum.os, "times", vezes)
        with tempos:
            return test_hooks.SondaS1ComRelogioFalso.decidir(self, comando or self.CREATE, passos, relogio=relogio,
                                                             idade=idade, carga=carga)

    def test_git_frio_que_trabalha_decide_sem_recusa_por_prazo(self):
        """O git frio de 3,5 a 7,4 s, com a CPU medida na cópia nova, decide sem recusa por prazo (recusas = 0); antes,
        todos recusavam em 3 s. O vigia arma 3 s, rearma uma vez até 7,5 s contados da partida, e a saída o desarma."""
        _comum, _, _ = modulos_dos_hooks()
        teto, base = _comum.PRAZO_DO_MERGE_S, _comum.PRAZO_DA_DECISAO_S
        recusas = []
        for git_frio in (3.5, 4.0, 5.0, 6.0, teto - 0.1):
            saiu, erro, relogio = self.decidir((git_frio,), self.FRIO)
            if saiu:
                recusas.append((git_frio, erro))
            else:
                self.assertEqual(relogio.armados, [base, teto - base, 0])
        self.assertEqual(recusas, [])

    def test_limiar_metade_da_parede(self):
        """Metade exata da parede em CPU rearma; abaixo dela, recusa no prazo comum."""
        _comum, _, _ = modulos_dos_hooks()
        saiu, erro, _ = self.decidir((4.0,), 0.5)
        self.assertEqual((saiu, erro), (0, ""))
        saiu, erro, _ = self.decidir((4.0,), 0.49)
        self.assertEqual(saiu, 2, erro)
        self.assertRegex(erro, f"^R-REVIEW: o hook não decidiu em {_comum.PRAZO_DA_DECISAO_S:g} s ")

    def test_ataque_prazo_maior_nao_vira_brecha_o_estouro_recusa_no_teto(self):
        """Ataque 1: o git que trabalha e não acaba (cópia enorme, lento de propósito) ganha só o teto e recusa nele
        (fail-closed), com o teto no texto; o segundo vencimento não rearma."""
        _comum, _, _ = modulos_dos_hooks()
        teto, base = _comum.PRAZO_DO_MERGE_S, _comum.PRAZO_DA_DECISAO_S
        for fracao in (self.FRIO, 1.0):
            with self.subTest(fracao=fracao):
                saiu, erro, relogio = self.decidir((60.0,), fracao)
                self.assertEqual(saiu, 2, erro)
                self.assertRegex(erro, f"^R-REVIEW: o hook não decidiu em {teto:g} s a chamada com ação crítica")
                self.assertEqual(relogio.armados, [base, teto - base, 0, *[_comum.PRAZO_DA_SESSAO_S, 0] * 2])

    def test_ataque_dado_forjavel_nao_alonga(self):
        """Ataque 2: a cópia com cara de recém-clonada (marca na pasta, mtime do `.git` agora, variáveis de ambiente) e o
        processo parado (CPU 0: FIFO, sono) recusam no prazo comum; só a CPU contada pelo kernel alonga."""
        _comum, _, _ = modulos_dos_hooks()
        (self.raiz / ".forge" / "clone-recem").write_text("1\n", encoding="utf-8")
        agora = time.time()
        os.utime(self.raiz / ".git", (agora, agora))
        forjado = {"FORGE_CLONE_RECEM": "1", "FORGE_CPU": "999", "FORGE_PRAZO": "60"}
        with mock.patch.dict(os.environ, forjado):
            saiu, erro, relogio = self.decidir((4.0,), 0.0)
        self.assertEqual(saiu, 2, erro)
        self.assertRegex(erro, f"^R-REVIEW: o hook não decidiu em {_comum.PRAZO_DA_DECISAO_S:g} s ")
        self.assertEqual(relogio.armados, [_comum.PRAZO_DA_DECISAO_S, 0, *[_comum.PRAZO_DA_SESSAO_S, 0] * 2])

    def test_ataque_cpu_do_proprio_hook_nao_alonga(self):
        """O texto que faz o próprio hook trabalhar (a busca do `re` num texto longo) recusa no prazo comum, mesmo com toda
        a parede em CPU: só a CPU dos `git` filhos alonga, e o abuso não ganha 7,5 s de CPU."""
        _comum, _, _ = modulos_dos_hooks()
        saiu, erro, relogio = self.decidir((60.0,), 1.0, proprio=True)
        self.assertEqual(saiu, 2, erro)
        self.assertRegex(erro, f"^R-REVIEW: o hook não decidiu em {_comum.PRAZO_DA_DECISAO_S:g} s ")
        self.assertEqual(relogio.armados, [_comum.PRAZO_DA_DECISAO_S, 0, *[_comum.PRAZO_DA_SESSAO_S, 0] * 2])

    def test_ataque_a_cpu_de_antes_do_executar_nao_alonga(self):
        """A CPU conta da partida do `executar`: a real que o hook gasta em processo, com o git falso parado 4 s no relógio
        falso, e a de um processo que já gastou 1000 s antes dele (o driver do lote) ficam abaixo da metade e recusam em 3 s."""
        _comum, _, _ = modulos_dos_hooks()
        for antes in (None, 1000.0):
            relogio = RelogioDoSinal(_comum.PrazoVencido)
            tempos = (mock.patch.object(_comum.os, "times", lambda a=antes: os.times_result((0.0, 0.0, a, 0.0, 0.0)))
                      if antes else contextlib.nullcontext())
            with self.subTest(antes=antes), tempos:
                saiu, erro, _ = test_hooks.SondaS1ComRelogioFalso.decidir(self, self.CREATE, (4.0,), relogio=relogio)
                self.assertEqual(saiu, 2, erro)
                self.assertRegex(erro, f"^R-REVIEW: o hook não decidiu em {_comum.PRAZO_DA_DECISAO_S:g} s ")

    def test_ataque_o_teto_nao_some(self):
        """Ataque 3: o rearme vai ao teto e nunca acima dele. Com a carga já no teto ou no `gh pr merge`, não rearma; com a
        carga em 6 s, vai a 7,5 s (não a 6 s mais algo); com a idade do processo, o teto conta da partida dele."""
        _comum, _, _ = modulos_dos_hooks()
        teto, base, sessao = _comum.PRAZO_DO_MERGE_S, _comum.PRAZO_DA_DECISAO_S, [_comum.PRAZO_DA_SESSAO_S, 0] * 2
        casos = (({"carga": 1e9}, [base, teto, 0, *sessao]),
                 ({"comando": "gh pr merge feature/x --squash"}, [base, teto, 0, *sessao]),
                 ({"carga": 2.0}, [base, 2 * base, teto - 2 * base, 0, *sessao]),
                 ({"idade": 2.0}, [base - 2.0, teto - base, 0, *sessao]))
        for opcoes, armados in casos:
            with self.subTest(**opcoes):
                saiu, erro, relogio = self.decidir((60.0,), 1.0, **opcoes)
                self.assertEqual(saiu, 2, erro)
                self.assertRegex(erro, f"^R-REVIEW: o hook não decidiu em {teto:g} s ")
                self.assertEqual([round(x, 6) for x in relogio.armados], armados)


if __name__ == "__main__":
    unittest.main()
