"""ENTREGA-ESCOPO-SPEC-N (v048 E14.505): a conferência da entrega não acusa como fora do declarado a spec `<slug>-N.json` da regra dos
8 mutantes, o fragmento `changelog.d/*.md` apagado pela branch de marca e o caso `tests/hooks/<pasta>/*.json` de um teste declarado
que lê a pasta. Nada além disso fica isento. Repositório temporário (o de `test_selo_e_entrega`)."""
import argparse
import hashlib
import inspect
import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_selo_e_entrega import FORGE_CHECK, Repositorio, fc  # noqa: E402
from test_entrega_ancestral_pareceres import PareceresDepoisDoCodigo  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

TESTE_QUE_LE = 'FIXTURES = Path(__file__).parent / "hooks"\nPASTA = FIXTURES / "conformidade"\n'
TESTE_DE_TODAS = 'FIXTURES = Path(__file__).parent / "hooks"\nTODAS = sorted(FIXTURES.glob("*/*.json"))\n'
# A1 da segurança (PR 1032): formas que citam "hooks" e a pasta sem ler tests/hooks/<pasta>/ (sondas S1 a S3).
NAO_LEEM = {"chave do manifesto": 'MANIFESTO = {"hooks": "./hooks/hooks.json"}\nself.commit("parecer")\n',
            "hooks/ da raiz": 'HOOKS = RAIZ / "hooks"\nself.hook("pesado")\n',
            "parent.parent": 'H = Path(__file__).resolve().parent.parent / "hooks"\nrodar_hook("pesado")\n'}


def brief_com(*arquivos):
    return "## Entregar\n- o item (E1)\n- arquivos: " + ", ".join(arquivos) + "\n"


class PelaConferencia(Repositorio):
    """A conferência inteira (`entrega --pedido`), no brief selado da etapa codigo."""

    def conferir(self, arquivos, novos):
        self.brief(arquivos=arquivos)
        rc, saida = self.selar()
        self.assertEqual(rc, 0, saida)
        for rel, texto in novos.items():
            self.gravar(rel, texto)
        self.entregar(*novos)
        return self.rodar("entrega", "--pedido", "exemplo", "--branch", "melhoria/x", "--etapa", "codigo", "--sem-gravar")

    def test_spec_n_do_slug_declarado_conta_como_declarada(self):
        rc, saida = self.conferir("bin/app, docs/notas/, tests/mutantes/x.json",
                                  {"tests/mutantes/x.json": "{}\n", "tests/mutantes/x-2.json": "{}\n"})
        self.assertEqual(rc, 0, saida)
        self.assertIn('escopo: ok (declarado no brief: tests/mutantes/x.json (spec -N)) "tests/mutantes/x-2.json"', saida)

    def test_spec_n_de_outro_slug_segue_fora(self):
        rc, saida = self.conferir("bin/app, docs/notas/, tests/mutantes/x.json", {"tests/mutantes/y-2.json": "{}\n"})
        self.assertEqual(rc, 1, saida)
        self.assertIn('escopo: fora do declarado no brief "tests/mutantes/y-2.json"', saida)

    def test_caso_do_teste_declarado_conta_e_o_de_outra_pasta_segue_fora(self):
        rc, saida = self.conferir("bin/app, docs/notas/, tests/test_h.py",
                                  {"tests/test_h.py": TESTE_QUE_LE, "tests/hooks/conformidade/a.json": "{}\n",
                                   "tests/hooks/vigia/b.json": "{}\n"})
        self.assertEqual(rc, 1, saida)
        self.assertIn('escopo: ok (declarado no brief: tests/test_h.py (caso do teste declarado)) "tests/hooks/conformidade/a.json"', saida)
        self.assertIn('escopo: fora do declarado no brief "tests/hooks/vigia/b.json"', saida)


class Realinhados(Repositorio):
    """`escopo_declarado` com a raiz e o head: cada regra isenta só o seu caso."""

    def declarado(self, brief, branch="melhoria/x", com_head=True, head=None):
        self.assertIn("head", inspect.signature(fc.escopo_declarado).parameters, "escopo_declarado sem a raiz e o head")
        head = head or self.git("rev-parse", "HEAD")
        return fc.escopo_declarado(brief, branch, *((str(self.proj), head) if com_head else ()))

    def commitar(self, arquivos, apagar=()):
        for rel, texto in arquivos.items():
            self.gravar(rel, texto)
        if arquivos:
            self.git("add", *arquivos)
        if apagar:
            self.git("rm", "-q", *apagar)
        return self.commit("trabalho")

    def test_fragmento_apagado_pela_marca_conta_com_o_changelog_declarado(self):
        self.commitar({"changelog.d/a.md": "- a\n", "changelog.d/b.md": "- b\n"})
        self.commitar({}, apagar=["changelog.d/a.md"])
        casa = self.declarado(brief_com("CHANGELOG.md"), "melhoria/marca-1.2.3")
        self.assertEqual(casa("changelog.d/a.md"), "CHANGELOG.md (fragmento apagado pela marca)")
        self.assertIsNone(casa("changelog.d/b.md"))  # o fragmento que segue no head não é o apagado
        self.assertIsNone(casa("changelog.d/sub/c.md"))

    def test_fragmento_apagado_fora_da_marca_ou_sem_changelog_segue_fora(self):
        self.commitar({"changelog.d/a.md": "- a\n"})
        self.commitar({}, apagar=["changelog.d/a.md"])
        self.assertIsNone(self.declarado(brief_com("CHANGELOG.md"))("changelog.d/a.md"))
        self.assertIsNone(self.declarado(brief_com("bin/app"), "melhoria/marca-1.2.3")("changelog.d/a.md"))

    def test_git_que_falha_nao_isenta_o_fragmento(self):  # A2 do review: head que não existe, o ls-tree sai 128 com saída vazia
        self.commitar({"changelog.d/b.md": "- b\n"})
        casa = self.declarado(brief_com("CHANGELOG.md"), "melhoria/marca-1.2.3", head="0" * 40)
        self.assertIsNone(casa("changelog.d/a.md"))

    def test_sem_raiz_e_head_so_vale_a_spec_n(self):
        self.commitar({"changelog.d/a.md": "- a\n"})
        self.commitar({}, apagar=["changelog.d/a.md"])
        casa = self.declarado(brief_com("CHANGELOG.md", "tests/mutantes/x.json"), "melhoria/marca-1.2.3", com_head=False)
        self.assertIsNone(casa("changelog.d/a.md"))
        self.assertEqual(casa("tests/mutantes/x-3.json"), "tests/mutantes/x.json (spec -N)")
        self.assertIsNone(casa("tests/mutantes/x-a.json"))

    def test_caso_de_teste_que_le_todas_as_pastas(self):
        self.commitar({"tests/test_h.py": TESTE_DE_TODAS})
        casa = self.declarado(brief_com("tests/test_h.py"))
        self.assertEqual(casa("tests/hooks/vigia/b.json"), "tests/test_h.py (caso do teste declarado)")
        self.assertIsNone(casa("tests/hooks/vigia/sub/b.json"))

    def test_caso_de_teste_que_nao_le_a_pasta_ou_nao_declarado_segue_fora(self):
        self.commitar({"tests/test_h.py": 'PASTA = "conformidade"\n', "tests/test_g.py": TESTE_QUE_LE, "tests/apoio.py": TESTE_QUE_LE})
        self.assertIsNone(self.declarado(brief_com("tests/apoio.py"))("tests/hooks/conformidade/a.json"))  # não é teste declarado
        self.assertIsNone(self.declarado(brief_com("tests/test_h.py"))("tests/hooks/conformidade/a.json"))  # sem a pasta dos casos
        self.assertIsNone(self.declarado(brief_com("bin/app"))("tests/hooks/conformidade/a.json"))  # o teste que lê não está declarado
        self.assertIsNone(self.declarado(brief_com("tests/test_g.py"))("tests/hooks/vigia/a.json"))  # lê outra pasta

    def test_le_a_pasta_de_casos(self):
        self.assertTrue(fc.le_a_pasta_de_casos(TESTE_QUE_LE, "conformidade"))
        self.assertTrue(fc.le_a_pasta_de_casos('x = RAIZ / "tests/hooks/vigia/a.json"\n', "vigia"))
        self.assertFalse(fc.le_a_pasta_de_casos(TESTE_QUE_LE, "vigia"))
        self.assertFalse(fc.le_a_pasta_de_casos('PASTA = "conformidade"\n', "conformidade"))
        self.assertTrue(fc.le_a_pasta_de_casos('F = RAIZ / "tests" / "hooks"\nP = F / "pesado"\n', "pesado"))
        self.assertTrue(fc.le_a_pasta_de_casos('F = Path(__file__).resolve().parent / "hooks"\nP = F.glob("pesado/*.json")\n', "pesado"))
        self.assertTrue(fc.le_a_pasta_de_casos('F = RAIZ / "tests/hooks"\nG = F\nP = G / "pesado/a.json"\n', "pesado"))

    def test_hooks_que_nao_e_a_pasta_dos_casos_segue_fora(self):
        for forma, fonte in NAO_LEEM.items():
            with self.subTest(forma):
                pasta = "parecer" if "parecer" in fonte else "pesado"
                self.assertFalse(fc.le_a_pasta_de_casos(fonte, pasta))
                self.commitar({"tests/test_h.py": fonte})
                self.assertIsNone(self.declarado(brief_com("tests/test_h.py"))(f"tests/hooks/{pasta}/qualquer.json"))


