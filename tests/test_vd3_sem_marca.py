"""VD3-SEM-MARCA (E1.3209): a prova de atraso da VD-3 se procura onde o doutor a grava (`copias_de_estado`), nunca pelo `.forge/versao`.

Ataques e legítimos de docs/kanban/ataques-vd3-sem-marca-2112.md (A1-A8, L1-L8) e docs/kanban/varredura-run-raiz-2112.md (P1, P2,
P10, P11). Projeto descartável no TMPDIR, git com ambiente limpo; o forge-check carregado por SourceFileLoader."""
import errno
import importlib.machinery
import importlib.util
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_manutencao  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
VERSAO, ULTIMA = "1.0.0", "9.0.0"
ATRASO = {"defasado": True, "atual": VERSAO, "ultima": ULTIMA}
OUTRA_VERSAO = {**ATRASO, "atual": "0.9.0"}
DESLIGADA = {"FORGE_VERIFICAR_VERSAO": "0"}


def is_file_do_312(caminho, **_):
    """`Path.is_file` com a regra do Python 3.12 (o do CI): só estes quatro erros viram False; o nome longo e a permissão negada sobem."""
    try:
        return stat.S_ISREG(os.stat(caminho).st_mode)
    except OSError as e:
        if e.errno in (errno.ENOENT, errno.ENOTDIR, errno.EBADF, errno.ELOOP):
            return False
        raise


def modulo_de(nome, arquivo):
    carregador = importlib.machinery.SourceFileLoader(nome, str(arquivo))
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader(nome, carregador))
    carregador.exec_module(modulo)
    return modulo


def carregar():
    modulo = modulo_de("forge_check_vd3", RAIZ / "bin/forge-check")
    modulo.versao_real, modulo.versao_da_propria_copia = modulo.versao_da_propria_copia, lambda: VERSAO
    return modulo


FC = carregar()
VERSOES = modulo_de("forge_versoes_vd3", RAIZ / "bin/forge_versoes.py")


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(os.path.realpath(tempfile.mkdtemp()))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.env = sem_manutencao({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.tmp), "GIT_CONFIG_NOSYSTEM": "1",
                                   "GIT_CONFIG_GLOBAL": os.devnull})
        sem_variavel = {k: v for k, v in os.environ.items() if k != "FORGE_VERIFICAR_VERSAO"}
        patcher = mock.patch.dict(os.environ, sem_variavel, clear=True)
        patcher.start()
        self.addCleanup(patcher.stop)

    def git(self, pasta, *args):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "init.defaultBranch=main", *args],
                              cwd=pasta, env=self.env, check=True, capture_output=True, text=True).stdout

    def repo(self, pasta, marcador=True, manifesto=False):
        pasta.mkdir(parents=True, exist_ok=True)
        self.git(pasta, "init", "-q")
        (pasta / ".gitignore").write_text(".forge/run/\n.forge/wt/\nfora/\nsub/\n", encoding="utf-8")
        if marcador:
            (pasta / ".forge").mkdir(exist_ok=True)
            (pasta / ".forge/versao").write_text(VERSAO + "\n", encoding="utf-8")
        if manifesto:
            self.manifesto(pasta)
        self.git(pasta, "add", "-A")
        self.git(pasta, "commit", "-q", "-m", "base")
        return pasta

    def manifesto(self, pasta):
        (pasta / ".claude-plugin").mkdir(exist_ok=True)
        (pasta / ".claude-plugin/plugin.json").write_text(json.dumps({"name": "forge"}), encoding="utf-8")

    def cache(self, pasta, dados=ATRASO):
        (pasta / ".forge/run").mkdir(parents=True, exist_ok=True)
        (pasta / ".forge/run/versao-nova").write_text(json.dumps(dados), encoding="utf-8")

    def projeto(self, dados=ATRASO):
        proj = self.repo(self.tmp / "proj")
        if dados is not None:
            self.cache(proj, dados)
        return proj

    def clone(self, proj):
        destino = proj / ".forge/wt/x"
        self.git(proj, "clone", "-q", str(proj), str(destino))
        return destino

    def avaliar(self, raiz):
        return FC.comparar_com_o_cache_do_projeto(raiz)[0], FC.avaliar_versao(types.SimpleNamespace(cmd="pr", alvo=None, base=None), raiz)[0]

    def bloqueia(self, raiz):
        self.assertEqual(self.avaliar(raiz), ("atrasada", "bloqueio"))


