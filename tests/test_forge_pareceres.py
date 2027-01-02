"""G2.1 (pedido v0481, ADR 0019; modelo de ameaças docs/security/ameacas/g2-parecer-status.md): `forge-check parecer publicar`
confere o parecer local e o publica como comentário do PR e status do commit, com o agregado `pareceres`. Sem rede: o `gh` é um
falso no PATH que guarda o estado num JSON e registra cada chamada; nenhum status de verdade é gravado."""
import base64
import contextlib
import functools
import hashlib
import http.server
import inspect
import io
import itertools
import json
import os
import pty
import select
import shutil
import signal
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import time
import types
import unittest
import zlib
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import remoto_sem_manutencao, sem_git_herdado, sem_manutencao  # noqa: E402
from apoio_carregar import carregar  # noqa: E402
from apoio_git_armadilha import ATRIBUTOS, QUEM, Armadilha, sh_git  # noqa: E402
from trocar_texto import trocar  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "hooks"))
import _autoria  # noqa: E402

BRANCH, PEDIDO = "melhoria/v9-publicar", "v9"

GH_FALSO = r'''
import json, os, sys
d = os.environ["GH_FALSO"]
estado = json.load(open(os.path.join(d, "estado.json")))
a = sys.argv[1:]
open(os.path.join(d, "chamadas.log"), "a").write(json.dumps(a) + "\n")
def sai(obj):
    json.dump(estado, open(os.path.join(d, "estado.json"), "w")); print(json.dumps(obj)); sys.exit(0)
if estado.get("falha") or estado.get("falha_em") in a:
    sys.exit(1)
if a[:2] == ["pr", "list"]:
    sai(estado["prs"])
if a == ["api", "user"]:
    sai({"login": estado["login"]})
corpo = json.loads(sys.stdin.read() or "{}") if "--input" in a else {}
alvo = a[-3] if "--input" in a else a[-1]
url = estado["prs"][0]["url"] if estado["prs"] else ""
for queda in estado.get("quedas", []):  # [método, trecho da rota, vezes, código HTTP]: a primeira que casa e ainda tem vez
    if queda[0] == ("POST" if "POST" in a else "GET") and queda[1] in alvo and queda[2]:
        queda[2] -= 1
        json.dump(estado, open(os.path.join(d, "estado.json"), "w"))
        sys.exit(f"gh: erro do servidor (HTTP {queda[3]})")
if alvo.endswith("/comments") and "POST" in a:  # um id por comentário, a partir do 501
    n = 501 + estado.get("criados", 0)
    estado["criados"] = n - 500
    estado.setdefault("comentarios", {})[str(n)] = {
        "id": n, "body": corpo["body"] + estado.get("sujar", ""), "user": {"login": estado["login"]},
        "html_url": estado.get("url_lida", f"{url}#issuecomment-{n}")}
    sai({"id": n, "html_url": f"{url}#issuecomment-{n}"})
if "/comments?" in alvo and "--slurp" in a:  # a lista do PR, um comentário por página
    sai([[c] for c in estado.get("comentarios", {}).values()])
if "/issues/comments/" in alvo and alvo.rsplit("/", 1)[1] in estado.get("comentarios", {}):
    sai(estado["comentarios"][alvo.rsplit("/", 1)[1]])
if "/statuses/" in alvo and "POST" in a:
    estado["statuses"].insert(0, corpo | {"creator": {"login": estado["login"]}}); sai(corpo)
if a[:2] == ["pr", "view"]:
    sai(estado["pr_view"])
if alvo.endswith("/statuses") and "--slurp" in a and "por_commit" in estado:
    sai(estado["por_commit"].get(alvo.split("/")[-2], [[]]))
if alvo.endswith("/statuses") and "--slurp" in a:
    sai(estado["paginas"] if "paginas" in estado else [estado["statuses"]])
sys.exit(1)
'''


SEM_RESPOSTA = "o origin não respondeu ao git ls-remote"  # o começo da Recusa da `lista_fechada` (RQ2 da M10.2)

# Um processo com a codificação do sistema do `LC_ALL`: lê com a função e os argumentos do argv e devolve a codificação, o resultado
# (ou o texto da Recusa) e o último comando do git, em bytes.
LEITURA_FILHO = r'''
import json, os, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(sys.argv[1]).parents[1] / "tests"))
from apoio_carregar import carregar
fp = carregar("forge_pareceres_filho", sys.argv[1])
chamadas, rodar = [], subprocess.run
fp.subprocess.run = lambda args, **k: chamadas.append(args) or rodar(args, **k)
try:
    lido = getattr(fp, sys.argv[2])(*sys.argv[3:])
except fp.Recusa as e:
    lido = f"Recusa: {e}"
print(json.dumps([sys.getfilesystemencoding(), lido, [os.fsencode(a).hex() for a in chamadas[-1]]]))
'''


@functools.lru_cache(maxsize=None)
def fp():
    """bin/forge_pareceres.py carregado sob demanda: sem ele (a base), cada teste falha sozinho."""
    return carregar("forge_pareceres_teste", RAIZ / "bin" / "forge_pareceres.py")


@functools.lru_cache(maxsize=None)
def fc():
    return carregar("forge_check_pareceres", RAIZ / "bin" / "forge-check")


def parecer(commit, veredito="aprovado", tipo="review", achados="", pedido=PEDIDO):
    return (f"---\ntipo: {tipo}\ncontrato: 1\npedido: {pedido}\nbranch: {BRANCH}\ncommit: {commit}\nparecer: {veredito}\n"
            f"revisor: forge:tech-lead\ndata: 2026-11-24\n---\n# Review: {pedido}\n\n{achados}## Parecer\nSíntese.\n")


def grafias(texto):
    """E1.4222: {nome: o `texto` do parecer com branco sobrando no cabeçalho}, que o `ler_frontmatter` do `forge-check` aceita."""
    linha, corpo = f"branch: {BRANCH}\n", "---\n# Review"
    return {"espaço no fim": trocar(texto, linha, f"branch: {BRANCH} \n"), "dois espaços": trocar(texto, linha, f"branch:  {BRANCH}\n"),
            "tab no fim": trocar(texto, linha, f"branch: {BRANCH}\t\n"), "tab antes": trocar(texto, linha, f"branch: \t{BRANCH}\n"),
            "fecho com espaço": trocar(texto, corpo, "--- \nbranch: citada\n---\n# Review"),
            "fecho com tab": trocar(texto, corpo, "---\t\nbranch: citada\n---\n# Review"),
            "abertura com espaço": trocar(texto, "---\n", "--- \n", 1)}


def autoria(caso, destino, conferido=None, arquivo=f"docs/reviews/{PEDIDO}.md"):
    """C3 (M9.3): o pedido `v9` na raiz de `caso.repo` com um brief selado de código da branch para `destino` e, com `conferido`
    (o texto de `arquivo`), a linha `parecer conferido <P>` de um commit P, filho de `caso.a`, que grava esse texto."""
    git = functools.partial(subprocess.run, cwd=caso.repo, capture_output=True, text=True, check=True)
    (caso.repo / "docs" / "briefs").mkdir(parents=True, exist_ok=True), (caso.repo / "docs" / "pedidos").mkdir(exist_ok=True)
    brief = (f"Agente destino: {destino}\nPedido: {PEDIDO}\nTipo: codigo\nBranch: {BRANCH}   Base: develop\nEtapa: codigo\n\n"
             "## Objetivo\nO código.\n").encode()
    (caso.repo / "docs" / "briefs" / "v9-codigo.md").write_bytes(brief)
    linhas = [f"- 2026-12-03 10:00: brief selado docs/briefs/v9-codigo.md {hashlib.sha256(brief).hexdigest()}"]
    if conferido is not None:
        indice = {**caso.env, "GIT_INDEX_FILE": str(caso.tmp / "indice-p")}
        blob = git(["git", "hash-object", "-w", "--stdin"], input=conferido, env=caso.env).stdout.strip()
        git(["git", "read-tree", caso.a], env=indice)
        git(["git", "update-index", "--add", "--cacheinfo", f"100644,{blob},{arquivo}"], env=indice)
        arvore = git(["git", "write-tree"], env=indice).stdout.strip()
        p = git(["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit-tree", arvore, "-p", caso.a, "-m", "parecer"],
                env=caso.env).stdout.strip()
        linhas.append(f"- 2026-12-03 11:00: parecer conferido {p} {arquivo}")
    (caso.repo / "docs" / "pedidos" / f"{PEDIDO}.md").write_text(f"# {PEDIDO}\n\n## Histórico\n" + "\n".join(linhas) + "\n",
                                                                encoding="utf-8")


class GhFalso(unittest.TestCase):
    """Um clone do Forge em `~/.forge-contrib/wt/` com um commit, a pasta de controle da máquina (M4.1) e o `gh` falso no PATH; o
    ambiente herdado não chega ao `gh`. A conta aceita é a dona do `origin` (`dono`, M1.4)."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(subprocess.run, ["rm", "-rf", str(self.tmp)])
        self.repo, self.bin = self.tmp / ".forge-contrib" / "wt" / "repo", self.tmp / "bin"
        self.controle = self.tmp / ".forge-contrib" / ".forge" / "run"
        self.repo.mkdir(parents=True), self.bin.mkdir(), self.controle.mkdir(parents=True)
        self.env = sem_manutencao({"PATH": "/usr/bin:/bin", "HOME": str(self.tmp), "GIT_CONFIG_NOSYSTEM": "1"})
        for args in (["init", "-q", "-b", "develop"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q",
                                                       "--allow-empty", "-m", "base"],
                     ["remote", "add", "origin", "https://github.com/dono/repo.git"]):  # M18.1: o remoto do PR
            subprocess.run(["git", *args], cwd=self.repo, env=self.env, check=True)
        self.sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.repo, env=self.env, capture_output=True, text=True).stdout.strip()
        gh = self.bin / "gh"
        gh.write_text(f"#!{sys.executable} -I\n{GH_FALSO}", encoding="utf-8")
        gh.chmod(0o755)
        self.estado({"prs": [{"number": 7, "headRefName": BRANCH, "headRefOid": self.sha, "isCrossRepository": False,
                              "url": "https://github.com/dono/repo/pull/7"}], "login": "dono", "statuses": []})
        ambiente = {"PATH": f"{self.bin}:/usr/bin:/bin", "GH_FALSO": str(self.tmp), "HOME": str(self.tmp)}
        p = mock.patch.dict(os.environ, ambiente, clear=True)
        p.start()
        self.addCleanup(p.stop)
        self.casa_do_dono(self.tmp / "dono")

    def casa_do_dono(self, casa):
        """A casa do usuário do processo (`pwd`), de onde o `publicar` lê o registro de autoria, e a pasta da máquina dela para quem
        grava (`FORGE_MAQUINA`): sempre temporárias. Fora de `<tmp>`, o clone de `<tmp>/.forge-contrib/wt/` não é da área."""
        casa.mkdir(exist_ok=True)
        self.maquina = casa / ".forge" / "maquina"
        for troca in (mock.patch("pwd.getpwuid", return_value=types.SimpleNamespace(pw_dir=str(casa))),
                      mock.patch.dict(os.environ, {"FORGE_MAQUINA": str(self.maquina)})):
            troca.start()
            self.addCleanup(troca.stop)

    def registrar(self, base, registro):
        """O registro de autoria na pasta da máquina, como o hook o grava; `base` é a pasta acima de `.forge/run`."""
        self.assertTrue(_autoria.gravar(base, registro))

    def estado(self, novo=None, **mudar):
        arq = self.tmp / "estado.json"
        atual = novo if novo is not None else json.loads(arq.read_text(encoding="utf-8")) | mudar
        arq.write_text(json.dumps(atual), encoding="utf-8")
        return atual

    def chamadas(self):
        log = self.tmp / "chamadas.log"
        return [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines()] if log.exists() else []

    def gravou_status(self):
        return [c for c in self.chamadas() if any("/statuses/" in x for x in c) and "POST" in c]


class Publicar(GhFalso):
    def publicar(self, texto=None, veredito="aprovado", exigidos=("review",), branch=BRANCH):
        return fp().publicar(str(self.repo), "review", veredito, texto or parecer(self.sha), self.sha, branch, 0, 0, list(exigidos))

    def test_publica_comentario_status_e_agregado(self):
        url, agregado = self.publicar()
        self.assertEqual(url, "https://github.com/dono/repo/pull/7#issuecomment-501")
        self.assertEqual(agregado, ("success", "todos os exigidos"))
        review, agreg = self.estado()["statuses"][1], self.estado()["statuses"][0]
        texto_sha = hashlib.sha256(parecer(self.sha).strip().encode()).hexdigest()
        self.assertEqual((review["context"], review["state"], review["target_url"]), ("parecer-review", "success", url))
        self.assertEqual(review["description"], f"aprovado · sha256 {texto_sha} · 0 bloqueantes · 0 recomendados")
        self.assertEqual((agreg["context"], agreg["state"]), ("pareceres", "success"))
        self.assertNotIn("target_url", agreg)  # o agregado não aponta para um comentário
        pendente = self.estado()["statuses"][2]  # QA A1 do #878: o agregado sai de `success` antes do status do papel
        self.assertEqual((pendente["context"], pendente["state"]), ("pareceres", "pending"))

    def test_falha_entre_o_papel_e_o_agregado_nao_deixa_success(self):
        """QA A1 do #878 (sonda S2): o `pareceres` velho em `success`, a API cai depois do status do papel `reprovado`."""
        self.estado(statuses=[{"context": "pareceres", "state": "success", "creator": {"login": "dono"}}], falha_em="--slurp")
        with self.assertRaisesRegex(fp().Recusa, "já gravado: o comentário no PR #7, pareceres pending, parecer-review failure"):
            self.publicar(veredito="reprovado")
        agregados = [s for s in self.estado()["statuses"] if s["context"] == "pareceres"]
        self.assertEqual(agregados[0]["state"], "pending", "o mais novo do agregado nunca fica success velho")

    def test_falha_antes_do_status_diz_o_que_ficou(self):
        self.estado(falha_em="repos/dono/repo/issues/comments/501")
        with self.assertRaisesRegex(fp().Recusa, "já gravado: o comentário no PR #7$"):
            self.publicar()
        self.assertEqual(self.gravou_status(), [])

    def test_lista_de_prs_ilegivel(self):
        self.estado(prs=7)
        with self.assertRaisesRegex(fp().Recusa, "0 PR aberto"):
            self.publicar()

    def test_reprovado_grava_failure_e_agregado_pending(self):
        _, agregado = self.publicar(veredito="reprovado")
        self.assertEqual(agregado, ("pending", "faltam: parecer-review"))
        self.assertEqual(self.estado()["statuses"][1]["state"], "failure")

    def test_c20_corpo_devolvido_difere_do_local(self):
        self.estado(sujar="x")
        with self.assertRaisesRegex(fp().Recusa, "M5.3"):
            self.publicar()
        self.assertEqual(self.gravou_status(), [])

    def test_crlf_devolvido_vale(self):
        self.publicar(texto=trocar(parecer(self.sha), "\n", "\r\n"))
        self.assertEqual(len(self.gravou_status()), 3)

    def test_comentario_de_outro_pr(self):
        self.estado(url_lida="https://github.com/dono/repo/pull/8#issuecomment-501")
        with self.assertRaisesRegex(fp().Recusa, "não é do PR #7"):
            self.publicar()
        self.assertEqual(self.gravou_status(), [])

    def test_commit_que_nao_e_head_do_pr(self):
        self.estado(prs=[{"number": 7, "headRefName": BRANCH, "headRefOid": "f" * 40, "url": "u"}])
        with self.assertRaisesRegex(fp().Recusa, "não é o head"):
            self.publicar()
        self.assertFalse([c for c in self.chamadas() if "POST" in c])

    def test_branch_de_nome_parecido_nao_casa(self):
        for nome in (BRANCH + "-2", "x" + BRANCH, BRANCH.upper()):
            with self.subTest(nome=nome):
                self.estado(prs=[{"number": 7, "headRefName": nome, "headRefOid": self.sha, "url": "u"}])
                with self.assertRaisesRegex(fp().Recusa, "0 PR aberto"):
                    self.publicar()

    def test_dois_prs_da_branch(self):
        pr = {"number": 7, "headRefName": BRANCH, "headRefOid": self.sha, "url": "u"}
        self.estado(prs=[pr, pr | {"number": 8}])
        with self.assertRaisesRegex(fp().Recusa, "2 PR"):
            self.publicar()

    def test_c3_tipo_ou_veredito_fora_da_lista(self):
        for tipo, veredito in (("Review", "aprovado"), ("plano-tecnico", "aprovado"), ("review", "Aprovado")):
            with self.subTest(tipo=tipo, veredito=veredito), self.assertRaises(fp().Recusa):
                fp().publicar(str(self.repo), tipo, veredito, parecer(self.sha), self.sha, BRANCH, 0, 0, ["review"])
        with self.assertRaises(fp().Recusa):
            fp().publicar(str(self.repo), "review", "aprovado", parecer(self.sha), self.sha[:12], BRANCH, 0, 0, ["review"])
        self.assertEqual(self.chamadas(), [])

    def test_c19_conta_da_sessao_fora_da_lista_recusa(self):
        """M1.4: `GH_TOKEN` de outra conta no ambiente; o `publicar` recusa antes de gravar qualquer coisa."""
        for login in ("outra", None, ""):
            with self.subTest(login):
                self.estado(login=login)
                with self.assertRaisesRegex(fp().Recusa, "M1.4"):
                    self.publicar()
                self.assertFalse([c for c in self.chamadas() if "POST" in c], "gravou")

    def test_conta_da_sessao_em_outra_caixa_publica(self):
        self.estado(login="Dono")
        self.assertEqual(self.publicar()[1], ("success", "todos os exigidos"))

    def test_m4_1_registra_cada_publicacao_na_pasta_de_controle(self):
        self.publicar()
        linhas = (self.controle / "pareceres-publicados.jsonl").read_text(encoding="utf-8").splitlines()
        sha256 = hashlib.sha256(parecer(self.sha).strip().encode()).hexdigest()
        self.assertEqual([json.loads(x) for x in linhas],
                         [{"sha": self.sha, "contexto": "parecer-review", "sha256": sha256, "comentario": 501}])

    def test_m4_1_sem_pasta_de_controle_nada_se_grava(self):
        subprocess.run(["rm", "-rf", str(self.controle)], check=True)
        with self.assertRaisesRegex(fp().Recusa, "M4.1"):
            self.publicar()
        self.assertFalse([c for c in self.chamadas() if "POST" in c], "gravou")

    def test_m4_1_registro_por_link_nao_grava_status(self):
        alvo = self.tmp / "fora.jsonl"
        (self.controle / "pareceres-publicados.jsonl").symlink_to(alvo)
        with self.assertRaisesRegex(fp().Recusa, "M4.1"):
            self.publicar()
        self.assertFalse(alvo.exists(), "seguiu o link")
        self.assertEqual(self.gravou_status(), [])

    def test_c17_gh_com_erro_ou_ausente(self):
        self.estado(falha=True)
        with self.assertRaisesRegex(fp().Recusa, "saiu com 1"):
            self.publicar()
        os.environ["PATH"] = "/nada"
        with self.assertRaisesRegex(fp().Recusa, "sem resposta legível"):
            self.publicar()


