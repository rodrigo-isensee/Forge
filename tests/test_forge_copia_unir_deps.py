"""bin/forge-copia --instalar: a instalação própria divide os blocos com a do repositório principal e, no que faltou, com a da cópia
irmã de mesmo lockfile (COPIA-UNE-DEPS, v049 E1.4190; a ordem, v052 E900.583). As defesas U1 a U7 rodam de novo com a irmã na frente, o
caso mais duro para elas: ali ela recebe a cópia inteira, e no --instalar, só o que sobrou do principal; a U8 é a de que a união não
dá confiança. O `ioctl` é falso, como em test_forge_copia_unir; a rodada com o kernel de verdade vai colada no PR."""
import errno
import io
import json
import os
import shutil
import sys
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_forge_copia as tfc  # noqa: E402  (pelo módulo: a classe importada pelo nome rodaria aqui de novo)
import test_forge_copia_unir as tfu  # noqa: E402

COBRE = ("bin/forge-copia",)
INSTALA = ["sh", "-c", "mkdir -p dm/sub && echo um > dm/um.js && echo dois > dm/sub/dois.js && echo x >> ../rodou"]
SPEC = {"detecta": ["marca.lock"], "comandos": [INSTALA],
        "modelo": {"pasta": "dm", "versao": ["sh", "-c", "echo v20.11.1"], "config": []}}
SEM_IRMA = "forge-copia: aviso: sem cópia irmã de mesmo lockfile: os blocos das dependências vêm só do repositório principal\n"


class NaIrma(tfu.ComPrincipalDepois):
    """A irmã chega à passada pelos níveis dela, e o principal vem atrás, sem nenhum dos arquivos: a ordem contrária à do --instalar, de
    propósito, para toda chamada ao kernel sair da irmã."""
    def fontes(self):
        return [(str(self.t), "fonte"), str(self.t / "principal")]


class UneNaIrma(NaIrma, tfu.Une):
    pass


class U1NaIrma(NaIrma, tfu.U1SemLink):
    def test_pasta_do_meio_da_irma_trocada_por_link_nao_leva_para_fora(self):
        self.grava(self.fora, "x/controle.txt", b"controle" * 100)
        (self.t / "n1").symlink_to(self.fora)
        saida = self.unir([(str(self.t), "n1", "x")])
        self.assertIn("aviso: união parcial (a fonte ou a cópia não abre): 0 arquivos", saida)
        self.assertEqual(self.abriu(str(self.fora)), [])


class U2NaIrma(NaIrma, tfu.U2SoComparando):
    pass


class U3NaIrma(NaIrma, tfu.U3Sha256):
    pass


class U4NaIrma(NaIrma, tfu.U4SoLeitura):
    pass


class U5NaIrma(NaIrma, tfu.U5Fontes):
    pass


class U6NaIrma(NaIrma, tfu.U6NaBase):
    pass


class U7NaIrma(NaIrma, tfu.U7FalhaNaoDerruba):
    pass


