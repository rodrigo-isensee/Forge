"""FECHAR-USA-FORGE-CHECK-DA-ARVORE (v048 E14.105): fora do modo de teste, o `forge-fechar` usa o `forge-check` ao lado dele (a mesma
árvore, com o link do próprio script resolvido) quando existe e é executável; só sem ele, o do PATH (o do plugin instalado, outra versão).
O ao lado que é link (alvo no log) ou que difere do bin/forge-check da origin/develop é recusado antes do passo 1. A linha
`forge-check usado:` do log diz qual foi. O modo de teste (FORGE_FECHAR_TESTE=1, FORGE_CHECK) não muda.

O ambiente vem de `test_fechar.AmbienteFechar` (repositório temporário, `gh` falso), herdado sem os testes de `Fechar`.
A pasta temporária é sorteada de novo enquanto o caminho formar um token que o `mascarar` do forge-fechar troca por `***`
(TESTE-FECHAR-MASCARA-GHU-INSTAVEL, v049 E1.1220): os testes comparam o caminho com a linha mascarada do log.
"""
import functools
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)

FALSO = '#!/usr/bin/env bash\necho "{marca} $*" >> "$REGISTRO"\nexit 1\n'
MASCARADO = re.compile(r"gh[pousr]_|github_pat_")  # o que o `mascarar` de bin/forge-fechar troca por *** até o fim do nome


def pasta_sem_mascara(sortear, **kw):
    """Pasta de `sortear(**kw)` cujo caminho não forma token mascarado; a sorteada com token é apagada e sorteada de novo."""
    for _ in range(20):
        pasta = sortear(**kw)
        if not MASCARADO.search(pasta):
            return pasta
        shutil.rmtree(pasta, ignore_errors=True)
    raise RuntimeError(f"20 pastas sorteadas com token mascarado (a última: {pasta}); troque o TMPDIR")


