"""bin/forge-copia clone sem rede (COPIA-SEM-REDE, v052 E900.1719, corte L1 de docs/arquitetura/copia-sem-rede.md): se o clone pela
rede falha, a cópia de trabalho nasce da base de objetos conferida, nunca do principal; as recusas não deixam pasta.

A rede que falta é o clone na URL do origin desviado para um repositório que não existe: o git de verdade falha e limpa o que criou.
O resto roda de verdade, pelo apoio do test_forge_copia_base (ambiente limpo, pasta de estado temporária, remoto nu local)."""
import os
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import proc_legivel  # noqa: E402
import test_forge_copia  # noqa: E402 - só o gh falso
import test_forge_copia_base as apoio  # noqa: E402 - o módulo, não as classes: os testes dele não rodam aqui de novo
from ambiente_git import remoto_sem_manutencao  # noqa: E402

MOD, REAL, URL = apoio.MOD, apoio.REAL, apoio.URL


class SemRede(apoio.Base):
    def setUp(self):
        super().setUp()
        (self.trabalho / "f.txt").write_text("do remoto\n")
        self.git(self.trabalho, "add", "f.txt")
        self.c2 = self.commit(self.trabalho, "c2")  # só no remoto e na base: o principal ficou no c1
        self.git(self.trabalho, "push", "-q", str(self.remoto), "develop")
        self.rede, self.depois, self.antes = True, {}, {}
        self.destino = self.home / ".forge-contrib" / "copia"

    def atacar_antes(self, cmd):
        """`antes` é o ataque, uma vez só, logo antes do primeiro comando que tem a palavra."""
        for palavra in [p for p in self.antes if p in cmd]:
            self.antes.pop(palavra)()

    def falso(self, cmd, *a, **kw):
        self.atacar_antes(cmd)
        if not self.rede and "clone" in cmd and self.urls & set(cmd):
            self.todos.append(list(cmd))
            r = REAL([f"file://{self.tmp}/nao-existe" if x in self.urls else x for x in cmd], *a, **kw)
            self.depois.get("rede", lambda: None)()
            return r
        return super().falso(cmd, *a, **kw)

    def no_grupo(self, cmd, teto):
        """O git do modo sem rede, de verdade; `depois` é o ataque logo após o comando que tem a palavra."""
        self.atacar_antes(cmd)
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

    def test_sem_rede_a_branch_que_ja_existe_e_dita_da_base_nao_do_remoto(self):
        self.git(self.trabalho, "push", "-q", str(self.remoto), "develop:refs/heads/melhoria/x")
        self.com_base()
        rc, err = self.clonar()
        self.assertEqual(rc, 0, err)
        self.assertIn("a branch melhoria/x já existe na base de objetos (sem rede, não consultei o remoto)", err)
        self.assertNotIn("já existe no remoto", err)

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
        self.assertSemCopia(*self.clonar(falha="--shared"), "falhou (rc 128); a pasta não ficou", 1)
        self.assertEqual(list(self.destino.parent.iterdir()), [], "nem a pasta de nome sorteado")

    def test_arquivo_alheio_que_entra_antes_do_clone_local_fica(self):
        self.com_base()
        self.antes = {"--shared": lambda: (self.destino / "alheio").write_text("x")}
        rc, err = self.clonar()
        self.assertEqual(rc, 1, err)
        self.assertEqual([p.name for p in self.destino.iterdir()], ["alheio"])
        self.assertIn(f"{self.destino} fica, com o que há nela", err)
        self.assertNotIn("apaguei", err)

    def test_destino_que_ja_era_link_vale_com_a_rede_e_nao_sem_ela(self):
        pasta = self.destino.with_name("pasta")
        pasta.mkdir()
        self.destino.symlink_to(pasta)
        self.com_base()
        rc, err = self.clonar()
        self.assertEqual(rc, 1, err)
        self.assertIn(f"{self.destino} é link, e sem rede", err)
        self.assertEqual(self.locais(), [])
        self.assertTrue(self.destino.is_symlink(), "o link fica como estava")
        self.assertEqual(list(pasta.iterdir()), [])
        self.rede = True
        rc, err = self.clonar()
        self.assertEqual(rc, 0, err)