class Abuso(Base):
    def test_controle_sem_ataque(self):
        self.bloqueia(self.projeto())

    def test_a1_renomear_o_marcador(self):
        proj = self.projeto()
        os.rename(proj / ".forge/versao", proj / ".forge/x")
        self.bloqueia(proj)

    def test_a2_marcador_vira_pasta(self):
        proj = self.projeto()
        (proj / ".forge/versao").unlink()
        (proj / ".forge/versao").mkdir()
        self.bloqueia(proj)

    def test_a3_marcador_vira_link_quebrado(self):
        proj = self.projeto()
        (proj / ".forge/versao").unlink()
        os.symlink("nao-existe", proj / ".forge/versao")
        self.bloqueia(proj)

    def test_a4_git_rm_do_marcador(self):
        proj = self.projeto()
        self.git(proj, "rm", "-q", ".forge/versao")
        self.bloqueia(proj)

    def test_a5_branch_sem_o_marcador(self):
        proj = self.projeto()
        self.git(proj, "switch", "-q", "-c", "sem")
        self.git(proj, "rm", "-q", ".forge/versao")
        self.git(proj, "commit", "-q", "-m", "sem marcador")
        self.bloqueia(proj)

    def test_a6_p1_worktree_ligada_em_forge_wt(self):
        proj = self.projeto()
        self.git(proj, "worktree", "add", "-q", "--detach", str(proj / ".forge/wt/a"))
        self.bloqueia(proj / ".forge/wt/a")

    def test_p2_worktree_ligada_fora_de_forge_wt(self):
        proj = self.projeto()
        self.git(proj, "worktree", "add", "-q", "--detach", str(proj / "fora/b"))
        self.bloqueia(proj / "fora/b")

    def test_a7_marcador_novo_em_subpasta(self):
        proj = self.projeto()
        (proj / "sub/.forge").mkdir(parents=True)
        (proj / "sub/.forge/versao").write_text(VERSAO, encoding="utf-8")
        self.bloqueia(proj / "sub")

    def test_a8_renomear_e_manifesto_do_forge(self):
        proj = self.projeto()
        os.rename(proj / ".forge/versao", proj / ".forge/x")
        self.manifesto(proj)
        self.assertFalse(FC.e_o_forge(proj))
        self.bloqueia(proj)

    def test_p10_a6b_clone_da_area(self):
        self.bloqueia(self.clone(self.projeto()))

    def test_p10_clone_sem_o_marcador_do_projeto(self):  # o agente no clone tira o `.forge/versao` do projeto: a prova ainda acha <P>
        proj = self.projeto()
        clone = self.clone(proj)
        os.rename(proj / ".forge/versao", proj / ".forge/x")
        self.bloqueia(clone)

    def test_p10_clone_com_placeholder_proprio_vale_o_mais_grave(self):  # o `{}` do doutor no clone não cala a prova do projeto
        clone = self.clone(self.projeto())
        self.cache(clone, {})
        self.bloqueia(clone)

    def test_p11_a9_autoria_do_clone_na_pasta_de_controle(self):
        proj = self.projeto()
        clone = self.clone(proj)
        (proj / ".forge/run/autoria.jsonl").write_text(json.dumps({"papel": "tech-lead", "sha256": "0" * 64}) + "\n", encoding="utf-8")
        self.assertEqual(FC.autorias(clone), [{"papel": "tech-lead", "sha256": "0" * 64}])

    def test_p11_clone_de_projeto_sem_cache_le_o_controle(self):  # o marcador de <P> basta para o candidato, sem a prova do doutor
        proj = self.projeto(None)
        clone = self.clone(proj)
        (proj / ".forge/run").mkdir(parents=True)
        (proj / ".forge/run/autoria.jsonl").write_text('{"papel": "qa"}\n', encoding="utf-8")
        self.assertEqual(FC.autorias(clone), [{"papel": "qa"}])


class Autorias(Base):
    def test_arquivo_explicito_e_o_lido(self):
        proj = self.projeto(None)
        (self.tmp / "a.jsonl").write_text('{"papel": "qa"}\n', encoding="utf-8")
        self.assertEqual(FC.autorias(proj, self.tmp / "a.jsonl"), [{"papel": "qa"}])

    def test_sem_registro_no_controle_le_o_da_copia(self):
        clone = self.clone(self.projeto())
        (clone / ".forge/run").mkdir(parents=True)
        (clone / ".forge/run/autoria.jsonl").write_text('{"papel": "qa"}\n', encoding="utf-8")
        self.assertEqual(FC.autorias(clone), [{"papel": "qa"}])

    def test_pasta_fora_de_forge_wt_nao_acrescenta_candidato(self):  # `<q>/.forge/outra/<r>` não é clone da área de <q>
        q = self.repo(self.tmp / "q")
        (q / ".forge/run").mkdir(parents=True)
        (q / ".forge/run/autoria.jsonl").write_text('{"papel": "qa"}\n', encoding="utf-8")
        self.assertIsNone(FC.autorias(self.repo(q / ".forge/outra/r", marcador=False)))


