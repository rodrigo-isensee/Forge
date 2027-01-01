"""v052 E900.947: a dispensa do dia a dia lê o parecer e o uso como as outras ferramentas (só aperta). O arquivo fora do que o
`so_pareceres_a_frente` do forge-check ou o `e_parecer` aceitam, depois do status achado, pede o rótulo; o comentário
apontado por mais de um status não vale (`repetido`); e a conferência do uso vê as formas indiretas de um nome de DINAMICOS."""
import ast
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_catraca_so_quando_afrouxa as dispensa  # noqa: E402

catraca = dispensa.catraca
HOOK = dispensa.HOOK


def usos(codigo):
    return catraca._usos(ast.parse(codigo))


class DispensaIgual(unittest.TestCase):
    """Só os ajudantes do módulo da dispensa, sem herdar os testes dele."""
    setUp = dispensa.SoQuandoAfrouxa.setUp
    endurece = dispensa.SoQuandoAfrouxa.endurece
    head = dispensa.SoQuandoAfrouxa.head
    publica = dispensa.SoQuandoAfrouxa.publica
    resta = dispensa.SoQuandoAfrouxa.resta
    pede = dispensa.SoQuandoAfrouxa.pede

    def dispensado(self):
        self.assertNotIn(dispensa.protegido(HOOK), self.resta())

    def depois_do_parecer(self, *arquivos):
        """O status no Revisar-sha e, depois dele, um commit com `arquivos`."""
        self.setUp()
        self.endurece()
        self.publica()
        for arquivo in arquivos:
            self.repo.escreve(arquivo, "texto\n")
        self.repo.commit()
        self.gh.pr["headRefOid"] = self.head()

    def test_pasta_recusada_depois_do_parecer_pede_o_rotulo(self):
        pastas = catraca.forge_pareceres().PASTAS_SEM_PARECER
        self.assertGreaterEqual(len(pastas), 2)
        for arquivo in (*(p + "v1.md" for p in pastas), "docs/security/Aceites/v1.md", "docs/security/ameacas-b/v1.md",
                        "docs/reviews/_modelo.md"):
            with self.subTest(arquivo):
                self.depois_do_parecer("docs/security/v1.md", arquivo)
                self.pede()

    def test_a_lista_e_a_do_forge_check(self):
        """Pasta nova na lista que o forge-check lê (a do forge_pareceres, v052 E900.1551) passa a valer aqui sem mudar a catraca."""
        fc = catraca.forge_check()
        self.depois_do_parecer("docs/security/nova/v1.md")
        self.dispensado()
        with mock.patch.object(fc.modulo_do_bin("forge_pareceres"), "SUBPASTAS_RECUSADAS", ("nova",)), \
                mock.patch.object(catraca, "forge_check", return_value=fc):
            self.pede()

    def test_parecer_apagado_ou_link_depois_do_status_pede_o_rotulo(self):
        for nome, muda in (("apagado", lambda p: p.unlink()), ("link", lambda p: (p.unlink(), p.symlink_to("v2.md")))):
            with self.subTest(nome):
                self.setUp()
                self.endurece()
                self.repo.escreve("docs/qa/v1.md", "texto\n")
                self.repo.commit()
                self.publica()
                muda(self.repo.dir / "docs/qa/v1.md")
                self.repo.commit()
                self.gh.pr["headRefOid"] = self.head()
                self.pede()

    def test_pasta_aceita_so_nas_outras_ferramentas_continua_fora(self):
        """Só aperta: docs/devops/ é parecer para o forge-check e nunca foi para a dispensa."""
        self.depois_do_parecer("docs/devops/v1.md")
        self.pede()

    def test_parecer_comum_depois_do_status_mantem_a_dispensa(self):
        self.depois_do_parecer(*(p + "v1.md" for p in catraca.PARECERES))
        self.dispensado()

    def test_status_antigo_regravado_depois_do_reprovado_pede_o_rotulo(self):
        self.endurece()
        self.publica()
        antigo = self.gh.statuses[self.head()][0]
        self.dispensado()
        self.publica(veredito="reprovado")
        self.pede()
        self.gh.statuses[self.head()].insert(0, {**antigo, "id": 999, "created_at": "2026-01-02T00:00:00Z"})
        self.pede()

    def test_reprovado_mais_novo_num_commit_anterior_segue_valendo(self):
        """Só aperta: a pasta recusada entre os dois commits não esconde o reprovado mais novo que a busca já via."""
        for arquivo in ("docs/security/v1.md", "docs/security/ameacas/v1.md"):
            with self.subTest(arquivo):
                self.setUp()
                self.endurece()
                anterior = self.head()
                self.repo.escreve(arquivo, "texto\n")
                self.repo.commit()
                self.publica()
                self.gh.pr["headRefOid"] = self.head()
                self.dispensado()
                self.publica(veredito="reprovado", sha=anterior)
                self.pede()

    def test_uso_indireto_novo_no_hook_pede_o_rotulo(self):
        """Pelo caminho inteiro, com o módulo já importado na base."""
        for nome, codigo in (("processo", "os.posix_spawn('/bin/true', ['true'], {})\n"),
                             ("reflexao", "decide.__globals__['__builtins__']\n")):
            with self.subTest(nome):
                self.setUp()
                self.endurece()
                self.repo.escreve(HOOK, dispensa.CODIGO + codigo)
                self.repo.commit()
                self.publica()
                self.pede()


