"""bin/forge-copia clone: os arquivos iguais aos do repositório principal dividem os blocos com eles (COPIA-UNE-ARVORE, v049 E1.4189).
Uma classe por defesa (U1 a U7). O `ioctl` é falso: o CI não tem sistema de arquivos que una blocos, e a prova do kernel é a rodada
real colada no PR. A prova de conteúdo é o sha256 de cada arquivo, antes e depois, em toda passada; nunca o `git status` (U3)."""
import errno
import hashlib
import io
import os
import shutil
import stat
import struct
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from importlib.machinery import SourceFileLoader
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_forge_copia  # noqa: E402  (pelo módulo: a classe importada pelo nome rodaria aqui de novo)

COBRE = ("bin/forge-copia",)
FIDEDUPERANGE = 0xC0189436  # include/uapi/linux/fs.h: _IOWR(0x94, 54, struct file_dedupe_range); só ela compara antes de unir
FORMA = "=QQHHIqQQiI"  # file_dedupe_range e um file_dedupe_range_info
MIB = 1 << 20


class Nucleo:
    """O kernel de mentira: compara os trechos e responde como o FIDEDUPERANGE; qualquer outro pedido copia a fonte por cima, como o
    FICLONERANGE. `falhas`: nome do arquivo -> (por onde o erro chega, errno); `depois`: roda no fim de cada chamada."""
    def __init__(self):
        self.chamadas, self.falhas, self.depois = [], {}, lambda: None

    def ioctl(self, fonte, pedido, faixa):
        desl, tam, quantos, _, _, destino, desl_destino, *_ = struct.unpack(FORMA, faixa)
        nome = os.path.basename(os.readlink(f"/proc/self/fd/{destino}"))
        self.chamadas.append((nome, desl, tam))
        assert (quantos, desl_destino) == (1, desl), "um destino só, no mesmo lugar do arquivo"
        via, erro = self.falhas.get(nome, (None, 0))
        if via == "exceção":
            raise OSError(erro, os.strerror(erro))
        dados = os.pread(fonte, tam, desl)
        if pedido != FIDEDUPERANGE:
            Path(f"/proc/self/fd/{destino}").write_bytes(dados)
        igual = dados == os.pread(destino, tam, desl)
        status = -erro if via == "status" else int(not igual)
        struct.pack_into("=Qi", faixa, 40, 0 if status else len(dados), status)
        self.depois()
        return 0

    def nomes(self):
        return {n for n, _, _ in self.chamadas}


def modulo():
    return SourceFileLoader("forge_copia_unir", str(test_forge_copia.BIN)).load_module()


def foto(pasta):
    """O sha256 de todo arquivo comum da pasta, sem seguir link nem abrir FIFO."""
    return {str(p.relative_to(pasta)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(pasta.rglob("*")) if stat.S_ISREG(p.lstat().st_mode)}


class BaseUnir(unittest.TestCase):
    mais_fontes = ()  # E1.4194: o nome das pastas que vêm depois da `fonte`

    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name).resolve()
        self.copia, self.fonte, self.fora = (self.t / n for n in ("copia", "fonte", "fora"))
        for p in (self.copia, self.fonte, self.fora):
            p.mkdir()
        self.mod, self.nucleo, self.abertos = modulo(), Nucleo(), []
        self.nos_dois("controle.txt", b"controle" * 100)  # sem ele, "nada foi unido" passaria com a passada desligada

    def grava(self, lado, rel, dados):
        arq = lado / rel
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_bytes(dados)
        return arq

    def nos_dois(self, rel, dados=b"igual"):
        return self.grava(self.copia, rel, dados), self.grava(self.fonte, rel, dados)

    def unir(self, fontes=None):
        """A passada: o stderr. Confere sempre o sha256 dos dois lados e que nenhum fd ficou aberto."""
        antes, fds, abrir = (foto(self.copia), foto(self.fonte)), sorted(os.listdir("/proc/self/fd")), os.open

        def anota(caminho, opcoes, *a, **k):
            fd = abrir(caminho, opcoes, *a, **k)
            self.abertos.append((os.readlink(f"/proc/self/fd/{fd}"), opcoes))
            return fd
        with redirect_stderr(io.StringIO()) as erro, mock.patch.object(self.mod.fcntl, "ioctl", self.nucleo.ioctl), \
                mock.patch.object(os, "open", anota):
            self.assertIsNone(self.mod.unir(str(self.copia), ".", self.fontes() if fontes is None else fontes))
        self.assertEqual((foto(self.copia), foto(self.fonte)), antes, "a união mudou o conteúdo de um arquivo")
        self.assertEqual(sorted(os.listdir("/proc/self/fd")), fds, "a união deixou fd aberto")
        self.assertEqual(erro.getvalue().count("\n"), 1, erro.getvalue())
        return erro.getvalue()

    def fontes(self):
        return [str(self.fonte), *(str(self.t / n) for n in self.mais_fontes)]

    def abriu(self, pedaco):
        return [c for c, _ in self.abertos if pedaco in c]


