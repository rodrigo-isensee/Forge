"""v049 E1.3707: gravar, trocar de branch e buscar, nos comandos de atualizar, não entram no repositório aninhado do projeto.

Tudo em repositório de brinquedo no TMPDIR: a isca só cria um arquivo-marca. Cada teste confere antes, com o git comum, que a
isca funciona naquela montagem; depois, que o código do Forge não a roda."""
import importlib.machinery
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
sys.path.insert(0, str(RAIZ / "bin"))
import forge_sempre_atual as fsa  # noqa: E402
import forge_versoes as fv  # noqa: E402
from ambiente_git import sem_git_herdado, sem_manutencao  # noqa: E402

QUEM = "[user]\n\tname = t\n\temail = t@t\n"
NOVA = "9.9.9"


def carregar(nome):
    carregador = importlib.machinery.SourceFileLoader(nome.replace("-", "_") + "_grava_neutro", str(RAIZ / "bin" / nome))
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader(carregador.name, carregador))
    carregador.exec_module(modulo)
    return modulo


class Aninhado(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.atualizar, cls.upgrade = carregar("forge-atualizar"), carregar("forge-upgrade")

    def setUp(self):
        """O projeto na branch `trabalho`, com o aninhado `sub` registrado, e a `develop` com o app.txt diferente."""
        self.tmp = Path(tempfile.mkdtemp(prefix="grava-neutro-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.config = self.tmp / "gitconfig"
        self.config.write_text(QUEM, encoding="utf-8")
        ambiente = mock.patch.dict(os.environ, sem_git_herdado(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=str(self.config),
                                                                  FORGE_SEM_DOUTOR="1"), clear=True)
        ambiente.start()
        self.addCleanup(ambiente.stop)
        self.marca, self.isca = self.tmp / "marca", self.tmp / "isca.sh"
        self.isca.write_text(f'#!/bin/sh\n: > "{self.marca}"\nexec cat\n', encoding="utf-8")
        self.isca.chmod(0o755)
        self.hora = 0
        self.proj, self.sub = self.tmp / "proj", self.tmp / "proj" / "sub"
        for pasta in (self.proj, self.sub):
            self.git("init", "-q", "-b", "trabalho", str(pasta), em=self.tmp)
            (pasta / "app.txt").write_text("base\n", encoding="utf-8")
        self.git("add", "app.txt", em=self.sub)
        self.git("commit", "-q", "-m", "base", em=self.sub)
        (self.proj / ".gitmodules").write_text('[submodule "sub"]\n\tpath = sub\n\turl = ./sub\n', encoding="utf-8")
        (self.proj / ".forge").mkdir()
        (self.proj / ".forge" / "versao").write_text("0.0.0\n", encoding="utf-8")
        self.git("add", ".gitmodules", ".forge/versao", "app.txt", "sub")
        self.git("commit", "-q", "-m", "base")
        self.git("submodule", "absorbgitdirs")
        self.git("config", "submodule.sub.active", "true")
        self.git("switch", "-q", "-c", "develop")
        self.gravar("app.txt", "develop\n")
        self.git("switch", "-q", "trabalho")

    def git(self, *args, em=None, ok=True):
        """O git comum da montagem e do controle da isca."""
        r = subprocess.run(["git", *args], cwd=em or self.proj, capture_output=True, text=True, errors="surrogateescape",
                           env=sem_manutencao(), stdin=subprocess.DEVNULL, timeout=60)
        if ok:
            self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def gravar(self, nome, texto, em=None):
        ((em or self.proj) / nome).write_text(texto, encoding="utf-8")
        self.git("commit", "-q", "-m", f"muda {nome}", "--", nome, em=em)

    def armar(self, chave="clean"):
        """O filtro com a isca na config do aninhado."""
        gitdir = Path(self.git("rev-parse", "--absolute-git-dir", em=self.sub))
        self.git("config", f"filter.x.{chave}", str(self.isca), em=self.sub)
        (gitdir / "info").mkdir(exist_ok=True)
        (gitdir / "info" / "attributes").write_text("* filter=x\n", encoding="utf-8")

    def velho(self):
        """Horário novo a cada vez: o git só relê o arquivo do aninhado quando o horário dele não é o guardado."""
        self.hora += 1
        os.utime(self.sub / "app.txt", (self.hora, self.hora))

    def confere_isca(self, *args, ok=True):
        self.velho()
        self.git(*args, ok=ok)
        self.assertTrue(self.marca.exists(), f"a isca não rodou no git comum: {args}")
        self.marca.unlink()
        self.velho()

    def nao_rodou(self):
        self.assertFalse(self.marca.exists(), "o aninhado foi aberto")

    def clone_da_develop(self):
        """O remoto do projeto, com a `develop` à frente."""
        dono = self.tmp / "dono"
        self.git("clone", "-q", "-b", "develop", str(self.proj), str(dono))
        self.git("remote", "add", "origin", str(dono))
        return dono


class Gravar(Aninhado):
    def upgrade_com_migracao(self, grava="(p / 'novo.txt').write_text('x')"):
        """O `main()` inteiro do forge-upgrade, da leitura do estado ao último commit, com uma migração de brinquedo que faz o que
        `grava` diz e toca o arquivo do aninhado. Devolve o que o comando disse."""
        raiz = self.tmp / "forge"
        (raiz / "migrations" / "0.0.1").mkdir(parents=True)
        (raiz / "migrations" / "0.0.1" / "migrar").write_text(
            f"import os, sys\nfrom pathlib import Path\np = Path(sys.argv[1])\n{grava}\n"
            "os.utime(p / 'sub' / 'app.txt', (999, 999))\n", encoding="utf-8")
        with mock.patch.object(self.upgrade, "RAIZ", raiz), mock.patch("builtins.print") as dito, \
                mock.patch.object(sys, "argv", ["forge-upgrade", "--ate", "0.0.1", str(self.proj)]):
            self.upgrade.main()
        return "\n".join(str(c.args[0]) for c in dito.call_args_list)

    def sub_em_outro_commit(self):
        """A branch `trabalho` registra um commit do aninhado que a `develop` não tem; devolve o que a `develop` registra."""
        self.gravar("app.txt", "outro\n", em=self.sub)
        self.git("add", "sub")
        self.git("commit", "-q", "-m", "aponta outro")
        self.assertNotEqual(self.git("rev-parse", "develop:sub"), self.git("rev-parse", "HEAD:sub"))
        return self.git("rev-parse", "develop:sub")

    def so_o_sub_ficou_de_fora(self, registrado, dito):
        """O commit do aninhado não mudou no projeto, a pasta dele ficou como estava e o comando avisou numa linha só."""
        self.assertEqual(self.git("branch", "--show-current"), "forge/upgrade-0.0.1")
        self.assertEqual(self.git("show", "HEAD:.forge/versao"), "0.0.1")
        self.assertEqual(self.git("rev-parse", "HEAD:sub"), registrado)
        self.assertEqual((self.sub / "app.txt").read_text(encoding="utf-8"), "outro\n")
        self.assertEqual(self.git("status", "--porcelain"), "M sub")  # sem o espaço da ponta, que o `git` daqui apara
        avisos = [linha for linha in dito.splitlines() if "git submodule update" in linha]
        self.assertEqual(len(avisos), 1, dito)
        self.assertIn(": sub.", avisos[0])

    def test_upgrade_conclui_quando_so_o_commit_do_aninhado_difere(self):
        """A migração não tem nada a mudar: sem commit dela, e a versão fica gravada."""
        registrado = self.sub_em_outro_commit()
        dito = self.upgrade_com_migracao(grava="")
        self.so_o_sub_ficou_de_fora(registrado, dito)
        self.assertEqual(self.git("log", "--format=%s", "develop..HEAD"), "chore(forge): registra versão 0.0.1")

    def test_upgrade_com_migracao_deixa_de_fora_o_commit_do_aninhado(self):
        registrado = self.sub_em_outro_commit()
        dito = self.upgrade_com_migracao()
        self.so_o_sub_ficou_de_fora(registrado, dito)
        self.assertEqual(self.git("diff", "--name-only", "develop", "HEAD").split(), [".forge/versao", "novo.txt"])

    def test_upgrade_conclui_quando_a_develop_ja_tem_a_versao(self):
        """Nem a migração nem a versão mudam algo: nenhum commit, e o comando conclui."""
        self.git("switch", "-q", "develop")
        self.gravar(".forge/versao", "0.0.1\n")
        self.git("switch", "-q", "trabalho")
        registrado = self.sub_em_outro_commit()
        self.so_o_sub_ficou_de_fora(registrado, self.upgrade_com_migracao(grava=""))
        self.assertEqual(self.git("log", "--format=%s", "develop..HEAD"), "")

    def aviso(self):
        with mock.patch("builtins.print") as dito:
            self.upgrade.avisar_aninhados(self.proj)
        return [str(c.args[0]) for c in dito.call_args_list]

    def test_aviso_so_fala_do_commit_e_nao_entra_no_aninhado(self):
        """Arquivo mudado, do projeto ou de dentro do aninhado, não é troca de commit; com e sem aninhado registrado."""
        self.armar()
        self.confere_isca("diff-files", "--name-only", "sub")
        (self.sub / "app.txt").write_text("mexido\n", encoding="utf-8")
        (self.proj / "app.txt").write_text("mexido\n", encoding="utf-8")
        self.assertEqual(self.aviso(), [])
        self.nao_rodou()
        self.git("rm", "-q", "--cached", "sub")
        self.assertEqual(self.aviso(), [])

    def test_aviso_nao_sai_com_a_pasta_vazia_nem_apagada(self):
        """Submódulo que a pessoa não baixou não está em outro commit."""
        shutil.rmtree(self.sub)
        self.assertEqual(self.aviso(), [])
        self.sub.mkdir()
        self.assertEqual(self.aviso(), [])

    def test_aviso_sai_numa_linha_com_qualquer_nome(self):
        """O nome da pasta não abre linha nova na saída, que o `forge atualizar` lê."""
        nomes = ["*", "a\n  gh pr create x", os.fsdecode(b"b\xe9")]
        for nome in nomes:
            self.git("init", "-q", str(self.proj / nome))
            self.gravar_novo(self.proj / nome, "um")
            self.git("add", "--", f":(literal){nome}")
        self.assertEqual(self.aviso(), [])
        for nome in nomes:
            self.gravar_novo(self.proj / nome, "dois")
        (dito,) = self.aviso()
        self.assertIn(": *, a?  gh pr create x, b?. ", dito)
        self.assertEqual(len(dito.splitlines()), 1)

    def gravar_novo(self, pasta, texto):
        (pasta / "app.txt").write_text(texto, encoding="utf-8")
        self.git("add", "app.txt", em=pasta)
        self.git("commit", "-q", "-m", texto, em=pasta)

    def test_upgrade_com_migracao_nao_entra_no_aninhado(self):
        self.armar()
        self.confere_isca("switch", "-c", "comum", "develop")
        self.confere_isca("add", "-A")
        self.confere_isca("status", "--porcelain")
        self.git("switch", "-q", "trabalho")
        self.velho()
        self.assertNotIn("submódulo", self.upgrade_com_migracao())
        self.nao_rodou()
        self.assertEqual(self.git("log", "--format=%s", "-2").splitlines(),
                         ["chore(forge): registra versão 0.0.1", "chore(forge): migração 0.0.1"])
        self.assertEqual(self.git("show", "--name-only", "--format=", "HEAD~1").split(), ["novo.txt"])

    def test_aninhado_de_nome_incomum_fica_fora_e_o_resto_entra(self):
        """O nome sai do índice como está: nem o curinga nem o byte que não é UTF-8 mudam o que entra no commit."""
        nomes = [os.fsdecode(b"s[u]b\xe9 x"), "*"]
        for nome in nomes:
            shutil.copytree(self.sub, self.proj / nome, ignore=shutil.ignore_patterns(".git"))
            self.git("init", "-q", str(self.proj / nome))
            self.git("add", "app.txt", em=self.proj / nome)
            self.git("commit", "-q", "-m", "base", em=self.proj / nome)
            self.git("add", "--", f":(literal){nome}")
        self.git("commit", "-q", "-m", "aninhados")
        for nome in nomes:
            self.git("config", "filter.x.clean", str(self.isca), em=self.proj / nome)
            (self.proj / nome / ".git" / "info" / "attributes").write_text("* filter=x\n", encoding="utf-8")
            os.utime(self.proj / nome / "app.txt", (5, 5))
        (self.proj / "novo.txt").write_text("x", encoding="utf-8")
        self.upgrade.preparar_tudo(self.proj / ".forge")  # o projeto numa subpasta do repositório: vale o repositório inteiro
        self.nao_rodou()
        self.assertEqual(self.git("diff", "--cached", "--name-only"), "novo.txt")


class TrocarDeBranch(Aninhado):
    def test_troca_de_branch_nao_desce_ao_aninhado(self):
        """Mesmo quando a config do usuário manda descer."""
        self.gravar("app.txt", "outro\n", em=self.sub)
        self.git("add", "sub")
        self.git("commit", "-q", "-m", "aponta outro")
        self.armar("smudge")
        self.config.write_text(QUEM + "[submodule]\n\trecurse = true\n", encoding="utf-8")
        for nome, troca in (("upgrade", lambda: self.upgrade.git(self.proj, "switch", "-q", "--no-track", "-c", "a", "develop")),
                            ("atualizar", lambda: fv.git(self.proj, "checkout", "-q", "-B", "b", "develop"))):
            with self.subTest(nome):
                troca()
                self.nao_rodou()
                self.assertEqual((self.sub / "app.txt").read_text(encoding="utf-8"), "outro\n")
                self.git("switch", "-q", "--no-recurse-submodules", "trabalho")
        self.git("switch", "-q", "develop")  # sem `confere_isca`: com o horário mudado, o git comum recusaria a troca
        self.assertTrue(self.marca.exists(), "a isca não rodou no git comum")


class Conflito(Aninhado):
    def integrar(self, arquivo, confirma):
        """A `develop` do remoto e a branch do upgrade mudaram o mesmo arquivo."""
        dono = self.clone_da_develop()
        self.gravar(arquivo, "1.0.0\n", em=dono)
        self.git("switch", "-q", "-c", f"forge/upgrade-{NOVA}")
        self.gravar(arquivo, f"{NOVA}\n")
        self.armar()
        self.git("fetch", "-q", "origin", "develop")
        self.git("merge", "origin/develop", ok=False)
        self.confere_isca("diff", "--name-only", "--diff-filter=U")
        self.git("merge", "--abort")
        self.velho()
        with mock.patch("builtins.print") as dito, mock.patch.object(self.atualizar, "confirmar", return_value=confirma):
            deu = self.atualizar.integrar_develop(self.proj, NOVA)
        self.nao_rodou()
        return deu, "\n".join(str(c.args[0]) for c in dito.call_args_list)

    def test_conflito_desfeito_nao_entra_no_aninhado(self):
        deu, dito = self.integrar("app.txt", False)
        self.assertFalse(deu)
        self.assertIn("deu conflito em: app.txt.", dito)

    def test_conflito_resolvido_nao_entra_no_aninhado(self):
        self.assertTrue(self.integrar(".forge/versao", True)[0])
        self.assertEqual(self.git("show", "HEAD:.forge/versao"), NOVA)


class Buscar(Aninhado):
    def setUp(self):
        super().setUp()
        self.dono = self.clone_da_develop()
        self.isca.write_text(f'#!/bin/sh\n: > "{self.marca}"\nexit 1\n', encoding="utf-8")  # o `cat` deixaria a busca à espera
        for chave, valor in (("url", str(self.dono)), ("fetch", "+refs/heads/*:refs/remotes/origin/*"), ("uploadpack", str(self.isca))):
            self.git("config", f"remote.origin.{chave}", valor, em=self.sub)
        self.git("config", "submodule.sub.fetchRecurseSubmodules", "true")  # nem a config do projeto nem a do usuário mandam descer
        self.config.write_text(QUEM + "[fetch]\n\trecurseSubmodules = true\n", encoding="utf-8")
        self.avancar(1)
        self.confere_isca("fetch", "-q", "origin", "develop", ok=False)
        self.avancar(2)

    def avancar(self, numero):
        """O remoto passa a apontar outro commit do aninhado."""
        self.git("update-index", "--cacheinfo", f"160000,{str(numero) * 40},sub", em=self.dono)
        self.git("commit", "-q", "-m", f"aponta {numero}", em=self.dono)

    def chegou(self):
        self.assertEqual(self.git("rev-parse", "origin/develop"), self.git("rev-parse", "HEAD", em=self.dono))

    def test_busca_do_atualizar_nao_desce_ao_aninhado(self):
        deu = self.atualizar.buscar_develop(self.proj)
        self.nao_rodou()
        self.assertTrue(deu)
        self.chegou()

    def test_busca_da_abertura_nao_desce_ao_aninhado(self):
        rodada = mock.Mock(projeto=str(self.proj), res={"k": {"resultado": "em_dia"}}, estado={"bom": {"k": {"versao": "0.0.0"}}},
                           escopos=[{"escopo": "local", "projeto": str(self.proj), "chave": "k", "versao": "0.0.0", "install": "x"}])

        def git_do_projeto(args, _prazo=None):
            r = subprocess.run(["git", "-C", str(self.proj), *args], capture_output=True, text=True, env=sem_manutencao(),
                               stdin=subprocess.DEVNULL, timeout=60)
            return r.returncode, r.stdout
        rodada.git_do_projeto = git_do_projeto
        fsa.Rodada.modelo(rodada, [])
        self.nao_rodou()
        self.chegou()


if __name__ == "__main__":
    unittest.main()
