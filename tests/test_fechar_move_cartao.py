"""FECHAR-MOVE-CARTAO: com o merge provado, o `forge-fechar --cartao ID` move o cartão para Pronto pelo `forge-check movimento`.

Reaproveita o ambiente de `test_fechar.Fechar` (repositório temporário, `gh` falso) sem herdar os testes dele. O `forge-check` falso
anota cada chamada; com $ESTADO/mov_falha, o `movimento` falha. O `movimento` do `forge-check` real fica em `test_fechar_forge_check_real`
(o módulo que o MAPA FORGE_CHECK do `forge-testes` lista).
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)

CHECK = '''#!/usr/bin/env bash
echo "forge-check $*" >> "$REGISTRO"
if [ "$1" = movimento ] && [ -f "$ESTADO/mov_falha" ]; then echo "movimento: coluna fora do KANBAN.md; nada gravado"; exit 1; fi
exit 0
'''
KANBAN = ("# Quadro\n\n## Em andamento (WIP 1 por agente)\n| ID | Cartão | Pedido | Responsável | Entrou | Na coluna desde | Obs. |\n"
          "|---|---|---|---|---|---|---|\n| K-1 | um cartão | p1 | forge:tech-lead | 2026-11-01 | 2026-11-01 | — |\n\n"
          "## Code review (WIP 2)\n| ID | Cartão | Pedido | Responsável | Entrou | Na coluna desde | Obs. |\n|---|---|---|---|---|---|---|\n\n"
          "## Pronto\n| ID | Cartão | Pedido | Responsável | Entrou | Na coluna desde | Obs. |\n|---|---|---|---|---|---|---|\n")
CABECALHO = "| Data/hora | Cartão | De | Para | Motivo |\n|---|---|---|---|---|\n"


class Teste(unittest.TestCase):
    git, fechar, chamadas, tearDown = base.Fechar.git, base.Fechar.fechar, base.Fechar.chamadas, base.Fechar.tearDown

    def setUp(self):
        base.Fechar.setUp(self)
        (self.tmp / "check").write_text(CHECK, encoding="utf-8")
        self.quadro = self.tmp / ".forge-contrib"  # HOME é o tmp: o quadro padrão é o do Forge, ~/.forge-contrib
        (self.quadro / "docs" / "kanban").mkdir(parents=True)
        (self.quadro / "KANBAN.md").write_text(KANBAN, encoding="utf-8")
        self.historico = self.quadro / "docs" / "kanban" / "historico.md"

    def com_historico(self, *linhas):
        self.historico.write_text(CABECALHO + "".join(f"| {l} |\n" for l in linhas), encoding="utf-8")

    def movimentos(self):
        return [c for c in self.chamadas() if c.startswith("forge-check movimento")]

    def test_merge_move_o_cartao_da_coluna_do_historico_para_pronto_depois_do_merge(self):
        self.com_historico("2026-11-01T10:00:00-03:00 | K-1 | Em andamento | Code review | —",
                           "2026-11-01T11:00:00-03:00 | K-2 | Em andamento | Pronto | —",
                           "lixo | K-1 | Code review | Pronto | —")  # linha sem hora ISO não é movimento (como no montar_quadro)
        r = self.fechar("p1", "--ref", "melhoria/x", "--cartao", "K-1")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        esperado = f"forge-check movimento K-1 --de Code review --para Pronto --motivo mesclado em develop: PR #7, merge 0123456 --raiz {self.quadro}"
        self.assertEqual(self.movimentos(), [esperado])
        chamadas = self.chamadas()
        self.assertLess(chamadas.index(next(c for c in chamadas if c.startswith("gh pr merge"))), chamadas.index(esperado))
        self.assertIn("cartão K-1: Code review -> Pronto (mesclado em develop: PR #7, merge 0123456)", r.stdout)
        self.assertIn("Entrega p1 fechada em develop.", r.stdout)

    def test_sem_linha_no_historico_a_coluna_vem_da_secao_do_quadro(self):
        r = self.fechar("p1", "--ref", "melhoria/x", "--cartao", "K-1")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(len(self.movimentos()), 1)
        self.assertIn(" movimento K-1 --de Em andamento --para Pronto ", self.movimentos()[0])

    def test_cartao_que_nao_esta_no_quadro_nem_no_historico_sai_de_travessao(self):
        r = self.fechar("p1", "--ref", "melhoria/x", "--cartao", "K-9")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn(" movimento K-9 --de — --para Pronto ", self.movimentos()[0])

    def test_cartao_ja_em_pronto_nao_grava_de_novo(self):
        self.com_historico("2026-11-01T10:00:00-03:00 | K-1 | Code review | Pronto | —")
        r = self.fechar("p1", "--ref", "melhoria/x", "--cartao", "K-1")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.movimentos(), [])
        self.assertIn("cartão K-1: já em Pronto; nada gravado", r.stdout)

    def test_movimento_que_falha_fica_pendente_com_o_comando_e_sai_com_3(self):
        (self.estado / "mov_falha").write_text("1")
        r = self.fechar("p1", "--ref", "melhoria/x", "--cartao", "K-1")
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertIn("aviso: não movi o cartão K-1 para Pronto; rode: forge-check movimento K-1 --de Em\\ andamento --para Pronto", r.stderr)
        self.assertIn("limpeza: remota=ok worktree=ok branch=ok", r.stdout)  # a limpeza segue: o cartão não a prende
        self.assertIn("Entrega p1 fechada em develop; com pendência (código 3)", r.stdout)

    def test_sem_cartao_nao_move_nada_nem_pede_quadro(self):
        (self.quadro / "KANBAN.md").unlink()
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.movimentos(), [])

    def test_cartao_fora_da_forma_ou_quadro_sem_kanban_param_antes_do_passo_1(self):
        for args, texto in ((["--cartao", "K-1;rm"], "--cartao fora da forma"), (["--cartao", "-x"], "--cartao fora da forma"),
                            (["--cartao", "K-1", "--quadro", str(self.tmp / "nada")], "não há KANBAN.md")):
            with self.subTest(args=args):
                self.registro.write_text("")
                r = self.fechar("p1", "--ref", "melhoria/x", *args)
                self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
                self.assertIn(texto, r.stderr)
                self.assertEqual(self.chamadas(), [])

    def test_limpar_move_o_cartao_com_a_prova_do_merge(self):
        sha = self.git("rev-parse", "melhoria/x")
        (self.estado / "lista_extra").write_text(f"7 MERGED develop {sha}\n")
        r = self.fechar("p1", "--ref", "melhoria/x", "--limpar", "--cartao", "K-1")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(len(self.movimentos()), 1)
        self.assertIn("--motivo mesclado em develop (forge-fechar --limpar)", self.movimentos()[0])

    def test_limpar_com_movimento_que_falha_sai_com_3(self):
        sha = self.git("rev-parse", "melhoria/x")
        (self.estado / "lista_extra").write_text(f"7 MERGED develop {sha}\n")
        (self.estado / "mov_falha").write_text("1")
        r = self.fechar("p1", "--ref", "melhoria/x", "--limpar", "--cartao", "K-1")
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertIn("aviso: não movi o cartão K-1 para Pronto", r.stderr)
        self.assertNotIn("Limpeza de melhoria/x concluída.", r.stdout)

    def test_limpar_sem_prova_de_merge_nao_move_o_cartao(self):
        r = self.fechar("p1", "--ref", "melhoria/x", "--limpar", "--cartao", "K-1")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertEqual(self.movimentos(), [])

    def test_dry_run_descreve_o_movimento_sem_gravar(self):
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run", "--cartao", "K-1")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn(f"cartão K-1: depois do merge, forge-check movimento K-1 --de Em andamento --para Pronto --raiz {self.quadro}", r.stdout)
        self.assertEqual(self.movimentos(), [])

    AGUARDANDO = "Aguardando sua validação"  # QUADRO-ATUALIZADO-PELO-MERGE: o outro destino do cartão juntado

    def test_cartao_para_aguardando_move_o_cartao_para_la_depois_do_merge(self):
        self.com_historico("2026-11-01T10:00:00-03:00 | K-1 | Em andamento | Code review | —")
        r = self.fechar("p1", "--ref", "melhoria/x", "--cartao", "K-1", "--cartao-para", self.AGUARDANDO)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        esperado = (f"forge-check movimento K-1 --de Code review --para {self.AGUARDANDO} --motivo mesclado em develop: PR #7, merge 0123456"
                    f" --raiz {self.quadro}")
        self.assertEqual(self.movimentos(), [esperado])
        chamadas = self.chamadas()
        self.assertLess(chamadas.index(next(c for c in chamadas if c.startswith("gh pr merge"))), chamadas.index(esperado))
        self.assertIn(f"cartão K-1: Code review -> {self.AGUARDANDO} (mesclado em develop", r.stdout)

    def test_cartao_do_corpo_segue_o_destino_dado(self):
        self.com_corpo("Cartão: K-1")
        r = self.fechar("p1", "--ref", "melhoria/x", "--cartao-para", self.AGUARDANDO)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(len(self.movimentos()), 1)
        self.assertIn(f" movimento K-1 --de Em andamento --para {self.AGUARDANDO} --motivo ", self.movimentos()[0])

    def ja_em(self, coluna):  # um fechamento por teste: o primeiro apaga a branch
        self.com_historico(f"2026-11-01T10:00:00-03:00 | K-1 | Code review | {coluna} | —")
        r = self.fechar("p1", "--ref", "melhoria/x", "--cartao", "K-1", "--cartao-para", self.AGUARDANDO)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.movimentos(), [])
        self.assertIn(f"cartão K-1: já em {coluna}; nada gravado", r.stdout)

    def test_cartao_ja_no_destino_nao_grava(self):
        self.ja_em(self.AGUARDANDO)

    def test_cartao_ja_em_pronto_nao_volta_para_aguardando(self):
        self.ja_em("Pronto")

    def test_movimento_para_aguardando_que_falha_imprime_o_destino(self):
        (self.estado / "mov_falha").write_text("1")
        r = self.fechar("p1", "--ref", "melhoria/x", "--cartao", "K-1", "--cartao-para", self.AGUARDANDO)
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertIn(f"aviso: não movi o cartão K-1 para {self.AGUARDANDO}; rode: forge-check movimento K-1 --de Em\\ andamento"
                      " --para Aguardando\\ sua\\ validação --motivo", r.stderr)

    def test_cartao_para_fora_da_lista_para_antes_do_passo_1(self):
        for destino in ("Em andamento", "", "pronto"):
            with self.subTest(destino=destino):
                self.registro.write_text("")
                r = self.fechar("p1", "--ref", "melhoria/x", "--cartao", "K-1", "--cartao-para", destino)
                self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
                self.assertIn("--cartao-para aceita Pronto ou Aguardando sua validação", r.stderr)
                self.assertEqual(self.chamadas(), [])

    def test_cartao_para_sem_valor_para_antes_do_passo_1(self):
        r = self.fechar("p1", "--ref", "melhoria/x", "--cartao-para")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("--cartao-para pede a coluna de destino do cartão", r.stderr)
        self.assertEqual(self.chamadas(), [])

    def test_dry_run_descreve_o_destino_dado(self):
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run", "--cartao", "K-1", "--cartao-para", self.AGUARDANDO)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("forge-check movimento K-1 --de Em andamento --para Aguardando\\ sua\\ validação --raiz", r.stdout)
        self.assertEqual(self.movimentos(), [])

    def com_corpo(self, *linhas):  # o `gh pr view --json title,body` falso devolve o título e o corpo (AE2)
        (self.estado / "texto").write_text("feat: x\n" + "".join(f"{l}\n" for l in linhas))

    def test_corpo_com_cartao_move_para_pronto_com_a_prova_do_merge(self):  # AE2 (v0481 E10.1)
        self.com_historico("2026-11-01T10:00:00-03:00 | K-2 | Em andamento | Code review | —")
        self.com_corpo("## Objetivo", "Cartão: K-1", "  Cartão:K-2  ")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual([m.split(" --de ")[0] for m in self.movimentos()], ["forge-check movimento K-1", "forge-check movimento K-2"])
        self.assertIn("--para Pronto --motivo mesclado em develop: PR #7, merge 0123456 --raiz", self.movimentos()[0])
        chamadas = self.chamadas()
        self.assertLess(chamadas.index(next(c for c in chamadas if c.startswith("gh pr merge"))), chamadas.index(self.movimentos()[0]))

    def test_cartao_do_corpo_e_do_argumento_move_uma_vez(self):
        self.com_corpo("Cartão: K-1")
        r = self.fechar("p1", "--ref", "melhoria/x", "--cartao", "K-1")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(len(self.movimentos()), 1)

    def test_titulo_e_texto_que_so_cita_cartao_nao_movem(self):
        # K-1 está no quadro e K-2 e K-3 no histórico: a guarda do cartão sem coluna não esconde a âncora da linha (A1 do QA, AE13)
        self.com_historico("2026-11-01T10:00:00-03:00 | K-2 | Em andamento | Code review | —",
                           "2026-11-01T10:00:00-03:00 | K-3 | Em andamento | Code review | —")
        (self.estado / "texto").write_text("Cartão: K-1\nVeja o Cartão: K-2 no quadro\nVeja o Cartão: K-2\n- Cartão: K-3\n")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.movimentos(), [])

    def test_cartao_do_corpo_fora_da_forma_avisa_e_fecha(self):
        self.com_corpo("Cartão: K-1;rm", "Cartão: K-1\x1b[31mx", "Cartão: K-1")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("aviso: Cartão do corpo fora da forma, ignorado: K-1;rm", r.stderr)
        self.assertIn("aviso: Cartão do corpo fora da forma, ignorado: K-1[31mx\n", r.stderr)  # o ESC do corpo não chega ao terminal (A3)
        self.assertNotIn("\x1b", r.stderr)
        self.assertEqual([m.split(" --de ")[0] for m in self.movimentos()], ["forge-check movimento K-1"])

    def test_cartao_do_corpo_sem_coluna_avisa_e_nao_nasce_em_pronto(self):  # A4 do review, A2 da segurança
        self.com_corpo("Cartão: K-9", "Cartão: K-1")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("aviso: o corpo cita o cartão K-9, que não está no quadro nem no histórico; não movo", r.stderr)
        self.assertEqual([m.split(" --de ")[0] for m in self.movimentos()], ["forge-check movimento K-1"])
        self.assertIn("Entrega p1 fechada em develop.", r.stdout)

    def test_cabecalho_e_linha_de_outra_largura_nao_dao_coluna_ao_cartao_do_corpo(self):  # A5 da segurança, A1 do review
        kanban = self.quadro / "KANBAN.md"
        kanban.write_text(kanban.read_text(encoding="utf-8").replace("## Pronto\n", "## Pronto\n| K-5 | seis | p | r | d | d |\n"),
                          encoding="utf-8")
        self.com_corpo("Cartão: ID", "Cartão: K-5", "Cartão: K-1")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        for id_ in ("ID", "K-5"):
            self.assertIn(f"aviso: o corpo cita o cartão {id_}, que não está no quadro nem no histórico; não movo", r.stderr)
        self.assertEqual([m.split(" --de ")[0] for m in self.movimentos()], ["forge-check movimento K-1"])

    def test_cartao_do_corpo_sem_quadro_avisa_e_fecha(self):
        (self.quadro / "KANBAN.md").unlink()
        self.com_corpo("Cartão: K-1")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn(f"aviso: o corpo cita o cartão K-1, mas não há KANBAN.md em {self.quadro}; não movo", r.stderr)
        self.assertEqual(self.movimentos(), [])
        self.assertIn("Entrega p1 fechada em develop.", r.stdout)

    def test_pr_ja_mesclado_nao_le_o_corpo(self):
        sha = self.git("rev-parse", "melhoria/x")
        (self.estado / "lista_extra").write_text(f"7 MERGED develop {sha} false\n")
        self.com_corpo("Cartão: K-1")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.movimentos(), [])

    def test_armar_recusa_e_nao_move_o_cartao(self):
        # FECHAR-SEM-AUTO-MERGE: o --armar recusa antes de tudo; sem merge, o cartão fica onde está
        r = self.fechar("p1", "--ref", "melhoria/x", "--armar", "--cartao", "K-1")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("--armar recusado", r.stderr)
        self.assertEqual(self.movimentos(), [])

    # v049 E1.3531: o cartão guarda-chuva tem itens abertos além do PR; o merge de um item não o leva a Pronto.
    FICA = "aviso: o cartão K-1 fica onde está: a coluna Cartão do KANBAN.md o marca como guarda-chuva; não movo para Pronto\n"

    def com_linhas(self, *linhas):  # cada linha: (ID, coluna Cartão, Obs.), no lugar da linha K-1 do quadro fictício
        antiga = "| K-1 | um cartão | p1 | forge:tech-lead | 2026-11-01 | 2026-11-01 | — |\n"
        self.assertIn(antiga, KANBAN)
        novas = "".join(f"| {i} | {t} | p1 | forge:tech-lead | 2026-11-01 | 2026-11-01 | {o} |\n" for i, t, o in linhas)
        (self.quadro / "KANBAN.md").write_text(KANBAN.replace(antiga, novas), encoding="utf-8")

    def fica(self, *args):
        r = self.fechar("p1", "--ref", "melhoria/x", *args)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)  # não é pendência: o código de saída não muda
        self.assertEqual(self.movimentos(), [])
        self.assertEqual(r.stderr.count(self.FICA), 1, r.stderr)
        return r

    def test_guarda_chuva_do_argumento_nao_vai_para_pronto_e_avisa(self):
        self.com_linhas(("K-1", "Guarda-chuva de simplificação", "—"))
        self.assertIn("Entrega p1 fechada em develop.", self.fica("--cartao", "K-1").stdout)

    def test_guarda_chuva_do_corpo_nao_vai_para_pronto_e_avisa(self):
        self.com_linhas(("K-1", "Guarda-chuva de simplificação", "—"))
        self.com_corpo("Cartão: K-1")
        self.fica()

    def test_guarda_chuva_no_limpar_nao_vai_para_pronto_e_avisa(self):
        self.com_linhas(("K-1", "Guarda-chuva de simplificação", "—"))
        (self.estado / "lista_extra").write_text(f"7 MERGED develop {self.git('rev-parse', 'melhoria/x')}\n")
        self.assertIn("Limpeza de melhoria/x concluída.", self.fica("--limpar", "--cartao", "K-1").stdout)

    def test_guarda_chuva_em_outra_caixa_e_com_espaco_antes_segura(self):
        self.com_linhas(("K-1", " \t  GUARDA-CHUVA dos hooks", "—"))
        self.fica("--cartao", "K-1")

    def test_guarda_chuva_com_coluna_no_historico_segura(self):  # a coluna vem do histórico; a marca, sempre do KANBAN.md
        self.com_linhas(("K-1", "Guarda-chuva de simplificação", "—"))
        self.com_historico("2026-11-01T10:00:00-03:00 | K-1 | Em andamento | Code review | —")
        self.fica("--cartao", "K-1")

    def test_guarda_chuva_nao_segura_o_cartao_seguinte(self):
        self.com_linhas(("K-1", "Guarda-chuva de simplificação", "—"), ("K-2", "um item", "—"))
        r = self.fechar("p1", "--ref", "melhoria/x", "--cartao", "K-1", "--cartao", "K-2")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn(self.FICA, r.stderr)
        self.assertEqual([m.split(" --de ")[0] for m in self.movimentos()], ["forge-check movimento K-2"])

    def anda(self, para, *args):
        r = self.fechar("p1", "--ref", "melhoria/x", "--cartao", "K-1", *args)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(len(self.movimentos()), 1)
        self.assertIn(f" movimento K-1 --de Em andamento --para {para} --motivo ", self.movimentos()[0])
        self.assertNotIn("guarda-chuva", r.stderr)

    def test_guarda_chuva_so_na_obs_nao_segura_o_cartao(self):
        self.com_linhas(("K-1", "um cartão", "item do Guarda-chuva K-9"))
        self.anda("Pronto")

    def test_guarda_chuva_no_meio_do_titulo_nao_segura_o_cartao(self):  # E1.3576: o cartão comum que só cita a palavra
        self.com_linhas(("K-1", "forge-fechar move cartão guarda-chuva para Pronto", "—"))
        self.anda("Pronto")

    def ensaio(self, *args):  # E1.3576: o --dry-run anuncia só o movimento que a execução faria
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run", *args)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.movimentos(), [])
        return r

    def ensaio_fica(self, *args):
        self.com_linhas(("K-1", "Guarda-chuva de simplificação", "—"), ("K-2", "um item", "—"))
        r = self.ensaio(*args, "--cartao", "K-1", "--cartao", "K-2")
        self.assertEqual(r.stderr.count(self.FICA), 1, r.stderr)
        self.assertNotIn("forge-check movimento K-1", r.stdout)
        self.assertIn("forge-check movimento K-2 --de Em andamento --para Pronto --raiz", r.stdout)  # o seguinte ainda é anunciado

    def test_dry_run_do_guarda_chuva_avisa_e_nao_anuncia_o_movimento(self):
        self.ensaio_fica()

    def test_dry_run_do_limpar_com_guarda_chuva_avisa_e_nao_anuncia_o_movimento(self):
        self.ensaio_fica("--limpar")

    def test_dry_run_do_guarda_chuva_para_aguardando_anuncia_o_movimento(self):
        self.com_linhas(("K-1", "Guarda-chuva de simplificação", "—"))
        r = self.ensaio("--cartao", "K-1", "--cartao-para", self.AGUARDANDO)
        self.assertIn("forge-check movimento K-1 --de Em andamento --para Aguardando\\ sua\\ validação --raiz", r.stdout)
        self.assertNotIn("guarda-chuva", r.stderr)

    def test_dry_run_do_cartao_ja_em_pronto_nao_anuncia_o_movimento(self):
        self.com_historico("2026-11-01T10:00:00-03:00 | K-1 | Code review | Pronto | —")
        r = self.ensaio("--cartao", "K-1")
        self.assertIn("cartão K-1: já em Pronto; nada gravado", r.stdout)
        self.assertNotIn("forge-check movimento K-1", r.stdout)

    def test_id_que_e_prefixo_de_outro_nao_herda_a_marca(self):
        self.com_linhas(("K-10", "Guarda-chuva de simplificação", "—"), ("K-1", "um cartão", "—"), ("K-1-B", "Guarda-chuva", "—"))
        self.anda("Pronto")

    def test_guarda_chuva_segue_indo_para_aguardando(self):
        self.com_linhas(("K-1", "Guarda-chuva de simplificação", "—"))
        self.anda(self.AGUARDANDO, "--cartao-para", self.AGUARDANDO)

    def test_controle_na_linha_do_guarda_chuva_nao_sai_no_aviso(self):  # ESC, BEL e o CSI de 8 bits (U+009B)
        self.com_linhas(("K-1", "Guarda-chuva \x1b[31m\x07\x9b2J vermelho", "\x1b]0;x\x07"))
        r = self.fica("--cartao", "K-1")
        for c in "\x1b\x07\x9b":
            self.assertNotIn(c, r.stderr + r.stdout)


if __name__ == "__main__":
    unittest.main()
