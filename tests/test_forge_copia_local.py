"""bin/forge-copia clone sem rede (COPIA-SEM-REDE, v052 E900.1719, corte L1 de docs/arquitetura/copia-sem-rede.md): se o clone pela
rede falha, a cópia de trabalho nasce da base de objetos conferida, nunca do principal; as recusas não deixam pasta.

A rede que falta é o clone na URL do origin desviado para um repositório que não existe: o git de verdade falha e limpa o que criou.
O resto roda de verdade, pelo apoio do test_forge_copia_base (ambiente limpo, pasta de estado temporária, remoto nu local)."""
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_forge_copia_base as apoio  # noqa: E402 - o módulo, não as classes: os testes dele não rodam aqui de novo

MOD, REAL, URL = apoio.MOD, apoio.REAL, apoio.URL


class SemRede(apoio.Base):
    def setUp(self):
        super().setUp()
        (self.trabalho / "f.txt").write_text("do remoto\n")
        self.git(self.trabalho, "add", "f.txt")
        self.c2 = self.commit(self.trabalho, "c2")  # só no remoto e na base: o principal ficou no c1
        self.git(self.trabalho, "push", "-q", str(self.remoto), "develop")
        self.rede, self.depois = True, {}
        self.destino = self.home / ".forge-contrib" / "copia"

    def falso(self, cmd, *a, **kw):
        if not self.rede and "clone" in cmd and self.urls & set(cmd):
            self.todos.append(list(cmd))
            r = REAL([f"file://{self.tmp}/nao-existe" if x in self.urls else x for x in cmd], *a, **kw)
            self.depois.get("rede", lambda: None)()
            return r
        return super().falso(cmd, *a, **kw)

    def no_grupo(self, cmd, teto):
        """O git do modo sem rede, de verdade; `depois` é o ataque logo após o comando que tem a palavra."""
        rc = super().no_grupo(cmd, teto)
        for palavra, ataque in self.depois.items():
            if palavra in cmd:
                ataque()
        return rc

    def com_base(self):
        rc, err = self.rodar("base", "--atualizar")
        self.assertEqual(rc, 0, err)
        self.todos.clear()
        self.rede = False

    def clonar(self, *extra, falha=None, **env):
        return self.rodar("clone", str(self.destino), *(extra or ("--branch", "melhoria/x")), "--origem", str(self.principal),
                          falha=falha, **env)

    def da_copia(self, *a):
        return REAL(["git", "-C", str(self.destino), *a], env=self.env, capture_output=True, text=True).stdout.strip()

    def locais(self):
        return [c for c in self.todos if "--shared" in c]

    def assertSemCopia(self, rc, err, motivo, locais=0):
        self.assertEqual(rc, 1, err)
        self.assertIn(motivo, err)
        self.assertFalse(os.path.lexists(self.destino), "não sobra pasta")
        self.assertEqual(len(self.locais()), locais, "clone local")


class Nasce(SemRede):
    def test_a_copia_nasce_da_base_e_nada_vem_do_principal(self):
        self.com_base()
        plantado = self.commit(self.principal, "plantado")
        for ref in ("refs/heads/develop", "refs/remotes/origin/develop", "refs/remotes/origin/melhoria/x"):
            self.git(self.principal, "update-ref", ref, plantado)
        rc, err = self.clonar()
        self.assertEqual(rc, 0, err)
        self.assertEqual(self.da_copia("rev-parse", "HEAD"), self.c2, "o commit da base, não o do principal")
        self.assertEqual(self.da_copia("branch", "--show-current"), "melhoria/x")
        self.assertEqual((self.destino / "f.txt").read_text(), "do remoto\n")
        self.assertEqual((self.destino / ".git/objects/info/alternates").read_text(), f"{self.base}/objects\n")
        self.assertEqual(self.da_copia("remote", "get-url", "origin"), URL, "o envio vai ao origin, nunca à base")
        self.assertNotEqual(self.da_copia("cat-file", "-t", plantado), "commit")
        self.assertEqual(tuple(self.da_copia("config", "--local", c) for c in ("gc.auto", "maintenance.auto")), ("0", "false"))
        with mock.patch.dict(os.environ, self.env, clear=True):
            self.assertEqual(MOD.config_da_copia(["git", "-C", str(self.destino)]), (None, URL), "o varrer a lê como as outras")

    def test_a_linha_do_criei_diz_a_data_das_refs(self):
        self.com_base()
        os.utime(self.base / "config", (0, 86400))
        self.assertIn("(sem rede: da base de objetos, atualizada em 1970-01-02 00:00 UTC)", self.clonar()[1])
        self.destino = self.destino.with_name("outra")
        (self.base / "FETCH_HEAD").write_text("x\n")
        os.utime(self.base / "FETCH_HEAD", (0, 2 * 86400))
        self.assertIn("atualizada em 1970-01-03 00:00 UTC)", self.clonar()[1])
        self.destino = self.destino.with_name("terceira")
        (self.base / "FETCH_HEAD").write_text("")  # o que o fetch que falha deixa
        self.assertIn("atualizada em data desconhecida)", self.clonar()[1])

    def test_a_config_e_o_ambiente_de_quem_chama_nao_mudam_o_clone_local(self):
        self.com_base()
        config = self.tmp / "gitconfig"
        config.write_text(f'[url "{self.principal}"]\n\tinsteadOf = {self.base}\n')
        rc, err = self.clonar(GIT_CONFIG_GLOBAL=str(config), GIT_ALLOW_PROTOCOL="none")
        self.assertEqual(rc, 0, err)
        self.assertEqual(self.da_copia("rev-parse", "HEAD"), self.c2)
        com_file = [c for c in self.todos if "GIT_ALLOW_PROTOCOL=file" in c]
        self.assertEqual(com_file, self.locais(), "o protocolo file só no clone local")
        self.assertEqual(com_file[0][:2], ["/usr/bin/env", "-i"])

    def test_com_a_rede_o_clone_e_o_de_hoje(self):
        self.com_base()
        self.rede = True
        rc, err = self.clonar()
        self.assertEqual(rc, 0, err)
        self.assertEqual(self.locais(), [])
        self.assertNotIn("sem rede", err)


