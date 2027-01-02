"""`forge-check parecer publicar` (v052 E900.1817): cópia íntegra publica a aprovação, cópia que não confere recusa; o reprovado não
espera a conferência. Sem rede: o `gh` falso do test_forge_pareceres e o origin falso do test_forge_copia_base; tudo em pasta temporária."""
import os
import subprocess
import sys
import unittest
import zlib
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_forge_copia_base as copias  # noqa: E402 - os módulos, não as classes: os testes deles não rodam aqui de novo
import test_forge_pareceres as pareceres  # noqa: E402
from ambiente_git import sem_manutencao  # noqa: E402

fp = pareceres.fp
RECUSA = "a cópia não passou na conferência do git.*já gravado: nada$"


class Integra(pareceres.GhFalso):
    """A cópia do GhFalso com um arquivo no commit do PR."""

    def setUp(self):
        super().setUp()
        (self.repo / "a.md").write_text("um\n", encoding="utf-8")
        self.git("add", "a.md")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "a")
        self.sha, self.blob = self.git("rev-parse", "HEAD"), self.git("rev-parse", "HEAD:a.md")
        self.estado(prs=[self.estado()["prs"][0] | {"headRefOid": self.sha}])

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.repo, env=sem_manutencao(self.env), capture_output=True, text=True,
                              check=True).stdout.strip()

    def copia_que_nao_confere(self):
        """Deixa `self.repo` como uma cópia que não confere."""
        solto = self.repo / ".git" / "objects" / self.blob[:2] / self.blob[2:]
        solto.parent.mkdir(exist_ok=True)
        solto.unlink(missing_ok=True)
        solto.write_bytes(zlib.compress(b"blob 5\0dois\n"))

    def publicar(self, veredito="aprovado"):
        return fp().publicar(str(self.repo), "review", veredito, pareceres.parecer(self.sha, veredito), self.sha,
                             pareceres.BRANCH, 0, 0, ["review"])

    def recusa(self, veredito="aprovado"):
        with self.assertRaisesRegex(fp().Recusa, RECUSA) as e:
            self.publicar(veredito)
        self.assertFalse([c for c in self.chamadas() if "POST" in c], "gravou")
        return str(e.exception)

    def git_que_demora(self):
        """Um `git` no PATH que não termina a conferência no prazo."""
        falso = self.bin / "git"
        falso.write_text('#!/bin/sh\nfor a; do [ "$a" = fsck ] && exec sleep 20; done\nexec /usr/bin/git "$@"\n', encoding="utf-8")
        falso.chmod(0o755)

    def test_copia_que_nao_confere_recusa_e_diz_o_que_fazer(self):
        self.copia_que_nao_confere()
        for veredito in ("aprovado", "riscos-aceitos"):
            with self.subTest(veredito):
                self.assertIn("forge-copia clone", self.recusa(veredito))

    def test_copia_que_nao_confere_recusa_em_outro_formato(self):
        self.git("repack", "-adq")
        self.assertEqual(len(list((self.repo / ".git" / "objects" / "pack").glob("*.pack"))), 1)
        self.copia_que_nao_confere()
        self.recusa()

    def test_copia_que_nao_confere_recusa_em_outro_ambiente(self):
        self.copia_que_nao_confere()
        lista = self.tmp / "lista"
        lista.write_text(self.blob + "\n", encoding="utf-8")
        self.git("config", "fsck.skipList", str(lista))
        self.recusa()

    def test_prazo_vencido_recusa(self):
        self.git_que_demora()
        with mock.patch.object(fp(), "PRAZO_DA_CONFERENCIA", 0.5):
            self.recusa()

    def test_o_prazo_e_proprio_e_so_da_conferencia(self):
        prazos, rodar = {}, subprocess.run

        def anotar(args, **kw):
            prazos.setdefault("fsck" in args, set()).add(kw.get("timeout"))
            return rodar(args, **kw)
        with mock.patch.object(fp().subprocess, "run", anotar):
            self.publicar()
        self.assertEqual(prazos.get(True), {120})
        self.assertNotIn(120, prazos[False])

    def test_reprovado_nao_paga_a_conferencia(self):
        self.copia_que_nao_confere()
        try:
            agregado = self.publicar("reprovado")[1]
        except fp().Recusa as e:
            self.fail(f"o reprovado esperou a conferência: {e}")
        self.assertEqual(agregado, ("pending", "faltam: parecer-review"))

    def test_copia_integra_publica(self):
        self.assertEqual(self.publicar()[1], ("success", "todos os exigidos"))
        self.git("repack", "-adq")
        self.assertEqual(self.publicar()[1], ("success", "todos os exigidos"))


class CopiaDoForgeCopia(copias.Base):
    """A cópia íntegra que o `forge-copia clone` cria publica, sem a base de objetos e com ela."""

    def publicar_da_copia(self):
        destino = self.home / ".forge-contrib" / "copia"
        rc, saida = self.rodar("clone", str(destino), "--branch", pareceres.BRANCH, "--origem", str(self.principal))
        self.assertEqual(rc, 0, saida)
        self.git(destino, "remote", "set-url", "origin", copias.URL)  # o clone falso deixa o remoto local
        gh = pareceres.GhFalso()
        self.addCleanup(gh.doCleanups)
        gh.setUp()
        sha = self.git(destino, "rev-parse", "HEAD").stdout.strip()
        gh.estado(prs=[gh.estado()["prs"][0] | {"headRefOid": sha}])
        (self.home / ".forge-contrib" / ".forge" / "run").mkdir(parents=True)
        with mock.patch.dict(os.environ, {"HOME": str(self.home)}):
            _, agregado = fp().publicar(str(destino), "review", "aprovado", pareceres.parecer(sha), sha, pareceres.BRANCH, 0, 0, ["review"])
        self.assertEqual(agregado, ("success", "todos os exigidos"))
        return destino / ".git" / "objects" / "info" / "alternates"

    def test_sem_a_base_de_objetos_publica(self):
        self.assertFalse(self.publicar_da_copia().exists())

    def test_com_a_base_de_objetos_publica(self):
        rc, saida = self.rodar("base", "--atualizar")
        self.assertEqual(rc, 0, saida)
        self.assertIn(str(self.base), self.publicar_da_copia().read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