class Caminho(SemRede):
    """O caminho difícil, do destino ou da base: a cópia nasce inteira ou não nasce."""

    def assertInteira(self):
        rc, err = self.clonar()
        self.assertEqual(rc, 0, err)
        self.assertEqual(len(self.locais()), 1)
        self.assertEqual((self.da_copia("rev-parse", "HEAD"), self.da_copia("status", "--porcelain")), (self.c2, ""))
        self.assertEqual(self.da_copia("remote", "get-url", "origin"), URL)
        self.assertEqual((self.destino / ".git/objects/info/alternates").read_text(), f"{self.base}/objects\n")
        return err

    def test_dois_pontos_no_destino(self):
        self.com_base()
        for nome in ("a:b/c:d", "maquina:copia"):
            with self.subTest(nome):
                self.todos.clear()
                self.destino = self.home / ".forge-contrib" / nome
                self.assertInteira()

    def test_dois_pontos_no_destino_e_falha_no_meio_nao_deixa_pasta(self):
        self.com_base()
        self.destino = self.home / ".forge-contrib" / "a:b" / "c:d"
        self.assertSemCopia(*self.clonar(falha="set-url"), "como origin da cópia", 1)
        self.assertFalse(self.destino.parent.exists(), "nem a pasta de cima que o comando criou")

    def test_dois_pontos_no_caminho_da_base(self):
        self.base = self.tmp / "es:tado" / "forge" / "objetos" / self.base.name
        self.env["XDG_STATE_HOME"] = str(self.tmp / "es:tado")
        self.com_base()
        self.assertInteira()

    def test_destino_dentro_de_pasta_que_e_link(self):
        self.com_base()
        alvo = self.home / ".forge-contrib" / "alvo"
        alvo.mkdir()
        self.destino.symlink_to(alvo)
        self.destino = self.destino / "c1"
        self.assertInteira()
        self.assertTrue((alvo / "c1/.git").is_dir())

    def test_link_para_fora_da_pasta_das_copias_e_recusado_antes_de_tudo(self):
        self.com_base()
        fora = self.tmp / "fora"
        fora.mkdir()
        self.destino.symlink_to(fora)
        for destino in (self.destino, self.destino / "c1"):
            with self.subTest(destino=destino.name):
                self.destino = destino
                rc, err = self.clonar()
                self.assertEqual(rc, 2, err)
                self.assertIn("fica fora de", err)
        self.assertEqual((self.locais(), list(fora.iterdir())), ([], []))


class Desligada(SemRede):
    def test_desligar_com_a_copia_local_viva_recusa_e_diz_que_ela_para(self):
        self.com_base()
        self.assertEqual(self.clonar()[0], 0)
        rc, err = self.rodar("base", "--desligar")
        self.assertEqual(rc, 2, err)
        self.assertIn("dependem dela (1), e sem ela param de funcionar:", err)
        self.assertIn(repr(str(self.destino)), err)
        self.assertEqual(self.da_copia("rev-parse", "HEAD"), self.c2)

    def test_desligar_sem_ver_a_copia_avisa_e_sem_a_base_ela_para_de_fato(self):
        self.com_base()
        self.assertEqual(self.clonar()[0], 0)
        self.destino.rename(self.tmp / "longe")  # fora da pasta das cópias, onde a procura não chega
        rc, err = self.rodar("base", "--desligar")
        self.assertEqual(rc, 0, err)
        self.assertIn("a cópia local viva que lia dela e ficou fora da procura (ver --help) para de funcionar", err)
        self.destino = self.tmp / "longe"
        self.assertEqual(self.da_copia("log", "-1", "--format=%H"), "")

    def test_com_a_base_desligada_a_copia_nao_nasce(self):
        self.com_base()
        self.assertEqual(self.rodar("base", "--desligar")[0], 0)
        self.assertSemCopia(*self.clonar(), "abra a sessão pelo atalho")

    def test_base_desligada_no_meio_nao_deixa_pasta(self):
        self.com_base()
        self.depois = {"--shared": lambda: self.base.rename(self.tmp / "base-que-saiu")}
        self.assertSemCopia(*self.clonar(), "não criei melhoria/x", 1)


