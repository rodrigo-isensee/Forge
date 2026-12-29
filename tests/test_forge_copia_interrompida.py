"""bin/forge-copia: a remoção interrompida nunca apaga trabalho que ainda não foi enviado (COPIA-APAGA-AO-ENVIAR, v052 E900.561).

A cópia que sai vai primeiro para o .lixo/ e é conferida de novo ali. Se o processo morre (ou o disco enche) antes do fim dessa segunda
conferência, a passada seguinte a devolve ao nome e a confere como qualquer outra; só a sobra com a marca de conferida é terminada.
O processo é outro e recebe SIGTERM de verdade no ponto escolhido. Só cópias fictícias, em pasta temporária; o gh e o origin são falsos."""
import os
import signal
import subprocess
import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import proc_legivel  # noqa: E402
import test_forge_copia_varrer as varrer  # noqa: E402  (pelo módulo: a classe importada pelo nome rodaria aqui de novo)

COBRE = ("bin/forge-copia",)
# argv: o ponto da parada, a cópia, a ação feita nela logo antes da troca de nome e, depois, os argumentos do forge-copia
ROTEIRO = proc_legivel.CARGA + f"""
import shutil, signal, subprocess, tempfile
from importlib.machinery import SourceFileLoader
m = SourceFileLoader("forge_copia_interrompida", {str(varrer.BIN)!r}).load_module()
m.PROTOCOLOS += ":file"  # o origin do --entregues é um remoto nu local
ponto, copia, acao = sys.argv[1:4]
nome, na_janela = os.path.basename(copia), []
renomear, apagar, criar = os.rename, shutil.rmtree, tempfile.mkdtemp

def morrer():
    sys.stdout.flush()
    os.kill(os.getpid(), signal.SIGTERM)

def rename(src, dst, **kw):
    if src != nome or na_janela:
        return renomear(src, dst, **kw)
    if acao == "escreve":
        with open(os.path.join(copia, "escrito"), "w") as f:
            f.write("só aqui")
    elif acao:
        subprocess.run(["git", "-C", copia, *acao.split()], check=True)
    renomear(src, dst, **kw)
    na_janela.append(dst)
    if ponto == "janela":
        morrer()

def mkdtemp(*a, **kw):
    if ponto == "disco" and na_janela:
        raise OSError(28, "No space left on device")
    return criar(*a, **kw)

def rmtree(caminho, *a, **kw):
    if ponto == "rmtree" and str(caminho).startswith(nome + "-"):
        git = os.path.join(caminho, ".git")
        if os.path.isdir(os.path.join(os.path.dirname(copia), ".lixo", git)):
            apagar(git, dir_fd=kw["dir_fd"])
        else:
            os.unlink(git, dir_fd=kw["dir_fd"])
        morrer()
    return apagar(caminho, *a, **kw)

os.rename, shutil.rmtree, tempfile.mkdtemp = rename, rmtree, mkdtemp
sys.exit(m.main(sys.argv[4:]))
"""


