"""FECHAR-DEFEITOS-TRIADOS, F2 (v052 E900.1553): o ensaio (`--dry-run`) do `bin/forge-fechar` mostra o que a rodada real faria: os cartões
citados só no corpo do PR e, no `--limpar --dry-run`, as cópias que sairiam e as que ficam, com o motivo e o alcance da faxina geral.

Só cópias fictícias no HOME temporário de `test_fechar`; cada ensaio compara a árvore antes e depois e, em seguida, a rodada real do mesmo
cenário apaga exatamente o que ele listou.
"""
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar_move_cartao as cartao  # noqa: E402  (os módulos, não as classes: a classe seria coletada de novo aqui)
import test_forge_fechar as ff  # noqa: E402

COBRE = ("bin/forge-fechar", "bin/forge-copia")
ALVO = ("p1", "--ref", "melhoria/x")


def foto(raiz, fora=()):
    """Cada entrada de `raiz` com tipo, tamanho, inode e hora da mudança (e o alvo do link); `fora`: pastas que não contam."""
    vista = {}
    for pasta, pastas, arquivos in os.walk(raiz):
        pastas[:] = [p for p in pastas if Path(pasta, p) not in fora]
        for nome in pastas + arquivos:
            p = Path(pasta, nome)
            s = p.lstat()
            vista[str(p)] = (s.st_mode, s.st_ino, s.st_mtime_ns, s.st_size, os.readlink(p) if p.is_symlink() else "")
    return vista


class CartaoDoCorpo(unittest.TestCase):
    T = cartao.Teste
    setUp, tearDown, git, fechar = T.setUp, T.tearDown, T.git, T.fechar
    chamadas, movimentos, com_historico = T.chamadas, T.movimentos, T.com_historico

    def corpo(self, *linhas, base="develop"):
        (self.estado / "aberto").write_text(f"7 {base}\n")
        (self.estado / "texto").write_text("\n".join(("feat: título", *linhas)) + "\n", encoding="utf-8")

    def ensaio(self, *args):
        antes = foto(self.quadro)
        r = self.fechar(*ALVO, "--dry-run", *args)
        self.assertEqual((self.movimentos(), foto(self.quadro)), ([], antes))
        self.assertFalse([c for c in self.chamadas() if c.startswith("gh ") and not c.startswith(("gh pr list ", "gh pr view "))])
        return r

    def anunciados(self, r):
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        return [linha.split("forge-check ")[1] for linha in r.stdout.splitlines() if linha.startswith("cartão ") and "forge-check movimento" in linha]

    def test_o_ensaio_anuncia_os_cartoes_do_corpo_que_a_rodada_real_move(self):
        self.com_historico("2026-11-01T10:00:00-03:00 | K-2 | Em andamento | Code review | —",
                           "2026-11-01T10:00:00-03:00 | K-3 | Code review | Pronto | —")
        self.corpo("Cartão: K-1", "Cartão: K-2", "Cartão: K-3", "Cartão: K-9", "Cartão: K-1")
        r = self.ensaio("--cartao", "K-1")
        ditos = self.anunciados(r)
        self.assertEqual([d.split()[1] for d in ditos], ["K-1", "K-2"], r.stdout)
        self.assertIn("cartão K-3: já em Pronto", r.stdout)
        self.assertIn("aviso: o corpo cita o cartão K-9, que não está no quadro", r.stderr)
        self.assertIn("a faxina geral de ~/.forge-contrib/wt, que apaga também cópias de outras branches", r.stdout)
        real = self.fechar(*ALVO, "--cartao", "K-1")
        self.assertEqual(real.returncode, 0, real.stderr + real.stdout)
        feitos = [m.split(" --motivo ")[0].removeprefix("forge-check ") for m in self.movimentos()]
        self.assertEqual([d.split(" --raiz ")[0] for d in ditos], feitos)

    def test_sem_pr_aberto_para_a_develop_o_ensaio_diz(self):
        self.corpo("Cartão: K-1", base="homolog")
        (self.estado / "lista_extra").write_text(f"5 CLOSED develop {self.git('rev-parse', 'melhoria/x')} false\n")
        r = self.ensaio()
        self.assertEqual(self.anunciados(r), [])
        self.assertIn("cartões do corpo do PR: melhoria/x não tem PR aberto para develop", r.stdout)

    def test_pr_de_fork_nao_conta(self):
        self.corpo("Cartão: K-1")
        (self.estado / "aberto_fork").write_text("")
        self.assertEqual(self.anunciados(self.ensaio()), [])

    def test_sem_quadro_o_corpo_nao_e_lido_e_o_ensaio_diz(self):
        self.corpo("Cartão: K-1")
        (self.quadro / "KANBAN.md").unlink()
        r = self.ensaio()
        self.assertEqual(self.anunciados(r), [])
        self.assertIn("cartões do corpo do PR: não há KANBAN.md", r.stdout)
        self.assertFalse([c for c in self.chamadas() if c.startswith("gh ")])

    def test_leitura_que_falha_para_o_ensaio(self):
        self.corpo("Cartão: K-1")
        for arquivo, texto, frase in (("falha_corpo", "", "não consegui ler o título e o corpo do PR #7"), ("falha_lista", "9", "não consegui ler os PRs")):
            with self.subTest(arquivo=arquivo):
                (self.estado / arquivo).write_text(texto)
                r = self.ensaio()
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertIn(frase, r.stderr)
                (self.estado / arquivo).unlink()