RAIZ = Path(__file__).resolve().parent.parent
# A1 da segurança, volta 2 (PR 1032): o texto `tests/hooks/<pasta>/` fora de uma expressão de caminho não lê a pasta.
SO_TEXTO = {"comentário": '# os casos ficam em tests/hooks/parecer/\nx = 1\n',
            "docstring": 'def f():\n    """Lê Path(__file__).parent / "hooks" / "parecer"."""\n',
            "string de dado": 'EV = {"alvo": "tests/hooks/", "hook": "parecer"}\nARQ = "tests/hooks/parecer/a.json"\n',
            "glob de outra âncora": 'RAIZ = Path(tmp)\nTODAS = sorted(RAIZ.glob("*/*.json"))\nX = RAIZ / "parecer"\n',
            "glob de chamada": 'TODAS = sorted(Path(tmp).glob("*/*.json"))\n',
            "glob de outra pasta": 'F = Path(__file__).parent / "hooks"\nP = F.glob("vigia/*.json")\n',
            "outra pasta de nome parecido": 'F = Path(__file__).parent / "hooks"\nP = F / "parecer-velho"\n',
            "caminho de outra pasta": 'A = RAIZ / "tests/hooks/vigia/a.json"\n',
            "hooks/ da raiz": 'H = RAIZ / "hooks"\nP = H / "parecer"\n',
            "parent de outro arquivo": 'P = Path(tmp).parent / "hooks" / "parecer"\n',
            "parent.parent": 'H = Path(__file__).resolve().parent.parent / "hooks"\nP = H / "parecer"\n',
            "hooks de outra pasta": 'P = RAIZ / "x" / "hooks" / "parecer"\n',
            "número": 'F = Path(__file__).parent / "hooks"\nP = F / 1\n',
            "soma": 'F = Path(__file__).parent / "hooks"\nP = F + "parecer"\n',
            "soma na âncora": 'F = Path(__file__).parent + "hooks"\nP = F / "parecer"\n',
            "não compila": 'F = Path(__file__).parent / "hooks"\nP = F / "parecer"\ndef (\n'}


class SoTextoNaoLe(Repositorio):
    """Sondas S4 a S7 da segurança: os testes reais citados e as formas de só texto não isentam os casos."""

    def test_s7_comentario_e_outras_formas_de_texto(self):
        self.assertFalse(fc.le_a_pasta_de_casos('# os casos ficam em tests/hooks/parecer/\nx = 1\n', "parecer"))  # S7
        for forma, fonte in SO_TEXTO.items():
            with self.subTest(forma):
                self.assertFalse(fc.le_a_pasta_de_casos(fonte, "parecer"))

    def test_s4_a_s6_testes_reais_que_so_citam_a_pasta(self):
        sondas = {"tests/test_forge.py": ["parecer", "agentes", "estado"],  # S4: escopo_declarado(brief com bin/app, tests/test_forge.py, "melhoria/x", ".", 0f1092fa)("tests/hooks/parecer/qualquer.json")
                  "tests/test_volta_por_delta.py": ["parecer"],  # S5: mesmo brief com tests/test_volta_por_delta.py, nome tests/hooks/parecer/qualquer.json
                  "tests/test_forge_check_entrega.py": ["conformidade", "pesado"]}  # S6: mesmo brief com tests/test_forge_check_entrega.py, nomes tests/hooks/conformidade/qualquer.json e tests/hooks/pesado/qualquer.json
        for teste, pastas in sondas.items():
            self.gravar(teste, (RAIZ / teste).read_text(encoding="utf-8"))
            self.git("add", teste)
        self.commit("testes reais")
        head = self.git("rev-parse", "HEAD")
        for teste, pastas in sondas.items():
            casa = fc.escopo_declarado(brief_com("bin/app", teste), "melhoria/x", str(self.proj), head)
            for pasta in pastas:
                with self.subTest(teste=teste, pasta=pasta):
                    self.assertIsNone(casa(f"tests/hooks/{pasta}/qualquer.json"))

    def test_o_teste_real_que_le_segue_isento(self):  # o controle: test_hooks.py lê todas, test_pesado_fila.py só pesado
        for teste in ("tests/test_hooks.py", "tests/test_pesado_fila.py"):
            self.gravar(teste, (RAIZ / teste).read_text(encoding="utf-8"))
            self.git("add", teste)
        self.commit("testes que leem")
        head = self.git("rev-parse", "HEAD")
        hooks = fc.escopo_declarado(brief_com("tests/test_hooks.py"), "melhoria/x", str(self.proj), head)
        fila = fc.escopo_declarado(brief_com("tests/test_pesado_fila.py"), "melhoria/x", str(self.proj), head)
        self.assertEqual(hooks("tests/hooks/parecer/a.json"), "tests/test_hooks.py (caso do teste declarado)")
        self.assertEqual(fila("tests/hooks/pesado/a.json"), "tests/test_pesado_fila.py (caso do teste declarado)")
        self.assertIsNone(fila("tests/hooks/parecer/a.json"))


def spec(pedido, *mutantes):
    """Uma spec de mutantes: cada mutante é (id, arquivo, de)."""
    return json.dumps({"pedido": pedido, "executor": "unittest", "mutantes": [
        {"id": i, "guarda": "g", "arquivo": a, "de": de, "para": "x", "testes": ["tests.test_a.T.test_a"]} for i, a, de in mutantes]}) + "\n"