class Parada:
    """O que as duas bases têm em comum: rodar com a parada e olhar o .lixo."""
    lixo = varrer.Apagar.lixo

    def parar(self, ponto, d, acao="", args=("varrer", "--apagar"), rc=-signal.SIGTERM, cwd=None):
        r = subprocess.run([sys.executable, "-I", "-c", ROTEIRO, ponto, str(d), acao, *args], cwd=cwd or self.origem, env=self.env,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, rc, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def no_lixo(self, d):
        """A cópia saiu do nome e é a única sobra; devolve o nome dela no .lixo."""
        self.assertFalse(d.exists())
        self.assertEqual(len(self.lixo()), 1, self.lixo())
        return self.lixo()[0]

    def assertVoltou(self, d, saida):
        self.assertTrue((d / "escrito").is_file(), saida)
        self.assertEqual((d / "escrito").read_text(), "só aqui")
        self.assertIn(f"voltou ao nome {d.name!r}", saida)
        self.assertEqual(self.lixo(), [], saida)


class Interrompida(Parada, varrer.BaseVarrer):
    def worktree(self, nome):
        d = self.wt / nome
        self.assertEqual(self.copia("worktree", str(d), "--branch", f"melhoria/{nome}").returncode, 0)
        return self.envelhecer(d)

    def passar(self, rc=0):
        r = self.copia("varrer", "--apagar")
        self.assertEqual(r.returncode, rc, r.stdout + r.stderr)
        return r.stdout

    def test_t1_sinal_na_janela_com_escrita_volta_ao_nome(self):
        """No clone, na worktree e na cópia cujo próprio nome imita a marca."""
        for nome, criar in (("c1", self.novo), ("w1", self.worktree), ("x-ok", self.novo)):
            with self.subTest(nome=nome):
                d = criar(nome)
                self.parar("janela", d, "escreve")
                self.no_lixo(d)
                saida = self.passar()
                self.assertVoltou(d, saida)
                self.assertIn(f"fica {nome!r}: ", saida)
                d.rename(self.fora / nome)

    def test_t3_disco_cheio_na_reconferencia_volta_ao_nome(self):
        d = self.novo("c1")
        self.assertIn("No space left", self.parar("disco", d, "escreve", rc=1))
        self.no_lixo(d)
        self.assertVoltou(d, self.passar())

    def test_t4_limpar_da_worktree_interrompido_volta_ao_nome(self):
        d = self.worktree("w1")
        self.parar("janela", d, "escreve", ("limpar", str(d)))
        self.no_lixo(d)
        self.assertVoltou(d, self.passar())

    def interrompida_e_recriada(self, *mais):
        """A cópia c1 parada na janela e o nome dela recriado, com os de `mais` (`{}` é o nome no .lixo); devolve o nome no .lixo."""
        d = self.novo("c1")
        self.parar("janela", d, "escreve")
        sobra = self.no_lixo(d)
        for n in ("c1", *mais):
            (self.wt / n.format(sobra)).mkdir()
            (self.wt / n.format(sobra) / "outro").write_text("recriado")
        return sobra

    def assertRecriado(self, *nomes):
        for n in nomes:
            self.assertEqual([p.name for p in (self.wt / n).iterdir()], ["outro"])
            self.assertEqual((self.wt / n / "outro").read_text(), "recriado")

    def test_t5_nome_recriado_volta_com_a_epoca(self):
        sobra = self.interrompida_e_recriada()
        self.assertVoltou(self.wt / sobra, self.passar())
        self.assertRecriado("c1")

    def test_t5_nome_e_nome_com_a_epoca_recriados_vira_fica(self):
        sobra = self.interrompida_e_recriada("{}")
        for _ in range(2):  # a passada seguinte também não a tira
            self.passar()
            self.assertEqual(self.lixo(), [f"fica-{sobra}"])
            self.assertEqual((self.wt / ".lixo" / f"fica-{sobra}" / "escrito").read_text(), "só aqui")
        self.assertRecriado("c1", sobra)

    def test_sobra_que_nao_volta_a_nome_nenhum_espera_e_conta_como_falha(self):
        sobra = self.interrompida_e_recriada("{}", ".lixo/fica-{}")
        self.assertIn(f"fica .lixo/{sobra!r}: não consegui devolver ao nome", self.passar(rc=1))
        self.assertEqual((self.wt / ".lixo" / sobra / "escrito").read_text(), "só aqui")
        self.assertRecriado("c1", sobra, f".lixo/fica-{sobra}")

    def test_t6_sinal_na_janela_sem_escrita_e_conferida_e_apagada_na_mesma_passada(self):
        d = self.novo("c1")
        self.parar("janela", d)
        self.no_lixo(d)
        saida = self.passar()
        self.assertIn("voltou ao nome 'c1'", saida)
        self.assertIn("apagada 'c1': ", saida)
        self.assertEqual((d.exists(), self.lixo()), (False, []))

    def test_t7_sinal_no_meio_da_remocao_a_seguinte_termina(self):
        for nome, criar, args in (("c1", self.novo, ("varrer", "--apagar")), ("w1", self.worktree, ("limpar", str(self.wt / "w1")))):
            with self.subTest(nome=nome):
                d = criar(nome)
                self.parar("rmtree", d, args=args)
                sobra = self.no_lixo(d)
                self.assertTrue(sobra.endswith("-ok"), sobra)
                self.assertIn(f"terminei .lixo/{sobra!r}", self.passar())
                self.assertEqual((d.exists(), self.lixo()), (False, []))

    def test_t8_o_que_nao_e_pasta_fica_no_lixo_e_nada_e_sobrescrito(self):
        lixo = self.wt / ".lixo"
        lixo.mkdir(parents=True)
        (lixo / "x-1").write_text("sobra")
        (lixo / "l-1").symlink_to(self.fora)
        (self.wt / "x").write_text("meu")
        saida = self.passar()
        for nome in ("l-1", "x-1"):
            self.assertIn(f"fica .lixo/{nome!r}: não é pasta", saida)
        self.assertEqual((self.lixo(), (self.wt / "x").read_text()), (["l-1", "x-1"], "meu"))
        self.assertFalse((self.wt / "l").is_symlink())

    def test_limpar_reconfere_a_worktree_depois_da_troca_de_nome(self):
        """Sem interrupção: a escrita, o HEAD solto ou a config fora da lista entre a última conferência e a troca de nome faz a worktree
        voltar, e a administração dela segue apontando para o nome, mesmo com mais de um dia (o git a regravaria)."""
        for nome, acao, motivo in (("w1", "escreve", "tem mudança ou arquivo novo"), ("w2", "switch -q --detach", "a branch dela mudou"),
                                   ("w3", "config core.editor x", "fora da lista permitida: 'core.editor'")):  # a config por último: fica na origem
            with self.subTest(acao=acao):
                d = self.worktree(nome)
                gitdir = self.origem / ".git" / "worktrees" / nome / "gitdir"
                os.utime(gitdir, (time.time() - 2 * 86400,) * 2)
                saida = self.parar("", d, acao, ("limpar", str(d)), rc=1)
                self.assertIn(motivo, saida)
                self.assertIn(f"mudou no rename e voltou ao nome {nome!r}", saida)
                self.assertEqual((d / "escrito").exists(), acao == "escreve")
                self.assertEqual(self.lixo(), [])
                self.assertEqual(gitdir.read_text(), f"{d}/.git\n")

    def test_limpar_com_commit_feito_na_janela_sai_e_o_commit_segue_na_branch(self):
        d = self.worktree("w1")
        self.parar("", d, "-c user.name=t -c user.email=t@t commit -q --allow-empty -m na-janela", ("limpar", str(d)), rc=0)
        self.assertEqual((d.exists(), self.lixo()), (False, []))
        self.assertEqual(self.git(self.origem, "log", "-1", "--format=%s", "melhoria/w1").stdout, "na-janela\n")


class InterrompidaEntregue(Parada, varrer.Entregues):
    """No --entregues, com o preparo do Entregues e sem os testes dele."""
    locals().update({n: None for n in dir(varrer.Entregues) if n.startswith("test")})

    def test_t2_sinal_na_janela_com_escrita_volta_ao_nome(self):
        d = self.nova("c1")
        self.na_fila(self.linha(d))
        self.parar("janela", d, "escreve", ("varrer", "--apagar", "--entregues"), cwd=self.principal)
        self.no_lixo(d)
        saida = self.soltar().stdout
        self.assertVoltou(d, saida)
        self.assertIn("fica 'c1': a cópia", saida)


if __name__ == "__main__":
    unittest.main()
