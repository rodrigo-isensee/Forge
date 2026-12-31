"""MESCLA-AUTOMATICA-DEVELOP (v052 E900.1411): o `forge-fechar --disparo` para antes de mudar algo quando não pode juntar.

Três ataques: botão desligado sem PR aberto, registro das junções que não se grava e a opção interna `--repetida` dada à mão com a trava
global de outra rodada. `gh` e `forge-check` falsos (os de `test_fechar`): nenhuma junção de verdade e sem rede (R-CUSTO).
"""
import fcntl
import os
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar_automatico as auto  # noqa: E402  (o módulo, não a classe: ela seria coletada de novo aqui)

# na 1ª chamada que traz a marca, outra coisa acontece (o botão some, o registro vira pasta); o 1º `pr merge` pode sair com a base que andou
GH = r'''#!/usr/bin/env bash
if [ -f "$ESTADO/marca" ] && [[ "$*" == *"$(cat "$ESTADO/marca")"* ]]; then rm "$ESTADO/marca"; sh "$ESTADO/acao"; fi
if [ "$1 $2" = "pr merge" ] && [ -f "$ESTADO/base_andou" ]; then
  rm "$ESTADO/base_andou"; echo "gh $*" >> "$REGISTRO"
  echo "GraphQL: Base branch was modified. Review and try the merge again. (mergePullRequest)" >&2; exit 1
fi
exec "$(dirname "$0")/gh-base" "$@"
'''


class AntesDeLigar(unittest.TestCase):
    tearDown, git, fechar = auto.Automatico.tearDown, auto.Automatico.git, auto.Automatico.fechar
    chamadas, merges = auto.Automatico.chamadas, auto.Automatico.merges
    pareceres, rodar = auto.Automatico.pareceres, auto.Automatico.rodar

    def setUp(self):
        auto.Automatico.setUp(self)
        (self.tmp / "gh").rename(self.tmp / "gh-base")
        (self.tmp / "gh").write_text(GH, encoding="utf-8")
        (self.tmp / "gh").chmod(0o755)
        self.juncoes = Path(str(self.botao) + ".log")

    def no_meio(self, marca, acao):
        (self.estado / "marca").write_text(marca, encoding="utf-8")
        (self.estado / "acao").write_text(acao + "\n", encoding="utf-8")

    def nada_mudou(self, r, frase):
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn(frase, r.stderr)
        self.assertEqual([c for c in self.chamadas() if c.startswith(("gh pr create", "gh pr ready", "gh pr merge"))], [])

    def test_botao_desligado_para_antes_de_abrir_o_pr(self):
        self.botao.unlink()
        self.nada_mudou(self.rodar(), "passo 0 (início): a mescla automática está DESLIGADA")

    def test_desligada_o_ensaio_segue(self):
        self.botao.unlink()
        r = self.rodar("--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)

    def test_botao_desligado_depois_do_inicio_para_na_elegibilidade(self):
        self.no_meio("pr list", f"rm '{self.botao}'")
        r = self.rodar()
        self.assertIn("passo 3c: a mescla automática está DESLIGADA", r.stderr)
        self.assertEqual(self.merges(), [])

    def test_registro_que_e_pasta_ou_link_para_antes_de_mudar(self):
        self.juncoes.mkdir()
        self.nada_mudou(self.rodar(), "passo 0 (início): não gravo o registro")
        self.juncoes.rmdir()
        self.juncoes.symlink_to(self.tmp / "alvo")
        self.nada_mudou(self.rodar(), "passo 0 (início): não gravo o registro")
        self.assertFalse((self.tmp / "alvo").exists())

    def test_registro_em_pasta_sem_escrita_para_antes_de_mudar(self):
        # root grava apesar do modo 555: tira dele só as capacidades que ignoram a permissão, para o ataque valer em qualquer usuário
        sem = ["setpriv", "--bounding-set=-dac_override,-dac_read_search", "--inh-caps=-all"] if os.geteuid() == 0 else []
        pasta = self.botao.parent
        antes = pasta.stat().st_mode & 0o7777
        pasta.chmod(0o555)
        try:  # a permissão volta antes do tearDown, que apaga a pasta
            r = subprocess.run([*sem, "bash", str(auto.base.SCRIPT), "p1", "--ref", "melhoria/x", "--disparo"], cwd=self.proj,
                               env=self.env, capture_output=True, text=True, timeout=60)
            self.nada_mudou(r, "passo 0 (início): não gravo o registro")
        finally:
            pasta.chmod(antes)

    def test_registro_que_deixa_de_gravar_durante_a_espera_para_o_merge(self):
        self.no_meio("pr checks", f"rm -f '{self.juncoes}' && mkdir '{self.juncoes}'")
        r = self.rodar()
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("passo 6: não gravo o registro", r.stderr)
        self.assertEqual(self.merges(), [])

    def test_a_opcao_de_repeticao_a_mao_nao_pula_a_trava_global(self):
        (self.estado / "aberto").write_text("7 develop\n")
        with open(str(self.botao) + ".trava", "a", encoding="utf-8") as trava:
            fcntl.flock(trava, fcntl.LOCK_EX)
            r = self.rodar("--repetida", "7")
            self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
            self.assertIn("outra junção automática em curso", r.stderr)
            self.assertEqual(self.merges(), [])

    def test_o_recomeco_do_pai_que_tem_a_trava_segue_ate_juntar(self):
        (self.estado / "aberto").write_text("7 develop\n")
        (self.estado / "base_andou").write_text("1\n")
        r = self.rodar()
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertIn("repetição 1 de 1", r.stdout)
        self.assertEqual(len(self.merges()), 2)  # o 1º recusado pela base, o 2º feito pelo recomeço, sob a trava herdada
        self.assertEqual(len(self.juncoes.read_text(encoding="utf-8").splitlines()), 1)


if __name__ == "__main__":
    unittest.main()