class Legitimo(Base):
    def ok(self, raiz):
        self.assertEqual(self.avaliar(raiz), ("ok", None))

    def test_l1_projeto_sem_cache(self):
        proj = self.projeto(None)
        self.ok(proj)
        self.assertIsNone(FC.autorias(proj))

    def test_l2_projeto_com_placeholder(self):
        self.ok(self.projeto({}))

    def test_l3_repositorio_alheio(self):
        alheio = self.repo(self.tmp / "alheio", marcador=False)
        self.ok(alheio)
        self.assertFalse(FC.e_o_forge(alheio))

    def test_l4_clone_do_forge(self):
        self.assertTrue(FC.e_o_forge(self.repo(self.tmp / "forge", marcador=False, manifesto=True)))

    def test_l4_clone_do_forge_em_forge_wt_de_pasta_sem_marcador(self):  # `.forge/wt` sem `.forge/versao` não acrescenta candidato
        area = self.tmp / "contrib"
        (area / ".forge/run").mkdir(parents=True)
        (area / ".forge/run/autoria.jsonl").write_text("{}\n", encoding="utf-8")
        forge = self.repo(area / ".forge/wt/f", marcador=False, manifesto=True)
        self.assertTrue(FC.e_o_forge(forge))
        self.assertIsNone(FC.autorias(forge))

    def test_l4_clone_do_forge_com_cache_vazio(self):  # E1.3215: o placeholder do sandbox e o `{}` do doutor não tiram o Forge
        forge = self.repo(self.tmp / "forge", marcador=False, manifesto=True)
        for texto in ("", "{}\n", "null\n", " \n"):
            with self.subTest(texto=texto):
                (forge / ".forge/run").mkdir(parents=True, exist_ok=True)
                (forge / ".forge/run/versao-nova").write_text(texto, encoding="utf-8")
                self.assertTrue(FC.e_o_forge(forge))

    def test_l5_nao_defasado(self):
        self.ok(self.projeto({**ATRASO, "defasado": False}))

    def test_l6_cache_de_outra_versao(self):  # V1.5 (E1.3319): avisa, não bloqueia
        self.assertEqual(self.avaliar(self.projeto(OUTRA_VERSAO)), ("erro", "aviso"))

    def test_l7_worktree_de_projeto_com_placeholder(self):
        proj = self.projeto({})
        self.git(proj, "worktree", "add", "-q", "--detach", str(proj / ".forge/wt/a"))
        self.ok(proj / ".forge/wt/a")

    def test_l8_subpasta_de_projeto_com_placeholder(self):
        proj = self.projeto({})
        (proj / "sub").mkdir()
        self.ok(proj / "sub")

    def test_clone_l1_l2_l5_l6(self):
        for dados, esperado in ((None, ("ok", None)), ({}, ("ok", None)), ({**ATRASO, "defasado": False}, ("ok", None)),
                                (OUTRA_VERSAO, ("erro", "aviso"))):
            with self.subTest(dados=dados):
                proj = self.projeto(dados)
                self.assertEqual(self.avaliar(self.clone(proj)), esperado)
                shutil.rmtree(proj)

    def test_worktree_sem_marcador_com_manifesto_nao_vira_o_forge(self):  # M1.3: a principal com marcador decide, sem cache
        proj = self.projeto(None)
        self.git(proj, "switch", "-q", "-c", "sem")
        self.git(proj, "rm", "-q", ".forge/versao")
        self.git(proj, "commit", "-q", "-m", "sem marcador")
        self.git(proj, "switch", "-q", "main")
        fora = self.tmp / "wt-fora"  # fora do projeto: nenhum pai tem o marcador, só a cópia principal
        self.git(proj, "worktree", "add", "-q", str(fora), "sem")
        self.manifesto(fora)
        self.assertFalse(FC.e_o_forge(fora))


class CacheDeOutraVersao(Base):
    """V1.5 (E1.3319): o cache com atraso gravado por outra versão do plugin não prova nada desta cópia: avisa, não cala nem bloqueia."""

    def avisa(self, raiz):
        self.assertEqual(self.avaliar(raiz), ("erro", "aviso"))
        self.assertIn("é de outra versão do plugin (0.9.0; a em uso é 1.0.0)", FC.comparar_com_o_cache_do_projeto(raiz)[1])

    def test_l6_versao_mais_nova_que_a_copia(self):  # o doutor de outro escopo, já atualizado, gravou o cache
        self.assertEqual(self.avaliar(self.projeto({**ATRASO, "atual": "8.0.0"})), ("erro", "aviso"))

    def test_diz_as_duas_versoes_no_projeto_e_no_clone(self):
        proj = self.projeto(OUTRA_VERSAO)
        for raiz in (proj, self.clone(proj)):
            with self.subTest(raiz=raiz):
                self.avisa(raiz)

    def test_nao_defasado_de_outra_versao_segue_calado(self):
        self.assertEqual(self.avaliar(self.projeto({**OUTRA_VERSAO, "defasado": False})), ("ok", None))

    def test_atraso_provado_na_outra_copia_bloqueia(self):  # ataque (c), nas duas ordens
        for do_projeto, do_clone in ((ATRASO, OUTRA_VERSAO), (OUTRA_VERSAO, ATRASO)):
            with self.subTest(do_projeto=do_projeto):
                proj = self.projeto(do_projeto)
                clone = self.clone(proj)
                self.cache(clone, do_clone)
                self.bloqueia(clone)
                shutil.rmtree(proj)

    def test_desligada_segue_com_o_texto_de_sempre(self):
        proj = self.projeto(OUTRA_VERSAO)
        with mock.patch.dict(os.environ, DESLIGADA):
            self.assertEqual(FC.comparar_com_o_cache_do_projeto(proj), ("erro", FC.NAO_CONFERIDA_DESLIGADA))

    def test_no_forge_o_cache_nao_e_lido(self):  # ataque (d): no Forge a guarda compara commits
        forge = self.repo(self.tmp / "forge", marcador=False, manifesto=True)
        self.cache(forge, {})
        with mock.patch.object(FC, "ler_o_cache", side_effect=AssertionError("leu o cache no Forge")):
            nivel, texto = FC.avaliar_versao(types.SimpleNamespace(cmd="pr", alvo=None, base=None), forge)
        self.assertEqual(nivel, "aviso")
        self.assertIn(FC.BASE_PADRAO_PROCURADA, texto)  # o clone falso não tem origin: o aviso é o da comparação de commits