class Une(BaseUnir):
    def test_os_iguais_sao_unidos_em_todo_nivel_e_a_linha_conta(self):
        self.nos_dois("a/b/fundo.py", b"x" * MIB)
        saida = self.unir()
        self.assertEqual(self.nucleo.nomes(), {"controle.txt", "fundo.py"})
        self.assertRegex(saida, r"^forge-copia: união de blocos: 2 arquivos, 1\.0 MB iguais, \d+\.\d s\n$")

    def test_o_que_falta_na_fonte_o_vazio_e_o_de_outro_tamanho_nao_sao_abertos_nem_viram_aviso(self):
        self.grava(self.copia, "novo.py", b"n")
        self.grava(self.copia, "pasta-nova/x.py", b"n")
        self.nos_dois("vazio.py", b"")
        self.grava(self.copia, "maior.py", b"12")
        self.grava(self.fonte, "maior.py", b"1")
        saida = self.unir()
        self.assertEqual(self.nucleo.nomes(), {"controle.txt"})
        for nome in ("novo.py", "pasta-nova", "vazio.py", "maior.py"):
            self.assertEqual(self.abriu(nome), [], nome)
        self.assertNotIn("aviso", saida)

    def test_o_arquivo_grande_vai_em_trechos_de_16_mib(self):
        self.nos_dois("grande.bin", b"g" * (33 * MIB))
        self.unir()
        self.assertEqual([c for c in self.nucleo.chamadas if c[0] == "grande.bin"],
                         [("grande.bin", 0, 16 * MIB), ("grande.bin", 16 * MIB, 16 * MIB), ("grande.bin", 32 * MIB, MIB)])


class U1SemLink(BaseUnir):
    def unido_sem(self, *nomes):
        saida = self.unir()
        self.assertEqual(self.nucleo.nomes(), {"controle.txt"})
        self.assertEqual(self.abriu(str(self.fora)), [])
        for nome in nomes:
            self.assertEqual(self.abriu(nome), [], nome)
        return saida

    def test_link_no_arquivo_em_cada_lado(self):
        alvo = self.grava(self.fora, "alvo", b"igual")
        for lado in (self.copia, self.fonte):
            with self.subTest(lado=lado.name):
                self.nucleo.chamadas.clear()
                (lado / "x.py").unlink(missing_ok=True)
                for outro in {self.copia, self.fonte} - {lado}:
                    (outro / "x.py").unlink(missing_ok=True)
                    self.grava(outro, "x.py", b"igual")
                (lado / "x.py").symlink_to(alvo)
                self.unido_sem("x.py")

    def test_link_na_pasta_do_meio_em_cada_lado(self):
        self.grava(self.fora, "x.py", b"igual")
        self.grava(self.copia, "p/x.py", b"igual")
        (self.fonte / "p").symlink_to(self.fora)
        self.grava(self.fonte, "q/x.py", b"igual")
        (self.copia / "q").symlink_to(self.fora)
        self.assertNotIn("aviso", self.unido_sem("x.py"))  # o link do repositório é comum: não é arquivo pulado

    def test_link_do_tamanho_do_arquivo_nao_e_aberto(self):
        """O lstat do link dá o tamanho do texto do alvo: com ele igual ao do arquivo, só o tipo segura."""
        alvo = self.grava(self.fora, "alvo", b"igual")
        for nome, com_link, sem in (("elo-1", self.copia, self.fonte), ("elo-2", self.fonte, self.copia)):
            (com_link / nome).symlink_to(alvo)
            self.grava(sem, nome, b"x" * len(str(alvo)))
        self.assertNotIn("aviso", self.unido_sem("elo"))

    def test_fifo_em_cada_lado_nao_trava(self):
        for lado, outro, nome in ((self.copia, self.fonte, "cano-1"), (self.fonte, self.copia, "cano-2")):
            os.mkfifo(lado / nome)
            self.grava(outro, nome, b"igual")
        self.unido_sem("cano")

    def troca_depois_do_lstat(self, nome, trocar):
        """O agente troca `nome` na fonte entre o lstat e o open: o os.stat do programa, com a troca logo depois da segunda leitura."""
        ler, vezes = os.stat, []

        def espiona(caminho, *a, **k):
            s = ler(caminho, *a, **k)
            if caminho == nome:
                vezes.append(1)
                if len(vezes) == 2:
                    trocar()
            return s
        return mock.patch.object(os, "stat", espiona)

    def test_arquivo_trocado_por_link_entre_a_conferencia_e_a_abertura(self):
        alvo = self.grava(self.fora, "alvo", b"igual")
        _, x = self.nos_dois("x.py")

        def trocar():
            x.unlink()
            x.symlink_to(alvo)
        antes = foto(self.fora)
        with self.troca_depois_do_lstat("x.py", trocar), self.assertRaisesRegex(AssertionError, "mudou o conteúdo"):
            self.unir()  # a foto da fonte difere pela troca do próprio teste; o que importa vem abaixo
        self.assertEqual(self.abriu(str(self.fora)), [])
        self.assertEqual(self.nucleo.nomes(), {"controle.txt"})
        self.assertEqual(foto(self.fora), antes)

    def test_pasta_trocada_por_link_entre_a_conferencia_e_a_abertura(self):
        self.grava(self.fora, "x.py", b"igual")
        self.nos_dois("p/x.py")

        def trocar():
            (self.fonte / "p").rename(self.t / "p-velha")
            (self.fonte / "p").symlink_to(self.fora)
        with self.troca_depois_do_lstat("p", trocar), self.assertRaisesRegex(AssertionError, "mudou o conteúdo"):
            self.unir()
        self.assertEqual(self.abriu(str(self.fora)), [])
        self.assertEqual(self.nucleo.nomes(), {"controle.txt"})

    def test_arquivo_de_outra_montagem_e_pulado_sem_abrir(self):
        _, x = self.nos_dois("x.py")
        ler, ino = os.stat, x.stat().st_ino

        def outra(caminho, *a, **k):
            s = ler(caminho, *a, **k)
            return os.stat_result((*s[:2], s.st_dev + 1, *s[3:])) if s.st_ino == ino else s
        with mock.patch.object(os, "stat", outra):
            saida = self.unido_sem("x.py")
        self.assertIn("aviso: união parcial (1 pulados)", saida)


