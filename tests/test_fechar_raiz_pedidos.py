"""FECHAR-RAIZ-PEDIDOS (v049 E1.2265, defeito I-273): o `bin/forge-fechar --raiz-pedidos DIR`.

O fechar repassa a pasta dos pedidos ao `forge-check pr` do passo 1 (e a mostra no do --dry-run), para fechar item cujo pedido mora
fora do clone. Os 6 ataques do rascunho: DIR com hífen, DIR com espaço, aspas e `$()` como 1 argumento, DIR que o forge-check recusa,
opção sem valor, opção com --lote (e os outros modos que não repassam), e --limpar e --sem-limpar sem mudança. Sem a opção, nada muda.
Reaproveita o ambiente de `test_fechar.Fechar` (repositório temporário, `gh` e `forge-check` falsos) sem herdar os testes dele.
"""
import shlex
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)

# forge-check falso que, além da linha do registro, grava os argumentos do `pr` separados por NUL (a fronteira de cada um fica visível)
CHECK_ARGS = ('#!/usr/bin/env bash\necho "forge-check $*" >> "$REGISTRO"\n'
              '[ "$1" != pr ] || printf \'%s\\0\' "$@" > "$ESTADO/args_pr"\nexit "${CHECK_RC:-0}"\n')
SEM_OPCAO = ["pr", "p1", "--ref", "refs/heads/melhoria/x", "--base", "origin/develop"]


class RaizPedidos(unittest.TestCase):
    tearDown = base.Fechar.tearDown
    git = base.Fechar.git
    fechar = base.Fechar.fechar
    chamadas = base.Fechar.chamadas

    def setUp(self):
        base.Fechar.setUp(self)
        (self.tmp / "check").write_text(CHECK_ARGS, encoding="utf-8")

    def args_pr(self):
        arq = self.estado / "args_pr"
        return arq.read_bytes().decode().split("\0")[:-1] if arq.exists() else None

    def test_sem_a_opcao_o_passo_1_sai_igual(self):
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.args_pr(), SEM_OPCAO)
        self.assertNotIn("raiz-pedidos", r.stdout + r.stderr)

    def test_dir_com_espaco_aspas_e_subshell_chega_como_um_argumento(self):
        estranho = self.tmp / "ped a'b\"c $(touch INJETADO); d"
        estranho.mkdir()
        r = self.fechar("p1", "--ref", "melhoria/x", "--raiz-pedidos", str(estranho))
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.args_pr(), SEM_OPCAO + ["--raiz-pedidos", str(estranho)])
        self.assertFalse((self.proj / "INJETADO").exists())
        self.assertFalse((self.tmp / "INJETADO").exists())
        linha = next(ln for ln in r.stdout.splitlines() if "[1]" in ln)  # a linha do passo traz o valor citado, colável no shell
        self.assertEqual(shlex.split(linha.split("--raiz-pedidos ", 1)[1])[0], str(estranho))

    def test_dry_run_mostra_a_opcao_no_passo_1_sem_chamar_o_check(self):
        r = self.fechar("p1", "--ref", "melhoria/x", "--raiz-pedidos", "/pasta com espaco", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        linha = next(ln for ln in r.stdout.splitlines() if "[1]" in ln)
        self.assertIn("--base origin/develop --raiz-pedidos /pasta\\ com\\ espaco", linha)
        self.assertIsNone(self.args_pr())

    def test_dry_run_sem_a_opcao_nao_mostra_a_opcao(self):
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertNotIn("raiz-pedidos", r.stdout)

    def test_dir_com_hifen_e_recusado_antes_de_tudo(self):
        for valor in ("-x", "--dry-run", "--help"):
            with self.subTest(valor=valor):
                r = self.fechar("p1", "--ref", "melhoria/x", "--raiz-pedidos", valor)
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertIn("valor vazio ou que começa com - é recusado", r.stderr)
                self.assertEqual(self.chamadas(), [])

    def test_sem_valor_ou_valor_vazio_e_recusado(self):
        for args in (["--raiz-pedidos"], ["--raiz-pedidos", ""]):
            with self.subTest(args=args):
                r = self.fechar("p1", "--ref", "melhoria/x", *args)
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertIn("--raiz-pedidos pede a pasta", r.stderr)
                self.assertEqual(self.chamadas(), [])

    def test_dir_que_o_check_recusa_para_no_passo_1_sem_pr_nem_merge(self):
        sumida = str(self.tmp / "nao-existe")
        r = self.fechar("p1", "--ref", "melhoria/x", "--raiz-pedidos", sumida, CHECK_RC="1")
        self.assertEqual(r.returncode, 1)
        self.assertIn("parou no passo 1", r.stderr)
        self.assertEqual(self.args_pr(), SEM_OPCAO + ["--raiz-pedidos", sumida])
        self.assertEqual(self.chamadas(), [f"forge-check pr p1 --ref refs/heads/melhoria/x --base origin/develop --raiz-pedidos {sumida}"])

    def test_modos_que_nao_repassam_recusam_a_opcao(self):
        casos = {
            "--lote recebe só": ["--lote", "p1:melhoria/x", "p2:melhoria/y"],
            "--laco recebe só": ["--laco"],
            "--corte recebe só": ["--corte"],
            "--promover recebe só": ["release-1", "--promover", "a" * 40],
        }
        for mensagem, args in casos.items():
            with self.subTest(modo=args[0]):
                r = self.fechar(*args, "--raiz-pedidos", str(self.tmp))
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertIn(mensagem, r.stderr)
                self.assertEqual(self.chamadas(), [])

    def test_sem_limpar_repassa_e_limpar_nao_chama_o_check(self):
        r = self.fechar("p1", "--ref", "melhoria/x", "--sem-limpar", "--raiz-pedidos", str(self.tmp))
        self.assertEqual(self.args_pr(), SEM_OPCAO + ["--raiz-pedidos", str(self.tmp)], r.stderr + r.stdout)
        r2 = self.fechar("p1", "--ref", "melhoria/x", "--limpar", "--raiz-pedidos", str(self.tmp))
        self.assertEqual(self.args_pr(), SEM_OPCAO + ["--raiz-pedidos", str(self.tmp)])  # o --limpar não chamou o pr de novo
        self.assertFalse(any(c.startswith("forge-check pr") for c in self.chamadas()[1:]), r2.stderr)


if __name__ == "__main__":
    unittest.main()