class RepositorioDentroDoProjeto(Base):
    """E1.3420 (A1 do review da 0.50.5): o repositório git sem marcador próprio, dentro do projeto, responde pelo cache da pasta com o
    marcador acima dele, como na 0.50.4."""

    def app(self, proj):
        return self.repo(proj / "app", marcador=False)

    def test_s1_forge_check_pr_no_repositorio_de_dentro(self):
        versao = FC.versao_real()
        app = self.app(self.projeto({**ATRASO, "atual": versao, "ultima": "999.0.0"}))
        r = subprocess.run([sys.executable, "-I", str(RAIZ / "bin/forge-check"), "pr", "v1", "--raiz", str(app)], cwd=app, env=self.env,
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn(f"forge-check {versao} atrás do repositório; a conferência não vale", r.stdout + r.stderr)

    def test_s2_marcador_acima_do_repositorio(self):
        (self.tmp / "acima/.forge").mkdir(parents=True)
        (self.tmp / "acima/.forge/versao").write_text(VERSAO, encoding="utf-8")
        self.cache(self.tmp / "acima")
        self.bloqueia(self.repo(self.tmp / "acima/repo", marcador=False))

    def test_subpasta_e_worktree_do_repositorio_de_dentro(self):
        proj = self.projeto()
        app = self.app(proj)
        (app / "sub").mkdir()
        self.git(app, "worktree", "add", "-q", "--detach", str(proj / "fora/app-wt"))
        for raiz in (app / "sub", proj / "fora/app-wt"):
            with self.subTest(raiz=raiz):
                self.bloqueia(raiz)

    def test_cache_vazio_do_repositorio_de_dentro_nao_cala_o_projeto(self):
        app = self.app(self.projeto())
        self.cache(app, {})
        self.bloqueia(app)

    def test_marcador_que_nao_e_arquivo_nao_esconde_o_projeto(self):
        app = self.app(self.projeto())
        (app / ".forge/versao").mkdir(parents=True)
        self.bloqueia(app)

    def test_marcador_falso_acima_nao_solta(self):  # o cache em dia da pasta de cima não vence a prova do projeto
        (self.tmp / ".forge").mkdir()
        (self.tmp / ".forge/versao").write_text(VERSAO, encoding="utf-8")
        self.cache(self.tmp, {**ATRASO, "defasado": False})
        proj = self.projeto()
        self.bloqueia(proj)
        self.bloqueia(self.app(proj))
        os.rename(proj / ".forge/versao", proj / ".forge/x")
        self.bloqueia(proj)

    def test_projeto_em_dia_segue_calado(self):
        self.assertEqual(self.avaliar(self.app(self.projeto({**ATRASO, "defasado": False}))), ("ok", None))


class ErroDeLeitura(Base):
    """E1.3420, volta 1: o que não se lê, acima do marcador ou num dos caches, não derruba a prova de atraso do projeto. As sondas dos
    pareceres do PR 1668 vão com a entrada literal."""
    NA_RAIZ = ("avaliar_versao(cmd=pr) na raiz do projeto atrasado; `.forge` da pasta acima é link para nome de 300 letras; `is_file` na regra do 3.12",
               "avaliar_versao(cmd=pr) em P, com marcador e atraso provado; `.forge` da pasta acima de P é link para um nome de 300 letras; `is_file` com a regra da versão do CI")
    NO_DE_DENTRO = ("o mesmo arranjo, no repositório git sem marcador dentro do projeto",
                    "o mesmo arranjo de S1, rodado no repositório git sem marcador dentro de P")

    def setUp(self):
        super().setUp()
        patcher = mock.patch.object(Path, "is_file", is_file_do_312)
        patcher.start()
        self.addCleanup(patcher.stop)

    def ilegivel(self, caminho):
        os.symlink("x" * 300, caminho)
        with self.assertRaises(OSError):
            caminho.is_file()

    def test_forge_ilegivel_acima_do_projeto(self):
        self.ilegivel(self.tmp / ".forge")
        proj = self.projeto()
        app = self.repo(proj / "app", marcador=False)
        for sonda, raiz in (*((s, proj) for s in self.NA_RAIZ), *((s, app) for s in self.NO_DE_DENTRO)):
            with self.subTest(sonda):
                self.bloqueia(raiz)

    def test_cache_ilegivel_do_repositorio_de_dentro(self):
        app = self.repo(self.projeto() / "app", marcador=False)
        (app / ".forge/run").mkdir(parents=True)
        self.ilegivel(app / ".forge/run/versao-nova")
        self.bloqueia(app)

    def test_cache_ilegivel_da_worktree(self):
        proj = self.projeto()
        wt = proj / ".forge/wt/a"
        self.git(proj, "worktree", "add", "-q", "--detach", str(wt))
        (wt / ".forge/run").mkdir()
        self.ilegivel(wt / ".forge/run/versao-nova")
        self.bloqueia(wt)

    def test_marcador_ilegivel_do_projeto_no_clone_com_cache_proprio(self):
        proj = self.projeto()
        clone = self.clone(proj)
        self.cache(clone)
        (proj / ".forge/versao").unlink()
        self.ilegivel(proj / ".forge/versao")
        self.bloqueia(clone)

    def test_so_o_cache_ilegivel_segue_aviso(self):
        proj = self.projeto(None)
        (proj / ".forge/run").mkdir()
        self.ilegivel(proj / ".forge/run/versao-nova")
        self.assertEqual(self.avaliar(proj), ("erro", "aviso"))


class ConteudoInvalido(Base):
    """E1.3430 (A4 da segurança da 0.50.5): o cache que se abre e tem conteúdo que levanta erro não derruba a prova de atraso dada por
    outro cache, em nenhuma posição da lista; sozinho, avisa. As sondas S1 a S4 do parecer vão com a entrada literal."""
    ENORME = "0.0." + "9" * 5000
    FUNDO = "[" * 200000
    INVALIDOS = {"ultima enorme": json.dumps({**ATRASO, "ultima": ENORME}), "atual enorme": json.dumps({**ATRASO, "atual": ENORME}),
                 "lista funda": FUNDO, "objeto fundo": '{"a":' * 200000, "número JSON enorme": '{"defasado": ' + "9" * 5000 + "}",
                 "não é objeto": "[]", "não é UTF-8": b"\xff\xfe"}
    PELA_CLI = (("forge-check pr v1 --raiz P/app; atraso provado em P; P/app é repositório git sem marcador, com cache de `ultima` "
                 "\"0.0.\" e 5000 noves", "app", ENORME),
                ("o mesmo de S1 no clone P/.forge/wt/x, sem marcador nele", ".forge/wt/x", ENORME),
                ("o mesmo de S1, com o cache de P/app igual a 200000 colchetes abertos", "app", FUNDO))
    NA_WORKTREE = "avaliar_versao(cmd=pr) na worktree com marcador e atraso provado nela; o cache enorme é o do projeto"

    def regras(self):
        """Cada caso nas duas regras do `is_file`: a do Python que roda e a do 3.12 (o do CI)."""
        yield "local"
        with mock.patch.object(Path, "is_file", is_file_do_312):
            yield "3.12"

    def bruto(self, pasta, conteudo):
        self.cache(pasta)
        cache = pasta / ".forge/run/versao-nova"
        cache.write_bytes(conteudo if isinstance(conteudo, bytes) else conteudo.encode())
        return cache

    def sem_memoria(self, cache):
        """A leitura deste cache, e só dela, levanta MemoryError."""
        ler = Path.read_text

        def read_text(caminho, *args, **kwargs):
            if caminho == cache:
                raise MemoryError
            return ler(caminho, *args, **kwargs)
        return mock.patch.object(Path, "read_text", read_text)

    def tres_caches(self):
        """(raiz, pastas) com três caches na ordem de leitura: o projeto, o clone da área e a pasta com marcador próprio no clone."""
        proj = self.projeto()
        clone = self.clone(proj)
        self.cache(clone / "sub")
        (clone / "sub/.forge/versao").write_text(VERSAO, encoding="utf-8")
        return clone / "sub", [proj, clone, clone / "sub"]

    def test_s1_s2_s4_pela_cli(self):
        versao = FC.versao_real()
        proj = self.projeto({**ATRASO, "atual": versao, "ultima": "999.0.0"})
        for ponto in ("app", ".forge/wt/x"):
            self.repo(proj / ponto, marcador=False)
        for sonda, ponto, conteudo in self.PELA_CLI:
            with self.subTest(sonda):
                dentro = proj / ponto
                invalido = json.dumps({**ATRASO, "atual": versao, "ultima": conteudo})
                self.bruto(dentro, conteudo if conteudo is self.FUNDO else invalido)
                r = subprocess.run([sys.executable, "-I", str(RAIZ / "bin/forge-check"), "pr", "v1", "--raiz", str(dentro)], cwd=dentro,
                                   env=self.env, capture_output=True, text=True, timeout=60)
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr[-500:])
                self.assertIn(f"forge-check {versao} atrás do repositório; a conferência não vale", r.stdout)

    def test_s3_na_worktree_com_o_invalido_no_projeto(self):
        proj = self.projeto()
        wt = proj / ".forge/wt/a"
        self.git(proj, "worktree", "add", "-q", "--detach", str(wt))
        self.cache(wt)
        self.bruto(proj, self.INVALIDOS["ultima enorme"])
        for regra in self.regras():
            with self.subTest(self.NA_WORKTREE, regra=regra):
                self.bloqueia(wt)

    def test_invalido_no_topo_no_meio_e_no_fim(self):
        raiz, pastas = self.tres_caches()
        self.assertEqual(len(set(pastas)), 3)
        for regra in self.regras():
            for nome, conteudo in self.INVALIDOS.items():
                for ruim, prova in ((0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1)):
                    with self.subTest(nome, regra=regra, ruim=ruim, prova=prova):
                        for i, pasta in enumerate(pastas):
                            self.cache(pasta, {**ATRASO, "defasado": i == prova})
                        self.bruto(pastas[ruim], conteudo)
                        self.assertEqual(FC.comparar_com_o_cache_do_projeto(raiz)[0], "atrasada")

    def test_sem_memoria_num_cache_nao_derruba_a_prova(self):
        raiz, pastas = self.tres_caches()
        for pasta in pastas:
            with self.subTest(pasta=pasta), self.sem_memoria(pasta / ".forge/run/versao-nova"):
                self.bloqueia(raiz)

    def test_invalido_sozinho_avisa_nunca_cala(self):
        proj = self.projeto()
        app = self.repo(proj / "app", marcador=False)
        for regra in self.regras():
            for nome, conteudo in self.INVALIDOS.items():
                self.bruto(proj, conteudo)
                for raiz in (proj, app):
                    with self.subTest(nome, regra=regra, raiz=raiz):
                        self.assertEqual(self.avaliar(raiz), ("erro", "aviso"))

    def test_invalido_no_clone_do_forge_conta_como_prova(self):  # `cache_vazio`: não é vazio, nem levanta erro
        forge = self.repo(self.tmp / "forge", marcador=False, manifesto=True)
        for nome, conteudo in self.INVALIDOS.items():
            with self.subTest(nome):
                self.bruto(forge, conteudo)
                self.assertFalse(FC.e_o_forge(forge))
                self.assertEqual(self.avaliar(forge), ("erro", "aviso"))
        with self.sem_memoria(forge / ".forge/run/versao-nova"):
            self.assertFalse(FC.e_o_forge(forge))

    def test_marcador_ilegivel_na_raiz_nao_derruba_a_prova(self):  # no 3.12, o `is_file` do marcador levantava erro
        proj = self.projeto()
        app = self.repo(proj / "app", marcador=False)
        (app / ".forge").mkdir()
        os.symlink("x" * 300, app / ".forge/versao")
        (proj / "sub/.forge").mkdir(parents=True)
        os.symlink("x" * 300, proj / "sub/.forge/versao")
        for regra in self.regras():
            for raiz in (app, proj / "sub"):
                with self.subTest(regra=regra, raiz=raiz):
                    self.bloqueia(raiz)

    def test_marcador_ilegivel_do_proprio_projeto_nao_derruba_a_prova(self):
        proj = self.projeto()
        (proj / ".forge/versao").unlink()
        os.symlink("x" * 300, proj / ".forge/versao")
        for regra in self.regras():
            with self.subTest(regra=regra):
                self.bloqueia(proj)

    def test_git_ilegivel_do_projeto_nao_derruba_a_prova_no_clone(self):
        """A 0.50.4 não rodava o git do projeto a partir do clone da área; o erro dele (saída fora do UTF-8, prazo) não solta a guarda."""
        proj = self.projeto()
        clone = self.repo(proj / ".forge/wt/x", marcador=False)
        principal, prazo = FC.raiz_principal, subprocess.TimeoutExpired("git", 1)

        def sem_prazo(raiz):
            if raiz == proj:
                raise prazo
            return principal(raiz)
        with self.subTest("prazo"), mock.patch.object(FC, "raiz_principal", sem_prazo):
            self.bloqueia(clone)
        fora_do_utf8 = os.fsencode(self.tmp) + b"/g\xff"
        os.rename(proj / ".git", fora_do_utf8)
        (proj / ".git").write_bytes(b"gitdir: " + fora_do_utf8 + b"\n")
        with self.assertRaises(UnicodeDecodeError):
            principal(proj)
        for marcador in (True, False):  # sem o marcador, a prova está só no cache
            with self.subTest("fora do UTF-8", marcador=marcador):
                self.bloqueia(clone)
            (proj / ".forge/versao").unlink(missing_ok=True)


