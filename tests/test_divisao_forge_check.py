"""O-MOV (E1.1579, v049): o oráculo do movimento puro da divisão do `bin/forge-check` em módulos `bin/forge_check_<assunto>.py`.

Obrigação: plano `docs/arquitetura/plano-dividir-forge-check.md` (v048, 29/11), seção 6, itens 1 a 4, e P5. Um PR da divisão só pode
mover código: `conferir_movimento(base, head, camadas, alterados)` lê as duas árvores no git (só leitura, `ast`, biblioteca padrão,
sem rede) e devolve as falhas, cada uma abrindo com o item do contrato que falhou. Não importa nem executa o `bin/forge-check`.

  1. movido igual: cada `def`, `class` e atribuição de topo da base aparece uma vez só no HEAD, com o mesmo texto; só o que o
     `ALTERADOS` deste arquivo declara, com motivo, pode mudar de texto;
  2. nome solto: nome lido dentro de função que não é local, nem definido ou importado no topo do arquivo, nem builtin;
  3. grafo: módulo só importa os que estão abaixo dele em `CAMADAS`; nenhum importa o `forge-check`;
  4. superfície: nome público do `forge-check` da base continua atributo do `forge-check` do HEAD, e nome que um consumidor troca por
     `fc.<nome> = ...` (a catraca e o hook `agentes`) não passa a ser lido por função de outro módulo, onde a troca deixaria de valer.

Aproximações do item 2 (cada uma aceita nome a mais, nunca recusa nome certo): variável de compreensão conta como local da função
inteira; anotação não é lida; corpo de classe dentro de função não abre escopo próprio.
Fora de alcance: o comportamento (a suíte), o `ConferirTodas` dos mutantes e o tamanho do PR (H1)."""
import ast
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_git_herdado  # noqa: E402
from apoio_divisao_forge_check import (ALTERADOS, CAMADAS, FORGE_CHECK, PREFIXO, RAIZ, _definicoes, _fontes, _git,  # noqa: E402
                                       conferir_movimento, nomes_trocados_por_fora)
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401  (guarda do .git/config comum)


# ---------------------------------------------------------------------------------------------------------------------------------

BASE_FC = '''import os
LIMITE = 10


def somar(a, b):
    return a + b


def _interna(x):
    return x


def dobrar(x):
    return somar(x, x) + LIMITE


class Caixa:
    def vazia(self):
        return not os.environ
'''
MOD_BASE = '''LIMITE = 10


def somar(a, b):
    return a + b
'''
MOD_CAIXA = '''import os


class Caixa:
    def vazia(self):
        return not os.environ
'''
HEAD_FC = '''import os
from forge_check_base import LIMITE, somar


def _interna(x):
    return x


def dobrar(x):
    return somar(x, x) + LIMITE


from forge_check_pr import Caixa  # reexporta
'''
# O brinquedo com a conta de topo movida para forge_check_base e a classe para forge_check_pr: a forma de um movimento certo.
MOD_PR = MOD_CAIXA.replace("import os\n", "import os\nfrom forge_check_base import somar  # noqa: F401\n")