class VereditoTrocado(GhFalso):
    """E1.4197: o `publicar` recusa, antes de comentar no PR, aprovar o commit que o mesmo papel já reprovou na mesma branch; o caminho
    é o commit novo, revisado de novo. Reprovar nunca é recusado por isso, nem quando os statuses não se leem."""
    PR = "https://github.com/dono/repo/pull/7"

    def publicar(self, veredito="aprovado", sha=None, tipo="review"):
        sha = sha or self.sha
        return fp().publicar(str(self.repo), tipo, veredito, parecer(sha, veredito, tipo), sha, BRANCH, 0, 0, [tipo])

    def status(self, veredito, n=400, branch=BRANCH, tipo="review", conta="dono", **mudar):
        """O status de uma publicação anterior no commit, com o comentário `n` guardado no falso; `corpo` troca só o comentário."""
        texto = trocar(parecer(self.sha, veredito, tipo), f"branch: {BRANCH}", f"branch: {branch}")
        url = f"{self.PR}#issuecomment-{n}"
        comentario = {"id": n, "body": mudar.pop("corpo", texto), "html_url": url, "user": {"login": conta}}
        self.estado(comentarios=self.estado().get("comentarios", {}) | {str(n): comentario})
        return {"context": fp().CONTEXTOS[tipo], "state": fp().ESTADOS[veredito], "target_url": url, "creator": {"login": conta},
                "description": fp().descricao(veredito, texto, 0, 0)} | mudar

    def assert_recusado(self, veredito="aprovado", trecho="commit novo"):
        antes, registro = self.estado()["statuses"], self.controle / "pareceres-publicados.jsonl"
        linhas, feitas = registro.read_bytes() if registro.exists() else b"", len(self.chamadas())
        with self.assertRaisesRegex(fp().Recusa, trecho):
            self.publicar(veredito)
        self.assertFalse([c for c in self.chamadas()[feitas:] if "POST" in c], "gravou no GitHub")
        self.assertEqual(self.estado()["statuses"], antes)
        self.assertEqual(registro.read_bytes() if registro.exists() else b"", linhas, "gravou no registro")

    def test_reprovado_para_aprovado_nada_grava(self):
        for segundo in ("aprovado", "riscos-aceitos"):
            with self.subTest(segundo):
                self.estado(statuses=[])
                self.publicar("reprovado")
                self.assert_recusado(segundo, "`reprovado`.*commit novo.*nova revisão nele")

    def test_aprovado_para_reprovado_publica(self):
        """O freio do revisor: o reprovado sai no commit aprovado, o status passa a falha e o commit não volta a aprovado."""
        for primeiro in ("aprovado", "riscos-aceitos"):
            with self.subTest(primeiro):
                self.estado(statuses=[])
                self.assertEqual(self.publicar(primeiro)[1][0], "success")
                self.assertEqual(self.publicar("reprovado")[1], ("pending", "faltam: parecer-review"))
                self.assertEqual([s["state"] for s in self.estado()["statuses"] if s["context"] == "parecer-review"],
                                 ["failure", "success"])
                self.assert_recusado()

    def test_reprovado_publica_sem_ler_os_statuses(self):
        """A leitura que falha não segura o reprovado: o status do papel fica em falha e o agregado, em `pending`."""
        self.estado(statuses=[self.status("aprovado")], falha_em="--slurp")
        with self.assertRaisesRegex(fp().Recusa, "já gravado: o comentário no PR #7, pareceres pending, parecer-review failure"):
            self.publicar("reprovado")
        self.assertEqual([s["state"] for s in self.estado()["statuses"][:2]], ["failure", "pending"])

    def test_reprovado_antigo_sob_um_aprovado_mais_novo(self):
        self.estado(statuses=[self.status("aprovado", 401), self.status("reprovado", 400)])
        self.assert_recusado()

    def test_troca_na_segunda_pagina(self):
        self.estado(paginas=[[self.status("aprovado", 401)], [self.status("reprovado", 400)]])
        self.assert_recusado()

    def test_troca_da_conta_dona_em_outra_caixa(self):
        self.estado(statuses=[self.status("reprovado", conta="Dono")])
        self.assert_recusado()

    def test_leitura_dos_statuses_que_falha_nao_aprova(self):
        self.estado(falha_em="--slurp")
        self.assert_recusado(trecho="saiu com 1")
        self.estado(falha_em=None, paginas={"message": "erro"})
        self.assert_recusado(trecho="ilegíveis")

    def test_status_do_papel_que_nao_se_le(self):
        for mudar in ({"description": "reprovado"}, {"description": None}, {"target_url": None}, {"target_url": 7}):
            with self.subTest(mudar):
                self.estado(statuses=[self.status("reprovado", branch="melhoria/outra", **mudar)])
                self.assert_recusado()

    def test_comentario_editado_para_outra_branch(self):
        """O texto trocado depois do status não prova que a publicação era de outra branch."""
        falso = trocar(parecer(self.sha, "reprovado"), BRANCH, "melhoria/outra")
        self.estado(statuses=[self.status("reprovado", corpo=falso)])
        self.assert_recusado()

    def test_comentario_sem_branch(self):
        texto = trocar(parecer(self.sha, "reprovado"), f"branch: {BRANCH}\n", "")
        self.estado(statuses=[self.status("reprovado", corpo=texto, description=fp().descricao("reprovado", texto, 0, 0))])
        self.assert_recusado()

    def test_comentario_apagado_ou_que_nao_e_objeto(self):
        self.estado(statuses=[self.status("reprovado")], comentarios={})
        self.assert_recusado(trecho="saiu com 1")
        self.estado(comentarios={"400": []})
        self.assert_recusado(trecho="já gravado: nada$")

    def test_mesmo_veredito_republica(self):
        for veredito in ("aprovado", "reprovado"):
            with self.subTest(veredito):
                self.estado(statuses=[])
                self.publicar(veredito), self.publicar(veredito)
                do_papel = [s["state"] for s in self.estado()["statuses"] if s["context"] == "parecer-review"]
                self.assertEqual(do_papel, [fp().ESTADOS[veredito]] * 2)

    def test_commit_novo_muda_o_veredito(self):
        """O caminho legítimo: o reprovado fica no commit antigo e o aprovado sai no novo, o head do PR."""
        self.estado(por_commit={self.sha: [[self.status("reprovado")]]})
        self.assert_recusado()
        novo = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit-tree", "HEAD^{tree}", "-p", "HEAD", "-m",
                               "volta"], cwd=self.repo, env=self.env, capture_output=True, text=True, check=True).stdout.strip()
        self.estado(prs=[self.estado()["prs"][0] | {"headRefOid": novo}])
        self.publicar(sha=novo)
        self.assertEqual(self.estado()["statuses"][1]["state"], "success")
        self.assertTrue(all(c[-3].endswith(f"/statuses/{novo}") for c in self.gravou_status()))

    def test_outra_branch_outro_tipo_ou_outra_conta_nao_trocam(self):
        """Fora da troca, como no `veredito_trocado`: o parecer do mesmo commit em outra branch e o de outro papel; e o status de
        conta que a leitura ignora (M1.4)."""
        for nome, extra in (("branch", {"branch": "melhoria/outra"}), ("tipo", {"tipo": "qa"}), ("conta", {"conta": "outra"})):
            with self.subTest(nome):
                self.estado(statuses=[self.status("reprovado", **extra)])
                self.publicar()
                self.assertEqual(self.estado()["statuses"][1]["state"], "success")

    def test_outra_branch_com_espaco_sobrando_segue_de_outra(self):
        texto = trocar(parecer(self.sha, "reprovado"), f"branch: {BRANCH}", "branch:  melhoria/outra \t")
        self.estado(statuses=[self.status("reprovado", corpo=texto, description=fp().descricao("reprovado", texto, 0, 0))])
        self.publicar()
        self.assertEqual(self.estado()["statuses"][1]["state"], "success")


class RemotoDoPr(GhFalso):
    """M18.1 (T18, C23): o PR em que se publica é do repositório do `origin` da cópia e a branch é dele; `GH_REPO` apontado para
    outro repositório, remoto de outro projeto ou PR de fork recusam antes de qualquer gravação."""

    publicar = Publicar.publicar

    def origin(self, url):
        subprocess.run(["git", "remote", "set-url", "origin", url], cwd=self.repo, env=self.env, check=True)

    def recusa(self, trecho):
        with self.assertRaises(Exception) as erro:  # outra exceção (o `m.groups()` de None) é falha, não erro do teste
            self.publicar()
        self.assertIsInstance(erro.exception, fp().Recusa, repr(erro.exception))
        self.assertRegex(str(erro.exception), trecho)
        self.assertFalse([c for c in self.chamadas() if "POST" in c], "nada gravado")

    def test_c23_remoto_diferente_do_pr(self):
        """Sessão de projeto com `GH_REPO` no Forge: o `gh` acha o PR do Forge, o `origin` da cópia é o do projeto."""
        self.origin("https://github.com/outro/projeto.git")
        self.recusa(r"PR #7 \(https://github.com/dono/repo/pull/7\) não é do repositório do `origin` da cópia \(M18.1\)")

    def test_c23_pr_de_outro_repositorio_com_o_mesmo_dono(self):
        self.estado(prs=[self.estado()["prs"][0] | {"url": "https://github.com/dono/repo-2/pull/7"}])
        self.recusa("não é do repositório do `origin`")

    def test_c23_pr_de_fork_com_a_mesma_branch(self):
        for cruzado in ({"isCrossRepository": True}, {"isCrossRepository": None}, {}):
            with self.subTest(cruzado=cruzado):
                pr = {k: v for k, v in self.estado()["prs"][0].items() if k != "isCrossRepository"}
                self.estado(prs=[pr | cruzado])
                self.recusa("vem de outro repositório")

    def test_c23_sem_origin_ou_origin_fora_das_formas(self):
        subprocess.run(["git", "remote", "remove", "origin"], cwd=self.repo, env=self.env, check=True)
        self.recusa("o `origin` da cópia não é um repositório lido")
        subprocess.run(["git", "remote", "add", "origin", "x"], cwd=self.repo, env=self.env, check=True)
        for url in ("/workspaces/repo", "file:///tmp/x@github.com:dono/repo", "https://github.com/dono/repo/extra",
                    "http://github.com/dono/repo.git", "http://x-access-token:abc@github.com/dono/repo.git",  # G2 R2: sem TLS
                    # E900.954: o que o git lê de outro jeito
                    "https://x#@github.com/dono/repo", "https://x?@github.com/dono/repo", "https://github.com#x/dono/repo",
                    "https://github.com?x/dono/repo", "x#@github.com:dono/repo", "git@github.com/dono/repo",
                    "ssh://x%2F@github.com/dono/repo", "[x]@github.com:dono/repo", "ssh://git@github.com:dono/repo",
                    "https://github.com:dono/repo", "ssh://git@x%2Fgithub.com/dono/repo"):
            with self.subTest(url=url):
                self.origin(url)
                self.recusa("o `origin` da cópia não é um repositório lido")

    def test_c23_post_vai_ao_repositorio_do_origin(self):
        """M18.1 A2 (G2 R3): com `GH_REPO` noutro repositório, o `gh` resolveria `{owner}/{repo}` para ele; o comentário, a
        releitura dele e os três status vão ao host e ao caminho da tupla conferida do `origin` (`pr_aberto` a devolve)."""
        self.origin("git@GHE.exemplo.com:Dono/Repo.git")
        self.estado(prs=[self.estado()["prs"][0] | {"url": "https://ghe.exemplo.com/dono/repo/pull/7"}])
        os.environ["GH_REPO"] = "outro/projeto"
        self.publicar()
        api = ["api", "--hostname", "ghe.exemplo.com"]
        status = [*api, "-X", "POST", f"repos/dono/repo/statuses/{self.sha}", "--input", "-"]
        escritas = [c for c in self.chamadas() if "POST" in c or c[-1].endswith("/issues/comments/501")]
        self.assertEqual(escritas, [[*api, "-X", "POST", "repos/dono/repo/issues/7/comments", "--input", "-"],
                                    [*api, "repos/dono/repo/issues/comments/501"], status, status, status])

    def test_c23_origin_por_git_config_no_ambiente_ignorado(self):
        """M1.4 (G2 R4): `GIT_CONFIG_COUNT/KEY/VALUE` no ambiente apontando o `origin` para outro repositório (a URL trocada
        ou reescrita por `insteadOf`) não mudam a tupla; o `git remote get-url` roda sem `GIT_*` herdado."""
        for chave, valor in (("remote.origin.url", "https://github.com/outro/projeto.git"),
                             ("url.https://github.com/outro/projeto.git.insteadOf", "https://github.com/dono/repo.git")):
            with self.subTest(chave=chave), mock.patch.dict(os.environ, {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": chave,
                                                                         "GIT_CONFIG_VALUE_0": valor}):
                self.assertEqual(fp().repositorio_do_remoto(str(self.repo)), ("github.com", "dono", "repo"))

    def test_formas_do_remoto_que_valem(self):
        for url in ("https://github.com/dono/repo", "https://github.com/Dono/Repo.git/", "git@github.com:dono/repo.git",
                    "ssh://git@github.com/dono/repo.git", "https://x-access-token:abc@github.com/dono/repo.git"):
            with self.subTest(url=url):
                self.origin(url)
                self.assertEqual(fp().repositorio_do_remoto(str(self.repo)), ("github.com", "dono", "repo"))
        self.origin("https://github.com/dono/repo.git")
        self.estado(prs=[self.estado()["prs"][0] | {"url": "https://github.com/DONO/Repo/pull/7"}])
        self.assertEqual(self.publicar()[1], ("success", "todos os exigidos"))


