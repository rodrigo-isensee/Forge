"""BRIEF-PQ-SEM-VARIAVEL-NEM-RC (v052 E900.853): as provas do `brief gerar`, no Forge e fora dele, trazem o comando como o agente o roda:
nenhum `$` (variável, `$?`, `$(...)`) nem crase dentro dele, as refs dos afetados por extenso, e a conformidade aceita cada um. A
descrição do PR é provada pelo `pronto --so-corpo`, que lê o corpo do arquivo. Sem rede."""
import concurrent.futures
import os
import re
import shlex
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_forge_pronto as fp  # noqa: E402  (os módulos, não as classes: os testes deles não rodariam de novo aqui)
import test_pq_entrega_do_head as pq  # noqa: E402
import test_pq_sem_variavel_skills as hook  # noqa: E402
import test_pre_envio_brief as base  # noqa: E402
from ambiente_git import sem_manutencao  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

COBRE = ("bin/forge-check",)
fc = base.fc
CRASE = re.compile(r"`([^`]*)`")
CASOS = (("codigo", "E1.1", "forge:dev-exemplo"), ("pr", "E1.3", "forge:dev-exemplo"), ("review", "E1.4", "forge:revisor-exemplo"),
         ("seguranca", "E1.4", "forge:revisor-exemplo"), ("qa", "E1.4", "forge:revisor-exemplo"))
CATRACA_FALSA = ("import os, sys\nassert sys.argv[1:3] == ['--modo', 'pr-texto']\n"
                 "sys.exit('falta a seção' if 'incompleto' in os.environ['PR_BODY'] else 0)\n")


def provas(saida):
    """As linhas do `Pronto quando` e a que diz como gravar os logs (na volta, ela sai no Entregar)."""
    bloco = saida.split("## Pronto quando", 1)[1].split("\n## ", 1)[0]
    return [linha for linha in bloco.splitlines() if linha.startswith("- ")] + \
           [linha for linha in saida.splitlines() if linha.startswith("- logs do PQ da entrega: ") and linha not in bloco]


def comandos(linhas):
    return [trecho for linha in linhas for trecho in CRASE.findall(linha) if " " in trecho.strip()]


def literal(comando):
    """O comando com cada marcador trocado por um valor, como o agente faz."""
    for marcador, valor in (("<comando>", ".githooks/pre-push"), ("<log>", hook.LOG), ("<n>", "7")):
        comando = comando.replace(marcador, valor)
    return re.sub(r"<[^<>&|]+>", "x", comando)


class ProvasLiterais(unittest.TestCase):
    setUp, gerar = base.Gerar.setUp, base.Gerar.gerar

    def git(self, *args):
        env = sem_manutencao({"PATH": os.environ["PATH"], "HOME": str(self.tmp), "GIT_CONFIG_NOSYSTEM": "1"})
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args], cwd=self.tmp, check=True,
                              capture_output=True, text=True, env=env, timeout=60).stdout

    def test_nenhuma_prova_traz_variavel_nem_crase_e_o_hook_aceita(self):
        achados = {}
        for forge in (True, False):
            for etapa, cobre, destino in CASOS:
                with self.subTest(forge=forge, etapa=etapa):
                    linhas = provas(self.gerar(etapa, cobre, forge=forge, destino=destino))
                    self.assertGreaterEqual(len(linhas), 3)
                    self.assertEqual([linha for linha in linhas if "$" in linha or linha.count("`") % 2], [])
                    achados.update(dict.fromkeys((forge, literal(c)) for c in comandos(linhas)))
        self.assertGreaterEqual(len(achados), 15, achados)
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            vereditos = list(pool.map(lambda c: hook.decidir("brief", hook.AMBIENTES["forge" if c[0] else "projeto"], c[1]), achados))
        self.assertEqual([(c, erro) for c, (codigo, erro) in zip(achados, vereditos) if codigo], [])

    def test_a_receita_antiga_com_chaves_o_hook_recusa_no_projeto(self):  # controle: o hook está de pé e morde
        codigo, erro = hook.decidir("brief", hook.AMBIENTES["projeto"], "{ .githooks/pre-push; } > /tmp/forge-tmp/p.log 2>&1")
        self.assertEqual(codigo, 2, erro)

    def test_os_afetados_trazem_a_linha_pronta(self):
        linha = next(li for li in provas(self.gerar("codigo", "E1.1")) if "afetados" in li)
        comando = CRASE.search(linha).group(1)
        refs, prova = comando.split(" | ")
        self.assertEqual(prova, "FORGE_PREPUSH_SUITE=afetados .githooks/pre-push")
        programa, *args = shlex.split(refs)
        self.assertEqual(programa, "git")
        self.git("init", "-q", "-b", "melhoria/x")
        self.git("commit", "-q", "--allow-empty", "-m", "c")
        self.git("branch", "melhoria/x-2")  # a vizinha de mesmo prefixo não entra
        head = self.git("rev-parse", "HEAD").strip()
        self.assertEqual(self.git(*args), f"refs/heads/melhoria/x {head} refs/heads/melhoria/x {'0' * 40}\n")  # a linha que o git passa

    def test_branch_fora_da_forma_fica_com_o_marcador(self):
        with mock.patch.object(fc, "e_o_forge", return_value=True):
            linhas = fc.pqs_de_pre_envio(self.tmp, "codigo", "bin/forge-x", "x;rm -rf ~")
        self.assertIn("' refs/heads/<branch> | ", linhas[2])
        self.assertNotIn("rm -rf", "".join(linhas))

    def test_todo_brief_diz_como_gravar_o_codigo_de_saida(self):
        for etapa, cobre, destino in CASOS:
            with self.subTest(etapa=etapa):
                relatorio = self.gerar(etapa, cobre, destino=destino).split("\n## Relatório", 1)[1]
                self.assertIn("`<comando> > <log> 2>&1 && echo rc=0 >> <log> || echo rc=1 >> <log>`", relatorio)
                self.assertNotIn("$", relatorio)


class VoltaLiteral(pq.eb.Repo):
    ANTERIOR, volta = pq.Volta.ANTERIOR, pq.Volta.volta

    def test_a_volta_fora_do_forge_tambem(self):
        linhas = provas(self.volta("src/app.py", False))
        self.assertIn(fc.COMO_GRAVAR_OS_LOGS, linhas)
        self.assertEqual([linha for linha in linhas if "$" in linha], [])


class SoCorpo(unittest.TestCase):
    setUp, pronto = fp.CmdPronto.setUp, fp.CmdPronto.pronto

    def so_corpo(self, texto):
        (self.dir / "tests").mkdir(exist_ok=True)
        (self.dir / "tests" / "catraca.py").write_text(CATRACA_FALSA, encoding="utf-8")
        (self.dir / "corpo.md").write_text(texto, encoding="utf-8")
        return self.pronto("--base", "develop", "--so-corpo", "--corpo", str(self.dir / "corpo.md"))

    def test_corpo_bom_sai_0_sem_rodar_os_outros_passos(self):
        r = self.so_corpo("completo")
        self.assertEqual((r.returncode, r.stdout), (0, "pronto: só o corpo do PR, falhas: 0; o resto não foi conferido\n"), r.stderr)

    def test_corpo_que_a_catraca_reprova_sai_1_com_o_motivo(self):
        r = self.so_corpo("incompleto")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("falta a seção", r.stdout)

    def test_sem_corpo_nem_pr_reprova(self):
        r = self.pronto("--base", "develop", "--so-corpo")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("corpo do PR não conferido", r.stdout)


if __name__ == "__main__":
    unittest.main()
