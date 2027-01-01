"""v052 E900.1551 (cartão ENTREGA-MODELO-DE-AMEACAS-COMO-PARECER): uma lista só do que é parecer, a do `forge_pareceres`. O `forge-check`
a lê; o hook `conformidade` guarda uma cópia (carregar o módulo custa passos em toda decisão), e aqui ela falha se divergir.

A diferença de propósito fica escrita: o hook soma a UX (só se grava pelo Write), `.forge/pareceres/` (a autoria do parecer a publicar)
e os aceites (entrada da política, do usuário). A conferência da entrega está em test_conferencia_dois_pedidos."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_selo_e_entrega as base  # noqa: E402
from ambiente_git import sem_git_herdado, sem_manutencao  # noqa: E402

HOOKS = Path(__file__).resolve().parent.parent / "hooks"
if str(HOOKS) not in sys.path:
    sys.path.insert(0, str(HOOKS))
import conformidade  # noqa: E402

fc = base.fc
lista = fc.modulo_do_bin("forge_pareceres")
PARECER = "---\ntipo: revisao-seguranca\nparecer: aprovado\n---\n# parecer\n"
SAO_PARECER = ("docs/reviews/v1.md", "docs/qa/v1.md", "docs/security/v1.md", "docs/devops/v1.md")
NAO_SAO = {"outra pasta": "docs/notas/v1.md", "ux": "docs/ux/v1.md", "ameacas/": "docs/security/ameacas/v1.md",
           "aceites/": "docs/security/aceites/v1.md", "nome parecido": "docs/security/ameacas-v1/v1.md",
           "nome parecido da pasta": "docs/reviews2/v1.md", "outra caixa": "docs/security/Ameacas/v1.md",
           "outra caixa da pasta": "docs/Reviews/v1.md", "modelo": "docs/reviews/_modelo.md"}


class AsCopiasSaoIguais(unittest.TestCase):
    """Pasta que entra ou sai da lista do `forge_pareceres` falha aqui até as cópias a seguirem."""

    def setUp(self):
        self.pastas = set(lista.PASTAS_DE_PARECER)
        self.assertGreaterEqual(len(self.pastas), 4)

    def test_mapa_por_tipo_do_forge_check(self):
        self.assertEqual({p + "/" for p in fc.PASTAS_DE_PARECER}, self.pastas)
        self.assertLessEqual(set(fc.PASTAS_DOS_PARECERES), self.pastas)
        self.assertLessEqual(set(fc.ACEITES_DO_USUARIO), set(lista.PASTAS_SEM_PARECER))

    def test_hook_conformidade(self):
        self.assertEqual({f"docs/{p}/" for p in conformidade.PASTAS_DE_ITEM}, self.pastas)
        self.assertEqual({f"docs/{p}/" for p in conformidade.PASTAS_DE_PARECER}, self.pastas | {"docs/ux/"})
        self.assertEqual({"/".join(p) + "/" for p in conformidade.PASTAS_DE_AUTORIA}, self.pastas | {".forge/pareceres/"})
        self.assertEqual(set(conformidade.CAMINHOS_DE_PARECER), self.pastas | {"docs/security/aceites/"})

    def test_texto_da_linha_no_hook(self):
        for pasta in self.pastas:
            with self.subTest(pasta=pasta):
                self.assertTrue(conformidade.PARECER_NO_TEXTO.search(f"d={pasta}; echo x"))
        self.assertIsNone(conformidade.PARECER_NO_TEXTO.search("d=docs/ux/; echo x"))


class OMesmoVeredito(unittest.TestCase):
    """Num repositório temporário, o arquivo acrescentado depois do commit remoto é parecer ou não para os dois."""

    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.raiz = Path(os.path.realpath(t.name))
        self.env = sem_manutencao(sem_git_herdado(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull))
        self.git("init", "-q", "-b", "develop")
        self.git("commit", "-q", "--allow-empty", "-m", "base")
        self.base = self.git("rev-parse", "HEAD")

    def git(self, *args):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=self.raiz, env=self.env, check=True,
                              capture_output=True, text=True).stdout.strip()

    def na_entrega(self, nome, modo="100644", texto=PARECER):
        """O `forge-check` aceita como parecer o `nome` acrescentado sobre a base."""
        (self.raiz / "solto").write_text(texto, encoding="utf-8")
        blob = self.git("hash-object", "-w", "solto")
        self.git("read-tree", self.base)
        self.git("update-index", "--add", "--cacheinfo", f"{modo},{blob},{nome}")
        head = self.git("commit-tree", self.git("write-tree"), "-p", self.base, "-m", "x")
        return fc.so_pareceres_a_frente(self.raiz, self.base, head) == (None, 1)

    def no_hook(self, nome):
        """O hook trata o `nome` como parecer de item (com a lista fechada na develop, que acorda a recusa)."""
        guarda = conformidade.Guarda(mock.Mock(raiz=self.raiz), conformidade.politica(), "dev")
        with mock.patch.object(guarda, "lista_fechada", return_value=True):
            return guarda.parecer_de_item(self.raiz / nome) is not None

    def test_autoria_registrada_so_nas_pastas_da_lista(self):
        """O registro de autoria do hook sai para as quatro pastas da raiz, e não para `docs/reviews/` dentro de outra pasta."""
        nomes = (*SAO_PARECER, "docs/notas/docs/reviews/v1.md", "docs/ux/v1.md")
        for nome in nomes:
            (self.raiz / nome).parent.mkdir(parents=True, exist_ok=True)
            (self.raiz / nome).write_text(PARECER, encoding="utf-8")
        hook, guarda = mock.MagicMock(entrada={}), mock.Mock(so_clone=False, papel="tech-lead", resolver=lambda alvo, cwd: self.raiz / alvo)
        hook.run.return_value = self.raiz
        with mock.patch.object(conformidade, "raiz_do_parecer", return_value=(self.raiz, False)):
            conformidade.autoria(hook, guarda, nomes)
        linhas = (self.raiz / "autoria.jsonl").read_text(encoding="utf-8").splitlines()
        self.assertEqual([json.loads(linha)["caminho"] for linha in linhas], list(SAO_PARECER))

    def test_parecer_nas_quatro_pastas(self):
        for nome in SAO_PARECER:
            with self.subTest(nome=nome):
                self.assertEqual((self.na_entrega(nome), self.no_hook(nome), lista.e_parecer(nome)), (True, True, True))

    def test_o_que_nao_e_parecer_segue_recusado_nos_dois(self):
        """O texto é o de um parecer de verdade: a linha `parecer:` não faz da pasta errada uma pasta de parecer."""
        for caso, nome in NAO_SAO.items():
            with self.subTest(caso=caso):
                self.assertEqual((self.na_entrega(nome), self.no_hook(nome), lista.e_parecer(nome)), (False, False, False))

    def test_link_segue_recusado(self):
        self.assertFalse(self.na_entrega("docs/security/v1.md", modo="120000", texto="ameacas/v1.md"))

    def test_pasta_com_sublinhado_segue_recusada_na_entrega(self):
        """O `e_parecer` só recusa o arquivo `_*`; a entrega recusa também a pasta, como o pre-push."""
        self.assertFalse(self.na_entrega("docs/qa/_x/v1.md"))

    def test_o_forge_check_le_a_lista_do_modulo(self):
        self.assertTrue(self.na_entrega("docs/security/nova/v1.md"))
        with mock.patch.object(lista, "SUBPASTAS_RECUSADAS", ("nova",)):
            self.assertFalse(self.na_entrega("docs/security/nova/v1.md"))


if __name__ == "__main__":
    unittest.main()
