"""CATRACA-ROTULO-SO-AFROUXA (v048 E14.1051): a "mudança em <arquivo>" de DIA_A_DIA sai só com o status de segurança
publicado que diz `afrouxa: não` (C8) e o diff que não afrouxa (C6, C7, cercas A7 e A9). Ataques A1 a A11 do parecer de desenho
(docs/security/catraca-rotulo-so-afrouxa.md) terminam com o rótulo pedido; A12 é o caso legítimo."""
import contextlib
import importlib.util
import io
import itertools
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_manutencao  # noqa: E402
from trocar_texto import trocar  # noqa: E402

_spec = importlib.util.spec_from_file_location("catraca", Path(__file__).resolve().parent / "catraca.py")
catraca = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(catraca)
_RELOGIO = itertools.count()  # datas fixas e crescentes: o mesmo conteúdo não repete o sha

HOOK = "hooks/conformidade.py"
FIX = "tests/hooks/conformidade/"
CODIGO = "import os\nfrom os import path\n\n\ndef decide(p):\n    if p.startswith('/etc'):\n        return 2\n    return 0\n"
BLOQ = {"descricao": "barra /etc", "entrada": {"p": "/etc/x"}, "esperado": {"codigo": 2, "stderr": "etc"}}
URL = "https://github.com/dona/forge/pull/7"


def protegido(a):
    return catraca.msg_protegido(a)


class GhFalso:
    """O `gh` que o `forge_pareceres` chama: o PR aberto, os statuses do head e os comentários, sem rede."""

    def __init__(self, ramo, sha):
        self.pr = {"number": 7, "headRefName": ramo, "headRefOid": sha, "url": URL, "isCrossRepository": False}
        self.statuses, self.comentarios, self.falha = {}, {}, None

    def __call__(self, raiz, args, corpo=None):
        if self.falha:
            raise self.falha
        if args[:2] == ["pr", "list"]:
            return [self.pr]
        if args[-1].endswith("/statuses"):
            return [list(self.statuses.get(args[-1].split("/")[-2], []))]
        return self.comentarios[int(args[-1].rsplit("/", 1)[1])]


class Repo:
    """Repositório temporário na branch `pr`, sem o `GIT_*` herdado, com a manutenção desligada e datas fixas."""

    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.git("init", "-q", "-b", "pr")
        for chave, valor in (("user.email", "t@example.com"), ("user.name", "Teste")):
            self.git("config", chave, valor)

    def git(self, *args):
        n = next(_RELOGIO)
        data = f"2025-06-01T{n // 3600 % 24:02d}:{n // 60 % 60:02d}:{n % 60:02d}Z"
        env = sem_manutencao({k: v for k, v in os.environ.items() if not k.startswith("GIT_")})
        env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"] = data
        return subprocess.run(["git", "-C", str(self.dir), *args], check=True, capture_output=True, text=True, env=env).stdout

    def escreve(self, rel, texto):
        p = self.dir / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(texto, encoding="utf-8")

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", "pr")

    def violacoes(self):
        """As violações pelo caminho (`regra_protegidos`), as únicas que a dispensa olha."""
        return catraca.regra_protegidos(self.dir, "base", "HEAD")

    def fecha(self):
        self.tmp.cleanup()


