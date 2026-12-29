"""bin/forge-copia base --desligar com cópia que ainda lê da base (COPIA-BASE-EM-USO, v052 E900.754).
Só repositório, base e pasta de estado fictícios, em pasta temporária; o origin é falso e nada vai à rede."""
import collections
import contextlib
import fcntl
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_forge_copia_base as base  # noqa: E402  (pelo módulo: a classe importada pelo nome rodaria aqui de novo)

COBRE = ("bin/forge-copia",)
MOD = base.MOD


class BaseEmUso(base.Clone):
    def setUp(self):
        super().setUp()
        self.com_base()
        self.pasta = self.home / ".forge-contrib"

    def copia(self, nome="wt/c1"):
        rc, err, destino = self.clonar(nome)
        self.assertEqual((rc, self.alternates(destino)), (0, [str(self.base / "objects")]), err)
        return destino

    def repositorio(self, caminho, alternates=None):
        """Um repositório vazio, com o alternates dado."""
        self.git(self.tmp, "init", "-q", str(caminho))
        if alternates is not None:
            (caminho / ".git/objects/info/alternates").write_text(alternates)
        return caminho

    def assertRecusa(self, *textos):
        rc, err = self.rodar("base", "--desligar")
        self.assertEqual((rc, self.na_base("cat-file", "-t", self.c2).stdout.strip()), (2, "commit"), err)
        for texto in textos:
            self.assertIn(texto, err)
        return err

    def assertDesliga(self):
        rc, err = self.rodar("base", "--desligar")
        self.assertEqual((rc, os.path.lexists(self.base)), (0, False), err)

    def assertInteira(self, destino, *a):
        r = self.da_copia(destino, *(a or ("fsck",)))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_com_copia_dependente_recusa_diz_quais_e_a_copia_segue(self):
        uma, funda, solta = self.copia(), self.copia("wt/grupo/c2"), self.repositorio(self.pasta / "wt/solta")
        err = self.assertRecusa("(2)", repr(str(uma)), repr(str(funda)), "forge-copia limpar <cópia>", "repack -adq", "fetch --refetch origin",
                                "dentro do sandbox, nunca no terminal de fora")
        self.assertNotIn(str(solta), err)
        self.assertInteira(uma, "status")
        self.assertEqual(self.rodar("base", "--atualizar")[0], 0, "só o --desligar confere quem depende")

    def test_sem_dependente_desliga_como_antes(self):
        self.repositorio(self.pasta / "wt/solta", "# comentário\n\n")
        outra = self.repositorio(self.tmp / "outra")
        self.repositorio(self.pasta / "wt/de-outra", f"{outra}/.git/objects\n")
        (self.pasta / "wt/arquivo").write_text("x")
        (self.pasta / "wt/volta").symlink_to(self.pasta, target_is_directory=True)
        self.assertDesliga()

    def test_sem_a_pasta_das_copias_desliga(self):
        self.pasta.rmdir()
        self.assertDesliga()

    def test_a_pasta_das_copias_que_e_link_e_repositorio_nao_esconde_a_copia(self):
        c = self.copia()
        self.repositorio(self.pasta)
        longe = self.tmp / "longe"
        self.pasta.rename(longe)
        self.pasta.symlink_to(longe, target_is_directory=True)
        self.assertRecusa("(1)", repr(str(longe / c.relative_to(self.pasta))))

    def test_dependencia_por_outra_copia_por_worktree_por_link_e_no_principal(self):
        longe = self.repositorio(self.tmp / "longe", f"{self.base}/objects\n")
        self.git(longe, "fetch", "-q", str(self.remoto), "develop")
        casos = {"por outra": lambda d: self.repositorio(d, f"{longe}/.git/objects\n"),
                 "relativo": lambda d: self.repositorio(d, os.path.relpath(self.base / "objects", d / ".git/objects") + "\n"),
                 "worktree": lambda d: self.git(longe, "worktree", "add", "-q", "--detach", str(d), "FETCH_HEAD"),
                 "link": lambda d: d.symlink_to(longe, target_is_directory=True)}
        (self.pasta / "wt").mkdir()
        for nome, criar in casos.items():
            with self.subTest(nome):
                d = self.pasta / "wt" / "c"
                criar(d)
                self.assertRecusa("(1)", repr(str(d)))
                d.rename(self.tmp / f"fora-{nome}")
        (self.principal / ".git/objects/info/alternates").write_text(f"{self.base}/objects\n")
        self.assertRecusa("(1)", repr(str(self.principal)))

    def test_o_que_nao_se_le_conta_como_dependente(self):
        d = self.repositorio(self.pasta / "wt/c1")
        alternates, dele = d / ".git/objects/info/alternates", d / ".git"

        def trocar(texto):
            dele.rename(self.tmp / "git-longe")
            dele.write_text(texto)
        with self.subTest("FIFO"):
            os.mkfifo(alternates)
            try:
                self.assertRecusa("(1)", repr(str(d)), "não li")
            finally:
                alternates.unlink()  # o FIFO que fica prende a escrita do caso seguinte
        with self.subTest("caminho entre aspas"):
            alternates.write_text('"/tmp/a\\tb"\n')
            self.assertRecusa("(1)", "entre aspas")
        with self.subTest("byte nulo"):
            alternates.write_bytes(b"/tmp/a\0b\n")
            self.assertRecusa("(1)", "não li")
        alternates.unlink()
        with self.subTest("worktree sem o gitdir"):
            trocar(f"gitdir: {self.tmp}/sumiu\n")
            self.assertRecusa("(1)", "não li")
        with self.subTest(".git fora da forma"):
            dele.write_text("lixo\n")
            self.assertRecusa("(1)", "fora da forma")

    def test_pasta_que_nao_abre_conta_como_dependente(self):
        fechada, real = self.pasta / "wt/fechada", os.scandir
        fechada.mkdir(parents=True)

        def listar(caminho):
            if str(caminho) == str(fechada):
                raise PermissionError(13, "Permission denied")
            return real(caminho)
        with mock.patch.object(MOD.os, "scandir", listar):
            self.assertRecusa("(1)", repr(str(fechada)), "não li")
        self.assertDesliga()

    def test_alternates_em_ciclo_termina(self):
        a, b = self.pasta / "wt/a", self.pasta / "wt/b"
        self.repositorio(a, f"{b}/.git/objects\n")
        self.repositorio(b, f"{a}/.git/objects\n")
        with self.contando():
            self.assertDesliga()

    @contextlib.contextmanager
    def contando(self, teto=2000):
        """Conta as leituras de cada alternates; passou do teto de visitas, falha em vez de não terminar."""
        leituras, visitas, ler, comum = collections.Counter(), [], MOD.conteudo, os.path.commonpath

        def conteudo(caminho):
            leituras[str(caminho)] += str(caminho).endswith("/info/alternates")
            return ler(caminho)

        def commonpath(caminhos):
            visitas.append(1)
            if len(visitas) > teto:
                raise AssertionError(f"mais de {teto} visitas")
            return comum(caminhos)
        with mock.patch.object(MOD, "conteudo", conteudo), mock.patch.object(MOD.os.path, "commonpath", commonpath):
            yield leituras

    def test_copias_que_se_citam_sao_lidas_uma_vez_e_nenhuma_esconde_outra(self):
        copias = [self.repositorio(self.pasta / f"wt/c{i}") for i in range(8)]
        citam = {c / ".git/objects/info/alternates": "".join(f"{d}/.git/objects\n" for d in copias if d != c) for c in copias}
        for arq, texto in citam.items():
            arq.write_text(texto)
        ultimo = copias[-1] / ".git/objects/info/alternates"
        ultimo.write_text(f"{citam[ultimo]}{self.base}/objects\n")  # só uma lê direto da base; as outras, por ela
        with self.contando():
            self.assertRecusa("(8)", *(repr(str(c)) for c in copias))
        ultimo.write_text(citam[ultimo])
        with self.contando() as leituras:
            self.assertDesliga()
        self.assertEqual({str(a): leituras[str(a)] for a in citam}, {str(a): 1 for a in citam})

    def test_corrente_longa_de_pastas_de_objetos_chega_a_base(self):
        elos = [self.tmp / "elos" / str(i) for i in range(sys.getrecursionlimit() + 100)]
        for elo, proximo in zip(elos, [*elos[1:], self.base / "objects"]):
            (elo / "info").mkdir(parents=True)
            (elo / "info/alternates").write_text(f"{proximo}\n")
        d = self.repositorio(self.pasta / "wt/c1", f"{elos[0]}\n")
        self.assertRecusa("(1)", repr(str(d)))

    def test_nome_hostil_nao_forja_linha_na_recusa(self):
        d, real = self.pasta / "wt" / "c\n- forjada\x1b[2K", os.scandir

        def conferir():
            err = self.assertRecusa("(1)", repr(str(d)), "não li")
            self.assertEqual(([x for x in err.splitlines() if x.startswith("- forjada")], "\x1b" in err), ([], False), err)

        def listar(caminho):
            if str(caminho) == str(d):
                raise OSError(f"não abriu: {caminho}")
            return real(caminho)
        alternates = self.repositorio(d) / ".git/objects/info/alternates"
        with self.subTest("FIFO no alternates"):
            os.mkfifo(alternates)
            try:
                conferir()
            finally:
                alternates.unlink()
        with self.subTest("pasta que não abre"), mock.patch.object(MOD.os, "scandir", listar):
            conferir()
        with self.subTest(".git fora da forma"):
            (d / ".git").rename(self.tmp / "git-longe")
            (d / ".git").write_text("lixo\n")
            conferir()

    def test_com_a_base_ja_ausente_a_recusa_nao_diz_que_ela_segue_no_lugar(self):
        d = self.copia()
        self.assertRecusa("segue no lugar")
        self.base.rename(self.tmp / "base-longe")
        rc, err = self.rodar("base", "--desligar")
        self.assertEqual((rc, "já não existe" in err, "segue no lugar" in err, repr(str(d)) in err), (2, True, False, True), err)

    def soltar(self, d):
        (d / ".git/objects/info/alternates").rename(d / ".git/alternates.fora")

    def test_o_caminho_da_recusa_solta_a_copia_com_a_base_boa(self):
        d = self.copia()
        self.assertInteira(d)
        self.assertInteira(d, "repack", "-adq")
        self.soltar(d)
        self.assertInteira(d)
        self.assertDesliga()
        self.assertInteira(d)

    def test_o_caminho_da_recusa_solta_a_copia_com_a_base_estragada(self):
        d, blob = self.copia(), self.base_solta()
        self.git(d, "remote", "set-url", "origin", f"file://{self.remoto}")
        so_na_copia = self.commit(d, "so na copia")
        self.solto(self.base / "objects", blob, b"falso\n")
        self.assertNotEqual(self.da_copia(d, "fsck").returncode, 0, "a sonda armada")
        self.assertRecusa("(1)", repr(str(d)))
        self.soltar(d)
        self.assertInteira(d, "fetch", "-q", "--refetch", "origin")
        self.assertInteira(d)
        self.assertDesliga()
        self.assertInteira(d)
        self.assertEqual(self.da_copia(d, "rev-parse", "HEAD").stdout.strip(), so_na_copia)

    def test_a_trava_da_base_e_a_da_limpeza_nao_se_prendem(self):
        d, procurar, vistas = self.clonar("wt/c1", None, "--d2")[2], MOD.dependentes, []  # sem branch, o limpar não consulta o gh
        self.git(d, "remote", "set-url", "origin", base.URL)  # o clone falso deixa o file://, e o limpar confere o origin
        with open(self.estado / "forge" / "limpeza.trava", "w") as limpeza:
            fcntl.flock(limpeza, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.assertRecusa("(1)", repr(str(d)))  # com a limpeza geral em curso, o --desligar procura e responde

        def limpar_e_procurar(*a):  # aqui o --desligar tem a trava da base na mão
            vistas.append((*self.rodar("limpar", str(d)), d.exists()))
            return procurar(*a)
        with mock.patch.object(MOD, "dependentes", limpar_e_procurar):
            rc, err = self.rodar("base", "--desligar")
        self.assertEqual((vistas[0][0], vistas[0][2]), (0, False), vistas[0][1])
        self.assertEqual((rc, os.path.lexists(self.base)), (0, False), err)

    def test_a_ajuda_diz_onde_procura_e_o_que_nao_ve(self):
        with mock.patch.dict(os.environ, {"COLUMNS": "1000"}), self.assertRaises(SystemExit), mock.patch("sys.stdout") as tela:
            MOD.main(["--help"])
        ajuda = "".join(c.args[0] for c in tela.write.call_args_list)
        for texto in ("pasta das cópias", "não vê", "dentro de outra cópia", "repositório nu", "submódulo", "clone em curso"):
            self.assertIn(texto, ajuda)


def load_tests(_loader, _tests, _pattern):
    """Só os testes daqui: a classe herda o preparo do Clone, e os testes dele já rodam no módulo dele."""
    return unittest.TestSuite(BaseEmUso(n) for n in vars(BaseEmUso) if n.startswith("test_"))


if __name__ == "__main__":
    unittest.main()