class Alheio(SemRede):
    """A cópia recusada depois do clone: o que é de outro processo fica, com e sem rede, e o que o git gravou sai."""

    def recusada(self, *extra):
        rc, err = self.clonar(*extra)
        self.assertEqual(rc, 1, err)
        self.assertEqual(self.antes, {}, "o ataque rodou")
        return err

    def test_arquivo_alheio_que_entra_antes_do_switch_fica(self):
        self.com_base()
        for rede in (False, True):
            with self.subTest(rede=rede):
                self.rede, self.destino = rede, self.destino.with_name(f"copia-{rede}")
                self.antes = {"switch": lambda: (self.destino / "f.txt").write_text("de outro processo\n")}
                err = self.recusada()
                self.assertEqual([p.name for p in self.destino.iterdir()], ["f.txt"])
                self.assertEqual((self.destino / "f.txt").read_text(), "de outro processo\n")
                self.assertIn(f"{self.destino} fica, sem o .git", err)
                self.assertNotIn("apaguei", err)

    def test_arquivo_alheio_fica_quando_nao_ha_ref_de_partida(self):
        self.com_base()
        self.antes = {"set-url": lambda: (self.destino / "f.txt").write_text("do remoto\n")}
        self.recusada("--branch", "melhoria/x", "--base", "nao-existe")
        self.assertEqual([p.name for p in self.destino.iterdir()], ["f.txt"], "sem switch, nem o arquivo igual é da ferramenta")

    def falha_depois_do_switch(self, estraga=lambda: None):
        """O switch que grava os arquivos e sai com erro, como o do post-checkout ou do filtro que falha."""
        de_verdade = MOD.git

        def falho(*args, cwd=None):
            rc = de_verdade(*args, cwd=cwd)
            if "switch" in args:
                estraga()
                return 1
            return rc
        with mock.patch.object(MOD, "git", falho):
            return self.clonar()

    def test_o_que_o_switch_gravou_antes_de_falhar_sai(self):
        self.com_base()
        self.assertSemCopia(*self.falha_depois_do_switch(), "apaguei a cópia", 1)

    def test_o_switch_que_parou_no_meio_dos_arquivos_sai_inteiro(self):
        (self.trabalho / "g.txt").write_text("g\n")
        self.git(self.trabalho, "add", "g.txt")
        self.commit(self.trabalho, "c3")
        self.git(self.trabalho, "push", "-q", str(self.remoto), "develop")
        self.com_base()
        self.assertSemCopia(*self.falha_depois_do_switch(lambda: (self.destino / "g.txt").unlink()), "apaguei a cópia", 1)

    def test_o_que_mudou_ou_entrou_junto_do_que_o_switch_gravou_fica(self):
        self.com_base()
        for nome in ("f.txt", "novo"):
            with self.subTest(nome):
                self.destino = self.destino.with_name(f"copia-{nome}")
                rc, err = self.falha_depois_do_switch(lambda nome=nome: (self.destino / nome).write_text("de outro\n"))
                self.assertEqual(rc, 1, err)
                self.assertEqual((self.destino / nome).read_text(), "de outro\n")
                self.assertFalse((self.destino / ".git").exists())

    def test_o_que_volta_enquanto_a_pasta_sai_e_apagado_na_volta_seguinte(self):
        """Quem ainda morre pode gravar no meio: o .git que volta (com arquivo alheio) e o resto (sem ele) não param a limpeza."""
        self.com_base()
        de_verdade = MOD.shutil.rmtree
        for alheio in (False, True):
            with self.subTest(alheio=alheio):
                self.destino, voltas = self.destino.with_name(f"copia-{alheio}"), []

                def apaga(alvo, *a, _voltas=voltas, _nome=".git" if alheio else "resto", **kw):
                    do_destino = (self.destino / "f.txt").exists()  # não a pasta do clone, que sai antes do switch
                    de_verdade(alvo, *a, **kw)
                    if do_destino and not _voltas:
                        _voltas.append(alvo)
                        (self.destino / _nome).mkdir()
                with mock.patch.object(MOD.shutil, "rmtree", apaga):
                    rc, err = self.falha_depois_do_switch(lambda a=alheio: a and (self.destino / "novo").write_text("x"))
                self.assertEqual((rc, voltas), (1, [".git" if alheio else "."]), err)
                self.assertEqual(sorted(os.listdir(self.destino)) if alheio else os.path.lexists(self.destino), ["f.txt", "novo"] if alheio else False)

    def test_sem_o_git_da_copia_o_repositorio_em_volta_nao_muda(self):
        self.com_base()
        em_volta = self.home / ".forge-contrib"
        self.git(self.tmp, "init", "-q", str(em_volta))
        (em_volta / "meu").write_text("x")
        self.git(em_volta, "add", "meu")
        self.git(em_volta, "fetch", "-q", str(self.remoto), "develop:refs/remotes/origin/develop")
        indice = (em_volta / ".git/index").read_bytes()
        rc, err = self.falha_depois_do_switch(lambda: (self.destino / ".git").rename(self.tmp / "git-da-copia"))
        self.assertEqual(rc, 1, err)
        self.assertEqual((em_volta / ".git/index").read_bytes(), indice)
        self.assertEqual([p.name for p in self.destino.iterdir()], ["f.txt"])

    def test_sem_saber_de_quem_e_o_arquivo_fica(self):
        self.com_base()
        ler = MOD.ler
        with mock.patch.object(MOD, "ler", lambda cmd, *a, **kw: (1, "") if "ls-tree" in cmd else ler(cmd, *a, **kw)):
            rc, err = self.falha_depois_do_switch()
        self.assertEqual(rc, 1, err)
        self.assertEqual(sorted(os.listdir(self.destino)), ["f.txt"])

    def test_pasta_que_nao_se_lista_fica(self):
        self.com_base()
        fwalk = os.fwalk

        def sem_permissao(topo, *a, onerror=None, **kw):
            if topo == "." and onerror:
                onerror(PermissionError("sub"))
            return fwalk(topo, *a, onerror=onerror, **kw)
        with mock.patch.object(MOD.os, "fwalk", sem_permissao):
            rc, err = self.falha_depois_do_switch()
        self.assertEqual(rc, 1, err)
        self.assertEqual(sorted(os.listdir(self.destino)), ["f.txt"])

    def assertAlheioFica(self, caso, planta, caminho, **env):
        """O arquivo alheio fica com os bytes dele, com e sem rede; `planta` o grava depois do switch."""
        for rede in (False, True):
            with self.subTest(caso, rede=rede):
                self.rede, self.destino = rede, self.destino.with_name(f"copia-{caso}-{rede}")
                with mock.patch.dict(self.env, env):
                    rc, err = self.falha_depois_do_switch(lambda: planta(self.destino / caminho))
                self.assertEqual(rc, 1, err)
                self.assertIn(f"{self.destino} fica, sem o .git", err)
                self.assertTrue(os.path.lexists(self.destino / caminho))
                self.assertFalse((self.destino / ".git").exists())

    def no_remoto(self, **arquivos):
        for nome, texto in arquivos.items():
            (self.trabalho / nome).write_text(texto)
            self.git(self.trabalho, "add", nome)
        self.commit(self.trabalho, "mais")
        self.git(self.trabalho, "push", "-q", str(self.remoto), "develop")

    def config(self, texto):
        arq = self.tmp / "gitconfig"
        arq.write_text(texto)
        return str(arq)

    def test_arquivo_novo_que_a_config_esconde_fica(self):
        self.com_base()
        self.assertAlheioFica("escondido", lambda p: p.write_text("x"), "novo",
                              GIT_CONFIG_GLOBAL=self.config("[status]\n\tshowUntrackedFiles = no\n"))

    def test_arquivo_ignorado_fica(self):
        self.com_base()
        (self.tmp / "ignora").write_text("novo\n")
        self.assertAlheioFica("ignorado", lambda p: p.write_text("x"), "novo",
                              GIT_CONFIG_GLOBAL=self.config(f"[core]\n\texcludesFile = {self.tmp}/ignora\n"))

    def test_arquivo_que_so_difere_no_fim_de_linha_fica(self):
        self.no_remoto(**{".gitattributes": "* text=auto\n"})
        self.com_base()
        self.assertAlheioFica("crlf", lambda p: p.write_bytes(b"do remoto\r\n"), "f.txt")
        self.assertEqual((self.destino / "f.txt").read_bytes(), b"do remoto\r\n")

    def test_arquivo_que_o_filtro_iguala_fica(self):
        self.no_remoto(**{".gitattributes": "f.txt filter=fixo\n"})
        self.com_base()
        self.assertAlheioFica("filtro", lambda p: p.write_text("de outro\n"), "f.txt",
                              GIT_CONFIG_GLOBAL=self.config("[filter \"fixo\"]\n\tclean = echo do remoto\n"))

    def test_arquivo_na_pasta_do_submodulo_fica_e_ela_vazia_sai(self):
        self.git(self.trabalho, "update-index", "--add", "--cacheinfo", f"160000,{self.c2},sub")
        self.no_remoto()
        self.com_base()
        self.assertAlheioFica("submodulo", lambda p: p.write_text("x"), "sub/novo")
        self.destino, self.rede = self.destino.with_name("vazia"), False
        self.todos.clear()
        self.assertSemCopia(*self.falha_depois_do_switch(), "apaguei a cópia", 1)

    def test_fifo_fica_e_nao_prende_a_ferramenta(self):
        self.com_base()
        self.assertAlheioFica("fifo", os.mkfifo, "cano")

        def troca(p):
            p.unlink()
            os.mkfifo(p)
        self.assertAlheioFica("fifo-no-lugar", troca, "f.txt")

    def test_git_dentro_de_outra_pasta_fica(self):
        self.com_base()

        def planta(p):
            p.parent.mkdir(parents=True)
            p.write_text("x")
        self.assertAlheioFica("git-de-dentro", planta, "s/.git/novo")

    def test_link_do_commit_sai_e_o_que_aponta_para_outro_lugar_fica(self):
        (self.trabalho / "atalho").symlink_to("f.txt")
        self.git(self.trabalho, "add", "atalho")
        self.no_remoto()
        self.com_base()
        self.assertSemCopia(*self.falha_depois_do_switch(), "apaguei a cópia", 1)

        def troca(p):
            p.unlink()
            p.symlink_to("outro")
        self.assertAlheioFica("link", troca, "atalho")
        self.assertAlheioFica("link-para-pasta", lambda p: p.symlink_to("."), "novo")

    def test_o_hash_segue_o_formato_do_repositorio(self):
        (self.tmp / "a").write_bytes(b"x\n")
        pasta = os.open(self.tmp, os.O_RDONLY)
        self.addCleanup(os.close, pasta)
        for nome in ("sha1", "sha256"):
            oid = apoio.hashlib.new(nome, b"blob 2\0x\n").hexdigest()
            self.assertTrue(MOD.igual_ao_blob("a", pasta, "100644", oid), nome)

    def test_a_comparacao_nao_escreve_no_repositorio_para_onde_o_git_da_copia_aponta(self):
        self.com_base()
        outro = self.tmp / "outro"
        self.git(self.tmp, "clone", "-q", str(self.remoto), str(outro))
        (outro / "preparado").write_text("x")
        self.git(outro, "add", "preparado")

        def retrato():
            return {str(p.relative_to(outro)): p.read_bytes() for p in outro.rglob("*") if p.is_file()}
        antes = retrato()

        def troca():
            (self.destino / ".git").rename(self.tmp / f"git-{self.rede}")
            (self.destino / ".git").symlink_to(outro / ".git")
        for rede in (False, True):
            with self.subTest(rede=rede):
                self.rede, self.destino = rede, self.destino.with_name(f"copia-{rede}")
                rc, err = self.falha_depois_do_switch(troca)
                self.assertEqual(rc, 1, err)
                self.assertEqual(retrato(), antes)
                self.assertTrue((self.destino / "f.txt").exists())


