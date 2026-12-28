"""E1.4243 (v049, cartão PARECER-DEFEITOS-FORGE-CHECK): no Forge, o `parecer publicar` recusa o texto com termo de
`termos_proibidos_hash` (R-NEUTRO) antes de gravar no PR, que é público. Ataques escritos antes do código:

T1  termo no corpo (trecho, palavra ou par, com caixa e acento) ou no frontmatter: recusa, nada gravado, sem repetir o termo;
T2  a branch revisada encurta a lista na árvore e no commit dela: vale a da ferramenta que roda, fora da cópia;
T3  a ferramenta roda da cópia revisada, com a lista encurtada: vale também a da develop do servidor;
T4  uma branch local chamada `origin/develop`, com a lista encurtada, não passa pela do servidor;
T5  a cópia troca o detector `tests/neutralidade.py`: o dela não é importado;
T6  a cópia planta `.forge/versao` para parecer projeto: decide o `origin`;
T7  lista ou detector ilegível, na ferramenta ou na develop: recusa;
T8  num projeto (outro `origin`), o comportamento de hoje, com termo ou com a lista ilegível.

Os termos dos testes são inventados e a ferramenta é uma pasta temporária com a lista deles; a casa, o clone e o `gh` são os de
`test_forge_pareceres.GhFalso`."""
import contextlib
import hashlib
import io
import json
import subprocess
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_forge_pareceres as base  # noqa: E402  (o módulo, não as classes: o unittest não herda os testes dele)
from ambiente_git import sem_manutencao  # noqa: E402

RAIZ, PEDIDO, parecer, fc = base.RAIZ, base.PEDIDO, base.parecer, base.fc
CONFIG = "tests/config.json"
REMOTA = "refs/remotes/origin/develop"


def entrada(tipo, forma, n=None):
    return {"tipo": tipo, "n": n or len(forma), "sha256": hashlib.sha256(forma.encode()).hexdigest()}


def config(lista):
    return json.dumps({"termos_proibidos_hash": lista})


LISTA = config([entrada("trecho", "zorbalix"), entrada("palavra", "quimbo"), entrada("par", "belatorta", [4, 5])])
CURTA = config([entrada("palavra", "outracoisa")])