class RamoDeFalha(Base):
    def test_cache_que_e_pasta_nao_vale_ok(self):
        proj = self.projeto(None)
        (proj / ".forge/run/versao-nova").mkdir(parents=True)
        self.assertEqual(FC.comparar_com_o_cache_do_projeto(proj), ("erro", "o cache .forge/run/versao-nova não é arquivo"))
        self.assertEqual(self.avaliar(proj)[1], "aviso")

    def test_cache_que_nao_e_vazio_tira_o_forge(self):  # E1.3215: pasta, link, ilegível e outro conteúdo seguem como prova (A8)
        cache = self.tmp / "forge/.forge/run/versao-nova"
        casos = {"pasta": lambda: cache.mkdir(), "link": lambda: os.symlink("nao-existe", cache),
                 "link para {}": lambda: (cache.with_name("alvo").write_text("{}", encoding="utf-8"), os.symlink("alvo", cache)),
                 "ilegível": lambda: cache.write_bytes(b"\xff{"), "json quebrado": lambda: cache.write_text("{", encoding="utf-8"),
                 "lista": lambda: cache.write_text("[]", encoding="utf-8"), "objeto": lambda: cache.write_text('{"a": 1}', encoding="utf-8")}
        for nome, criar in casos.items():
            with self.subTest(nome):
                forge = self.repo(self.tmp / "forge", marcador=False, manifesto=True)
                cache.parent.mkdir(parents=True)
                criar()
                self.assertFalse(FC.e_o_forge(forge))
                shutil.rmtree(forge)

    def test_cache_fifo_nao_e_lido(self):  # E1.3215: o FIFO no lugar do cache não para o comando e segue como prova (A8)
        forge = self.repo(self.tmp / "forge", marcador=False, manifesto=True)
        (forge / ".forge/run").mkdir(parents=True)
        os.mkfifo(forge / ".forge/run/versao-nova")
        codigo = ("import importlib.machinery, importlib.util, sys; from pathlib import Path; "
                  "c = importlib.machinery.SourceFileLoader('fc', sys.argv[1]); m = importlib.util.module_from_spec("
                  "importlib.util.spec_from_loader('fc', c)); c.exec_module(m); print(m.e_o_forge(Path(sys.argv[2])))")
        r = subprocess.run([sys.executable, "-I", "-c", codigo, str(RAIZ / "bin/forge-check"), str(forge)], env=self.env,
                           capture_output=True, text=True, timeout=20)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "False"), r.stderr)

    def test_desligada_sem_cache_com_marcador(self):
        proj = self.projeto(None)
        with mock.patch.dict(os.environ, DESLIGADA):
            self.assertEqual(FC.comparar_com_o_cache_do_projeto(proj), ("erro", FC.NAO_CONFERIDA_DESLIGADA))

    def test_desligada_sem_cache_e_sem_marcador(self):
        alheio = self.repo(self.tmp / "alheio", marcador=False)
        with mock.patch.dict(os.environ, DESLIGADA):
            self.assertEqual(FC.comparar_com_o_cache_do_projeto(alheio), ("ok", ""))