class LimparMostra(unittest.TestCase):
    A = ff.LimparAntigos
    setUp, tearDown, git, fechar, clone = A.setUp, A.tearDown, A.git, A.fechar, A.clone
    mesclado, limpar, wt, velho = A.mesclado, A.limpar, A.wt, A.velho

    def tudo(self):
        """O que o ensaio não pode mudar: as cópias, o repositório que roda (fora os objetos, que a busca só acrescenta) e o servidor."""
        git = self.proj / ".git"
        return (foto(self.wt("")), foto(self.proj, fora=(git / "objects",)), foto(self.remoto), self.git("for-each-ref"),
                self.git("worktree", "list", "--porcelain"))

    def ensaio(self, rc=0):
        antes = self.tudo()
        r = self.fechar(*ALVO, "--limpar", "--dry-run")
        depois = self.tudo()
        for a, d in zip(antes, depois):
            self.assertEqual(a, d, "o ensaio apagou ou gravou")
        self.assertEqual(r.returncode, rc, r.stderr + r.stdout)
        return r

    def listadas(self, r, verbo):
        """{cópia: motivo} das linhas `sairia:` ou `fica:` com caminho."""
        linhas = [linha.removeprefix(f"{verbo}: ") for linha in r.stdout.splitlines() if linha.startswith(f"{verbo}: /")]
        achadas = {Path(linha.split(" (")[0]).name: linha.split(" (", 1)[1] for linha in linhas}
        self.assertEqual(len(achadas), len(linhas), "cópia dita duas vezes: " + r.stdout)
        return achadas

    def confere_com_a_real(self, r, rc):
        """A rodada real do mesmo cenário apaga exatamente as cópias que o ensaio disse que sairiam."""
        antes = {p.name for p in self.wt("").iterdir()}
        real = self.fechar(*ALVO, "--limpar")
        self.assertEqual(real.returncode, rc, real.stderr + real.stdout)
        sairam = antes - {p.name for p in self.wt("").iterdir()}
        self.assertEqual(sairam, set(self.listadas(r, "sairia")), r.stdout + real.stdout)
        self.assertEqual(antes - sairam, set(self.listadas(r, "fica")), r.stdout)
        self.assertNotIn("sairia: ", real.stdout)
        self.assertNotIn("fica: ", real.stdout)
        self.assertNotIn("ensaio", real.stdout)
        return real

    def test_lista_as_copias_e_avisa_da_faxina_em_outras_branches(self):
        self.clone("item-limpo")
        (self.clone("item-sujo") / "novo").write_text("x\n")
        self.git("remote", "set-url", "origin", "/outro", cwd=self.clone("item-de-outro-origin"))
        self.velho("outra-parada", "melhoria/y", nova=True)
        (self.velho("outra-suja", "melhoria/z", nova=True) / "novo").write_text("x\n")
        viva = self.velho("outra-viva", "melhoria/w", nova=True)
        self.git("commit", "-q", "--allow-empty", "-m", "enviado", cwd=viva)
        self.git("push", "-q", "origin", "melhoria/w", cwd=viva)
        self.wt("com-repo").mkdir()
        self.git("init", "-q", str(self.wt("com-repo") / "dentro"))
        self.wt("solta.log").write_text("x\n")
        self.wt("atalho").symlink_to("solta.log")
        self.git("switch", "-q", "--detach", cwd=self.velho("outra-destacada"))
        self.git("worktree", "add", "-q", "-b", "melhoria/v", str(self.wt("outra-ligada")), "develop")
        self.wt(".lixo").mkdir()
        ff.envelhecer(self.wt(""))
        self.wt("recente.log").write_text("x\n")
        self.mesclado()
        r = self.ensaio()
        sairia, fica = self.listadas(r, "sairia"), self.listadas(r, "fica")
        self.assertEqual(sairia, {"item-limpo": "clone, melhoria/x)", "outra-parada": "clone, melhoria/y)", "outra-destacada": "clone, destacado)",
                                  "solta.log": "solta)", "atalho": "só o link)"}, r.stdout)
        for nome, motivo in (("item-sujo", "trabalho fora do servidor"), ("item-de-outro-origin", "clone de melhoria/x com outro origin"), ("outra-suja", "tem trabalho"),
                             ("outra-viva", "melhoria/w ainda está no servidor"), ("com-repo", "repositório dentro"),
                             ("outra-ligada", "é worktree"), ("recente.log", "menos de 2 dias"), (".lixo", "lixeira")):
            self.assertIn(motivo, fica.get(nome, ""), nome + "\n" + r.stdout)
        self.assertIn("ATENÇÃO, faxina geral: a rodada real apagaria também 2 soltas e 2 clones que não são de melhoria/x", r.stdout)
        self.assertIn("ensaio, como a rodada real terminaria: limpeza: remota=ok worktree=ok branch=ok clone=pendente", r.stdout)
        self.assertNotIn("apaguei", r.stdout)
        self.confere_com_a_real(r, 3)

    def test_faxina_que_nao_alcanca_outra_branch_diz(self):
        self.clone("item-limpo")
        self.mesclado()
        r = self.ensaio()
        self.assertIn("faxina geral: não alcança nenhuma cópia fora de melhoria/x", r.stdout)
        self.assertNotIn("ATENÇÃO", r.stdout)
        for ref in ("local", "remota"):
            self.assertIn(f"sairia: a branch {ref} melhoria/x\n", r.stdout)
        self.confere_com_a_real(r, 0)
        self.assertEqual(self.git("branch", "--list", "melhoria/x"), "")

    def worktree_do_item(self, verbo, rc, *novos):
        d = self.wt("ligada")
        self.git("worktree", "add", "-q", str(d), "melhoria/x")
        for nome in novos:
            (d / nome).write_text("x\n")
        self.mesclado()
        r = self.ensaio()
        self.assertIn("worktree de melhoria/x", self.listadas(r, verbo).get("ligada", ""), r.stdout)
        self.assertNotIn("os metadados da worktree ficaram", r.stdout)
        self.confere_com_a_real(r, rc)

    def test_worktree_limpa_do_item_sairia(self):
        self.worktree_do_item("sairia", 0)

    def test_worktree_suja_do_item_fica(self):
        self.worktree_do_item("fica", 3, "novo")

    def test_worktree_com_a_pasta_ja_apagada_fica_como_na_rodada_real(self):
        d = self.tmp / "sumida" / "ligada"
        self.git("worktree", "add", "-q", str(d), "melhoria/x")
        ff.fechar_base.shutil.rmtree(d.parent)
        self.mesclado()
        self.assertIn("ligada", self.listadas(self.ensaio(), "fica"))

    def test_lixo_que_e_link_segura_as_copias_e_nao_o_link(self):
        self.clone("item-limpo")
        self.wt("solta.log").write_text("x\n")
        self.wt("atalho").symlink_to("solta.log")
        self.wt(".lixo").symlink_to(self.estado)
        ff.envelhecer(self.wt(""))
        self.mesclado()
        r = self.ensaio()
        self.assertEqual(set(self.listadas(r, "sairia")), {"atalho"}, r.stdout)
        for nome in ("item-limpo", "solta.log"):
            self.assertIn(".lixo da mesma pasta é um link", self.listadas(r, "fica")[nome])
        self.confere_com_a_real(r, 3)

    def test_sem_prova_do_merge_o_ensaio_para_como_a_rodada_real(self):
        self.clone("item-limpo")
        (self.estado / "aberto").write_text("7 develop\n")
        frase = "sem prova de merge e com PR aberto de melhoria/x; nada foi apagado"
        self.assertIn(frase, self.ensaio(rc=1).stderr)
        real = self.fechar(*ALVO, "--limpar")
        self.assertEqual((real.returncode, frase in real.stderr), (1, True))
        (self.estado / "aberto").unlink()  # nenhum PR, e o forge-check não diz `vazio: sim`
        self.assertIn("nenhum PR MERGED em develop para melhoria/x; nada foi apagado", self.ensaio(rc=1).stderr)
        (self.estado / "falha_lista").write_text("9")
        self.assertIn("não consegui ler os PRs de melhoria/x", self.ensaio(rc=1).stderr)

    def test_pr_fechado_sem_merge_lista_pelo_forge_copia(self):
        self.clone("limpa")
        (self.clone("suja") / "novo").write_text("x\n")
        (self.estado / "lista_extra").write_text(f"7 CLOSED develop {self.git('rev-parse', 'melhoria/x')} false\n")
        (self.tmp / "bin" / "gh").write_text('#!/bin/sh\necho "CLOSED false"\n', encoding="utf-8")
        r = self.ensaio()
        self.assertEqual((set(self.listadas(r, "sairia")), set(self.listadas(r, "fica"))), ({"limpa"}, {"suja"}), r.stdout + r.stderr)
        self.assertIn("ensaio, como a rodada real terminaria: limpeza: sem merge, cópias apagadas=1", r.stdout)
        self.confere_com_a_real(r, 3)

    def test_sem_copia_nenhuma_nada_e_lido_do_gh(self):
        r = self.ensaio()
        self.assertIn("cópias: nenhuma em ~/.forge-contrib/wt nem worktree de melhoria/x", r.stdout)
        self.assertEqual(self.registro.read_text(), "")


if __name__ == "__main__":
    unittest.main()
