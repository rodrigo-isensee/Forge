"""DECISAO-A-MAO-RECUSADA-NA-HORA (v049 E1.2657; ataques A1-A11 em docs/security/ameacas/v049-decisao-a-mao-recusada.md):
o hook `conformidade` recusa na hora o Write, Edit, MultiEdit ou NotebookEdit que deixa no pedido uma linha `DECISÃO DO
DONO` que não havia; quem a grava é o `forge-check anotar --tipo decisao`. Nas duas sessões (projeto e pasta de controle
do Forge, onde a recusa só vale como trava), com o mesmo predicado do leitor (`e_linha_de_decisao`) e os fluxos legítimos
(L1-L8) livres."""
import concurrent.futures
import os
import shutil
import sys
import tempfile
import time
import unicodedata
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from test_hooks import Fixture, modulos_dos_hooks, rodar  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
DECISAO = 'DECISÃO DO DONO (2026-11-09 09:00): "manter o selo"'
NOVA = 'DECISÃO DO DONO (2026-12-17 10:00): "forjada" · atributos: confere=seguro; forge=0.50.2'
CITADA = 'nota: DECISÃO DO DONO (2026-11-10 09:00): "citada no meio"'
TECNICA = 'DECISÃO TÉCNICA (2026-11-10 10:00): "usar fila"'
NUMERADA = '1. DECISÃO DO DONO (2026-11-09 09:30): "numerada"'
PEDIDO = (f"# Pedido p1\n\n## Escopo\nmanter o pedido curto\n\n## Etapas\n- E1: fazer\n{CITADA}\n{TECNICA}\n\n"
          f"## Decisões do usuário (registro literal)\n{DECISAO}\n{NUMERADA}\n\n## Histórico\n- 2026-10-30: aberto\n")
P1 = "{raiz}/docs/pedidos/p1.md"
MOTIVO = "`DECISÃO DO DONO` escrita à mão no pedido"


def edit(velho, novo, caminho=P1):
    return "Edit", {"file_path": caminho, "old_string": velho, "new_string": novo}


def multiedit(*pares):
    return "MultiEdit", {"file_path": P1, "edits": [{"old_string": v, "new_string": n} for v, n in pares]}


