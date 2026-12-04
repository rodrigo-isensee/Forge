"""PR-HOOK-PRAZO (E20.1, v046): o `forge-check pr` grava o resultado por head em `<diretório comum do git>/forge/pr/<head>/`, e o
hook `parecer` decide o `gh pr create` só lendo esse resultado (antes, refazia a checagem: 26 s com carga 22, e o prazo de 3 s recusava).
Sem o aprovado do mesmo head, branch e base, recusa e diz o comando a rodar antes.

Os testes que provam "só lê" rodam o hook com o `cmd_pr` e o `pedidos_da_branch` do `forge-check` trocados por uma saída 97: se o hook
refizesse a checagem, sairia 97 em vez de 0 ou 2."""
import contextlib
import io
import json
import os
import subprocess
import sys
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


if __name__ == "__main__":
    unittest.main()