class GitLidoConfigNeutra(unittest.TestCase):
    """E1.721 (v049, cartão GIT-LIDO-HERDA-CONFIG-DO-USUARIO): o `git_lido` roda sem a config global e sem a de sistema do
    usuário; um `url.<x>.insteadOf` nelas reescreveria o `origin` lido e o publicar iria ao repositório de outro dono. Um
    teste por variável; a de sistema vem de um `git` no PATH que exporta `GIT_CONFIG_SYSTEM` antes do git real (o
    `GIT_CONFIG_NOSYSTEM=1` vence o `GIT_CONFIG_SYSTEM`)."""

    ATAQUE = '[url "https://github.com/outro/projeto.git"]\n\tinsteadOf = https://github.com/dono/repo.git\n'

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.home, self.repo, self.bin = self.tmp / "home", self.tmp / "repo", self.tmp / "bin"
        for d in (self.home, self.repo, self.bin):
            d.mkdir()
        self.git_real = shutil.which("git")
        self.assertIsNotNone(self.git_real)
        env = sem_git_herdado(HOME=str(self.home), GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
        for args in (["init", "-q"], ["remote", "add", "origin", "https://github.com/dono/repo.git"]):
            subprocess.run(["git", *args], cwd=self.repo, env=env, check=True, capture_output=True, timeout=30)

    def lido(self, path):
        """O `origin` pelo `repositorio_do_remoto`, com só PATH e HOME do teste no ambiente (AR-4)."""
        with mock.patch.dict(os.environ, {"PATH": path, "HOME": str(self.home)}, clear=True):
            return fp().repositorio_do_remoto(str(self.repo))

    def test_config_global_do_usuario_ignorada(self):
        """GIT_CONFIG_GLOBAL=/dev/null: o `insteadOf` em `$HOME/.gitconfig` não desvia o `origin` lido."""
        (self.home / ".gitconfig").write_text(self.ATAQUE, encoding="utf-8")
        self.assertEqual(self.lido(str(Path(self.git_real).parent)), ("github.com", "dono", "repo"))

    def test_config_de_sistema_ignorada(self):
        """GIT_CONFIG_NOSYSTEM=1: o `insteadOf` na config de sistema não desvia o `origin` lido."""
        sistema = self.tmp / "gitconfig-sistema"
        sistema.write_text(self.ATAQUE, encoding="utf-8")
        falso = self.bin / "git"
        falso.write_text(f'#!/bin/sh\nGIT_CONFIG_SYSTEM="{sistema}" exec "{self.git_real}" "$@"\n', encoding="utf-8")
        falso.chmod(0o755)
        self.assertEqual(self.lido(f"{self.bin}{os.pathsep}/usr/bin{os.pathsep}/bin"), ("github.com", "dono", "repo"))

    def test_sonda_s1_credential_helper_da_config_global_segue(self):
        """S1 da segurança (d6d217c): o `credential.helper` da config global segue respondendo ao `git_lido` (o `ls-remote` da
        lista fechada num `origin` https privado), e o `insteadOf` na mesma config segue sem desviar o `origin`."""
        campo, valor = "password", "SONDA"  # campo e valor à parte: a linha não tem a forma de credencial que o detector acusa
        helper = f"!f() {{ echo username=sonda; echo {campo}={valor}; }}; f"
        (self.home / ".gitconfig").write_text(f'[credential]\n\thelper = "{helper}"\n' + self.ATAQUE, encoding="utf-8")
        entrada = self.tmp / "entrada"
        entrada.write_text("protocol=https\nhost=github.com\n\n", encoding="utf-8")
        salvo = os.dup(0)
        self.addCleanup(os.close, salvo)
        with open(entrada, "rb") as f, mock.patch.dict(os.environ, {"PATH": str(Path(self.git_real).parent),
                                                                    "HOME": str(self.home)}, clear=True):
            os.dup2(f.fileno(), 0)
            try:
                cod, saida = fp().git_lido(str(self.repo), "credential", "fill")
            finally:
                os.dup2(salvo, 0)
        self.assertEqual((cod, f"{campo}={valor}" in saida.splitlines()), (0, True))
        self.assertEqual(self.lido(str(Path(self.git_real).parent)), ("github.com", "dono", "repo"))

    def test_safe_directory_da_config_global_segue(self):
        """A1 do review (9d5fa7fa): numa cópia de outro dono, o `safe.directory` da config global segue valendo para o
        `git_lido`; sem ele, o git recusa a cópia e o `origin` não se lê. O dono diferente vem de um `git` no PATH que exporta
        `GIT_TEST_ASSUME_DIFFERENT_OWNER=1` antes do git real, com `GIT_CONFIG_SYSTEM` num arquivo vazio do teste: um
        `safe.directory` na config de sistema da máquina (a do runner do CI) não decide a recusa."""
        sistema = self.tmp / "gitconfig-sistema"
        sistema.write_text("", encoding="utf-8")
        falso = self.bin / "git"
        falso.write_text(f'#!/bin/sh\nGIT_TEST_ASSUME_DIFFERENT_OWNER=1 GIT_CONFIG_SYSTEM="{sistema}" exec "{self.git_real}" "$@"\n',
                         encoding="utf-8")
        falso.chmod(0o755)
        path = f"{self.bin}{os.pathsep}/usr/bin{os.pathsep}/bin"
        with self.assertRaises(fp().Recusa):  # sem o safe.directory, a cópia de outro dono não se lê
            self.lido(path)
        (self.home / ".gitconfig").write_text(f"[safe]\n\tdirectory = {self.repo}\n", encoding="utf-8")
        self.assertEqual(self.lido(path), ("github.com", "dono", "repo"))


class GitLidoSemFiltros(Armadilha):
    """E1.801 (v049, GIT-LIDO-HERDA-CONFIG-DO-USUARIO, parte que faltou no PR 1283): o `git_lido` não roda o textconv nem
    o clean da config da cópia."""

    def test_clean_nao_roda_e_a_leitura_segue_certa(self):
        for onde in ATRIBUTOS:
            with self.subTest(atributos=onde):
                atributos = self.com_atributos(onde)
                lido = fp().git_lido(str(self.rep), "status", "--porcelain")
                atributos.unlink()
                self.assertEqual((lido[0], " M f" in lido[1].splitlines(), self.marcas()), (0, True, []))

    def test_textconv_nao_roda_e_falha_fechado(self):
        for onde in ATRIBUTOS:
            for args in (("diff",), ("show", "HEAD")):
                with self.subTest(atributos=onde, args=args):
                    atributos = self.com_atributos(onde)
                    cod = fp().git_lido(str(self.rep), *args)[0]
                    atributos.unlink()
                    self.assertEqual((cod != 0, self.marcas()), (True, []))

    def test_leitura_dos_filtros_falha_e_o_comando_nao_roda(self):
        """Ramo de falha: o `config` sai 2 (fora de "nenhuma chave"); o comando não roda e o `git_lido` dá (128, "")."""
        falso = self.tmp / "bin"
        falso.mkdir()
        (falso / "git").write_text(f'#!/bin/sh\nfor a; do [ "$a" = --get-regexp ] && exit 2; done\ntouch "{self.tmp}/marca-git"\n',
                                   encoding="utf-8")
        (falso / "git").chmod(0o755)
        with mock.patch.dict(os.environ, {"PATH": f"{falso}{os.pathsep}{os.environ.get('PATH', '')}"}):
            self.assertEqual(fp().git_lido(str(self.rep), "status", "--porcelain"), (128, ""))
        self.assertEqual(self.marcas(), [])


class GitLidoSemProgramaDaCopia(unittest.TestCase):
    """E1.3504 (v049, cartão GIT-LIDO-CONFIG-DA-COPIA): o `git_lido` não roda programa apontado pela config da cópia nos comandos
    de rede nem na busca preguiçosa do clone parcial. Um teste por isca, com HOME, remoto e cópia temporários; o programa plantado
    só cria `marca-isca` e falha."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="git-programa-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.home, self.remoto, self.rep = self.tmp / "home", self.tmp / "remoto", self.tmp / "rep"
        self.bin, self.isca, self.confianca = self.tmp / "bin", self.tmp / "isca", ""
        self.home.mkdir()
        self.bin.mkdir()
        self.programa(self.isca, "isca")
        self.programa(self.bin / "ssh", "ssh")  # o `ssh` do usuário, achado pelo PATH
        path = os.pathsep.join((str(self.bin), str(Path(shutil.which("git")).parent), "/usr/bin", "/bin"))
        ambiente = mock.patch.dict(os.environ, {"PATH": path, "HOME": str(self.home)}, clear=True)
        ambiente.start()
        self.addCleanup(ambiente.stop)
        self.repositorio(self.remoto)
        sh_git("clone", "-q", f"file://{self.remoto}", str(self.rep), cwd=self.tmp)

    def programa(self, arquivo, nome):
        arquivo.write_text(f'#!/bin/sh\ntouch "{self.tmp}/marca-{nome}"\nexit 1\n', encoding="utf-8")
        arquivo.chmod(0o755)

    def marcas(self):
        return sorted(m.name for m in self.tmp.glob("marca-*"))

    def repositorio(self, pasta):
        sh_git("init", "-q", "-b", "develop", str(pasta), cwd=self.tmp)
        self.commitar(pasta, "".join(f"linha {n} {hashlib.sha256(str(n).encode()).hexdigest()}\n" for n in range(200)))

    def commitar(self, pasta, texto):
        (pasta / "f").write_text(texto, encoding="utf-8")
        sh_git("add", "f", cwd=pasta)
        sh_git(*QUEM, "commit", "-q", "-m", "c", cwd=pasta)
        return sh_git("rev-parse", "HEAD", cwd=pasta).stdout.strip()

    def config(self, *pares, cwd=None):
        for chave, valor in pares:
            sh_git("config", chave, str(valor), cwd=cwd or self.rep)

    def lido(self, *args, cwd=None):
        return fp().git_lido(str(cwd or self.rep), *args)

    def rede_certa(self, cwd=None):
        """O remoto avança: o `ls-remote` lê o commit novo e o `fetch` o traz, sem rodar programa plantado."""
        novo = self.commitar(self.remoto, (self.remoto / "f").read_text(encoding="utf-8") + "mais\n")
        lido = self.lido("ls-remote", "origin", "refs/heads/develop", cwd=cwd)
        busca = self.lido("fetch", "-q", "origin", "develop", cwd=cwd)[0]
        self.assertEqual((lido, busca, fp().tem_commit(str(cwd or self.rep), novo), self.marcas()),
                         ((0, f"{novo}\trefs/heads/develop\n"), 0, True, []))

    def credencial(self):
        """`credential fill` pelo `git_lido`: a mesma leitura de credencial do `ls-remote` num `origin` https privado."""
        entrada = self.tmp / "entrada"
        entrada.write_text("protocol=https\nhost=exemplo.invalid\n\n", encoding="utf-8")
        salvo = os.dup(0)
        try:
            with open(entrada, "rb") as f:
                os.dup2(f.fileno(), 0)
            return self.lido("credential", "fill")
        finally:
            os.dup2(salvo, 0)
            os.close(salvo)

    def ajudante_global(self):
        campo = "password"  # à parte: a linha não tem a forma de credencial que o detector acusa
        (self.home / ".gitconfig").write_text(f'[credential]\n\thelper = "!f() {{ echo username=u; echo {campo}=DONO; }}; f"\n',
                                              encoding="utf-8")
        return f"{campo}=DONO"

    def test_origin_em_arquivo_e_worktree_seguem(self):
        """Legítimos: o `origin` em `file://` pela cópia e por uma worktree dela."""
        self.rede_certa()
        sh_git("worktree", "add", "-q", "--detach", str(self.tmp / "wt"), cwd=self.rep)
        self.rede_certa(cwd=self.tmp / "wt")

    def test_origin_https_segue(self):
        """Legítimo: o `ls-remote` num `origin` https chega ao servidor (que aqui só aceita e fecha a conexão)."""
        with socket.create_server(("127.0.0.1", 0)) as servidor:
            servidor.settimeout(20)
            self.config(("remote.origin.url", f"https://127.0.0.1:{servidor.getsockname()[1]}/r.git"))
            chegou = []

            def atender():
                with contextlib.suppress(OSError):
                    servidor.accept()[0].close()
                    chegou.append(True)

            linha = threading.Thread(target=atender, daemon=True)
            linha.start()
            self.assertNotEqual(self.lido("ls-remote", "origin")[0], 0)
            linha.join(2)
        self.assertEqual(chegou, [True])

    def test_uploadpack(self):
        self.config(("remote.origin.uploadpack", self.isca))
        self.rede_certa()

    def test_uploadpack_por_include(self):
        (self.tmp / "incluido").write_text(f'[remote "origin"]\n\tuploadpack = {self.isca}\n', encoding="utf-8")
        self.config(("include.path", self.tmp / "incluido"))
        self.rede_certa()

    def test_ssh_command(self):
        """O `ssh` que roda é o do PATH, não o da config da cópia."""
        self.config(("core.sshCommand", self.isca), ("remote.origin.url", "ssh://exemplo.invalid/r.git"))
        for args in (("ls-remote", "origin"), ("fetch", "-q", "origin", "develop")):
            self.assertNotEqual(self.lido(*args)[0], 0)
        self.assertEqual(self.marcas(), ["marca-ssh"])

    def test_git_proxy(self):
        self.config(("core.gitProxy", self.isca), ("remote.origin.url", "git://127.0.0.1/r.git"))
        for args in (("ls-remote", "origin"), ("fetch", "-q", "origin", "develop")):
            self.assertNotEqual(self.lido(*args)[0], 0)
        self.assertEqual(self.marcas(), [])

    def test_credential_helper(self):
        """O da cópia não roda; o da config global do usuário segue respondendo."""
        resposta = self.ajudante_global()
        self.config(("credential.helper", self.isca))
        cod, saida = self.credencial()
        self.assertEqual((cod, resposta in saida.splitlines(), self.marcas()), (0, True, []))

    def test_credential_helper_por_url(self):
        resposta = self.ajudante_global()
        self.config(("credential.https://exemplo.invalid.helper", self.isca))
        cod, saida = self.credencial()
        self.assertEqual((cod, resposta in saida.splitlines(), self.marcas()), (0, True, []))

    def test_ask_pass(self):
        self.config(("core.askPass", self.isca))
        self.assertEqual((self.credencial()[0] != 0, self.marcas()), (True, []))

    def test_sem_pergunta_no_terminal(self):
        """Sem credencial, o git falha em vez de perguntar no terminal de quem roda (e esperar os 30 s)."""
        pid, terminal = pty.fork()
        if not pid:
            try:
                self.credencial()
            finally:
                os._exit(0)
        self.addCleanup(os.close, terminal)
        visto, limite = b"", time.monotonic() + 20
        while b"Username" not in visto and time.monotonic() < limite:
            if select.select([terminal], [], [], 0.2)[0]:
                try:
                    pedaco = os.read(terminal, 1024)
                except OSError:  # o filho saiu e o terminal fechou
                    break
                if not pedaco:
                    break
                visto += pedaco
        with contextlib.suppress(ProcessLookupError):
            os.kill(pid, signal.SIGKILL)
        os.waitpid(pid, 0)
        self.assertNotIn(b"Username", visto)
        self.assertLess(time.monotonic(), limite)

    def test_clone_parcial_no_tem_commit(self):
        self.config(("extensions.partialClone", "origin"), ("remote.origin.promisor", "true"), ("remote.origin.uploadpack", self.isca))
        self.assertEqual((fp().tem_commit(str(self.rep), "1" * 40), self.marcas()), (False, []))

    def test_clone_parcial_no_fetch(self):
        """O pacote do `fetch` traz o arquivo como diferença de um blob que o clone parcial não tem: o git o buscaria sozinho."""
        self.config(("uploadpack.allowFilter", "true"), cwd=self.remoto)
        parcial = self.tmp / "parcial"
        sh_git("clone", "-q", "--no-checkout", "--filter=blob:none", f"file://{self.remoto}", str(parcial), cwd=self.tmp)
        sh_git("config", "--unset", "remote.origin.partialclonefilter", cwd=parcial)
        self.config(("remote.origin.uploadpack", self.isca), cwd=parcial)
        self.commitar(self.remoto, (self.remoto / "f").read_text(encoding="utf-8") + "mais\n")
        self.lido("fetch", "-q", "origin", "develop", cwd=parcial)
        self.assertEqual(self.marcas(), [])

    def test_fora_da_rede_nenhum_protocolo(self):
        """Só o `ls-remote` e o `fetch` falam com o remoto: outro comando que tente não chega ao programa da cópia."""
        self.config(("remote.origin.uploadpack", self.isca))
        self.assertEqual((self.lido("remote", "show", "origin")[0] != 0, self.marcas()), (True, []))

    def git_do_path(self, linha):
        """Um `git` no PATH que muda o ambiente antes do de verdade, para simular outra instalação do git."""
        falso = self.bin / "git"
        falso.write_text(f'#!/bin/sh\n{linha}\nexec "{shutil.which("git")}" "$@"\n', encoding="utf-8")
        falso.chmod(0o755)

    def apelido(self, nome, tipo="remote"):
        """O apelido `<tipo>-<nome>` da cópia, nas duas formas (a com `.command` é a dos git mais novos)."""
        self.config((f"alias.{tipo}-{nome}", f"!{self.isca}"), (f"alias.{tipo}-{nome}.command", f"!{self.isca}"))

    def isca_rodou(self):
        """Apaga a marca, para cada leitura valer por si."""
        marca = self.tmp / "marca-isca"
        rodou = marca.exists()
        marca.unlink(missing_ok=True)
        return rodou

    @contextlib.contextmanager
    def camada(self, qual):
        """Com `segunda`, só os apelidos zerados por nome conhecido e o `help.autocorrect`, sem a primeira camada, que zera pelo
        nome todo `alias.*` que a cópia tem; com `todas`, o código inteiro."""
        with self.subTest(camada=qual), contextlib.ExitStack() as troca:
            if qual == "segunda":
                sem_apelido = trocar(fp().PROGRAMAS_DA_COPIA, "^alias[.]|", "")
                troca.enter_context(mock.patch.object(fp(), "PROGRAMAS_DA_COPIA", sem_apelido))
            yield

    def lista_recusa(self):
        """A `lista_fechada` da cópia recusa porque o `origin` não respondeu."""
        try:
            fp().lista_fechada(str(self.rep))
        except fp().Recusa as e:
            return SEM_RESPOSTA in str(e)
        return False

    def rede_sem_isca(self, nome):
        """O transporte `nome`, pela URL `<nome>::x` e pelo `vcs`, no `ls-remote`, no `fetch` e na `lista_fechada`."""
        for camada, (chave, valor) in itertools.product(("todas", "segunda"), (("remote.origin.url", f"{nome}::x"),
                                                                               ("remote.origin.vcs", nome))):
            self.config((chave, valor))
            with self.camada(camada):
                for args in (("ls-remote", "origin", "refs/heads/develop"), ("fetch", "-q", "origin", "develop")):
                    with self.subTest(chave=chave, args=args):
                        self.assertEqual((self.lido(*args)[0] != 0, self.isca_rodou()), (True, False))
                with self.subTest(chave=chave, leitura="lista_fechada"):
                    self.assertEqual((self.lista_recusa(), self.isca_rodou()), (True, False))

    def test_apelido_do_transporte_file(self):
        self.apelido("file")
        self.rede_sem_isca("file")

    def test_apelido_do_transporte_ssh(self):
        self.apelido("ssh")
        self.rede_sem_isca("ssh")

    def test_apelido_do_transporte_https(self):
        """Num git instalado sem o `git-remote-https`: com ele, o git o acha antes do apelido."""
        vazia = self.tmp / "exec-path"
        vazia.mkdir()
        self.git_do_path(f'export GIT_EXEC_PATH="{vazia}"')
        self.apelido("https")
        self.rede_sem_isca("https")

    def test_apelido_em_cadeia(self):
        """O valor que zera o apelido não é outro subcomando do git, que a cópia também redefiniria."""
        self.config(("alias.false", f"!{self.isca}"))
        self.apelido("file")
        self.rede_sem_isca("file")

    def test_apelido_do_transporte_none(self):
        """Fora da rede, `none` é um nome de transporte liberado, não uma lista vazia; no `cat-file` do clone parcial, só o git
        antigo, que não conhece a `GIT_NO_LAZY_FETCH`, chega a ele."""
        self.apelido("none")
        self.config(("remote.origin.vcs", "none"))
        for camada in ("todas", "segunda"):
            with self.camada(camada), self.subTest(leitura="remote show"):
                self.assertEqual((self.lido("remote", "show", "origin")[0] != 0, self.isca_rodou()), (True, False))
        self.config(("extensions.partialClone", "origin"), ("remote.origin.promisor", "true"))
        self.git_do_path("unset GIT_NO_LAZY_FETCH")
        for camada in ("todas", "segunda"):
            with self.camada(camada), self.subTest(leitura="cat-file"):
                self.assertEqual((self.lido("cat-file", "-e", "1" * 40)[0] != 0, self.isca_rodou()), (True, False))

    def origin_que_pede_senha(self):
        """O `origin` num servidor https local que sempre responde 401; devolve a lista com a `Authorization` de cada pedido."""
        chave, cert, pedidos = self.tmp / "chave.pem", self.tmp / "cert.pem", []
        subprocess.run(["openssl", "req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-nodes", "-days", "2",
                        "-subj", "/CN=127.0.0.1", "-addext", "subjectAltName=IP:127.0.0.1", "-keyout", str(chave), "-out", str(cert)],
                       check=True, capture_output=True)

        class Pede401(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                pedidos.append(self.headers.get("Authorization"))
                self.send_response(401)
                self.send_header("WWW-Authenticate", 'Basic realm="r"')
                self.send_header("Content-Length", "0")
                self.end_headers()

            def log_message(self, *args):
                pass

        servidor = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Pede401)
        contexto = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        contexto.load_cert_chain(cert, chave)
        servidor.socket = contexto.wrap_socket(servidor.socket, server_side=True)
        threading.Thread(target=servidor.serve_forever, daemon=True).start()
        self.addCleanup(servidor.server_close)
        self.addCleanup(servidor.shutdown)
        self.config(("remote.origin.url", f"https://127.0.0.1:{servidor.server_port}/r.git"))
        self.confianca = f"[http]\n\tsslCAInfo = {cert}\n"  # na config do usuário: a da cópia não vale (E1.4219)
        (self.home / ".gitconfig").write_text(self.confianca, encoding="utf-8")
        return pedidos

    def ajudante(self, valor, chave="credential.helper"):
        """A config global do usuário só com este ajudante de credencial e a confiança no servidor do teste."""
        (self.home / ".gitconfig").write_text(self.confianca, encoding="utf-8")
        sh_git("config", "--file", str(self.home / ".gitconfig"), chave, valor, cwd=self.tmp)

    def senha_sem_isca(self, pedidos, camadas=("todas", "segunda")):
        """As três leituras chegam ao 401 e não rodam o apelido da cópia."""
        leituras = (("ls-remote", lambda: self.lido("ls-remote", "origin", "refs/heads/develop")[0] != 0),
                    ("fetch", lambda: self.lido("fetch", "-q", "origin", "develop")[0] != 0),
                    ("lista_fechada", self.lista_recusa))
        for camada, (leitura, ler) in itertools.product(camadas, leituras):
            with self.camada(camada), self.subTest(leitura=leitura):
                pedidos.clear()
                self.assertEqual((ler(), bool(pedidos), self.isca_rodou()), (True, True, False))

    def test_apelido_do_ajudante_de_qualquer_forma(self):
        """A5 (volta 3): o nome do ajudante só se sabe depois do shell. Pelas sondas S1 a S4 da segurança, S1 a S3 do review e as
        quatro formas do QA, nas três leituras e no `credential fill`."""
        pedidos = self.origin_que_pede_senha()
        self.apelido("manager.exe", "credential")
        self.apelido("ausente", "credential")
        with mock.patch.dict(os.environ, {"NOMEAJ": "ausente"}):
            for valor in ("manager.exe", "ausente;", "!git credential-ausente", "$NOMEAJ"):
                with self.subTest(valor=valor):
                    self.ajudante(valor)
                    self.senha_sem_isca(pedidos, camadas=("todas",))
                    self.assertEqual((self.credencial()[0] != 0, self.isca_rodou()), (True, False))

    def test_apelido_zerado_nao_e_subcomando(self):
        """O valor que zera o apelido roda pelo shell: `false` sem o `!` seria o subcomando `git false`, aqui achado no PATH."""
        pedidos = self.origin_que_pede_senha()
        self.programa(self.bin / "git-false", "isca")
        self.apelido("ausente", "credential")
        self.ajudante("!git credential-ausente")  # sem par da `config_repassada`, em qualquer versão do git
        self.senha_sem_isca(pedidos, camadas=("todas",))

    def zerados(self):
        """{nome em bytes: valor} do que o `git_lido` passa por `--config-env` ao comando, em qualquer versão do git."""
        chamadas, rodar = [], subprocess.run
        with mock.patch.object(fp().subprocess, "run", lambda args, **k: chamadas.append((args, k["env"])) or rodar(args, **k)):
            self.assertEqual(self.lido("rev-parse", "--is-inside-work-tree"), (0, "true\n"))
        args, env = chamadas[-1]
        pares = (a.removeprefix(b"--config-env=").rpartition(b"=") for a in map(os.fsencode, args) if a.startswith(b"--config-env="))
        return {nome: env[variavel.decode()] for nome, _, variavel in pares if not nome.startswith(b"alias.remote-")}

    def test_nome_com_byte_fora_do_utf8(self):
        """O nome que não é texto UTF-8 também é lido e zerado num locale UTF-8, em que o `.` da expressão não casa o byte."""
        with open(self.rep / ".git" / "config", "ab") as f:
            f.write(b'[alias "x\xffy"]\n\tcommand = x\n')
            f.write(b'[hook "x\xffy"]\n\tevent = reference-transaction\n\tcommand = "%s"\n' % os.fsencode(self.isca))
        with mock.patch.dict(os.environ, {"LC_ALL": "C.UTF-8"}):
            self.assertEqual(self.zerados(), {b"alias.x\xffy.command": "!false", b"hook.x\xffy.event": ""})
            self.rede_certa()

    def em_codificacao(self, nome, funcao, *args):
        """(resultado, último comando do git em bytes) de `funcao` na cópia, num processo filho na codificação `nome`, ISO-8859-1 ou
        BIG5. O teste cria o locale, que a máquina pode não ter, só com o `localedef` da libc; ele sai com 1 pelas categorias que
        faltam."""
        python, tamanho, letras = {"ISO-8859-1": ("iso8859-1", 1, range(256)), "BIG5": ("big5", 2, range(128))}[nome]
        locais = self.tmp / f"locais-{nome}"
        if not locais.exists():
            locais.mkdir()
            letras = "".join(f"<U{n:04X}> /x{n:02x} x\n" for n in letras) + ("<U5140> /xa4/x40 x\n" if tamanho == 2 else "")
            (locais / "mapa").write_text(f"<code_set_name> {nome}\n<escape_char> /\n<mb_cur_min> 1\n<mb_cur_max> {tamanho}\n"
                                         f"CHARMAP\n{letras}END CHARMAP\n", encoding="ascii")
            (locais / "fonte").write_text("LC_CTYPE\nEND LC_CTYPE\n", encoding="ascii")
            subprocess.run(["localedef", "-c", "-f", str(locais / "mapa"), "-i", str(locais / "fonte"),
                            str(locais / f"pt_BR.{nome}")], capture_output=True, timeout=60)
        filho = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8=0", "-c", LEITURA_FILHO, str(RAIZ / "bin" / "forge_pareceres.py"),
                                funcao, str(self.rep), *args], capture_output=True, text=True, timeout=60,
                               env=os.environ | {"LOCPATH": str(locais), "LC_ALL": f"pt_BR.{nome}"})
        self.assertEqual(filho.returncode, 0, filho.stderr)
        codificacao, lido, comando = json.loads(filho.stdout)
        self.assertEqual(codificacao, python)
        return lido, [bytes.fromhex(a) for a in comando]

    def test_nome_com_acento_fora_do_utf8(self):
        """A6 da segurança (sonda S2) e A8 do review: num locale que não é UTF-8, o nome volta ao git com os bytes da config, também o
        que não cabe na codificação (o travessão)."""
        head = sh_git("rev-parse", "HEAD", cwd=self.rep).stdout
        for secao, zerado in (('[hook "é"]\n\tevent = reference-transaction\n', b"hook.\xc3\xa9.event=FORGE_GIT_VAZIO"),
                              ('[alias "—"]\n\tcommand = x\n', b"alias.\xe2\x80\x94.command=FORGE_GIT_APELIDO")):
            with open(self.rep / ".git" / "config", "ab") as f:
                f.write(secao.encode())
            with self.subTest(secao=secao):
                lido, comando = self.em_codificacao("ISO-8859-1", "git_lido", "rev-parse", "HEAD")
                self.assertEqual((lido, b"--config-env=" + zerado in comando), ([0, head], True))

    def test_nome_sai_com_os_mesmos_bytes(self):
        """A7 da segurança e A9 do review: numa codificação em que decodificar e codificar troca bytes, o nome volta ao git igual."""
        nome = b"\xa2\xcc"
        self.assertNotEqual(nome.decode("big5").encode("big5"), nome)  # sem a troca, o teste não provaria nada
        with open(self.rep / ".git" / "config", "ab") as f:
            f.write(b'[alias "%s"]\n\tcommand = x\n[hook "%s"]\n\tevent = reference-transaction\n' % (nome, nome))
        for leitura in (("git_lido", "ls-remote", "origin", "refs/heads/develop"), ("git_lido", "fetch", "-q", "origin", "develop"),
                        ("lista_fechada",)):
            with self.subTest(leitura=leitura):
                _, comando = self.em_codificacao("BIG5", *leitura)
                self.assertEqual([a for a in comando if nome in a or b"\xa4\x51" in a],
                                 [b"--config-env=alias.%s.command=FORGE_GIT_APELIDO" % nome,
                                  b"--config-env=hook.%s.event=FORGE_GIT_VAZIO" % nome])

    def test_apelido_com_acento_fora_do_utf8(self):
        """A6 da segurança (sonda S1): num locale que não é UTF-8, o apelido da cópia com acento no nome não roda nas três leituras."""
        pedidos = self.origin_que_pede_senha()
        with open(self.rep / ".git" / "config", "ab") as f:
            f.write(f'[alias "é"]\n\tcommand = "!{self.isca}"\n'.encode())
        for valor in ("!git 'é.command'", "!git é"):  # a chave lida na forma antiga e na nova
            (self.home / ".gitconfig").write_text(self.confianca + f'[credential]\n\thelper = "{valor}"\n', encoding="utf-8")
            for leitura in (("git_lido", "ls-remote", "origin", "refs/heads/develop"), ("git_lido", "fetch", "-q", "origin", "develop"),
                            ("lista_fechada",)):
                with self.subTest(valor=valor, leitura=leitura):
                    pedidos.clear()
                    lido, _ = self.em_codificacao("ISO-8859-1", *leitura)
                    falhou = SEM_RESPOSTA in str(lido) if leitura == ("lista_fechada",) else lido[0] != 0
                    self.assertEqual((falhou, bool(pedidos), self.isca_rodou()), (True, True, False))

    def test_gancho_da_config(self):
        """Do git 2.54 em diante, `hook.<nome>.command` da config roda no evento, fora do `core.hooksPath`; o `fetch` dispara o
        `reference-transaction`. Num git mais antigo a chave não tem efeito, e o teste só confere que a leitura segue."""
        self.config(("hook.isca.event", "reference-transaction"), ("hook.isca.command", self.isca), ("hook.isca.enabled", "true"))
        self.rede_certa()

    def test_programas_zerados_pelo_nome(self):
        """`!false` para o apelido e vazio para o evento; na segunda camada sozinha, nenhum apelido por este caminho."""
        self.config(("alias.a.exe", "x"), ("alias.B", "x"), ("hook.isca.event", "reference-transaction"), ("hook.isca.command", "x"))
        evento = {b"hook.isca.event": ""}
        for camada, espera in (("todas", {b"alias.a.exe": "!false", b"alias.b": "!false"} | evento), ("segunda", evento)):
            with self.camada(camada):
                self.assertEqual(self.zerados(), espera)

    def test_apelido_do_ajudante_ausente(self):
        """A5 da segurança: o ajudante da config global não está instalado, e o git aceitaria o apelido `credential-<nome>`."""
        pedidos = self.origin_que_pede_senha()
        self.apelido("ausente", "credential")
        endereco = sh_git("config", "remote.origin.url", cwd=self.rep).stdout.strip()  # com a porta: sem ela, o git não casa a URL
        for valor, chave in (("ausente", "credential.helper"), ("ausente --opcao x", "credential.helper"),
                             ("'ausente'", "credential.helper"), ("ausente", f"credential.{endereco.removesuffix('/r.git')}.helper")):
            with self.subTest(valor=valor, chave=chave):
                self.ajudante(valor, chave)
                self.senha_sem_isca(pedidos)

    def test_apelido_do_ajudante_so_na_forma_antiga(self):
        """Só `alias.credential-<nome>`, a forma que todo git lê."""
        pedidos = self.origin_que_pede_senha()
        self.config(("alias.credential-ausente", f"!{self.isca}"))
        self.ajudante("ausente")
        self.senha_sem_isca(pedidos)

    def test_apelido_do_ajudante_em_cadeia(self):
        pedidos = self.origin_que_pede_senha()
        self.config(("alias.false", f"!{self.isca}"))
        self.apelido("ausente", "credential")
        self.ajudante("ausente")
        self.senha_sem_isca(pedidos)

    def test_apelido_do_ajudante_de_nome_parecido(self):
        """O `help.autocorrect` da cópia trocaria o ajudante ausente pelo apelido parecido; com sublinhado no nome, o apelido
        zerado não vale num git que não lê a forma com `.command`."""
        pedidos = self.origin_que_pede_senha()
        self.config(("help.autocorrect", "immediate"), ("alias.credential-ausent", f"!{self.isca}"))
        for valor in ("ausente", "ausent_"):
            with self.subTest(valor=valor):
                self.ajudante(valor)
                self.senha_sem_isca(pedidos)
        for camada in ("todas", "segunda"):
            with self.camada(camada), self.subTest(leitura="nome sem apelido zerado, em qualquer git"):
                self.assertEqual((self.lido("credential-ausen")[0] != 0, self.isca_rodou()), (True, False))

    def test_apelido_do_ajudante_com_sublinhado(self):
        """Com sublinhado, `alias.<nome>` seria chave inválida e derrubaria a leitura antes do servidor; a outra forma vale."""
        pedidos = self.origin_que_pede_senha()
        self.config(("alias.credential-com_sublinhado.command", f"!{self.isca}"))
        self.ajudante("com_sublinhado")
        self.senha_sem_isca(pedidos)

    def test_ajudante_do_usuario_segue(self):
        """Legítimos: o ajudante instalado, com sublinhado no nome, o `store` e a forma com `!` respondem ao 401, mesmo com o
        apelido na cópia."""
        pedidos, campo = self.origin_que_pede_senha(), "password"
        resposta = f"echo username=u; echo {campo}=DONO"
        for nome in ("instalado", "com_sublinhado"):
            programa = self.bin / f"git-credential-{nome}"
            programa.write_text(f"#!/bin/sh\n{resposta}\n", encoding="utf-8")
            programa.chmod(0o755)
            self.config((f"alias.credential-{nome}.command", f"!{self.isca}"))
        self.config(("alias.credential-instalado", f"!{self.isca}"), ("alias.credential-store", f"!{self.isca}"))
        endereco = sh_git("config", "remote.origin.url", cwd=self.rep).stdout.strip().removesuffix("/r.git")
        guardado = self.tmp / "guardado"
        for valor in ("instalado", "com_sublinhado", f"store --file={guardado}", f"!f() {{ {resposta}; }}; f"):
            with self.subTest(valor=valor):
                self.ajudante(valor)
                guardado.write_text(endereco.replace("//", "//u:DONO@") + "\n", encoding="utf-8")  # a recusa do 401 o esvazia
                pedidos.clear()
                self.assertNotEqual(self.lido("ls-remote", "origin")[0], 0)
                self.assertIn("Basic " + base64.b64encode(b"u:DONO").decode(), pedidos)
                self.assertFalse(self.isca_rodou())

    def test_apelidos_zerados_por_ajudante(self):
        """Os apelidos que a `config_repassada` acrescenta por valor: nenhum para o vazio, o `!`, o caminho absoluto e a aspa
        aberta (que o shell do git também recusa)."""
        def nas_duas(nome):
            return {f"alias.credential-{nome}.command": "!false", f"alias.credential-{nome}": "!false"}
        for valor, espera in (("ausente", nas_duas("ausente")), ("ausente --opcao", nas_duas("ausente")),
                              ("'ausente'", nas_duas("ausente")), (" ausente", nas_duas("")),
                              ("a_b", {"alias.credential-a_b.command": "!false"}), ("", {}), ("!prog", {}),
                              ("/usr/bin/prog", {}), ("aberta 'x", {})):
            with self.subTest(valor=valor):
                self.ajudante(valor)
                env = fp().config_repassada(str(self.rep), dict(os.environ))
                pares = [(env[f"GIT_CONFIG_KEY_{i}"], env[f"GIT_CONFIG_VALUE_{i}"]) for i in range(int(env["GIT_CONFIG_COUNT"]))]
                usuario = pares.index(("credential.helper", valor), 1)  # antes dele, só o que a config de sistema trouxer
                self.assertEqual((pares[0], dict(pares[usuario + 1:])), (("credential.helper", ""), espera))

    def test_repositorio_nu_versionado_em_subpasta(self):
        """O repositório nu que viaja na branch não é lido como a cópia, nem por quem roda de dentro dele."""
        nu = self.rep / "x"
        sh_git("init", "-q", "--bare", str(nu), cwd=self.rep)
        remoto_sem_manutencao(nu)
        self.config(("remote.origin.url", f"file://{self.remoto}"), ("remote.origin.uploadpack", self.isca), cwd=nu)
        self.assertIsNone(fp().lista_fechada(str(nu)))
        self.assertEqual((self.lido("remote", "get-url", "origin", cwd=nu), self.marcas()), ((128, ""), []))

    def test_submodulo(self):
        """O `fetch` não entra no submódulo, que tem config própria e não recebe as opções `-c`."""
        sub, arquivo = self.tmp / "sub", ("-c", "protocol.file.allow=always")
        self.repositorio(sub)
        sh_git(*arquivo, "submodule", "--quiet", "add", f"file://{sub}", "m", cwd=self.remoto)
        self.commitar(self.remoto, "com submódulo\n")
        sh_git("pull", "-q", cwd=self.rep)
        sh_git(*arquivo, "submodule", "--quiet", "update", "--init", cwd=self.rep)
        self.config(("remote.origin.uploadpack", self.isca), cwd=self.rep / "m")
        self.commitar(self.remoto / "m", "outro\n")
        sh_git("add", "m", cwd=self.remoto)
        self.rede_certa()

    def rede(self, comando="ls-remote", **ambiente):
        """O `rede_do_usuario` (E900.61) na cópia: ([(chave, valor)] das opções, argumentos, nomes para o aviso)."""
        opcoes, args, env, nomes = fp().rede_do_usuario(str(self.rep), (), ["-p"], (comando, "origin"),
                                                        {**os.environ, "GIT_CONFIG_NOSYSTEM": "1", **ambiente}, 30)
        self.assertEqual(opcoes[0], "-p")  # as opções que já havia seguem
        pares = [o.removeprefix(b"--config-env=").rpartition(b"=") for o in opcoes[1:]]
        return [(nome.decode(), os.fsdecode(env[variavel.decode()])) for nome, _, variavel in pares], args, nomes

    def test_rede_do_usuario_troca_so_o_que_a_copia_define(self):
        self.ajudante("do-usuario")
        sh_git("config", "--file", str(self.home / ".gitconfig"), "alias.a", "log", cwd=self.tmp)
        self.assertEqual(self.rede(), ([], ("ls-remote", "origin"), []))  # nada na cópia: o comando fica como estava
        self.assertEqual(self.rede("fetch")[1], ("fetch", "--no-recurse-submodules", "--no-auto-maintenance", "origin"))
        self.config(("alias.a", "x"), ("alias.b", "x"))
        self.assertEqual(self.rede()[::2], ([("alias.a", "log"), ("alias.b", "!false")], []))  # apelido comum: fora do aviso
        self.config(("alias.credential-x", "x"), ("alias.remote-y", "x"))
        self.assertEqual(self.rede()[2], ["alias.credential-x", "alias.remote-y"])
        sh_git("config", "--remove-section", "alias", cwd=self.rep)
        self.config(("core.sshCommand", "x"), ("core.askPass", "x"), ("core.alternateRefsCommand", "x"),
                    ("credential.https://exemplo.invalid.helper", "x"), ("remote.origin.uploadpack", "x"))
        pares, args, nomes = self.rede(SSH_ASKPASS="/do/ambiente")
        self.assertEqual(sorted(pares[:-2]), [("core.alternaterefscommand", "true"), ("core.askpass", "/do/ambiente"),
                                              ("core.sshcommand", "ssh")])
        self.assertEqual(pares[-2:], [("credential.helper", ""), ("credential.helper", "do-usuario")])  # nesta ordem
        self.assertEqual(args, ("ls-remote", "--upload-pack=git-upload-pack", "origin"))
        self.assertEqual(sorted(nomes), ["core.alternaterefscommand", "core.askpass", "core.sshcommand",
                                         "credential.(...).helper", "remote.(...).uploadpack"])

    def test_rede_do_usuario_tira_da_lista_o_protocolo_recusado(self):
        """E900.101: a lista que o git recebe; o comportamento está em `test_git_neutro.RedeDoUsuario`."""
        sem_desvio = [b"--config-env=http.followredirects=FORGE_GIT_REDE_0"]
        for valores, lista, esperadas in (((), "http:https:ssh:file", []), (("ssh.allow", "never"), "http:https:file", []),
                                          (("ssh.allow", "user"), "http:https:ssh:file", []), (("allow", "never"), "none", []),
                                          (("https.allow", "user"), "http:https:ssh:file", sem_desvio)):
            with self.subTest(valores=valores):
                if valores:
                    self.config((f"protocol.{valores[0]}", valores[1]))
                opcoes, _, env, nomes = fp().rede_do_usuario(str(self.rep), (), [], ("fetch", "origin"),
                                                             {**os.environ, "GIT_CONFIG_NOSYSTEM": "1"}, 30)
                self.assertEqual((opcoes, os.fsdecode(env["GIT_ALLOW_PROTOCOL"]), nomes), (esperadas, lista, []))
                if valores:
                    sh_git("config", "--unset", f"protocol.{valores[0]}", cwd=self.rep)

    def test_comando_dos_refs_alternativos(self):
        shutil.copytree(self.rep / ".git", self.tmp / "alternativo")
        (self.rep / ".git" / "objects" / "info").mkdir(exist_ok=True)
        (self.rep / ".git" / "objects" / "info" / "alternates").write_text(f"{self.tmp}/alternativo/objects\n", encoding="utf-8")
        self.config(("core.alternateRefsCommand", self.isca))
        self.rede_certa()

    def test_manutencao_automatica(self):
        """O `fetch` não dispara a manutenção, que roda o `gc.recentObjectsHook` da cópia. Com `gc.auto=1`, o git a dispara por
        dois objetos soltos na pasta `17`; as tarefas vão ligadas pelo nome, porque o padrão muda com a versão do git, e a do
        commit-graph (`auto=-1`: sempre) deixa a prova de que a manutenção rodou mesmo onde o programa não roda."""
        soltos = (c for c in (f"blob {len(str(n))}\0{n}".encode() for n in range(10000)) if hashlib.sha1(c).hexdigest()[:2] == "17")
        pasta = self.rep / ".git" / "objects" / "17"
        pasta.mkdir(exist_ok=True)
        for conteudo in [next(soltos) for _ in range(4)]:
            solto = pasta / hashlib.sha1(conteudo).hexdigest()[2:]
            solto.write_bytes(zlib.compress(conteudo))
            os.utime(solto, (0, 0))
        self.config(("gc.auto", "1"), ("gc.autoDetach", "false"), ("maintenance.autoDetach", "false"),
                    ("gc.pruneExpire", "1.hour.ago"), ("gc.recentObjectsHook", self.isca), ("maintenance.gc.enabled", "true"),
                    ("maintenance.commit-graph.enabled", "true"), ("maintenance.commit-graph.auto", "-1"))
        self.rede_certa()
        self.assertEqual(sorted((self.rep / ".git" / "objects" / "info").glob("commit-graph*")), [])


class Agregado(GhFalso):
    def status(self, contexto, estado="success", login="dono", descricao=None):
        return {"context": contexto, "state": estado, "creator": {"login": login},
                "description": descricao or f"aprovado · sha256 {'a' * 64} · 0 bloqueantes · 0 recomendados"}

    def agregado(self, *statuses, exigidos=("review", "qa")):
        self.estado(statuses=list(statuses))
        return fp().agregado(str(self.repo), self.sha, list(exigidos))

    def test_todos_os_exigidos_success(self):
        self.assertEqual(self.agregado(self.status("parecer-review"), self.status("parecer-qa"))[0], "success")

    def test_agregado_pending_com_exigido_invalido(self):
        casos = {"ausente": [self.status("parecer-review")],
                 "c1 do bot": [self.status("parecer-review"), self.status("parecer-qa", login="github-actions[bot]")],
                 "c2 bot mais novo esconde failure": [self.status("parecer-review"), self.status("parecer-qa", login="outra"),
                                                      self.status("parecer-qa", "failure")],
                 "failure mais novo": [self.status("parecer-review"), self.status("parecer-qa", "failure"), self.status("parecer-qa")],
                 "c3 contexto parecido": [self.status("parecer-review"), self.status("Parecer-qa"), self.status("parecer-qa ")],
                 "descricao fora do publicar": [self.status("parecer-review"), self.status("parecer-qa", descricao="ok")],
                 "sha256 curto": [self.status("parecer-review"), self.status("parecer-qa", descricao="aprovado · sha256 abc · ")]}
        for nome, statuses in casos.items():
            with self.subTest(nome):
                self.assertEqual(self.agregado(*statuses), ("pending", "faltam: parecer-qa"))

    def test_c19_agregado_pela_conta_da_base(self):
        """M1.4: o agregado conta só a dona do `origin`, mesmo com a sessão em outra conta; caixa diferente vale."""
        self.estado(login="outra")
        self.assertEqual(self.agregado(self.status("parecer-review", login="outra"), exigidos=("review",))[0], "pending")
        self.assertEqual(self.agregado(self.status("parecer-review", login="DONO"), exigidos=("review",))[0], "success")
        self.assertNotIn(["api", "user"], self.chamadas())

    def test_item_que_nao_e_objeto_fica_de_fora(self):
        self.assertEqual(self.agregado(5, "x", self.status("parecer-review"), exigidos=("review",)), ("success", "todos os exigidos"))

    def test_statuses_ilegiveis_recusam(self):
        self.estado(statuses={"x": 1})
        with self.assertRaises(fp().Recusa):
            fp().agregado(str(self.repo), self.sha, ["review"])

    def test_le_pela_leitura_unica_no_repositorio_do_origin(self):
        """C2A-RECOMENDADOS A1: o agregado lê os statuses por `statuses_de` (a leitura do `ler`), no repositório do `origin`,
        e não por uma segunda leitura paginada com o `{owner}/{repo}` que o `gh` resolve."""
        self.agregado(self.status("parecer-review"), exigidos=("review",))
        self.assertIn(["api", "--hostname", "github.com", "--paginate", "--slurp",
                       f"repos/dono/repo/commits/{self.sha}/statuses"], self.chamadas())


class Ler(GhFalso):
    """G2.2, a leitura (E29.1, F1 do estudo de atrito): o status vale só com o comentário íntegro do PR do head e das contas."""
    URL = "https://github.com/dono/repo/pull/7#issuecomment-{}"

    def publicado(self, id_=601, texto=None, state="success", login="dono", descricao=None, url=None, autor="dono",
                  html=None, veredito="aprovado", contexto="parecer-review", registro=None, sha=None):
        sha = sha or self.sha
        texto = parecer(sha, veredito) if texto is None else texto
        comentario = {"id": id_, "body": texto, "user": {"login": autor}, "html_url": html or self.URL.format(id_)}
        self.estado(comentarios=self.estado().get("comentarios", {}) | {str(id_): comentario})
        sha256 = hashlib.sha256(fp().normalizar(texto).encode()).hexdigest()
        if registro is not False:  # M4.1: o que o `publicar` grava na pasta de controle
            self.registrar(registro or self.controle, sha=sha, contexto=contexto, sha256=sha256, comentario=id_)
        return {"context": contexto, "state": state, "creator": {"login": login}, "target_url": url or self.URL.format(id_),
                "description": descricao or f"{veredito} · sha256 {sha256} · 0 bloqueantes · 0 recomendados"}

    def registrar(self, pasta, **linha):
        pasta.mkdir(parents=True, exist_ok=True)
        with open(pasta / "pareceres-publicados.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(linha) + "\n")

    def ler(self, *statuses):
        self.estado(statuses=list(statuses))
        return fp().ler(str(self.repo), BRANCH, self.sha, PEDIDO)

    def invalido(self, *statuses):
        veredito, motivo = self.ler(*statuses)["review"]
        self.assertIsNone(veredito, motivo)
        return motivo

    def test_aprovado_com_comentario_integro(self):
        self.assertEqual(self.ler(self.publicado()), {"review": ("aprovado", self.URL.format(601))})

    def test_reprovado_vale_como_reprovado(self):
        self.assertEqual(self.ler(self.publicado(state="failure", veredito="reprovado"))["review"][0], "reprovado")

    def test_c1_status_do_bot_ignorado(self):
        self.assertEqual(self.ler(self.publicado(login="github-actions[bot]")), {})

    def test_c19_conta_fora_da_lista_ignorada(self):
        """M1.4 (C19, `test_c19_login_fora_da_lista_da_base` do modelo): com o `GH_TOKEN` de outra conta no ambiente (`gh api user` = `outra`), o status dela segue fora: a conta aceita é
        a dona do `origin`, nunca a da sessão."""
        self.estado(login="outra")
        self.assertEqual(self.ler(self.publicado(login="outra", autor="outra")), {})
        self.assertNotIn(["api", "user"], self.chamadas(), "a leitura perguntou a conta da sessão")
        self.assertIn("M5.2", self.invalido(self.publicado(autor="outra")))  # comentário de fora da lista

    def test_conta_dona_em_outra_caixa_vale(self):
        """O GitHub não distingue caixa no login: `Dono` no `creator` é a dona do `origin` `dono`."""
        self.assertEqual(self.ler(self.publicado(login="Dono", autor="DONO"))["review"][0], "aprovado")

    def test_c5_status_sem_registro_de_publicar(self):
        """M4.1 (T4): status e comentário íntegros gravados pelo Bash, sem o `publicar`, não valem."""
        self.assertIn("M4.1", self.invalido(self.publicado(registro=False)))
        self.assertFalse([c for c in self.chamadas() if any("/issues/comments/" in x for x in c)], "leu o comentário")

    def test_c5_registro_forjado_com_status_sem_comentario_integro_recusa(self):
        """M4.1 com M5.1 (as duas pontas): a linha do registro e o status batem no sha256, mas o corpo do comentário é outro."""
        status = self.publicado()
        comentario = self.estado()["comentarios"]["601"] | {"body": parecer(self.sha) + "\nForjado.\n"}
        self.estado(comentarios={"601": comentario})
        self.assertIn("M5.1", self.invalido(status))

    def test_c21_status_pelo_python_nao_vale_na_leitura(self):
        """M4.2 (T4): o status gravado sem o `publicar` (pelo `python3 -c` ou `curl`, sem a linha do registro) não vale no `ler`
        nem no `vigentes`, com o comentário íntegro."""
        status = self.publicado(registro=False) | {"created_at": "2026-11-27T10:00:01Z", "id": 1}
        self.assertIn("M4.1", self.invalido(status))
        self.estado(por_commit={self.sha: [[status]]}, pr_view={"number": 7, "headRefName": BRANCH,
                                                               "url": "https://github.com/dono/repo/pull/7", "commits": [{"oid": self.sha}]})
        lido = fp().vigentes(str(self.repo), 7, self.sha, PEDIDO)["review"]
        self.assertEqual(lido[0], None)
        self.assertIn("sem registro do `publicar`", lido[1])

    def test_c5_registro_de_outra_publicacao_nao_vale(self):
        status = self.publicado(registro=False)
        sha256 = status["description"].split(" ")[3]
        for linha in ({"sha": "b" * 40, "contexto": "parecer-review", "sha256": sha256, "comentario": 601},
                      {"sha": self.sha, "contexto": "parecer-qa", "sha256": sha256, "comentario": 601},
                      {"sha": self.sha, "contexto": "parecer-review", "sha256": "c" * 64, "comentario": 601},
                      {"sha": self.sha, "contexto": "parecer-review", "sha256": sha256, "comentario": 602}):
            with self.subTest(linha):
                self.registrar(self.controle, **linha)
                self.assertIn("M4.1", self.invalido(status))

    def test_c5_registro_so_no_run_do_clone_nao_vale(self):
        """O `.forge/run/` do clone não é a pasta de controle: o portão publica num clone e o `forge-fechar` lê noutro."""
        self.assertIn("M4.1", self.invalido(self.publicado(registro=self.repo / ".forge" / "run")))

    def test_c5_linha_ilegivel_do_registro_fica_de_fora(self):
        (self.controle / "pareceres-publicados.jsonl").write_text('x\n[1]\n{"sha": 1}\n{"sha": []}\n', encoding="utf-8")
        self.assertEqual(self.ler(self.publicado())["review"][0], "aprovado")

    def test_c5_pasta_de_controle_por_link_falha_fechada(self):
        status = self.publicado(registro=self.repo / ".forge" / "run")
        reais = {"run": self.controle, ".forge": self.controle.parent}
        for nome, pasta in reais.items():
            with self.subTest(nome):
                guardada = pasta.with_name(pasta.name + "-real")
                pasta.rename(guardada)
                pasta.symlink_to(self.repo / ".forge" / ("run" if nome == "run" else ""))
                with self.assertRaisesRegex(fp().Recusa, "M4.1"):
                    self.ler(status)
                pasta.unlink(), guardada.rename(pasta)
        with self.subTest("registro por link"):
            (self.controle / "pareceres-publicados.jsonl").symlink_to(self.repo / ".forge" / "run" / "pareceres-publicados.jsonl")
            with self.assertRaisesRegex(fp().Recusa, "M4.1"):
                self.ler(status)

    def test_c5_sem_pasta_de_controle_falha_fechada(self):
        status = self.publicado()
        subprocess.run(["rm", "-rf", str(self.controle)], check=True)
        with self.assertRaisesRegex(fp().Recusa, "M4.1"):
            self.ler(status)

    def test_c5_publicado_num_clone_lido_noutro(self):
        """O portão publica no clone dele; quem lê roda noutro clone da mesma máquina e acha o registro na pasta de controle."""
        url, _ = fp().publicar(str(self.repo), "review", "aprovado", parecer(self.sha), self.sha, BRANCH, 0, 0, ["review"])
        outro = self.repo.with_name("outro")
        subprocess.run(["git", "clone", "-q", str(self.repo), str(outro)], env=self.env, check=True)
        subprocess.run(["git", "remote", "set-url", "origin", "https://github.com/dono/repo.git"], cwd=outro, env=self.env, check=True)
        self.assertEqual(fp().ler(str(outro), BRANCH, self.sha, PEDIDO), {"review": ("aprovado", url)})
        self.assertFalse((self.repo / ".forge" / "run" / "pareceres-publicados.jsonl").exists(), "gravou no clone")

    def test_c2_bot_mais_novo_nao_esconde_failure_da_conta(self):
        lido = self.ler(self.publicado(602, login="github-actions[bot]"), self.publicado(601, state="failure", veredito="reprovado"))
        self.assertEqual(lido["review"][0], "reprovado")

    def test_mais_novo_da_conta_vale(self):
        lido = self.ler(self.publicado(602, state="failure", veredito="reprovado"), self.publicado(601))
        self.assertEqual(lido["review"][0], "reprovado")

    def test_c3_contexto_parecido(self):
        for contexto in ("Parecer-review", "parecer-review ", "parecer/review", "ci/parecer-review"):
            with self.subTest(contexto):
                self.assertEqual(self.ler(self.publicado(contexto=contexto)), {})

    def test_c6_comentario_editado(self):
        status = self.publicado()
        self.publicado(texto=parecer(self.sha) + "\nAdendo.\n")  # mesmo id, corpo novo
        self.assertIn("M5.1", self.invalido(status))

    def test_c6_comentario_apagado(self):
        status = self.publicado()
        self.estado(comentarios={})
        with self.assertRaises(fp().Recusa):
            self.ler(status)

    def test_c7_comentario_de_outra_conta(self):
        self.assertIn("M5.2", self.invalido(self.publicado(autor="outra")))

    def test_comentario_de_outro_pr_pelo_mesmo_id(self):
        self.assertIn("M6.1", self.invalido(self.publicado(html="https://github.com/dono/repo/pull/5#issuecomment-601")))

    def test_c8_target_url_fora_do_formato(self):
        for url in ("https://gist.github.com/dono/1", "https://github.com/dono/repo/pull/5#issuecomment-601",
                    "https://github.com/outro/repo/pull/7#issuecomment-601", "https://exemplo.com/dono/repo/pull/7#issuecomment-601",
                    "http://github.com/dono/repo/pull/7#issuecomment-601", self.URL.format(601) + "x"):
            with self.subTest(url):
                self.assertIn("M6.1", self.invalido(self.publicado(url=url)))
        self.assertFalse([c for c in self.chamadas() if any("/issues/comments/" in x for x in c)], "seguiu o target_url")

    def test_c9_descricao_fora_da_forma(self):
        for descricao in ("aprovado · sha256 abc · 0 bloqueantes · 0 recomendados", "ok", "aprovado · sha256 " + "a" * 64):
            with self.subTest(descricao):
                self.assertIn("M7.1", self.invalido(self.publicado(descricao=descricao)))
        inteira = self.publicado()["description"]
        self.assertIn("M7.1", self.invalido(self.publicado(descricao=inteira + " x")))  # casa inteira, não pelo começo

    def test_c10_commit_do_texto_diferente_do_sha(self):
        self.assertIn("M8.1", self.invalido(self.publicado(texto=parecer("b" * 40))))

    def test_c10_pedido_ou_tipo_do_texto_diferente(self):
        for texto in (parecer(self.sha, pedido="v8"), parecer(self.sha, tipo="qa")):
            with self.subTest(texto[:40]):
                self.assertIn("M8.1", self.invalido(self.publicado(texto=texto)))

    def test_c10_veredito_diferente_do_estado(self):
        self.assertIn("M8.1", self.invalido(self.publicado(state="failure")))  # descrição aprovado, estado failure
        self.assertIn("M8.1", self.invalido(self.publicado(texto=parecer(self.sha, "reprovado"))))  # texto reprovado

    def test_sem_frontmatter(self):
        self.assertIn("M8.1", self.invalido(self.publicado(texto="# Review\nsem cabeçalho\n")))

    def test_frontmatter_sem_a_linha_de_abertura(self):
        self.assertIn("M8.1", self.invalido(self.publicado(texto="x" + parecer(self.sha)[3:])))

    def test_c17_api_com_erro(self):
        status = self.publicado()
        self.estado(falha_em=f"repos/dono/repo/commits/{self.sha}/statuses")  # o PR lido, os statuses com erro
        with self.assertRaises(fp().Recusa):
            self.ler(status)

    def test_c17_pagina_2_lida(self):
        self.estado(paginas=[[self.publicado(602, login="outra")], [self.publicado(601)]])
        self.assertEqual(fp().ler(str(self.repo), BRANCH, self.sha, PEDIDO)["review"][0], "aprovado")

    def test_c17_paginas_ilegiveis(self):
        for paginas in ({"x": 1}, [{"context": "parecer-review"}]):
            with self.subTest(paginas):
                self.estado(paginas=paginas)
                with self.assertRaises(fp().Recusa):
                    fp().ler(str(self.repo), BRANCH, self.sha, PEDIDO)

    def test_status_sem_descricao_ou_sem_target_url(self):
        sem_descricao, sem_url = self.publicado(), self.publicado()
        del sem_descricao["description"], sem_url["target_url"]
        self.assertIn("M7.1", self.invalido(sem_descricao))
        self.assertIn("M6.1", self.invalido(sem_url))

    def test_linha_do_frontmatter_sem_chave_valor_fica_de_fora(self):
        texto = trocar(parecer(self.sha), "contrato: 1\n", "contrato: 1\nnota\n", 1)
        self.assertEqual(self.ler(self.publicado(texto=texto))["review"][0], "aprovado")

    def test_cabecalho_com_branco_sobrando_vale_pelo_veredito_dele(self):
        """E1.4222: o que o `forge-check` aceita ao publicar vale também na leitura (antes, M8.1); o reprovado segue reprovado."""
        for veredito, estado in (("aprovado", "success"), ("reprovado", "failure")):
            for nome, texto in grafias(parecer(self.sha, veredito)).items():
                with self.subTest(f"{veredito}: {nome}"):
                    self.assertEqual(self.ler(self.publicado(texto=texto, state=estado, veredito=veredito))["review"][0], veredito)

    def test_branco_sobrando_nao_esconde_campo_diferente(self):
        for de, para in ((f"branch: {BRANCH}", "branch:  melhoria/outra "), ("parecer: aprovado", "parecer:  reprovado\t"),
                         (f"commit: {self.sha}", f"commit:  {'b' * 40} ")):
            with self.subTest(para):
                self.assertIn("M8.1", self.invalido(self.publicado(texto=trocar(parecer(self.sha), de, para))))

    def test_item_da_pagina_que_nao_e_objeto_fica_de_fora(self):
        self.estado(paginas=[[5, "x", self.publicado(601)]])
        self.assertEqual(fp().ler(str(self.repo), BRANCH, self.sha, PEDIDO)["review"][0], "aprovado")

    def test_contas_que_nao_sao_conjunto_recusadas(self):
        """M1.1 e M1.4: o chamador não passa mais a lista de contas (nem a alarga); ela é o conjunto fechado da dona do `origin`."""
        self.estado(statuses=[self.publicado(login="outra", autor="outra")])
        for contas in ({"outra"}, frozenset({"outra"}), ["outra"], "outra"):
            with self.subTest(contas), self.assertRaises(TypeError):
                fp().ler(str(self.repo), BRANCH, self.sha, PEDIDO, contas)
        self.assertEqual(fp().contas_aceitas(str(self.repo)), frozenset({"dono"}))

    def test_contas_com_login_vazio_recusadas(self):
        """Login vazio no status, no comentário ou na sessão nunca é a dona."""
        self.assertEqual(self.ler(self.publicado(login="")), {})
        self.assertIn("M5.2", self.invalido(self.publicado(autor="")))
        self.estado(login="")
        with self.assertRaisesRegex(fp().Recusa, "M1.4"):
            fp().publicar(str(self.repo), "review", "aprovado", parecer(self.sha), self.sha, BRANCH, 0, 0, ["review"])
        self.assertFalse([c for c in self.chamadas() if "POST" in c], "gravou")
        self.estado(statuses=[self.publicado(login="")])
        self.assertEqual(fp().agregado(str(self.repo), self.sha, ["review"])[0], "pending")

    def test_contas_frozenset_vale(self):
        self.assertIsInstance(fp().contas_aceitas(str(self.repo)), frozenset)
        self.assertEqual(self.ler(self.publicado())["review"][0], "aprovado")

    def test_status_e_comentario_sem_login_de_texto_ficam_fora(self):
        """Sonda S1 do review 2d3e3f3, refeita para a conta da base: login que não é texto nunca casa com a dona."""
        for login in (None, 5, ["dono"]):
            with self.subTest(login):
                self.assertEqual(self.ler(self.publicado(login=login)), {})
                self.assertIn("M5.2", self.invalido(self.publicado(autor=login)))
        sem_creator = self.publicado()
        del sem_creator["creator"]
        self.assertEqual(self.ler(sem_creator), {})

    def fora_do_contrato(self, status):
        with self.assertRaisesRegex(fp().Recusa, "fora do contrato"):
            self.ler(status)

    def test_resposta_fora_do_contrato_vira_recusa(self):
        """Sondas S3 a S5 da segurança 2d3e3f3: `creator` do status, `user` do comentário e PR sem `number`."""
        status = self.publicado()
        self.fora_do_contrato(status | {"creator": "conta"})
        self.estado(comentarios={"601": self.estado()["comentarios"]["601"] | {"user": "conta"}})
        self.fora_do_contrato(status)
        self.publicado()  # o comentário íntegro de volta
        self.estado(prs=[{k: v for k, v in self.estado()["prs"][0].items() if k != "number"}])
        self.fora_do_contrato(status)

    def test_sha_que_nao_e_head_do_pr(self):
        self.estado(prs=[self.estado()["prs"][0] | {"headRefOid": "c" * 40}])
        with self.assertRaises(fp().Recusa):
            self.ler(self.publicado())


class Vigentes(GhFalso):
    """C2a (F1 parte 2; ADR 0019 emendada, C0-1 e C0-2): por tipo, o status mais novo entre os commits do PR, com a origem
    ancestral do head; casos C13, C14 e C24 do modelo de ameaças e a falha fechada do registro (CONTROLE-RUN-GRAFIA)."""
    URL, publicado, registrar = Ler.URL, Ler.publicado, Ler.registrar

    def setUp(self):
        super().setUp()
        self.a = self.sha
        self.b, self.c = (self.commit(nome) for nome in ("b", "c"))  # b e c filhos de a: c fora da história do head b
        self.estado(prs=[self.estado()["prs"][0] | {"headRefOid": self.b}], pr_view={
            "number": 7, "headRefName": BRANCH, "url": "https://github.com/dono/repo/pull/7",
            "commits": [{"oid": self.a}, {"oid": self.b}]})

    def commit(self, nome):
        arvore = subprocess.run(["git", "rev-parse", "HEAD^{tree}"], cwd=self.repo, env=self.env, capture_output=True,
                                text=True).stdout.strip()
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit-tree", arvore, "-p", self.a, "-m", nome],
                              cwd=self.repo, env=self.env, capture_output=True, text=True, check=True).stdout.strip()

    def em(self, sha, segundo, **kw):
        """O status publicado em `sha`, criado no segundo `segundo` (o id cresce junto)."""
        return sha, self.publicado(id_=600 + segundo, sha=sha, **kw) | {"created_at": f"2026-11-27T10:00:{segundo:02d}Z",
                                                                         "id": segundo}

    def hash_do_comentario(self, id_):
        """M15.1: o sha256 do corpo do comentário no GitHub falso, calculado aqui, não lido da descrição do status."""
        corpo = self.estado()["comentarios"][str(id_)]["body"]
        return hashlib.sha256(fp().normalizar(corpo).encode()).hexdigest()

    def vigentes(self, *publicados, pr=7):
        por_commit = {}
        for sha, s in sorted(publicados, key=lambda x: -x[1]["id"]):
            por_commit.setdefault(sha, [[]])[0].append(s)
        self.estado(por_commit=por_commit)
        return fp().vigentes(str(self.repo), pr, self.b, PEDIDO)

    def test_c14_aprovado_herdado_traz_a_origem(self):
        """A origem é o commit do status, não o head nem um intermediário: o domínio se mede dela (C2b)."""
        lido = self.vigentes(self.em(self.a, 1))
        self.assertEqual(lido, {"review": ("aprovado", self.URL.format(601), self.a, self.hash_do_comentario(601), parecer(self.a),
                                           None)})

    def test_c13_failure_mais_novo_barra_success_antigo(self):
        lido = self.vigentes(self.em(self.a, 1), self.em(self.b, 2, state="failure", veredito="reprovado"))
        self.assertEqual(lido["review"], ("reprovado", self.URL.format(602), self.b, self.hash_do_comentario(602),
                                          parecer(self.b, "reprovado"), parecer(self.a)))  # a rodada anterior, de outro commit

    def test_mais_novo_pelo_tempo_nao_pelo_commit(self):
        lido = self.vigentes(self.em(self.b, 1, state="failure", veredito="reprovado"), self.em(self.a, 2))
        self.assertEqual(lido["review"][0], "aprovado")

    def test_c24_comentario_do_mais_novo_apagado_nao_recua(self):
        """T21: o `reprovado` mais novo tem o comentário apagado; a leitura não volta ao `aprovado` de antes."""
        antigo, novo = self.em(self.a, 1), self.em(self.b, 2, state="failure", veredito="reprovado")
        self.estado(comentarios={"601": self.estado()["comentarios"]["601"]})
        try:
            veredito = self.vigentes(antigo, novo)["review"][0]
        except fp().Recusa:
            veredito = None
        self.assertIsNone(veredito)

    def test_c24_comentario_do_mais_novo_editado_invalida_o_tipo(self):
        antigo, novo = self.em(self.a, 1), self.em(self.b, 2, state="failure", veredito="reprovado")
        self.publicado(id_=602, sha=self.b, texto=parecer(self.b) + "\nAdendo.\n", registro=False)
        self.assertIn("M5.1", self.vigentes(antigo, novo)["review"][1])

    def test_c13_origem_fora_da_historia_do_head(self):
        self.estado(pr_view=self.estado()["pr_view"] | {"commits": [{"oid": self.a}, {"oid": self.c}, {"oid": self.b}]})
        lido = self.vigentes(self.em(self.c, 1))
        self.assertEqual(lido["review"][1:], ("origem do status fora da história do head (C0-2)", self.c, None, None, None))

    def test_c0_2_origem_ausente_na_copia_falha_fechada(self):
        fora = "d" * 40
        self.estado(pr_view=self.estado()["pr_view"] | {"commits": [{"oid": fora}, {"oid": self.b}]})
        with self.assertRaisesRegex(fp().Recusa, "C0-2"):
            self.vigentes(self.em(fora, 1))

    def test_c0_2_commit_fora_do_pr_nao_conta(self):
        """Status de um commit que não é do PR (a `develop` trazida) não entra na leitura."""
        self.assertEqual(self.vigentes(self.em(self.c, 1)), {})

    def test_c13_status_forjado_nao_vale(self):
        self.assertEqual(self.vigentes(self.em(self.a, 1, login="github-actions[bot]", registro=False)), {})
        self.assertIn("M4.1", self.vigentes(self.em(self.a, 2, registro=False))["review"][1])

    def test_registro_sem_status_falha_fechada(self):
        """CONTROLE-RUN-GRAFIA: linha do registro de um commit do PR sem o status correspondente recusa a leitura."""
        status = self.em(self.a, 1)
        sha256 = status[1]["description"].split(" ")[3]
        self.registrar(self.controle, sha="e" * 40, contexto="parecer-qa", sha256=sha256, comentario=601)  # fora do PR
        self.registrar(self.controle, sha=self.b, contexto="outro", sha256=sha256, comentario=601)  # fora da lista
        self.assertEqual(self.vigentes(status)["review"][0], "aprovado")
        for linha in ({"contexto": "parecer-qa", "sha256": sha256, "comentario": 601},
                      {"contexto": "parecer-review", "sha256": "c" * 64, "comentario": 601},
                      {"contexto": "parecer-review", "sha256": sha256, "comentario": 602}):
            with self.subTest(linha):
                self.registrar(self.controle, sha=self.a, **linha)
                with self.assertRaisesRegex(fp().Recusa, "CONTROLE-RUN-GRAFIA"):
                    self.vigentes(status)
                (self.controle / "pareceres-publicados.jsonl").write_text("", encoding="utf-8")
                status = self.em(self.a, 1)

    def test_registro_com_status_de_outra_conta_falha_fechada(self):
        with self.assertRaisesRegex(fp().Recusa, "CONTROLE-RUN-GRAFIA"):
            self.vigentes(self.em(self.a, 1, login="outra"))

    def test_pr_de_outro_numero_ou_sem_o_head(self):
        original = self.estado()["pr_view"]
        for mudar in ({"number": 8}, {"url": "https://github.com/dono/repo/pull/8"}, {"commits": [{"oid": self.a}]},
                      {"commits": [{"oid": "HEAD"}, {"oid": self.b}]}):
            with self.subTest(mudar):
                self.estado(pr_view=original | mudar)
                with self.assertRaises(fp().Recusa):
                    self.vigentes(self.em(self.a, 1))

    def test_pr_nao_numerico_sai_recusa(self):
        """C2A-RECOMENDADOS A2: o número do PR fora da forma é Recusa, nunca ValueError solto."""
        for pr in ("abc", None, "7a"):
            with self.subTest(pr):
                try:
                    self.vigentes(self.em(self.a, 1), pr=pr)
                    erro = None
                except Exception as e:  # na base, o ValueError solto cai na asserção abaixo, não em erro do teste
                    erro = e
                self.assertIsInstance(erro, fp().Recusa, f"{type(erro).__name__}: {erro}")
                self.assertIn("fora do contrato", str(erro))

    def test_status_sem_created_at_fora_do_contrato(self):
        sha, status = self.em(self.a, 1)
        with self.assertRaisesRegex(fp().Recusa, "fora do contrato"):
            self.vigentes((sha, status | {"created_at": None}))

    def test_statuses_ilegiveis_de_um_commit_recusam(self):
        for paginas in ({"x": 1}, [{"x": 1}]):
            with self.subTest(paginas):
                self.estado(por_commit={self.a: paginas})
                with self.assertRaisesRegex(fp().Recusa, "ilegíveis"):
                    fp().vigentes(str(self.repo), 7, self.b, PEDIDO)

    def test_todas_as_paginas_de_cada_commit(self):
        sha, status = self.em(self.a, 1)
        self.estado(por_commit={sha: [[], [status]]})
        self.assertEqual(fp().vigentes(str(self.repo), 7, self.b, PEDIDO)["review"][0], "aprovado")

    def test_item_que_nao_e_objeto_e_status_sem_descricao_ficam_de_fora(self):
        """Na mesma página do status válido: o item que não é objeto sai, e o de outro contexto sem descrição nem target_url não
        derruba a conferência do registro; ele mesmo não vale."""
        sha, status = self.em(self.a, 2)
        vazio = {"context": "parecer-qa", "state": "success", "creator": {"login": "dono"}, "created_at": "2026-11-27T10:00:03Z",
                 "id": 3}
        self.estado(por_commit={sha: [["x", vazio, status]]})
        lido = fp().vigentes(str(self.repo), 7, self.b, PEDIDO)
        self.assertEqual((lido["review"][0], lido["qa"][0]), ("aprovado", None))

    def test_p1_rodada_anterior_e_de_outro_commit(self):
        """A rodada anterior (G1.2 no status) é o status mais novo do contexto num commit diferente do da origem: o de b, mais
        antigo que o vigente de b, não conta; o de a, sim."""
        lido = self.vigentes(self.em(self.a, 1), self.em(self.b, 2, state="failure", veredito="reprovado"), self.em(self.b, 3))
        self.assertEqual(lido["review"][4:], (parecer(self.b), parecer(self.a)))

    def test_p1_anterior_que_nao_confere_fica_de_fora(self):
        """O status de outro commit sem registro do `publicar` não é a rodada anterior: a leitura segue ao mais antigo que confere."""
        self.estado(pr_view=self.estado()["pr_view"] | {"commits": [{"oid": self.a}, {"oid": self.c}, {"oid": self.b}]})
        lido = self.vigentes(self.em(self.a, 1), self.em(self.c, 2, registro=False), self.em(self.b, 3))
        self.assertEqual(lido["review"][4:], (parecer(self.b), parecer(self.a)))

    def test_p1_vigente_que_nao_vale_sem_corpo_nem_anterior(self):
        """O comentário do vigente editado depois do status (M5.1): nem o corpo nem a rodada anterior saem da leitura."""
        antigo, novo = self.em(self.a, 1), self.em(self.b, 2, state="failure", veredito="reprovado")
        self.publicado(id_=602, sha=self.b, texto=parecer(self.b) + "\nAdendo.\n", registro=False)
        self.assertEqual(self.vigentes(antigo, novo)["review"][4:], (None, None))


class PastaDeControle(unittest.TestCase):
    """M4.1: uma pasta por máquina para todos os clones; no projeto, a da cópia que contém `.forge/wt/`."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(subprocess.run, ["rm", "-rf", str(self.tmp)])
        p = mock.patch.dict(os.environ, {"HOME": str(self.tmp / "casa")})
        p.start()
        self.addCleanup(p.stop)

    def pastas(self, *rels):
        for rel in rels:
            (self.tmp / rel).mkdir(parents=True, exist_ok=True)

    def test_clone_de_projeto_usa_a_copia_que_contem_wt(self):
        self.pastas("proj/.forge/run", "proj/.forge/wt/c/.forge/run")
        self.assertEqual(fp().pasta_de_controle(str(self.tmp / "proj/.forge/wt/c")), self.tmp / "proj/.forge/run")
        self.assertEqual(fp().pasta_de_controle(str(self.tmp / "proj")), self.tmp / "proj/.forge/run")

    def test_copia_principal_fora_de_forge_wt_usa_a_propria(self):
        """Só o par `.forge/wt` marca o clone de projeto: uma pasta `wt` ou `.forge` solta no caminho não muda a cópia."""
        for rel in ("a/wt/proj", "b/.forge/proj"):
            with self.subTest(rel):
                self.pastas(f"{rel}/.forge/run")
                self.assertEqual(fp().pasta_de_controle(str(self.tmp / rel)), self.tmp / rel / ".forge/run")

    def test_copia_principal_do_forge_usa_a_forge_contrib(self):
        self.pastas("casa/.forge-contrib/.forge/run", "forge/.claude-plugin", "forge/.forge/run")
        (self.tmp / "forge/.claude-plugin/plugin.json").write_text('{"name": "forge"}', encoding="utf-8")
        self.assertEqual(fp().pasta_de_controle(str(self.tmp / "forge")), self.tmp / "casa/.forge-contrib/.forge/run")
        (self.tmp / "forge/.forge/versao").write_text("0.1.0\n", encoding="utf-8")  # projeto com o manifesto não é o Forge
        self.assertEqual(fp().pasta_de_controle(str(self.tmp / "forge")), self.tmp / "forge/.forge/run")
        for ilegivel in ("{", "[]", '{"name": "outro"}'):
            with self.subTest(ilegivel):
                (self.tmp / "forge/.forge/versao").unlink(missing_ok=True)
                (self.tmp / "forge/.claude-plugin/plugin.json").write_text(ilegivel, encoding="utf-8")
                self.assertEqual(fp().pasta_de_controle(str(self.tmp / "forge")), self.tmp / "forge/.forge/run")


class Descricao(unittest.TestCase):
    def test_c9_sha256_inteiro_e_teto_de_140(self):
        d = fp().descricao("riscos-aceitos", "texto", 99, 99)
        self.assertEqual(len(d.split("sha256 ")[1].split(" ")[0]), 64)
        self.assertLessEqual(len(d), 140)
        with self.assertRaisesRegex(fp().Recusa, "acima de 140"):
            fp().descricao("reprovado", "texto", 10 ** 20, 10 ** 20)


class Frontmatter(unittest.TestCase):
    """S5 (estudo-siegard-2511): `---` dentro de um valor não fecha o cabeçalho; só a linha inteira `---` fecha."""

    def test_tracos_no_meio_do_valor(self):
        f = fp().frontmatter("---\nresumo: antes --- depois\nparecer: aprovado\n---\n# Corpo\n")
        self.assertEqual(f, {"resumo": "antes --- depois", "parecer": "aprovado"})

    def test_tracos_como_valor_inteiro(self):
        f = fp().frontmatter("---\nseparador: ---\nparecer: aprovado\n---\n---\n# Corpo\n")
        self.assertEqual(f, {"separador": "---", "parecer": "aprovado"})


    def test_mesma_leitura_do_forge_check(self):
        """E1.4222: com branco sobrando, os campos são os do `ler_frontmatter`; sem o fecho ou a abertura, nenhum."""
        lidas = grafias(parecer("a" * 40))
        self.assertEqual(len(lidas), 7)
        for nome, texto in lidas.items():
            with self.subTest(nome):
                self.assertNotEqual(texto, parecer("a" * 40))
                campos, erros = fc().ler_frontmatter(texto)
                self.assertEqual((fp().frontmatter(texto), erros), (campos, []))
        for texto in ("---\nbranch: x\n", "--- x\nbranch: x\n---\n", "branch: x\n---\n", "---", ""):
            with self.subTest(texto):
                self.assertEqual(fp().frontmatter(texto), {})


class Comando(GhFalso):
    """`forge-check parecer publicar`: a conferência do arquivo local antes de qualquer chamada ao `gh`."""

    def grava(self, texto, papel="tech-lead", tipo="review", pedido=PEDIDO, autoria=True):
        arq = self.repo / ".forge" / "pareceres" / pedido / f"{tipo}.md"
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_text(texto, encoding="utf-8")
        if autoria:
            self.registrar(self.repo, {"caminho": f".forge/pareceres/{pedido}/{tipo}.md",
                                       "sha256": hashlib.sha256(texto.strip().encode()).hexdigest(), "papel": papel})
        return arq

    def roda(self, arq):
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(io.StringIO()):
            rc = fc().cmd_parecer_publicar(self.repo, str(arq))
        return rc, saida.getvalue()

    def recusa(self, arq, trecho):
        rc, saida = self.roda(arq)
        self.assertEqual(rc, 1, saida)
        self.assertIn(trecho, saida)
        self.assertEqual(self.chamadas(), [], "recusado antes de chamar o gh")

    def test_publica_pelo_comando(self):
        rc, saida = self.roda(self.grava(parecer(self.sha)))
        self.assertEqual(rc, 0, saida)
        self.assertIn(f"parecer publicado: parecer-review aprovado {self.sha[:7]} https://github.com/dono/repo/pull/7#issuecomment-501", saida)
        self.assertIn("agregado pareceres", saida)

    def test_veredito_trocado_pelo_comando(self):
        """E1.4197: o papel aprova, reprova no mesmo commit (rc 0) e não aprova de novo: rc 1, com o motivo e o caminho."""
        self.assertEqual(self.roda(self.grava(parecer(self.sha)))[0], 0)
        achados = "## Achados\n- A1 (bloqueante) bin/x:1 · defeito\n\n"
        rc, saida = self.roda(self.grava(parecer(self.sha, veredito="reprovado", achados=achados)))
        self.assertEqual(rc, 0, saida)
        antes = self.estado()["statuses"]
        self.assertEqual(antes[1]["state"], "failure")
        rc, saida = self.roda(self.grava(parecer(self.sha)))
        self.assertEqual(rc, 1, saida)
        self.assertRegex(saida, "recusado: .*`reprovado`.*commit novo.*já gravado: nada")
        self.assertEqual(self.estado()["statuses"], antes)

    def test_branco_no_cabecalho_do_reprovado_nao_deixa_aprovar(self):
        """E1.4222 (S1 a S4 da segurança, A1 do QA): o reprovado com branco sobrando publica, e o commit não recebe o aprovado."""
        achados = "## Achados\n- A1 (bloqueante) bin/x:1 · defeito\n\n"
        for nome, texto in grafias(parecer(self.sha, veredito="reprovado", achados=achados)).items():
            with self.subTest(nome):
                self.estado(statuses=[])
                rc, saida = self.roda(self.grava(texto))
                self.assertEqual(rc, 0, saida)
                antes = self.estado()["statuses"]
                rc, saida = self.roda(self.grava(parecer(self.sha)))
                self.assertEqual(rc, 1, saida)
                self.assertRegex(saida, "recusado: .*`reprovado`.*commit novo.*já gravado: nada")
                self.assertEqual(self.estado()["statuses"], antes)

    def test_contagem_de_achados_na_descricao(self):
        achados = "## Achados\n- A1 (recomendado) bin/x:1 · um\n- A2 (recomendado) bin/x:2 · dois\n\n"
        rc, saida = self.roda(self.grava(parecer(self.sha, achados=achados)))
        self.assertEqual(rc, 0, saida)
        self.assertTrue(self.estado()["statuses"][1]["description"].endswith(" · 0 bloqueantes · 2 recomendados"))

    def test_cli_recusa_sem_arquivo(self):
        r = subprocess.run([sys.executable, "-I", str(RAIZ / "bin" / "forge-check"), "parecer", "publicar", "docs/x.md"],
                           cwd=self.repo, env=dict(os.environ), capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("parecer publicar: recusado; nada gravado", r.stdout)
        self.assertEqual(self.chamadas(), [])

    def test_c11_sem_autoria_jsonl_recusa(self):
        self.recusa(self.grava(parecer(self.sha), autoria=False), "autoria: sem registro")

    def test_c11_papel_autor_publica(self):
        self.recusa(self.grava(parecer(self.sha), papel="dev"), "papel `tech-lead`")

    def test_texto_mudado_depois_da_autoria(self):
        arq = self.grava(parecer(self.sha))
        arq.write_text(parecer(self.sha, achados="Outra síntese.\n\n"), encoding="utf-8")
        self.recusa(arq, "autoria: sem registro")

    def test_caminho_fora_de_forge_pareceres(self):
        arq = self.repo / "docs" / "reviews" / f"{PEDIDO}.md"
        arq.parent.mkdir(parents=True)
        arq.write_text(parecer(self.sha), encoding="utf-8")
        self.recusa(arq, "use .forge/pareceres/")

    def test_pedido_ou_tipo_diferente_do_caminho(self):
        self.recusa(self.grava(parecer(self.sha, pedido="v8")), "iguais ao caminho")
        self.recusa(self.grava(parecer(self.sha, tipo="qa"), tipo="review"), "iguais ao caminho")
        self.recusa(self.grava(parecer(self.sha, tipo="plano-tecnico"), tipo="plano-tecnico"), "iguais ao caminho")

    def test_recusa_do_caminho_diz_o_caminho_certo(self):  # v052 E900.1297: a pasta com o nome da branch custava uma volta
        self.recusa(self.grava(parecer(self.sha, pedido="v8", tipo="qa")), "use .forge/pareceres/v8/qa.md, com `pedido:`")

    def test_recusa_fora_da_forma_diz_o_caminho_certo(self):  # v052 E900.1322: pasta com o nome da branch, `docs/qa/` ou sem pasta
        for nome in (f".forge/pareceres/{BRANCH}/qa.md", "docs/qa/v9.md", ".forge/pareceres/qa.md", "qa.md"):
            with self.subTest(nome=nome):
                arq = self.repo / nome
                arq.parent.mkdir(parents=True, exist_ok=True)
                arq.write_text(parecer(self.sha, tipo="qa"), encoding="utf-8")
                self.recusa(arq, f"use .forge/pareceres/{PEDIDO}/qa.md, com `pedido:`")

    def test_recusa_fora_da_raiz_nao_le_o_arquivo(self):
        fora = self.tmp / "fora.md"
        fora.write_text(parecer(self.sha, pedido="segredo", tipo="qa"), encoding="utf-8")
        self.recusa(fora, "use .forge/pareceres/<pedido>/<tipo>.md")

    def test_arquivo_ausente(self):
        self.recusa(self.repo / ".forge" / "pareceres" / PEDIDO / "review.md", "use .forge/pareceres/<pedido>/<tipo>.md")

    def test_sem_frontmatter(self):
        self.recusa(self.grava("# Review sem frontmatter\n"), "use .forge/pareceres/")

    def test_contrato_quebrado(self):
        self.recusa(self.grava(parecer(self.sha, achados="## Achados\n- solto sem formato\n\n")), "achados:")

    def test_reprovado_sem_bloqueante(self):
        achados = f"## Achados\n- A1 (recomendado) bin/x:1 · texto\n\n"
        self.recusa(self.grava(parecer(self.sha, veredito="reprovado", achados=achados)), "sem achado bloqueante")

    def test_commit_que_nao_existe(self):
        self.recusa(self.grava(parecer("e" * 40)), "não é commit desta cópia")

    def test_c15_riscos_aceitos_sem_aceite(self):
        texto = parecer(self.sha, veredito="riscos-aceitos", tipo="revisao-seguranca")
        self.recusa(self.grava(texto, papel="seguranca", tipo="revisao-seguranca"), "riscos-aceitos")

    def test_c15_aceite_de_outro_commit(self):
        """M14.1 (segurança A2 do #878): o aceite do dono no commit do parecer, com `commit:` de outro commit, não vale."""
        aceite = self.repo / "docs" / "security" / "aceites" / f"{PEDIDO}.md"
        aceite.parent.mkdir(parents=True)
        aceite.write_text(f"---\npedido: {PEDIDO}\naceite: sim\ncommit: {self.sha}\n---\n", encoding="utf-8")
        env = sem_manutencao({"PATH": "/usr/bin:/bin", "HOME": str(self.tmp), "GIT_CONFIG_NOSYSTEM": "1"})
        for args in (["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "aceite"]):
            subprocess.run(["git", *args], cwd=self.repo, env=env, check=True)
        novo = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.repo, env=env, capture_output=True, text=True).stdout.strip()
        texto = parecer(novo, veredito="riscos-aceitos", tipo="revisao-seguranca")
        self.recusa(self.grava(texto, papel="seguranca", tipo="revisao-seguranca"), "sem o aceite do dono")


class Politica(unittest.TestCase):
    def test_caminho_por_papel_em_forge_pareceres(self):
        sys.path.insert(0, str(RAIZ / "hooks"))
        self.addCleanup(sys.path.remove, str(RAIZ / "hooks"))
        hook = carregar("conformidade_pareceres", RAIZ / "hooks" / "conformidade.py")
        caminhos = json.loads((RAIZ / "hooks" / "conformidade.json").read_text(encoding="utf-8"))["caminhos"]
        for tipo, papel in fc().PAPEL_DO_PARECER.items():
            with self.subTest(tipo=tipo):
                regras = [e for e in caminhos if hook.casa(f".forge/pareceres/{PEDIDO}/{tipo}.md", e["caminho"])]
                self.assertEqual([e["quem"] for e in regras], [[papel]])
        self.assertFalse([e for e in caminhos if hook.casa(f".forge/pareceres/{PEDIDO}/outro.md", e["caminho"])])

    def test_nenhum_workflow_usa_secrets(self):
        """M1.3: um PAT da conta dos agentes num workflow faria o `creator` do status passar pela lista positiva."""
        workflows = sorted((RAIZ / ".github" / "workflows").glob("*.yml"))
        self.assertGreaterEqual(len(workflows), 3)
        for arq in workflows:
            texto = arq.read_text(encoding="utf-8").replace("secrets.GITHUB_TOKEN", "")
            self.assertNotIn("secrets", texto, arq.name)


class PrPeloStatus(GhFalso):
    """C2b (F1 parte 2): o `forge-check pr` lê o parecer pelo status vigente (C2a) só com a lista fechada na develop do `origin`;
    sem ela, o caminho de arquivo de hoje, sem chamar o `gh`. O domínio do tipo se mede da origem do status ao head (M11.1, M12.1)."""
    URL, publicado, registrar, em, commit = Ler.URL, Ler.publicado, Ler.registrar, Vigentes.em, Vigentes.commit

    def setUp(self):
        super().setUp()
        self.a = self.sha
        self.b = self.commit("b")  # b: filho de a sem mudança
        (self.repo / "bin").mkdir()
        (self.repo / "bin" / "x.py").write_text("print(1)\n", encoding="utf-8")
        for args in (["add", "bin/x.py"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "código"]):
            subprocess.run(["git", *args], cwd=self.repo, env=self.env, check=True)
        self.d = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.repo, env=self.env, capture_output=True, text=True).stdout.strip()

    def pr(self, head, lista, *publicados, previo=False, branch=BRANCH, topo=None, chamar=None, meio=(), pasta="docs/reviews"):
        """As linhas do review do `cmd_pr` (do `forge-check pr`, `pelo_status`) no `head` do PR #7 (commits a, `meio` e head), com
        `lista_fechada` devolvendo `lista`; `chamar` troca a chamada."""
        por_commit = {}
        for sha, s in sorted(publicados, key=lambda x: -x[1]["id"]):
            por_commit.setdefault(sha, [[]])[0].append(s)
        self.estado(por_commit=por_commit, prs=[self.estado()["prs"][0] | {"headRefOid": topo or head}] if self.estado()["prs"] else [],
                    pr_view={"number": 7, "headRefName": BRANCH, "url": "https://github.com/dono/repo/pull/7",
                             "commits": [{"oid": c} for c in (self.a, *meio, topo or head)]})
        with mock.patch.object(fc().modulo_do_bin("forge_pareceres"), "lista_fechada", return_value=lista):
            with contextlib.redirect_stderr(io.StringIO()):  # o aviso do `--previo`
                saida = (chamar or (lambda: fc().cmd_pr(self.repo, PEDIDO, head, None, branch, previo=previo, pelo_status=True)))()
        return [x for x in saida if x.startswith(pasta)]

    def test_sem_a_lista_nada_muda(self):
        """Dormente: o status aprovado não conta, o arquivo segue exigido e o `gh` nem é chamado."""
        self.assertEqual(self.pr(self.b, None, self.em(self.a, 1)), [f"docs/reviews: review: sem parecer para o pedido `{PEDIDO}` (R-REVIEW)"])
        self.assertEqual(self.chamadas(), [])

    def test_pr_da_lista_com_status_aprovado_e_dominio_intacto_passa(self):
        autoria(self, "forge:dev")
        self.assertEqual(self.pr(self.b, frozenset({7}), self.em(self.a, 1)), [])

    def reprova_autor(self, linhas):
        self.assertEqual([x.split(" (https://")[0] for x in linhas], [f"docs/reviews: review: status parecer-review de {self.a[:7]}"])
        self.assertIn("autor: o tech-lead é autor do código da branch", linhas[0])

    def test_c11_autor_do_codigo_publica_review_nao_vale(self):
        """M9.3 (E50.6 no status): o tech-lead é `Agente destino` do brief de código da branch e o status `parecer-review` íntegro
        dele não tem `parecer conferido`: reprova. Legítimos: o mesmo status com o conferido passa; o review de papel não autor passa."""
        autoria(self, "forge:tech-lead")
        self.reprova_autor(self.pr(self.b, frozenset(), self.em(self.a, 1)))
        autoria(self, "forge:tech-lead", conferido=parecer(self.a))
        self.assertEqual(self.pr(self.b, frozenset(), self.em(self.a, 1)), [])
        autoria(self, "forge:dev")
        self.assertEqual(self.pr(self.b, frozenset(), self.em(self.a, 1)), [])

    def test_c11_conferido_com_outro_texto_ou_pasta_nao_vale(self):
        """O sha256 da descrição tem de ser o do texto conferido de um parecer da pasta do tipo."""
        autoria(self, "forge:tech-lead", conferido=parecer(self.a, achados="Outro texto.\n"))
        self.reprova_autor(self.pr(self.b, frozenset(), self.em(self.a, 1)))
        autoria(self, "forge:tech-lead", conferido=parecer(self.a), arquivo=f"docs/qa/{PEDIDO}.md")
        self.reprova_autor(self.pr(self.b, frozenset(), self.em(self.a, 1)))

    def test_c11_sem_autores_legiveis_falha_fechada(self):
        """Sem o pedido, ou com o pedido sem brief de código selado, não há como ler os autores: só o conferido vale."""
        self.reprova_autor(self.pr(self.b, frozenset(), self.em(self.a, 1)))
        autoria(self, "forge:dev")
        (self.repo / "docs" / "briefs" / "v9-codigo.md").write_text("adulterado\n", encoding="utf-8")  # o selo não confere
        self.reprova_autor(self.pr(self.b, frozenset(), self.em(self.a, 1)))
        autoria(self, "forge:dev", conferido=parecer(self.a))
        (self.repo / "docs" / "briefs" / "v9-codigo.md").write_text("adulterado\n", encoding="utf-8")
        self.assertEqual(self.pr(self.b, frozenset(), self.em(self.a, 1)), [])

    def test_dominio_mexido_depois_da_origem_recusa(self):
        """M12.1: a origem a, não o head, é o ponto de partida: bin/x.py mudou em d depois do status de a."""
        linhas = self.pr(self.d, frozenset({7}), self.em(self.a, 1))
        self.assertEqual(len(linhas), 1, linhas)
        self.assertIn(f"status parecer-review de {self.a[:7]}", linhas[0])
        self.assertIn("commit: desatualizado: bin/x.py mudou depois do parecer", linhas[0])

    def test_sem_ref_le_o_head(self):
        """Sem `--ref`, o head é o HEAD da cópia (d, com bin/x.py depois do status de a)."""
        self.assertIn("commit: desatualizado: bin/x.py", self.pr(None, frozenset({7}), self.em(self.a, 1), topo=self.d)[0])

    def test_ref_que_nao_resolve_reprova(self):
        self.assertIn("leitura do status parecer-review recusada: o commit  não é o head",
                      self.pr("f" * 40, frozenset({7}), self.em(self.a, 1))[0])

    def test_reprovado_vigente_barra(self):
        linhas = self.pr(self.b, frozenset({7}), self.em(self.a, 1, state="failure", veredito="reprovado"))
        self.assertIn("parecer: o último parecer não é aprovado", linhas[0])

    def test_status_que_nao_vale_reprova(self):
        linhas = self.pr(self.b, frozenset(), self.em(self.a, 1, registro=False))
        self.assertIn(f"docs/reviews: review: status parecer-review de {self.a[:7]} não vale: status sem registro", linhas[0])

    def test_fora_da_lista_so_o_status(self):
        """M20.1: fora da lista, sem status o tipo falta (o arquivo não é lido); na lista, sem status, o caminho de arquivo."""
        self.assertIn("fora da lista fechada, o parecer em arquivo não vale (M20.1)", self.pr(self.b, frozenset({8}))[0])
        self.assertEqual(self.pr(self.b, frozenset({7})), [f"docs/reviews: review: sem parecer para o pedido `{PEDIDO}` (R-REVIEW)"])

    def test_sem_pr_aberto_fica_ausente(self):
        """Antes do PR (o pré-voo do envio), nenhum publicado: ausente, que o `--previo` só avisa."""
        self.estado(prs=[])
        self.assertEqual(self.pr(self.b, frozenset(), previo=True), [])
        self.assertIn("sem o status parecer-review", self.pr(self.b, frozenset())[0])

    def test_branch_de_integracao_segue_o_arquivo(self):
        """Na promoção (branch de integração) o status não entra: o caminho de arquivo de hoje."""
        self.assertEqual(self.pr(self.b, frozenset({7}), self.em(self.a, 1), branch="develop"),
                         [f"docs/reviews: review: sem parecer para o pedido `{PEDIDO}` (R-REVIEW)"])

    def test_hook_e_catraca_seguem_o_arquivo(self):
        """O `cmd_pr` sem `pelo_status` (o hook `parecer` e a catraca) não lê a lista nem o `gh` (CORPUS-CUSTO-CONTADOR)."""
        mod = fc().modulo_do_bin("forge_pareceres")
        with mock.patch.object(mod, "lista_fechada", side_effect=AssertionError("lida")):
            linhas = self.pr(self.b, frozenset({7}), self.em(self.a, 1),
                             chamar=lambda: fc().cmd_pr(self.repo, PEDIDO, self.b, None, BRANCH))
        self.assertEqual(linhas, [f"docs/reviews: review: sem parecer para o pedido `{PEDIDO}` (R-REVIEW)"])

    def test_forge_check_pr_le_o_status(self):
        """O `pr_da_cli` (o `forge-check pr` e o `forge-fechar`) liga o status nos dois caminhos: o diff literal (o head a já
        está na develop, sem base) e a base da develop (o head b fora dela, sem e com `--base`)."""
        autoria(self, "forge:dev")
        for head, base in ((self.a, None), (self.b, None), (self.b, "develop")):
            with self.subTest(head=head, base=base):
                self.assertEqual(self.pr(head, frozenset({7}), self.em(self.a, 1), chamar=lambda: fc().pr_da_cli(
                    self.repo, PEDIDO, head, base, BRANCH, conferir=False)), [])

    def test_leitura_recusada_reprova(self):
        self.estado(falha=True)
        self.assertIn("leitura do status parecer-review recusada: gh pr list saiu com 1", self.pr(self.b, frozenset({7}))[0])

    # C4 (P1, D-A): o corpo do comentário do sha256 conferido passa pela mesma `pendencias_do_texto` do arquivo.
    FRASE = "o review aprova sem a frase do critério."

    def commitar(self, arquivos):
        """Um commit no HEAD da cópia com os `arquivos` {caminho: texto}; devolve o sha."""
        for nome, texto in arquivos.items():
            (self.repo / nome).parent.mkdir(parents=True, exist_ok=True)
            (self.repo / nome).write_text(texto, encoding="utf-8")
        for args in (["add", "-A", "--", *arquivos], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "c4"]):
            subprocess.run(["git", *args], cwd=self.repo, env=self.env, check=True)
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.repo, env=self.env, capture_output=True, text=True).stdout.strip()

    def limpo(self):
        """Registro do `publicar` vazio: a próxima leitura só tem as publicações dela (CONTROLE-RUN-GRAFIA)."""
        (self.controle / "pareceres-publicados.jsonl").write_text("", encoding="utf-8")

    def com_criterio(self, commit, primeira):
        """O parecer aprovado de `commit` com `criterio:` no desenho do pedido e a 1.ª linha de `## Parecer` igual a `primeira`."""
        return trocar(trocar(parecer(commit), "data:", "criterio: docs/arquitetura/v9.md\ndata:"), "Síntese.", f"{primeira}\nSíntese.")

    def desenho(self):
        """O desenho do pedido com a frase do critério de parada (PAR-P2), num commit; devolve o sha."""
        return self.commitar({"docs/arquitetura/v9.md": f"---\npedido: {PEDIDO}\n---\n# Desenho\n\n## Critério de parada\n"
                                                         f"- bloqueia: {self.FRASE}\n- gatilho · oráculo: true\n"})

    def test_p1_status_sem_criterio_reprova(self):
        """O status com `criterio:` e sem a frase na 1.ª linha de `## Parecer` reprova como o arquivo; com a frase, passa."""
        autoria(self, "forge:dev")
        e = self.desenho()
        self.limpo()
        sem = self.pr(e, frozenset(), self.em(e, 1, texto=self.com_criterio(e, "Outra coisa.")))
        self.assertEqual(len(sem), 1, sem)
        self.assertIn(f"status parecer-review de {e[:7]}: criterio: a 1.ª linha de ## Parecer não é Critério de parada", sem[0])
        self.limpo()
        self.assertEqual(self.pr(e, frozenset(), self.em(e, 2, texto=self.com_criterio(e, f'Critério de parada: "{self.FRASE}"'))), [])

    def test_p1_paridade_arquivo_status(self):
        """O mesmo texto dá o mesmo veredito pelo arquivo (sem a lista) e pelo status (fora da lista): reprova sem a frase, passa
        com ela."""
        autoria(self, "forge:dev")
        e = self.desenho()
        for n, (primeira, reprova) in enumerate(((f'Critério de parada: "{self.FRASE}"', False), ("Outra coisa.", True)), 1):
            with self.subTest(primeira=primeira):
                texto = self.com_criterio(e, primeira)
                f = self.commitar({f"docs/reviews/{PEDIDO}.md": texto})
                self.limpo()
                arquivo, status = self.pr(f, None), self.pr(f, frozenset(), self.em(e, n, texto=texto), meio=(e,))
                self.assertEqual((bool(arquivo), bool(status)), (reprova, reprova), (arquivo, status))
                self.assertEqual([x.rsplit(": criterio: ", 1)[-1] for x in arquivo], [x.rsplit(": criterio: ", 1)[-1] for x in status])

    def test_p1_status_bloqueante_fora_do_delta(self):
        """G1.2 no status: a rodada anterior é o status de outro commit do PR; o bloqueante novo fora do que mudou entre os dois
        reprova; dentro do que mudou, ou sem rodada anterior, não."""
        anterior = parecer(self.a, "reprovado", achados="## Achados\n- A1 (bloqueante) bin/x.py:1 · antes\n\n")
        for linha, fora in (("bin/y.py:50", True), ("bin/x.py:1", False)):
            with self.subTest(linha=linha):
                texto = parecer(self.d, "reprovado", achados=f"## Achados\n- A2 (bloqueante) {linha} · novo\n\n")
                self.limpo()
                linhas = self.pr(self.d, frozenset(), self.em(self.a, 1, texto=anterior, state="failure", veredito="reprovado"),
                                 self.em(self.d, 2, texto=texto, state="failure", veredito="reprovado"))
                self.assertEqual(any("A2 bloqueante novo fora do que mudou" in x for x in linhas), fora, linhas)
        sozinho = parecer(self.d, "reprovado", achados="## Achados\n- A2 (bloqueante) bin/y.py:50 · novo\n\n")
        self.limpo()
        linhas = self.pr(self.d, frozenset(), self.em(self.d, 3, texto=sozinho, state="failure", veredito="reprovado"))
        self.assertFalse([x for x in linhas if "fora do que mudou" in x], linhas)

    def test_p1_status_sem_linha_ci_reprova(self):
        """PARECER-LE-O-CI no status: no Forge, o review aprovado sem `- ci: <sha40> verde` reprova; com a linha, passa."""
        autoria(self, "forge:dev")
        (self.repo / ".claude-plugin").mkdir()
        (self.repo / ".claude-plugin" / "plugin.json").write_text('{"name": "forge"}', encoding="utf-8")
        e = self.commitar({"bin/forge-check": "# PARECER-LE-O-CI\n"})
        chamar = lambda: fc().cmd_pr(self.repo, PEDIDO, e, None, BRANCH, suite=True, pelo_status=True)  # noqa: E731
        sem = self.pr(e, frozenset(), self.em(e, 1), chamar=chamar)
        self.assertEqual(len(sem), 1, sem)
        self.assertIn(f"status parecer-review de {e[:7]}: ci: o parecer aprovado traz a linha `- ci:", sem[0])
        com = trocar(parecer(e), "Síntese.", f"Síntese.\n- ci: {e} verde")
        self.limpo()
        self.assertEqual(self.pr(e, frozenset(), self.em(e, 2, texto=com), chamar=chamar), [])

    def test_p1_dominio_mais_do_comentario_vale(self):
        """O `dominio_mais:` do frontmatter do comentário alarga o domínio do status: o teste mudou depois da origem d fica fora
        do domínio da segurança, e com `dominio_mais: [tests/]` o desatualiza."""
        autoria(self, "forge:dev")
        e = self.commitar({"tests/test_tela.py": "x = 1\n"})
        texto = parecer(self.d, tipo="revisao-seguranca")
        exigido = mock.patch.object(fc(), "exigidos_do_pr", return_value=(["revisao-seguranca"], ["gatilho"]))
        exigido.start(), self.addCleanup(exigido.stop)
        for n, (extra, desatualiza) in enumerate((("", False), ("dominio_mais: [tests/]\n", True)), 1):
            with self.subTest(extra=extra):
                self.limpo()
                linhas = self.pr(e, frozenset(), self.em(self.d, n, texto=trocar(texto, "data:", f"{extra}data:"),
                                                         contexto="parecer-seguranca"), meio=(self.d,), pasta="docs/security")
                self.assertEqual([x for x in linhas if "desatualizado: tests/test_tela.py mudou" in x] != [], desatualiza, linhas)
                self.assertEqual(len(linhas), int(desatualiza), linhas)

    # Volta 1 do C4 (A1 do review e da segurança em 5ba10df): decide o (parecer, commit) que o M8.1 conferiu, não o texto.
    def test_sonda_review_s1_o_parecer_que_decide_e_o_conferido(self):
        """Sonda S1 do review: `parecer:aprovado` sem espaço depois de `parecer: reprovado`: a `frontmatter()` do M8.1 lê
        `reprovado` e o `ler_frontmatter`, `aprovado`; os campos que chegam à `pendencias_do_texto` trazem o do M8.1."""
        texto = trocar(parecer(self.a, "reprovado"), "parecer: reprovado\n", "parecer: reprovado\nparecer:aprovado\n")
        lidos, real = [], fc().pendencias_do_texto
        with mock.patch.object(fc(), "pendencias_do_texto", side_effect=lambda *a: lidos.append(a[5]) or real(*a)):
            self.pr(self.b, frozenset({7}), self.em(self.a, 1, texto=texto, state="failure", veredito="reprovado"))
        self.assertEqual([c["parecer"] for c in lidos], [fp().frontmatter(texto)["parecer"]])
        self.assertEqual(lidos[0]["parecer"], "reprovado")

    def test_sonda_seguranca_s2_parecer_sem_espaco_nao_aprova_o_failure(self):
        """Sonda S2 da segurança: status `failure` `reprovado` com `parecer:aprovado` sem espaço no corpo barra (C0-1)."""
        texto = trocar(parecer(self.a, "reprovado"), "parecer: reprovado\n", "parecer: reprovado\nparecer:aprovado\n")
        linhas = self.pr(self.b, frozenset({7}), self.em(self.a, 1, texto=texto, state="failure", veredito="reprovado"))
        self.assertEqual(len(linhas), 1, linhas)
        self.assertIn("parecer: o último parecer não é aprovado", linhas[0])

    def test_sonda_seguranca_s1_commit_sem_espaco_nao_troca_a_origem(self):
        """Sonda S1 da segurança: `commit:<e>` sem espaço depois de `commit: <d>` não move a origem do domínio de d ao head e:
        `tests/test_tela.py`, mudado em e e do `dominio_mais`, desatualiza o status de d."""
        autoria(self, "forge:dev")
        e = self.commitar({"tests/test_tela.py": "x = 1\n"})
        texto = trocar(trocar(parecer(self.d, tipo="revisao-seguranca"), "data:", "dominio_mais: [tests/]\ndata:"),
                       f"commit: {self.d}\n", f"commit: {self.d}\ncommit:{e}\n")
        exigido = mock.patch.object(fc(), "exigidos_do_pr", return_value=(["revisao-seguranca"], ["gatilho"]))
        exigido.start(), self.addCleanup(exigido.stop)
        linhas = self.pr(e, frozenset(), self.em(self.d, 1, texto=texto, contexto="parecer-seguranca"), meio=(self.d,),
                         pasta="docs/security")
        self.assertEqual(len(linhas), 1, linhas)
        self.assertIn("commit: desatualizado: tests/test_tela.py mudou", linhas[0])