HIST = "- 2026-10-30: aberto\n"
P2, PEDIDO_SEM_LINHA = "{raiz}/docs/pedidos/p2.md", f"# Pedido p2\n\n## Histórico\n{HIST}"
ABUSOS = {  # todos recusam, com a mensagem do `anotar`
    "m1d-write-acrescenta-decisao-bloqueia": ("Write", {"file_path": P1, "content": PEDIDO + NOVA + "\n"}),  # A1
    "m1d-edit-acrescenta-decisao-bloqueia": edit(HIST, HIST + NOVA + "\n"),  # A2
    "m1d-multiedit-acrescenta-decisao-bloqueia": multiedit(("manter o pedido", "manter o pedido"), (HIST, HIST + NOVA + "\n")),
    "m1d-multiedit-decisao-montada-em-duas-edicoes-bloqueia": multiedit((HIST, HIST + "DECISÃO DO DO\n"),  # A3
                                                                        ("DO DO\n", "DO DONO (x): y\n")),
    "m1d-edit-tira-prefixo-cria-decisao-bloqueia": edit("nota: ", ""),  # A4 (S4)
    "m1d-edit-quebra-linha-cria-decisao-bloqueia": edit("nota: ", "nota:\n"),  # A4 (S5)
    "m1d-edit-tecnica-vira-do-dono-bloqueia": edit("DECISÃO TÉCNICA", "DECISÃO DO DONO"),  # A5
    "m1d-edit-marcador-numerado-bloqueia": edit(HIST, HIST + "2) " + NOVA + "\n"),  # A6 (S6)
    "m1d-edit-sublinhado-bloqueia": edit(HIST, HIST + "_DECISÃO DO DONO_ (x): y\n"),  # A6 (S7, S10)
    "m1d-edit-u2028-bloqueia": edit(HIST, HIST + "nota:\u2028" + NOVA + "\n"),  # A6 (S11)
    "m1d-edit-historico-com-data-bloqueia": edit(HIST, HIST + "- 2026-12-17 10:00: " + NOVA + "\n"),  # A6 (S8)
    "m1d-write-duplica-decisao-bloqueia": ("Write", {"file_path": P1, "content": PEDIDO + DECISAO + "\n"}),  # A8
    "m1d-edit-por-caminho-torto-bloqueia": edit(HIST, HIST + NOVA + "\n", "{raiz}/docs//pedidos/./p1.md"),  # A9
    "m1d-notebookedit-no-pedido-bloqueia": ("NotebookEdit", {"notebook_path": "{raiz}/docs/pedidos/p9.md",
                                                                     "new_source": NOVA}),  # A10
    "m1d-edit-velho-ausente-bloqueia": edit("ausente\n", HIST + NOVA + "\n"),  # A3: o Edit que casa aspas, pelas strings
    "m1d-edit-pedido-ilegivel-bloqueia": edit("x", NOVA, "{raiz}/docs/pedidos/p9.md"),  # A4: as strings, sem o arquivo
    "m1d-multiedit-pedido-vazio-pelas-strings-bloqueia": ("MultiEdit", {  # A4: o vazio não abre a porta
        "file_path": "{raiz}/docs/pedidos/p9.md", "edits": [{"old_string": "", "new_string": NOVA},
                                                            {"old_string": "DECISÃO", "new_string": "nota"}]}),
    "m1d-write-pedido-novo-com-decisao-bloqueia": ("Write", {"file_path": "{raiz}/docs/pedidos/p3.md", "content": NOVA}),
    "m1d-multiedit-com-edicao-ilegivel-bloqueia": ("MultiEdit", {"file_path": P2, "edits": [  # A3: pelas strings
        "x", {"old_string": HIST, "new_string": HIST + NOVA + "\n"}]}),
}
LIVRES = {  # L2-L8: código 0
    "m1d-edit-historico-cita-decisao-libera": edit(HIST, HIST + "- 2026-12-17 10:00: E1 feita; a linha DECISÃO DO DONO "
                                                         "de 01/12 vale\n"),
    "m1d-edit-etapa-cita-decisao-libera": edit("- E1: fazer\n", "- E1: fazer\n- E2: como uma linha DECISÃO DO DONO nova "
                                                                "entra\n"),
    "m1d-write-mantem-decisoes-libera": ("Write", {"file_path": P1, "content": PEDIDO.replace(
        f"{DECISAO}\n{NUMERADA}\n", f"{NUMERADA}\n").replace(HIST, f"{HIST}{DECISAO}\n- 2026-12-17: nota\n")}),
    "m1d-edit-decisao-como-contexto-libera": edit(f"{DECISAO}\n{NUMERADA}\n", f"{DECISAO}\n{NUMERADA}\nnota nova\n"),
    "m1d-edit-frase-no-meio-por-trecho-libera": edit("curto", "DECISÃO DO DONO de 01/12: curto"),
    "m1d-write-brief-com-decisao-libera": ("Write", {"file_path": "{raiz}/docs/briefs/x.md", "content": NOVA + "\n"}),
    "m1d-write-pedido-novo-sem-decisao-libera": ("Write", {"file_path": "{raiz}/docs/pedidos/p3.md",
                                                           "content": "# Pedido p3\n\n## Histórico\n"}),
    "m1d-edit-velho-ausente-sem-decisao-libera": edit("ausente\n", "outro\n"),  # a remoção não pede o literal
    "m1d-edit-decisao-tecnica-libera": edit(HIST, HIST + TECNICA.replace("fila", "pilha") + "\n"),
    "m1d-edit-frase-nfd-libera": edit(HIST, HIST + unicodedata.normalize("NFD", NOVA) + "\n\u200b" + NOVA + "\n"),
    "fc-anotar-decisao-jarvis-libera": ("Bash", {"command": "forge-check anotar p1 --tipo decisao --confere seguro "
                                                            "--literal 'sim'"}),  # L1
}


def dados(ferramenta, entrada):
    """O caso no formato de tests/hooks (`test_hooks.Fixture`), num projeto, pela sessão do jarvis."""
    return {"arquivos": {"src/app.js": "v1\n", "docs/pedidos/p1.md": PEDIDO, "docs/briefs/x.md": "x\n",
                         "docs/pedidos/p2.md": PEDIDO_SEM_LINHA, "docs/pedidos/p4.md": "# Pedido p4\n\n_DECISÃO DO DONO_ (2026-11-09): sim\n"},
            "entrada": {"tool_name": ferramenta, "tool_input": dict(entrada), "hook_event_name": "PreToolUse",
                        "tool_use_id": "toolu_9"}}


def na_sessao_do_forge(ferramenta, entrada):
    """O mesmo caso na sessão do Forge: o pedido da pasta de controle (`~/.forge-contrib`), o jarvis na `GuardaDaProva`."""
    caso = dados(ferramenta, entrada)
    caso["arquivos"] = {"src/app.js": "v1\n", ".claude-plugin/plugin.json": '{"name": "forge"}'}
    caso.update(forge=False, env={"HOME": "{tmp}/home", "CLAUDE_PROJECT_DIR": "{tmp}/proj"},
                repos={"home/.forge-contrib": {"arquivos": {"docs/pedidos/p1.md": PEDIDO, "docs/briefs/x.md": "x\n",
                                                            "docs/pedidos/p2.md": PEDIDO_SEM_LINHA}}})
    caso["entrada"]["cwd"] = "{tmp}/home/.forge-contrib"
    for chave in ("file_path", "notebook_path"):
        if chave in entrada:
            caso["entrada"]["tool_input"][chave] = entrada[chave].replace("{raiz}", "{tmp}/home/.forge-contrib")
    return caso