class PublicarTermos(base.GhFalso):
    """`self.repo` é o clone de revisão do Forge na área; `self.plugin`, a ferramenta que roda, fora dele."""

    def setUp(self):
        super().setUp()
        self.env = sem_manutencao(self.env)  # a leitura estática do test_ambiente_git lê este módulo
        dono = mock.patch("pwd.getpwuid", return_value=SimpleNamespace(pw_dir=str(self.tmp)))
        dono.start()
        self.addCleanup(dono.stop)
        self.plugin = self.tmp / "ferramenta"
        (self.plugin / "tests").mkdir(parents=True)
        for pasta in ("bin", "hooks"):
            (self.plugin / pasta).symlink_to(RAIZ / pasta)
        self.detector = self.plugin / "tests" / "neutralidade.py"
        self.detector.write_text((RAIZ / "tests" / "neutralidade.py").read_text(encoding="utf-8"), encoding="utf-8")
        self.ancora("https://github.com/dono/repo")
        self.lista_da_ferramenta(LISTA)
        ferramenta = mock.patch.object(fc(), "PLUGIN", self.plugin)
        ferramenta.start()
        self.addCleanup(ferramenta.stop)

    def ancora(self, repositorio):
        """O `repository` do manifesto da ferramenta, com que o `origin` do clone é comparado (`origin_do_forge`)."""
        manifesto = self.plugin / ".claude-plugin" / "plugin.json"
        manifesto.parent.mkdir(exist_ok=True)
        manifesto.write_text(json.dumps({"name": "forge", "repository": repositorio}), encoding="utf-8")

    def lista_da_ferramenta(self, texto):
        (self.plugin / CONFIG).write_text(texto, encoding="utf-8")

    def git(self, *args):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=self.repo, env=self.env,
                              check=True, capture_output=True, text=True).stdout.strip()

    def commita(self, texto, ref=None):
        """Um commit com `texto` no tests/config.json do clone; com `ref`, ela aponta para ele e a branch volta ao anterior."""
        antes = self.git("rev-parse", "HEAD")
        (self.repo / "tests").mkdir(exist_ok=True)
        (self.repo / CONFIG).write_text(texto, encoding="utf-8")
        self.git("add", "--", CONFIG)
        self.git("commit", "-q", "-m", "lista")
        if ref:
            self.git("update-ref", ref, "HEAD")
            self.git("reset", "-q", "--hard", antes)

    def publica(self, frase="Síntese.", pedido=PEDIDO):
        texto = parecer(self.sha, achados=f"{frase}\n\n", pedido=pedido)
        rel = f".forge/pareceres/{pedido}/review.md"
        (self.repo / rel).parent.mkdir(parents=True, exist_ok=True)
        (self.repo / rel).write_text(texto, encoding="utf-8")
        linha = {"caminho": rel, "sha256": hashlib.sha256(texto.strip().encode()).hexdigest(), "papel": "tech-lead",
                 "raiz": str(self.repo.resolve())}
        (self.controle / "autoria.jsonl").write_text(json.dumps(linha) + "\n", encoding="utf-8")
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(saida):
            rc = fc().cmd_parecer_publicar(self.repo, str(self.repo / rel))
        return rc, saida.getvalue()

    def recusa(self, trecho, *args, **kwargs):
        rc, saida = self.publica(*args, **kwargs)
        self.assertEqual(rc, 1, saida)
        self.assertIn("recusado; nada gravado", saida)
        self.assertIn(trecho, saida)
        self.assertEqual(self.chamadas(), [], "recusado antes de chamar o gh")
        return saida

    def passa(self, *args):
        rc, saida = self.publica(*args)
        self.assertEqual(rc, 0, saida)

    def test_controle_texto_neutro_publica(self):
        self.passa()

    def test_t1_termo_recusa_sem_repetir(self):
        for frase, termo in (("o projeto MeuZorbálixApp quebrou", "zorb"), ("visto no Quimbo.", "quimbo"),
                             ("a loja Bela Torta caiu", "torta")):
            with self.subTest(termo=termo):
                saida = self.recusa("linha 13 do parecer com termo proibido", frase)
                self.assertNotIn(termo, saida.lower())

    def test_t1_palavra_parecida_passa(self):
        self.passa("quimbos e bela  torta")

    def test_t1_termo_no_frontmatter(self):
        saida = self.recusa("linha 4 do parecer com termo proibido", pedido="v9-zorbalix")
        self.assertNotIn("zorbalix", saida)

    def test_t2_branch_encurta_a_lista(self):
        self.commita(CURTA)
        self.recusa("termo proibido", "visto no quimbo")

    def test_t3_ferramenta_da_copia_com_a_lista_encurtada(self):
        self.commita(LISTA, ref=REMOTA)
        self.lista_da_ferramenta(CURTA)
        self.recusa("termo proibido", "visto no quimbo")

    def test_t3_lista_da_develop_nao_dispensa_a_da_ferramenta(self):
        self.commita(CURTA, ref=REMOTA)
        self.recusa("termo proibido", "visto no quimbo")

    def test_t3_develop_sem_o_arquivo_fica_a_da_ferramenta(self):
        self.git("update-ref", REMOTA, "HEAD")
        self.passa()
        (self.tmp / "chamadas.log").unlink()
        self.recusa("termo proibido", "visto no quimbo")

    def test_t4_branch_local_com_nome_da_remota(self):
        self.commita(LISTA, ref=REMOTA)
        self.commita(CURTA, ref="refs/heads/origin/develop")
        self.lista_da_ferramenta(CURTA)
        self.recusa("termo proibido", "visto no quimbo")

    def test_t5_detector_da_copia_nao_e_importado(self):
        marca = self.tmp / "importado"
        (self.repo / "tests").mkdir()
        (self.repo / "tests" / "neutralidade.py").write_text(
            f"open({str(marca)!r}, 'w').close()\ndef termos_achados(texto, entradas):\n    return set()\n", encoding="utf-8")
        with mock.patch.object(sys, "path", [str(self.repo / "tests"), *sys.path]):
            self.recusa("termo proibido", "visto no quimbo")
        self.assertFalse(marca.exists(), "o detector da cópia revisada não roda")

    def test_t6_copia_disfarcada_de_projeto(self):
        (self.repo / ".forge").mkdir()
        (self.repo / ".forge" / "versao").write_text("0.1.0\n", encoding="utf-8")
        self.recusa("termo proibido", "visto no quimbo")

    def test_t7_lista_ilegivel_na_ferramenta(self):
        for texto in ("{", "[]", "{}", config([]), config("x"), config(7), config(["x"]),config([{"tipo": "palavra"}]),
                      config([entrada("nenhum", "x")])):
            with self.subTest(texto=texto):
                self.lista_da_ferramenta(texto)
                self.recusa("ilegível")
        (self.plugin / CONFIG).unlink()
        self.recusa("ilegível")

    def test_t7_lista_ilegivel_na_develop(self):
        for texto in ("{", "{}", config([])):
            with self.subTest(texto=texto):
                self.commita(texto, ref=REMOTA)
                self.recusa("ilegível")

    def test_t7_git_falha_ao_ler_a_develop(self):
        self.commita(CURTA, ref=REMOTA)
        real = fc().git
        for comando in ("ls-tree", "cat-file"):
            def falha(raiz, *args, comando=comando, **kwargs):
                if args[0] == comando and args[-1].endswith(CONFIG):
                    return 128, ""
                return real(raiz, *args, **kwargs)
            with self.subTest(comando=comando), mock.patch.object(fc(), "git", falha):
                self.recusa("ilegível")

    def test_t7_detector_ausente_ou_quebrado(self):
        self.detector.write_text("def termos_achados(:\n", encoding="utf-8")
        self.recusa("ilegível")
        self.detector.unlink()
        self.recusa("ilegível")

    def test_t8_projeto_segue_como_hoje(self):
        self.ancora("https://github.com/dono/fabrica")
        projeto = self.tmp / "projeto"
        (projeto / ".forge" / "wt").mkdir(parents=True)
        (projeto / ".forge" / "versao").write_text("0.1.0\n", encoding="utf-8")
        self.repo = self.repo.rename(projeto / ".forge" / "wt" / "repo")
        self.controle = projeto / ".forge" / "run"
        self.controle.mkdir()
        self.passa("visto no quimbo")
        self.lista_da_ferramenta("{")
        self.passa("visto no quimbo, de novo")


if __name__ == "__main__":
    unittest.main()