class Repo:
    """Repositório git temporário com um commit por `commitar`; `fonte(i)` devolve `(raiz, sha)` do i-ésimo."""

    def __init__(self, caso):
        self._t = tempfile.TemporaryDirectory()
        caso.addCleanup(self._t.cleanup)
        self.raiz = Path(self._t.name)
        self.env = sem_git_herdado(GIT_CONFIG_GLOBAL="/dev/null", GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t",
                                   GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t", HOME=str(self.raiz))
        self._rodar("init", "-q", "-b", "main")
        self.shas = []

    def _rodar(self, *args):
        return subprocess.run(["git", "-C", str(self.raiz), *args], env=self.env, capture_output=True, text=True, check=True,
                              timeout=60).stdout.strip()

    def commitar(self, arquivos):
        """Um commit cujo bin/ e demais pastas são exatamente `arquivos` ({caminho: texto})."""
        for caminho in self.raiz.rglob("*"):
            if caminho.is_file() and ".git" not in caminho.parts:
                caminho.unlink()
        for caminho, texto in arquivos.items():
            (self.raiz / caminho).parent.mkdir(parents=True, exist_ok=True)
            (self.raiz / caminho).write_text(texto, encoding="utf-8")
        self._rodar("add", "-A")
        self._rodar("commit", "-q", "--allow-empty", "-m", "c")
        self.shas.append(self._rodar("rev-parse", "HEAD"))
        return (self.raiz, self.shas[-1])


def arvore(fc, **modulos):
    """Arquivos de bin/ de um estado: `forge-check` e `forge_check_<x>.py` dos `modulos` (nome sem prefixo)."""
    return {"bin/forge-check": fc, **{f"bin/{PREFIXO}{n}.py": t for n, t in modulos.items()}}


def movimento(caso, antes, depois, **extra):
    repo = Repo(caso)
    return repo.commitar(antes), repo.commitar(depois)


class Contrato(unittest.TestCase):
    """CA: o oráculo cai pelo item certo e só por ele (a mensagem abre com `item n`)."""

    def conferir(self, antes, depois, alterados=None, patches=(), camadas=CAMADAS, extras=None):
        b, h = movimento(self, antes, {**depois, **(extras or {})})
        return conferir_movimento(b, h, camadas, alterados or {}, patches)

    def itens(self, falhas):
        return sorted({f.split(" ")[1] for f in falhas})

    def cai(self, falhas, item, trecho):
        self.assertEqual(self.itens(falhas), [item], falhas)
        self.assertTrue(any(trecho in f for f in falhas), falhas)

    # movimento certo -------------------------------------------------------------------------------------------------------------

    def movimento_certo(self):
        return (arvore(BASE_FC), arvore(HEAD_FC, base=MOD_BASE, pr=MOD_PR))

    def test_movimento_certo_passa_e_nada_movido_passa(self):  # o caminho feliz: a base de hoje também passa
        antes, depois = self.movimento_certo()
        self.assertEqual(self.conferir(antes, depois), [])
        self.assertEqual(self.conferir(antes, antes), [])

    # item 1 ----------------------------------------------------------------------------------------------------------------------

    def test_item1_funcao_movida_com_operando_mudado_cai(self):
        antes, depois = self.movimento_certo()
        depois["bin/forge_check_base.py"] = MOD_BASE.replace("a + b", "a - b")
        self.cai(self.conferir(antes, depois), "1", "somar mudou de texto")

    def test_item1_funcao_duplicada_nos_dois_arquivos_cai(self):
        antes, depois = self.movimento_certo()
        depois["bin/forge-check"] = HEAD_FC + "\n\ndef somar(a, b):\n    return a + b\n"
        self.cai(self.conferir(antes, depois), "1", "somar está em 2 lugares")

    def test_item1_funcao_que_sumiu_cai(self):
        antes, depois = self.movimento_certo()
        depois["bin/forge_check_base.py"] = "LIMITE = 10\n"
        falhas = self.conferir(antes, depois)
        self.assertIn("item 1 (movido igual): somar sumiu do HEAD", falhas)

    def test_item1_atribuicao_de_topo_alterada_cai(self):
        antes, depois = self.movimento_certo()
        depois["bin/forge_check_base.py"] = MOD_BASE.replace("LIMITE = 10", "LIMITE = 11")
        self.cai(self.conferir(antes, depois), "1", "LIMITE mudou de texto")

    def test_item1_decorador_mudado_cai(self):
        antes = arvore("import functools\n\n\n@functools.lru_cache(maxsize=1)\ndef f():\n    return 1\n")
        depois = arvore("import functools\nfrom forge_check_base import f\n",
                        base="import functools\n\n\n@functools.lru_cache(maxsize=2)\ndef f():\n    return 1\n")
        self.cai(self.conferir(antes, depois), "1", "f mudou de texto")

    def test_item1_nome_alterado_declarado_com_motivo_passa(self):
        antes, depois = self.movimento_certo()
        depois["bin/forge_check_base.py"] = MOD_BASE.replace("a + b", "a - b")
        self.assertEqual(self.conferir(antes, depois, {"somar": "P1: a soma vira diferença (teste)"}), [])

    def test_item1_declarado_sem_motivo_ou_que_nao_existe_cai(self):
        antes, depois = self.movimento_certo()
        depois["bin/forge_check_base.py"] = MOD_BASE.replace("a + b", "a - b")
        self.assertIn("item 1 (movido igual): o nome somar está em alterados sem motivo", self.conferir(antes, depois, {"somar": "  "}))
        self.assertIn("item 1 (movido igual): o nome somar está em alterados sem motivo", self.conferir(antes, depois, {"somar": None}))
        self.assertIn("item 1 (movido igual): o nome fantasma está em alterados e não existe na base",
                      self.conferir(antes, antes, {"fantasma": "motivo"}))

    def test_item1_declarado_nao_dispensa_duplicata(self):
        antes, depois = self.movimento_certo()
        depois["bin/forge-check"] = HEAD_FC + "\n\ndef somar(a, b):\n    return a - b\n"
        self.cai(self.conferir(antes, depois, {"somar": "motivo"}), "1", "somar está em 2 lugares")

    def test_item1_arquivo_que_nao_compila_cai_sem_excecao(self):
        antes, depois = self.movimento_certo()
        depois["bin/forge_check_base.py"] = "def somar(:\n"
        self.cai(self.conferir(antes, depois), "1", "head:forge_check_base não compila")

    def test_item1_sem_forge_check_na_base_ou_no_head_cai_sem_excecao(self):
        ok = arvore(BASE_FC)
        self.cai(self.conferir({"bin/outro": "x"}, ok), "1", "a base não tem")
        self.cai(self.conferir(ok, {"bin/outro": "x"}), "1", "o HEAD não tem")

    # item 2 ----------------------------------------------------------------------------------------------------------------------

    def test_item2_nome_que_ficou_no_forge_check_cai(self):  # o movimento esqueceu o import da constante
        antes = arvore("LIMITE_NOVO = 1\n\n\ndef somar(a, b):\n    return a + b + LIMITE_NOVO\n")
        depois = arvore("LIMITE_NOVO = 1\nfrom forge_check_base import somar\n", base="def somar(a, b):\n    return a + b + LIMITE_NOVO\n")
        self.cai(self.conferir(antes, depois), "2", "forge_check_base:2 lê LIMITE_NOVO")

    def test_item2_nome_local_argumento_builtin_importado_global_e_closure_passam(self):
        codigo = ("import os\nfrom pathlib import Path as P\nESTADO = None\n\n\ndef f(a, *r, k=len, **kw):\n    global ESTADO, NOVO\n"
                  "    import json as j\n    x = [y for y in r]\n    ESTADO = NOVO = 1\n\n    def g():\n        return a, x, j, P, os, NOVO, k\n"
                  "    try:\n        pass\n    except OSError as erro:\n        print(erro, kw, len(x))\n    return g, (lambda z: z + a)\n")
        self.assertEqual(self.conferir(arvore(codigo), arvore(codigo)), [])

    def test_item2_nome_lido_so_depois_de_definido_no_topo_passa_e_import_estrela_cai(self):
        self.assertEqual(self.conferir(arvore("def f():\n    return g()\n\n\ndef g():\n    return 1\n"),
                                       arvore("def f():\n    return g()\n\n\ndef g():\n    return 1\n")), [])
        base = arvore("def f():\n    return 1\n")
        self.cai(self.conferir(base, {**base, "bin/forge_check_base.py": "from os import *\n"}), "2", "importa com *")

    def test_item2_nome_em_funcao_dentro_de_classe_e_lambda_cai(self):
        codigo = "class C:\n    def m(self):\n        return solto\n"
        self.cai(self.conferir(arvore(codigo), arvore(codigo)), "2", "lê solto")
        codigo = "f = lambda: solto\n"
        self.cai(self.conferir(arvore(codigo), arvore(codigo)), "2", "lê solto")

    # item 3 ----------------------------------------------------------------------------------------------------------------------

    def com_modulos(self, **modulos):
        antes = arvore(BASE_FC)
        return antes, arvore(HEAD_FC, base=MOD_BASE, pr=MOD_PR, **modulos)

    def test_item3_modulo_que_importa_camada_acima_cai(self):
        antes, depois = self.movimento_certo()
        depois["bin/forge_check_base.py"] = "from forge_check_pr import Caixa\n" + MOD_BASE
        self.cai(self.conferir(antes, depois), "3", "forge_check_base:1 importa forge_check_pr")

    def test_item3_modulo_que_importa_o_forge_check_cai_de_qualquer_jeito(self):
        antes, depois = self.movimento_certo()
        for forma in ("import forge_check\n", "from forge_check import x\n", "import importlib\nimportlib.import_module('forge-check')\n",
                      "modulo_do_bin('forge-check')\n"):
            depois["bin/forge_check_pr.py"] = MOD_PR + forma
            falhas = [f for f in self.conferir(antes, depois) if f.startswith("item 3")]
            self.assertTrue(any("importa o forge-check" in f for f in falhas), (forma, falhas))

    def test_item3_ciclo_entre_dois_modulos_cai_pelo_que_sobe(self):
        antes, depois = self.movimento_certo()
        depois["bin/forge_check_base.py"] = "from forge_check_pr import Caixa\n" + MOD_BASE
        depois["bin/forge_check_pr.py"] = MOD_PR + "from forge_check_base import LIMITE\n"
        falhas = self.conferir(antes, depois)
        self.assertEqual(self.itens(falhas), ["3"])
        self.assertEqual(len([f for f in falhas if "importa forge_check_pr" in f]), 1, falhas)  # só a ponta que sobe
        self.assertFalse(any("forge_check_pr:" in f and "importa forge_check_base" in f for f in falhas), falhas)

    def test_item3_importar_a_si_mesmo_cai(self):
        antes, depois = self.movimento_certo()
        depois["bin/forge_check_pr.py"] = MOD_PR + "import forge_check_pr\n"
        self.cai(self.conferir(antes, depois), "3", "importa forge_check_pr")

    def test_item3_importacao_dentro_de_funcao_conta(self):
        antes, depois = self.movimento_certo()
        depois["bin/forge_check_base.py"] = MOD_BASE + "\n\ndef tarde():\n    from forge_check_pr import Caixa\n    return Caixa\n"
        self.cai(self.conferir(antes, depois), "3", "importa forge_check_pr")

    def test_item3_modulo_fora_de_camadas_ou_importado_sem_estar_cai(self):
        antes, depois = self.movimento_certo()
        self.cai(self.conferir(antes, depois, extras={"bin/forge_check_novo.py": "X = 1\n"}), "3", "forge_check_novo não está em CAMADAS")
        depois["bin/forge_check_pr.py"] = MOD_PR + "import forge_check_novo\n"
        self.cai(self.conferir(antes, depois, extras={"bin/forge_check_novo.py": "X = 1\n"}), "3", "importa forge_check_novo")

    def test_item3_modulo_que_ja_existia_na_base_fora_de_camadas_passa_mas_nao_importa_o_forge_check(self):  # ex.: o cache do brief (PR 1408)
        antes, depois = self.movimento_certo()
        existente = {"bin/forge_check_brief_cache.py": "from forge_check_base import somar\n\n\ndef g():\n    return somar(1, 2)\n"}
        depois["bin/forge_check_pr.py"] = MOD_PR + "import forge_check_brief_cache\n"  # camada que importa o módulo fora da ordem
        self.assertEqual(self.conferir({**antes, **existente}, {**depois, **existente}), [])
        existente["bin/forge_check_brief_cache.py"] += "import forge_check\n"
        self.cai(self.conferir({**antes, **existente}, {**depois, **existente}), "3", "forge_check_brief_cache:")

    def test_item3_importar_camada_abaixo_passa(self):
        antes, depois = self.movimento_certo()
        self.assertIn("from forge_check_base import somar", depois["bin/forge_check_pr.py"])
        self.assertEqual(self.conferir(antes, depois), [])

    # item 4 ----------------------------------------------------------------------------------------------------------------------

    def test_item4_nome_publico_que_deixa_de_ser_atributo_cai(self):
        antes, depois = self.movimento_certo()
        depois["bin/forge-check"] = HEAD_FC.replace("from forge_check_base import LIMITE, somar", "from forge_check_base import somar")
        depois["bin/forge-check"] = depois["bin/forge-check"].replace(" + LIMITE", "")
        falhas = self.conferir(antes, depois)
        self.assertIn("item 4 (superfície): LIMITE era atributo público do forge-check da base e deixou de ser no HEAD", falhas)

    def test_item4_nome_privado_que_some_nao_e_superficie(self):  # só o item 1 o acusa; o item 4 fala de nome público
        antes, depois = self.movimento_certo()
        depois["bin/forge-check"] = depois["bin/forge-check"].replace("def _interna(x):\n    return x\n\n\n", "")
        self.assertEqual(self.conferir(antes, depois), ["item 1 (movido igual): _interna sumiu do HEAD"])

    def test_item4_o_furo_da_catraca_troca_exigidos_antes_de_cmd_pr(self):  # tests/catraca.py :2536: fc.exigidos_do_pr = exigidos
        antes = arvore("def exigidos_do_pr():\n    return 1\n\n\ndef cmd_pr():\n    return exigidos_do_pr()\n")
        movido = arvore("from forge_check_pr import exigidos_do_pr, cmd_pr\n",
                        pr="def exigidos_do_pr():\n    return 1\n\n\ndef cmd_pr():\n    return exigidos_do_pr()\n")
        falhas = self.conferir(antes, movido, patches={"exigidos_do_pr"})
        self.cai(falhas, "4", "exigidos_do_pr é trocado em fc")
        self.assertEqual(self.conferir(antes, movido), [])  # sem consumidor que troque, o movimento é puro: o furo é do patch

    def test_item4_o_furo_do_hook_agentes_troca_e_ancestral_e_sha_do_commit(self):  # hooks/agentes.py :1400
        antes = arvore("def e_ancestral():\n    return 1\n\n\ndef sha_do_commit():\n    return 2\n\n\ndef brief_vencido():\n"
                       "    return e_ancestral(), sha_do_commit()\n")
        movido = arvore("from forge_check_pareceres import e_ancestral, sha_do_commit, brief_vencido\n",
                        base="def e_ancestral():\n    return 1\n\n\ndef sha_do_commit():\n    return 2\n",
                        pareceres="from forge_check_base import e_ancestral, sha_do_commit\n\n\ndef brief_vencido():\n"
                                  "    return e_ancestral(), sha_do_commit()\n")
        # o brief_vencido foi movido para a camada acima da que tem os dois nomes: ainda assim os lê pelo import do próprio módulo
        # (a troca em fc não o alcança); sem o `from`, seria também nome solto
        falhas = self.conferir(antes, movido, patches={"e_ancestral", "sha_do_commit"})
        self.assertEqual(self.itens(falhas), ["4"], falhas)
        self.assertEqual(len([f for f in falhas if "a troca deixa de valer" in f]), 2, falhas)

    def test_item4_leitura_do_proprio_forge_check_de_nome_trocado_passa(self):  # o patch vale onde o nome ainda é lido no forge-check
        antes = arvore("def e_ancestral():\n    return 1\n\n\ndef brief_vencido():\n    return e_ancestral()\n")
        self.assertEqual(self.conferir(antes, antes, patches={"e_ancestral"}), [])

    def test_item4_o_scanner_acha_os_nomes_que_a_catraca_e_o_hook_trocam(self):
        repo = Repo(self)
        fonte = repo.commitar({"tests/catraca.py": "def exigir(fc):\n    fc.exigidos_do_pr = 1\n    fc.cmd_pr(2)\n    fc.x == 3\n",
                               "hooks/agentes.py": "class G:\n    def __enter__(self):\n        self.fc.e_ancestral, self.fc.sha_do_commit = 1, 2\n"
                                                   "        outro.nao_e_fc = 3\n"})
        self.assertEqual(nomes_trocados_por_fora(fonte, ["tests/catraca.py", "hooks/agentes.py", "hooks/ausente.py"]),
                         {"exigidos_do_pr", "e_ancestral", "sha_do_commit"})


class BaseReal(unittest.TestCase):
    """CA (E1.1579): na base de hoje, sem os módulos de camada, nada foi movido e o oráculo passa; com ele o PR P5 e cada movimento se provam."""

    def test_o_repositorio_real_em_relacao_a_base_de_comparacao(self):
        try:
            base = _git(RAIZ, "merge-base", "HEAD", "origin/develop").strip()
        except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
            self.skipTest("sem `git merge-base HEAD origin/develop`: busque a develop (`git fetch origin develop`) para o oráculo O-MOV rodar")
        inicio = time.monotonic()
        fonte_base, fonte_head = (RAIZ, base), (RAIZ, "HEAD")
        antes = _fontes(fonte_base)
        self.assertIn(FORGE_CHECK, antes)
        # guarda contra suíte vazia: a base de hoje tem ~560 def/class de topo no forge-check (plano, seção 1)
        topo = _definicoes(ast.parse(antes[FORGE_CHECK]), antes[FORGE_CHECK])
        self.assertGreaterEqual(len(topo), 500, "o forge-check da base tem menos de 500 definições de topo: o oráculo não leu o arquivo certo")
        patches = nomes_trocados_por_fora(fonte_head, ["tests/catraca.py", *sorted(p for p in _git(RAIZ, "ls-tree", "--name-only", "HEAD", "hooks/").split("\n") if p.endswith(".py"))])
        self.assertTrue({"exigidos_do_pr", "e_ancestral", "sha_do_commit"} <= patches,
                        f"o scanner deixou de achar os furos conhecidos (catraca e hook agentes): {sorted(patches)}")
        falhas = conferir_movimento(fonte_base, fonte_head, CAMADAS, ALTERADOS, patches)
        self.assertEqual(falhas, [], "O-MOV: o PR não é movimento puro:\n" + "\n".join(falhas))
        print(f"O-MOV real: {time.monotonic() - inicio:.2f}s, {len(topo)} definições de topo na base", file=sys.stderr)


class ListaDeCamadas(unittest.TestCase):
    def test_camadas_sem_repeticao_e_com_o_prefixo(self):  # AR-1: a lista é o operando do item 3
        self.assertGreaterEqual(len(CAMADAS), 14)
        self.assertEqual(len(CAMADAS), len(set(CAMADAS)))
        self.assertTrue(all(c.startswith(PREFIXO) for c in CAMADAS))
        self.assertEqual(CAMADAS[0], "forge_check_base")  # o que não depende de nada vem primeiro


if __name__ == "__main__":
    unittest.main()