class TesteESpecRealinhados(Repositorio):
    """O2-ABRIR-PR-UNICO (PR4a) e ENTREGA-ESCOPO-SPEC-N-E-REALINHADOS: o teste `tests/test_*.py` que a entrega cria ou muda (o valor
    esperado que a guarda nova muda) e a spec de outro pedido realinhada (mesmos mutantes e arquivos, no declarado) contam como
    declarados; o resto segue fora."""
    commitar = Realinhados.commitar

    def casa(self, base, *declarados):
        return fc.escopo_declarado(brief_com(*declarados), "melhoria/x", str(self.proj), self.git("rev-parse", "HEAD"), base)

    def test_teste_no_head_conta_e_o_apagado_segue_fora(self):
        base = self.commitar({"tests/test_b.py": "B = 1\n", "tests/test_c.py": "C = 1\n"})
        self.commitar({"tests/test_a.py": "A = 1\n", "tests/test_b.py": "B = 2\n"}, apagar=["tests/test_c.py"])
        casa = self.casa(base, "bin/app")
        self.assertEqual(casa("tests/test_a.py"), "tests/test_a.py (teste no head)")
        self.assertEqual(casa("tests/test_b.py"), "tests/test_b.py (teste no head)")
        self.assertIsNone(casa("tests/test_c.py"))  # apagado: não está no head
        for fora in ("tests/sub/test_d.py", "tests/apoio_x.py", "tests/test_e.json", "bin/test_f.py"):
            self.gravar(fora, "x\n")
            self.git("add", fora)
        self.commit("fora")
        casa = self.casa(base, "bin/app")
        for fora in ("tests/sub/test_d.py", "tests/apoio_x.py", "tests/test_e.json", "bin/test_f.py"):
            with self.subTest(fora=fora):
                self.assertIsNone(casa(fora))

    def test_spec_de_outro_pedido_realinhada_conta(self):
        base = self.commitar({"tests/mutantes/outro.json": spec("outro", ("M1", "bin/app", "a"), ("M2", "bin/app", "b"))})
        self.commitar({"tests/mutantes/outro.json": spec("outro", ("M1", "bin/app", "a2"), ("M2", "bin/app", "b2"))})
        self.assertEqual(self.casa(base, "bin/app")("tests/mutantes/outro.json"), "tests/mutantes/outro.json (spec realinhada)")
        self.assertEqual(self.casa(base, "bin/")("tests/mutantes/outro.json"), "tests/mutantes/outro.json (spec realinhada)")

    def test_spec_que_nao_e_so_realinhada_segue_fora(self):
        base = self.commitar({"tests/mutantes/outro.json": spec("outro", ("M1", "bin/app", "a"), ("M2", "bin/app", "b"))})
        casos = {"mutante a menos": spec("outro", ("M1", "bin/app", "a2")),
                 "id trocado": spec("outro", ("M1", "bin/app", "a2"), ("M3", "bin/app", "b2")),
                 "arquivo trocado": spec("outro", ("M1", "bin/app", "a2"), ("M2", "bin/outro", "b2")),
                 "pedido trocado": spec("x", ("M1", "bin/app", "a2"), ("M2", "bin/app", "b2")),
                 "não é JSON": "{\n",
                 "sem mutantes": '{"pedido": "outro"}\n'}
        for caso, texto in casos.items():
            with self.subTest(caso):
                self.commitar({"tests/mutantes/outro.json": texto})
                self.assertIsNone(self.casa(base, "bin/app", "bin/outro")("tests/mutantes/outro.json"))

    def test_spec_fora_do_declarado_nova_ou_sem_base_segue_fora(self):
        base = self.commitar({"tests/mutantes/outro.json": spec("outro", ("M1", "bin/app", "a"), ("M2", "bin/lib", "b"))})
        self.commitar({"tests/mutantes/outro.json": spec("outro", ("M1", "bin/app", "a2"), ("M2", "bin/lib", "b2")),
                       "tests/mutantes/nova.json": spec("nova", ("M1", "bin/app", "a"))})
        self.assertIsNone(self.casa(base, "bin/app")("tests/mutantes/outro.json"))  # bin/lib não está no declarado
        self.assertEqual(self.casa(base, "bin/app", "bin/lib")("tests/mutantes/outro.json"), "tests/mutantes/outro.json (spec realinhada)")
        self.assertIsNone(self.casa(base, "bin/app")("tests/mutantes/nova.json"))  # não existe na base
        self.assertIsNone(self.casa(None, "bin/app", "bin/lib")("tests/mutantes/outro.json"))  # sem a base, nada a comparar