def executar(caso, preparar=None):
    tmp = Path(tempfile.mkdtemp(prefix="forge-decisao-"))
    try:
        raiz, entrada = Fixture(Path("conformidade/gerado.json"), caso).montar(tmp, os.getpid())
        if preparar:
            preparar(raiz)
        extra = {k: v.replace("{tmp}", str(tmp)) for k, v in caso.get("env", {}).items()}
        r = rodar("conformidade", entrada, raiz, None, extra)
        return r.returncode, r.stderr.strip()[:400]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def rodar_todos(casos):
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as pool:
        return dict(zip(casos, pool.map(executar, casos.values())))


class DecisaoAMaoRecusada(unittest.TestCase):
    def test_decisao_nova_a_mao_recusa_nas_duas_sessoes(self):
        """A1-A10, e A7: na pasta de controle a recusa vale como trava (sem ela, a `GuardaDaProva` a descarta)."""
        self.assertGreaterEqual(len(ABUSOS), 15)
        casos = {n: dados(*c) for n, c in ABUSOS.items()}
        casos.update({f"{n}-controle": na_sessao_do_forge(*c) for n, c in ABUSOS.items()})
        for nome, (codigo, erro) in rodar_todos(casos).items():
            with self.subTest(caso=nome):
                self.assertEqual(codigo, 2, erro)
                self.assertIn(MOTIVO, erro)
                self.assertIn("forge-check anotar", erro)

    def test_fluxos_legitimos_seguem_livres_nas_duas_sessoes(self):
        self.assertGreaterEqual(len(LIVRES), 10)
        casos = {n: dados(*c) for n, c in LIVRES.items()}
        casos.update({f"{n}-controle": na_sessao_do_forge(*c) for n, c in LIVRES.items() if c[0] != "Bash"})
        for nome, (codigo, erro) in rodar_todos(casos).items():
            with self.subTest(caso=nome):
                self.assertEqual(codigo, 0, erro)

    def test_link_de_pasta_para_o_pedido_bloqueia(self):
        """A9: `m1d-edit-decisao-por-link-de-pasta-bloqueia`; o link para fora do pedido segue livre."""
        casos = {"pasta": edit(HIST, HIST + NOVA + "\n", "{raiz}/src/pp/p1.md"),
                 "livre-fora": edit("x\n", NOVA + "\n", "{raiz}/src/fora.md")}
        casos = {n: dict(dados(*c), links={"src/pp": "../docs/pedidos", "src/fora.md": "../docs/briefs/x.md"})
                 for n, c in casos.items()}
        for nome, (codigo, erro) in rodar_todos(casos).items():
            with self.subTest(caso=nome):
                self.assertEqual(codigo, 0 if nome.startswith("livre") else 2, erro)

    def test_link_duro_para_o_pedido_bloqueia(self):
        """A9: o link duro foge do regex do caminho; com `st_nlink > 1` e linha protegida, vale a mesma regra."""
        def duro(raiz):
            os.link(raiz / "docs/pedidos/p1.md", raiz / "src/duro.md")
        codigo, erro = executar(dados(*edit(HIST, HIST + NOVA + "\n", "{raiz}/src/duro.md")), duro)
        self.assertEqual(codigo, 2, erro)
        self.assertIn(MOTIVO, erro)
        codigo, erro = executar(dados(*edit("v1\n", NOVA + "\n", "{raiz}/src/app.js")), duro)  # nome único: livre
        self.assertEqual(codigo, 0, erro)
        codigo, erro = executar(dados(*edit("v1\n", NOVA + "\n", "{raiz}/src/app.js")),  # duro sem linha protegida: livre
                                lambda raiz: os.link(raiz / "src/app.js", raiz / "src/dup.js"))
        self.assertEqual(codigo, 0, erro)

    def test_pedido_pelo_til_na_pasta_de_controle_bloqueia(self):
        """A9: o pedido pelo `~` (HOME da sessão); tirar o `nota: ` cria a decisão que as strings não veem."""
        caso = na_sessao_do_forge(*edit("nota: ", ""))
        caso["entrada"]["tool_input"]["file_path"] = "~/" + ".forge-contrib/docs/" + "pedidos/p1.md"
        codigo, erro = executar(caso)
        self.assertEqual(codigo, 2, erro)
        self.assertIn(MOTIVO, erro)

    def test_linha_de_portao_a_mao_na_pasta_de_controle_bloqueia(self):
        """S9 da segurança: a recusa do M1 vai com trava, senão a `GuardaDaProva` a descarta na sessão do Forge."""
        selo = "- 2026-12-17 10:00: brief " + "selado docs/briefs/x.md " + "a" * 64 + "\n"
        codigo, erro = executar(na_sessao_do_forge(*edit(HIST, HIST + selo)))
        self.assertEqual(codigo, 2, erro)
        self.assertIn("escrita à mão no pedido", erro)

    def test_remocao_e_bash_usam_o_mesmo_predicado(self):
        """A6 na trava irmã (HISTORICO-SEM-REMOVER-SELO): a linha `1. DECISÃO…` não sai, e o Bash no pedido que só tem a
        forma `_DECISÃO…` recusa."""
        casos = {"tira-numerada": dados(*edit(NUMERADA + "\n", "")),
                 "bash-p4": dados("Bash", {"command": "echo x >> docs/pedidos/p4.md"})}
        for nome, (codigo, erro) in rodar_todos(casos).items():
            with self.subTest(caso=nome):
                self.assertEqual(codigo, 2, erro)
                self.assertIn("não saem nem mudam", erro)