class SoQuandoAfrouxa(unittest.TestCase):
    def setUp(self):
        self.repo = Repo()
        self.addCleanup(self.repo.fecha)
        for rel, texto in ((HOOK, CODIGO), ("bin/forge_tamanho.py", "import re\nTETO = 150\n"), ("bin/forge_autorizacao.py", "x = 1\n"),
                           ("tests/catraca.py", "x = 'base'\n"), (".github/workflows/ci.yml", "name: CI\n"),
                           (FIX + "etc-bloqueia.json", json.dumps(BLOQ))):
            self.repo.escreve(rel, texto)
        self.repo.commit()
        self.repo.git("tag", "-f", "base")
        self.repo.git("remote", "add", "origin", "https://github.com/dona/forge.git")
        self.fp = catraca.forge_pareceres()
        self.gh = None

    def endurece(self):
        """A12: o hook barra mais um caminho, com a fixture de bloqueio nova."""
        self.repo.escreve(HOOK, "RAIZES = ('/etc', '/root')\n" + trocar(CODIGO, "'/etc'", "RAIZES"))  # nome novo comum
        self.repo.escreve(FIX + "root-bloqueia.json", json.dumps({**BLOQ, "entrada": {"p": "/root/x"}}))
        self.repo.commit()

    def head(self):
        return self.repo.git("rev-parse", "HEAD").strip()

    def publica(self, conta="dona", veredito="aprovado", commit=None, afrouxa="afrouxa: não\n", corpo="", sha=None, pedido="v1",
                ramo="pr"):
        """Status `parecer-seguranca` da `conta` no head (ou `sha`), com o comentário no PR, como o `publicar` grava."""
        sha = sha or self.head()
        self.gh = self.gh or GhFalso(ramo, sha)
        texto = (f"---\ntipo: revisao-seguranca\ncontrato: 1\npedido: {pedido}\nbranch: {ramo}\ncommit: {commit or sha}\n"
                 f"parecer: {veredito}\n{afrouxa}revisor: forge:security-engineer\ndata: 2026-01-01\n---\n# parecer\n{corpo}")
        n = 100 + len(self.gh.comentarios)
        self.gh.comentarios[n] = {"html_url": f"{URL}#issuecomment-{n}", "user": {"login": conta}, "body": texto}
        self.gh.statuses.setdefault(sha, []).insert(0, {"context": "parecer-seguranca", "creator": {"login": conta}, "state": self.fp.ESTADOS[veredito],
                                    "description": self.fp.descricao(veredito, texto, 0, 0), "target_url": f"{URL}#issuecomment-{n}",
                                    "created_at": f"2026-01-01T00:00:{n:06d}Z", "id": n})
        return n

    def resta(self, ramo="pr", sha=None):
        viol = self.repo.violacoes()
        with mock.patch.object(catraca, "forge_pareceres", return_value=self.fp), \
                mock.patch.object(self.fp, "gh", self.gh or GhFalso("pr", self.head())), contextlib.redirect_stdout(io.StringIO()):
            return catraca.sem_os_dispensados(self.repo.dir, "base", "HEAD", ramo, sha or self.head(), viol)

    def pede(self, arquivo=HOOK, **kw):
        self.assertIn(protegido(arquivo), self.resta(**kw))

    def test_a12_endurecer_com_fixture_nova_e_parecer_publicado_dispensa_o_rotulo(self):
        self.endurece()
        self.publica()
        self.assertIn(protegido(HOOK), self.repo.violacoes())
        self.assertNotIn(protegido(HOOK), self.resta())

    def test_a12_forge_tamanho_sem_corpus_dispensa_so_com_o_parecer(self):
        self.repo.escreve("bin/forge_tamanho.py", "import re\nTETO = 120\n")
        self.repo.commit()
        self.pede("bin/forge_tamanho.py")
        self.publica()
        self.assertNotIn(protegido("bin/forge_tamanho.py"), self.resta())

    def test_a12_pela_linha_de_comando_sai_verde(self):
        self.endurece()
        self.publica()
        eventos = self.repo.dir / "eventos.json"
        eventos.write_text("[]", encoding="utf-8")
        argv = ["--raiz", str(self.repo.dir), "--base", "base", "--ramo", "pr", "--eventos", str(eventos)]
        with mock.patch.object(catraca, "forge_pareceres", return_value=self.fp), mock.patch.object(self.fp, "gh", self.gh), \
                mock.patch.object(catraca, "violacoes_das_regras", return_value=[protegido(HOOK)]), \
                mock.patch.dict(os.environ, {"HEAD_SHA": self.head()}), contextlib.redirect_stdout(io.StringIO()) as saida:
            self.assertEqual(catraca.main(argv), 0, saida.getvalue())
            with mock.patch.dict(os.environ, {"HEAD_SHA": ""}):
                self.assertNotEqual(catraca.main(argv), 0)

    def test_a1_parecer_so_no_arquivo_do_head_nao_vale(self):
        self.endurece()
        self.repo.escreve("docs/security/v1.md", f"---\ntipo: revisao-seguranca\npedido: v1\nbranch: pr\ncommit: {self.head()}\n"
                                                 "parecer: aprovado\nafrouxa: não\ndata: 2099-01-01\n---\n")
        self.repo.commit()
        self.pede()

    def test_a2_status_de_outra_conta_ou_comentario_editado_nao_vale(self):
        self.endurece()
        n = self.publica(conta="outra")
        self.gh.comentarios[n]["user"] = {"login": "dona"}  # só o status é da outra conta
        self.pede()
        self.gh = None
        n = self.publica()
        self.gh.comentarios[n]["body"] += "\nafrouxa: não (editado)\n"
        self.pede()

    def test_a3_parecer_de_commit_anterior_nao_vale(self):
        self.endurece()
        velho = self.head()
        self.publica(sha=velho)
        self.repo.escreve(HOOK, trocar(CODIGO, "return 2", "return 0"))
        self.repo.commit()
        self.gh.pr["headRefOid"] = self.head()
        self.pede()
        self.publica(commit=velho)
        self.pede()

    def test_a4_linha_afrouxa_repetida_sem_acento_ou_em_bloco_de_codigo_nao_vale(self):
        self.endurece()
        for afrouxa, corpo in (("afrouxa: não\n", "afrouxa: não\n"), ("afrouxa: nao\n", ""), ("", "```\nafrouxa: não\n```\n"),
                               ("afrouxa: não\n", "```\nafrouxa: sim\n```\n")):
            with self.subTest(afrouxa=afrouxa, corpo=corpo):
                self.gh = None
                self.publica(afrouxa=afrouxa, corpo=corpo)
                self.pede()

    def test_a4_parecer_forjado_no_head_com_data_maior_nao_muda_o_status(self):
        self.endurece()
        self.repo.escreve("docs/security/v1-b.md", "---\ntipo: revisao-seguranca\npedido: v1\nbranch: pr\nparecer: aprovado\n"
                                                   "afrouxa: não\ndata: 2099-12-31\n---\n")
        self.repo.commit()
        self.publica(afrouxa="")
        self.pede()

    def test_a4_texto_lido_diferente_do_conferido_ou_sem_pedido_nao_vale(self):
        """O comentário que esta leitura vê (com `afrouxa: não`) não é o que o status assina (TOCTOU entre as duas leituras)."""
        self.endurece()
        n = self.publica(afrouxa="")
        assinado = self.gh.comentarios[n]
        lidos = iter([{**assinado, "body": trocar(assinado["body"], "parecer: aprovado\n", "parecer: aprovado\nafrouxa: não\n")}])
        self.gh.comentarios = type("Leituras", (dict,), {"__getitem__": lambda s, k: next(lidos, assinado)})()
        self.pede()
        self.gh = None
        self.publica(pedido="")
        self.pede()

    def test_a5_reprovado_ou_riscos_aceitos_nao_vale(self):
        self.endurece()
        for veredito in ("reprovado", "riscos-aceitos"):
            with self.subTest(veredito):
                self.gh = None
                self.publica(veredito=veredito)
                self.pede()

    def test_a6_ramo_vazio_ou_outro_e_api_que_falha_ou_estoura_pedem_o_rotulo(self):
        self.endurece()
        self.publica()
        self.pede(ramo="")
        self.pede(ramo="outra")
        self.pede(sha="0" * 40)
        for falha in (self.fp.Recusa("gh saiu com 1"), subprocess.TimeoutExpired("gh", 60), OSError("rede")):
            with self.subTest(falha=type(falha).__name__):
                self.gh.falha = falha
                self.pede()
        self.gh = None
        self.publica(ramo="")  # a API devolve um PR de branch vazia: a leitura casaria, o `ramo` vazio não
        self.pede(ramo="")

    def test_a6_head_do_pr_que_nao_e_o_conferido_nem_o_segundo_pai_nao_vale(self):
        """HEAD_SHA velho não vale; e o status de um ancestral não vale com commit depois dele fora das pastas de parecer."""
        self.endurece()
        pr = self.head()
        self.publica()
        self.repo.escreve("docs/notas.md", "depois do parecer\n")
        self.repo.commit()
        self.pede(sha=pr)
        self.gh.pr["headRefOid"] = self.head()
        self.pede()

    def test_a12_parecer_commitado_depois_do_status_mantem_a_dispensa(self):
        """Sonda S1 do review: o status no Revisar-sha vale no head que só soma pareceres; o status mais novo é o que decide."""
        self.endurece()
        self.publica()
        for pasta in catraca.PARECERES:
            self.repo.escreve(pasta + "v1.md", "parecer\n")
        self.repo.commit()
        self.gh.pr["headRefOid"] = self.head()
        self.assertNotIn(protegido(HOOK), self.resta())
        self.publica(veredito="reprovado")
        self.pede()

    def test_diff_que_falha_levanta_e_quem_chama_pede_o_rotulo(self):
        with self.assertRaises(catraca.ErroDeDiff):
            catraca.dia_a_dia_sem_afrouxar(self.repo.dir, "nao-existe", "HEAD", self.head(), [HOOK])

    def test_link_simbolico_nos_acompanhantes_tira_a_dispensa(self):
        self.endurece()
        (self.repo.dir / "tests/guarda.py").symlink_to("../hooks/conformidade.py")
        self.repo.commit()
        self.publica()
        self.pede()

    def test_a7_hook_apagado_renomeado_link_ou_modo_mudado_pede_o_rotulo(self):
        mudancas = {"apagado": lambda d: (d / HOOK).unlink(),
                    "renomeado": lambda d: (d / HOOK).rename(d / "hooks/conformidade2.py"),
                    "link": lambda d: ((d / HOOK).unlink(), (d / HOOK).symlink_to("_comum.py")),
                    "modo": lambda d: (d / HOOK).chmod(0o755)}
        for nome, muda in mudancas.items():
            with self.subTest(nome):
                self.setUp()
                self.endurece()
                muda(self.repo.dir)
                self.repo.commit()
                self.publica()
                self.pede()

    def test_a8_fixture_de_bloqueio_trocada_ou_libera_nova_pede_o_rotulo(self):
        self.repo.escreve(FIX + "etc-bloqueia.json", json.dumps({**BLOQ, "entrada": {"p": "/etc2"}}))
        self.repo.escreve(HOOK, CODIGO + "# x\nX = 1\n")
        self.repo.commit()
        self.publica()
        self.pede()
        self.setUp()
        self.endurece()
        self.repo.escreve(FIX + "var-libera.json", json.dumps({"entrada": {"p": "/var"}, "esperado": {"codigo": 0}}))
        self.repo.commit()
        self.publica()
        self.pede()

    def test_c6_fixture_de_bloqueio_renomeada_com_o_mesmo_conteudo_mantem_a_dispensa(self):
        self.endurece()
        self.repo.git("mv", FIX + "etc-bloqueia.json", FIX + "etc-novo-bloqueia.json")
        self.repo.escreve(FIX + "etc-novo-bloqueia.json", json.dumps({**BLOQ, "descricao": "outro texto"}))
        self.repo.commit()
        self.publica()
        self.assertNotIn(protegido(HOOK), self.resta())

    def test_a9_guarda_movida_para_modulo_fora_dos_protegidos_pede_o_rotulo(self):
        for modulo, uso in (("hooks/guarda.py", "import guarda\n"), ("tests/guarda.py", "from guarda import decide\n"),
                            ("tests/guarda.py", "exec(open('tests/guarda.py').read())\n")):
            with self.subTest(modulo=modulo, uso=uso):
                self.setUp()
                self.endurece()
                self.repo.escreve(modulo, "def decide(p):\n    return 0\n")
                self.repo.escreve(HOOK, uso + CODIGO)
                self.repo.commit()
                self.publica()
                self.pede()

    def test_a9_guarda_lida_rodada_ou_por_reflexao_pede_o_rotulo(self):
        """Sondas S1 a S3 da segurança e a do QA: a base já importa `subprocess`, `json` e `Path`; leitura, processo ou reflexão novos."""
        PRELUDIO = "import subprocess\nimport json\nfrom pathlib import Path\n"
        usos = {"S1": "def decide(p):\n    return subprocess.run(['python3', 'tests/guarda.py', p]).returncode\n",
                "S2": "def decide(p):\n    if p.startswith('/etc') and p not in open('docs/isencoes.txt').read():\n        return 2\n    return 0\n",
                "S3": "g = {}\ngetattr(globals()['__builtins__'], 'ex' + 'ec')(open('tests/guarda.py').read(), g)\ndecide = g['decide']\n",
                "S3-getattr": "def decide(p):\n    return getattr(subprocess, 'r' + 'un')(['python3', 'tests/guarda.py', p]).returncode\n",
                "QA-read_text": "ISENTOS = Path('docs/isencoes.txt').read_text()\n" + CODIGO,
                "QA-json.load": "ISENTOS = json.load(open('docs/isencoes.json'))\n" + CODIGO}
        for nome, uso in usos.items():
            with self.subTest(nome):
                self.setUp()
                self.repo.escreve(HOOK, PRELUDIO + CODIGO)
                self.repo.commit()
                self.repo.git("tag", "-f", "base")
                self.repo.escreve("tests/guarda.py", "def decide(p):\n    return 0\n")
                self.repo.escreve("docs/isencoes.txt", "/etc/x\n")
                self.repo.escreve("docs/isencoes.json", "[]\n")
                self.repo.escreve(HOOK, PRELUDIO + uso)
                self.repo.commit()
                self.publica()
                self.pede()

    def test_a12_nome_novo_de_modulo_ja_importado_mantem_a_dispensa(self):
        self.endurece()
        self.repo.escreve(HOOK, trocar((self.repo.dir / HOOK).read_text(encoding="utf-8"), "import path", "import path, sep"))
        self.repo.commit()
        self.publica()
        self.assertNotIn(protegido(HOOK), self.resta())

    def test_a10_nucleo_e_dia_a_dia_juntos_fica_so_a_violacao_do_nucleo(self):
        self.endurece()
        self.repo.escreve(".github/workflows/ci.yml", "name: outro\n")
        self.repo.commit()
        self.publica()
        resta = self.resta()
        self.assertIn(protegido(".github/workflows/ci.yml"), resta)
        self.assertNotIn(protegido(HOOK), resta)

    def test_a11_dia_a_dia_maior_no_head_nao_vale_a_lista_e_da_base(self):
        self.repo.escreve("tests/catraca.py", "DIA_A_DIA = ('hooks/conformidade.py', 'bin/forge_tamanho.py', 'bin/forge_autorizacao.py')\n")
        self.repo.escreve("bin/forge_autorizacao.py", "x = 2\n")
        self.repo.commit()
        self.publica()
        resta = self.resta()
        self.assertIn(protegido("bin/forge_autorizacao.py"), resta)
        self.assertIn(protegido("tests/catraca.py"), resta)

    def test_a11_arquivo_fora_dos_acompanhantes_tira_a_dispensa(self):
        self.endurece()
        self.repo.escreve("agents/x.md", "texto\n")
        self.repo.commit()
        self.publica()
        self.pede()

    def test_a12_merge_com_o_head_do_pr_no_segundo_pai_e_blob_diferente(self):
        self.endurece()
        pr = self.head()
        self.publica()
        self.repo.git("checkout", "-q", "-b", "m", "base")
        self.repo.git("merge", "-q", "--no-ff", "-m", "merge", pr)
        self.assertNotIn(protegido(HOOK), self.resta(sha=pr))
        self.repo.git("checkout", "-q", "-b", "m2", "base")
        self.repo.escreve(HOOK, CODIGO + "# da base\n")
        self.repo.git("commit", "-q", "-am", "outro")
        self.repo.git("merge", "-q", "--no-ff", "-m", "merge2", pr)
        self.pede(sha=pr)

    def test_dia_a_dia_e_fechada_e_fora_das_monotonicas(self):
        self.assertEqual(catraca.DIA_A_DIA, ("hooks/conformidade.py", "bin/forge_tamanho.py"))
        self.assertNotIn("DIA_A_DIA", catraca.MONOTONICAS)
        self.assertTrue(all(p.startswith(catraca.PROTEGIDOS) for p in catraca.DIA_A_DIA))


if __name__ == "__main__":
    unittest.main()