class Usos(unittest.TestCase):
    def test_formas_indiretas_contam(self):
        for codigo, nome in (("os.posix_spawn(a, b, c)", "posix_spawn"), ("os.posix_spawnp(a, b, c)", "posix_spawnp"),
                             ("os.fork()", "fork"), ("pty.forkpty()", "forkpty"), ("os.startfile(a)", "startfile"),
                             ("asyncio.create_subprocess_exec(a)", "create_subprocess_exec"),
                             ("asyncio.create_subprocess_shell(a)", "create_subprocess_shell"),
                             ("f.__globals__", "__globals__"), ("q.f_globals", "f_globals"), ("q.f_locals", "f_locals"),
                             ("q.f_builtins", "f_builtins"), ("c.__subclasses__()", "__subclasses__"),
                             ("operator.attrgetter(a)", "attrgetter"), ("operator.methodcaller(a)", "methodcaller"),
                             ("l.exec_module(m)", "exec_module"), ("l.load_module(m)", "load_module"),
                             ("x['__builtins__']", "indireto __builtins__"), ("x['system'](a)", "indireto system"),
                             ("from os import system as s", "indireto system"),
                             ("from os import path, posix_spawn as p", "indireto posix_spawn"),
                             ("match os:\n    case object(system=s):\n        pass", "indireto system")):
            with self.subTest(codigo):
                self.assertEqual(usos(codigo)[nome], 1)

    def test_trocar_a_forma_indireta_pela_direta_e_uso_a_mais(self):
        """Só aperta: a forma indireta que já estava na base não cobre o uso direto novo."""
        for antes, depois in (("x['open']", "open(x)"), ("from os import system as s", "from os import path as s\nos.system(x)")):
            with self.subTest(antes):
                self.assertFalse(usos(depois) <= usos(antes))

    def test_texto_e_nome_comum_nao_contam(self):
        """O hook lista estes nomes como dado: o texto solto e a definição própria não são uso."""
        for codigo in ("X = {'system', 'exec'}", "x['chave']", "x[0]", "x[a:b]", "from os import path as p", "def run(a):\n    pass"):
            with self.subTest(codigo):
                self.assertEqual([u for u in usos(codigo) if not u.startswith("import ")], [])

    def test_o_que_contava_segue_contando(self):
        self.assertEqual(dict(usos("import os\nfrom json import dumps\nos.system(eval(a))\neval(b)")),
                         {"import os": 1, "import json": 1, "system": 1, "eval": 2})


if __name__ == "__main__":
    unittest.main()