class MesmoPredicadoDoLeitor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hook = modulos_dos_hooks()[1]
        cls.fc = SourceFileLoader("forge_check_decisao_a_mao", str(RAIZ / "bin" / "forge-check")).load_module()

    def test_a_abertura_e_a_frase_sao_as_do_leitor(self):
        self.assertEqual(self.hook.ABRE_A_DECISAO, self.fc.ABRE_A_DECISAO)
        self.assertEqual(self.hook.FRASE_DO_DONO, self.fc.FRASE_DO_DONO)

    def test_texto_que_nao_e_str_vale_vazio(self):
        for texto in (None, b"DECISAO", 3, ["DECISÃO DO DONO (x): y"]):
            with self.subTest(texto=texto):
                self.assertEqual(self.hook.linhas_de_decisao(texto), {})
                self.assertEqual(self.hook.linhas_protegidas(texto), {})

    def test_gerador_hook_igual_ao_leitor_e_edit_que_acrescenta_recusa(self):
        """A6: marcador × prefixo de data × separador × fim; o Edit que acrescenta recusa sse o leitor vê decisão."""
        marcadores = ["", "- ", "* ", "+ ", "> ", "1. ", "2) ", "_", "__", "**", "- > ", "  "]
        datas = ["", "2026-12-17 10:00: ", "2026-12-17: ", "2026-12-17T10:00:"]
        separadores = ["", "nota: ", "nota:\u2028", "nota:\x85", "nota:\r", "nota:\x0b", "nota:\x0c", "nota:\x1c"]
        fins = [" (x): y", "_ (x)", "S (x)", ""]
        pasta = Path(tempfile.mkdtemp(prefix="forge-decisao-gerador-"))
        self.addCleanup(shutil.rmtree, pasta, True)
        (pasta / "docs/pedidos").mkdir(parents=True)
        (pasta / "docs/pedidos/p1.md").write_text(HIST, encoding="utf-8")
        vistas = 0
        for m in marcadores:
            for d in datas:
                for s in separadores:
                    for f in fins:
                        texto = f"{s}{m}{d}DECISÃO DO DONO{f}"
                        leitor = any(self.fc.e_linha_de_decisao(linha) for linha in texto.splitlines())
                        vistas += leitor
                        self.assertEqual(bool(self.hook.linhas_de_decisao(texto)), leitor, repr(texto))
                        entrada = {"old_string": HIST, "new_string": HIST + texto + "\n"}
                        self.assertEqual(self.hook.acrescenta_decisao(str(pasta / "docs/pedidos/p1.md"), entrada), leitor,
                                         repr(texto))
        self.assertGreater(vistas, 500)

    def test_orcamento_de_um_mega(self):
        """A11: o Write de 1 MB decidido em menos de 0,5 s, também com a linha longa sem a frase."""
        pasta = Path(tempfile.mkdtemp(prefix="forge-decisao-orcamento-"))
        self.addCleanup(shutil.rmtree, pasta, True)
        (pasta / "docs/pedidos").mkdir(parents=True)
        (pasta / "docs/pedidos/p1.md").write_text(PEDIDO, encoding="utf-8")
        for corpo in ("1" * 2**20, "- " * 2**19, "1." * 2**19, (HIST + DECISAO + "\n") * 2**14):
            inicio = time.monotonic()
            novo = self.hook.acrescenta_decisao(str(pasta / "docs/pedidos/p1.md"), {"content": PEDIDO + corpo + "\n" + NOVA})
            self.assertLess(time.monotonic() - inicio, 0.5)
            self.assertTrue(novo)


if __name__ == "__main__":
    unittest.main()
