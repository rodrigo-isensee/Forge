"""PR-3a do CATRACA-APROVADO-FORJADO-SEM-AUTORIA (v049, E1.1539; desenho em docs/arquitetura/catraca-aprovado-forjado.md, seção B1):
o `parecer publicar` aceita o `commit:` X ancestral do head H do PR quando todo commit de X..H é só de parecer (sem merge, só a raiz
das pastas de parecer, fora os aceites), e grava o status e o agregado em X. A leitura (`ler`, `vigentes`, `agregar`) segue exigindo
o head igual. Sem rede: o `gh` falso de test_forge_pareceres.py, um `git` falso no PATH só para o `fetch` (recusa ou traz de uma
cópia local) e repositório e HOME temporários (AR-4). P1 a P8 e L1 são os IDs da tabela de ataques da seção B1."""
import contextlib
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_forge_pareceres as base  # noqa: E402  (o módulo, não as classes: o unittest não herda os testes dele)
from ambiente_git import sem_manutencao  # noqa: E402

BRANCH, PEDIDO, parecer, fp, fc = base.BRANCH, base.PEDIDO, base.parecer, base.fp, base.fc

# O `git` do PATH dos testes: só o `fetch` é desviado (falha, ou traz da cópia local no lugar do `origin`, que é uma URL do GitHub);
# o resto segue para o git de verdade. Cada `fetch` fica no log, para provar que o publicar buscou o head ausente.
GIT_FALSO = r'''
import json, os, sys
d = os.environ["GH_FALSO"]
a = sys.argv[1:]
if "fetch" in a:
    cfg = json.load(open(os.path.join(d, "fetch.json")))
    open(os.path.join(d, "fetch.log"), "a").write(json.dumps(a[a.index("fetch"):]) + "\n")
    if cfg["modo"] == "falha":
        sys.stderr.write("fatal: sem rede\n"); sys.exit(128)
    a = [cfg["de"] if x == "origin" else x for x in a]
os.execv(sys.argv[0] + ".real", [sys.argv[0] + ".real", *a])
'''