class EntregaDiziACausa(Repositorio):
    """ENTREGA-RECUSA-WORKTREE (v049 E1.1033): a recusa da conferência diz qual das três coisas falhou (Base ou Base-sha ausente no
    brief selado, a branch que não resolve, com nome e pasta, ou a base que não resolve); rc e `resultado: não cumpriu` iguais."""

    def conferir(self, raiz=None, branch="melhoria/x", etapa="codigo"):
        r = subprocess.run([sys.executable, str(FORGE_CHECK), "--raiz", str(raiz or self.proj), "entrega", "--pedido", "exemplo",
                            "--branch", branch, "--etapa", etapa, "--sem-gravar"], capture_output=True, text=True, env=self.env,
                           timeout=300)
        return r.returncode, r.stdout + r.stderr

    def selado(self, de=None, para=None):
        """Brief selado e a entrega na branch. Com `de`, o brief troca `de` por `para` depois do selo e o selo do `## Histórico`
        segue o brief novo (o `brief selar` recalcula o Base-sha e recusa o brief sem ele)."""
        arq = self.brief()
        rc, saida = self.selar()
        self.assertEqual(rc, 0, saida)
        if de:
            antes = hashlib.sha256(arq.read_bytes()).hexdigest()
            texto = arq.read_text(encoding="utf-8")
            self.assertIn(de, fc.cabecalho_do_brief(texto))
            arq.write_text(texto.replace(de, para, 1), encoding="utf-8")
            pedido = self.proj / "docs/pedidos/exemplo.md"
            pedido.write_text(self.pedido().replace(antes, hashlib.sha256(arq.read_bytes()).hexdigest()), encoding="utf-8")
        self.entregar()

    def assertRecusa(self, rc, saida, causa):
        self.assertEqual(rc, 1, saida)
        self.assertIn(f"entrega: {causa}\nresultado: não cumpriu\n", saida)

    def test_branch_que_nao_resolve_diz_o_nome_e_a_pasta(self):
        """Ataque 1: brief selado com Base e Base-sha e a branch apagada: a recusa culpa a branch, com o nome e a pasta."""
        self.selado()
        self.git("switch", "-q", "develop")
        self.git("branch", "-q", "-D", "melhoria/x")
        rc, saida = self.conferir()
        self.assertRecusa(rc, saida, f'a branch "melhoria/x" não resolve a um commit em {self.proj}')
        self.assertNotIn("o brief selado não tem", saida)

    def recusa_sem(self, de, falta):
        """Ataque 2: o brief selado sem o campo e a branch resolvendo: a recusa diz o campo, sem culpar a branch."""
        self.selado(de, "")
        rc, saida = self.conferir()
        self.assertRecusa(rc, saida, f"o brief selado não tem {falta} no cabeçalho (Base-sha: o sha40)")
        self.assertNotIn("a branch", saida.split("entrega: ", 1)[-1])

    def test_brief_sem_base_sha_diz_o_campo(self):
        self.recusa_sem(f"Base-sha: {self.base}", "Base-sha")

    def test_brief_sem_base_diz_o_campo(self):
        self.recusa_sem("Base: develop", "Base")

    def test_as_duas_causas_juntas(self):
        self.assertEqual(fc.causa_da_recusa(self.proj, "melhoria/x", None, None, None),
                         f'o brief selado não tem Base nem Base-sha no cabeçalho (Base-sha: o sha40); '
                         f'a branch "melhoria/x" não resolve a um commit em {self.proj}')

    def test_base_que_nao_resolve_diz_qual_e_como_informar(self):
        """Ataque 3: sem origin/<base> nem --base-sha, `comparar_com_o_forge` diz a base que procurou; o estado segue `erro`."""
        estado, texto = fc.comparar_com_o_forge(self.proj, argparse.Namespace(cmd="entrega", base_sha="abc"))
        self.assertEqual(estado, "erro")
        self.assertEqual(texto, 'a entrega não tem --base-sha sha40 ("abc") para comparar; '
                                "informe-o: `entrega <pedido> --base <base> --base-sha <sha40>`")
        self.assertIn('--base-sha sha40 ("") para', fc.comparar_com_o_forge(self.proj, argparse.Namespace(cmd="entrega", base_sha=None))[1])
        estado, texto = fc.comparar_com_o_forge(self.proj, argparse.Namespace(cmd="pr", base="origin/nada"))
        self.assertEqual(estado, "erro")
        self.assertEqual(texto, 'o repositório não resolve "refs/remotes/origin/nada" a um commit para comparar (`git fetch origin`)')
        self.assertIsNotNone(fc.base_do_repositorio(self.proj, argparse.Namespace(cmd="pr", base="origin/develop"))[0])
        self.git("update-ref", "-d", "refs/remotes/origin/develop")
        self.assertEqual(fc.comparar_com_o_forge(self.proj, argparse.Namespace(cmd="pr", base=None)),
                         ("erro", 'o repositório não resolve "refs/remotes/origin/develop" a um commit para comparar (`git fetch origin`)'))

    def test_nome_com_controle_nao_vira_controle_na_saida(self):
        """Ataque 5: a branch e a base com ESC ou quebra de linha não forjam linha nem cor na recusa."""
        forjado = "a\x1b[31m\nresultado: cumpriu"
        textos = (fc.causa_da_recusa(self.proj, forjado, "develop", self.base, None),
                  fc.comparar_com_o_forge(self.proj, argparse.Namespace(cmd="pr", base=forjado))[1],
                  fc.comparar_com_o_forge(self.proj, argparse.Namespace(cmd="entrega", base_sha=forjado))[1])
        for texto in textos:
            with self.subTest(texto=texto):
                self.assertNotIn("\x1b", texto)
                self.assertNotIn("\n", texto)
                self.assertIn("a [31m resultado: cumpriu", texto)

    def test_worktree_de_um_repositorio_confere_como_o_clone(self):
        """Ataque 4 (a sonda do cartão): numa worktree (`git worktree add --no-track`, no TMPDIR do teste) com o brief, a branch e
        o origin/develop, a conferência cumpre como no clone."""
        self.selado()
        rc, saida = self.conferir()
        self.assertEqual(rc, 0, saida)
        wt = self.tmp / "wt"
        self.git("worktree", "add", "-q", "--no-track", "-b", "sonda", str(wt), "develop")
        for rel in ("docs/pedidos/exemplo.md", "docs/briefs/exemplo-node-backend-1.md"):
            (wt / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(self.proj / rel, wt / rel)
        rc, saida = self.conferir(wt)
        self.assertEqual(rc, 0, saida)


class ConferidaForaDoOrigin(Repositorio):
    """K04 (v052 E900.2041): o head já com `entrega conferida` e a branch ausente do `origin` não sai `cumpriu`; a branch já juntada e
    apagada, a entrega por sha, a `merge-integracao`, sem rede e sem `origin` seguem com o resultado de antes."""

    conferir, selado = EntregaDiziACausa.conferir, EntregaDiziACausa.selado

    def setUp(self):
        super().setUp()
        self.selado()
        self.head = self.git("rev-parse", "HEAD")
        pedido = self.proj / "docs/pedidos/exemplo.md"
        pedido.write_text(self.pedido() + f"- 2026-01-02 10:00: entrega conferida {self.head}\n", encoding="utf-8")

    def por_outra_copia(self, *merge):
        """A junção feita noutra cópia, com a branch apagada do `origin` depois: esta cópia não tem a ponta nova da develop."""
        self.enviar()
        outra = self.tmp / "outra"
        self.git_em(self.tmp, "clone", "-q", "-b", "develop", "origem.git", "outra")
        self.git_em(outra, "-c", "user.email=a@b", "-c", "user.name=a", "merge", "-q", *merge, "origin/melhoria/x")
        if "--squash" in merge:
            self.git_em(outra, "-c", "user.email=a@b", "-c", "user.name=a", "commit", "-q", "-m", "squash (#7)")
        self.git_em(outra, "push", "-q", "origin", "develop", ":melhoria/x")

    def causa(self, raiz=None, branch="melhoria/x"):
        return fc.conferida_fora_do_origin(raiz or self.proj, branch, "develop", self.head)

    def git_que_falha(self, comando):
        real = fc.git
        return mock.patch.object(fc, "git", lambda raiz, *a, **kw: (128, "") if a[0] == comando else real(raiz, *a, **kw))

    def assertCumpriu(self, *args, **kw):
        rc, saida = self.conferir(*args, **kw)
        self.assertEqual(rc, 0, saida)
        self.assertIn(f"resultado: cumpriu (o head {self.head} já tem a linha entrega conferida)", saida)

    def test_branch_ausente_do_origin_nao_cumpre_nem_grava(self):
        antes = self.pedido()
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn(f'origin: o head {self.head[:12]} já foi conferido, mas a branch "melhoria/x" não existe no origin (git ls-remote) nem '
                      'entrou na "develop"; nada gravado, envie a branch: `git push origin "melhoria/x"`\nresultado: não cumpriu\n', saida)
        self.assertNotIn("resultado: cumpriu", saida)
        self.assertNotIn("gravado:", saida)
        self.assertEqual(self.pedido(), antes)
        self.enviar()  # o comando que a mensagem dá resolve
        self.assertCumpriu()

    def test_branch_no_origin_com_outra_ponta_segue_cumprindo(self):
        self.git("push", "-q", "origin", "develop:refs/heads/melhoria/x")
        self.assertCumpriu()

    def test_juntada_e_apagada_cumpre_com_a_base_velha_nesta_copia(self):
        self.por_outra_copia("--no-ff", "-m", "merge")
        self.assertCumpriu()
        self.assertEqual(self.git("rev-parse", "origin/develop"), self.base)  # a busca não grava ref
        self.assertEqual(self.conferir()[0], 0)

    def test_juntada_por_squash_cumpre_pelo_head_do_pr(self):
        self.git("push", "-q", "origin", "melhoria/x:refs/pull/7/head")
        self.por_outra_copia("--squash")
        self.assertCumpriu()

    def test_branch_ausente_com_head_de_pr_de_fora_nao_cumpre(self):
        """O head de PR que esta cópia não tem não derruba a leitura: a branch ausente segue acusada."""
        outra = self.tmp / "outra"
        self.git_em(self.tmp, "clone", "-q", "-b", "develop", "origem.git", "outra")
        self.git_em(outra, "-c", "user.email=a@b", "-c", "user.name=a", "commit", "-q", "--allow-empty", "-m", "de outro PR")
        self.git_em(outra, "push", "-q", "origin", "HEAD:refs/pull/8/head")
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn("não existe no origin", saida)

    def test_base_que_nao_se_busca_nao_acusa(self):
        self.por_outra_copia("--no-ff", "-m", "merge")
        with self.git_que_falha("fetch"):
            self.assertIsNone(self.causa())

    def test_ls_remote_que_falha_nao_acusa(self):
        self.assertIn("não existe no origin", self.causa())
        with self.git_que_falha("ls-remote"):
            self.assertIsNone(self.causa())

    def test_sem_rede_e_sem_origin_seguem_cumprindo(self):
        self.git("remote", "set-url", "origin", str(self.tmp / "sumiu.git"))
        self.assertCumpriu()
        self.git("remote", "remove", "origin")
        self.assertCumpriu()

    def test_prazo_vencido_da_rede_nao_acusa(self):
        with mock.patch.object(fc, "git", side_effect=subprocess.TimeoutExpired(["git"], 5)):
            self.assertIsNone(self.causa())

    def resselar(self, de, para):
        """O brief já selado com `de` trocado por `para` e o selo do `## Histórico` refeito, como em `selado`."""
        arq = self.proj / "docs/briefs/exemplo-node-backend-1.md"
        antes, texto = hashlib.sha256(arq.read_bytes()).hexdigest(), arq.read_text(encoding="utf-8")
        self.assertIn(de, fc.cabecalho_do_brief(texto))
        arq.write_text(texto.replace(de, para, 1), encoding="utf-8")
        pedido = self.proj / "docs/pedidos/exemplo.md"
        pedido.write_text(self.pedido().replace(antes, hashlib.sha256(arq.read_bytes()).hexdigest()), encoding="utf-8")

    def test_entrega_por_sha_segue_cumprindo(self):
        self.resselar("Branch: melhoria/x", f"Branch: {self.head}")
        self.assertCumpriu(branch=self.head)

    def test_merge_integracao_segue_cumprindo(self):
        self.resselar("Etapa: codigo", "Etapa: merge-integracao")
        self.assertCumpriu(etapa="merge-integracao")

    def test_copia_rasa_nao_acusa(self):
        """Na cópia rasa a história cortada esconde que a develop já traz o head."""
        self.enviar()
        rasa = self.tmp / "rasa"
        self.git_em(self.tmp, "clone", "-q", "--depth", "1", "-b", "melhoria/x", f"file://{self.tmp}/origem.git", "rasa")
        self.por_outra_copia("--no-ff", "-m", "merge")
        self.git_em(self.tmp / "outra", "-c", "user.email=a@b", "-c", "user.name=a", "commit", "-q", "--allow-empty", "-m", "depois")
        self.git_em(self.tmp / "outra", "push", "-q", "origin", "develop")
        self.git_em(rasa, "fetch", "-q", "--depth", "1", "origin", "develop")
        self.assertIsNone(self.causa(rasa))


class BranchSoNaCopia(Repositorio):
    """K13 (v052 E900.2061): a branch que só a cópia do `--worktree` tem é lida nela, e só vale o head que é a ponta da branch no
    `origin` do projeto; a branch presente na raiz segue lida nela e, na dúvida, fica a recusa de antes."""

    selado = EntregaDiziACausa.selado

    def setUp(self):
        super().setUp()
        self.selado()
        self.enviar()
        self.na_raiz = self.git("rev-parse", "HEAD")
        self.copia = self.clonar("copia")
        self.head = self.commitar_em(self.copia)  # commit que a raiz não tem, nem como objeto solto
        self.git_em(self.copia, "push", "-q", "origin", "melhoria/x")
        self.git("switch", "-q", "develop")
        self.git("branch", "-q", "-D", "melhoria/x")

    def clonar(self, nome, branch="melhoria/x"):
        self.git_em(self.tmp, "clone", "-q", "-b", branch, str(self.tmp / "origem.git"), nome)
        return self.tmp / nome

    def commitar_em(self, pasta, arquivo="docs/notas/b.md"):
        (pasta / arquivo).parent.mkdir(parents=True, exist_ok=True)
        (pasta / arquivo).write_text("nota\n", encoding="utf-8")
        self.git_em(pasta, "add", arquivo)
        self.git_em(pasta, "-c", "user.email=a@b", "-c", "user.name=a", "commit", "-q", "-m", "docs: nota")
        return self.git_em(pasta, "rev-parse", "HEAD")

    def conferir(self, worktree=None, *mais):
        copia = ["--worktree", worktree] if worktree else []
        return self.rodar("entrega", "--pedido", "exemplo", "--branch", "melhoria/x", "--etapa", "codigo", *copia, *mais)

    def conferida(self, sha):
        pedido = self.proj / "docs/pedidos/exemplo.md"
        pedido.write_text(self.pedido() + f"- 2026-01-02 10:00: entrega conferida {sha}\n", encoding="utf-8")

    def assertRecusa(self, worktree=None, *mais):
        """A recusa com a causa de antes, sem gravar; devolve a saída."""
        antes = self.pedido()
        rc, saida = self.conferir(worktree, *mais)
        self.assertEqual(rc, 1, saida)
        self.assertIn(f'entrega: a branch "melhoria/x" não resolve a um commit em {self.proj}\nresultado: não cumpriu\n', saida)
        self.assertNotIn("resultado: cumpriu", saida)
        self.assertEqual(self.pedido(), antes)
        return saida

    def test_branch_so_na_copia_cumpre_grava_e_nao_cria_ref(self):
        refs = self.git("for-each-ref")
        rc, saida = self.conferir(self.copia)
        self.assertEqual(rc, 0, saida)
        self.assertIn(f"worktree: {self.copia} no head {self.head[:12]}, limpa", saida)
        self.assertIn("docs/notas/b.md", saida)
        self.assertIn(f"entrega conferida {self.head}\n", self.pedido())
        self.assertEqual(self.git("for-each-ref"), refs)
        rc, saida = self.conferir(self.copia)  # o head já gravado
        self.assertEqual(rc, 0, saida)
        self.assertIn(f"resultado: cumpriu (o head {self.head} já tem a linha entrega conferida)", saida)

    def test_escopo_da_copia_e_conferido(self):
        self.commitar_em(self.copia, "fora.txt")
        self.git_em(self.copia, "push", "-q", "origin", "melhoria/x")
        rc, saida = self.conferir(self.copia)
        self.assertEqual(rc, 1, saida)
        self.assertIn('escopo: fora do declarado no brief "fora.txt"', saida)

    def test_as_duas_com_heads_diferentes_le_a_raiz(self):
        self.git("branch", "-q", "--no-track", "melhoria/x", self.na_raiz)
        rc, saida = self.conferir(self.copia)
        self.assertEqual(rc, 1, saida)
        self.assertIn(f"worktree: {self.copia} não está no head {self.na_raiz[:12]} da branch", saida)
        self.assertNotIn("resultado: cumpriu", saida)

    def test_copia_atras_ou_adiante_do_origin_recusa(self):
        """Nem a cópia velha nem o commit não enviado são a branch pedida, mesmo já conferidos ou sem gravar."""
        self.git_em(self.copia, "reset", "-q", "--hard", "HEAD~1")
        self.conferida(self.na_raiz)
        self.assertIn(f'entrega: a branch "melhoria/x" da cópia {self.copia} não é a ponta dela no origin do projeto, ou o origin não '
                      "respondeu; envie ou traga a branch\n", self.assertRecusa(self.copia))
        self.git_em(self.copia, "reset", "-q", "--hard", self.head)
        self.conferida(self.commitar_em(self.copia, "docs/notas/c.md"))
        self.assertRecusa(self.copia)
        self.assertRecusa(self.copia, "--sem-gravar")

    def test_copia_de_outro_repositorio_recusa(self):
        """O que decide é o `origin` da raiz: o outro repositório com uma `melhoria/x` sua, na ponta do `origin` dele, não vale."""
        self.git_em(self.tmp, "clone", "-q", "--bare", "origem.git", "alheio.git")
        self.git_em(self.copia, "remote", "set-url", "origin", str(self.tmp / "alheio.git"))
        rc, saida = self.conferir(self.copia)  # mesmo head, outro endereço
        self.assertEqual(rc, 1, saida)
        self.assertIn(f"origin: {self.copia}: o endereço desta cópia não é o do projeto", saida)
        self.conferida(self.commitar_em(self.copia, "docs/notas/c.md"))
        self.git_em(self.copia, "push", "-q", "origin", "melhoria/x")
        self.assertRecusa(self.copia)

    def test_branch_fora_do_origin_recusa_mesmo_conferida(self):
        """K04 pela cópia: o head já conferido cuja branch o `origin` não tem não sai cumpriu."""
        self.conferida(self.head)
        self.git("push", "-q", "origin", ":melhoria/x")
        self.assertRecusa(self.copia)

    def test_ref_de_rastreio_sem_rede_nao_prova_a_ponta(self):
        self.git("fetch", "-q", "origin")
        self.assertEqual(self.git("rev-parse", "origin/melhoria/x"), self.head)
        (self.tmp / "origem.git").rename(self.tmp / "sumiu.git")  # o endereço segue igual nas duas; só a leitura falha
        self.conferida(self.head)
        self.assertIn("ou o origin não respondeu", self.assertRecusa(self.copia))

    def alheio(self):
        """(pasta, head): outro repositório, com a `melhoria/x` num commit que o `origin` do projeto não tem."""
        self.git_em(self.tmp, "clone", "-q", "--bare", "origem.git", "alheio.git")
        head = self.commitar_em(self.copia, "docs/notas/c.md")
        self.git_em(self.copia, "push", "-q", str(self.tmp / "alheio.git"), "melhoria/x")
        return self.tmp / "alheio.git", head

    def test_origin_da_raiz_diferente_do_da_copia_recusa_mesmo_conferida(self):
        pasta, head = self.alheio()
        self.git("remote", "set-url", "origin", str(pasta))
        self.conferida(head)
        self.assertIn(f"origin: {self.copia}: o endereço desta cópia não é o do projeto", self.assertRecusa(self.copia))

    def test_config_da_raiz_que_troca_o_endereco_recusa_mesmo_conferida(self):
        """Também com a cópia no mesmo endereço a que a troca leva: a raiz é conferida por si."""
        pasta, head = self.alheio()
        self.git("config", f"url.{pasta}.insteadOf", str(self.tmp / "origem.git"))
        self.conferida(head)
        causa = f"origin: {self.proj}: a config desta cópia troca o endereço dos remotos"
        self.assertIn(causa, self.assertRecusa(self.copia))
        self.git_em(self.copia, "remote", "set-url", "origin", str(pasta))
        saida = self.assertRecusa(self.copia)
        self.assertIn(causa, saida)
        self.assertNotIn(f"origin: {self.copia}:", saida)

    def test_no_forge_o_origin_e_o_do_manifesto_mesmo_conferida(self):
        """O head que só a cópia tem é lido nela para saber se é o do Forge, onde o endereço certo é o do manifesto do plugin."""
        head = self.commitar_em(self.copia, ".claude-plugin/plugin.json")
        self.git_em(self.copia, "push", "-q", "origin", "melhoria/x")
        self.conferida(head)
        saida = self.assertRecusa(self.copia)
        for pasta in (self.proj, self.copia):
            self.assertIn(f"origin: {pasta}: o endereço desta cópia não é o do projeto; nada gravado. Corrigir: git remote set-url origin "
                          "https://", saida)

    def test_copia_sem_a_branch_local_recusa(self):
        """Só no `origin`, ou uma tag com o nome dela na cópia: a branch da cópia é a de `refs/heads/`."""
        outra = self.clonar("outra", "develop")
        self.assertRecusa(outra)
        self.git_em(outra, "tag", "melhoria/x", "origin/melhoria/x")
        self.assertRecusa(outra)

    def test_branch_em_lugar_nenhum_recusa(self):
        self.git("push", "-q", "origin", ":melhoria/x")
        self.assertRecusa(self.clonar("outra", "develop"))

    def test_sem_worktree_recusa_sem_traceback(self):
        self.assertNotIn("Traceback", self.assertRecusa())

    def test_copia_inexistente_ou_relativa_e_entrada_ilegivel(self):
        for pasta in (self.tmp / "nada", "copia"):
            with self.subTest(pasta=pasta):
                rc, saida = self.conferir(pasta)
                self.assertEqual(rc, 2, saida)
                self.assertIn("--worktree precisa ser uma pasta absoluta existente", saida)

    def test_link_simbolico_vale_o_destino(self):
        link = self.tmp / "link"
        link.symlink_to(self.copia, target_is_directory=True)
        rc, saida = self.conferir(link, "--sem-gravar")
        self.assertEqual(rc, 0, saida)
        link.unlink()
        link.symlink_to(self.proj, target_is_directory=True)
        self.assertRecusa(link)

    def test_objeto_que_nao_chega_recusa(self):
        real = fc.git
        with mock.patch.object(fc, "git", lambda raiz, *a, **kw: (128, "") if a[0] == "fetch" else real(raiz, *a, **kw)):
            self.assertIsNone(fc.head_da_copia(self.proj, "melhoria/x", self.copia))

        def vence(raiz, *a, **kw):
            if a[0] == "fetch":
                raise subprocess.TimeoutExpired(["git"], 5)
            return real(raiz, *a, **kw)
        with mock.patch.object(fc, "git", vence):
            self.assertIsNone(fc.head_da_copia(self.proj, "melhoria/x", self.copia))
        self.assertEqual(fc.head_da_copia(self.proj, "melhoria/x", self.copia), self.head)


PASTA_DO_TIPO = {"review": "docs/reviews", "qa": "docs/qa", "revisao-seguranca": "docs/security"}
CONTEXTO_DO_TIPO = {"review": "parecer-review", "qa": "parecer-qa", "revisao-seguranca": "parecer-seguranca"}
ANEXO = {"review": 'escopo: ok (anexo do portão: parecer de tech-lead da própria branch) "docs/reviews/x.md"',
         "qa": 'escopo: ok (anexo do portão: parecer de qa da própria branch) "docs/qa/x.md"',
         "revisao-seguranca": 'escopo: ok (anexo do portão: parecer de seguranca da própria branch) "docs/security/x.md"'}
FORA_QA = 'escopo: fora do declarado no brief "docs/qa/x.md"'


class VoltaComPortaoRetomado(PareceresDepoisDoCodigo):
    """E1.2137 (v049, PRs 1462, 1473 e 1480): a 1.ª rodada com os briefs dos portões selados sobre X1 (o QA reprova); a volta X2
    revisada pelos portões retomados (H2), sem brief selado novo, com os pareceres `commit: X2` publicados (o registro do `parecer
    publicar`). Na develop, `parecer não conferido ou superado` (review e segurança) e `fora do declarado no brief` (QA)."""

    def setUp(self):
        super().setUp()
        with open(self.proj / ".git/info/exclude", "a", encoding="utf-8") as f:
            f.write(".forge/\n")
        self.controle = self.proj / ".forge" / "run"
        self.controle.mkdir(parents=True)
        for papel, etapa, pasta in (("tech-lead", "review", "reviews"), ("qa-engineer", "qa", "qa"), ("security-engineer", "seguranca", "security")):
            self.portao(papel, etapa, f"docs/{pasta}/x.md")
        self.parecer()
        self.parecer("qa", "docs/qa", veredito="reprovado")
        self.primeira = self.parecer("revisao-seguranca", "docs/security")
        self.x2 = self.codigo_depois()

    def autor(self, papel):
        self.selar_copia(f"exemplo-{papel}-2.md", {"Agente destino: forge:node-backend": f"Agente destino: forge:{papel}"}, selar=False)

    def historico(self, linha):
        self.gravar("docs/pedidos/exemplo.md", self.pedido() + f"- 2026-01-01 09:40: {linha}\n")

    def volta(self, tipo, publicar=True, commit=None, pedido="exemplo", veredito="aprovado", tipo_no_texto=None, branch="melhoria/x",
              texto=None):
        """O parecer da volta (`commit:` X2 por padrão) commitado só com a pasta e, com `publicar`, no registro do `parecer publicar`."""
        rel, commit = f"{PASTA_DO_TIPO[tipo]}/x.md", commit or self.x2
        texto = texto or (f"---\ntipo: {tipo_no_texto or tipo}\ncontrato: 1\npedido: {pedido}\nbranch: {branch}\ncommit: {commit}\n"
                          f"parecer: {veredito}\n---\n# parecer da volta\n")
        self.gravar(rel, texto)
        self.git("add", rel)
        sha = self.commit(f"docs({tipo}): parecer da volta")
        if publicar:
            self.publicar(tipo, texto, commit)
        return sha

    def publicar(self, tipo, texto, commit, controle=None):
        linha = {"sha": commit, "contexto": CONTEXTO_DO_TIPO[tipo], "sha256": hashlib.sha256(texto.strip().encode()).hexdigest(),
                 "comentario": 1}
        with open((controle or self.controle) / "pareceres-publicados.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(linha) + "\n")

    def tres_portoes(self):
        return {t: self.volta(t) for t in ("review", "qa", "revisao-seguranca")}

    def confere_os_tres(self, intervalo_de):
        rc, saida = self.conferir()
        self.assertEqual(rc, 0, saida)
        self.assertIn(f"intervalo: {intervalo_de}..", saida)
        for linha in ANEXO.values():
            self.assertIn(linha, saida)

    def test_pr_1473_sem_conferida_aceita_os_publicados(self):
        """O autor é o tech-lead: o review da volta vale com a linha `parecer conferido` dele (E50.6)."""
        self.autor("tech-lead")
        shas = self.tres_portoes()
        self.historico(f"parecer conferido {shas['review']}")
        self.confere_os_tres(self.base)

    def test_pr_1480_volta_desde_a_conferida(self):
        self.autor("tech-lead")
        self.historico(f"entrega conferida {self.primeira}")
        shas = self.tres_portoes()
        self.historico(f"parecer conferido {shas['review']}")
        self.confere_os_tres(self.primeira)

    def test_pr_1462_autor_qa_volta_desde_a_conferida(self):
        self.autor("qa-engineer")
        self.historico(f"entrega conferida {self.primeira}")
        shas = self.tres_portoes()
        self.historico(f"parecer conferido {shas['qa']}")
        self.confere_os_tres(self.primeira)

    def test_sem_publicacao_segue_fora(self):
        self.volta("review", publicar=False)
        self.volta("qa", publicar=False)
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn('escopo: fora (parecer não conferido ou superado) "docs/reviews/x.md"', saida)
        self.assertIn(FORA_QA, saida)

    def test_texto_mudado_depois_da_publicacao_segue_fora(self):
        self.volta("qa")
        self.gravar("docs/qa/x.md", (self.proj / "docs/qa/x.md").read_text(encoding="utf-8") + "linha depois de publicar\n")
        self.git("add", "docs/qa/x.md")
        self.commit("docs(qa): depois")
        self.assert_qa_fora()

    def test_publicado_com_outro_pedido_segue_fora(self):
        self.volta("qa", pedido="outro")
        self.assert_qa_fora()

    def test_publicado_com_outro_tipo_segue_fora(self):
        self.volta("qa", tipo_no_texto="review")
        self.assert_qa_fora()

    def test_publicado_de_outra_branch_segue_fora(self):
        self.volta("qa", branch="melhoria/outra")
        self.assert_qa_fora()

    def test_publicado_sem_veredito_segue_fora(self):
        self.volta("qa", veredito="pendente")
        self.assert_qa_fora()

    def test_publicado_sem_frontmatter_segue_fora(self):
        self.volta("qa", texto="# parecer sem frontmatter\n")
        self.assert_qa_fora()

    def test_commit_curto_segue_fora(self):
        self.volta("qa", commit=self.x2[:7])
        self.assert_qa_fora()

    def test_commit_no_base_sha_segue_fora(self):
        self.volta("qa", commit=self.base)
        self.assert_qa_fora()

    def test_fora_da_etapa_de_codigo_nao_ancora(self):
        """Na etapa pr, o parecer publicado não é anexo do portão (só nas etapas de código, como o selado)."""
        self.selar_copia("exemplo-node-backend-2.md", {"Etapa: codigo": "Etapa: pr"}, selar=False)
        self.volta("qa")
        rc, saida = self.rodar("entrega", "--pedido", "exemplo", "--branch", "melhoria/x", "--etapa", "pr", "--so-leitura")
        self.assertIn(FORA_QA, saida)
        self.assertNotIn(ANEXO["qa"], saida)

    def test_sem_autor_lido_so_com_o_parecer_trazido(self):
        """E50.6: sem autor lido nos briefs de codigo (o conjunto vazio), falha fechada, como o papel autor; com autor de outro papel,
        o publicado ancora."""
        self.volta("qa")
        argumentos = (self.proj, self.base, self.git("rev-parse", "HEAD"), "docs/qa/x.md", "qa", "melhoria/x", ("exemplo", "x"))
        self.assertTrue(fc.parecer_publicado_na_volta(*argumentos, {"node-backend"}, {}))
        self.assertFalse(fc.parecer_publicado_na_volta(*argumentos, set(), {}))

    def test_commit_fora_da_branch_segue_fora(self):
        self.git("switch", "-q", "-c", "lado")
        self.gravar("bin/app", "x\nlado\n")
        self.git("add", "bin/app")
        lado = self.commit("feat: lado")
        self.git("switch", "-q", "melhoria/x")
        self.volta("qa", commit=lado)
        self.assert_qa_fora()

    def test_papel_autor_sem_parecer_trazido_segue_fora(self):
        self.autor("qa-engineer")
        self.volta("qa")
        self.assert_qa_fora()

    def test_registro_por_link_segue_fora(self):
        """A pasta de controle por link recusa o registro (M4.1): o publicado nela não ancora."""
        outra = self.tmp / "outra-run"
        outra.mkdir()
        self.controle.rmdir()
        self.controle.symlink_to(outra)
        self.volta("qa", publicar=False)
        self.publicar("qa", (self.proj / "docs/qa/x.md").read_text(encoding="utf-8"), self.x2, controle=outra)
        self.assert_qa_fora()

    def test_veredito_trocado_sobre_o_mesmo_commit_segue_fora(self):
        self.volta("qa", publicar=False, veredito="reprovado")
        self.volta("qa")
        self.assert_qa_fora()

    def qa_trocado_e_conferido(self, publicar=True, contexto=None):
        """PR 1561 (ENTREGA-PARECER-QA-DO-AUTOR-DA-VOLTA): o qa-engineer autor da volta; o QA reprova X2 e depois aprova o mesmo X2,
        os dois publicados; o Jarvis confere o aprovado (`parecer conferido` do commit dele). Devolve (reprovado, aprovado)."""
        self.autor("qa-engineer")
        reprovado = self.volta("qa", veredito="reprovado")
        aprovado = self.volta("qa", publicar=publicar and not contexto)
        if contexto:  # o registro de outro papel: o mesmo texto e X2, com o contexto do outro portão
            self.publicar(contexto, (self.proj / "docs/qa/x.md").read_text(encoding="utf-8"), self.x2)
        return reprovado, aprovado

    def test_pr_1561_autor_qa_reprova_e_aprova_o_mesmo_commit_conferido(self):
        _, aprovado = self.qa_trocado_e_conferido()
        self.historico(f"parecer conferido {aprovado}")
        rc, saida = self.conferir()
        self.assertEqual(rc, 0, saida)
        self.assertIn(ANEXO["qa"], saida)

    def test_pr_1561_sem_a_linha_conferida_segue_fora(self):
        self.qa_trocado_e_conferido()
        self.assert_qa_fora()

    def test_pr_1561_conferido_do_reprovado_segue_fora(self):
        """O `parecer conferido` de outra versão (o reprovado): o blob do head não é o do P, nada é trazido."""
        reprovado, _ = self.qa_trocado_e_conferido()
        self.historico(f"parecer conferido {reprovado}")
        self.assert_qa_fora()

    def test_pr_1561_sem_registro_do_aprovado_segue_fora(self):
        _, aprovado = self.qa_trocado_e_conferido(publicar=False)
        self.historico(f"parecer conferido {aprovado}")
        self.assert_qa_fora()

    def test_pr_1561_registro_de_outro_papel_segue_fora(self):
        _, aprovado = self.qa_trocado_e_conferido(contexto="review")
        self.historico(f"parecer conferido {aprovado}")
        self.assert_qa_fora()

    def test_pr_1561_texto_mudado_depois_da_publicacao_segue_fora(self):
        """O sha256 do texto do head não é o publicado, ainda que o Jarvis confira o commit do texto mudado."""
        self.qa_trocado_e_conferido()
        self.gravar("docs/qa/x.md", (self.proj / "docs/qa/x.md").read_text(encoding="utf-8") + "linha depois de publicar\n")
        self.git("add", "docs/qa/x.md")
        self.historico(f"parecer conferido {self.commit('docs(qa): depois')}")
        self.assert_qa_fora()

    def test_pr_1561_troca_depois_da_conferida_segue_fora(self):
        """A troca de veredito depois do P (outro arquivo da pasta reprova o mesmo X2) conta: a conferência de P não a leu."""
        _, aprovado = self.qa_trocado_e_conferido()
        self.historico(f"parecer conferido {aprovado}")
        self.outro_arquivo("docs/qa/y.md", f"---\ntipo: qa\ncontrato: 1\npedido: exemplo\nbranch: melhoria/x\ncommit: {self.x2}\n"
                                           "parecer: reprovado\n---\n# troca depois\n")
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertNotIn(ANEXO["qa"], saida)

    def reprovado_em_y_e_aprovado_conferido(self, apagar_antes_de_p):
        """PR 1578 (QA A1, segurança A1): o qa-engineer autor da volta; docs/qa/y.md reprova X2 e sai da pasta antes ou depois do
        `parecer conferido` P do aprovado de X2 em docs/qa/x.md. O diff de P não mostra o y.md: a troca conta desde o Base-sha."""
        self.autor("qa-engineer")
        self.outro_arquivo("docs/qa/y.md", f"---\ntipo: qa\ncontrato: 1\npedido: exemplo\nbranch: melhoria/x\ncommit: {self.x2}\n"
                                           "parecer: reprovado\n---\n# reprovado em outro arquivo\n")
        apagar = lambda: (self.git("rm", "-q", "docs/qa/y.md"), self.commit("docs(qa): tira o y.md"))
        if apagar_antes_de_p:
            apagar()
        aprovado = self.volta("qa")
        self.historico(f"parecer conferido {aprovado}")
        if not apagar_antes_de_p:
            apagar()

    def test_pr_1578_reprovado_em_outro_arquivo_presente_em_p_segue_fora(self):
        self.reprovado_em_y_e_aprovado_conferido(apagar_antes_de_p=False)
        self.assert_qa_fora()

    def test_pr_1578_reprovado_em_outro_arquivo_apagado_antes_de_p_segue_fora(self):
        self.reprovado_em_y_e_aprovado_conferido(apagar_antes_de_p=True)
        self.assert_qa_fora()

    def test_pr_1578_troca_no_proprio_arquivo_depois_de_p_segue_fora(self):
        """Depois de P, o x.md reprova X2 e volta ao texto aprovado (o mesmo blob: P segue trazido); a troca no próprio arquivo de P
        em diante conta."""
        _, aprovado = self.qa_trocado_e_conferido()
        self.historico(f"parecer conferido {aprovado}")
        self.volta("qa", publicar=False, veredito="reprovado")
        self.volta("qa", publicar=False)
        self.assert_qa_fora()

    def rodada_x3(self):
        self.gravar("bin/app", "x\ny\nz\nw\n")
        self.git("add", "bin/app")
        return self.commit("fix: rodada X3")

    def outro_arquivo(self, rel, texto):
        self.gravar(rel, texto)
        self.git("add", rel)
        return self.commit("docs(qa): outro arquivo")

    def guarda(self, nome="docs/qa/x.md"):
        return fc.parecer_publicado_na_volta(self.proj, self.base, self.git("rev-parse", "HEAD"), nome, "qa", "melhoria/x",
                                             ("exemplo", "x"), {"node-backend"}, {})

    def test_s1_aprovado_superado_copiado_para_outro_arquivo_segue_fora(self):
        """Volta 1 (segurança A1, S1): X2 aprovado publicado em x.md; código X3; reprovado publicado de X3 em x.md; o autor copia o
        texto de X2 para y.md. O y.md fica fora (rc 1); o reprovado de X3 em x.md segue anexo do portão."""
        self.volta("qa")
        aprovado = (self.proj / "docs/qa/x.md").read_text(encoding="utf-8")
        self.volta("qa", commit=self.rodada_x3(), veredito="reprovado")
        self.outro_arquivo("docs/qa/y.md", aprovado)
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn('escopo: fora do declarado no brief "docs/qa/y.md"', saida)
        self.assertIn(ANEXO["qa"], saida)
        self.assertFalse(self.guarda("docs/qa/y.md"))
        self.assertTrue(self.guarda())

    def test_versao_de_outra_branch_nao_supera(self):
        """Só a versão com a mesma `branch:` supera: a de `melhoria/x2` (que cita a branch como substring) sobre X3 não tira o X2."""
        self.volta("qa")
        x3 = self.rodada_x3()
        self.outro_arquivo("docs/qa/z.md", f"---\ntipo: qa\ncontrato: 1\npedido: exemplo\nbranch: melhoria/x2\ncommit: {x3}\n"
                                           "parecer: reprovado\n---\n# outra branch\n")
        self.assertTrue(self.guarda())

    def test_commit_curto_de_outra_versao_nao_supera(self):
        """Só o `commit:` sha40 supera; o curto (não é rodada de portão) não tira o X2."""
        self.volta("qa")
        x3 = self.rodada_x3()
        self.outro_arquivo("docs/qa/z.md", f"---\ntipo: qa\ncontrato: 1\npedido: exemplo\nbranch: melhoria/x\ncommit: {x3[:12]}\n"
                                           "parecer: reprovado\n---\n# curto\n")
        self.assertTrue(self.guarda())

    def test_versao_sem_frontmatter_nao_supera(self):
        """O registro sem frontmatter que cita a branch (o de bug do QA) não supera nem quebra a leitura."""
        self.volta("qa")
        self.outro_arquivo("docs/qa/bugs/b1.md", f"# bug na melhoria/x\ncommit: {self.rodada_x3()}\n")
        self.assertTrue(self.guarda())

    def test_commit_desconhecido_de_outra_versao_supera(self):
        """O `merge-base` que falha (o sha40 fora do repositório) conta como superado (falha fechada)."""
        self.volta("qa")
        self.outro_arquivo("docs/qa/z.md", "---\ntipo: qa\ncontrato: 1\npedido: exemplo\nbranch: melhoria/x\ncommit: " + "e" * 40 +
                                           "\nparecer: reprovado\n---\n# desconhecido\n")
        self.assertFalse(self.guarda())

    def test_superado_com_git_que_falha_conta_como_superado(self):
        """O `rev-list` que falha (o `de` que não resolve) e o `grep` que falha (código 2) contam como superado."""
        self.volta("qa")
        head = self.git("rev-parse", "HEAD")
        self.assertFalse(fc.superado_na_pasta(self.proj, self.base, head, self.x2, "melhoria/x", "qa"))
        self.assertTrue(fc.superado_na_pasta(self.proj, "f" * 40, head, self.x2, "melhoria/x", "qa"))
        original = fc.git

        for falha in ("rev-list", "grep"):
            def so_um_falha(raiz, *args, falha=falha, **kw):
                return (2 if falha == "grep" else 128, "") if args[:1] == (falha,) else original(raiz, *args, **kw)
            fc.git = so_um_falha
            try:
                self.assertTrue(fc.superado_na_pasta(self.proj, self.base, head, self.x2, "melhoria/x", "qa"), falha)
            finally:
                fc.git = original

    def test_s2_cr_no_fechamento_do_frontmatter_segue_fora(self):
        """Volta 1 (segurança A2, S2): o reprovado publicado de X2 com `parecer: aprovado` no corpo; o autor commita o texto com CR no
        lugar do LF antes do `---`. O selo e o frontmatter leem o texto normalizado (reprovado); o bruto lê aprovado: guarda False."""
        publicado = (f"---\ntipo: qa\ncontrato: 1\npedido: exemplo\nbranch: melhoria/x\ncommit: {self.x2}\nparecer: reprovado\n---\n"
                     "parecer: aprovado\n---\n# corpo\n")
        self.publicar("qa", publicado, self.x2)
        self.volta("qa", publicar=False, texto=publicado.replace("reprovado\n---", "reprovado\r---", 1))
        self.assertFalse(self.guarda())
        self.assertEqual(fc.ler_frontmatter(publicado)[0]["parecer"], "reprovado")

    def test_frontmatter_que_o_cr_muda_segue_fora(self):
        """O CR no lugar do LF antes do `commit:`: o texto normalizado é o publicado, mas o bruto lê outra `branch:` (o
        `veredito_trocado` não o vê); o frontmatter diferente nos dois não ancora."""
        publicado = (f"---\ntipo: qa\ncontrato: 1\npedido: exemplo\nbranch: melhoria/x\ncommit: {self.x2}\nparecer: aprovado\n---\n"
                     "# corpo\n")
        self.publicar("qa", publicado, self.x2)
        self.volta("qa", publicar=False, texto=publicado.replace("melhoria/x\ncommit", "melhoria/x\rcommit", 1))
        self.assertFalse(self.guarda())

    def test_crlf_publicado_normalizado_ancora(self):
        """O CRLF do texto commitado não muda o frontmatter nem o selo (o normalizado): ancora."""
        publicado = (f"---\ntipo: qa\ncontrato: 1\npedido: exemplo\nbranch: melhoria/x\ncommit: {self.x2}\nparecer: aprovado\n---\n"
                     "# corpo\n")
        self.publicar("qa", publicado, self.x2)
        self.volta("qa", publicar=False, texto=publicado.replace("\n", "\r\n"))
        self.assertTrue(self.guarda())

    def assert_qa_fora(self):
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn(FORA_QA, saida)
        self.assertNotIn(ANEXO["qa"], saida)


if __name__ == "__main__":
    unittest.main()
