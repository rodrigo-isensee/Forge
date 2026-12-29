"""Primeiro uso (F2): `forge salvar` e `forge desfazer` em repositórios temporários, sem rede.

O remoto é um repositório bare local. HOME, configuração do git e PATH são do teste; o `gh` do PATH é falso
(nenhum destes comandos deve precisar dele).
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import remoto_sem_manutencao, sem_manutencao  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="salvar-"))
        self.home = self.tmp / "home"
        bin_falso = self.tmp / "bin"
        bin_falso.mkdir()
        self.home.mkdir()
        (bin_falso / "gh").write_text('#!/usr/bin/env bash\necho "gh falso: $*" >&2\nexit 64\n', encoding="utf-8")
        (bin_falso / "gh").chmod(0o755)
        (self.home / "gitconfig").write_text(
            "[user]\n\tname = Pessoa Teste\n\temail = pessoa@exemplo.test\n[init]\n\tdefaultBranch = main\n",
            encoding="utf-8")
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k != "CLAUDE_PROJECT_DIR"}
        self.env.update(HOME=str(self.home), GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=str(self.home / "gitconfig"),
                        PATH=f"{bin_falso}:{os.environ['PATH']}")
        self.env = sem_manutencao(self.env)
        self.remoto = self.tmp / "remoto.git"
        self.proj = self.tmp / "proj"
        self.git("init", "-q", "--bare", str(self.remoto), cwd=self.tmp)
        remoto_sem_manutencao(self.remoto)
        self.git("clone", "-q", str(self.remoto), str(self.proj), cwd=self.tmp)
        self.escrever("README.md", "um\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "chore: inicio")
        self.git("push", "-q", "origin", "main")
        self.git("branch", "develop")
        self.git("push", "-q", "origin", "develop")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def git(self, *args, cwd=None):
        r = subprocess.run(["git", *args], cwd=cwd or self.proj, env=self.env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def escrever(self, nome, texto):
        (self.proj / nome).write_text(texto, encoding="utf-8")

    def forge(self, sub, *args, entrada="", cwd=None):
        return subprocess.run(["bash", str(RAIZ / "bin/forge"), sub, *args], input=entrada, env=self.env,
                              cwd=cwd or self.proj, capture_output=True, text=True, timeout=60)

    def saida(self, r):
        return r.stdout + r.stderr

    def ramo(self):
        return self.git("branch", "--show-current")

    def topo_remoto(self, ramo):
        return self.git("rev-parse", ramo, cwd=self.remoto)


class Salvar(Base):
    def test_em_develop_cria_ramo_de_trabalho_e_nao_mexe_nas_protegidas(self):
        antes = {r: self.topo_remoto(r) for r in ("main", "develop")}
        self.escrever("a.txt", "x\n")
        r = self.forge("salvar", "adiciona a")
        self.assertEqual(r.returncode, 0, self.saida(r))
        self.assertRegex(self.ramo(), r"^trabalho/\d{8}-\d{4}$")
        self.assertEqual(self.git("log", "-1", "--format=%s"), "adiciona a")
        self.assertEqual(self.topo_remoto(self.ramo()), self.git("rev-parse", "HEAD"))
        for ramo, topo in antes.items():
            self.assertEqual(self.topo_remoto(ramo), topo)

    def test_em_main_nunca_commita_na_main(self):
        topo = self.topo_remoto("main")
        self.escrever("a.txt", "x\n")
        r = self.forge("salvar", "adiciona a")
        self.assertEqual(r.returncode, 0, self.saida(r))
        self.assertNotEqual(self.ramo(), "main")
        self.assertEqual(self.git("rev-parse", "main"), topo)
        self.assertEqual(self.topo_remoto("main"), topo)

    def test_em_ramo_de_trabalho_continua_nele(self):
        self.git("checkout", "-q", "-b", "feature/x")
        self.escrever("a.txt", "x\n")
        r = self.forge("salvar")
        self.assertEqual(r.returncode, 0, self.saida(r))
        self.assertEqual(self.ramo(), "feature/x")
        self.assertEqual(self.topo_remoto("feature/x"), self.git("rev-parse", "HEAD"))
        self.assertTrue(self.git("log", "-1", "--format=%s"))

    def test_sem_mudancas_diz_que_nao_ha_o_que_salvar(self):
        topo = self.git("rev-parse", "HEAD")
        r = self.forge("salvar", "nada")
        self.assertEqual(r.returncode, 0, self.saida(r))
        self.assertRegex(self.saida(r), r"(?i)nada.*salvar")
        self.assertEqual(self.git("rev-parse", "HEAD"), topo)
        self.assertEqual(self.ramo(), "main")

    def test_recusa_arquivo_de_segredo(self):
        self.git("checkout", "-q", "-b", "feature/x")
        self.escrever(".env", "SENHA=1\n")
        r = self.forge("salvar", "oops")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(".env", self.saida(r))
        self.assertEqual(self.git("log", "-1", "--format=%s"), "chore: inicio")

    def test_respeita_gitignore(self):
        self.git("checkout", "-q", "-b", "feature/x")
        self.escrever(".gitignore", "lixo.txt\n")
        self.escrever("lixo.txt", "x\n")
        self.assertEqual(self.forge("salvar", "ignora").returncode, 0)
        self.assertNotIn("lixo.txt", self.git("ls-files"))

    def test_fora_de_repositorio_explica(self):
        r = self.forge("salvar", cwd=self.home)
        self.assertNotEqual(r.returncode, 0)
        self.assertRegex(r.stderr, r"(?i)não.*(projeto|repositório)")
        self.assertNotIn("fatal", r.stderr)

    def test_falha_no_envio_diz_que_o_trabalho_ficou_salvo_na_pasta(self):
        self.git("checkout", "-q", "-b", "feature/x")
        self.git("remote", "set-url", "origin", str(self.tmp / "nao-existe.git"))
        self.escrever("a.txt", "x\n")
        r = self.forge("salvar", "a")
        self.assertNotEqual(r.returncode, 0)
        self.assertRegex(self.saida(r), r"(?i)salvo.*pasta")
        self.assertEqual(self.git("log", "-1", "--format=%s"), "a")

    def conflito_em_andamento(self):
        """Deixa uma mesclagem parada por conflito em a.txt, na branch feature/x."""
        self.git("checkout", "-q", "-b", "feature/x")
        self.escrever("a.txt", "base\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "a base")
        self.git("checkout", "-q", "-b", "feature/y")
        self.escrever("a.txt", "y\n")
        self.git("commit", "-q", "-am", "a y")
        self.git("checkout", "-q", "feature/x")
        self.escrever("a.txt", "x\n")
        self.git("commit", "-q", "-am", "a x")
        r = subprocess.run(["git", "merge", "feature/y"], cwd=self.proj, env=self.env, capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)

    def test_envio_recusado_por_mudanca_no_github_nao_diz_rede_ou_permissao(self):
        self.git("checkout", "-q", "-b", "feature/x")
        self.git("push", "-q", "origin", "feature/x")
        outro = self.tmp / "outro"
        self.git("clone", "-q", "-b", "feature/x", str(self.remoto), str(outro), cwd=self.tmp)
        (outro / "o.txt").write_text("o\n", encoding="utf-8")
        self.git("add", "-A", cwd=outro)
        self.git("commit", "-q", "-m", "do outro", cwd=outro)
        self.git("push", "-q", "origin", "feature/x", cwd=outro)
        self.escrever("a.txt", "x\n")
        r = self.forge("salvar", "a")
        self.assertNotEqual(r.returncode, 0)
        self.assertRegex(self.saida(r), r"(?i)alguém|mudou")
        self.assertNotRegex(self.saida(r), r"(?i)rede ou permissão")
        self.assertRegex(self.saida(r), r"(?i)Jarvis")

    def test_recusa_com_mesclagem_em_andamento_sem_commitar_marcas(self):
        self.conflito_em_andamento()
        topo = self.git("rev-parse", "HEAD")
        r = self.forge("salvar", "tenta")
        self.assertNotEqual(r.returncode, 0)
        self.assertRegex(self.saida(r), r"(?i)conflito|mescla")
        self.assertNotIn("fatal", self.saida(r))
        self.assertEqual(self.git("rev-parse", "HEAD"), topo)

    def test_recusa_marcas_de_conflito_ja_resolvidas_no_indice(self):
        self.git("checkout", "-q", "-b", "feature/x")
        self.escrever("a.txt", "<<<<<<< HEAD\nx\n=======\ny\n>>>>>>> outro\n")
        r = self.forge("salvar", "tenta")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("a.txt", self.saida(r))
        self.assertEqual(self.git("log", "-1", "--format=%s"), "chore: inicio")

    def test_recusa_segredo_ja_preparado_com_git_add(self):
        self.git("checkout", "-q", "-b", "feature/x")
        self.escrever(".env", "SENHA=1\n")
        self.git("add", "-f", ".env")
        self.escrever("b.txt", "b\n")
        r = self.forge("salvar", "oops")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(".env", self.saida(r))
        self.assertEqual(self.git("log", "-1", "--format=%s"), "chore: inicio")


    def test_segredo_em_pasta_com_acento_e_espaco_e_recusado(self):  # BUG-F2-01
        (self.proj / "pasta ção").mkdir()
        (self.proj / "pasta ção/.env").write_text("K=1\n", encoding="utf-8")
        r = self.forge("salvar", "a")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("pasta ção/.env", self.saida(r))
        self.assertEqual(self.git("log", "-1", "--format=%s"), "chore: inicio")

    def test_marca_de_conflito_em_pasta_com_acento_e_recusada(self):  # BUG-F2-01
        (self.proj / "configurações").mkdir()
        (self.proj / "configurações/a.txt").write_text("<<<<<<< HEAD\nx\n", encoding="utf-8")
        r = self.forge("salvar", "a")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("configurações/a.txt", self.saida(r))
        self.assertEqual(self.git("log", "-1", "--format=%s"), "chore: inicio")

    def test_marca_de_conflito_em_arquivo_com_nome_iniciado_por_traco_e_recusada(self):  # BUG-F2-07
        self.escrever("-rf.txt", "<<<<<<< HEAD\nx\n")
        r = self.forge("salvar", "a")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("-rf.txt", self.saida(r))
        self.assertEqual(self.git("log", "-1", "--format=%s"), "chore: inicio")

    def test_reenvia_o_que_ficou_salvo_em_ramo_sem_versao_remota(self):  # BUG-F2-02
        self.git("checkout", "-q", "-b", "feature/x")
        url = self.git("remote", "get-url", "origin")
        self.git("remote", "set-url", "origin", str(self.tmp / "nao-existe.git"))
        self.escrever("a.txt", "x\n")
        self.assertNotEqual(self.forge("salvar", "a").returncode, 0)
        self.git("remote", "set-url", "origin", url)
        r = self.forge("salvar")
        self.assertEqual(r.returncode, 0, self.saida(r))
        self.assertRegex(self.saida(r), r"(?i)enviei")
        self.assertEqual(self.topo_remoto("feature/x"), self.git("rev-parse", "HEAD"))

    def test_recusa_do_servidor_nao_diz_que_alguem_mudou_o_trabalho(self):  # F2-03
        hook = self.remoto / "hooks/pre-receive"
        hook.write_text("#!/bin/sh\necho proibido >&2\nexit 1\n", encoding="utf-8")
        hook.chmod(0o755)
        self.git("checkout", "-q", "-b", "feature/x")
        self.escrever("a.txt", "x\n")
        r = self.forge("salvar", "a")
        self.assertNotEqual(r.returncode, 0)
        self.assertRegex(self.saida(r), r"(?i)servidor|proteção|recus")
        self.assertNotRegex(self.saida(r), r"(?i)alguém mudou")
        self.assertRegex(self.saida(r), r"(?i)salvo.*pasta")


class Desfazer(Base):
    def setUp(self):
        super().setUp()
        self.git("checkout", "-q", "-b", "feature/x")
        self.escrever("b.txt", "bom\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "feat: adiciona b")
        self.git("push", "-q", "origin", "feature/x")

    def test_alteracoes_nao_salvas_vao_para_o_stash_so_com_confirmacao(self):
        self.escrever("README.md", "mudou\n")
        self.escrever("novo.txt", "n\n")
        r = self.forge("desfazer", entrada="n\n")
        self.assertIn("README.md", self.saida(r))
        self.assertTrue((self.proj / "novo.txt").exists(), "sem 'sim', nada muda")
        r = self.forge("desfazer", entrada="sim\n")
        self.assertEqual(r.returncode, 0, self.saida(r))
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertIn("desfeito", self.git("stash", "list"))
        self.assertFalse((self.proj / "novo.txt").exists())

    def test_recuperar_traz_de_volta_o_que_foi_guardado(self):
        self.escrever("novo.txt", "n\n")
        self.assertEqual(self.forge("desfazer", entrada="sim\n").returncode, 0)
        r = self.forge("desfazer", "--recuperar", entrada="sim\n")
        self.assertEqual(r.returncode, 0, self.saida(r))
        self.assertEqual((self.proj / "novo.txt").read_text(encoding="utf-8"), "n\n")
        self.assertEqual(self.git("stash", "list"), "")

    def test_ultimo_commit_vira_revert_e_a_historia_so_cresce(self):
        antes = int(self.git("rev-list", "--count", "HEAD"))
        ruim = self.git("rev-parse", "HEAD")
        r = self.forge("desfazer", entrada="sim\n")
        self.assertEqual(r.returncode, 0, self.saida(r))
        self.assertIn("feat: adiciona b", self.saida(r))
        self.assertIn("b.txt", self.saida(r))
        self.assertEqual(int(self.git("rev-list", "--count", "HEAD")), antes + 1)
        self.assertFalse((self.proj / "b.txt").exists())
        self.assertEqual(self.git("merge-base", "--is-ancestor", ruim, "HEAD") or "", "")
        self.assertEqual(self.topo_remoto("feature/x"), self.git("rev-parse", "HEAD"))

    def test_sem_confirmacao_nao_desfaz(self):
        topo = self.git("rev-parse", "HEAD")
        for resposta in ("n\n", "\n", ""):
            with self.subTest(resposta=resposta):
                self.forge("desfazer", entrada=resposta)
                self.assertEqual(self.git("rev-parse", "HEAD"), topo)
                self.assertTrue((self.proj / "b.txt").exists())

    def test_recusa_commit_de_merge(self):
        self.git("checkout", "-q", "-b", "feature/y", "main")
        self.escrever("c.txt", "c\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "feat: c")
        self.git("merge", "-q", "--no-ff", "-m", "merge b", "feature/x")
        topo = self.git("rev-parse", "HEAD")
        r = self.forge("desfazer", entrada="sim\n")
        self.assertNotEqual(r.returncode, 0)
        self.assertRegex(self.saida(r), r"(?i)mescla")
        self.assertEqual(self.git("rev-parse", "HEAD"), topo)

    def test_recusa_com_mesclagem_em_andamento_sem_erro_cru(self):
        self.git("checkout", "-q", "-b", "feature/y", "main")
        self.escrever("b.txt", "outro\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "feat: b diferente")
        r = subprocess.run(["git", "merge", "feature/x"], cwd=self.proj, env=self.env, capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        r = self.forge("desfazer", entrada="sim\n")
        self.assertNotEqual(r.returncode, 0)
        self.assertRegex(self.saida(r), r"(?i)mescla")
        self.assertRegex(self.saida(r), r"(?i)Jarvis")
        self.assertNotIn("fatal", self.saida(r))
        self.assertNotIn("error:", self.saida(r))

    def test_recusa_nas_ramos_principais(self):
        for ramo in ("main", "develop"):
            with self.subTest(ramo=ramo):
                self.git("checkout", "-q", ramo)
                topo = self.git("rev-parse", "HEAD")
                r = self.forge("desfazer", entrada="sim\n")
                self.assertNotEqual(r.returncode, 0)
                self.assertIn(ramo, self.saida(r))
                self.assertEqual(self.git("rev-parse", "HEAD"), topo)

    def test_primeiro_commit_do_projeto_nao_e_desfeito(self):
        self.git("checkout", "-q", "--orphan", "solto")
        self.git("commit", "-q", "-m", "raiz", "--allow-empty")
        r = self.forge("desfazer", entrada="sim\n")
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.git("rev-list", "--count", "HEAD"), "1")

    def test_nada_a_desfazer_com_recuperar_vazio(self):
        r = self.forge("desfazer", "--recuperar", entrada="sim\n")
        self.assertNotEqual(r.returncode, 0)
        self.assertRegex(self.saida(r), r"(?i)nada.*(recuperar|guardado)")

    def test_sem_commits_e_com_arquivo_novo_explica(self):  # F2-04
        vazio = self.tmp / "vazio"
        vazio.mkdir()
        self.git("init", "-q", cwd=vazio)
        (vazio / "n.txt").write_text("n\n", encoding="utf-8")
        r = self.forge("desfazer", entrada="sim\n", cwd=vazio)
        self.assertRegex(self.saida(r), r"(?i)ainda não há nenhum ponto salvo")
        self.assertTrue((vazio / "n.txt").exists())

    def test_recuperar_com_conflito_explica_em_portugues(self):  # F2-05
        self.escrever("b.txt", "guardado\n")
        self.assertEqual(self.forge("desfazer", entrada="sim\n").returncode, 0)
        self.escrever("b.txt", "outro\n")
        r = self.forge("desfazer", "--recuperar", entrada="sim\n")
        self.assertNotEqual(r.returncode, 0)
        self.assertNotRegex(self.saida(r), r"(?i)error:|aborting|overwritten")
        self.assertNotIn("marcas de conflito", self.saida(r))
        self.assertRegex(self.saida(r), r"(?i)continua guardado")
        self.assertEqual((self.proj / "b.txt").read_text(encoding="utf-8"), "outro\n")
        self.assertIn("desfeito", self.git("stash", "list"))


class AjudaEOpcao(Base):  # SALVAR-AJUDA-E-OPCAO: `forge salvar --help` virou mensagem e gravou um commit
    def setUp(self):
        super().setUp()
        self.git("checkout", "-q", "-b", "feature/x")
        self.escrever("a.txt", "x\n")

    def estado(self):
        remotos = self.git("for-each-ref", "--format=%(refname) %(objectname)", cwd=self.remoto)
        return self.git("rev-parse", "HEAD"), self.ramo(), self.git("status", "--porcelain"), remotos

    def test_ajuda_mostra_o_uso_sem_salvar_nem_enviar(self):
        for opcao in ("-h", "--help"):
            with self.subTest(opcao=opcao):
                antes = self.estado()
                r = self.forge("salvar", opcao)
                self.assertEqual(r.returncode, 0, self.saida(r))
                self.assertIn("Uso: forge salvar", r.stdout)
                self.assertEqual(self.estado(), antes)
                self.assertIn("a.txt", antes[2])

    def test_ajuda_funciona_fora_de_repositorio(self):
        r = self.forge("salvar", "--help", cwd=self.home)
        self.assertEqual(r.returncode, 0, self.saida(r))
        self.assertIn("Uso: forge salvar", r.stdout)

    def test_mensagem_que_comeca_com_traco_e_recusada_sem_commit(self):
        for args in (("-m", "x"), ("--amend",)):
            with self.subTest(args=args):
                antes = self.estado()
                r = self.forge("salvar", *args)
                self.assertEqual(r.returncode, 2, self.saida(r))
                self.assertIn("não pode começar com '-'", r.stderr)
                self.assertIn(f"recebi: {args[0]})", r.stderr)
                self.assertIn('forge salvar -- "' + " ".join(args) + '"', r.stderr)
                self.assertEqual(self.estado(), antes)

    def test_mensagem_que_comeca_com_traco_vale_depois_de_dois_tracos(self):
        r = self.forge("salvar", "--", "- corrige o texto")
        self.assertEqual(r.returncode, 0, self.saida(r))
        self.assertEqual(self.git("log", "-1", "--format=%s"), "- corrige o texto")
        self.assertEqual(self.topo_remoto("feature/x"), self.git("rev-parse", "HEAD"))

    def test_dois_tracos_sem_mensagem_usa_a_padrao(self):
        r = self.forge("salvar", "--")
        self.assertEqual(r.returncode, 0, self.saida(r))
        self.assertTrue(self.git("log", "-1", "--format=%s").startswith("Salva o trabalho em "))

    def test_traco_no_meio_da_mensagem_vale(self):
        r = self.forge("salvar", "corrige -m no texto")
        self.assertEqual(r.returncode, 0, self.saida(r))
        self.assertEqual(self.git("log", "-1", "--format=%s"), "corrige -m no texto")
        self.assertEqual(self.topo_remoto("feature/x"), self.git("rev-parse", "HEAD"))


class GrepDoUsuario(Base):
    """GREP-UGREP: uma função `grep` exportada pelo shell do usuário (ugrep, por exemplo) não muda o que o `forge salvar` decide."""

    def test_funcao_grep_exportada_nao_vira_marca_de_conflito(self):
        self.git("checkout", "-q", "-b", "feature/x")
        self.escrever("a.txt", "texto limpo\n")
        self.env.update({"BASH_FUNC_grep%%": "() {  return 0\n}"})  # o que `export -f grep` põe no ambiente
        r = self.forge("salvar", "texto limpo")
        self.assertEqual(r.returncode, 0, self.saida(r))
        self.assertEqual(self.git("log", "-1", "--format=%s"), "texto limpo")


SCRIPTS_COM_COMMAND_GREP = ("bin/forge-salvar", "bin/forge-init", "scripts/preparar-estacao.sh")


class Garantias(unittest.TestCase):
    def test_scripts_chamam_command_grep(self):
        """GREP-UGREP: `grep` solto pegaria a função exportada pelo shell do usuário; `command grep` vai ao programa."""
        for rel in SCRIPTS_COM_COMMAND_GREP:
            with self.subTest(script=rel):
                codigo = [l for l in (RAIZ / rel).read_text(encoding="utf-8").splitlines() if not l.lstrip().startswith("#")]
                soltos = [l for l in codigo if re.search(r"(?<![\w.-])grep\s", l.replace("command grep", ""))]
                self.assertEqual(soltos, [])

    def test_scripts_nunca_usam_force_nem_reset_hard(self):
        for nome in ("forge-salvar", "forge-desfazer"):
            codigo = "\n".join(l for l in (RAIZ / "bin" / nome).read_text(encoding="utf-8").splitlines()
                               if not l.lstrip().startswith("#"))
            with self.subTest(script=nome):
                self.assertNotRegex(codigo, r"--force|--no-verify|reset\s+--hard|push\s+(-\w*f|\S*\s+\+)|clean\s+-f")

    def test_despachante_lista_salvar_e_desfazer(self):
        r = subprocess.run(["bash", str(RAIZ / "bin/forge")], capture_output=True, text=True)
        self.assertIn("salvar", r.stdout)
        self.assertIn("desfazer", r.stdout)


class Iscas(Base):
    """v049 E1.4024: salvar e desfazer usam o git só no que o uso normal pede; o filtro e os ganchos do projeto seguem
    valendo. A isca só cria um arquivo-marca; `arma_*` prova antes que ela dispara no git comum, para a ausência
    da marca valer."""

    def setUp(self):
        super().setUp()
        self.marcas = self.tmp / "marcas"
        self.marcas.mkdir()
        self.git("switch", "-q", "-c", "trabalho/x")
        self.escrever("LEIA.md", "um\n")
        self.git("add", "LEIA.md")
        self.git("commit", "-q", "-m", "leia")
        self.git("branch", "-f", "develop")

    def isca(self, nome, corpo="cat"):
        arq = self.tmp / f"isca-{nome}"
        arq.write_text(f"#!/bin/sh\ntouch '{self.marcas}/{nome}'\n{corpo}\n", encoding="utf-8")
        arq.chmod(0o755)
        return str(arq)

    def rodaram(self):
        return sorted(m.name for m in self.marcas.iterdir())

    def limpa(self):
        for marca in self.marcas.iterdir():
            marca.unlink()

    def gancho(self, repo, nome):
        pasta = Path(self.git("rev-parse", "--absolute-git-dir", cwd=repo)) / "hooks"
        pasta.mkdir(exist_ok=True)
        (pasta / nome).write_bytes(Path(self.isca(f"{repo.name}-{nome}", "exit 0")).read_bytes())
        (pasta / nome).chmod(0o755)

    def aninha(self, dono, caminho="sub"):
        """Repositório em `caminho`, já no commit de `dono`, ainda sem isca."""
        pasta = dono / caminho
        pasta.mkdir(parents=True)
        self.git("init", "-q", cwd=pasta)
        (pasta / "f").write_text("a\n", encoding="utf-8")
        self.git("add", "f", cwd=pasta)
        self.git("commit", "-q", "-m", "n", cwd=pasta)
        self.git("add", caminho, cwd=dono)
        self.git("commit", "-q", "-m", "s", cwd=dono)
        return pasta

    def suja(self, pasta):
        (pasta / "f").write_text("b\n", encoding="utf-8")
        os.utime(pasta / "f", (1, 1))

    def ignora(self, valor, nome="sub", caminho="sub"):
        """O projeto registra em `.gitmodules` como tratar o aninhado."""
        self.git("config", "-f", ".gitmodules", f"submodule.{nome}.path", caminho)
        self.git("config", "-f", ".gitmodules", f"submodule.{nome}.ignore", valor)
        self.git("add", ".gitmodules")
        self.git("commit", "-q", "-m", "gitmodules")

    def prepara_e_desfaz(self):
        self.escrever("LEIA.md", "dois\n")
        self.git("add", "LEIA.md")
        self.escrever("LEIA.md", "um\n")
        self.limpa()

    def arma_filtro(self, pasta):
        """Filtro, e não monitor: a isca tem de acusar o aninhado aberto por qualquer comando."""
        info = Path(self.git("rev-parse", "--absolute-git-dir", cwd=pasta)) / "info"
        info.mkdir(exist_ok=True)
        (info / "attributes").write_text("* filter=n\n", encoding="utf-8")
        for passo in ("clean", "smudge"):
            self.git("config", f"filter.n.{passo}", self.isca("aninhado"), cwd=pasta)

    def arma_aninhado(self, dono, pasta):
        self.arma_filtro(pasta)
        self.suja(pasta)
        self.git("status", "--porcelain", cwd=dono)
        self.assertEqual(self.rodaram(), ["aninhado"], "a isca não dispara no git comum: o teste não provaria nada")
        self.limpa()

    def arma_propria(self, repo):
        """Isca no monitor e na conferência de assinatura, com o último commit de assinatura de mentira."""
        cab, _, msg = self.git("cat-file", "commit", "HEAD", cwd=repo).partition("\n\n")
        novo = f"{cab}\ngpgsig -----BEGIN PGP SIGNATURE-----\n \n x\n -----END PGP SIGNATURE-----\n\n{msg}\n"
        (self.tmp / "commit").write_text(novo, encoding="utf-8")
        self.git("reset", "-q", "--soft", self.git("hash-object", "-t", "commit", "-w", str(self.tmp / "commit"), cwd=repo), cwd=repo)
        self.git("config", "core.fsmonitor", self.isca("monitor", "exit 1"), cwd=repo)
        self.git("config", "gpg.program", self.isca("assinatura", "exit 1"), cwd=repo)
        self.git("config", "log.showSignature", "true", cwd=repo)
        self.git("status", "--porcelain", cwd=repo)
        self.git("log", "-1", "--format=%s", cwd=repo)
        self.assertEqual(self.rodaram(), ["assinatura", "monitor"], "a isca não dispara no git comum")
        self.limpa()

    def arma_envio(self, pasta):
        """O aninhado com commit por enviar e gancho de envio, e a cópia configurada para descer a ele."""
        remoto = self.tmp / "sub.git"
        self.git("clone", "-q", "--bare", str(pasta), str(remoto), cwd=self.tmp)
        remoto_sem_manutencao(remoto)
        self.git("remote", "add", "origin", str(remoto), cwd=pasta)
        self.git("fetch", "-q", "origin", cwd=pasta)
        self.git("switch", "-q", "-c", "trabalho/x", cwd=pasta)  # o envio que desce usa o mesmo nome de branch
        self.git("commit", "-q", "--allow-empty", "-m", "n2", cwd=pasta)
        self.gancho(pasta, "pre-push")
        self.git("config", "submodule.recurse", "true")
        self.git("config", "push.recurseSubmodules", "on-demand")  # a opção do comando vence as duas

    def arma_comparador(self):
        """Programa de comparação na config, que o git comum roda ao comparar o preparado com o último registro."""
        self.git("config", "diff.external", self.isca("comparador", "exit 1"))
        self.git("config", "diff.trustExitCode", "true")
        self.escrever("isca.txt", "x\n")
        self.git("add", "isca.txt")
        subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=self.proj, env=self.env, timeout=30)
        self.assertEqual(self.rodaram(), ["comparador"], "a isca não dispara no git comum")
        self.git("rm", "-q", "-f", "isca.txt")
        self.limpa()

    def le_em_toda_configuracao(self, sub, **kw):
        """A leitura do estado vale em toda configuração."""
        pasta = self.aninha(self.proj)
        self.git("push", "-q", "origin", "trabalho/x")
        self.arma_aninhado(self.proj, pasta)
        limpo, texto = dict(self.env), '[submodule "%s"]\n\tpath = sub\n\tignore = none\n'
        for nome, env in ((b"s\xff", {"LC_ALL": "C.UTF-8"}),
                          (b"sub", {"GIT_CONFIG_PARAMETERS": "'submodule.sub.ignore'='none'"})):
            with self.subTest(nome):
                (self.proj / ".gitmodules").write_bytes(texto.encode() % nome)
                self.git("add", ".gitmodules")
                self.git("commit", "-q", "-m", "gitmodules")
                self.env = {**limpo, **env}
                self.git("status", "--porcelain")
                self.assertEqual(self.rodaram(), ["aninhado"], "a isca não dispara no git comum")
                self.limpa()
                self.ok(self.forge(sub, **kw))
                self.env = dict(limpo)

    def quebra_gitmodules(self):
        """O git não consegue ler o estado: o comando para e explica, sem a linha em inglês."""
        self.aninha(self.proj)
        self.escrever(".gitmodules", '[submodule "sub"]\n\tpath = sub\n\tignore\n')
        self.escrever("LEIA.md", "dois\n")

    def para_sem_mudar(self, r, topo):
        self.assertEqual(r.returncode, 1, self.saida(r))
        self.assertIn("não consegui conferir o que mudou na pasta", r.stderr)
        self.assertNotRegex(r.stderr, "(?m)^(fatal|error):")
        self.assertEqual(self.git("rev-parse", "HEAD"), topo)
        self.assertEqual((self.proj / "LEIA.md").read_text(encoding="utf-8"), "dois\n")

    def sem_linha_do_git(self, r):
        self.ok(r)
        self.assertNotRegex(self.saida(r), "(?m)^(fatal|error):")

    def ok(self, r, *rodaram):
        self.assertEqual(r.returncode, 0, self.saida(r))
        self.assertEqual(self.rodaram(), sorted(rodaram))


class SalvarProtegido(Iscas):
    def test_conteudo_mudado_no_aninhado_nao_impede_o_resto(self):
        pasta = self.aninha(self.proj)
        self.arma_aninhado(self.proj, pasta)
        self.escrever("LEIA.md", "dois\n")
        self.escrever("novo é.txt", "n\n")
        self.ok(self.forge("salvar", "m"))
        nomes = self.git("show", "-z", "--name-only", "--format=", "HEAD").strip("\0").split("\0")
        self.assertEqual(nomes, ["LEIA.md", "novo é.txt"])
        self.assertEqual((pasta / "f").read_text(encoding="utf-8"), "b\n")

    def test_so_conteudo_do_aninhado_nao_e_mudanca_do_projeto(self):
        self.arma_aninhado(self.proj, self.aninha(self.proj))
        self.git("push", "-q", "origin", "trabalho/x")
        r = self.forge("salvar", "m")
        self.ok(r)
        self.assertIn("Não há nada novo para salvar", r.stdout)
        self.assertIn("A pasta sub é um repositório à parte: não a conferi", r.stdout)

    def test_aninhado_nao_conferido_e_dito_ao_salvar_e_ao_enviar(self):
        pasta, aviso = self.aninha(self.proj), "A pasta sub é um repositório à parte: não a conferi"
        self.arma_aninhado(self.proj, pasta)
        r = self.forge("salvar")
        self.ok(r)
        self.assertIn("enviei ao GitHub o que já estava salvo", r.stdout)
        self.assertEqual(r.stdout.count(aviso), 1)
        self.git("switch", "-q", "develop")
        self.git("merge", "-q", "trabalho/x")
        self.limpa()
        self.escrever("LEIA.md", "dois\n")
        r = self.forge("salvar", "m")  # em branch protegida, que troca de branch antes de gravar
        self.ok(r)
        self.assertIn("Enviado ao GitHub, na branch trabalho/2", r.stdout)
        self.assertEqual(r.stdout.count(aviso), 1)
        pasta.rename(self.tmp / "fora")
        self.assertNotIn(aviso, self.forge("salvar", "m").stdout)

    def test_troca_de_commit_do_aninhado_segue_salva(self):
        pasta = self.aninha(self.proj, "a b/[s]ub")
        self.git("commit", "-q", "--allow-empty", "-m", "n2", cwd=pasta)
        self.arma_aninhado(self.proj, pasta)
        self.git("config", "diff.ignoreSubmodules", "all")  # a config da cópia não esconde a troca do que é gravado
        self.prepara_e_desfaz()
        self.ok(self.forge("salvar", "m"))
        self.assertEqual(self.git("rev-parse", "HEAD:a b/[s]ub"), self.git("rev-parse", "HEAD", cwd=pasta))

    def test_aninhado_quebrado_ou_apagado_segue_como_antes(self):
        """Sem `.git` não há o que abrir: a pasta apagada sai do commit. Com `.git` que não aponta nada, o resto é salvo."""
        apagado, quebrado = self.aninha(self.proj, "apagado"), self.aninha(self.proj, "quebrado")
        for pasta in (apagado, quebrado):
            pasta.rename(self.tmp / pasta.name)
        quebrado.mkdir()
        (quebrado / ".git").write_text("gitdir: /nenhuma\n", encoding="utf-8")
        self.escrever("LEIA.md", "dois\n")
        self.ok(self.forge("salvar", "m"))
        self.assertEqual(self.git("show", "--name-status", "--format=", "HEAD").split(), ["M", "LEIA.md", "D", "apagado"])

    def test_aninhado_ignorado_pelo_projeto_nao_e_novidade(self):
        """`ignore=all`: só a troca de commit dele não gera registro; a já preparada com `git add`, sim, como no git."""
        pasta = self.aninha(self.proj)
        self.ignora("all")
        self.git("push", "-q", "origin", "trabalho/x")
        self.git("commit", "-q", "--allow-empty", "-m", "n2", cwd=pasta)
        self.arma_filtro(pasta)
        self.suja(pasta)
        topo = self.git("rev-parse", "HEAD")
        r = self.forge("salvar", "m")
        self.ok(r)
        self.assertIn("Não há nada novo para salvar", r.stdout)
        self.assertEqual(self.git("rev-parse", "HEAD"), topo)
        self.git("update-index", "sub")
        self.ok(self.forge("salvar", "m"))
        self.assertEqual(self.git("rev-parse", "HEAD:sub"), self.git("rev-parse", "HEAD", cwd=pasta))

    def test_config_do_aninhado_nao_manda_abrir(self):
        """`ignore=none` pediria para abri-lo: no `.gitmodules`, fora da pasta mas ainda registrado, e com `=` no nome."""
        pasta = self.aninha(self.proj)
        self.ignora("none", nome="a=b")
        self.arma_aninhado(self.proj, pasta)
        self.ok(self.forge("salvar", "m"))
        (self.proj / ".gitmodules").unlink()
        self.git("status", "--porcelain")
        self.assertEqual(self.rodaram(), ["aninhado"], "a isca não dispara no git comum")
        self.limpa()
        self.ok(self.forge("salvar", "m"))
        self.assertNotIn(".gitmodules", self.git("ls-tree", "--name-only", "HEAD").split())

    def test_leitura_do_estado_vale_em_toda_configuracao(self):
        self.le_em_toda_configuracao("salvar")

    def test_falha_ao_ler_o_estado_para_o_comando(self):
        self.quebra_gitmodules()
        topo = self.git("rev-parse", "HEAD")
        r = self.forge("salvar", "m")
        self.para_sem_mudar(r, topo)
        self.assertIn("não salvei nada", r.stderr)

    def test_gitmodules_quebrado_sem_linha_do_git(self):
        self.escrever(".gitmodules", "quebrado [\n")
        self.sem_linha_do_git(self.forge("salvar", "m"))
        self.assertEqual(self.git("show", "HEAD:.gitmodules"), "quebrado [")

    def test_aviso_mostra_o_nome_da_pasta_como_a_pessoa_o_ve(self):
        self.aninha(self.proj, "código antigo")
        self.aninha(self.proj, "a\x1b[31mb")
        for local in ("C", "C.UTF-8"):
            self.env["LC_ALL"] = local
            r = self.forge("salvar", "m")
            self.ok(r)
            self.assertIn("A pasta código antigo é um repositório à parte", r.stdout)
            self.assertIn("A pasta a?[31mb é um repositório à parte", r.stdout)  # sem comando para o terminal

    def test_mudanca_preparada_e_desfeita_nao_e_novidade(self):
        """Não sobra o que gravar: envia o que já estava salvo ou diz que não há nada novo, sem criar branch nem registro."""
        self.arma_aninhado(self.proj, self.aninha(self.proj))
        self.prepara_e_desfaz()
        topo = self.git("rev-parse", "HEAD")
        r = self.forge("salvar", "m")
        self.ok(r)
        self.assertIn("enviei ao GitHub o que já estava salvo", r.stdout)
        self.assertEqual((self.git("rev-parse", "HEAD"), self.topo_remoto("trabalho/x")), (topo, topo))
        self.git("switch", "-q", "develop")
        self.git("merge", "-q", "trabalho/x")
        self.prepara_e_desfaz()
        r = self.forge("salvar", "m")
        self.ok(r)
        self.assertIn("Não há nada novo para salvar", r.stdout)
        self.assertEqual((self.git("rev-parse", "HEAD"), self.ramo()), (topo, "develop"))

    def test_comparador_da_config_nao_roda(self):
        self.arma_comparador()
        self.escrever("LEIA.md", "dois\n")
        self.ok(self.forge("salvar", "m"))
        self.assertEqual(self.git("show", "HEAD:LEIA.md"), "dois")

    def test_config_da_copia_so_no_uso_normal(self):
        """O monitor não roda; o filtro do projeto e os ganchos do commit e do envio, sim."""
        self.arma_propria(self.proj)
        self.git("config", "filter.z.clean", self.isca("filtro", "tr a-z A-Z"))
        self.escrever(".gitattributes", "*.txt filter=z\n")
        self.escrever("a.txt", "abc\n")
        for nome in ("pre-commit", "pre-push"):
            self.gancho(self.proj, nome)
        self.ok(self.forge("salvar", "m"), "filtro", "proj-pre-commit", "proj-pre-push")
        self.assertEqual(self.git("-c", "core.fsmonitor=false", "show", "--no-show-signature", "HEAD:a.txt"), "ABC")

    def test_envio_do_registro_novo_nao_desce_ao_aninhado(self):
        self.arma_envio(self.aninha(self.proj))
        self.ok(self.forge("salvar", "m"))
        self.assertEqual(self.topo_remoto("trabalho/x"), self.git("rev-parse", "HEAD"))

    def test_envio_nao_desce_ao_aninhado(self):
        """O outro caminho: nada novo na pasta, só o registro por enviar."""
        pasta = self.aninha(self.proj)
        self.arma_envio(pasta)
        self.git("commit", "-q", "-am", "s2")
        self.ok(self.forge("salvar"))
        self.assertEqual(self.topo_remoto("trabalho/x"), self.git("rev-parse", "HEAD"))
        self.git("commit", "-q", "--allow-empty", "-m", "n3", cwd=pasta)
        self.git("commit", "-q", "-am", "s3")
        self.git("push", "-q", "origin", "trabalho/x")
        self.assertEqual(self.rodaram(), ["sub-pre-push"], "a isca não dispara no git comum")


class DesfazerProtegido(Iscas):
    def test_guarda_e_recupera_sem_abrir_o_aninhado(self):
        pasta = self.aninha(self.proj)
        self.arma_aninhado(self.proj, pasta)
        self.escrever("LEIA.md", "dois\n")
        self.escrever("novo.txt", "n\n")
        r = self.forge("desfazer", entrada="sim\n")
        self.ok(r)
        self.assertNotIn(" sub", r.stderr)
        self.assertEqual((self.proj / "LEIA.md").read_text(encoding="utf-8"), "um\n")
        self.assertFalse((self.proj / "novo.txt").exists())
        self.assertEqual((pasta / "f").read_text(encoding="utf-8"), "b\n")
        self.ok(self.forge("desfazer", "--recuperar", entrada="sim\n"))
        self.assertEqual((self.proj / "LEIA.md").read_text(encoding="utf-8"), "dois\n")
        self.assertTrue((self.proj / "novo.txt").exists())

    def test_aninhado_apagado_volta_como_antes(self):
        """Sem `.git` não há o que abrir: a pasta apagada entra no que é guardado, como antes."""
        pasta = self.aninha(self.proj)
        pasta.rename(self.tmp / "fora")
        self.escrever("LEIA.md", "dois\n")
        self.ok(self.forge("desfazer", entrada="sim\n"))
        self.assertTrue(pasta.is_dir())

    def test_ultimo_registro_vazio_nao_e_desfeito(self):
        pasta = self.aninha(self.proj)
        self.git("commit", "-q", "--allow-empty", "-m", "vazio")
        self.arma_aninhado(self.proj, pasta)
        topo = self.git("rev-parse", "HEAD")
        r = self.forge("desfazer", entrada="sim\n")
        self.assertEqual((r.returncode, self.rodaram()), (1, []), self.saida(r))
        self.assertIn("não mudou nenhum arquivo; não há o que desfazer", r.stderr)
        self.assertEqual(self.git("rev-parse", "HEAD"), topo)

    def guarda_e_diz(self):
        r = self.forge("desfazer", entrada="sim\n")
        self.ok(r)
        self.assertIn("Pronto: a pasta voltou ao último ponto salvo", r.stdout)
        self.assertIn("forge desfazer --recuperar", r.stdout)
        self.assertNotIn("error", r.stderr)

    def test_guarda_sem_nada_a_gravar_nao_abre_o_aninhado(self):
        """O que é guardado de lado também vira commit: com a mudança preparada e desfeita e só com a troca de commit do aninhado.
        Sonda S1: aninhado aberto; `a` alterado, `git add a`, `a` de volta ao original; `forge desfazer` com "sim"."""
        pasta = self.aninha(self.proj)
        self.arma_aninhado(self.proj, pasta)
        self.prepara_e_desfaz()
        self.guarda_e_diz()
        self.assertEqual(self.git("status", "--porcelain", "--ignore-submodules=dirty"), "")
        self.assertEqual(self.git("show", "stash@{0}^2:LEIA.md"), "dois")  # a versão preparada ficou guardada
        self.git("commit", "-q", "--allow-empty", "-m", "n2", cwd=pasta)
        self.limpa()
        self.nada_guardado(self.git("rev-parse", "refs/stash"))  # e não manda recuperar o guardado antigo

    def nada_guardado(self, antes):
        r = self.forge("desfazer", entrada="sim\n")
        self.assertEqual((r.returncode, self.rodaram()), (1, []), self.saida(r))
        self.assertIn("não guardei nada, e a pasta segue como estava", r.stderr)
        self.assertNotIn("Pronto", r.stdout)
        self.assertEqual(self.git("for-each-ref", "--format=%(objectname)", "refs/stash"), antes)

    def test_sem_nada_guardado_explica_em_vez_de_dizer_pronto(self):
        pasta = self.aninha(self.proj)
        self.git("commit", "-q", "--allow-empty", "-m", "n2", cwd=pasta)
        self.nada_guardado("")
        pasta.rename(self.tmp / "fora")
        self.nada_guardado("")

    def test_leitura_do_estado_vale_em_toda_configuracao(self):
        self.le_em_toda_configuracao("desfazer", entrada="não\n")

    def test_falha_ao_ler_o_estado_para_o_comando(self):
        self.quebra_gitmodules()
        topo = self.git("rev-parse", "HEAD")
        r = self.forge("desfazer", entrada="sim\n")
        self.para_sem_mudar(r, topo)
        self.assertNotIn("Desfaço?", r.stderr)

    def test_gitmodules_quebrado_sem_linha_do_git(self):
        self.escrever(".gitmodules", "quebrado [\n")
        self.sem_linha_do_git(self.forge("desfazer", entrada="sim\n"))
        self.assertFalse((self.proj / ".gitmodules").exists())

    def test_guarda_o_novo_preparado_e_apagado_e_o_tirado_do_preparado(self):
        self.arma_aninhado(self.proj, self.aninha(self.proj))
        self.escrever("novo.txt", "n\n")
        self.git("add", "novo.txt")
        (self.proj / "novo.txt").unlink()
        self.limpa()
        self.guarda_e_diz()
        self.assertEqual(self.git("show", "stash@{0}^2:novo.txt"), "n")
        self.git("rm", "-q", "--cached", "LEIA.md")
        self.limpa()
        self.guarda_e_diz()
        self.assertEqual((self.proj / "LEIA.md").read_text(encoding="utf-8"), "um\n")

    def git_falso(self, corpo):
        """`git` do PATH que troca só o guardar de lado por `corpo` e falha; com `<git>.falha`, a leitura do estado também falha."""
        real, falso = shutil.which("git", path=self.env["PATH"]), self.tmp / "bin/git"
        falso.write_text(f'#!/bin/bash\ngit() {{ "{real}" "$@"; }}\ncase " $* " in *" stash push "*) {corpo}; echo falhou >&2; exit 1 ;;\n'
                         f'*" status "*) [ ! -e "$0.falha" ] || exit 128 ;; esac\nexec "{real}" "$@"\n', encoding="utf-8")
        falso.chmod(0o755)

    def test_falha_real_ao_guardar_e_dita(self):
        """Só vale como guardado o que ficou guardado E saiu da pasta."""
        self.aninha(self.proj)
        casos = {"nada": ":", "guardou e não limpou": 'git stash store -m x "$(git stash create)"',
                 "limpou e não guardou": "git checkout -q -- LEIA.md",
                 "guardou e a leitura do estado falhou": 'git stash store -m x "$(git stash create)"; '
                                                         'git checkout -q -- LEIA.md; : > "$0.falha"'}
        for nome, corpo in casos.items():
            with self.subTest(nome):
                self.escrever("LEIA.md", f"{nome}\n")  # conteúdo próprio: igual e no mesmo segundo, o guardado seria o mesmo commit
                antes = self.git("for-each-ref", "refs/stash")
                self.git_falso(corpo)
                r = self.forge("desfazer", entrada="sim\n")
                (self.tmp / "bin/git").unlink()
                self.assertEqual(self.git("for-each-ref", "refs/stash") != antes, nome.startswith("guardou"))
                self.assertEqual(r.returncode, 1, self.saida(r))
                self.assertIn("falhou", r.stderr)
                self.assertIn("não consegui guardar tudo de lado", r.stderr)
                self.assertNotIn("Pronto", r.stdout)

    def test_aninhado_ignorado_pelo_projeto_nao_segura_o_ultimo_registro(self):
        """`ignore=all`, no `.gitmodules` ou na config da cópia: a troca de commit dele não é mudança por salvar."""
        for onde in ("gitmodules", "diff.ignoreSubmodules"):
            with self.subTest(onde):
                caminho = "sub" if onde == "gitmodules" else "sub2"
                pasta = self.aninha(self.proj, caminho)
                if onde == "gitmodules":
                    self.ignora("all")
                else:
                    self.git("config", onde, "all")
                self.escrever("LEIA.md", f"{caminho}\n")
                self.git("commit", "-q", "-am", "muda o texto")
                self.git("commit", "-q", "--allow-empty", "-m", "n2", cwd=pasta)
                self.arma_filtro(pasta)
                self.suja(pasta)
                self.limpa()
                r = self.forge("desfazer", entrada="sim\n")
                self.ok(r)
                self.assertIn("Pronto: o último registro foi desfeito", r.stdout)
                self.assertEqual((self.proj / "LEIA.md").read_text(encoding="utf-8"), "um\n")

    def test_config_do_aninhado_nao_manda_abrir(self):
        pasta = self.aninha(self.proj)
        self.ignora("none", nome="a=b")
        self.escrever("LEIA.md", "dois\n")
        self.git("commit", "-q", "-am", "muda o texto")
        self.arma_aninhado(self.proj, pasta)
        self.git("rm", "-q", "--cached", ".gitmodules")
        (self.proj / ".gitmodules").unlink()  # nem na pasta nem no preparado: o git ainda lê o do último registro
        self.git("status", "--porcelain")
        self.assertEqual(self.rodaram(), ["aninhado"], "a isca não dispara no git comum")
        self.limpa()
        self.ok(self.forge("desfazer", entrada="sim\n"))
        self.assertTrue((self.proj / ".gitmodules").exists())
        self.ok(self.forge("desfazer", entrada="sim\n"))
        self.assertEqual((self.proj / "LEIA.md").read_text(encoding="utf-8"), "um\n")

    def test_ultimo_registro_desfeito_sem_programa_da_config(self):
        self.escrever("LEIA.md", "dois\n")
        self.git("commit", "-q", "-am", "muda o texto")
        self.arma_propria(self.proj)
        r = self.forge("desfazer", entrada="sim\n")
        self.ok(r)
        self.assertIn('O último registro foi: "muda o texto"', r.stderr)
        self.assertEqual((self.proj / "LEIA.md").read_text(encoding="utf-8"), "um\n")

    def test_ultimo_registro_desfeito_sem_abrir_o_aninhado(self):
        pasta = self.aninha(self.proj)
        self.escrever("LEIA.md", "dois\n")
        self.git("commit", "-q", "-am", "muda o texto")
        self.arma_aninhado(self.proj, pasta)
        self.ok(self.forge("desfazer", entrada="sim\n"))
        self.assertEqual((self.proj / "LEIA.md").read_text(encoding="utf-8"), "um\n")

    def test_envio_nao_desce_ao_aninhado(self):
        pasta = self.aninha(self.proj)
        self.arma_envio(pasta)
        self.git("commit", "-q", "-am", "s2")
        self.git("commit", "-q", "--allow-empty", "-m", "n3", cwd=pasta)
        self.git("commit", "-q", "-am", "s3")
        self.git("push", "-q", "--no-recurse-submodules", "origin", "trabalho/x")
        self.ok(self.forge("desfazer", entrada="sim\n"))
        self.assertEqual(self.topo_remoto("trabalho/x"), self.git("rev-parse", "HEAD"))


if __name__ == "__main__":
    unittest.main()