class U2SoComparando(BaseUnir):
    def test_um_byte_trocado_na_fonte_deixa_a_copia_como_esta(self):
        self.grava(self.copia, "x.py", b"a" * 5000)
        self.grava(self.fonte, "x.py", b"a" * 4999 + b"b")
        saida = self.unir()  # a foto dos dois lados, dentro do unir(), é a prova
        self.assertIn("x.py", self.nucleo.nomes())
        self.assertIn("união de blocos: 1 arquivos", saida)

    def test_so_o_pedido_que_compara_com_a_copia_como_destino(self):
        pedidos, destinos, ioctl = [], [], self.nucleo.ioctl

        def espiona(fonte, pedido, faixa):
            pedidos.append(pedido)
            destinos.append((os.readlink(f"/proc/self/fd/{fonte}"), os.readlink(f"/proc/self/fd/{struct.unpack(FORMA, faixa)[5]}")))
            return ioctl(fonte, pedido, faixa)
        self.nucleo.ioctl = espiona
        self.unir()
        self.assertEqual(pedidos, [FIDEDUPERANGE])
        self.assertEqual(destinos, [(str(self.fonte / "controle.txt"), str(self.copia / "controle.txt"))])


class U3Sha256(BaseUnir):
    def test_kernel_que_troca_bytes_e_restaura_o_mtime_reprova(self):
        x, _ = self.nos_dois("x.py", b"a" * 100)
        s = x.stat()

        def estraga():
            x.write_bytes(b"b" * 100)
            os.utime(x, ns=(s.st_atime_ns, s.st_mtime_ns))
        self.nucleo.depois = estraga
        with self.assertRaisesRegex(AssertionError, "mudou o conteúdo"):
            self.unir()
        d = x.stat()
        self.assertEqual((d.st_mtime_ns, d.st_size, d.st_ino), (s.st_mtime_ns, s.st_size, s.st_ino), "só o sha256 vê a troca")


class U4SoLeitura(BaseUnir):
    def test_arquivo_0444_e_unido_e_nada_abre_para_escrita(self):
        for arq in self.nos_dois("leitura.py"):
            arq.chmod(0o444)
        self.unir()
        self.assertEqual(self.nucleo.nomes(), {"controle.txt", "leitura.py"})
        self.assertGreaterEqual(len(self.abertos), 6)  # as duas pastas e os dois lados dos dois arquivos
        for caminho, opcoes in self.abertos:
            self.assertEqual(opcoes & (os.O_ACCMODE | os.O_TRUNC | os.O_CREAT | os.O_APPEND), os.O_RDONLY, caminho)