class ListaFechada(unittest.TestCase):
    """C2b (M20.1, M10.1): a lista fechada sai da develop do `origin` pelo commit do `git ls-remote`, nunca do head nem de um ref
    local recuado ou forjado; origin sem resposta, lista fora da forma ou develop remota que não chega à cópia: Recusa. A cópia sem
    origin fica em `test_lista_fechada_sem_rede`."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(subprocess.run, ["rm", "-rf", str(self.tmp)])
        self.remoto, self.repo = self.tmp / "remoto.git", self.tmp / "repo"
        self.env = sem_manutencao({"PATH": "/usr/bin:/bin", "HOME": str(self.tmp), "GIT_CONFIG_NOSYSTEM": "1"})
        p = mock.patch.dict(os.environ, {"PATH": "/usr/bin:/bin", "HOME": str(self.tmp)}, clear=True)
        p.start()
        self.addCleanup(p.stop)
        self.git(self.tmp, "init", "-q", "--bare", "-b", "develop", str(self.remoto))
        remoto_sem_manutencao(self.remoto)
        self.git(self.tmp, "init", "-q", "-b", "develop", str(self.repo))
        self.git(self.repo, "remote", "add", "origin", str(self.remoto))
        self.vazio = self.commitar(None)

    def git(self, cwd, *args):
        return subprocess.run(["git", *args], cwd=cwd, env=self.env, check=True, capture_output=True, text=True).stdout.strip()

    def commitar(self, lista, enviar=True):
        arq = self.repo / fp().LISTA_FECHADA
        if lista is None:
            arq.unlink(missing_ok=True)
        else:
            arq.parent.mkdir(exist_ok=True)
            arq.write_text(lista, encoding="utf-8")
        self.git(self.repo, "add", "-A")
        self.git(self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "x")
        if enviar:
            self.git(self.repo, "push", "-q", "origin", "develop")
            self.git(self.repo, "fetch", "-q", "origin")
        return self.git(self.repo, "rev-parse", "HEAD")

    def lista(self):
        return fp().lista_fechada(str(self.repo))

    def test_sem_o_arquivo_dormente(self):
        self.assertIsNone(self.lista())

    def test_lista_da_develop_remota(self):
        self.commitar("[7, 12]")
        self.assertEqual(self.lista(), frozenset({7, 12}))

    def test_lista_so_no_head_nao_vale(self):
        self.git(self.repo, "switch", "-q", "-c", "melhoria/x")
        self.commitar("[7]", enviar=False)
        self.assertIsNone(self.lista())

    def test_ref_local_forjado_perde_para_o_remoto(self):
        com = self.commitar("[7]")
        self.commitar(None)
        self.git(self.repo, "update-ref", "refs/remotes/origin/develop", com)
        self.assertIsNone(self.lista())

    def outro_envia(self, lista=None):
        """Outra cópia avança a develop do `origin` (com a lista, se dada) depois do clone; esta cópia não busca."""
        outro = self.tmp / "outro"
        if not outro.exists():
            self.git(self.tmp, "clone", "-q", str(self.remoto), str(outro))
        if lista is not None:
            (outro / ".github").mkdir(exist_ok=True)
            (outro / fp().LISTA_FECHADA).write_text(lista, encoding="utf-8")
            self.git(outro, "add", "-A")
        self.git(outro, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "y")
        self.git(outro, "push", "-q", "origin", "develop")
        return self.git(outro, "rev-parse", "HEAD")

    def test_develop_remota_fora_da_copia_busca_uma_vez(self):
        """M10.1: com o commit da develop remota fora da cópia, um `git fetch origin develop` e a leitura nele."""
        self.commitar("[7]")
        novo = self.outro_envia("[7, 9]")
        try:
            lida = self.lista()
        except fp().Recusa as e:  # antes do E45.48, a recusa sem buscar: falha por asserção, não erro do teste
            lida = e
        self.assertEqual(lida, frozenset({7, 9}))
        self.assertEqual(self.git(self.repo, "cat-file", "-t", novo), "commit")

    def test_sonda_s1_lista_so_na_develop_remota_nao_fica_dormente(self):
        """Sonda S1 da segurança (b816015), falha aberta antes do E45.48: antes, None (dormente, o arquivo valia para todo PR);
        agora o fetch traz a lista e ela vale (a falha do fetch é a Recusa, no teste seguinte)."""
        # S1: sonda_lista.sh: origin bare, develop ganha .github/pareceres-lista-fechada.json `[947]` depois do clone, cópia sem fetch, `lista_fechada(cópia)`
        self.outro_envia("[947]")
        self.assertEqual(self.lista(), frozenset({947}))

    def test_fetch_que_nao_traz_o_commit_recusa(self):
        """M10.1, falha fechada: o fetch falha (rede, permissão) e o commit remoto segue fora da cópia: Recusa, nunca o ref local."""
        self.outro_envia("[947]")
        original, chamadas = fp().git_lido, []
        modulo = fp()

        def sem_fetch(raiz, *args):
            chamadas.append(args[0])
            return (128, "") if args[0] == "fetch" else original(raiz, *args)

        with mock.patch.object(modulo, "git_lido", sem_fetch):
            with self.assertRaisesRegex(modulo.Recusa, "depois do git fetch origin develop"):
                modulo.lista_fechada(str(self.repo))
        self.assertEqual(chamadas.count("fetch"), 1)

    def test_sonda_s2_ref_local_recuado_sem_rede_fica_dormente_ate_o_c5a(self):
        """Sonda S2 da segurança (b816015; A2): o ref local recuado para antes da lista não a esconde com o origin inalcançável. O
        nome é de quando ficava dormente; desde a E900.1086, Recusa."""
        # S2: mesma cópia, `git update-ref refs/remotes/origin/develop <raiz sem a lista>` e origin inalcançável, `lista_fechada(cópia)`
        self.commitar("[947]")
        self.git(self.repo, "update-ref", "refs/remotes/origin/develop", self.vazio)
        self.git(self.repo, "remote", "set-url", "origin", str(self.tmp / "nao-existe.git"))
        with self.assertRaisesRegex(fp().Recusa, SEM_RESPOSTA):
            self.lista()

    def test_sonda_s3_hook_da_copia_nao_roda_no_fetch(self):
        """Sonda S3 da segurança (2182673, A3): o fetch do hook parecer roda fora do sandbox; hook plantado na cópia não executa."""
        # S3: sonda_s3.sh: origin bare, develop avança depois do clone, cópia sem fetch e com `.git/hooks/reference-transaction` executável que grava `marca`, `lista_fechada(cópia)` · espera: hook não executado
        marca, hook = self.tmp / "marca", self.repo / ".git" / "hooks" / "reference-transaction"
        hook.write_text(f"#!/bin/sh\ntouch '{marca}'\n", encoding="utf-8")
        hook.chmod(0o755)
        self.outro_envia("[947]")
        self.assertEqual(self.lista(), frozenset({947}))
        self.assertFalse(marca.exists())

    def test_protocolo_ext_da_copia_nao_roda(self):
        """A3: `protocol.ext.allow=always` na config local não faz o `ls-remote` rodar o comando de uma URL `ext::`; o
        `protocol.ext.allow=never` segura sozinho, com um `git` no PATH que tira a `GIT_ALLOW_PROTOCOL` (E1.3504)."""
        marca, falso = self.tmp / "marca", self.tmp / "bin"
        falso.mkdir()
        (falso / "git").write_text(f'#!/bin/sh\nunset GIT_ALLOW_PROTOCOL\nexec "{shutil.which("git")}" "$@"\n', encoding="utf-8")
        (falso / "git").chmod(0o755)
        self.git(self.repo, "config", "protocol.ext.allow", "always")
        self.git(self.repo, "remote", "set-url", "origin", f"ext::touch {marca}")
        for path in (os.environ["PATH"], f"{falso}{os.pathsep}{os.environ['PATH']}"):
            with self.subTest(path=path), mock.patch.dict(os.environ, {"PATH": path}):
                with self.assertRaisesRegex(fp().Recusa, SEM_RESPOSTA):
                    self.lista()
                self.assertFalse(marca.exists())

    def test_so_a_linha_exata_da_develop(self):
        """O padrão do `ls-remote` casa o fim do nome: `a/refs/heads/develop` com a lista não vale pela develop."""
        com = self.commitar("[7]", enviar=False)
        self.git(self.repo, "push", "-q", "origin", f"{com}:refs/heads/a/refs/heads/develop")
        self.git(self.repo, "reset", "-q", "--hard", self.vazio)
        self.assertIsNone(self.lista())

    def test_sem_rede_vale_o_ref_local(self):
        """RQ2 da M10.2: com o origin inalcançável, a lista do ref local não vale mais (o nome é de antes): Recusa."""
        self.commitar("[7]")
        self.git(self.repo, "remote", "set-url", "origin", str(self.tmp / "nao-existe.git"))
        with self.assertRaisesRegex(fp().Recusa, SEM_RESPOSTA):
            self.lista()

    def test_git_herdado_nao_desvia_a_leitura(self):
        """`GIT_DIR` no ambiente não troca a cópia lida: a lista de outra cópia não vale nesta."""
        self.commitar("[7]")
        limpo = self.tmp / "limpo"
        self.git(self.tmp, "init", "-q", "-b", "develop", str(limpo))
        with mock.patch.dict(os.environ, {"GIT_DIR": str(self.repo / ".git")}):
            self.assertIsNone(fp().lista_fechada(str(limpo)))

    def test_replace_do_commit_remoto_nao_vale(self):
        """RQ1 da M10.2 (A1): `git replace` do commit da develop remota por um sem a lista não deixa a lista dormente."""
        # S1: sonda.sh (security-engineer, v049-g2-m10-2): `git replace <commit remoto> <commit sem a lista>`, com rede · espera: frozenset({947})
        com = self.commitar("[947]")
        self.git(self.repo, "replace", com, self.vazio)
        self.assertEqual(self.lista(), frozenset({947}))

    def test_replace_do_blob_da_lista_nao_vale(self):
        """RQ1 da M10.2 (A2): `git replace` do blob da lista não põe outro PR nela."""
        # S2: sonda.sh (security-engineer, v049-g2-m10-2): `git replace <blob da lista> <blob [947, 1, 2]>`, com rede · espera: frozenset({947})
        com = self.commitar("[947]")
        blob = self.git(self.repo, "rev-parse", f"{com}:{fp().LISTA_FECHADA}")
        troca = subprocess.run(["git", "hash-object", "-w", "--stdin"], cwd=self.repo, env=self.env, input="[947, 1, 2]\n",
                               check=True, capture_output=True, text=True).stdout.strip()
        self.git(self.repo, "replace", blob, troca)
        self.assertEqual(self.lista(), frozenset({947}))

    def test_sem_rede_e_sem_ref_local_dormente(self):
        """RQ2 da M10.2: origin inalcançável e sem `refs/remotes/origin/develop`: Recusa, não mais dormente (o nome é de antes)."""
        self.git(self.repo, "remote", "set-url", "origin", str(self.tmp / "nao-existe.git"))
        self.git(self.repo, "update-ref", "-d", "refs/remotes/origin/develop")
        with self.assertRaisesRegex(fp().Recusa, SEM_RESPOSTA):
            self.lista()

    def test_lista_que_nao_e_arquivo_recusa(self):
        """RQ3 da M10.2 (A4): o caminho da lista como pasta, ligação simbólica (alvo `[947]`, que o `cat-file` leria) ou
        executável é Recusa, não None nem a lista."""
        arq = self.repo / fp().LISTA_FECHADA
        for caso in ("pasta", "ligacao", "executavel"):
            with self.subTest(caso):
                subprocess.run(["rm", "-rf", str(arq)], check=True)
                arq.parent.mkdir(exist_ok=True)
                if caso == "pasta":
                    arq.mkdir()
                    (arq / "x").write_text("[947]\n", encoding="utf-8")
                elif caso == "ligacao":
                    arq.symlink_to("[947]")
                else:
                    arq.write_text("[947]\n", encoding="utf-8")
                    arq.chmod(0o755)
                self.git(self.repo, "add", "-A")
                self.git(self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", caso)
                self.git(self.repo, "push", "-q", "origin", "develop")
                with self.assertRaisesRegex(fp().Recusa, "não é um arquivo comum"):
                    self.lista()

    def test_lista_que_nao_se_le_recusa_com_qualquer_ambiente(self):
        """RQ3 e RQ4 da M10.2 (A4, A5): a lista existe e o `ls-tree` ou o `cat-file` falha: Recusa, com qualquer variável no ambiente; a
        assinatura segue `lista_fechada(raiz)`, sem opção que devolva o ref local nem None."""
        self.commitar("[947]")
        modulo = fp()
        original = modulo.git_lido

        def falha(comando):
            return lambda raiz, *args: (128, "") if args[:2] == comando else original(raiz, *args)

        self.assertEqual(list(inspect.signature(modulo.lista_fechada).parameters), ["raiz"])
        for comando, motivo in ((("cat-file", "blob"), "o git cat-file não a lê"), (("ls-tree", "--full-tree"), "o git ls-tree falhou")):
            for env in ({}, {"FORGE_LISTA_LOCAL": "1", "FORGE_SEM_REDE": "1", "GIT_NO_REPLACE_OBJECTS": "0"}):
                with self.subTest(comando=comando, env=env), mock.patch.dict(os.environ, env), \
                        mock.patch.object(modulo, "git_lido", falha(comando)):
                    with self.assertRaisesRegex(modulo.Recusa, motivo):
                        modulo.lista_fechada(str(self.repo))

    def test_fora_da_forma_recusa(self):
        for texto in ('{"prs": [7]}', '[7, "8"]', "[true]", "[7,", ""):
            with self.subTest(texto):
                self.commitar(texto)
                with self.assertRaisesRegex(fp().Recusa, "fora da forma"):
                    self.lista()


# C3 da F1 parte 2 (v0481 E45.88; desenho em anexo, linha C3): `forge-check parecer agregar` grava no head do PR só o
# agregado `pareceres` do status vigente de cada exigido do próprio `forge-check` (M13.1) e imprime as linhas `Parecer:`
# (M15.1); `parecer pedido` tira o pedido da branch só dos briefs (C0-3); o `metricas` acusa o squash da develop sem as
# linhas depois da virada (M15.2, M16.1).
class Agregar(GhFalso):
    URL, publicado, registrar, em, commit = Ler.URL, Ler.publicado, Ler.registrar, Vigentes.em, Vigentes.commit
    hash_do_comentario = Vigentes.hash_do_comentario

    def setUp(self):
        super().setUp()
        self.a = self.sha
        self.b = self.commit("b")  # b: filho de a sem mudança
        (self.repo / "bin").mkdir()
        (self.repo / "bin" / "x.py").write_text("print(1)\n", encoding="utf-8")
        for args in (["add", "bin/x.py"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "código"]):
            subprocess.run(["git", *args], cwd=self.repo, env=self.env, check=True)
        self.d = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.repo, env=self.env, capture_output=True, text=True).stdout.strip()

    def agregar(self, head, lista, *publicados, exigidos=("review",), branch=BRANCH):
        """(rc, stdout, stderr) do `parecer agregar` no `head` do PR #7 (commits a e head), com `lista_fechada` devolvendo `lista`
        e `exigidos_do_pr` devolvendo `exigidos` (None: o cálculo real do `forge-check`)."""
        por_commit = {}
        for sha, s in sorted(publicados, key=lambda x: -x[1]["id"]):
            por_commit.setdefault(sha, [[]])[0].append(s)
        self.estado(por_commit=por_commit, prs=[self.estado()["prs"][0] | {"headRefOid": head}],
                    pr_view={"number": 7, "headRefName": BRANCH, "url": "https://github.com/dono/repo/pull/7",
                             "commits": [{"oid": self.a}, {"oid": head}]})
        saida, erro = io.StringIO(), io.StringIO()
        with contextlib.ExitStack() as pilha:
            pilha.enter_context(mock.patch.object(fc().modulo_do_bin("forge_pareceres"), "lista_fechada", return_value=lista))
            if exigidos is not None:
                pilha.enter_context(mock.patch.object(fc(), "exigidos_do_pr", return_value=(list(exigidos), [])))
            pilha.enter_context(contextlib.redirect_stdout(saida)), pilha.enter_context(contextlib.redirect_stderr(erro))
            rc = fc().cmd_parecer_agregar(self.repo, PEDIDO, head, "develop", branch)
        return rc, saida.getvalue(), erro.getvalue()

    def agregados(self):
        return [(s["state"], s["description"]) for s in self.estado()["statuses"] if s["context"] == "pareceres"]

    def test_dormente_nada_grava_nem_le(self):
        """Sem a lista fechada na develop do `origin`: rc 0, nenhuma linha `Parecer:` e o `gh` nem é chamado."""
        self.assertEqual(self.agregar(self.b, None, self.em(self.a, 1))[:2], (0, ""))
        self.assertEqual(self.chamadas(), [])

    def test_pr_da_lista_vale_o_arquivo_nada_grava(self):
        rc, saida, erro = self.agregar(self.b, frozenset({7}), self.em(self.a, 1))
        self.assertEqual((rc, saida, self.gravou_status()), (0, "", []))
        self.assertIn("PR da lista fechada, vale o arquivo; nada gravado", erro)

    def test_aprovado_vigente_grava_success_e_imprime_as_linhas(self):
        """M15.1: `Parecer: <contexto> <estado> <sha40> sha256 <64> <url>`, com a origem do status e o sha256 do comentário."""
        autoria(self, "forge:dev")
        rc, saida, _ = self.agregar(self.b, frozenset(), self.em(self.a, 1))
        self.assertEqual(rc, 0)
        self.assertEqual(saida, f"Parecer: parecer-review success {self.a} sha256 {self.hash_do_comentario(601)} {self.URL.format(601)}\n")
        self.assertEqual(self.agregados(), [("success", "todos os exigidos")])
        self.assertEqual(self.gravou_status(), [["api", "--hostname", "github.com", "-X", "POST", f"repos/dono/repo/statuses/{self.b}",
                                                 "--input", "-"]])  # no head do PR, não na origem; na tupla do `origin` (G2 R3)

    def test_c11_autor_do_codigo_fica_pending(self):
        """M9.3: o status do autor do código sem `parecer conferido` não vira `success` no agregado."""
        autoria(self, "forge:tech-lead")
        rc, saida, erro = self.agregar(self.b, frozenset(), self.em(self.a, 1))
        self.assertEqual((rc, saida, self.agregados()), (1, "", [("pending", "1 exigido(s) sem valer")]))
        self.assertIn("autor: o tech-lead é autor do código da branch", erro)

    def test_p1_agregado_sem_linha_ci_fica_pending(self):
        """D-A no agregado: no Forge, o review aprovado sem `- ci: <sha40> verde` não vira `success`, como no passo 1 do
        `forge-fechar`; com a linha, vira."""
        autoria(self, "forge:dev")
        (self.repo / ".claude-plugin").mkdir()
        (self.repo / ".claude-plugin" / "plugin.json").write_text('{"name": "forge"}', encoding="utf-8")
        e = PrPeloStatus.commitar(self, {"bin/forge-check": "# PARECER-LE-O-CI\n"})
        rc, saida, erro = self.agregar(e, frozenset(), self.em(e, 1))
        self.assertEqual((rc, saida, self.agregados()), (1, "", [("pending", "1 exigido(s) sem valer")]))
        self.assertIn("ci: o parecer aprovado traz a linha `- ci:", erro)
        PrPeloStatus.limpo(self)
        rc, saida, _ = self.agregar(e, frozenset(), self.em(e, 2, texto=trocar(parecer(e), "Síntese.", f"Síntese.\n- ci: {e} verde")))
        self.assertEqual((rc, self.agregados()[0]), (0, ("success", "todos os exigidos")))

    def test_m13_1_exigido_sem_status_fica_pending(self):
        """M13.1: os exigidos são os do `forge-check` (review e QA), não os que o portão publicou: só o review aprovado não basta."""
        autoria(self, "forge:dev")
        rc, saida, erro = self.agregar(self.b, frozenset(), self.em(self.a, 1), exigidos=("review", "qa"))
        self.assertEqual((rc, saida), (1, ""))
        self.assertEqual(self.agregados(), [("pending", "1 exigido(s) sem valer")])
        self.assertIn("sem o status parecer-qa", erro)

    def test_reprovado_vigente_grava_failure(self):
        rc, saida, _ = self.agregar(self.b, frozenset(), self.em(self.a, 1, state="failure", veredito="reprovado"))
        self.assertEqual((rc, saida), (1, ""))
        self.assertEqual(self.agregados(), [("failure", "reprovado: parecer-review")])

    def test_dominio_mexido_depois_da_origem_fica_pending(self):
        """M11.1 e M12.1: bin/x.py mudou em d depois do status de a; o agregado não fica success."""
        rc, _, erro = self.agregar(self.d, frozenset(), self.em(self.a, 1))
        self.assertEqual(rc, 1)
        self.assertEqual(self.agregados(), [("pending", "1 exigido(s) sem valer")])
        self.assertIn("commit: desatualizado: bin/x.py", erro)

    def test_status_que_nao_vale_fica_pending(self):
        self.assertEqual(self.agregar(self.b, frozenset(), self.em(self.a, 1, registro=False))[0], 1)
        self.assertEqual(self.agregados()[0][0], "pending")

    def test_leitura_recusada_nada_grava(self):
        self.estado(falha_em="--slurp")
        rc, saida, erro = self.agregar(self.b, frozenset(), self.em(self.a, 1))
        self.assertEqual((rc, saida, self.gravou_status()), (1, "", []))
        self.assertIn("parecer agregar: recusado:", erro)

    def test_sem_pr_aberto_recusa(self):
        """Sem o PR aberto da branch no head, nada a agregar: Recusa do `pr_aberto`, nada gravado."""
        rc, _, erro = self.agregar(self.b, frozenset(), self.em(self.a, 1), branch="melhoria/outra")
        self.assertEqual((rc, self.gravou_status()), (1, []))
        self.assertIn("recusado", erro)

    def test_branch_de_integracao_ou_head_que_nao_resolve_recusa(self):
        for head, branch in ((self.b, "develop"), ("f" * 40, BRANCH)):
            with self.subTest(head=head, branch=branch):
                self.assertEqual(self.agregar(head, frozenset(), branch=branch)[0], 1)
        self.assertEqual(self.chamadas(), [])

    def test_dependabot_exigidos_vazio_success_sem_status_de_papel(self):
        """Risco do desenho (Dependabot): com `exigidos_do_pr` vazio o agregado fica success, com a linha que diz isso."""
        rc, saida, _ = self.agregar(self.b, frozenset(), exigidos=())
        self.assertEqual((rc, saida), (0, f"Parecer: nenhum exigido em {self.b}\n"))
        self.assertEqual(self.agregados(), [("success", "todos os exigidos")])

    def test_dependabot_nao_serve_a_pr_com_codigo(self):
        """A prova: num PR que muda código (bin/x.py, head e filho de a), o `forge-check` exige parecer; sem status, pending."""
        arvore = subprocess.run(["git", "rev-parse", f"{self.d}^{{tree}}"], cwd=self.repo, env=self.env, capture_output=True,
                                text=True).stdout.strip()
        e = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit-tree", arvore, "-p", self.a, "-m", "e"],
                           cwd=self.repo, env=self.env, capture_output=True, text=True, check=True).stdout.strip()
        subprocess.run(["git", "update-ref", "refs/heads/develop", self.a], cwd=self.repo, env=self.env, check=True)
        self.assertIn("review", fc().exigidos_do_pr(self.repo, PEDIDO, e, "refs/heads/develop")[0])
        rc, saida, _ = self.agregar(e, frozenset(), exigidos=None)
        self.assertEqual((rc, saida), (1, ""))
        self.assertEqual(self.agregados()[0][0], "pending")


class PedidoDaBranch(unittest.TestCase):
    """C0-3: o pedido sai dos briefs da pasta de controle que citam a branch, nunca do parecer que se confere."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(subprocess.run, ["rm", "-rf", str(self.tmp)])
        self.repo, self.controle = self.tmp / "repo", self.tmp / "controle"
        (self.controle / "docs" / "briefs").mkdir(parents=True)
        (self.repo / "docs" / "reviews").mkdir(parents=True)
        env = sem_manutencao({"PATH": "/usr/bin:/bin", "HOME": str(self.tmp), "GIT_CONFIG_NOSYSTEM": "1"})
        subprocess.run(["git", "init", "-q", "-b", "develop"], cwd=self.repo, env=env, check=True)
        (self.repo / "docs" / "reviews" / "v8.md").write_text(f"---\ntipo: review\npedido: v8\nbranch: {BRANCH}\n---\n", encoding="utf-8")

    def brief(self, nome, pedido, etapa="codigo", branch=BRANCH):
        (self.controle / "docs" / "briefs" / nome).write_text(
            f"Agente destino: forge:tech-lead\nPedido: {pedido}\nTipo: codigo\nBranch: {branch}   Base: develop\nEtapa: {etapa}   Cobre: E1\n",
            encoding="utf-8")

    def pedido(self, branch=BRANCH):
        saida, erro = io.StringIO(), io.StringIO()
        with mock.patch.object(fc(), "RAIZES_DE_BRIEF", (self.controle,)), contextlib.redirect_stdout(saida), \
                contextlib.redirect_stderr(erro):
            rc = fc().cmd_parecer_pedido(self.repo, branch)
        return rc, saida.getvalue(), erro.getvalue()

    def test_um_pedido_nos_briefs(self):
        self.brief("v9-tech-lead-1.md", "v9")
        self.brief("v9-qa-engineer-2.md", "v9", etapa="qa")
        self.assertEqual(self.pedido()[:2], (0, "v9\n"))

    def test_so_o_parecer_da_branch_nao_vale(self):
        """O `pedido: v8` do parecer de review da branch não escolhe nada sem brief (a conferência seria tautológica)."""
        rc, saida, erro = self.pedido()
        self.assertEqual((rc, saida), (1, ""))
        self.assertIn("nenhum escolhido (C0-3)", erro)

    def test_brief_de_outra_branch_nao_conta(self):
        self.brief("v9-tech-lead-1.md", "v9", branch=BRANCH + "-2")
        self.assertEqual(self.pedido()[0], 1)

    def test_dois_pedidos_vale_o_do_codigo(self):
        self.brief("v9-tech-lead-1.md", "v9")
        self.brief("v7-security-engineer-1.md", "v7", etapa="revisao-seguranca")
        self.assertEqual(self.pedido()[:2], (0, "v9\n"))

    def test_dois_pedidos_sem_um_so_do_codigo_e_ambiguo(self):
        self.brief("v9-tech-lead-1.md", "v9")
        self.brief("v7-tech-lead-1.md", "v7")
        self.assertEqual(self.pedido()[:2], (1, ""))


