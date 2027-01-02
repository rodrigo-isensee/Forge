"""FORGE-COPIA-DEFEITOS-TRIADOS, conserto 7 (v052 E900.981; I2312-0620): no disparo e na retomada, o hook `agentes` recusa a
cópia "já criada" cujos objetos do git vêm de outra pasta: `.git/objects` por link, link dentro dele ou `info/alternates` para
fora da base da ferramenta; ou não se deixam examinar. A cópia comum, a worktree e a cópia que lê da base (`forge-copia base`)
seguem aceitas, também com o git apagando pastas de objetos durante a leitura.

O hook roda no processo limpo do `Cenario` do `test_agentes_copia_some`; as bordas do arquivo, na função."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_agentes_copia_some as some  # noqa: E402
from ambiente_git import remoto_sem_manutencao, sem_git_herdado, sem_manutencao  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

COBRE = ("bin/forge-copia",)
agentes, git = some.agentes, some.git
BASE = "0123456789abcdef.git"
FORGE_COPIA = Path(__file__).resolve().parent.parent / "bin" / "forge-copia"
ILEGIVEL = "não deixa conferir os objetos"


class CopiaClone(some.Cenario):
    """A cópia do brief é um clone próprio, na branch do brief, ao lado de `outra`, o clone de outro agente."""

    def setUp(self):
        super().setUp()
        self.apagar_a_copia()
        self.outra = self.clonar(self.copia.with_name("p1-outra"))
        self.clonar(self.copia)
        self.objetos = self.copia / ".git" / "objects"
        self.estado = self.projeto / "home" / ".local" / "state"

    def clonar(self, destino, *opcoes):
        git(self.projeto, "clone", "-q", "--no-hardlinks", *opcoes, "-b", some.BRANCH, str(self.projeto), str(destino))
        return destino

    def por_link(self, alvo, link):
        """Troca `link` por um link para `alvo`; o git segue lendo a cópia, na branch certa."""
        shutil.rmtree(link)
        link.symlink_to(alvo)
        self.assertEqual(git(self.copia, "branch", "--show-current"), some.BRANCH)
        git(self.copia, "log", "-1")

    def criar_base(self, raiz):
        base = raiz / "forge" / "objetos" / BASE
        base.parent.mkdir(parents=True)
        git(self.projeto, "clone", "-q", "--bare", "--no-hardlinks", str(self.projeto), str(base))
        remoto_sem_manutencao(base)
        return base

    def emprestar(self, *linhas):
        (self.objetos / "info" / "alternates").write_text("".join(f"{linha}\n" for linha in linhas), encoding="utf-8")

    def recusado_por_objetos(self, r, causa="usa objetos de outra pasta"):
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("R-BRIEF", r.stderr)
        self.assertIn(str(self.copia)[-56:], r.stderr)
        self.assertIn(causa, r.stderr)
        self.assertIn("renomeie-a e crie outra no mesmo caminho com `forge-copia clone`: o brief segue valendo\n", r.stderr)  # sem corte


class Recusa(CopiaClone):
    def test_objects_por_link_recusa_o_disparo_e_a_retomada(self):
        self.por_link(self.outra / ".git" / "objects", self.objetos)
        sha = self.selar()
        self.recusado_por_objetos(self.disparar())
        self.recusado_por_objetos(self.retomar(sha))

    def test_pasta_de_dentro_por_link_recusa(self):
        self.por_link(self.outra / ".git" / "objects" / "pack", self.objetos / "pack")
        self.selar()
        self.recusado_por_objetos(self.disparar())

    def test_alternates_para_outra_copia_recusa(self):
        """A forma do `git clone --shared` e do `--reference`."""
        shutil.rmtree(self.copia)
        self.clonar(self.copia, "--shared")
        self.selar()
        self.recusado_por_objetos(self.disparar())

    def test_base_e_outra_copia_juntas_recusa(self):
        self.emprestar(self.criar_base(self.estado) / "objects", self.outra / ".git" / "objects")
        self.selar()
        self.recusado_por_objetos(self.disparar())

    def test_a_correcao_da_mensagem_resolve_com_o_mesmo_brief(self):
        """Renomeada a recusada e criada outra no mesmo caminho pelo `forge-copia clone`, o brief já selado passa."""
        (self.projeto / ".forge" / "config.json").write_text("{}\n", encoding="utf-8")  # as cópias do projeto ficam em .forge/wt
        self.emprestar(self.outra / ".git" / "objects")
        sha = self.selar()
        self.recusado_por_objetos(self.disparar())
        self.copia.rename(self.copia.with_name("p1-tech-lead-recusada"))
        r = subprocess.run([sys.executable, "-I", str(FORGE_COPIA), "clone", str(self.copia), "--branch", some.BRANCH, "--papel", "tech-lead",
                            "--origem", self.projeto.as_uri()], cwd=self.projeto, capture_output=True, text=True, timeout=120,
                           env=sem_manutencao(sem_git_herdado(**some.GIT, HOME=str(self.projeto / "home"), XDG_STATE_HOME="")))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.liberado(self.disparar())
        self.liberado(self.retomar(sha))

    def test_objetos_que_nao_se_examinam_recusam(self):
        """A leitura que falha (o `alternates` é uma pasta) e o conteúdo malformado (byte NUL no fim do caminho): antes, liberavam."""
        alternates = self.objetos / "info" / "alternates"
        sha = self.selar()
        alternates.mkdir()
        self.recusado_por_objetos(self.disparar(), ILEGIVEL)
        self.recusado_por_objetos(self.retomar(sha), ILEGIVEL)
        alternates.rmdir()
        alternates.write_bytes(f"{self.outra}/.git/objects\0\n".encode())
        self.recusado_por_objetos(self.disparar(), ILEGIVEL)
        self.recusado_por_objetos(self.retomar(sha), ILEGIVEL)

    def test_git_por_link_segue_recusado(self):
        self.por_link(self.outra / ".git", self.copia / ".git")
        self.selar()
        self.recusado(self.disparar())


class Aceita(CopiaClone):
    def test_clone_comum(self):
        self.selar()
        self.liberado(self.disparar())

    def test_worktree(self):
        shutil.rmtree(self.copia)
        git(self.projeto, "worktree", "add", "-q", str(self.copia), some.BRANCH)
        self.assertFalse(agentes.objetos_de_fora(str(self.copia)))  # sem o erro que o hook liberaria
        self.selar()
        self.liberado(self.disparar())

    def test_clone_com_a_base_da_ferramenta(self):
        base = self.criar_base(self.estado)
        shutil.rmtree(self.copia)
        self.clonar(self.copia, "--reference", str(base))
        self.assertEqual((self.objetos / "info" / "alternates").read_text(encoding="utf-8"), f"{base}/objects\n")
        sha = self.selar()
        self.liberado(self.disparar())
        self.liberado(self.retomar(sha))


class Bordas(CopiaClone):
    """`objetos_de_fora`, no processo, com a pasta de estado do cenário."""

    def fora(self, **env):
        with mock.patch.dict(os.environ, {"HOME": str(self.projeto / "home"), "XDG_STATE_HOME": "", **env}):
            return agentes.objetos_de_fora(str(self.copia))

    def problema(self, hook):
        with mock.patch.dict(os.environ, {"HOME": str(self.projeto / "home"), "XDG_STATE_HOME": ""}):
            return agentes.problema_nos_objetos(hook, str(self.copia))

    def test_alternates_vazio_ou_so_comentario_aceita(self):
        """O sandbox deixa um `alternates` vazio no repositório: não empresta nada."""
        self.emprestar()
        self.assertFalse(self.fora())
        self.emprestar("# nota", "")
        self.assertFalse(self.fora())

    def test_base_no_estado_do_xdg_aceita_e_no_outro_recusa(self):
        self.emprestar(self.criar_base(self.projeto / "xdg") / "objects")
        self.assertFalse(self.fora(XDG_STATE_HOME=str(self.projeto / "xdg")))
        self.assertTrue(self.fora())

    def test_nome_fora_da_forma_da_base_recusa(self):
        objetos = self.estado / "forge" / "objetos"
        for alvo in (objetos / "qualquer.git" / "objects", objetos / BASE / "outra", objetos / "x" / BASE / "objects",
                     objetos / BASE / "objects" / "pack"):
            with self.subTest(alvo=alvo.relative_to(objetos)):
                alvo.mkdir(parents=True)
                self.emprestar(alvo)
                self.assertTrue(self.fora())

    def test_base_por_link_para_outra_copia_recusa(self):
        base = self.estado / "forge" / "objetos" / BASE
        base.parent.mkdir(parents=True)
        base.symlink_to(self.outra / ".git")
        self.emprestar(base / "objects")
        self.assertTrue(self.fora())

    def test_caminho_relativo_conta_a_partir_de_objects(self):
        self.emprestar(os.path.relpath(self.outra / ".git" / "objects", self.objetos))
        self.assertTrue(self.fora())
        self.emprestar(os.path.relpath(self.criar_base(self.estado) / "objects", self.objetos))
        self.assertFalse(self.fora())

    def test_alternates_que_nao_e_arquivo_ou_nao_e_texto_recusa(self):
        alternates = self.objetos / "info" / "alternates"
        alternates.write_bytes(b"/x/\xff\n")
        self.assertTrue(self.fora())
        alternates.unlink()
        os.mkfifo(alternates)
        self.assertTrue(self.fora())

    def test_arquivo_por_link_recusa(self):
        """O `alternates` e o objeto solto por link: o link em qualquer nível conta."""
        solto = next(p for p in self.objetos.glob("??/*"))
        for link in (self.objetos / "info" / "alternates", solto):
            with self.subTest(link=link.name):
                guardado = link.read_bytes() if link.exists() else None
                link.unlink(missing_ok=True)
                link.symlink_to(self.outra / ".git" / "HEAD")
                self.assertTrue(self.fora())
                link.unlink()
                if guardado is not None:
                    link.write_bytes(guardado)
        self.assertFalse(self.fora())

    def test_pasta_que_some_na_leitura_nao_recusa(self):
        """O `git gc` ao lado apaga pastas durante a leitura: a que sumiu não tem link."""
        self.assertFalse(agentes.tem_link(str(Path(tempfile.gettempdir()) / "forge-pasta-que-nao-existe")))

    def test_pasta_listada_que_some_antes_de_ser_lida_nao_recusa(self):
        """A corrida inteira: cada pasta de objetos soltos some entre a listagem do pai e a leitura dela, sem erro registrado.
        O nome do commit muda com a data e pode cair na pasta da árvore vazia (4b); o objeto de conteúdo fixo garante a segunda."""
        git(self.copia, "hash-object", "-w", str(self.projeto / ".forge" / "versao"))
        abrir, somem = os.scandir, []

        def corrida(pasta):
            if isinstance(pasta, str) and len(Path(pasta).name) == 2:  # o rmtree lista pelo descritor
                shutil.rmtree(pasta)
                somem.append(pasta)
            return abrir(pasta)
        hook = some.Falso(self.projeto)
        with mock.patch.object(agentes.os, "scandir", corrida):
            self.assertIsNone(self.problema(hook))
        self.assertGreaterEqual(len(somem), 2)
        self.assertEqual(hook.erros, [])

    def test_pastas_fundas_demais_recusam_e_registram(self):
        hook = some.Falso(self.projeto)
        with mock.patch.object(agentes, "tem_link", side_effect=RecursionError("fundo")):
            self.assertEqual(self.problema(hook), ILEGIVEL)
        self.assertEqual(len(hook.erros), 1)


if __name__ == "__main__":
    unittest.main()