class U5Fontes(BaseUnir):
    def test_git_env_e_lixo_nunca_sao_abertos_em_nenhum_nivel(self):
        proibidos = (".git", ".env", ".env.example", ".env.local", ".lixo")
        for nome in proibidos:
            self.nos_dois(f"{nome}/x" if nome in (".git", ".lixo") else nome)
            self.nos_dois(f"sub/{nome}")
        self.nos_dois("sub/ambiente.env")
        self.unir()
        self.assertEqual(self.nucleo.nomes(), {"controle.txt", "ambiente.env"})
        self.assertEqual([c for c, _ in self.abertos if os.path.basename(c) in proibidos], [])


class U6Tetos(BaseUnir):
    def setUp(self):
        super().setUp()
        self.agora = 1000.0
        p = mock.patch.object(self.mod.time, "monotonic", lambda: self.agora)
        p.start()
        self.addCleanup(p.stop)

    def passa(self, segundos):
        def anda():
            self.agora += segundos
        self.nucleo.depois = anda

    def test_o_relogio_estoura_entre_dois_arquivos(self):
        for i in range(5):
            self.nos_dois(f"{i}.py")
        self.passa(25)
        saida = self.unir()
        self.assertEqual(len(self.nucleo.chamadas), 3)  # 25, 50 e 75 s: a quarta não sai
        self.assertIn("aviso: união parcial (teto de 60 s): 3 arquivos", saida)

    def test_o_relogio_estoura_no_meio_de_um_arquivo(self):
        (self.copia / "controle.txt").unlink()
        self.nos_dois("grande.bin", b"g" * (48 * MIB))
        self.passa(61)
        saida = self.unir()
        self.assertEqual(self.nucleo.chamadas, [("grande.bin", 0, 16 * MIB)])
        self.assertIn("aviso: união parcial (teto de 60 s): 0 arquivos, 16.0 MB iguais", saida)

    def test_o_relogio_estoura_entre_as_pastas_sem_nada_a_unir(self):
        """Arquivo que difere no tamanho não chega ao kernel: o relógio tem de valer também fora dele."""
        (self.copia / "controle.txt").unlink()
        for i in range(3):
            self.grava(self.copia, f"{i}.py", b"12")
            self.grava(self.fonte, f"{i}.py", b"1")
        ler = os.stat

        def lento(caminho, *a, **k):
            self.agora += 20
            return ler(caminho, *a, **k)
        with mock.patch.object(os, "stat", lento):
            self.assertIn("aviso: união parcial (teto de 60 s): 0 arquivos", self.unir())

    def test_dentro_do_teto_a_passada_termina(self):
        self.nos_dois("x.py")
        self.passa(29)
        self.assertIn("união de blocos: 2 arquivos, 0.0 MB iguais, 58.0 s", self.unir())

    def test_o_teto_de_entradas_conta_tudo_o_que_foi_visto(self):
        self.assertEqual(self.mod.TETO_UNIAO_ENTRADAS, 200_000)
        for i in range(6):
            self.grava(self.copia, f"so-na-copia-{i}", b"x")
        with mock.patch.object(self.mod, "TETO_UNIAO_ENTRADAS", 7):  # o controle e os seis: cabe
            self.assertNotIn("aviso", self.unir())
        with mock.patch.object(self.mod, "TETO_UNIAO_ENTRADAS", 6):
            self.assertIn("aviso: união parcial (teto de 6 entradas)", self.unir())