class Limpeza(SemRede):
    """O varrer e o limpar tratam a cópia nascida da base como as outras: ela sai limpa e com o item acabado, e fica com trabalho.
    A ferramenta roda como processo; a URL do origin vai ao remoto local pela config global de quem chama, e o gh é falso."""

    def setUp(self):
        super().setUp()
        self.com_base()
        self.destino = self.home / ".forge-contrib" / "wt" / "c1"
        rc, err = self.clonar()
        self.assertEqual(rc, 0, err)
        self.assertEqual(len(self.locais()), 1, "nasceu sem rede")
        falsos, config = self.tmp / "falsos", self.tmp / "gitconfig"
        falsos.mkdir()
        (falsos / "gh").write_text(test_forge_copia.GH_ESTADOS)
        (falsos / "gh").chmod(0o755)
        (self.tmp / "estados").write_text("CLOSED false\n")
        config.write_text(f'[url "file://{self.remoto}"]\n\tinsteadOf = {URL}.git\n\tinsteadOf = {URL}\n')
        self.env.update(PATH=f"{falsos}:{self.env['PATH']}", GIT_CONFIG_GLOBAL=str(config), GH_ESTADOS=str(self.tmp / "estados"),
                        GH_FALHA=str(self.tmp / "gh-falha"), GH_MESCLADOS=str(self.tmp / "mesclados"))

    def ferramenta(self, *a):
        for nome in ("HEAD", "index", "logs/HEAD"):  # o uso recente segura qualquer cópia
            os.utime(self.destino / ".git" / nome, (time.time() - 7200,) * 2)
        r = REAL([sys.executable, *proc_legivel.programa(apoio.BIN), *a], cwd=self.principal, env=self.env, capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def assertFica(self, motivo):
        """Os quatro caminhos dão o mesmo veredito, e a cópia segue no lugar."""
        for args in (("varrer", "--seco"), ("varrer", "--apagar"), ("limpar", str(self.destino), "--seco"), ("limpar", str(self.destino))):
            with self.subTest(args=args[:1] + args[-1:]):
                rc, saida = self.ferramenta(*args)
                self.assertEqual(rc, 2 if args[0] == "limpar" else 0, saida)
                self.assertIn(motivo, saida)
                self.assertTrue((self.destino / ".git").is_dir())

    def test_limpa_e_com_o_item_acabado_sai_pelo_varrer(self):
        rc, saida = self.ferramenta("varrer", "--seco")
        self.assertEqual(rc, 0, saida)
        self.assertIn("sairia 'c1': o item de 'melhoria/x' acabou", saida)
        rc, saida = self.ferramenta("varrer", "--apagar")
        self.assertEqual(rc, 0, saida)
        self.assertIn("apagada 'c1'", saida)
        self.assertFalse(self.destino.exists())
        self.assertEqual(self.na_base("cat-file", "-t", self.c2).stdout.strip(), "commit", "a base fica inteira")

    def test_limpa_e_com_o_item_acabado_sai_pelo_limpar(self):
        rc, saida = self.ferramenta("limpar", str(self.destino), "--seco")
        self.assertEqual(rc, 0, saida)
        self.assertTrue(self.destino.exists())
        rc, saida = self.ferramenta("limpar", str(self.destino))
        self.assertEqual(rc, 0, saida)
        self.assertFalse(self.destino.exists())
        self.assertEqual(self.na_base("cat-file", "-t", self.c2).stdout.strip(), "commit", "a base fica inteira")

    def test_com_dois_pontos_no_caminho_sai_igual(self):
        novo = self.destino.with_name("c:1")
        self.destino.rename(novo)
        self.destino = novo
        self.assertIn("sairia 'c:1'", self.ferramenta("varrer", "--seco")[1])
        rc, saida = self.ferramenta("limpar", str(novo))
        self.assertEqual(rc, 0, saida)
        self.assertFalse(novo.exists())

    def test_com_arquivo_novo_fica(self):
        (self.destino / "novo").write_text("x")
        self.assertFica("mudança ou arquivo novo")

    def test_com_commit_que_so_ela_tem_fica(self):
        self.commit(self.destino, "só aqui")
        self.assertFica("commit fora da origem")

    def test_com_a_base_desligada_fica(self):
        self.base.rename(self.tmp / "base-que-saiu")
        self.assertFica("unable to normalize alternate object path")

    def test_com_o_item_aberto_fica(self):
        (self.tmp / "estados").write_text("OPEN false\n")
        self.assertFica("a branch tem PR aberto")

    def test_alternates_reescrito_nao_solta_a_copia_com_trabalho(self):
        """O commit só dela passa a existir também numa pasta que o alternates dela cita: segue fora da origem."""
        so_dela = self.commit(self.destino, "só aqui")
        outro = self.tmp / "outro"
        self.git(self.tmp, "clone", "-q", "--bare", str(self.destino), str(outro))
        remoto_sem_manutencao(outro)
        self.git(outro, "cat-file", "-e", so_dela)
        with open(self.destino / ".git/objects/info/alternates", "a", encoding="utf-8") as f:
            f.write(f"{outro}/objects\n")
        self.assertFica("commit fora da origem")


class Conferencia(SemRede):
    """O que muda entre o clone local e a entrega da cópia: ela sai, com 1."""

    def setUp(self):
        super().setUp()
        self.com_base()

    def ao_lado(self):
        """A pasta de nome sorteado em que o clone local nasce."""
        return next(self.destino.parent.glob("copia.*"))

    def lista(self):
        return self.ao_lado() / ".git/objects/info/alternates"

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

    def outro_repo(self, nome):
        outro = self.tmp / f"outro-{nome.strip('-')}"
        self.git(self.tmp, "clone", "-q", str(self.remoto), str(outro))
        return outro

    def trocar_por(self, fora, nome):
        self.destino.rename(self.tmp / f"minha-{nome.strip('-')}")
        self.destino.symlink_to(fora)

    def retrato(self, pasta):
        return {str(p.relative_to(pasta)): p.read_bytes() for p in pasta.rglob("*") if p.is_file()}

    def test_destino_que_vira_link_no_meio_nao_escreve_fora(self):
        for momento in ("--shared", "set-url", "switch"):
            with self.subTest(antes_de=momento):
                outro = self.outro_repo(momento)
                retrato = self.retrato(outro)
                self.antes = {momento: lambda outro=outro, momento=momento: self.trocar_por(outro, momento)}
                rc, err = self.clonar()
                self.assertEqual(self.antes, {}, "o ataque rodou")
                self.assertEqual(rc, 1, err)
                self.assertIn("mudou de lugar", err)
                self.assertEqual(self.retrato(outro), retrato, "nada escrito nem apagado fora")
                self.destino.unlink()

    def test_o_git_do_clone_nunca_ve_o_nome_do_destino(self):
        """O git do clone volta ao nome da pasta em que está: troca o destino no meio dele, depois de o .git nascer, e grava pelo nome."""
        fora = self.outro_repo("meio")
        retrato, nomes = self.retrato(fora), []

        def troca():
            nomes.extend(sorted(p.name for p in self.destino.parent.iterdir()))
            self.assertEqual(list(self.destino.iterdir()), [], "o clone não nasce no destino")
            self.trocar_por(fora, "meio")
        self.depois = {"--shared": troca}
        rc, err = self.clonar()
        self.assertEqual(rc, 1, err)
        self.assertRegex(" ".join(nomes), r"^copia copia\.[0-9a-f]{16}$")
        self.assertEqual(self.retrato(fora), retrato)
        self.assertEqual([p.name for p in self.destino.parent.iterdir()], ["copia"], "a pasta sorteada não sobra")

    def test_pasta_do_clone_que_vira_link_nao_vale_e_a_saida_diz_o_que_ficou(self):
        fora = self.tmp / "vazia"
        fora.mkdir()
        vista = []

        def troca():
            vista.append(self.ao_lado())
            vista[0].rename(self.tmp / "a-sorteada")
            vista[0].symlink_to(fora)
        self.depois = {"--shared": troca}
        rc, err = self.clonar()
        self.assertEqual(rc, 1, err)
        self.assertIn("a pasta do clone, mudou de lugar no meio dele", err)
        self.assertIn(f"aviso: {vista[0]} não é mais a pasta que criei, e não apaguei nada dela", err)
        self.assertEqual((os.path.lexists(self.destino), list(fora.iterdir())), (False, []))

    def test_pasta_do_clone_nao_deixa_descritor_aberto(self):
        antes = len(os.listdir("/proc/self/fd"))
        rc, err = self.clonar()
        self.assertEqual(rc, 0, err)
        self.assertEqual(len(os.listdir("/proc/self/fd")), antes)

    def test_arquivo_alheio_que_entra_no_meio_do_clone_local_fica(self):
        self.depois = {"--shared": lambda: (self.destino / "alheio").write_text("x")}
        rc, err = self.clonar()
        self.assertEqual(rc, 1, err)
        self.assertIn("não é mais a pasta vazia que criei", err)
        self.assertEqual([p.name for p in self.destino.parent.rglob("*")], ["copia", "alheio"])

    def test_git_que_some_antes_de_ir_ao_destino_nao_deixa_pasta(self):
        self.atacar(lambda: (self.ao_lado() / ".git").rename(self.tmp / "git-que-saiu"), "não consegui levar o .git ao destino")
        self.assertEqual(list(self.destino.parent.iterdir()), [])

    def test_destino_que_vira_link_para_pasta_vazia_nao_recebe_o_clone(self):
        fora = self.tmp / "vazia"
        fora.mkdir()
        self.antes = {"--shared": lambda: self.trocar_por(fora, "vazia")}
        rc, err = self.clonar()
        self.assertEqual(rc, 1, err)
        self.assertEqual(list(fora.iterdir()), [])

    def test_destino_que_vira_link_antes_dos_hooks_nao_liga_os_de_fora(self):
        ganchos = self.trabalho / MOD.GANCHOS_DO_FORGE
        ganchos.mkdir()
        (ganchos / "pre-push").write_text("")
        self.git(self.trabalho, "add", ".")
        self.commit(self.trabalho, "ganchos")
        self.git(self.trabalho, "push", "-q", str(self.remoto), "develop")
        self.rede = True
        self.com_base()
        outro = self.outro_repo("hooks")
        retrato = self.retrato(outro)
        self.antes = {"cat-file": lambda: self.trocar_por(outro, "hooks")}
        rc, err = self.clonar()
        self.assertEqual(self.antes, {}, "o ataque rodou")
        self.assertIn("liguei os hooks", err)
        self.assertEqual(self.retrato(outro), retrato)

    def test_alternates_com_outra_pasta(self):
        def acrescenta():
            with open(self.lista(), "a", encoding="utf-8") as f:
                f.write(f"{self.principal}/.git/objects\n")
        self.atacar(acrescenta, "só da base")

    def test_alternates_que_nao_se_le(self):
        self.atacar(lambda: self.lista().unlink(), "não consegui conferir a cópia")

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
        self.atacar(explode, "não consegui conferir a cópia (RuntimeError: no meio)", "set-url")


if __name__ == "__main__":
    unittest.main()