class CheckDaArvore(base.AmbienteFechar, unittest.TestCase):
    def setUp(self):
        with mock.patch.object(base.tempfile, "mkdtemp", functools.partial(pasta_sem_mascara, tempfile.mkdtemp)):
            super().setUp()
        self.fab = self.tmp / "fab" / "bin"
        self.fab.mkdir(parents=True)
        shutil.copy(base.SCRIPT, self.fab / "forge-fechar")
        self.caminho = self.tmp / "caminho"
        self.caminho.mkdir()
        self.falso(self.caminho / "forge-check", "do-path")
        (self.caminho / "gh").symlink_to(self.tmp / "gh")
        # FECHAR-NUNCA-AUTO: fora do modo de teste a cópia tem de ser a da origin/develop
        (self.proj / "bin").mkdir()
        self.publicar("forge-fechar", base.SCRIPT)

    def publicar(self, nome, origem):
        """Comita `origem` como bin/<nome> na develop do projeto (a origin/develop que o forge-fechar confere)."""
        shutil.copy(origem, self.proj / "bin" / nome)
        self.git("add", f"bin/{nome}")
        self.git("commit", "-q", "-m", f"chore: {nome}")
        self.git("push", "-q", "origin", "develop")

    def falso(self, caminho, marca, executavel=True):
        caminho.write_text(FALSO.format(marca=marca), encoding="utf-8")
        caminho.chmod(0o755 if executavel else 0o644)

    def ao_lado(self, marca="ao-lado"):
        """O forge-check ao lado, executável e igual ao da origin/develop."""
        self.falso(self.fab / "forge-check", marca)
        self.publicar("forge-check", self.fab / "forge-check")

    def rodar(self, teste=False, script=None, caminho=None, **extra):
        fora = ("FORGE_CHECK", "FORGE_GH", "FORGE_PROMOVER", "FORGE_FECHAR_INTERVALO", "FORGE_FECHAR_PAUSA")
        env = {k: v for k, v in self.env.items() if k not in fora + (() if teste else ("FORGE_FECHAR_TESTE",))}
        env["PATH"] = f"{caminho or self.caminho}:{env['PATH']}"
        self.destino_do_forge(env, self.fab.parent)
        if teste:
            env.update(FORGE_CHECK=str(self.tmp / "check"), FORGE_GH=str(self.tmp / "gh"))
        env.update(extra)
        r = subprocess.run(["bash", str(script or self.fab / "forge-fechar"), "p1", "--ref", "melhoria/x"], cwd=self.proj, env=env,
                           capture_output=True, text=True, timeout=60)
        logs = list((self.tmp / "logs").glob("forge-fechar-*.log"))
        self.assertEqual(len(logs), 1, r.stdout + r.stderr)
        return r, logs[0].read_text(encoding="utf-8")

    def marcas(self):
        return [c.split()[0] for c in self.chamadas() if c.split()[0] != "gh" and c.split()[1:2] == ["pr"]]

    def test_com_o_forge_check_ao_lado_usa_o_dele_e_nao_o_do_path(self):
        self.ao_lado()
        r, log = self.rodar()
        self.assertIn("parou no passo 1", r.stderr)
        self.assertEqual(self.marcas(), ["ao-lado"], self.chamadas())
        self.assertIn(f"forge-check usado: {self.fab.resolve() / 'forge-check'}\n", log)

    def test_forge_check_da_variavel_sem_modo_de_teste_e_ignorado(self):
        self.ao_lado()
        r, log = self.rodar(FORGE_CHECK=str(self.tmp / "check"))
        self.assertIn("parou no passo 1", r.stderr)
        self.assertEqual(self.marcas(), ["ao-lado"], self.chamadas())
        self.assertIn(f"forge-check usado: {self.fab.resolve() / 'forge-check'}\n", log)

    def test_s1_ao_lado_alterado_sem_commit_e_recusado_antes_do_passo_1(self):
        """Sonda S1 (revisao-seguranca 601c64e): ao lado publicado na develop e depois trocado sem commit por script que anota "ao-lado-adulterado"."""
        self.ao_lado()
        self.falso(self.fab / "forge-check", "ao-lado-adulterado")
        r, log = self.rodar()
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("difere do bin/forge-check da origin/develop", log)
        self.assertNotIn("parou no passo 1", r.stderr)
        self.assertEqual(self.marcas(), [], self.chamadas())

    def test_develop_sem_forge_check_recusa_o_ao_lado(self):
        self.falso(self.fab / "forge-check", "ao-lado")
        r, log = self.rodar()
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("a origin/develop não tem bin/forge-check", log)
        self.assertEqual(self.marcas(), [], self.chamadas())

    def test_s2_chamado_por_link_usa_o_forge_check_da_arvore_do_script(self):
        """Sonda S2 (revisao-seguranca 601c64e): outra/forge-fechar link absoluto para fab/bin/forge-fechar, outra/forge-check executável."""
        self.ao_lado()
        outra = self.tmp / "outra"
        outra.mkdir()
        (outra / "forge-fechar").symlink_to(self.fab / "forge-fechar")
        self.falso(outra / "forge-check", "da-pasta-do-link")
        r, log = self.rodar(script=outra / "forge-fechar")
        self.assertIn("parou no passo 1", r.stderr)
        self.assertEqual(self.marcas(), ["ao-lado"], self.chamadas())
        self.assertIn(f"forge-check usado: {self.fab.resolve() / 'forge-check'}\n", log)

    def test_s2_link_relativo_tambem_chega_a_arvore_do_script(self):
        self.ao_lado()
        outra = self.tmp / "outra" / "funda"  # dois níveis: o relativo lido do cwd (proj, um nível) não chegaria à fab
        outra.mkdir(parents=True)
        (outra / "forge-fechar").symlink_to(os.path.relpath(self.fab / "forge-fechar", outra))
        self.falso(outra / "forge-check", "da-pasta-do-link")
        r, _ = self.rodar(script=outra / "forge-fechar")
        self.assertEqual(self.marcas(), ["ao-lado"], self.chamadas())

    def test_s3_ao_lado_que_e_link_para_fora_e_recusado_com_o_alvo_no_log(self):
        """Sonda S3 (revisao-seguranca 601c64e): fab/bin/forge-check link para fora/forge-check, com o mesmo conteúdo publicado."""
        fora = self.tmp / "fora"
        fora.mkdir()
        self.falso(fora / "forge-check", "link-de-fora")
        (self.fab / "forge-check").symlink_to(fora / "forge-check")
        self.publicar("forge-check", fora / "forge-check")  # mesmo conteúdo: só o link decide a recusa
        r, log = self.rodar()
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn(f"é link para {fora / 'forge-check'}", log)
        self.assertEqual(self.marcas(), [], self.chamadas())

    def test_ao_lado_link_quebrado_usa_o_do_path(self):
        (self.fab / "forge-check").symlink_to(self.tmp / "nao-existe")
        r, log = self.rodar()
        self.assertIn("parou no passo 1", r.stderr)
        self.assertEqual(self.marcas(), ["do-path"], self.chamadas())

    def test_ao_lado_sem_permissao_de_execucao_usa_o_do_path(self):
        self.falso(self.fab / "forge-check", "ao-lado", executavel=False)
        r, log = self.rodar()
        self.assertIn("parou no passo 1", r.stderr)
        self.assertEqual(self.marcas(), ["do-path"], self.chamadas())
        self.assertIn(f"forge-check usado: {self.caminho / 'forge-check'}\n", log)

    def test_ao_lado_que_e_pasta_usa_o_do_path(self):
        (self.fab / "forge-check").mkdir()
        r, log = self.rodar()
        self.assertIn("parou no passo 1", r.stderr)
        self.assertEqual(self.marcas(), ["do-path"], self.chamadas())
        self.assertIn(f"forge-check usado: {self.caminho / 'forge-check'}\n", log)

    def test_sem_o_forge_check_ao_lado_usa_o_do_path(self):
        r, log = self.rodar()
        self.assertIn("parou no passo 1", r.stderr)
        self.assertEqual(self.marcas(), ["do-path"], self.chamadas())
        self.assertIn(f"forge-check usado: {self.caminho / 'forge-check'}\n", log)

    def test_sem_forge_check_no_path_o_log_diz_o_nome(self):
        vazio = self.tmp / "vazio"
        vazio.mkdir()
        (vazio / "gh").symlink_to(self.tmp / "gh")
        sem = ":".join(d for d in self.env["PATH"].split(":") if d and not (Path(d) / "forge-check").exists())
        _, log = self.rodar(caminho=vazio, PATH=f"{vazio}:{sem}")
        self.assertIn("forge-check usado: forge-check\n", log)

    def test_modo_de_teste_segue_o_forge_check_da_variavel(self):
        self.falso(self.fab / "forge-check", "ao-lado")
        _, log = self.rodar(teste=True)
        self.assertEqual(set(self.marcas()), {"forge-check"}, self.chamadas())  # o CHECK_FALSO do test_fechar anota `forge-check pr ...`
        self.assertIn(f"forge-check usado: {self.tmp / 'check'}\n", log)


class SorteioComToken(unittest.TestCase):
    def test_s2_com_ghu_na_primeira_pasta_sorteada_continua_verde(self):
        """Prova da instabilidade: a 1.ª pasta sorteada traz ghu_; sem o novo sorteio, o log mascarado não tem o caminho."""
        real, sorteadas = tempfile.mkdtemp, []

        def forcado(**kw):
            pasta = real(**dict(kw, prefix=kw.get("prefix", "") + ("" if sorteadas else "ghu_")))
            sorteadas.append(pasta)
            return pasta

        caso, resultado = CheckDaArvore("test_s2_chamado_por_link_usa_o_forge_check_da_arvore_do_script"), unittest.TestResult()
        with mock.patch.object(tempfile, "mkdtemp", forcado):
            caso.run(resultado)
        self.assertIn("ghu_", sorteadas[0])
        self.assertFalse(os.path.exists(sorteadas[0]), sorteadas)
        self.assertTrue(resultado.wasSuccessful(), resultado.failures + resultado.errors)


if __name__ == "__main__":
    unittest.main()
