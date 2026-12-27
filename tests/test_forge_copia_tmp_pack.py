"""bin/forge-copia varrer: a sobra velha de um git interrompido (tmp_pack_ e 6 letras ou números) sai do principal, das cópias e da
base de objetos do projeto, e a de um git que ainda trabalha fica (COPIA-LEVE-DISCO, v049 E1.3999 e E1.4117). Um teste por ataque
(A2.1 a A2.12). O /proc mostrado ao programa é só o deste processo e o dos filhos do teste: a máquina que roda a suíte pode ter
processo que nega a leitura, e aí nada sairia."""
import fcntl
import hashlib
import io
import os
import shutil
import subprocess
import sys
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from importlib.machinery import SourceFileLoader
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_forge_copia_varrer  # noqa: E402  (pelo módulo: a classe importada pelo nome rodaria aqui de novo)
from ambiente_git import remoto_sem_manutencao, sem_manutencao  # noqa: E402

COBRE = ("bin/forge-copia",)
DIA = 86400
NOME = "tmp_pack_aB3dE9"
CONTROLE = "tmp_pack_zzzzz0"  # a sobra do principal que sai em toda rodada boa: sem ela, "fica" passaria com a etapa desligada


class BaseTmpPack(test_forge_copia_varrer.BaseVarrer):
    no_processo = test_forge_copia_varrer.Apagar.no_processo

    def setUp(self):
        super().setUp()
        self.env.pop("SANDBOX_RUNTIME", None)  # só aqui, em pasta descartável; o teste do sandbox o põe de volta (AR-4)
        self.wt.mkdir()
        self.pids, self.erros = [os.readlink("/proc/self")], {}  # o pid como o /proc o vê (o getpid() é outro num namespace de pid)
        self.listdir, self.stat = os.listdir, os.stat
        self.controle = self.sobra(self.origem, CONTROLE)

    def novo(self, nome, branch="melhoria/x"):
        """O clone nasce sem o controle: o `git clone` de pasta local o traria por link físico, e com dois links ele fica."""
        self.controle.unlink()
        try:
            return super().novo(nome, branch)
        finally:
            self.sobra(self.origem, CONTROLE)

    def pack(self, copia):
        return Path(copia) / ".git" / "objects" / "pack"

    def sobra(self, copia, nome=NOME, segundos=3 * DIA):
        """Um tmp_pack velho no pack da `copia` (pasta fingida, se ela não existe)."""
        self.pack(copia).mkdir(parents=True, exist_ok=True)
        return self.velho(self.pack(copia) / nome, segundos)

    def velho(self, arq, segundos=3 * DIA):
        arq.write_bytes(b"x" * 2_000_000)
        os.utime(arq, (time.time() - segundos,) * 2)
        return arq

    def proc(self):
        """O os.listdir e o os.stat do programa: o /proc só com `self.pids`, e o erro de `self.erros` no caminho dado."""
        def listar(caminho="."):
            if caminho in self.erros:
                raise self.erros[caminho]
            return [*self.pids, "self", "cpuinfo"] if caminho == "/proc" else self.listdir(caminho)

        def ler(caminho, *a, **k):
            if isinstance(caminho, str) and caminho in self.erros:
                raise self.erros[caminho]
            return self.stat(caminho, *a, **k)
        return mock.patch.multiple(os, listdir=listar, stat=ler)

    def roda(self, modo="--apagar", antes=None):
        """O `varrer` inteiro no processo: (rc, stdout, stderr)."""
        with redirect_stderr(io.StringIO()) as erro, self.proc():
            rc, saida, _ = self.no_processo(antes, ("varrer", modo))
        return rc, saida, erro.getvalue()

    def etapa(self, agora=None, topo=None, pasta=None, apagar=True):
        """Só a etapa, com a hora por parâmetro: stdout e stderr juntos."""
        mod = SourceFileLoader("forge_copia_tmp_pack", str(test_forge_copia_varrer.BIN)).load_module()
        with mock.patch.dict(os.environ, self.env, clear=True), redirect_stdout(io.StringIO()) as saida, redirect_stderr(saida), self.proc():
            mod.tirar_tmp_pack(str(topo or self.origem), str(pasta or self.wt), apagar, agora or time.time())
        return saida.getvalue()

    def fica(self, *arquivos, saida):
        """A etapa rodou (o controle saiu) e cada um de `arquivos` ficou."""
        self.assertFalse(self.controle.exists(), saida)
        self.assertGreater(len(arquivos), 0)
        for a in arquivos:
            self.assertTrue(os.path.lexists(a), f"{a}: {saida}")

    def index_pack(self, repo):
        """Um `git index-pack` de verdade, parado à espera do resto do pack: (processo, o tmp_pack dele, com 3 dias). O arquivo nasce
        vazio e a gravação do cabeçalho renova a hora: só envelhece depois dela, a última antes de o git parar."""
        cabecalho = b"PACK\0\0\0\2\0\0\0\1"
        antes = set(os.listdir(self.pack(repo)))
        diz_o_pid = 'read pid _ < /proc/self/stat; echo "$pid"; exec git -C "$1" index-pack --stdin'  # o exec mantém o pid
        p = subprocess.Popen(["sh", "-c", diz_o_pid, "sh", str(repo)], env=sem_manutencao(self.env),
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.addCleanup(p.communicate)
        self.addCleanup(p.kill)
        self.pids.append(p.stdout.readline().decode().strip())
        p.stdin.write(cabecalho)
        p.stdin.flush()
        for _ in range(600):
            novos = [n for n in os.listdir(self.pack(repo)) if n not in antes and n.startswith("tmp_pack_")]
            gravados = [(self.pack(repo) / n).stat().st_size for n in novos]
            if gravados == [len(cabecalho)]:
                break
            time.sleep(0.05)
        self.assertEqual(gravados, [len(cabecalho)])
        arq = self.pack(repo) / novos[0]
        os.utime(arq, (time.time() - 3 * DIA,) * 2)
        return p, arq


class Tira(BaseTmpPack):
    def test_sai_do_principal_e_das_copias_e_o_pack_bom_fica(self):
        """Também na cópia que fica: a sobra não é trabalho dela."""
        d = self.novo("c1")
        (d / "novo.txt").write_text("trabalho\n")
        self.git(d, "repack", "-adq")
        bons = sorted(os.listdir(self.pack(d)))
        self.assertGreaterEqual(len(bons), 2)
        velho = self.sobra(d)
        rc, saida, erro = self.roda()
        self.assertEqual((rc, velho.exists(), self.controle.exists()), (0, False, False), saida + erro)
        self.assertIn(f"tirei o tmp_pack velho {str(velho)!r} (2.0 MB)", saida)
        self.assertEqual(sorted(os.listdir(self.pack(d))), bons)
        self.assertTrue((d / "novo.txt").exists())
        self.git(d, "fsck", "--full")

    def test_seco_diz_o_que_tiraria_e_o_tamanho_e_nada_muda(self):
        velho = self.sobra(self.wt / "c1")
        antes = self.retrato()
        for env in ({}, {"SANDBOX_RUNTIME": "1"}):
            with self.subTest(env=env):
                self.env.update(env)
                rc, saida, _ = self.roda("--seco")
                self.assertEqual((rc, self.retrato()), (0, antes))
                for a in (velho, self.controle):
                    self.assertIn(f"tiraria o tmp_pack velho {str(a)!r} (2.0 MB)\n", saida)

    def test_sem_a_pasta_das_copias_o_principal_e_limpo(self):
        saida = self.etapa(pasta=self.wt / "nao-ha")
        self.assertFalse(self.controle.exists(), saida)


class Aberto(BaseTmpPack):
    """A2.1, A2.2 e A2.7: git que trabalha segura (o A2.10, da base, está em BaseDeObjetos)."""

    def test_a2_1_processo_que_nega_a_leitura_segura_e_a_rodada_avisa(self):
        self.pids.append("4999999")
        nega = PermissionError(13, "Permission denied")
        for caminho in ("/proc/4999999/fd", "/proc", f"/proc/{self.pids[0]}/fd/0"):
            with self.subTest(caminho=caminho):
                self.erros = {"/proc/4999999/fd": FileNotFoundError(2, "saiu"), caminho: nega}
                rc, saida, erro = self.roda()
                self.assertEqual((rc, self.controle.exists()), (0, True), saida + erro)
                self.assertIn(f"aviso: tmp_pack velho: fica {str(self.controle)!r} (2.0 MB): não sei se está aberto", erro)

    def test_a2_1_proc_que_nao_mostra_nem_este_processo_segura(self):
        self.pids = []
        self.assertIn("o /proc não mostra os processos", self.roda()[2])
        self.assertTrue(self.controle.exists())

    def test_a2_1_processo_que_saiu_no_meio_nao_segura(self):
        self.pids.append("4999999")
        for erro in (FileNotFoundError(2, "saiu"), ProcessLookupError(3, "saiu")):
            with self.subTest(erro=erro):
                self.sobra(self.origem, CONTROLE)
                self.erros = {"/proc/4999999/fd": erro}
                saida = self.etapa()
                self.assertFalse(self.controle.exists(), saida)

    def test_a2_1_fd_que_fechou_no_meio_nao_esconde_os_outros(self):
        """Todo fd deste processo menos o do arquivo some na leitura: o que sobra ainda segura."""
        velho = self.sobra(self.wt / "c1")
        with open(velho, "rb") as arq:
            self.erros = {f"/proc/{self.pids[0]}/fd/{n}": FileNotFoundError(2, "fechou") for n in range(256) if n != arq.fileno()}
            self.fica(velho, saida=self.etapa())

    def test_a2_2_aberto_por_outro_caminho_segura(self):
        """Pelo link da pasta, com o git de verdade, e por um segundo nome já apagado: o /proc dá outro caminho para o mesmo inode."""
        atalho = self.fora / "atalho"
        atalho.symlink_to(self.wt)
        self.git(self.fora, "init", "-q", str(self.wt / "c1"))
        _, vivo = self.index_pack(atalho / "c1")
        velho, outro = self.sobra(self.wt / "c2"), self.fora / "outro-nome"
        os.link(velho, outro)
        with open(outro, "rb") as arq:
            outro.unlink()
            self.assertNotIn(str(self.wt), os.readlink(f"/proc/self/fd/{arq.fileno()}"))
            saida = self.etapa()
            self.fica(self.pack(self.wt / "c1") / vivo.name, velho, saida=saida)
        self.assertIn(f"aberto pelo processo {self.pids[0]}", saida)

    def test_a2_7_git_vivo_com_mtime_velho_fica_e_morto_sai(self):
        self.git(self.fora, "init", "-q", str(self.wt / "c1"))
        p, arq = self.index_pack(self.wt / "c1")
        saida = self.etapa()
        self.fica(arq, saida=saida)
        self.assertIn(f"aberto pelo processo {self.pids[1]}", saida)
        p.kill()
        p.wait()
        saida = self.etapa()
        self.assertFalse(arq.exists(), saida)
        self.git(self.wt / "c1", "fsck", "--full")


class OndeENome(BaseTmpPack):
    """A2.3 a A2.6: só o arquivo certo, na pasta certa."""

    def test_a2_3_nomes_que_a_varredura_nunca_toca(self):
        velhos = [self.sobra(self.wt / n) for n in ("dono-x", "base", "-x", ".lixo")]
        self.fica(*velhos, saida=self.etapa())

    def test_a2_4_nenhum_nivel_segue_link(self):
        """Na cópia e no principal, com cada nível trocado por link para uma pasta de fora que tem uma sobra igual."""
        niveis = (".", ".git", ".git/objects", ".git/objects/pack")
        for i, nivel in enumerate(niveis):
            for papel in ("copia", "principal"):
                with self.subTest(nivel=nivel, papel=papel):
                    alvo = self.fora / f"alvo-{i}-{papel}"
                    marcador = self.sobra(alvo)
                    copia = (self.wt if papel == "copia" else self.fora) / f"c-{i}"
                    (copia / nivel).parent.mkdir(parents=True, exist_ok=True)
                    (copia / nivel).symlink_to(alvo / nivel)
                    self.assertTrue((self.pack(copia) / NOME).exists())  # quem segue o link chega lá
                    self.sobra(self.origem, CONTROLE)
                    saida = self.etapa(topo=copia) if papel == "principal" else ""
                    self.fica(marcador, saida=saida + self.etapa())  # no principal bom, a mesma etapa tira o controle

    def test_a2_4_a_pasta_das_copias_como_link(self):
        fora = self.sobra(self.fora / "outras" / "c1")
        atalho = self.home / "atalho"
        atalho.symlink_to(self.fora / "outras")
        self.fica(fora, saida=self.etapa(pasta=atalho))

    def test_a2_4_git_arquivo_e_commondir_plantado(self):
        alvo = self.fora / "alvo"
        marcador = self.sobra(alvo)
        (self.wt / "w").mkdir()
        (self.wt / "w" / ".git").write_text(f"gitdir: {alvo}/.git\n")
        propria = self.sobra(self.wt / "c1")
        (self.wt / "c1" / ".git" / "commondir").write_text(f"{alvo}/.git\n")
        saida = self.etapa()
        self.fica(marcador, saida=saida)
        self.assertFalse(propria.exists(), saida)  # a da própria cópia sai: o commondir não decide
        self.assertNotIn("aviso", saida)  # a worktree é o caso comum, sem ruído

    def test_a2_5_so_arquivo_comum_com_um_link(self):
        pack = self.pack(self.origem)
        alvo, dois = self.velho(self.fora / "alvo"), self.sobra(self.origem, "tmp_pack_dois00")
        link, fifo, pasta = pack / "tmp_pack_link00", pack / "tmp_pack_fifo00", pack / "tmp_pack_pasta0"
        link.symlink_to(alvo)
        os.link(dois, self.fora / "segundo")
        os.mkfifo(fifo)
        pasta.mkdir()
        for a in (link, fifo, pasta):
            os.utime(a, (time.time() - 3 * DIA,) * 2, follow_symlinks=False)
        saida = self.etapa()
        self.fica(alvo, dois, link, fifo, pasta, saida=saida)
        self.assertNotIn("aviso", saida)  # quem segura é a conferência, não o erro do unlink na pasta

    def test_a2_6_so_o_nome_exato(self):
        nomes = ("tmp_idx_aB3dE9", "tmp_rev_aB3dE9", "tmp_obj_aB3dE9", "pack-aB3dE9.pack", "pack-aB3dE9.keep", "tmp_pack_aB3dE9\n",
                 "tmp_pack_aB3dE", "tmp_pack_aB3dE99", "tmp_pack_aB3d-9", "tmp_pack_aB3dé9", "xtmp_pack_aB3dE9", "TMP_PACK_aB3dE9")
        self.fica(*[self.sobra(self.origem, n) for n in nomes], saida=self.etapa())


class IdadeETroca(BaseTmpPack):
    def test_a2_8_so_acima_de_24_h_e_nunca_no_futuro(self):
        agora = 1_800_000_000
        limite, futuro = self.sobra(self.wt / "c1"), self.sobra(self.wt / "c2")
        for arq, mtime in ((self.controle, agora - DIA - 1), (limite, agora - DIA), (futuro, agora + 3 * DIA)):
            os.utime(arq, (mtime, mtime))
        self.fica(limite, futuro, saida=self.etapa(agora=agora))

    def test_a2_9_troca_entre_a_conferencia_e_o_unlink_fica(self):
        def outro_arquivo(arq):
            arq.rename(arq.with_name("guardado"))
            self.velho(arq)

        def reescrito(arq):
            s = arq.stat()
            arq.write_bytes(b"y" * s.st_size)
            os.utime(arq, ns=(s.st_atime_ns, s.st_mtime_ns))

        for troca in (outro_arquivo, reescrito, os.utime, lambda arq: os.link(arq, self.fora / "segundo")):
            with self.subTest(troca=troca):
                self.controle.unlink()
                self.sobra(self.origem, CONTROLE)
                rc, saida, erro = self.roda(antes={"aberto": lambda *_, _t=troca: _t(self.controle)})
                self.assertEqual((rc, self.controle.exists()), (0, True), saida + erro)
                self.assertIn("mudou durante a conferência", erro)


class SandboxEFalha(BaseTmpPack):
    def test_a2_11_no_sandbox_nao_apaga_e_diz(self):
        for valor in ("1", ""):
            with self.subTest(valor=valor):
                self.env["SANDBOX_RUNTIME"] = valor
                rc, saida, erro = self.roda()
                self.assertEqual((rc, self.controle.exists()), (0, True), saida + erro)
                self.assertIn("não tiro no sandbox (SANDBOX_RUNTIME)", erro)

    def test_a2_12_falha_so_avisa_e_nao_muda_as_linhas_nem_o_rc(self):
        """Falha ao abrir, ao listar e ao apagar: as linhas das cópias e o rc são os de sem sobra nenhuma, e a rodada segue."""
        (self.novo("c1") / "novo.txt").write_text("trabalho\n")
        self.controle.unlink()
        rc0, linhas0, erro0 = self.roda()
        self.assertEqual((rc0, "tmp_pack" in linhas0 + erro0), (0, False))
        nega, abre, tira, lista = PermissionError(13, "Permission denied"), os.open, os.unlink, self.listdir
        pack = self.pack(self.wt / "c1")
        ino = pack.stat().st_ino

        def abrir(caminho, *a, **k):
            if caminho == "pack" and self.stat("pack", dir_fd=k["dir_fd"]).st_ino == ino:
                raise nega
            return abre(caminho, *a, **k)

        def listar(caminho="."):
            if isinstance(caminho, int) and os.fstat(caminho).st_ino == ino:
                raise nega
            return lista(caminho)

        def apagar(caminho, *a, **k):
            if caminho == NOME:
                raise nega
            return tira(caminho, *a, **k)

        for troca, texto in ((mock.patch.object(os, "open", abrir), f"não abri {str(pack)!r}"),
                             (mock.patch.object(self, "listdir", listar), f"não li {str(pack)!r}"),
                             (mock.patch.object(os, "unlink", apagar), f"não tirei {str(pack / NOME)!r}")):
            with self.subTest(texto=texto):
                velho, segundo = self.sobra(self.wt / "c1"), self.sobra(self.wt / "c1", "tmp_pack_segund")
                self.sobra(self.origem, CONTROLE)
                self.envelhecer(self.wt / "c1")
                with troca:
                    rc, saida, erro = self.roda()
                self.assertIn(f"{texto} (Permission denied)", erro)
                self.assertEqual((rc, [ln for ln in saida.splitlines() if not ln.startswith("tirei ")]), (rc0, linhas0.splitlines()))
                self.fica(velho, saida=saida + erro)
                self.assertEqual(segundo.exists(), "não tirei" not in texto)  # a falha num arquivo não para os outros


class BaseDeObjetos(BaseTmpPack):
    """E1.4117: a base de objetos do origin do principal, com a trava dela na mão."""

    URL = "https://github.com/dono/repo"

    def setUp(self):
        super().setUp()
        self.git(self.origem, "remote", "set-url", "origin", self.URL)
        self.objetos = self.home.parent / "estado" / "forge" / "objetos"
        self.base = self.da_url(self.URL)

    def da_url(self, url):
        return self.objetos / f"{hashlib.sha256(url.encode()).hexdigest()[:16]}.git"

    def pack(self, copia):
        return Path(copia) / "objects" / "pack" if Path(copia).name.endswith(".git") else super().pack(copia)

    def trava(self, base):
        return base.with_name(base.name + ".trava")

    def com_base(self, url=URL):
        """Uma base de verdade, com a trava que o `base --atualizar` deixa, e uma sobra velha nela."""
        base = self.da_url(url)
        self.objetos.mkdir(parents=True, exist_ok=True)
        self.git(self.fora, "clone", "-q", "--bare", "--no-local", str(self.origem), str(base))
        remoto_sem_manutencao(base)
        self.trava(base).touch()
        return self.sobra(base)

    def travar(self):
        fd = os.open(self.trava(self.base), os.O_RDWR)
        self.addCleanup(os.close, fd)
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return fd

    def test_a_velha_sai_a_nova_fica_e_o_fsck_passa(self):
        velha = self.com_base()
        nova = self.sobra(self.base, "tmp_pack_nova00", 3600)
        bons = sorted(set(os.listdir(self.pack(self.base))) - {velha.name})
        self.assertGreaterEqual(len(bons), 3)
        rc, saida, erro = self.roda()
        self.assertEqual((rc, velha.exists(), nova.exists()), (0, False, True), saida + erro)
        self.assertIn(f"tirei o tmp_pack velho {str(velha)!r} (2.0 MB)", saida)
        self.assertEqual(sorted(os.listdir(self.pack(self.base))), bons)
        nova.unlink()
        self.git(self.base, "fsck", "--full")

    def test_a2_10_aberta_por_git_vivo_fica(self):
        self.com_base()
        _, viva = self.index_pack(self.base)
        saida = self.etapa()
        self.fica(viva, saida=saida)
        self.assertIn(f"aberto pelo processo {self.pids[1]}", saida)

    def test_trava_ocupada_fica_para_a_proxima_passada(self):
        velha = self.com_base()
        fd = self.travar()
        rc, saida, erro = self.roda()
        self.assertEqual(rc, 0)
        self.fica(velha, saida=saida + erro)
        self.assertIn("a trava dela está ocupada; fica para a próxima passada", erro)
        fcntl.flock(fd, fcntl.LOCK_UN)
        saida = self.etapa()
        self.assertFalse(velha.exists(), saida)

    def test_a_trava_fica_na_mao_so_durante_a_limpeza_da_base(self):
        """O `base --atualizar` da abertura não espera o resto da varredura."""
        velha, vistas = self.com_base(), []

        def tenta(nome, pack, onde, *_):
            if onde == str(velha.parent):
                with self.assertRaises(BlockingIOError):
                    self.travar()
                vistas.append(nome)
        rc, saida, erro = self.roda(antes={"tirar_um_tmp_pack": tenta, "principal_confiavel": lambda *_: vistas.append(self.travar())})
        self.assertEqual((rc, vistas[:1], len(vistas)), (0, [velha.name], 2), saida + erro)

    def test_nenhum_nivel_da_base_segue_link(self):
        for i, nivel in enumerate(("objetos", "base", "objects", "pack")):
            with self.subTest(nivel=nivel):
                self.com_base()
                troca = {"objetos": self.objetos, "base": self.base, "objects": self.base / "objects", "pack": self.pack(self.base)}[nivel]
                alvo = self.fora / f"alvo-{i}"
                troca.rename(alvo)
                troca.symlink_to(alvo)
                velha = self.pack(self.base) / NOME
                self.assertTrue(velha.exists())  # quem segue o link chega lá
                self.sobra(self.origem, CONTROLE)
                self.fica(velha, saida=self.etapa())
                troca.unlink()
                shutil.rmtree(self.objetos, ignore_errors=True)

    def test_trava_que_nao_abre_so_avisa(self):
        """A trava como link: o alvo não é travado, a sobra fica e as linhas e o rc são os de sempre."""
        (self.wt / "c1").mkdir()
        rc0, linhas0, _ = self.roda()
        velha, alvo = self.com_base(), self.fora / "alvo"
        alvo.touch()
        self.trava(self.base).unlink()
        self.trava(self.base).symlink_to(alvo)
        self.sobra(self.origem, CONTROLE)
        rc, saida, erro = self.roda()
        self.fica(velha, saida=saida + erro)
        self.assertIn(f"não travei a base {str(self.base)!r}", erro)
        self.assertEqual((rc, saida), (rc0, linhas0))

    def test_so_a_base_do_proprio_projeto(self):
        outra = self.com_base("https://github.com/dono/outro")
        self.fica(outra, saida=self.etapa())

    def test_origin_fora_da_lista_ou_git_com_commondir_nao_tem_base(self):
        fora_da_lista = "http://exemplo.invalid/dono/repo"
        velha = self.com_base(fora_da_lista)
        self.git(self.origem, "remote", "set-url", "origin", fora_da_lista)
        self.fica(velha, saida=self.etapa())
        self.git(self.origem, "remote", "set-url", "origin", self.URL)
        velha = self.com_base()
        (self.origem / ".git" / "commondir").write_text(".\n")
        self.sobra(self.origem, CONTROLE)
        self.fica(velha, saida=self.etapa())

    def test_base_ausente_ou_desligada_nao_avisa_nem_cria_nada(self):
        saida = self.etapa()
        self.assertFalse(self.objetos.exists())
        self.com_base()
        shutil.rmtree(self.base)  # o --desligar apaga a base e deixa a trava
        saida += self.etapa()
        self.assertNotIn("aviso", saida)
        self.assertEqual(os.listdir(self.objetos), [self.trava(self.base).name])

    def test_seco_diz_sem_a_trava_e_no_sandbox_o_apagar_nao_tira(self):
        velha = self.com_base()
        self.travar()  # o --seco não muda nada: não precisa dela
        rc, saida, erro = self.roda("--seco")
        self.assertEqual((rc, velha.exists()), (0, True), erro)
        self.assertIn(f"tiraria o tmp_pack velho {str(velha)!r} (2.0 MB)\n", saida)
        self.env["SANDBOX_RUNTIME"] = "1"
        rc, saida, erro = self.roda()
        self.assertEqual((rc, velha.exists()), (0, True), saida)
        self.assertIn("não tiro no sandbox (SANDBOX_RUNTIME)", erro)


class FilaRecusada(BaseTmpPack):
    def test_nao_diz_que_nada_foi_apagado(self):
        """E1.4117: a sobra já saiu quando a fila é lida."""
        with redirect_stderr(io.StringIO()) as erro, self.proc():
            rc, _, _ = self.no_processo(None, ("varrer", "--apagar", "--entregues"), fora_do_sandbox=lambda *_: None,
                                        ramos_vivos=lambda *_: ["a" * 40], fila=lambda *_: None)
        self.assertEqual((rc, self.controle.exists()), (2, False))
        self.assertIn("nenhuma cópia apagada", erro.getvalue())
        self.assertNotIn("nada apagado", erro.getvalue())


if __name__ == "__main__":
    unittest.main()