class Recusa(SemRede):
    def test_revisao_e_d2_saem_1_sem_pasta(self):
        self.com_base()
        for extra in (("--branch", "develop", "--revisao"), ("--d2",)):
            with self.subTest(extra=extra):
                self.assertSemCopia(*self.clonar(*extra), "pedem o commit do brief")

    def test_sem_base_sai_1_com_o_motivo(self):
        self.rede = False
        self.assertSemCopia(*self.clonar(), "não tem forge.conferida; abra a sessão pelo atalho")

    def test_origin_fora_do_github_nao_usa_a_base_que_vem_do_principal(self):
        self.git(self.principal, "remote", "set-url", "origin", apoio.PROPRIA)
        self.base = self.base.with_name(apoio.hashlib.sha256(apoio.PROPRIA.encode()).hexdigest()[:16] + ".git")
        self.urls = {apoio.PROPRIA}
        self.com_base()
        self.assertTrue(self.base.is_dir(), "a base existe e vale para o clone pela rede")
        self.assertSemCopia(*self.clonar(), "fora do GitHub")

    def test_destino_ocupado_ou_trocado_depois_da_falha_fica_como_esta(self):
        self.com_base()

        def ocupa():
            (self.destino / "alheio").write_text("x")

        def troca():
            self.destino.rename(self.tmp / "a-minha")
            self.destino.mkdir()
        for ataque in (ocupa, troca):
            with self.subTest(ataque=ataque.__name__):
                self.depois = {"rede": ataque}
                rc, err = self.clonar()
                self.assertEqual(rc, 1, err)
                self.assertIn("não é mais a pasta vazia que criei", err)
                self.assertEqual(self.locais(), [])
                self.assertEqual([p.name for p in self.destino.iterdir()], ["alheio"] if ataque is ocupa else [])
                self.destino.rename(self.tmp / f"fim-{ataque.__name__}")

    def test_clone_local_que_falha_nao_deixa_pasta(self):
        self.com_base()
        self.assertSemCopia(*self.clonar(falha="--shared"), "falhou (rc 128); apaguei a cópia", 1)


class Conferencia(SemRede):
    """O que muda entre o clone local e a entrega da cópia: ela sai, com 1."""

    def setUp(self):
        super().setUp()
        self.com_base()
        self.lista = self.destino / ".git/objects/info/alternates"

    def atacar(self, ataque, motivo, palavra="--shared"):
        self.depois = {palavra: ataque}
        self.assertSemCopia(*self.clonar(), motivo, 1)

    def vira_link(self, caminho):
        fora = self.tmp / "fora"
        caminho.rename(fora)
        caminho.symlink_to(fora)

    def test_base_que_virou_link(self):
        self.atacar(lambda: self.vira_link(self.base), "virou link")

    def test_objects_que_virou_link(self):
        self.atacar(lambda: self.vira_link(self.base / "objects"), "virou link")

    def test_head_da_base_que_virou_link(self):
        self.atacar(lambda: self.vira_link(self.base / "HEAD"), "virou link")

    def test_destino_que_virou_link_nao_vale(self):
        self.depois = {"--shared": lambda: self.vira_link(self.destino)}
        rc, err = self.clonar()
        self.assertEqual(rc, 1, err)
        self.assertIn("mudou de lugar", err)
        self.assertIn("não é mais a pasta que criei", err)

    def test_alternates_com_outra_pasta(self):
        def acrescenta():
            with open(self.lista, "a", encoding="utf-8") as f:
                f.write(f"{self.principal}/.git/objects\n")
        self.atacar(acrescenta, "só da base")

    def test_alternates_que_nao_se_le(self):
        self.atacar(lambda: self.lista.unlink(), "não consegui conferir a cópia")

    def test_set_url_que_falha(self):
        self.assertSemCopia(*self.clonar(falha="set-url"), "como origin da cópia", 1)

    def test_a_branch_que_o_clone_ja_traz_nao_esconde_a_falha(self):
        self.assertSemCopia(*self.clonar("--branch", "develop", falha="set-url"), "como origin da cópia", 1)

    def test_set_url_que_diz_que_gravou_e_nao_gravou(self):
        def desfaz():
            self.git(self.destino, "config", "remote.origin.url", str(self.base))
        self.atacar(desfaz, "como origin da cópia", "set-url")

    def test_set_url_que_grava_e_sai_com_erro(self):
        com_teto = self.no_grupo

        def sai_com_erro(cmd, teto):
            return com_teto(cmd, teto) or int("set-url" in cmd)
        with mock.patch.object(self, "no_grupo", sai_com_erro):
            self.assertSemCopia(*self.clonar(), "como origin da cópia", 1)

    def test_excecao_no_meio_apaga_a_copia(self):
        def explode():
            raise RuntimeError("no meio")
        self.atacar(explode, "não consegui conferir a cópia (RuntimeError: no meio)")


if __name__ == "__main__":
    unittest.main()