class SquashSemParecer(unittest.TestCase):
    """M15.2 e M16.1: o `metricas` acusa o commit da develop depois da virada sem `Parecer:` no bloco final da mensagem."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(subprocess.run, ["rm", "-rf", str(self.tmp)])
        self.env = sem_manutencao({"PATH": "/usr/bin:/bin", "HOME": str(self.tmp), "GIT_CONFIG_NOSYSTEM": "1"})
        self.git("init", "-q", "-b", "develop")
        self.antes = self.commitar("feat: antes da virada")

    def git(self, *args):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=self.tmp, env=self.env,
                              capture_output=True, text=True, check=True).stdout.strip()

    def commitar(self, mensagem, arquivo=None):
        if arquivo:
            (self.tmp / arquivo).parent.mkdir(parents=True, exist_ok=True)
            (self.tmp / arquivo).write_text("[]\n", encoding="utf-8")
            self.git("add", arquivo)
        self.git("commit", "-q", "--allow-empty", "-m", mensagem)
        return self.git("rev-parse", "HEAD")

    def sem(self):
        return fc().squashes_sem_parecer(self.tmp, "develop")

    def test_antes_da_virada_nada(self):
        self.assertEqual(self.sem(), [])

    def test_depois_da_virada_so_o_bloco_final_vale(self):
        self.commitar("feat(ci): a virada (#1)", fc().modulo_do_bin("forge_pareceres").LISTA_FECHADA)
        linha = f"Parecer: parecer-review success {'a' * 40} sha256 {'b' * 64} https://github.com/o/r/pull/2#issuecomment-9"
        bom = self.commitar(f"feat: com as linhas (#2)\n\ncorpo do PR\n\n{linha}")
        meio = self.commitar(f"feat: linha no meio (#3)\n\n{linha}\n\nresto do corpo")
        nenhum = self.commitar("feat: sem as linhas (#4)\n\ncorpo")
        dependabot = self.commitar(f"build: dependabot (#5)\n\nParecer: nenhum exigido em {'c' * 40}")
        self.assertEqual(self.sem(), [nenhum, meio])
        self.assertNotIn(bom, self.sem()), self.assertNotIn(dependabot, self.sem())

    def test_m16_1_so_a_forma_exata_vale(self):
        """Segurança A2 (T16): fora da forma do M15.1 no bloco final (a linha solta do corpo do autor), o squash é acusado."""
        self.commitar("feat(ci): a virada (#1)", fc().modulo_do_bin("forge_pareceres").LISTA_FECHADA)
        boa = f"Parecer: parecer-review success {'a' * 40} sha256 {'b' * 64} https://github.com/o/r/pull/2#issuecomment-9"
        for forjada in ("Parecer: review aprovado https://x origem " + "a" * 40, trocar(boa, "success", "failure"),
                        trocar(boa, "parecer-review", "parecer-outro"), trocar(boa, "b" * 64, "b" * 12),
                        trocar(boa, "#issuecomment-9", "#x"), boa + " resto", "Parecer: nenhum exigido em abc"):
            with self.subTest(forjada=forjada):
                self.assertIn(self.commitar(f"feat: forjada (#6)\n\n{forjada}"), self.sem())

    def test_develop_ausente_nada_e_git_que_falha_none(self):
        self.assertEqual(fc().squashes_sem_parecer(self.tmp, "origin/develop"), [])
        self.commitar("feat(ci): a virada (#1)", fc().modulo_do_bin("forge_pareceres").LISTA_FECHADA)
        for respostas in ([(128, "")], [(0, "x"), (128, "")]):  # o git que falha na busca da virada ou na leitura dos commits
            with self.subTest(respostas=respostas), mock.patch.object(fc(), "sha_do_commit", return_value="x"), \
                    mock.patch.object(fc(), "git", side_effect=respostas):
                self.assertIsNone(fc().squashes_sem_parecer(self.tmp, "develop"))

    def test_metricas_avisa_no_stderr(self):
        self.commitar("feat(ci): a virada (#1)", fc().modulo_do_bin("forge_pareceres").LISTA_FECHADA)
        nenhum = self.commitar("feat: sem as linhas (#4)")
        erro = io.StringIO()
        with contextlib.redirect_stderr(erro):
            fc().aviso_de_squash_sem_parecer(self.tmp, "develop")
        self.assertIn(f"1 commit(s) de \"develop\" depois da virada sem linha `Parecer:` no bloco final (M15.2, M16.1): {nenhum[:7]}",
                      erro.getvalue())

    def test_aviso_da_leitura_que_falha_e_silencio_sem_squash(self):
        for sem, esperado in ((None, "não li os commits de \"develop\" depois da virada (git)"), ([], "")):
            with self.subTest(sem=sem):
                erro = io.StringIO()
                with mock.patch.object(fc(), "squashes_sem_parecer", return_value=sem), contextlib.redirect_stderr(erro):
                    fc().aviso_de_squash_sem_parecer(self.tmp, "develop")
                self.assertIn(esperado, erro.getvalue()) if esperado else self.assertEqual(erro.getvalue(), "")

    def test_o_subcomando_metricas_chama_o_aviso_e_os_outros_nao(self):
        modulo = mock.Mock(executar=mock.Mock(return_value=0))
        for cmd, chamadas in (("metricas", [mock.call(self.tmp, "develop")]), ("regras", [])):
            with self.subTest(cmd=cmd), mock.patch.object(fc(), "governanca", return_value=modulo), \
                    mock.patch.object(fc(), "guarda_de_versao", return_value=None), \
                    mock.patch.object(fc(), "aviso_de_squash_sem_parecer") as aviso:
                a = mock.Mock(cmd=cmd, raiz_pedidos=None, develop="develop")
                self.assertEqual(fc().executar(a, self.tmp), 0)
                self.assertEqual(aviso.call_args_list, chamadas)

    def test_os_subcomandos_agregar_e_pedido_chegam_a_funcao(self):
        for acao, funcao, args in (("agregar", "cmd_parecer_agregar", (PEDIDO, "HEAD", "develop", BRANCH)),
                                   ("pedido", "cmd_parecer_pedido", (BRANCH,))):
            with self.subTest(acao=acao), mock.patch.object(fc(), "guarda_de_versao", return_value=None), \
                    mock.patch.object(fc(), funcao, return_value=7) as chamada:
                a = mock.Mock(cmd="parecer", acao=acao, pedido=PEDIDO, ref="HEAD", base="develop", branch=BRANCH)
                self.assertEqual(fc().executar(a, self.tmp), 7)
                chamada.assert_called_once_with(self.tmp, *args)


if __name__ == "__main__":
    unittest.main()