class U7FalhaNaoDerruba(BaseUnir):
    def test_erro_num_arquivo_pula_so_ele(self):
        for via in ("exceção", "status"):
            for erro in (errno.ENOENT, errno.EACCES, errno.ENOSPC, errno.EINVAL):
                with self.subTest(via=via, erro=errno.errorcode[erro]):
                    self.nucleo.chamadas.clear()
                    self.nos_dois("ruim.py")
                    self.nucleo.falhas = {"ruim.py": (via, erro)}
                    saida = self.unir()
                    self.assertEqual(self.nucleo.nomes(), {"controle.txt", "ruim.py"})
                    self.assertIn("aviso: união parcial (1 pulados): 1 arquivos", saida)
                    self.assertNotIn("ruim.py", saida)

    def test_sistema_sem_suporte_encerra_na_primeira_chamada(self):
        for i in range(4):
            self.nos_dois(f"{i}.py")
        todos = [p.name for p in self.copia.iterdir()]
        for via in ("exceção", "status"):
            for erro in (errno.EOPNOTSUPP, errno.ENOTTY, errno.EXDEV):
                with self.subTest(via=via, erro=errno.errorcode[erro]):
                    self.nucleo.chamadas.clear()
                    self.nucleo.falhas = dict.fromkeys(todos, (via, erro))
                    saida = self.unir()
                    self.assertEqual(len(self.nucleo.chamadas), 1)
                    self.assertIn("aviso: união parcial (sem suporte a dividir blocos): 0 arquivos", saida)

    def test_arquivo_ou_pasta_que_nao_abre_e_pulado_sem_deixar_fd(self):
        self.nos_dois("x.py")
        self.nos_dois("p/y.py")
        abrir = os.open
        for lado in (self.copia, self.fonte):
            with self.subTest(lado=lado.name):
                self.nucleo.chamadas.clear()

                def nega(caminho, opcoes, *a, lado=lado, **k):
                    onde = os.readlink(f"/proc/self/fd/{k['dir_fd']}") if k.get("dir_fd") is not None else ""
                    if onde == str(lado) and caminho in ("x.py", "p"):
                        raise PermissionError(errno.EACCES, "negado")
                    return abrir(caminho, opcoes, *a, **k)
                with mock.patch.object(os, "open", nega):
                    saida = self.unir()
                self.assertEqual(self.nucleo.nomes(), {"controle.txt"})
                self.assertIn("aviso: união parcial (2 pulados)", saida)

    def test_pasta_que_abre_e_nao_lista_e_pulada_sem_deixar_fd(self):
        self.nos_dois("p/y.py")
        listar = os.listdir

        def nega(onde="."):
            if isinstance(onde, int) and os.readlink(f"/proc/self/fd/{onde}").endswith("/p"):
                raise OSError(errno.EIO, "disco")
            return listar(onde)
        with mock.patch.object(os, "listdir", nega):
            self.assertIn("aviso: união parcial (1 pulados)", self.unir())
        self.assertEqual(self.nucleo.nomes(), {"controle.txt"})

    def test_kernel_que_une_zero_bytes_nao_prende_a_passada(self):
        ioctl = self.nucleo.ioctl

        def zero(fonte, pedido, faixa):
            ioctl(fonte, pedido, faixa)
            struct.pack_into("=Qi", faixa, 40, 0, 0)
            self.assertLess(len(self.nucleo.chamadas), 5, "laço sem fim")
        self.nucleo.ioctl = zero
        self.assertIn("0 arquivos", self.unir())

    def test_teto_e_pulado_na_mesma_linha(self):
        self.nos_dois("ruim.py")
        self.nucleo.falhas = {"ruim.py": ("status", errno.EACCES), "controle.txt": ("status", errno.EACCES)}
        with mock.patch.object(self.mod, "TETO_UNIAO_ENTRADAS", 1):
            self.assertIn("aviso: união parcial (teto de 1 entradas; 1 pulados): 0 arquivos", self.unir())

    def test_sem_fonte_ou_com_fonte_que_sumiu_so_avisa(self):
        self.assertIn("aviso: união parcial (sem o repositório principal como fonte): 0 arquivos", self.unir([]))
        self.assertIn("aviso: união parcial (a fonte ou a cópia não abre): 0 arquivos", self.unir([str(self.t / "nada")]))
        self.assertEqual(self.nucleo.chamadas, [])


class ComPrincipalDepois:
    """E1.4194: a cópia `base` é a primeira fonte. Cada defesa roda de novo com ela na frente e o principal, sem nenhum dos arquivos,
    atrás: o que a defesa segura na fonte única, segura na `base`."""
    mais_fontes = ("principal",)

    def setUp(self):
        super().setUp()
        (self.t / "principal").mkdir()


class UneNaBase(ComPrincipalDepois, Une):
    pass


class U1NaBase(ComPrincipalDepois, U1SemLink):
    pass


class U2NaBase(ComPrincipalDepois, U2SoComparando):
    pass


class U3NaBase(ComPrincipalDepois, U3Sha256):
    pass


class U4NaBase(ComPrincipalDepois, U4SoLeitura):
    pass


class U5NaBase(ComPrincipalDepois, U5Fontes):
    pass


