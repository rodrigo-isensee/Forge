"""bin/forge-copia varrer: a cópia em que um programa ainda trabalha não sai, em nenhum modo que apaga, e a leitura negada conta como
em uso (COPIA-EM-USO-FICA, v049 E1.4118). O /proc é o de proc_legivel; a negação é fingida num pid que não existe."""
import errno
import os
import subprocess
import sys
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_forge_copia_varrer as varrer  # noqa: E402  (pelo módulo: a classe importada pelo nome rodaria aqui de novo)
from ambiente_git import sem_manutencao  # noqa: E402

COBRE = ("bin/forge-copia",)
OUTRO = "4999999"  # acima do maior pid do Linux: só o /proc fingido o mostra
FUNDO = "import os, sys\nfor _ in range(25):\n    os.mkdir('p' * 200)\n    os.chdir('p' * 200)\nprint('pronto', flush=True)\nsys.stdin.read()"


def vivo(teste, argv, cwd):
    """Um processo parado, morto no fim do teste, e o pid dele como o /proc o vê."""
    p = subprocess.Popen(["sh", "-c", 'read pid _ < /proc/self/stat; echo "$pid"; exec "$@"', "sh", *argv], cwd=cwd,
                         env=sem_manutencao(teste.env), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    teste.addCleanup(p.communicate)
    teste.addCleanup(p.kill)
    return p, p.stdout.readline().decode().strip()


def proc_com(erros):
    """O /proc com o processo OUTRO a mais; `erros` diz o erro de cada nome dele (`fd`, `fd/<n>`, `cwd`, `root`), e o resto aponta para fora."""
    listar, ler, olhar = os.listdir, os.readlink, os.stat
    dele = f"/proc/{OUTRO}/"

    def falso(original, valor):
        def f(caminho, *a, **k):
            if not str(caminho).startswith(dele):
                return original(caminho, *a, **k)
            if str(caminho)[len(dele):] in erros:
                raise erros[str(caminho)[len(dele):]]
            return valor()
        return f
    lista = falso(listar, lambda: [n[3:] for n in erros if n.startswith("fd/")])
    return mock.patch.multiple(os, listdir=lambda c=".": [*listar(c), OUTRO] if c == "/proc" else lista(c),
                               readlink=falso(ler, lambda: "/"), stat=falso(olhar, lambda: olhar("/")))


class EmUso(varrer.BaseVarrer):
    no_processo, lixo = varrer.Apagar.no_processo, varrer.Apagar.lixo

    def modulo(self):
        return SourceFileLoader("forge_copia_em_uso", str(varrer.BIN)).load_module()

    def rodar(self, *modo):
        r = self.copia("varrer", "--apagar", *modo)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        return r.stdout

    def test_git_vivo_segura_no_apagar_e_no_enviadas_e_a_livre_sai(self):
        gh = self.home.parent / "falsos" / "gh"
        antigo = gh.read_text()
        for modo in ((), ("--enviadas",)):
            with self.subTest(modo=modo):
                gh.write_text(varrer.GH_ENVIADAS if modo else antigo)
                (self.home.parent / "abertos").write_text("")
                self.env["GH_ABERTOS"] = str(self.home.parent / "abertos")
                d, livre = self.novo("c1"), self.novo("c2", "melhoria/y")
                p, pid = vivo(self, ["git", "-C", str(d), "cat-file", "--batch"], "/")
                p.stdin.write(b"HEAD\n")
                p.stdin.flush()
                self.assertIn(b" commit ", p.stdout.readline())  # o git já entrou na cópia
                saida = self.rodar(*modo)
                self.assertIn(f"fica 'c1': processo com cwd, root ou fd nela, ou que não li: aberto pelo processo {pid}\n", saida)
                self.assertEqual((d.exists(), livre.exists(), self.lixo()), (True, False, []), saida)
                p.kill()
                p.wait()
                self.assertIn("apagada 'c1'", self.rodar(*modo))
                self.assertFalse(d.exists())

    def test_vizinho_de_caminho_fundo_nao_para_a_limpeza(self):
        """v052 E900.627: um processo de verdade, fora da cópia, num caminho acima de 4096 bytes, como o de outro teste ao lado."""
        d = self.novo("c1")
        p, pid = vivo(self, [sys.executable, "-I", "-c", FUNDO], self.fora)
        self.assertEqual(p.stdout.readline(), b"pronto\n")
        with self.assertRaises(ProcessLookupError) as c:
            os.readlink(f"/proc/{pid}/cwd")
        self.assertEqual(c.exception.__cause__.errno, errno.ENAMETOOLONG)
        self.assertIn("apagada 'c1'", self.rodar())
        self.assertFalse(d.exists())

    def test_quem_entra_depois_da_primeira_conferencia_segura(self):
        d = self.novo("c1")
        rc, saida, _ = self.no_processo({"mesma": lambda dentro, *_: vivo(self, ["sleep", "60"], dentro)})
        self.assertEqual((rc, d.is_dir(), self.lixo()), (0, True, []), saida)
        self.assertIn("aberto pelo processo", saida)
        self.assertIn("mudou no rename e voltou ao nome 'c1'", saida)

    def test_sobra_do_lixo_em_uso_espera(self):
        sobra = self.wt / ".lixo" / "c9-123-ok"
        sobra.mkdir(parents=True)
        p, pid = vivo(self, ["sleep", "60"], sobra)
        saida = self.rodar()
        self.assertTrue(sobra.is_dir(), saida)
        self.assertIn(f"fica .lixo/'c9-123-ok': processo com cwd, root ou fd nela, ou que não li: aberto pelo processo {pid}\n", saida)
        p.kill()
        p.wait()
        self.assertIn("terminei .lixo/'c9-123-ok'", self.rodar())

    def test_arquivo_aberto_segura_pelo_caminho_e_pelo_inode(self):
        """O já apagado só tem o caminho; o aberto por um segundo nome, de fora da cópia, só tem o inode."""
        d, mod = self.wt / "c1", self.modulo()
        (d / "sub").mkdir(parents=True)
        for nome in ("apagado", "ligado"):
            (d / "sub" / nome).write_text("x")
        os.link(d / "sub" / "ligado", self.fora / "outro-nome")
        self.assertIsNone(mod.em_uso(str(d)))
        for aberto, tirar in ((d / "sub" / "apagado", True), (self.fora / "outro-nome", False)):
            with self.subTest(aberto=aberto.name), open(aberto, encoding="utf-8"):
                if tirar:
                    aberto.unlink()
                self.assertIn("aberto pelo processo", mod.em_uso(str(d)) or "")
        self.assertIsNone(mod.em_uso(str(d)))

    def test_copia_que_nao_da_para_ler_inteira_segura(self):
        self.assertIn("não li a cópia inteira", self.modulo().em_uso(str(self.wt / "sumiu")) or "")

    def test_pasta_de_dentro_que_nega_a_leitura_segura(self):
        (self.wt / "c1" / "sub").mkdir(parents=True)
        abrir = os.open

        def nega(caminho, *a, **k):
            if caminho == "sub":
                raise PermissionError(13, "Permission denied", "sub")
            return abrir(caminho, *a, **k)
        with mock.patch.object(os, "open", nega):
            self.assertIn("não li a cópia inteira", self.modulo().em_uso(str(self.wt / "c1")) or "")


class Negado(varrer.Entregues):
    """No --entregues, com o preparo do Entregues e sem os testes dele."""
    locals().update({n: None for n in dir(varrer.Entregues) if n.startswith("test")})

    def rodar(self, erros):
        d = self.nova("c1")
        self.na_fila(self.linha(d))
        mod = self.modulo()
        with proc_com(erros):
            rc, saida = self.no_processo(mod)
        self.assertEqual(rc, 0, saida)
        return d, saida

    def test_leitura_negada_segura_e_diz_qual(self):
        for i, nome in enumerate(("fd", "cwd", "root")):
            with self.subTest(nome=nome):
                erro = PermissionError(13, "Permission denied", f"/proc/{OUTRO}/{nome}")
                d, saida = self.rodar({nome: erro})
                self.assertTrue(d.is_dir(), saida)
                self.assertIn(f"fica 'c1': processo com cwd, root ou fd nela, ou que não li: não sei se está aberto ({erro})", saida)
                d.rename(self.fora / f"vista{i}")

    def test_caminho_longo_demais_segura_e_diz_qual(self):
        """v052 E900.627: o comportamento de hoje da ferramenta, que o proc_legivel tira do caminho dos outros testes."""
        for i, nome in enumerate(("fd/4", "cwd", "root")):
            with self.subTest(nome=nome):
                erro = OSError(errno.ENAMETOOLONG, "File name too long", f"/proc/{OUTRO}/{nome}")
                d, saida = self.rodar({nome: erro})
                self.assertTrue(d.is_dir(), saida)
                self.assertIn(f"fica 'c1': processo com cwd, root ou fd nela, ou que não li: não sei se está aberto ({erro})", saida)
                d.rename(self.fora / f"vista{i}")

    def test_processo_que_some_no_meio_nao_segura(self):
        for erro in (FileNotFoundError(2, "saiu"), ProcessLookupError(3, "saiu")):
            for nome in ("fd", "cwd"):
                with self.subTest(erro=erro, nome=nome):
                    d, saida = self.rodar({nome: erro})
                    self.assertIn("apagada 'c1': entregue", saida)
                    self.assertFalse(d.exists())


class ProcLegivel(unittest.TestCase):
    def test_so_a_negacao_do_proc_vira_processo_que_sumiu(self):
        ler = varrer.proc_legivel.sem_negar(mock.Mock(side_effect=PermissionError(13, "Permission denied")))
        with self.assertRaises(ProcessLookupError):
            ler(f"/proc/{OUTRO}/fd")
        with self.assertRaises(PermissionError):
            ler("/outra")

    def test_so_o_caminho_longo_do_proc_vira_processo_que_sumiu(self):
        """E o erro de outro tipo segue como veio, também no /proc."""
        for numero, caminho, sobe in ((errno.ENAMETOOLONG, f"/proc/{OUTRO}/cwd", errno.ESRCH), (errno.ENAMETOOLONG, "/outra", errno.ENAMETOOLONG),
                                      (errno.EIO, f"/proc/{OUTRO}/cwd", errno.EIO)):
            with self.subTest(numero=numero, caminho=caminho), self.assertRaises(OSError) as c:
                varrer.proc_legivel.sem_negar(mock.Mock(side_effect=OSError(numero, "erro")))(caminho)
            self.assertEqual(c.exception.errno, sobe)


if __name__ == "__main__":
    unittest.main()
