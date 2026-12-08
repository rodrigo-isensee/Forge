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

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_selo_e_entrega import FORGE_CHECK, Repositorio, fc  # noqa: E402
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

    def conferir(self, raiz=None, branch="melhoria/x"):
        r = subprocess.run([sys.executable, str(FORGE_CHECK), "--raiz", str(raiz or self.proj), "entrega", "--pedido", "exemplo",
                            "--branch", branch, "--etapa", "codigo", "--sem-gravar"], capture_output=True, text=True, env=self.env,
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


if __name__ == "__main__":
    unittest.main()