class U6NaBase(ComPrincipalDepois, U6Tetos):
    def test_o_teto_de_entradas_conta_tudo_o_que_foi_visto(self):
        """O teto é da passada, não de cada fonte: as sete entradas da cópia contam nas duas."""
        for i in range(6):
            self.grava(self.copia, f"so-na-copia-{i}", b"x")
        with mock.patch.object(self.mod, "TETO_UNIAO_ENTRADAS", 14):
            self.assertNotIn("aviso", self.unir())
        with mock.patch.object(self.mod, "TETO_UNIAO_ENTRADAS", 13):
            self.assertIn("aviso: união parcial (teto de 13 entradas): 1 arquivos", self.unir())

    def test_o_relogio_e_um_so_para_as_duas_fontes(self):
        for i in range(4):
            self.grava(self.copia, f"{i}.py", b"novo")
            self.grava(self.fonte, f"{i}.py", b"velh")
            self.grava(self.t / "principal", f"{i}.py", b"novo")
        self.passa(13)
        saida = self.unir()
        self.assertEqual(len(self.nucleo.chamadas), 5)  # a base gasta os 65 s; o principal já não começa
        self.assertIn("aviso: união parcial (teto de 60 s): 1 arquivos", saida)


class U7NaBase(ComPrincipalDepois, U7FalhaNaoDerruba):
    pass


class DuasFontes(ComPrincipalDepois, BaseUnir):
    """E1.4194: o que a `base` uniu por inteiro não volta; só o que faltou vai ao principal."""
    def setUp(self):
        super().setUp()
        self.principal = self.t / "principal"
        self.grava(self.principal, "controle.txt", b"controle" * 100)

    def test_o_unido_na_base_nao_volta_e_so_o_que_faltou_vai_ao_principal(self):
        for rel in ("mudou.py", "p/so-no-principal.py"):
            self.grava(self.copia, rel, b"novo")
            self.grava(self.principal, rel, b"novo")
        self.grava(self.fonte, "mudou.py", b"velh")
        saida = self.unir()
        self.assertEqual(sorted(n for n, _, _ in self.nucleo.chamadas), ["controle.txt", "mudou.py", "mudou.py", "so-no-principal.py"])
        self.assertEqual(self.abriu(str(self.principal / "controle.txt")), [])
        self.assertIn("união de blocos: 3 arquivos", saida)

    def test_o_que_falhou_ou_uniu_so_o_comeco_na_base_vai_ao_principal(self):
        self.grava(self.copia, "grande.bin", b"g" * (17 * MIB))
        self.grava(self.fonte, "grande.bin", b"g" * (16 * MIB) + b"x" * MIB)
        self.grava(self.principal, "grande.bin", b"g" * (17 * MIB))
        listar = os.listdir

        def so_na_base():  # a falha acaba na chamada do próprio arquivo: a de outro, lido antes, não a limpa
            if self.nucleo.chamadas[-1][0] == "controle.txt":
                self.nucleo.falhas.clear()
        self.nucleo.depois = so_na_base
        for ao_contrario in (False, True):  # o sistema de arquivos não promete a ordem do os.listdir
            with self.subTest(ao_contrario=ao_contrario):
                self.nucleo.chamadas.clear()
                self.nucleo.falhas = {"controle.txt": ("status", errno.EACCES)}
                with mock.patch.object(os, "listdir", lambda *a, r=ao_contrario: sorted(listar(*a), reverse=r)):
                    self.unir()
                self.assertEqual(self.nucleo.chamadas[0][0], "grande.bin" if ao_contrario else "controle.txt")
                self.assertEqual([c for c in self.nucleo.chamadas if c[0] == "grande.bin"],
                                 [("grande.bin", 0, 16 * MIB), ("grande.bin", 16 * MIB, MIB)] * 2)
                self.assertEqual(sum(c[0] == "controle.txt" for c in self.nucleo.chamadas), 2)

    def test_base_que_sumiu_ou_virou_link_nao_derruba_a_passada_nem_perde_o_aviso(self):
        self.grava(self.fora, "controle.txt", b"controle" * 100)
        elo = self.t / "elo"
        elo.symlink_to(self.fora)
        for base in (self.t / "nada", elo):
            with self.subTest(base=base.name):
                self.nucleo.chamadas.clear()
                saida = self.unir([str(base), str(self.principal)])
                self.assertEqual(self.nucleo.nomes(), {"controle.txt"})
                self.assertIn("aviso: união parcial (a fonte ou a cópia não abre): 1 arquivos", saida)
                self.assertEqual(self.abriu(str(self.fora)), [])

    def test_base_em_sistema_sem_suporte_nao_impede_o_principal(self):
        self.nucleo.falhas = {"controle.txt": ("exceção", errno.EXDEV)}
        ioctl = self.nucleo.ioctl

        def so_a_base(fonte, pedido, faixa):
            try:
                return ioctl(fonte, pedido, faixa)
            finally:
                self.nucleo.falhas.clear()
        self.nucleo.ioctl = so_a_base
        self.assertIn("aviso: união parcial (sem suporte a dividir blocos): 1 arquivos", self.unir())