class NoInstalar(tfc.Base):
    """O `clone --instalar` inteiro, no processo, com a stack e o ioctl falsos."""
    def setUp(self):
        super().setUp()
        self.env = {k: v for k, v in self.env.items() if "TOKEN" not in k.upper()}  # AR-4
        self.env["XDG_STATE_HOME"] = str(self.fora / "estado")
        self.nucleo, self.mod, self.spec = tfu.Nucleo(), tfu.modulo(), SPEC
        self.vieram, ioctl = [], self.nucleo.ioctl

        def anota(fonte, *a):
            self.vieram.append(os.readlink(f"/proc/self/fd/{fonte}"))
            return ioctl(fonte, *a)
        self.nucleo.ioctl = anota
        self.lockfile("lock 1\n")
        self.principal = self.fora / "principal"
        self.git(self.fora, "clone", "-q", str(self.origem), str(self.principal))
        self.dependencias(self.principal)
        self.wt = self.pasta / "wt"
        self.wt.mkdir()

    def lockfile(self, texto):
        (self.origem / "web").mkdir(exist_ok=True)
        (self.origem / "web" / "marca.lock").write_text(texto)
        self.git(self.origem, "add", "web/marca.lock")
        self.git(self.origem, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "l")
        self.git(self.origem, "update-ref", "refs/remotes/origin/develop", "HEAD")

    def dependencias(self, copia, um="um\n", quando=None):
        dm = copia / "web" / "dm"
        (dm / "sub").mkdir(parents=True)
        (dm / "um.js").write_text(um)
        (dm / "sub" / "dois.js").write_text("dois\n")
        if quando:
            os.utime(dm, (quando, quando))
        return dm

    def irma(self, nome, lock="lock 1\n", quando=1000):
        """Uma cópia já instalada em wt/<nome>, com a pasta do modelo na idade `quando`."""
        d = self.wt / nome
        (d / ".git").mkdir(parents=True)
        self.dependencias(d, quando=quando)
        (d / "web" / "marca.lock").write_text(lock)
        return d

    def instala(self, nome="nova", modo="clone", cwd=None, base=()):
        """rc, stderr, a passada das dependências (as fontes, ou None se não houve) e os arquivos que ela levou ao kernel."""
        volta, passadas, unir = os.getcwd(), {}, self.mod.unir

        def espiona(copia, rel, fontes, *a):
            antes = len(self.nucleo.chamadas)
            r = unir(copia, rel, fontes, *a)
            passadas[rel] = ([os.path.join(*f) if isinstance(f, tuple) else f for f in fontes],
                             sorted(n for n, _, _ in self.nucleo.chamadas[antes:]))
            return r
        origem = ("--origem", str(self.origem)) if modo == "clone" else ()
        self.addCleanup(os.chdir, volta)
        os.chdir(cwd or self.principal)
        with mock.patch.dict(os.environ, self.env, clear=True), redirect_stderr(io.StringIO()) as erro, \
                mock.patch.object(self.mod.fcntl, "ioctl", self.nucleo.ioctl), mock.patch.object(self.mod, "unir", espiona), \
                mock.patch.object(self.mod, "stacks", lambda: iter([("falsa", self.spec)])):
            rc = self.mod.main([modo, str(self.wt / nome), "--branch", f"melhoria/{nome.replace('/', '-')}", *origem, "--instalar", *base])
        os.chdir(volta)
        return rc, erro.getvalue(), *passadas.get("web/dm", (None, []))

    def unidos_de(self, copia):
        """Os arquivos das dependências que foram ao kernel com esta cópia como fonte."""
        dm = f"{copia}/web/dm/"
        return sorted(c.removeprefix(dm) for c in self.vieram if c.startswith(dm))

    def test_o_principal_e_a_primeira_fonte_e_o_unido_nele_nao_volta_na_irma(self):
        a = self.irma("a")
        (self.principal / "web" / "dm" / "um.js").write_text("UM\n")  # difere: só ele vai à irmã
        rc, erro, fontes, foram = self.instala()
        self.assertEqual((rc, fontes), (0, [str(self.principal), str(a)]), erro)
        self.assertEqual(foram, ["dois.js", "um.js", "um.js"])
        self.assertIn("união de blocos: 2 arquivos", erro)
        self.assertNotIn("cópia irmã", erro)

    def test_so_o_que_difere_do_principal_vai_a_irma(self):
        a = self.irma("a")
        (self.principal / "web" / "dm" / "um.js").write_text("UM\n")
        self.assertEqual(self.instala()[0], 0)
        self.assertEqual((self.unidos_de(self.principal), self.unidos_de(a)), (["sub/dois.js", "um.js"], ["um.js"]))

    def test_com_o_principal_igual_a_irma_nao_une_nada(self):
        a = self.irma("a")
        rc, erro, fontes, _ = self.instala()
        self.assertEqual((rc, fontes), (0, [str(self.principal), str(a)]), erro)
        self.assertEqual((self.unidos_de(self.principal), self.unidos_de(a)), (["sub/dois.js", "um.js"], []))

    def test_o_principal_sem_as_dependencias_deixa_tudo_para_a_irma(self):
        a = self.irma("a")
        shutil.rmtree(self.principal / "web" / "dm")
        rc, erro, fontes, _ = self.instala()
        self.assertEqual((rc, fontes), (0, [str(self.principal), str(a)]), erro)
        self.assertEqual((self.unidos_de(self.principal), self.unidos_de(a)), ([], ["sub/dois.js", "um.js"]))
        self.assertEqual(erro.split("instalando", 1)[1].count("aviso: "), 1, erro)
        self.assertIn("aviso: união parcial (a fonte ou a cópia não abre): 2 arquivos", erro)

    def test_o_teto_estourado_no_principal_deixa_a_irma_sem_vez(self):
        a, agora = self.irma("a"), [1000.0]
        antes = tfu.foto(a / "web" / "dm")

        def anda():
            agora[0] += 61 if self.nucleo.chamadas[-1][0] != "marca.lock" else 0  # a da árvore não conta
        self.nucleo.depois = anda
        with mock.patch.object(self.mod.time, "monotonic", lambda: agora[0]):
            rc, erro, fontes, foram = self.instala()
        self.assertEqual((rc, fontes, len(foram)), (0, [str(self.principal), str(a)], 1), erro)
        self.assertEqual((len(self.unidos_de(self.principal)), self.unidos_de(a)), (1, []))
        self.assertIn("aviso: união parcial (teto de 60 s): 1 arquivos", erro)
        for copia in (self.wt / "nova", self.principal, a):
            self.assertEqual(tfu.foto(copia / "web" / "dm"), antes, copia)

    def test_a_irma_um_nivel_abaixo_serve_dos_dois_lados_e_dois_niveis_nao(self):
        funda = self.irma("n1/n2/funda", quando=9000)
        for nome, irma in (("n1/a", None), ("n3/b", self.wt / "n1" / "a"), ("c", self.wt / "n3" / "b")):
            with self.subTest(nome):
                rc, erro, fontes, _ = self.instala(nome)
                self.assertEqual((rc, fontes), (0, [str(self.principal), *([str(irma)] if irma else [])]), erro)
                self.assertNotIn(str(funda), fontes)
                self.assertEqual(erro.count(SEM_IRMA), 0 if irma else 1, erro)

    def test_no_projeto_a_irma_e_a_da_pasta_das_copias_dele(self):
        (self.principal / ".forge").mkdir()
        (self.principal / ".forge" / "config.json").write_text("{}")
        self.irma("a")  # a do Forge não serve ao projeto
        self.wt = self.principal / ".forge" / "wt"
        a = self.irma("n26/a")
        for cwd in (self.principal, self.instala("n26/b")[0] or self.wt / "n26" / "b"):  # também de dentro de uma cópia
            with self.subTest(cwd=cwd.name):
                os.utime(a / "web" / "dm", (9e9, 9e9))
                rc, erro, fontes, _ = self.instala(f"n27/{cwd.name}", cwd=cwd)
                self.assertEqual((rc, fontes), (0, [str(self.principal), str(a)]), erro)

    def test_a_worktree_tambem_une_as_dependencias(self):
        a = self.irma("a")
        rc, erro, fontes, foram = self.instala(modo="worktree", base=("--base", "origin/develop"))
        self.assertEqual((rc, fontes, foram), (0, [str(self.principal), str(a)], ["dois.js", "um.js"]), erro)

    def test_vale_a_mais_nova_de_mesmo_lockfile(self):
        self.irma("velha", quando=1000)
        nova = self.irma("do-meio", quando=2000)
        self.irma("outro-lock", lock="lock 2\n", quando=3000)
        self.assertEqual(self.instala()[2], [str(self.principal), str(nova)])

    def estragadas(self):
        """Cada jeito de uma irmã mais nova não servir: nome -> o que faz com a cópia já montada."""
        def por_link(caminho):
            def faz(d):
                shutil.move(d / caminho, self.fora / f"{d.name}-real")
                (d / caminho).symlink_to(self.fora / f"{d.name}-real")
            return faz

        def lock(faz):
            return lambda d: ((d / "web" / "marca.lock").unlink(), faz(d / "web" / "marca.lock"))
        return {"copia-link": lambda d: (shutil.move(d, self.fora / d.name), d.symlink_to(self.fora / d.name)), "sem-git": lambda d: (d / ".git").rmdir(), "pasta-link": por_link("web"),
                "modelo-link": por_link("web/dm"), "sem-modelo": lambda d: shutil.rmtree(d / "web" / "dm"),
                "modelo-arquivo": lambda d: (shutil.rmtree(d / "web" / "dm"), (d / "web" / "dm").write_text("x")),
                "lock-fifo": lock(os.mkfifo), "sem-lock": lock(lambda p: None),
                "lock-link": lock(lambda p: p.symlink_to(self.principal / "web" / "marca.lock")),
                "lock-gigante": lock(lambda p: p.write_bytes(b"lock 1\n" + b"x" * 100))}

    def test_a_irma_trocada_por_link_ou_estragada_nao_serve(self):
        with mock.patch.object(self.mod, "TETO_ARQUIVO", 50):
            for nome, estraga in self.estragadas().items():
                with self.subTest(nome):
                    d = self.irma(nome, quando=9000)
                    estraga(d)
                    rc, erro, fontes, foram = self.instala(f"c-{nome}")
                    self.assertEqual((rc, fontes, foram), (0, [str(self.principal)], ["dois.js", "um.js"]), erro)
                    self.assertEqual(erro.count(SEM_IRMA), 1, erro)
                    shutil.rmtree(self.wt / f"c-{nome}")  # ela também seria irmã
                    boa = self.irma("boa")
                    self.assertEqual(self.instala(f"d-{nome}")[2], [str(self.principal), str(boa)], "a estragada escondeu a boa")
                    for p in self.wt.iterdir():
                        p.unlink() if p.is_symlink() else shutil.rmtree(p)

    def test_as_protegidas_e_a_lixeira_nao_servem_em_nenhum_nivel(self):
        for nome in ("base", "dono-x", "-x", ".lixo"):
            self.irma(nome, quando=9000)
            self.irma(f"n1/{nome}", quando=9000)
            self.irma(f"{nome}-pasta/{nome}", quando=9000)
        for nome in ("dono-y/a", "-y/a"):
            self.irma(nome, quando=9000)
        rc, erro, fontes, _ = self.instala()
        self.assertEqual((rc, fontes), (0, [str(self.principal)]), erro)
        self.assertEqual(erro.count(SEM_IRMA), 1, erro)

    def test_sem_irma_nem_principal_a_copia_nasce_igual(self):
        rc, erro, fontes, _ = self.instala(cwd=self.fora)
        self.assertEqual((rc, fontes), (0, []), erro)
        self.assertEqual(erro.count("aviso: união parcial (sem o repositório principal como fonte)"), 2, erro)  # a árvore e as dependências
        self.assertEqual((self.wt / "nova" / "web" / "dm" / "um.js").read_text(), "um\n")

    def test_a_irma_que_some_ou_vira_link_depois_da_escolha_nao_derruba(self):
        escolher = self.mod.irma_da_uniao
        for nome, troca in (("some", lambda d: None), ("vira-link", lambda d: d.symlink_to(self.fora / "vira-link"))):
            with self.subTest(nome):
                d = self.irma(nome)

                def depois(*a, d=d, troca=troca):
                    achada = escolher(*a)
                    shutil.move(d, self.fora / d.name)
                    troca(d)
                    return achada
                with mock.patch.object(self.mod, "irma_da_uniao", depois):
                    rc, erro, fontes, foram = self.instala(f"c-{nome}")
                self.assertEqual((rc, fontes, foram), (0, [str(self.principal), str(d)], ["dois.js", "um.js"]), erro)
                self.assertIn("aviso: união parcial (a fonte ou a cópia não abre): 2 arquivos", erro)
                shutil.rmtree(self.wt / f"c-{nome}")

    def test_o_tempo_da_escolha_conta_no_teto_da_passada(self):
        for i in range(4):
            self.irma(f"i{i}", lock="lock 2\n")
        self.irma("boa")
        for passo, teto in ((0.0, False), (15.0, True)):  # o relógio anda a cada leitura
            with self.subTest(passo=passo):
                agora = [1000.0]

                def relogio(agora=agora, passo=passo):
                    agora[0] += passo
                    return agora[0]
                with mock.patch.object(self.mod.time, "monotonic", relogio):
                    rc, erro, fontes, _ = self.instala(f"c{int(passo)}")
                self.assertEqual(rc, 0, erro)
                self.assertEqual("aviso: a busca da cópia irmã parou no teto: os blocos das dependências" in erro, teto, erro)
                self.assertEqual(fontes == [str(self.principal)], teto, fontes)
                if teto:  # o começo é o da escolha: a passada já nasce sem tempo
                    self.assertIn("aviso: união parcial (teto de 60 s): 0 arquivos", erro.split("instalando", 1)[1])

    def test_o_relogio_estoura_ja_com_as_irmas_na_mao(self):
        """Muitos lockfiles a ler: o teto vale também na segunda volta, a da comparação."""
        for i in range(3):
            self.irma(f"i{i}", lock="lock 2\n", quando=5000 + i)
        agora, ler = [1000.0], self.mod.ler_teto

        def lento(nome, *a):
            agora[0] += 25 if nome == "marca.lock" else 0
            return ler(nome, *a)
        with mock.patch.object(self.mod.time, "monotonic", lambda: agora[0]), mock.patch.object(self.mod, "ler_teto", lento):
            rc, erro, fontes, _ = self.instala()
        self.assertEqual((rc, fontes), (0, [str(self.principal)]), erro)
        self.assertIn("aviso: a busca da cópia irmã parou no teto", erro)
        self.assertEqual(agora[0], 1075.0)  # a própria e duas irmãs: a terceira não é lida

    def test_o_teto_de_entradas_vale_na_escolha(self):
        for i in range(6):
            (self.wt / f"cheia-{i}").mkdir()
        self.irma("boa")
        rc, erro, fontes, _ = self.instala("a")
        self.assertEqual((rc, len(fontes)), (0, 2), erro)
        with mock.patch.object(self.mod, "TETO_UNIAO_ENTRADAS", 5):
            rc, erro, fontes, _ = self.instala("b")
        self.assertEqual((rc, fontes), (0, [str(self.principal)]), erro)
        self.assertIn("aviso: a busca da cópia irmã parou no teto", erro)

    def test_a_escolha_nao_deixa_fd_aberto(self):
        self.irma("a", lock="lock 2\n")
        self.irma("sem-modelo")
        shutil.rmtree(self.wt / "sem-modelo" / "web")
        antes = sorted(os.listdir("/proc/self/fd"))
        self.assertEqual(self.instala()[0], 0)
        self.assertEqual(sorted(os.listdir("/proc/self/fd")), antes)

    def test_o_lockfile_da_copia_que_nao_se_le_fica_so_com_o_principal(self):
        self.irma("a")
        with mock.patch.object(self.mod, "TETO_ARQUIVO", 3):
            rc, erro, fontes, _ = self.instala()
        self.assertEqual((rc, fontes), (0, [str(self.principal)]), erro)
        self.assertEqual(erro.count(SEM_IRMA), 1, erro)

    def test_a_uniao_vem_depois_dos_comandos_e_antes_da_espera(self):
        self.irma("a")
        vistos = []
        with mock.patch.object(self.mod, "para_espera", lambda pasta, *a: vistos.append((os.path.relpath(pasta, self.wt), self.nucleo.nomes()))):
            rc, erro, _, _ = self.instala()
        self.assertEqual(rc, 0, erro)
        self.assertEqual(vistos, [("nova/web", {"marca.lock", "um.js", "dois.js"})])

    def test_instalacao_que_falha_ou_stack_sem_modelo_nao_une(self):
        self.irma("a")
        for nome, spec, rc in (("falha", {**SPEC, "comandos": [INSTALA, ["false"]]}, 1),
                               ("sem-modelo", {k: v for k, v in SPEC.items() if k != "modelo"}, 0)):
            with self.subTest(nome):
                self.spec = spec
                obtido, erro, fontes, _ = self.instala(nome)
                self.assertEqual((obtido, fontes), (rc, None), erro)
                self.assertNotIn("cópia irmã", erro)

    def test_a_que_veio_do_modelo_nao_passa(self):
        self.irma("a")
        with mock.patch.object(self.mod, "do_modelo", lambda *a: (True, "0" * 64, {})):
            rc, erro, fontes, _ = self.instala()
        self.assertEqual((rc, fontes), (0, None), erro)

    def test_falha_da_uniao_nao_muda_a_saida(self):
        self.irma("a")
        for erro_do_kernel in (errno.EOPNOTSUPP, errno.ENOSPC, errno.EXDEV):
            with self.subTest(errno.errorcode[erro_do_kernel]):
                self.nucleo.falhas = {n: ("status", erro_do_kernel) for n in ("um.js", "dois.js")}
                rc, erro, _, _ = self.instala(f"c{erro_do_kernel}")
                self.assertEqual(rc, 0, erro)
                self.assertIn("aviso: união parcial", erro)
                self.assertEqual((self.wt / f"c{erro_do_kernel}" / "web" / "dm" / "um.js").read_text(), "um\n")

    def test_u8_a_uniao_com_irma_adulterada_nao_da_confianca(self):
        """A irmã mudou um arquivo, ganhou outro e tem a marca do modelo: a cópia roda a instalação dela, fica com o conteúdo dela, sem
        a marca, e a espera segue o caminho de hoje, com a mesma chave que sairia sem a irmã."""
        esperas = []
        with mock.patch.object(self.mod, "para_espera", lambda *a: esperas.append(a)):
            self.assertEqual(self.instala("sozinha")[0], 0)
            sem_irma = tfu.foto(self.wt / "sozinha" / "web" / "dm")
            shutil.rmtree(self.wt / "sozinha")
            dm = self.irma("a") / "web" / "dm"
            (dm / "um.js").write_text("MAU\n"[:3])
            (dm / "a-mais.js").write_text("mau\n")
            (dm / ".forge-deps").write_text("0" * 64)
            antes = tfu.foto(dm)
            rc, erro, fontes, _ = self.instala()
        self.assertEqual((rc, len(fontes)), (0, 2), erro)
        nova = self.wt / "nova"
        self.assertEqual((nova / "rodou").read_text(), "x\n", "a instalação própria não rodou")
        self.assertEqual((tfu.foto(nova / "web" / "dm"), tfu.foto(dm)), (sem_irma, antes))
        self.assertFalse(os.path.lexists(nova / "web" / "dm" / ".forge-deps"))
        self.assertEqual([e[1:] for e in esperas[1:]], [e[1:] for e in esperas[:1]])
        self.assertNotIn("veio do modelo", erro)

    def test_com_o_ioctl_de_verdade_o_conteudo_e_o_da_instalacao(self):
        dm = self.irma("a") / "web" / "dm"
        antes = tfu.foto(dm)
        self.nucleo.ioctl = self.mod.fcntl.ioctl
        rc, erro, fontes, _ = self.instala()
        self.assertEqual((rc, len(fontes)), (0, 2), erro)
        self.assertEqual((tfu.foto(self.wt / "nova" / "web" / "dm"), tfu.foto(dm)), (antes, antes))
        self.assertRegex(erro.split("instalando", 1)[1], r"união (de blocos: 2|parcial \(sem suporte a dividir blocos\): 0) arquivos")


if __name__ == "__main__":
    unittest.main()
