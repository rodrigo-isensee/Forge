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


class Voltar(Aninhado):
    """O `forge voltar-versao` depois do upgrade (v049 E1.3935): só a troca do plugin é de mentira."""
    upgrade_com_migracao, sub_em_outro_commit = Gravar.upgrade_com_migracao, Gravar.sub_em_outro_commit
    RAMO = "forge/upgrade-0.0.1"
    head_antes = "trabalho"  # o `head_antes` do ponto

    def voltar(self, versao_guardada="0.0.0\n"):
        """(código, o que disse, se trocou o plugin), com o ponto de retorno que guarda `.forge/versao` (com `None`, nenhum arquivo)."""
        v = carregar("forge-voltar-versao")
        ponto = self.tmp / "ponto"
        if versao_guardada is not None:
            (ponto / "forge").mkdir(parents=True, exist_ok=True)
            (ponto / "forge" / "versao").write_text(versao_guardada, encoding="utf-8")
        meta = {"plugin_antes": "0.0.0", "plugin_depois": "0.0.1", "branch_antes": "trabalho", "branch_upgrade": self.RAMO,
                "head_antes": self.head_antes}
        with mock.patch.multiple(v.fv, recusar_dentro_do_claude=lambda _: None, tem_terminal=lambda: True, marcar_usado=mock.DEFAULT,
                                 ultimo_ponto=lambda _: (ponto, meta), url_do_forge=lambda: "https://exemplo.test/x",
                                 fixar_plugin=mock.Mock(return_value=(True, "de mentira"))), \
                mock.patch.object(v.fsa, "fixar_como_dono", return_value=(True, "")), \
                mock.patch.object(v.Path, "cwd", return_value=self.proj), mock.patch("builtins.print") as dito, \
                mock.patch.object(sys, "argv", ["forge-voltar-versao", "--ja-confirmado"]):
            codigo = v.main()
            trocou, self.marcou = v.fv.fixar_plugin.called, v.fv.marcar_usado.called
        return codigo, "\n".join(str(c.args[0]) for c in dito.call_args_list), trocou

    def upgrade_com_o_sub_pendente(self):
        """O upgrade feito, com `sub` em outro commit como única pendência; devolve o commit em que a pasta está."""
        self.sub_em_outro_commit()
        self.upgrade_com_migracao()
        self.so_o_sub_pendente()
        return self.git("rev-parse", "HEAD", em=self.sub)

    def so_o_sub_pendente(self):
        self.assertEqual(self.git("status", "--porcelain"), "M sub")  # sem o espaço da ponta, que o `git` daqui apara

    def armar_e_conferir(self):
        self.armar()
        self.confere_isca("status", "--porcelain")

    def test_upgrade_seguido_da_volta_conclui_com_o_sub_em_outro_commit(self):
        """O projeto volta ao estado de antes do upgrade, com o submódulo no commit que a branch de antes registra."""
        pasta = self.upgrade_com_o_sub_pendente()
        self.armar_e_conferir()
        codigo, dito, trocou = self.voltar()
        self.nao_rodou()
        self.assertEqual((codigo, trocou), (0, True), dito)
        self.assertEqual(self.git("branch", "--show-current"), "trabalho")
        self.assertEqual(self.git("rev-parse", "HEAD:sub"), pasta)
        self.assertEqual(self.git("rev-parse", "HEAD", em=self.sub), pasta)
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertIn(self.RAMO, self.git("branch", "--list", self.RAMO))

    def test_trocas_de_branch_da_volta_nao_entram_no_aninhado(self):
        """Com o submódulo no mesmo commit, a lista de mudanças que o git mostra na troca de branch entraria nele."""
        self.upgrade_com_migracao()
        self.armar()
        for mesclado, versao, fim in ((False, "0.0.0\n", "trabalho"), (True, "0.0.1\n", "develop"), (True, "0.0.0\n", "forge/voltar-0.0.1")):
            with self.subTest(fim):
                if mesclado:
                    self.git("switch", "-q", "develop")
                    self.git("merge", "-q", "--ff-only", self.RAMO)
                self.confere_isca("switch", self.git("branch", "--show-current"))
                codigo, dito, _ = self.voltar(versao)
                self.nao_rodou()
                self.assertEqual(codigo, 0, dito)
                self.assertEqual(self.git("branch", "--show-current"), fim)

    def recusa(self, motivo):
        codigo, dito, trocou = self.voltar()
        self.assertEqual((codigo, trocou), (1, False), dito)
        self.assertIn(motivo, dito)
        self.assertIn("Não mudei nada.", dito)
        self.assertEqual(self.git("symbolic-ref", "--short", "HEAD"), self.RAMO)

    def test_qualquer_outra_pendencia_segue_recusada(self):
        self.upgrade_com_o_sub_pendente()

        def escrever(caminho):
            caminho.parent.mkdir(exist_ok=True)
            caminho.write_text("mudou\n", encoding="utf-8")

        def repositorio_solto():
            self.git("init", "-q", str(self.proj / "solto"))
            escrever(self.proj / "solto" / "app.txt")
        casos = {
            "arquivo mudado": (lambda: escrever(self.proj / "app.txt"), lambda: self.git("checkout", "--", "app.txt")),
            "arquivo novo": (lambda: escrever(self.proj / "solto.txt"), (self.proj / "solto.txt").unlink),
            "repositório não registrado": (repositorio_solto, lambda: shutil.rmtree(self.proj / "solto")),
            "arquivo mudado no submódulo": (lambda: escrever(self.sub / "app.txt"), lambda: self.git("checkout", "--", "app.txt", em=self.sub)),
            "arquivo novo no submódulo": (lambda: escrever(self.sub / "solto.txt"), (self.sub / "solto.txt").unlink),
            "commit do submódulo já no índice": (lambda: self.git("add", "sub"), lambda: self.git("reset", "-q", "--", "sub")),
        }
        for caso, (fazer, desfazer) in casos.items():
            with self.subTest(caso):
                fazer()
                self.recusa("Há mudanças não salvas")
                desfazer()
                self.so_o_sub_pendente()

    def test_submodulo_retirado_do_indice_segue_recusado(self):
        self.upgrade_com_migracao()
        self.git("rm", "-q", "--cached", "sub")
        self.recusa("Há mudanças não salvas")

    def guardar_pelo_filtro(self):
        """O upgrade feito num projeto que guarda o `a.dat` em maiúsculas pelo filtro da própria config."""
        self.git("switch", "-q", "develop")
        for chave, valor in (("clean", "tr a-z A-Z"), ("smudge", "tr A-Z a-z")):
            self.git("config", f"filter.m.{chave}", valor)
        (self.proj / ".gitattributes").write_text("*.dat filter=m\n", encoding="utf-8")
        (self.proj / "a.dat").write_text("texto\n", encoding="utf-8")
        self.git("add", ".gitattributes", "a.dat")
        self.git("commit", "-q", "-m", "com filtro")
        self.git("switch", "-q", "trabalho")
        self.upgrade_com_o_sub_pendente()

    def test_arquivo_guardado_pelo_filtro_do_projeto_nao_e_mudanca(self):
        """A conferência lê sem o filtro: relido por conteúdo (índice velho), o `a.dat` sai mudado do `git status`; como segue do
        jeito que o git o gravou, a leitura o descarta e a volta conclui."""
        self.guardar_pelo_filtro()
        os.utime(self.proj / ".git" / "index", (1, 1))
        do_git, lidos, git_neutro, real = [], [], fv._git_neutro, fv.estado

        def espiar_git(pasta, *args, **opcoes):
            saida = git_neutro(pasta, *args, **opcoes)
            if args[0] == "status" and Path(pasta) == self.proj:
                do_git.append(sorted((e[:2].decode(), e[3:]) for e in saida.split(b"\0") if e))
            return saida

        def espiar(pasta, *opcoes):
            achados = real(pasta, *opcoes)
            if Path(pasta) == self.proj:
                lidos.append(sorted(achados))
            return achados
        with mock.patch.object(fv, "_git_neutro", espiar_git), mock.patch.object(fv, "estado", espiar):
            codigo, dito, _ = self.voltar()
        self.assertEqual(do_git, [[(" M", b"a.dat"), (" M", b"sub")]])
        self.assertEqual(lidos, [[(" M", b"sub")]])
        self.assertEqual(codigo, 0, dito)
        self.assertEqual(self.git("branch", "--show-current"), "trabalho")

    def test_so_a_data_mudada_no_arquivo_do_filtro_e_recusada_com_o_que_fazer(self):
        """Sem rodar o filtro, só a data mudada não se distingue de uma troca do mesmo tamanho: recusa, como no `forge-upgrade`.
        O `git status` comum regrava o índice, e a volta conclui."""
        self.guardar_pelo_filtro()
        os.utime(self.proj / "a.dat", (1, 1))
        self.recusa("Há mudanças não salvas neste projeto. Salve (forge salvar) ou desfaça (forge desfazer) e rode de novo.")
        self.so_o_sub_pendente()
        codigo, dito, _ = self.voltar()
        self.assertEqual(codigo, 0, dito)

    def test_submodulo_no_mesmo_commit_com_arquivo_mudado_segue_recusado(self):
        self.upgrade_com_migracao()
        (self.sub / "app.txt").write_text("mudou\n", encoding="utf-8")
        self.recusa("Há mudanças não salvas")

    def test_sem_conseguir_ler_recusa(self):
        self.upgrade_com_o_sub_pendente()
        outra = self.tmp / "outra"
        outra.mkdir()
        shutil.copy(self.sub / "app.txt", outra)
        self.git("config", "core.worktree", str(outra), em=self.sub)  # quem responde pela pasta do submódulo é outra pasta
        self.recusa("(o submódulo sub aponta para outra pasta)")
        (self.proj / ".git" / "index").write_bytes(b"lixo")
        self.recusa("Não consegui conferir")

    def test_status_que_falha_nao_vira_arvore_limpa(self):
        self.upgrade_com_o_sub_pendente()
        real = subprocess.run

        def falha(cmd, *args, **kwargs):
            if "status" in cmd:
                return subprocess.CompletedProcess(cmd, 128, b"", b"o git status falhou")
            return real(cmd, *args, **kwargs)
        with mock.patch.object(fv.subprocess, "run", falha):
            self.recusa("Não consegui conferir")

    def mesclar(self):
        self.git("switch", "-q", "develop")
        self.git("merge", "-q", "--ff-only", self.RAMO)
        self.so_o_sub_pendente()
        self.armar_e_conferir()

    def test_volta_do_upgrade_mesclado_registra_so_os_arquivos_do_forge(self):
        self.upgrade_com_o_sub_pendente()
        self.mesclar()
        codigo, dito, _ = self.voltar()
        self.nao_rodou()
        self.assertEqual(codigo, 0, dito)
        self.assertEqual(self.git("branch", "--show-current"), "forge/voltar-0.0.1")
        self.assertEqual(self.git("diff", "--name-only", "develop", "HEAD"), ".forge/versao")
        self.so_o_sub_pendente()

    def test_volta_do_upgrade_mesclado_sem_nada_a_registrar_nao_deixa_branch(self):
        self.upgrade_com_o_sub_pendente()
        self.mesclar()
        self.head_antes = "develop"  # o de antes já é o de agora
        codigo, dito, _ = self.voltar(versao_guardada="0.0.1\n")
        self.nao_rodou()
        self.assertEqual(codigo, 0, dito)
        self.assertIn("só o plugin voltou", dito)
        self.assertNotIn("fora do registro", dito)
        self.assertEqual(self.git("branch", "--show-current"), "develop")
        self.assertEqual(self.git("branch", "--list", "forge/voltar-*"), "")
        self.so_o_sub_pendente()
        self.assertTrue(self.marcou)

    def test_volta_que_nao_consegue_registrar_avisa_e_guarda_o_ponto(self):
        """A trava do índice, presente só no `git add` ou dele em diante, não vira "já estão como eram"."""
        self.upgrade_com_o_sub_pendente()
        self.mesclar()
        trava, real = self.proj / ".git" / "index.lock", fv.git
        for caso, fica in (("só no add", False), ("do add em diante", True)):
            with self.subTest(caso):
                codigos = []

                def com_trava(projeto, *args):
                    if args[0] != "add":
                        return real(projeto, *args)
                    trava.touch()
                    codigos.append(real(projeto, *args)[0])
                    if not fica:
                        trava.unlink()
                    return codigos[-1], ""
                with mock.patch.object(fv, "git", com_trava):
                    codigo, dito, _ = self.voltar()
                trava.unlink(missing_ok=True)
                self.assertEqual(codigos, [128], "o git add não falhou nesta montagem")
                self.assertEqual((codigo, self.marcou), (1, False), dito)
                self.assertIn("Não consegui registrar a volta", dito)
                self.assertNotIn("já estão como eram", dito)
                self.assertEqual(self.git("branch", "--show-current"), "forge/voltar-0.0.1")
                self.assertEqual((self.proj / ".forge" / "versao").read_text(encoding="utf-8"), "0.0.0\n")
                self.assertEqual(self.git("rev-parse", "HEAD"), self.git("rev-parse", "develop"))
                self.git("checkout", "--", ".forge")
                self.git("switch", "-q", "develop")
                self.git("branch", "-D", "forge/voltar-0.0.1")

    def ja_na_develop(self, regra, versionados, ponto):
        """A atualização já está na `develop`, que versiona os `versionados` com o texto "novo" (à força, se `regra` os ignora); o ponto
        de retorno guarda os arquivos de `ponto`."""
        self.git("switch", "-q", "develop")
        antes = {**dict.fromkeys(versionados, "antigo\n"), **ponto, "versao": "0.0.0\n"}  # o commit de antes tem o que o ponto guarda
        for nome, texto in antes.items():
            (self.proj / ".forge" / nome).write_text(texto, encoding="utf-8")
        self.git("add", "-f", ".forge")
        self.git("commit", "-q", "--allow-empty", "-m", "antes")
        self.head_antes = self.git("rev-parse", "HEAD")
        for nome in antes:
            if nome not in versionados:
                (self.proj / ".forge" / nome).unlink()
        for nome in versionados:
            (self.proj / ".forge" / nome).write_text("novo\n", encoding="utf-8")
        self.git("add", "-f", "-A", ".forge")
        self.git("commit", "-q", "-m", "atualizado")
        with open(self.proj / ".git" / "info" / "exclude", "a", encoding="utf-8") as f:
            f.write(regra + "\n")
        (self.tmp / "ponto" / "forge").mkdir(parents=True)
        for nome, texto in ponto.items():
            (self.tmp / "ponto" / "forge" / nome).write_text(texto, encoding="utf-8")

    def registrados(self):
        """Os arquivos do registro novo, com a volta concluída na branch dela."""
        self.assertEqual(self.git("branch", "--show-current"), "forge/voltar-0.0.1")
        self.assertEqual(self.git("rev-parse", "HEAD^"), self.git("rev-parse", "develop"))
        return self.git("-c", "core.quotePath=false", "diff", "--name-only", "develop", "HEAD").splitlines()

    def test_forge_fora_do_git_conclui_nas_duas_vezes(self):
        """S1: o upgrade para no meio porque a `/.forge/` é ignorada; não há arquivo guardado, e a volta não chama o `git add`."""
        self.git("switch", "-q", "develop")
        self.git("rm", "-q", "-r", "--cached", ".forge")
        (self.proj / ".gitignore").write_text("/.forge/\n", encoding="utf-8")
        self.git("add", ".gitignore")
        self.git("commit", "-q", "-m", "ignora")
        with mock.patch.object(self.upgrade, "RAIZ", self.tmp / "forge"), mock.patch("builtins.print"), \
                mock.patch.object(sys, "argv", ["forge-upgrade", "--ate", "0.0.1", str(self.proj)]), self.assertRaises(SystemExit):
            self.upgrade.main()
        self.assertEqual(self.git("branch", "--show-current"), self.RAMO)
        real, chamadas = fv.git, []

        def espiar(projeto, *args):
            chamadas.append(args[0])
            return real(projeto, *args)
        for vez in (1, 2):
            with self.subTest(vez=vez), mock.patch.object(fv, "git", espiar):
                codigo, dito, _ = self.voltar(versao_guardada=None)
                self.assertEqual((codigo, self.marcou), (0, True), dito)
                self.assertIn("só o plugin voltou", dito)
                self.assertEqual(self.git("branch", "--list", "forge/voltar-*"), "")
        self.assertIn("diff", chamadas)
        self.assertNotIn("add", chamadas)

    def test_forge_ignorada_com_arquivos_versionados_registra_a_volta(self):
        """S2, e também o arquivo que a atualização tirou do git: ele volta mesmo ignorado."""
        self.ja_na_develop(".forge/", ("a", "versao", "z"), {"a": "antigo\n", "z": "antigo\n", "tirado": "antigo\n"})
        codigo, dito, _ = self.voltar()
        self.assertEqual((codigo, self.marcou), (0, True), dito)
        self.assertEqual(self.registrados(), [".forge/a", ".forge/tirado", ".forge/versao", ".forge/z"])
        self.assertEqual(self.git("show", "HEAD:.forge/a"), "antigo")

    def test_arquivo_local_que_a_volta_pula_nao_entra_no_registro(self):
        """Nem pelo nome dele, guardado no ponto, nem pelo curinga no nome de um arquivo restaurado."""
        self.ja_na_develop(".forge/*.md", ("versao", "*.md"), {"*.md": "antigo\n", "local.md": "antigo\n"})
        for nome in ("local.md", "outro.md"):
            (self.proj / ".forge" / nome).write_text("segredo\n", encoding="utf-8")
        codigo, dito, _ = self.voltar()
        self.assertEqual(codigo, 0, dito)
        self.assertEqual(self.registrados(), [".forge/*.md", ".forge/versao"])
        self.assertNotIn("local.md", dito)  # pulado pela restauração: nem entra no registro nem é citado como de fora
        self.assertEqual((self.proj / ".forge" / "local.md").read_text(encoding="utf-8"), "segredo\n")

    def test_arquivo_que_a_pessoa_mandou_o_git_nao_olhar_fica_fora_do_registro(self):
        """Com `skip-worktree`, o ponto guarda a mudança só da pessoa: ela não entra, e o resto da volta conclui."""
        self.ja_na_develop(".forge/run/", ("a", "versao"), {"a": "só meu\n"})
        self.git("update-index", "--skip-worktree", ".forge/a")
        codigo, dito, _ = self.voltar()
        self.assertEqual(codigo, 0, dito)
        self.assertEqual(self.registrados(), [".forge/versao"])
        self.assertEqual(self.git("show", "HEAD:.forge/a"), "novo")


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
        rodada.projeto_recusado.return_value = rodada.config_recusada.return_value = None  # v049 E1.4023: a conferência tem teste próprio, em `test_sempre_atual`
        fsa.Rodada.modelo(rodada, [])
        self.nao_rodou()
        self.chegou()


if __name__ == "__main__":
    unittest.main()