class NoClone(test_forge_copia.Base):
    """O `clone` inteiro, no processo e com o ioctl falso: quem é a fonte, a hora da união e o código de saída."""
    def setUp(self):
        super().setUp()
        self.nucleo, self.mod = Nucleo(), modulo()
        (self.origem / "a.py").write_bytes(b"conteudo\n")
        self.git(self.origem, "add", "a.py")
        self.git(self.origem, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "a")
        self.git(self.origem, "update-ref", "refs/remotes/origin/develop", "HEAD")
        self.principal = self.fora / "principal"
        self.git(self.fora, "clone", "-q", str(self.origem), str(self.principal))
        self.destino = self.pasta / "wt" / "c"

    def clona(self, cwd, *a, modo="clone", destino=None):
        destino = destino or self.destino
        volta = os.getcwd()
        self.addCleanup(os.chdir, volta)
        os.chdir(cwd)
        origem = ("--origem", str(self.origem)) if modo == "clone" else ()
        fontes, unir = [], self.mod.unir

        def espiona(copia, rel, de):
            fontes.append((copia, rel, de))
            return unir(copia, rel, de)
        with mock.patch.dict(os.environ, self.env, clear=True), redirect_stderr(io.StringIO()) as erro, \
                mock.patch.object(self.mod.fcntl, "ioctl", self.nucleo.ioctl), mock.patch.object(self.mod, "unir", espiona):
            rc = self.mod.main([modo, str(destino), "--branch", "melhoria/x", *origem, *a])
        os.chdir(volta)
        return rc, erro.getvalue(), fontes

    def test_no_forge_a_fonte_e_o_principal_nunca_o_origem_e_a_uniao_vem_depois_do_criei(self):
        rc, erro, fontes = self.clona(self.principal)
        self.assertEqual((rc, fontes), (0, [(str(self.destino), ".", [str(self.principal)])]), erro)
        self.assertEqual(self.nucleo.nomes(), {"a.py"})
        self.assertLess(erro.index("forge-copia: criei"), erro.index("forge-copia: união de blocos: 1 arquivos"))
        self.assertEqual((self.destino / "a.py").read_bytes(), b"conteudo\n")

    def test_no_projeto_a_fonte_e_a_raiz_dele_tambem_de_dentro_de_uma_copia(self):
        (self.principal / ".forge").mkdir()
        (self.principal / ".forge" / "config.json").write_text("{}")
        for cwd, nome in ((self.principal, "a"), (self.principal / ".forge" / "wt" / "a", "b")):
            with self.subTest(cwd=cwd.name):
                rc, erro, fontes = self.clona(cwd, destino=self.principal / ".forge" / "wt" / nome)
                self.assertEqual((rc, [f[2] for f in fontes]), (0, [[str(self.principal)]]), erro)

    def test_sem_principal_a_copia_nasce_igual_e_so_avisa(self):
        for cwd, nome in ((self.origem, "da-pasta-das-copias"), (self.fora, "fora-de-git")):
            with self.subTest(nome):
                rc, erro, fontes = self.clona(cwd, destino=self.pasta / "wt" / nome)
                self.assertEqual((rc, [f[2] for f in fontes]), (0, [[]]), erro)
                self.assertIn("aviso: união parcial (sem o repositório principal como fonte)", erro)
                self.assertTrue((self.pasta / "wt" / nome / "a.py").exists())

    def cria_base(self, pasta):
        self.git(self.fora, "clone", "-q", str(self.origem), str(pasta / "base"))
        return pasta / "base"

    def test_a_base_e_a_primeira_fonte_e_o_arquivo_unido_nela_nao_volta(self):
        base = self.cria_base(self.pasta / "wt")
        for cwd, nome, resto in ((self.principal, "c", [str(self.principal)]), (base, "d", [])):  # de dentro da base, só ela
            with self.subTest(cwd=cwd.name):
                self.nucleo.chamadas.clear()
                rc, erro, fontes = self.clona(cwd, destino=self.pasta / "wt" / nome)
                self.assertEqual((rc, [f[2] for f in fontes]), (0, [[str(base), *resto]]), erro)
                self.assertEqual([n for n, _, _ in self.nucleo.chamadas], ["a.py"])
                self.assertIn("união de blocos: 1 arquivos", erro)
                self.assertNotIn("cópia `base`", erro)

    def test_no_projeto_a_base_e_a_da_pasta_das_copias_dele(self):
        (self.principal / ".forge").mkdir()
        (self.principal / ".forge" / "config.json").write_text("{}")
        self.cria_base(self.pasta / "wt")  # a do Forge não serve ao projeto
        base = self.cria_base(self.principal / ".forge" / "wt")
        rc, erro, fontes = self.clona(self.principal, destino=self.principal / ".forge" / "wt" / "n" / "a")
        self.assertEqual((rc, [f[2] for f in fontes]), (0, [[str(base), str(self.principal)]]), erro)

    def test_base_ausente_link_ou_estragada_segue_so_com_o_principal_e_uma_linha(self):
        base, real = self.pasta / "wt" / "base", self.cria_base(self.fora)
        base.parent.mkdir(parents=True, exist_ok=True)

        def sem_git():
            base.mkdir()
            (base / "a.py").write_bytes(b"conteudo\n")

        def git_por_link():
            sem_git()
            (base / ".git").symlink_to(real / ".git")
        sem_git_dela = "aviso: a cópia `base` está sem um .git que seja pasta dela"
        for nome, faz, motivo in (("ausente", lambda: None, "sem a cópia `base`"), ("link", lambda: base.symlink_to(real), "aviso: a cópia `base` é um link"),
                                  ("arquivo", lambda: base.write_text("x"), sem_git_dela),
                                  ("fifo", lambda: os.mkfifo(base), sem_git_dela),
                                  ("sem-git", sem_git, sem_git_dela), ("git-por-link", git_por_link, sem_git_dela)):
            with self.subTest(nome):
                faz()
                rc, erro, fontes = self.clona(self.principal, destino=self.pasta / "wt" / nome)
                self.assertEqual((rc, [f[2] for f in fontes]), (0, [[str(self.principal)]]), erro)
                self.assertEqual(erro.count(f"forge-copia: {motivo}: os blocos vêm só do repositório principal\n"), 1, erro)
                self.assertIn("união de blocos: 1 arquivos", erro)
                if base.is_dir() and not base.is_symlink():
                    shutil.rmtree(base)
                else:
                    base.unlink(missing_ok=True)

    def test_a_base_recem_criada_nao_e_fonte_dela_mesma(self):
        rc, erro, fontes = self.clona(self.principal, destino=self.pasta / "wt" / "base")
        self.assertEqual((rc, [f[2] for f in fontes]), (0, [[str(self.principal)]]), erro)
        self.assertIn("forge-copia: a cópia nova é a própria `base`: ", erro)

    def test_com_o_ioctl_de_verdade_a_copia_sai_inteira_em_qualquer_sistema_de_arquivos(self):
        r = self.copia("clone", str(self.destino), "--branch", "melhoria/x", "--origem", str(self.origem), cwd=self.principal)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertRegex(r.stderr, r"união (de blocos: 1|parcial \(sem suporte a dividir blocos\): 0) arquivos")
        self.assertEqual((self.destino / "a.py").read_bytes(), b"conteudo\n")

    def test_falha_da_uniao_nao_muda_a_saida_nem_a_copia(self):
        self.nucleo.falhas = {"a.py": ("status", errno.EOPNOTSUPP)}
        rc, erro, _ = self.clona(self.principal)
        self.assertEqual(rc, 0, erro)
        self.assertEqual(erro.count("união"), 1, erro)
        self.assertEqual(self.git(self.destino, "status", "--porcelain").stdout, "")
        self.assertEqual((self.destino / "a.py").read_bytes(), b"conteudo\n")

    def test_com_instalar_a_uniao_vem_antes_e_a_saida_segue_a_da_instalacao(self):
        vistas = []

        def instalar(copia):
            vistas.append(self.nucleo.nomes())
            return 1
        with mock.patch.object(self.mod, "instalar", instalar):
            self.assertEqual(self.clona(self.principal, "--instalar")[0], 1)
        self.assertEqual(vistas, [{"a.py"}])

    def test_a_worktree_e_o_clone_que_falha_nao_unem(self):
        self.assertEqual(self.clona(self.principal, modo="worktree")[::2], (0, []))
        rc, _, fontes = self.clona(self.principal, "--base", "origin/nada", destino=self.pasta / "wt" / "d")
        self.assertEqual((rc, fontes), (1, []))


if __name__ == "__main__":
    unittest.main()
