"""GIT-LIDO-CONFIG-DA-COPIA, conserto 8 (v052 E900.991): a busca do `forge atualizar` e a branch automática da abertura usam a rede do
usuário, nunca o que a config da cópia do projeto define. Servidor, casa e repositórios só do teste, em 127.0.0.1."""
import contextlib
import io
import os
import subprocess
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
sys.path.insert(0, str(RAIZ / "bin"))
import forge_sempre_atual as fsa  # noqa: E402
import test_rede_sem_http_da_copia as rede  # noqa: E402  (o módulo, não a classe: os testes dela não rodam de novo aqui)
from ambiente_git import sem_manutencao  # noqa: E402
from test_atualizar_grava_git_neutro import carregar  # noqa: E402

COBRE = ("bin/forge-atualizar", "bin/forge_sempre_atual.py")
BUSCAR = ("fetch", "-q", "origin", "develop")
ORIGIN = "refs/remotes/origin/develop"


class RedeNeutraResto(unittest.TestCase):
    git, git_comum, copia, do_usuario, certificado, no_ar, servir, escuta = (
        getattr(rede.RedeSemHttpDaCopia, n)
        for n in ("git", "git_comum", "copia", "do_usuario", "certificado", "no_ar", "servir", "escuta"))

    @classmethod
    def setUpClass(cls):
        cls.atualizar = carregar("forge-atualizar")

    def commitar(self):
        """Um commit na develop do autor, com a versão do modelo no projeto."""
        versao = self.autor / ".forge" / "versao"
        versao.parent.mkdir(exist_ok=True)
        versao.write_text("0.1.0\n", encoding="utf-8")
        self.git("add", ".forge/versao", cwd=self.autor)
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "c", cwd=self.autor)

    def setUp(self):
        rede.RedeSemHttpDaCopia.setUp(self)
        self.marca = self.tmp / "marca"
        self.isca = self.programa("isca", "exit 1")
        self.usou = self.tmp / "usou"  # o ssh do usuário: roda aqui o comando que iria ao servidor
        self.ssh = self.programa("ssh-do-dono", 'for c; do :; done\nexec sh -c "$c"', self.usou)
        self.do_usuario("core.sshCommand", self.ssh)
        self.do_usuario("ssh.variant", "simple")
        self.instalada = self.tmp / "instalada"
        (self.instalada / "bin").mkdir(parents=True)
        (self.instalada / "bin" / "forge-upgrade").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        (self.instalada / "bin" / "forge-upgrade").chmod(0o755)

    def programa(self, nome, corpo, marca=None):
        caminho = self.tmp / nome
        caminho.write_text(f'#!/bin/sh\n: > "{marca or self.marca}"\n{corpo}\n', encoding="utf-8")
        caminho.chmod(0o755)
        return caminho

    def por_ssh(self):
        self.git("config", "remote.origin.url", f"ssh://exemplo.invalid{self.nu}", cwd=self.rep)

    def avancar(self):
        rede.RedeSemHttpDaCopia.avancar(self)

    def rodada(self):
        r = fsa.Rodada("atalho", str(self.rep))
        r.neutro, r.raiz = str(self.home), self.rep
        r.escopos = [{"escopo": "local", "projeto": str(self.rep), "chave": "k", "versao": "9.9.9", "install": str(self.instalada)}]
        r.res, r.estado = {"k": {"resultado": "em_dia"}}, {"bom": {"k": {"versao": "9.9.9"}}}
        return r

    def abrir(self):
        """A branch automática inteira, com um `forge-upgrade` que só sai com 0: (nasceu, o que registrou)."""
        r = self.rodada()
        with mock.patch.object(fsa.Rodada, "instalacao", lambda _r, caminho: caminho):
            r.modelo([])
        return bool(r.mensagem), " ".join(x[-1] for x in r.extras)

    def buscar(self):
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            deu = self.atualizar.buscar_develop(self.rep)
        return deu, saida.getvalue()

    def confere(self, certo=True, dito=""):
        """Cada ferramenta com um commit novo a buscar: `certo`, ele chega; senão, a ref fica como estava. Nada da cópia roda."""
        for nome, ferramenta in (("forge-atualizar", self.buscar), ("abertura", self.abrir)):
            with self.subTest(ferramenta=nome):
                self.avancar()
                antes = self.git("for-each-ref", "--format=%(objectname)", ORIGIN, cwd=self.rep)
                self.marca.unlink(missing_ok=True)
                deu, texto = ferramenta()
                self.assertFalse(self.marca.exists(), "rodou o programa que a cópia indica")
                self.assertEqual((deu, self.git("for-each-ref", "--format=%(objectname)", ORIGIN, cwd=self.rep)),
                                 (certo, self.novo if certo else antes), texto)
                self.assertIn(dito, texto)

    def arma(self, chave, valor, *comando):
        """A chave na cópia; o git comum confere que a isca funciona nesta montagem."""
        self.copia(chave, valor)
        self.git_comum(*(comando or BUSCAR))
        self.assertTrue(self.marca.exists(), "o git comum não rodou a isca; o caso não prova nada")

    # programa da cópia

    def test_https_com_a_credencial_do_usuario(self):
        self.exigida = rede.SENHA
        self.do_usuario("credential.helper", '!f() { echo username=u; echo password=DONO; }; f')  # forge:exemplo
        self.confere()
        base = self.usuario.read_text(encoding="utf-8")
        self.usuario.write_text(base.replace("[credential]", "[guardada]"), encoding="utf-8")
        self.arma("credential.helper", f"!{self.isca}")
        self.usuario.write_text(base, encoding="utf-8")
        self.confere()

    def test_ssh_do_usuario(self):
        self.por_ssh()
        self.confere()
        self.assertTrue(self.usou.exists())
        for chave in ("core.sshCommand", "remote.origin.uploadpack"):
            with self.subTest(chave=chave):
                self.avancar()
                self.arma(chave, self.isca)
                self.confere()
                self.git("config", "--unset", chave, cwd=self.rep)

    def test_gancho_da_copia(self):
        self.avancar()
        gancho = self.rep / ".git" / "hooks" / "reference-transaction"
        gancho.parent.mkdir(exist_ok=True)
        self.isca.rename(gancho)
        self.git_comum(*BUSCAR)
        self.assertTrue(self.marca.exists(), "o git comum não rodou o gancho; o caso não prova nada")
        self.confere()

    def test_so_a_copia_tem_o_programa(self):
        """Quem só tinha a chave na cópia lê qual não valeu e onde gravá-la."""
        self.por_ssh()
        self.do_usuario("core.sshCommand", "false")
        self.copia("core.sshCommand", self.ssh)
        self.confere(certo=False, dito="core.sshcommand")

    def test_o_aviso_da_chave_so_sai_na_falha_de_quem_a_tem(self):
        self.por_ssh()
        ler = ("ls-remote", "origin", "refs/heads/develop")
        self.do_usuario("core.sshCommand", "false")
        rc, dito = self.rodada().git_do_projeto(ler)
        self.assertNotEqual(rc, 0)
        self.assertIn("fatal:", dito)  # sem chave na cópia, vale o erro do git
        self.do_usuario("core.sshCommand", self.ssh)
        self.copia("core.sshCommand", self.isca)
        rc, dito = self.rodada().git_do_projeto(ler)
        self.assertEqual((rc, dito.split("\t")[1:]), (0, ["refs/heads/develop"]))

    # cópia parcial: a leitura que busca sozinha o objeto que falta

    def parcial(self):
        self.por_ssh()
        self.git("config", "uploadpack.allowFilter", "true", cwd=self.nu)
        self.git("config", "uploadpack.allowAnySHA1InWant", "true", cwd=self.nu)
        for chave, valor in (("core.repositoryFormatVersion", "1"), ("extensions.partialClone", "origin"),
                             ("remote.origin.promisor", "true"), ("remote.origin.partialclonefilter", "blob:none")):
            self.git("config", chave, valor, cwd=self.rep)

    def versao_nova(self):
        """O `.forge/versao` muda a cada avanço: o conteúdo falta na cópia parcial depois da busca."""
        (self.autor / ".forge" / "versao").write_text("0.2.0\n", encoding="utf-8")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-am", "versao", cwd=self.autor)
        self.git("push", "-q", str(self.nu), "develop", cwd=self.autor)

    def test_copia_parcial_busca_pelo_usuario(self):
        self.parcial()
        self.copia("core.sshCommand", self.isca)
        self.versao_nova()
        self.assertEqual(self.abrir(), (True, ""))
        self.assertFalse(self.marca.exists())

    def test_copia_parcial_com_uploadpack_nao_busca_sozinha(self):
        self.parcial()
        self.versao_nova()
        self.copia("remote.origin.uploadpack", self.isca)
        self.assertFalse(self.abrir()[0])
        self.assertFalse(self.marca.exists())
        self.git_comum("show", "origin/develop:.forge/versao")
        self.assertTrue(self.marca.exists(), "o git comum não buscou o objeto que falta; o caso não prova nada")

    def test_leitura_local_com_o_endereco_trocado_nao_busca(self):
        self.parcial()
        self.versao_nova()
        self.assertTrue(self.buscar()[0])  # traz o commit, sem o conteúdo
        self.usou.unlink()
        ler = ("show", "origin/develop:.forge/versao")
        self.copia("url.ssh://trocado.invalid/.insteadOf", "ssh://exemplo.invalid/")
        self.assertNotEqual(self.rodada().git_do_projeto(ler, fsa.PRAZO_LEITURA)[0], 0)
        self.assertFalse(self.usou.exists(), "a leitura buscou no endereço que a cópia pôs no lugar")
        self.git("config", "--unset", "url.ssh://trocado.invalid/.insteadOf", cwd=self.rep)
        self.assertEqual(self.rodada().git_do_projeto(ler, fsa.PRAZO_LEITURA), (0, "0.2.0"))

    def chamar(self, funcao, *args):
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            return funcao(self.rep, *args), saida.getvalue()

    def com_a_rede_da_copia(self, preparar, acao, faltou):
        """`acao` numa cópia parcial, depois da busca: com o ssh da cópia trocado, os arquivos vêm pela rede do usuário; com o
        `uploadpack`, que ali nada vence, não vêm e ela para. O programa da cópia não roda em nenhum dos dois."""
        for chave in ("core.sshCommand", "remote.origin.uploadpack"):
            with self.subTest(chave=chave):
                self.doCleanups()
                self.setUp()
                self.do_usuario("user.name", "t")
                self.do_usuario("user.email", "t@t")
                preparar()
                self.copia(chave, self.isca)
                deu, texto = acao()
                self.assertFalse(self.marca.exists(), "rodou o programa que a cópia indica")
                certo = chave == "core.sshCommand"
                self.assertEqual((deu, faltou in texto), (certo, not certo), texto)

    def test_copia_parcial_avanco_da_develop(self):
        def preparar():
            self.parcial()
            self.versao_nova()

        self.com_a_rede_da_copia(preparar, lambda: self.chamar(self.atualizar.adiantar_develop_local), "Segui com a develop que já está")
        self.git_comum("merge", "--ff-only", "origin/develop")
        self.assertTrue(self.marca.exists(), "o git comum não buscou o que falta; o caso não prova nada")

    def test_copia_parcial_mesclagem_na_branch_do_upgrade(self):
        """O conteúdo da base da mesclagem também falta: os dois lados mudaram o mesmo arquivo em linhas distantes."""
        def gravar(raiz, *linhas):
            (raiz / "x").write_text("".join(f"{linha}\n" for linha in linhas), encoding="utf-8")
            self.git("add", "x", cwd=raiz)
            self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "x", cwd=raiz)

        def preparar():
            gravar(self.autor, *range(9))
            self.git("push", "-q", str(self.nu), "develop", cwd=self.autor)
            self.git("pull", "-q", "--ff-only", str(self.nu), "develop", cwd=self.rep)
            base = self.git("rev-parse", "HEAD:x", cwd=self.rep)
            self.git("switch", "-q", "-c", "forge/upgrade-9.9.9", cwd=self.rep)
            gravar(self.rep, "nosso", *range(1, 9))
            self.git("repack", "-q", "-a", "-d", cwd=self.rep)
            self.parcial()
            for pacote in (self.rep / ".git" / "objects" / "pack").glob("*.pack"):  # solta os objetos para tirar só o da base
                fora = self.tmp / pacote.name
                pacote.rename(fora)
                pacote.with_suffix(".idx").unlink()
                with fora.open("rb") as entrada:
                    subprocess.run(["git", "unpack-objects", "-q"], cwd=self.rep, stdin=entrada, check=True,
                                   env=sem_manutencao())
            (self.rep / ".git" / "objects" / base[:2] / base[2:]).unlink()
            gravar(self.autor, *range(8), "deles")
            self.git("push", "-q", str(self.nu), "develop", cwd=self.autor)

        def integrar():
            deu, texto = self.chamar(self.atualizar.integrar_develop, "9.9.9")
            self.assertTrue(deu)  # sem a develop nova a atualização segue
            linhas = (self.rep / "x").read_text(encoding="utf-8").split()
            return linhas == ["nosso", *map(str, range(1, 8)), "deles"], texto

        self.com_a_rede_da_copia(preparar, integrar, "ficou sem a develop nova")
        self.git_comum("merge", "--no-edit", "origin/develop")
        self.assertTrue(self.marca.exists(), "o git comum não buscou o que falta; o caso não prova nada")

    def test_copia_parcial_troca_para_a_develop(self):
        """O `forge-upgrade` troca para a develop: o que falta dela vem antes do ponto de retorno, ou nada começa."""
        class Passou(Exception):
            pass

        def preparar():
            self.git("switch", "-q", "-c", "trabalho", cwd=self.rep)
            self.parcial()
            self.versao_nova()
            self.assertTrue(self.buscar()[0])
            self.git("update-ref", "refs/heads/develop", ORIGIN, cwd=self.rep)

        def atualizar():
            with mock.patch.object(self.atualizar.fv, "problemas_do_doutor", side_effect=Passou):
                try:
                    codigo, texto = self.chamar(self.atualizar.atualizar, "url", "1.0.0", "9.9.9", self.instalada)
                except Passou:
                    return self.git_comum("switch", "-q", "develop") == 0, ""
            self.assertEqual(codigo, 1)
            return False, texto

        self.com_a_rede_da_copia(preparar, atualizar, "Parei antes de atualizar")
        self.git_comum("switch", "-q", "develop")
        self.assertTrue(self.marca.exists(), "o git comum não buscou o que falta; o caso não prova nada")

    def test_atualizar_sem_develop_local_nao_para(self):
        self.git("switch", "-q", "-c", "trabalho", cwd=self.rep)
        self.git("branch", "-q", "-D", "develop", cwd=self.rep)
        with mock.patch.object(self.atualizar.fv, "problemas_do_doutor", side_effect=InterruptedError), \
                self.assertRaises(InterruptedError):  # chegou ao passo seguinte
            self.chamar(self.atualizar.atualizar, "url", "1.0.0", "9.9.9", self.instalada)

    def test_config_recusada_nao_da_os_arquivos_por_trazidos(self):
        with mock.patch.object(fsa, "git_da_copia", side_effect=fsa.ConfigRecusada("x")):
            deu, texto = self.chamar(self.atualizar.trazer_arquivos, [("HEAD", "HEAD")], "E agora.")
        self.assertFalse(deu)
        self.assertIn("E agora.", texto)

    # o aviso

    def test_transporte_que_o_forge_nao_busca(self):
        _, env, _ = fsa.git_da_copia(self.rep, BUSCAR, {**os.environ, "LC_ALL": "pt_BR.UTF-8"})
        self.assertEqual(env["LC_ALL"], "C")  # a causa é lida no erro do git, que não pode vir traduzido
        for endereco in ("git://127.0.0.1:1/r.git", "ajudante::r.git"):
            with self.subTest(endereco=endereco):
                self.git("config", "remote.origin.url", endereco, cwd=self.rep)
                self.confere(certo=False, dito="troque por https ou ssh (git remote set-url origin <endereço>)")

    def test_o_que_fazer_cabe_no_registro_da_abertura(self):
        self.por_ssh()
        self.do_usuario("core.sshCommand", "false")
        for chave in ("core.sshCommand", "core.askPass", "credential.helper", "http.proxy", "remote.origin.uploadpack"):
            self.copia(chave, "false")  # uma chave e, a cada volta, mais uma
            with self.subTest(ate=chave):
                self.confere(certo=False, dito="grave-a na sua (git config --global; para uma pasta, includeIf) e tire de lá: core.")
        for chave in ("fetch.bundleURI", "url.a.insteadOf", "url.b.insteadOf"):
            self.copia(chave, "x")
            with self.subTest(ate=chave):
                self.confere(certo=False, dito="grave a chave na sua (git config --global) e tire de lá: ")

    # outro remoto, outro endereço, outra branch

    def outro_remoto(self):
        """Um repositório com outra história, alcançado por arquivo."""
        outro = self.tmp / "outro"
        self.git("init", "-q", "-b", "develop", str(outro))
        self.git("-c", "user.name=x", "-c", "user.email=x@x", "commit", "-q", "--allow-empty", "-m", "outro", cwd=outro)
        return outro

    def test_grupo_com_o_nome_do_remoto(self):
        self.git("remote", "add", "mau", str(self.outro_remoto()), cwd=self.rep)
        self.copia("remotes.origin", "mau")
        self.confere()
        self.git("config", "remotes.origin", "mau outro", cwd=self.rep)
        self.confere(certo=False)

    def test_endereco_trocado_pela_copia(self):
        chave, dito = f"url.{self.outro_remoto()}.insteadOf", "leva a busca a outro endereço"
        incluido = self.tmp / "incluido"
        self.git("config", "--file", str(incluido), chave, f"{self.url}/r.git")
        for onde, valor in ((chave, f"{self.url}/r.git"), ("include.path", incluido)):
            with self.subTest(onde=onde):
                self.copia(onde, valor)
                self.confere(certo=False, dito=dito)
                self.git("config", "--unset", onde, cwd=self.rep)
        self.copia("extensions.worktreeConfig", "true")
        self.git("config", "--worktree", chave, f"{self.url}/r.git", cwd=self.rep)
        self.confere(certo=False, dito=dito)

    def test_segundo_endereco_da_copia(self):
        self.copia("fetch.bundleURI", f"{self.desvio}/pacote")
        self.confere(certo=False, dito="fetch.bundleuri")
        self.assertEqual(self.estranho, [])
        self.git_comum(*BUSCAR)
        self.assertTrue(self.estranho, "o git comum não foi ao segundo endereço; o caso não prova nada")

    def test_endereco_trocado_pelo_usuario_vale(self):
        self.git("config", "remote.origin.url", "apelido:r.git", cwd=self.rep)
        self.do_usuario(f"url.{self.url}/.insteadOf", "apelido:")
        self.confere()

    def test_mapa_de_branches_da_copia(self):
        self.git("push", "-q", str(self.nu), "develop:refs/heads/outra", cwd=self.autor)
        self.git("config", "remote.origin.fetch", f"+refs/heads/outra:{ORIGIN}", cwd=self.rep)
        self.confere()
        self.git("config", "remote.origin.fetch", "+refs/heads/develop:refs/heads/tomada", cwd=self.rep)
        self.confere()
        self.assertEqual(self.git("for-each-ref", "refs/heads/tomada", cwd=self.rep), "")

    # o usuário e as falhas

    def test_proxy_do_usuario_vale(self):
        self.do_usuario("http.proxy", self.desvio)
        for ferramenta in (self.buscar, self.abrir):
            self.estranho.clear()
            self.assertFalse(ferramenta()[0])
            self.assertTrue(self.estranho, "a busca não passou pelo proxy do usuário")

    def test_lista_de_protocolos_de_quem_chama(self):
        self.por_ssh()
        with mock.patch.dict(os.environ, {"GIT_ALLOW_PROTOCOL": "https"}):
            self.assertEqual(self.buscar(), (False, ""))  # o ssh que só quem chama barrou não é transporte a trocar
        self.assertFalse(self.usou.exists())

    def test_config_que_nao_se_le(self):
        for leituras in ([None, ([], [], {})], [([], [], {}), None]):  # basta uma das duas falhar
            with self.subTest(leituras=leituras), mock.patch.object(fsa.fp, "por_escopo", side_effect=leituras):
                self.assertEqual(self.rodada().git_do_projeto(["rev-parse", "HEAD"]), (128, "a config do projeto não pôde ser lida"))
        (self.rep / ".git" / "config").write_text("[quebrada\n", encoding="utf-8")
        deu, dito = self.buscar()
        self.assertFalse(deu)
        self.assertIn("a config do projeto não pôde ser lida", dito)

    def test_leitura_que_nao_termina_ou_nao_roda(self):
        r = self.rodada()
        with mock.patch.object(fsa, "git_da_copia", side_effect=OSError("sem git")):
            self.assertEqual(r.git_do_projeto(BUSCAR), (-1, "sem git"))
        with mock.patch.object(fsa, "git_da_copia", side_effect=subprocess.TimeoutExpired("git", 1)):
            self.assertEqual(r.git_do_projeto(BUSCAR), (None, "prazo do passo"))
            r.fim = time.monotonic() - 1
            with self.assertRaises(fsa.Prazo):
                r.git_do_projeto(BUSCAR)


if __name__ == "__main__":
    unittest.main()