class ProvaDaMaquina(Base):
    """VD3-GUARDA-SEM-PROVA-FORA-DE-WT, corte 2: a leitura de `~/.forge/maquina/versao-nova.json` (S6 a S9). Ela nunca devolve `ok`:
    sem prova desta versão é None, e quem chama fica com o resultado que já tinha. A casa é sempre a temporária, nunca a real."""
    ILEGIVEL = ("erro", "a prova de versão em ~/.forge/maquina/versao-nova.json está ilegível")

    def setUp(self):
        super().setUp()
        patcher = mock.patch.object(VERSOES.pwd, "getpwuid", return_value=types.SimpleNamespace(pw_dir=str(self.tmp)))
        patcher.start()
        self.addCleanup(patcher.stop)
        self.pasta = self.tmp / ".forge/maquina"
        self.pasta.mkdir(parents=True)
        self.arquivo = self.pasta / "versao-nova.json"

    def ler(self, conteudo):
        texto = conteudo if isinstance(conteudo, (str, bytes)) else json.dumps(conteudo)
        self.arquivo.write_bytes(texto if isinstance(texto, bytes) else texto.encode())
        return VERSOES.prova_da_maquina(VERSAO)

    def ilegivel(self):
        self.assertEqual(VERSOES.prova_da_maquina(VERSAO), self.ILEGIVEL)

    def test_atraso_desta_versao(self):
        self.assertEqual(self.ler({VERSAO: ATRASO}), ("atrasada", VERSAO))

    def test_mesmo_veredito_e_texto_do_cache_do_projeto(self):  # a regra de uma correção não pode divergir entre as duas leituras
        cache = self.tmp / "cache"
        for ultima, estado in (("1.0.1", "correcao"), ("1.0.2", "atrasada"), ("1.1.1", "atrasada"), ("2.0.1", "atrasada")):
            with self.subTest(ultima=ultima):
                dados = {**ATRASO, "ultima": ultima}
                cache.write_text(json.dumps(dados), encoding="utf-8")
                lida = self.ler({VERSAO: dados})
                self.assertEqual(lida[0], estado)
                self.assertEqual(lida, FC.ler_o_cache(cache, False))

    def test_ausente_nao_e_ok_nem_erro(self):
        self.assertIsNone(VERSOES.prova_da_maquina(VERSAO))
        self.pasta.rmdir()
        self.assertIsNone(VERSOES.prova_da_maquina(VERSAO))
        self.pasta.parent.rmdir()
        self.assertIsNone(VERSOES.prova_da_maquina(VERSAO))

    def test_s9_prova_de_projeto_em_outra_versao_nao_conta(self):
        outra = {"0.9.0": OUTRA_VERSAO}
        self.assertIsNone(self.ler(outra))
        self.assertIsNone(self.ler({}))
        self.assertEqual(self.ler({**outra, VERSAO: ATRASO}), ("atrasada", VERSAO))

    def test_s8_conteudo_fora_da_forma(self):
        casos = {"vazio": "", "json quebrado": "{", "lista": [], "texto": '"0.9.0"', "nulo": "null", "não é UTF-8": b"\xff\xfe",
                 "aninhado": "[" * 60000, "número enorme": '{"1.0.0": ' + "9" * 5000 + "}",
                 "acima do teto": json.dumps({VERSAO: ATRASO}) + " " * 65536,
                 "entrada nula": {VERSAO: None}, "entrada lista": {VERSAO: []}, "entrada vazia": {VERSAO: {}},
                 "chave diferente de atual": {VERSAO: OUTRA_VERSAO}, "não defasada": {VERSAO: {**ATRASO, "defasado": False}},
                 "defasado que não é booleano": {VERSAO: {**ATRASO, "defasado": 1}},
                 "sem ultima": {VERSAO: {"defasado": True, "atual": VERSAO}},
                 "ultima enorme": {VERSAO: {**ATRASO, "ultima": "0.0." + "9" * 5000}},
                 "ultima igual": {VERSAO: {**ATRASO, "ultima": VERSAO}}, "ultima menor": {VERSAO: {**ATRASO, "ultima": "0.9.0"}}}
        for nome, conteudo in casos.items():
            with self.subTest(nome):
                self.assertEqual(self.ler(conteudo), self.ILEGIVEL)

    def test_s8_no_teto_ainda_se_le(self):
        texto = json.dumps({VERSAO: ATRASO})
        self.assertEqual(self.ler(texto + " " * (65536 - len(texto))), ("atrasada", VERSAO))

    def test_s8_o_que_nao_e_arquivo(self):
        alvo = self.tmp / "alvo.json"
        alvo.write_text(json.dumps({VERSAO: ATRASO}), encoding="utf-8")
        casos = {"pasta": self.arquivo.mkdir, "fifo": lambda: os.mkfifo(self.arquivo), "link": lambda: os.symlink(alvo, self.arquivo),
                 "link quebrado": lambda: os.symlink("nao-existe", self.arquivo)}
        for nome, criar in casos.items():
            with self.subTest(nome):
                criar()
                self.ilegivel()
                self.arquivo.rename(self.tmp / nome)

    def test_s8_pasta_da_maquina_que_e_link(self):
        real = self.tmp / "real"
        self.pasta.rename(real)
        (real / "versao-nova.json").write_text(json.dumps({VERSAO: ATRASO}), encoding="utf-8")
        os.symlink(real, self.pasta)
        self.ilegivel()
        (real / "versao-nova.json").unlink()  # sem o arquivo do outro lado, o link também não vale como ausente
        self.ilegivel()

    def test_s8_pasta_que_nao_se_le_nao_vale_como_ausente(self):
        self.pasta.rmdir()
        self.pasta.write_text("", encoding="utf-8")  # um arquivo no lugar da pasta
        self.ilegivel()
        self.pasta.parent.rename(self.tmp / "antes")
        os.symlink(".forge", self.tmp / ".forge")  # laço de link: nem a pasta de cima se lê
        self.ilegivel()

    def test_s6_s7_o_ambiente_nao_desvia_a_leitura(self):
        vazia = str(self.tmp / "vazia")
        with mock.patch.dict(os.environ, {"HOME": vazia, "FORGE_MAQUINA": vazia, **DESLIGADA}):
            self.assertEqual(self.ler({VERSAO: ATRASO}), ("atrasada", VERSAO))

    def test_le_o_que_o_doutor_grava(self):
        codigo = ("import sys; sys.path.insert(0, sys.argv[1]); import doutor; "
                  "doutor.gravar_prova_na_maquina(None, {'estado': 'defasada', 'atual': sys.argv[2], 'ultima': sys.argv[3]})")
        self.pasta.chmod(0o700)
        subprocess.run([sys.executable, "-I", "-c", codigo, str(RAIZ / "hooks"), VERSAO, ULTIMA], check=True, capture_output=True,
                       env={**self.env, "FORGE_MAQUINA": str(self.pasta)}, timeout=60)
        self.assertEqual(VERSOES.prova_da_maquina(VERSAO), ("atrasada", VERSAO))


if __name__ == "__main__":
    unittest.main()