class Ancestral(base.GhFalso):
    """A cópia com a branch do PR: a base, o commit X revisado (código do autor) e o `gh` falso com o PR #7 no head H. Os testes
    põem commits depois de X com `commita` e apontam o head do PR com `head`."""

    def setUp(self):
        super().setUp()
        self.env = sem_manutencao(self.env)  # o da base já vem dele; a leitura estática do test_ambiente_git lê o módulo
        self.base = self.sha
        self.git("switch", "-q", "-c", BRANCH)
        self.x = self.commita({"src/codigo.py": "x = 1\n"})
        real = shutil.which("git", path="/usr/bin:/bin")
        git = self.bin / "git"
        shutil.copy(real, f"{git}.real")
        git.write_text(f"#!{sys.executable} -I\n{GIT_FALSO}", encoding="utf-8")
        git.chmod(0o755)
        self.fetch(modo="falha")
        self.head(self.x)

    def git(self, *args, cwd=None):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=cwd or self.repo, env=self.env,
                              check=True, capture_output=True, text=True).stdout.strip()

    def commita(self, arquivos, remover=(), cwd=None):
        cwd = cwd or self.repo
        for nome, texto in arquivos.items():
            (cwd / nome).parent.mkdir(parents=True, exist_ok=True)
            (cwd / nome).write_text(texto, encoding="utf-8")
        for nome in remover:
            self.git("rm", "-q", nome, cwd=cwd)
        self.git("add", "-A", "--", *arquivos, cwd=cwd)
        self.git("commit", "-q", "--allow-empty", "-m", f"c{len(arquivos)}", cwd=cwd)
        return self.git("rev-parse", "HEAD", cwd=cwd)

    def head(self, sha):
        """O PR #7 passa a ter `sha` no head."""
        self.estado(prs=[self.estado()["prs"][0] | {"headRefOid": sha}])

    def fetch(self, modo, de=None):
        (self.tmp / "fetch.json").write_text(json.dumps({"modo": modo, "de": str(de)}), encoding="utf-8")

    def buscou(self):
        log = self.tmp / "fetch.log"
        return [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines()] if log.exists() else []

    def grava(self, commit, tipo="review"):
        arq = self.repo / ".forge" / "pareceres" / PEDIDO / f"{tipo}.md"
        arq.parent.mkdir(parents=True, exist_ok=True)
        texto = parecer(commit, tipo=tipo)
        arq.write_text(texto, encoding="utf-8")
        run = self.repo / ".forge" / "run"
        run.mkdir(parents=True, exist_ok=True)
        registro = {"caminho": f".forge/pareceres/{PEDIDO}/{tipo}.md", "sha256": hashlib.sha256(texto.strip().encode()).hexdigest(),
                    "papel": "tech-lead"}
        with open(run / "autoria.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(registro) + "\n")
        return arq

    def publica(self, commit=None):
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(io.StringIO()):
            rc = fc().cmd_parecer_publicar(self.repo, str(self.grava(commit or self.x)))
        return rc, saida.getvalue()

    def nada_gravado(self):
        """Nem comentário, nem status, nem a linha do registro da pasta de controle (AR-2: a recusa não deixa meia gravação)."""
        posts = [c for c in self.chamadas() if "POST" in c]
        self.assertEqual(posts, [], "o publicar recusado não grava no PR")
        self.assertEqual(self.gravou_status(), [])
        self.assertEqual(sorted(p.name for p in self.controle.iterdir()), [], "nem o registro da publicação")

    def recusa(self, ruim=None, trecho="só de parecer"):
        """A publicação em X recusa, diz qual commit do intervalo não é só de parecer (`ruim`) e nada fica gravado."""
        rc, saida = self.publica()
        self.assertEqual(rc, 1, saida)
        self.assertIn("recusado", saida)
        if ruim:
            self.assertIn(ruim[:7], saida, "a mensagem aponta o commit do intervalo que não é só de parecer")
            self.assertIn(trecho, saida)
        self.nada_gravado()
        return saida


class Publicar(Ancestral):
    def test_publicar_depois_de_dois_pareceres_paralelos_passa(self):  # L1
        """CA do B1: review e segurança revisaram o mesmo X e commitaram; o terceiro portão publica em X. O status e o agregado vão
        para o commit X (o código revisado), nunca para o head; o registro leva X."""
        self.commita({"docs/qa/v9.md": "# qa\n"})
        h = self.commita({"docs/security/v9.md": "# seg\n"})
        self.head(h)
        rc, saida = self.publica()
        self.assertEqual(rc, 0, saida)
        self.assertIn(f"parecer publicado: parecer-review aprovado {self.x[:7]}", saida)
        gravados = [c for c in self.gravou_status()]
        self.assertGreaterEqual(len(gravados), 3, "agregado pending, status do contexto e agregado recalculado")
        for c in gravados:
            alvo = next(x for x in c if "/statuses/" in x)
            self.assertTrue(alvo.endswith(f"/statuses/{self.x}"), f"status fora do commit revisado: {alvo}")
        self.assertEqual({s["context"] for s in self.estado()["statuses"]}, {fp().CONTEXTOS["review"], fp().AGREGADO})
        registro = [json.loads(x) for x in (self.controle / fp().REGISTRO).read_text(encoding="utf-8").splitlines()]
        self.assertEqual([r["sha"] for r in registro], [self.x])

    def test_publicar_codigo_depois_do_commit_recusa(self):  # P1
        """O autor commita código depois de X, entre dois pareceres: o publicar recusa e aponta o commit de código."""
        self.commita({"docs/qa/v9.md": "# qa\n"})
        ruim = self.commita({"src/codigo.py": "x = 2\n"})
        h = self.commita({"docs/security/v9.md": "# seg\n"})
        self.head(h)
        self.recusa(ruim)

    def test_publicar_commit_misto_recusa(self):  # P2
        """Um commit com parecer na raiz da pasta e código junto: todos os nomes do commit são conferidos."""
        ruim = self.commita({"docs/reviews/v9.md": "# r\n", "src/outro.py": "y = 1\n"})
        self.head(ruim)
        self.recusa(ruim)

    def test_publicar_merge_depois_recusa(self):  # P3
        """Um merge em X..H (a develop, ou outra branch, entra no PR): recusa, mesmo quando o outro lado é só de parecer."""
        self.git("switch", "-q", "-c", "lateral", self.base)
        self.commita({"docs/qa/v9.md": "# qa\n"})
        self.git("switch", "-q", BRANCH)
        self.git("merge", "-q", "--no-ff", "-m", "merge", "lateral")
        merge = self.git("rev-parse", "HEAD")
        self.head(merge)
        self.recusa(merge)
        self.git("reset", "-q", "--hard", self.x)  # o merge que traz código da develop
        self.git("switch", "-q", "-c", "develop-nova", self.base)
        self.commita({"src/da_develop.py": "z = 1\n"})
        self.git("switch", "-q", BRANCH)
        self.git("merge", "-q", "--no-ff", "-m", "merge da develop", "develop-nova")
        merge = self.git("rev-parse", "HEAD")
        self.head(merge)
        self.recusa(merge)

    def test_publicar_aceite_ou_subpasta_depois_recusa(self):  # P4
        """Aceite forjado em `docs/security/aceites/`, ou arquivo em subpasta de pasta de parecer: só a raiz vale."""
        for nome in ("docs/security/aceites/v9.md", "docs/security/ameacas/v9.md", "docs/reviews/sub/v9.md", "docs/qa/bugs/v9.md"):
            with self.subTest(nome):
                self.git("reset", "-q", "--hard", self.x)
                ruim = self.commita({nome: "# forjado\n"})
                self.head(ruim)
                self.recusa(ruim)

    def test_publicar_renomeacao_para_pasta_de_parecer_recusa(self):  # P5
        """`git mv` do código revisado para `docs/reviews/`: o diff mostra o caminho de origem removido, que não é de parecer."""
        (self.repo / "docs" / "reviews").mkdir(parents=True)
        self.git("mv", "src/codigo.py", "docs/reviews/v9.md")
        self.git("commit", "-q", "-m", "renomeia")
        ruim = self.git("rev-parse", "HEAD")
        self.head(ruim)
        self.recusa(ruim)

    def test_publicar_commit_fora_da_historia_recusa(self):  # P6
        """X fora da história do head (força de envio da branch): recusa. E o head antes de X (intervalo vazio com X diferente de H)."""
        self.git("tag", "velho", self.x)
        self.git("reset", "-q", "--hard", self.base)
        h = self.commita({"docs/qa/v9.md": "# qa\n"})
        self.head(h)
        saida = self.recusa()
        self.assertIn(self.x[:7], saida)
        self.git("reset", "-q", "--hard", "velho")  # o head do PR recuado para a base: X é filho dele, não ancestral
        self.head(self.base)
        saida = self.recusa()
        self.assertIn(self.x[:7], saida)

    def test_publicar_head_ausente_sem_rede_recusa(self):  # P7
        """O head do PR não está na cópia e o `fetch origin <branch>` falha: falha fechada (AR-2), nada gravado."""
        h = "ab" * 20
        self.head(h)
        saida = self.recusa()
        self.assertIn(h[:7], saida)
        self.assertTrue(self.buscou(), "tentou buscar o head ausente")
        self.assertIn("origin", self.buscou()[0])
        self.assertIn(BRANCH, self.buscou()[0])

    def test_publicar_head_ausente_busca_o_head_e_passa(self):
        """O head existe só na cópia de outro portão: o publicar busca (`git fetch origin <branch>`) e, com o head só de parecer
        depois de X, publica em X; sem a busca, o head seguia ausente."""
        outro = self.tmp / "outro"
        self.git("clone", "-q", str(self.repo), str(outro))
        self.git("switch", "-q", BRANCH, cwd=outro)
        h = self.commita({"docs/qa/v9.md": "# qa\n"}, cwd=outro)
        self.assertNotEqual(subprocess.run(["git", "cat-file", "-e", f"{h}^{{commit}}"], cwd=self.repo, env=self.env,
                                                  capture_output=True).returncode, 0)
        self.fetch(modo="traz", de=outro)
        self.head(h)
        rc, saida = self.publica()
        self.assertEqual(rc, 0, saida)
        self.assertEqual(self.buscou(), [["fetch", "-q", "--end-of-options", "origin", BRANCH]], "a branch nunca vira opção do fetch")
        self.assertTrue(all(next(x for x in c if "/statuses/" in x).endswith(f"/statuses/{self.x}") for c in self.gravou_status()))

    def test_branch_fora_da_forma_recusa_sem_buscar(self):
        """A1 da segurança do PR 1412: o `branch:` é texto do parecer e vai ao argv do `fetch`; com hífen inicial (viraria opção,
        `--upload-pack=`), `refs/` ou fora do `check-ref-format`, recusa antes de buscar. A branch de trabalho de projeto busca."""
        h = "ab" * 20
        for ruim in ("--upload-pack=touch pwn;git-upload-pack", "-q", "refs/heads/x", "a..b", ""):
            with self.subTest(ruim), self.assertRaisesRegex(fp().Recusa, "não é nome de branch de trabalho"):
                fc().aceito_no_publicar(str(self.repo), fp(), self.x, ruim)(h)
        self.assertEqual(self.buscou(), [], "nada buscado com a branch fora da forma")
        with self.assertRaisesRegex(fp().Recusa, "não é o head do PR"):
            fc().aceito_no_publicar(str(self.repo), fp(), self.x, "feature/x")(h)
        self.assertEqual(self.buscou(), [["fetch", "-q", "--end-of-options", "origin", "feature/x"]])



class Leitura(Ancestral):
    """P8: só o `publicar` aceita o intervalo; quem lê continua exigindo o head igual (o status vale para o head que se lê)."""

    def setUp(self):
        super().setUp()
        self.commita({"docs/qa/v9.md": "# qa\n"})
        self.h = self.commita({"docs/security/v9.md": "# seg\n"})
        self.head(self.h)
        url = self.estado()["prs"][0]["url"]
        self.estado(pr_view={"number": 7, "headRefName": BRANCH, "url": url, "commits": [{"oid": self.x}, {"oid": self.h}]})

    def test_leitura_segue_exigindo_head_igual(self):  # P8
        raiz, Recusa = str(self.repo), fp().Recusa
        for nome, chama in (("ler", lambda: fp().ler(raiz, BRANCH, self.x, PEDIDO)),
                            ("vigentes", lambda: fp().vigentes(raiz, 7, self.x, PEDIDO))):
            with self.subTest(nome), self.assertRaisesRegex(Recusa, "não é o head do PR"):
                chama()
        modulo, erro = fc().modulo_do_bin("forge_pareceres"), io.StringIO()
        with mock.patch.object(modulo, "lista_fechada", return_value=frozenset()), contextlib.redirect_stderr(erro), \
                contextlib.redirect_stdout(io.StringIO()):
            rc = fc().cmd_parecer_agregar(self.repo, PEDIDO, self.x, "develop", BRANCH)
        self.assertEqual(rc, 1, erro.getvalue())
        self.assertIn("não é o head do PR", erro.getvalue())
        self.nada_gravado()

    def test_pr_aberto_aceito_decide_o_head_diferente(self):
        """O mecanismo: `pr_aberto(..., aceito=)` passa o head diferente só se `aceito(head)` for verdadeiro; as outras guardas
        (PR de outro repositório) seguem valendo com ele."""
        raiz, vistos = str(self.repo), []
        with self.assertRaisesRegex(fp().Recusa, "não é o head do PR"):
            fp().pr_aberto(raiz, BRANCH, self.x)
        with self.assertRaisesRegex(fp().Recusa, "não é o head do PR"):
            fp().pr_aberto(raiz, BRANCH, self.x, aceito=lambda h: vistos.append(h) and False)
        self.assertEqual(vistos, [self.h], "o aceito recebe o head do PR")
        self.assertEqual(fp().pr_aberto(raiz, BRANCH, self.x, aceito=lambda h: True)["number"], 7)
        self.estado(prs=[self.estado()["prs"][0] | {"isCrossRepository": True}])
        with self.assertRaisesRegex(fp().Recusa, "outro repositório"):
            fp().pr_aberto(raiz, BRANCH, self.x, aceito=lambda h: True)


if __name__ == "__main__":
    unittest.main()
