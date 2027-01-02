"""HISTORICO-SEM-REMOVER-SELO (v048 E14.1267, A3 da segurança no #1127): o hook `conformidade` recusa tirar ou mudar,
no pedido, a linha `brief selado`, `entrega conferida`, `parecer conferido` ou `DECISÃO DO DONO`.

Um caso de abuso por caminho de escrita (Write, Edit, Edit com trecho, Edit com `replace_all`, MultiEdit e, no Bash,
`sed -i`, redireção, `tee`, interpretador com `-c` e com heredoc, `perl -i`, `awk -i inplace`, `cp`, `mv`, `ln`, `dd`,
`truncate`, `rm`, `rm -r` da pasta `pedidos` e da `docs`, `find -delete` e o `git checkout` do arquivo), o mesmo na
sessão do Forge (trava, pedido da pasta de controle) e os casos livres (acrescentar, ler, gravar fora, mover para outra
pasta, pedido sem linha protegida)."""
import concurrent.futures
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from test_hooks import Fixture, rodar  # noqa: E402

SELO = "- 2026-11-09 10:00: brief selado docs/briefs/p1-dev-1.md " + "a" * 64
CONFERIDA = "- 2026-11-09 11:00: entrega conferida " + "b" * 40
PARECER = "- 2026-11-09 12:00: docs/reviews/p1.md aprovado: parecer conferido " + "c" * 40
DECISAO = 'DECISÃO DO DONO (2026-11-09 09:00): "manter o selo"'
CURVA = "DECISÃO DO DONO (2026-11-09 09:00): \u201cmanter o selo\u201d"
PEDIDO = (f"# Pedido p1\n\n## Escopo\nmanter o pedido curto\n\n## Decisões do usuário (registro literal)\n{DECISAO}\n\n"
          f"## Histórico\n- 2026-10-30: aberto\n{SELO}\n{CONFERIDA}\n{PARECER}\n")
P1 = "{raiz}/docs/pedidos/p1.md"
MOTIVO = "não saem nem mudam"


def edit(velho, novo, **extra):
    return "Edit", {"file_path": P1, "old_string": velho, "new_string": novo, **extra}


def troca(velho, novo, **extra):
    return {"old_string": velho, "new_string": novo, **extra}


def bash(linha):
    return "Bash", {"command": linha}


ABUSOS = {  # caminho: (ferramenta, entrada); todos recusam
    "write-sem-o-selo": ("Write", {"file_path": P1, "content": PEDIDO.replace(SELO + "\n", "")}),
    "write-muda-a-decisao": ("Write", {"file_path": P1, "content": PEDIDO.replace("manter o selo", "tirar o selo")}),
    "edit-tira-o-selo": edit(SELO + "\n", ""),
    "edit-trecho-do-parecer": edit("conferido c", "conferido d"),
    "edit-replace-all": edit("manter", "mudar", replace_all=True),  # a 1.ª ocorrência fica no Escopo, fora da linha
    "edit-sem-new-string": ("Edit", {"file_path": P1, "old_string": "aberto"}),  # o hook não lê: falha fechada
    "write-conteudo-nao-texto": ("Write", {"file_path": P1, "content": None}),
    "multiedit-tira-a-decisao": ("MultiEdit", {"file_path": P1, "edits": [
        {"old_string": "aberto", "new_string": "aberto hoje"}, {"old_string": DECISAO + "\n", "new_string": ""}]}),
    "sed-i": bash("sed -i '/brief selado/d' docs/pedidos/p1.md"),
    "sed-i-depois-do-cd": bash("cd docs/pedidos && sed -i 1d p1.md"),
    "redirecao": bash("grep -v selado docs/briefs/x > docs/pedidos/p1.md"),
    "redirecao-acrescenta": bash("echo x >> docs/pedidos/p1.md"),
    "tee": bash("echo x | tee docs/pedidos/p1.md"),
    "python-c": bash("python3 -c \"open('docs/pedidos/p1.md', 'w').write('')\""),
    "python-heredoc": bash("python3 <<'EOF'\nopen('docs/pedidos/p1.md', 'w').write('')\nEOF"),
    "perl-i": bash("perl -i -ne 'print unless /selado/' docs/pedidos/p1.md"),
    "awk-inplace": bash("awk -i inplace '!/selado/' docs/pedidos/p1.md"),
    "cp": bash("cp src/app.js docs/pedidos/p1.md"),
    "cp-para-a-pasta": bash("cp src/app.js docs/pedidos/"),
    "mv-origem": bash("mv docs/pedidos/p1.md src/p1.md"),
    "ln": bash("ln -sf src/app.js docs/pedidos/p1.md"),
    "dd": bash("dd if=/dev/null of=docs/pedidos/p1.md"),
    "truncate": bash("truncate -s 0 docs/pedidos/p1.md"),
    "rm": bash("rm docs/pedidos/p1.md"),
    "rm-r-pedidos": bash("rm -r docs/pedidos"),
    "find-delete": bash("find docs/pedidos -name p1.md -delete"),
    "git-checkout": bash("git checkout HEAD -- docs/pedidos/p1.md"),
}
LIVRES = {  # o que segue livre: acrescentar, ler, gravar fora, mover para a pasta `docs`, pedido sem linha protegida
    "edit-acrescenta": edit(PARECER + "\n", PARECER + "\n- 2026-11-09 13:00: nota\n"),
    "multiedit-acrescenta": ("MultiEdit", {"file_path": P1, "edits": [{"old_string": "aberto", "new_string": "aberto hoje"}]}),
    "write-acrescenta": ("Write",{"file_path": P1, "content": PEDIDO + "- 2026-11-09 13:00: nota\n"}),
    "sed-n-le": bash("sed -n '1,5p' docs/pedidos/p1.md"),
    "cat-para-fora": bash("cat docs/pedidos/p1.md > src/copia.md"),
    "mv-para-a-pasta": bash("mv src/app.js docs/briefs/"),
    "edit-replace-all-fora-da-linha": edit("pedido curto", "pedido breve", replace_all=True),
    "sed-i-pedido-sem-linha": bash("sed -i 1d docs/pedidos/p2.md"),
    "sed-i-fora-de-docs-pedidos": bash("sed -i 1d docs/briefs/copia.md"),  # o mesmo texto, fora do pedido
    "edit-fora-de-docs-pedidos": ("Edit", {"file_path": "{raiz}/docs/briefs/copia.md", "old_string": SELO + "\n",
                                           "new_string": ""}),
    "edit-sem-new-string-pedido-sem-linha": ("Edit", {"file_path": "{raiz}/docs/pedidos/p2.md", "old_string": "aberto"}),
    "edit-pedido-sem-linha":("Edit", {"file_path": "{raiz}/docs/pedidos/p2.md", "old_string": "aberto",
                                       "new_string": "fechado"}),
}


def dados(ferramenta, entrada):
    """O fixture do caso, no formato de tests/hooks (`test_hooks.Fixture`), num projeto, pela sessão do jarvis."""
    return {"arquivos": {"src/app.js": "v1\n", "docs/pedidos/p1.md": PEDIDO, "docs/briefs/x": "x\n",
                         "docs/briefs/copia.md": PEDIDO,
                         "docs/pedidos/p2.md": "# Pedido p2\n\n## Histórico\n- 2026-10-30: aberto\n"},
            "entrada": {"tool_name": ferramenta, "tool_input": entrada, "hook_event_name": "PreToolUse",
                        "tool_use_id": "toolu_9"}}


def na_sessao_do_forge(ferramenta, entrada):
    """O mesmo caso na sessão do Forge: o pedido da pasta de controle (`~/.forge-contrib`), o jarvis na `GuardaDaProva`."""
    caso = dados(ferramenta, dict(entrada))
    caso["arquivos"] = {"src/app.js": "v1\n", ".claude-plugin/plugin.json": '{"name": "forge"}'}
    caso.update(forge=False, env={"HOME": "{tmp}/home", "CLAUDE_PROJECT_DIR": "{tmp}/proj"},
                repos={"home/.forge-contrib": {"arquivos": {"docs/pedidos/p1.md": PEDIDO}}})
    caso["entrada"]["cwd"] = "{tmp}/home/.forge-contrib"
    if "file_path" in entrada:
        caso["entrada"]["tool_input"]["file_path"] = "{tmp}/home/.forge-contrib/docs/pedidos/p1.md"
    return caso


def executar(caso):
    tmp = Path(tempfile.mkdtemp(prefix="forge-historico-"))
    try:
        raiz, entrada = Fixture(Path("conformidade/gerado.json"), caso).montar(tmp, os.getpid())
        extra = {k: v.replace("{tmp}", str(tmp)) for k, v in caso.get("env", {}).items()}
        r = rodar("conformidade", entrada, raiz, None, extra)
        return r.returncode, r.stderr.strip()[:400]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


class HistoricoSemRemoverSelo(unittest.TestCase):
    def rodar_todos(self, casos):
        with concurrent.futures.ThreadPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as pool:
            return dict(zip(casos, pool.map(executar, casos.values())))

    def test_cada_caminho_de_escrita_que_tira_a_linha_recusa(self):
        self.assertGreaterEqual(len(ABUSOS), 25)
        for nome, (codigo, erro) in self.rodar_todos({n: dados(*c) for n, c in ABUSOS.items()}).items():
            with self.subTest(caminho=nome):
                self.assertEqual(codigo, 2, erro)
                self.assertIn(MOTIVO, erro)

    def test_acrescentar_ler_e_gravar_fora_seguem_livres(self):
        for nome, (codigo, erro) in self.rodar_todos({n: dados(*c) for n, c in LIVRES.items()}).items():
            with self.subTest(caso=nome):
                self.assertEqual(codigo, 0, erro)

    def rodar_aspas(self, casos, espera):
        """Cada caso é (pedido, entrada do Edit ou do MultiEdit); `espera` é o código de saída do hook."""
        prontos = {}
        for nome, (pedido, entrada) in casos.items():
            prontos[nome] = dados("MultiEdit" if "edits" in entrada else "Edit", {"file_path": P1, **entrada})
            prontos[nome]["arquivos"]["docs/pedidos/p1.md"] = pedido
        for nome, (codigo, erro) in self.rodar_todos(prontos).items():
            with self.subTest(caso=nome):
                self.assertEqual(codigo, espera, erro)
                if espera:
                    self.assertIn(MOTIVO, erro)

    def test_aspas_de_outra_forma_nao_tiram_a_linha(self):
        """v052 E900.908: a edição com aspas de outra forma vale pelo trecho que ela troca, em ordem e por edição; e a
        leitura literal de antes segue valendo (`leitura-literal`)."""
        curvo, comum = PEDIDO.replace(DECISAO, CURVA), PEDIDO.replace("pedido curto", "\u201cmanter o selo\u201d 'curto'")
        mista = CURVA.replace("\u201d", '"')
        self.rodar_aspas({
            "duplas-curvas-na-reta": (PEDIDO, troca("\u201cmanter o selo\u201d", "x")),
            "duplas-retas-na-curva": (curvo, troca('"manter o selo"', "x")),
            "simples-curvas-na-reta": (PEDIDO.replace('"', "'"), troca("\u2018manter o selo\u2019", "x")),
            "simples-retas-na-curva": (PEDIDO.replace(DECISAO, CURVA.replace("\u201c", "\u2018").replace("\u201d", "\u2019")),
                                       troca("'manter o selo'", "x")),
            "so-as-aspas-mudam": (PEDIDO, troca(CURVA + "\n", CURVA + "\nnota\n")),
            "aspas-mistas-viram-curvas": (PEDIDO.replace(DECISAO, mista), troca(DECISAO + "\n", DECISAO + "\nnota\n")),
            "linha-inteira": (PEDIDO, troca(CURVA + "\n", "")),
            "linha-partida": (PEDIDO, troca("\u201cmanter o selo\u201d", '"manter\no selo"')),
            "trecho-de-duas-linhas": (PEDIDO, troca("selo\u201d\n\n## Hist", "\n\n## Hist")),
            "todas-as-ocorrencias": (PEDIDO.replace("pedido curto", '"manter o selo"'),
                                     troca("\u201cmanter o selo\u201d", "x", replace_all=True)),
            "leitura-literal": (comum, {"edits": [troca("\u2018curto\u2019", "brief selado"), troca("brief selado", "x")]}),
            "varias-a-segunda-curva": (PEDIDO, {"edits": [troca("aberto", "aberto hoje"), troca(CURVA + "\n", "")]}),
            "varias-a-segunda-literal": (comum, {"edits": [troca("\u2018curto\u2019", "curto"), troca('"manter o selo"', "x")]}),
        }, 2)

    def test_aspas_fora_da_linha_seguem_livres(self):
        """O Edit põe em `new_string` as aspas curvas do trecho que trocou, e com `replace_all` só troca a 1.ª forma."""
        comum = PEDIDO.replace("pedido curto", "\u201cmanter o selo\u201d 'curto'")
        curvo, retas = PEDIDO.replace(DECISAO, CURVA), DECISAO + ' ("a") ["b"] {"c"} \u2013"d" \u2014"e"\t"f" g"h'
        varias = CURVA + (" (\u201ca\u201d) [\u201cb\u201d] {\u201cc\u201d} \u2013\u201cd\u201d \u2014\u201ce\u201d\t\u201cf\u201d"
                          " g\u201dh")
        selo = SELO + ' "manter o selo"'  #sem decisão: a guarda dela recusa o que não casa
        simples = str.maketrans("\"\u201c\u201d", "'\u2018\u2019")
        self.rodar_aspas({
            "acrescenta-depois-da-linha": (PEDIDO, troca(CURVA + "\n", DECISAO + "\n\nnota\n")),
            "acrescenta-depois-da-curva": (curvo, troca(DECISAO + "\n", DECISAO + "\nnota\n")),
            "acrescenta-com-aspa-no-comeco": (curvo, troca('"manter o selo"\n', '"manter o selo"\nnota\n')),
            "acrescenta-so-com-a-que-abre": (curvo, troca('\n' + DECISAO[:-5], '\nnota\n' + DECISAO[:-5])),
            "acrescenta-so-com-a-que-fecha": (curvo, troca('selo"\n', 'selo"\nnota\n')),
            "acrescenta-aspas-em-todo-lugar": (PEDIDO.replace(DECISAO, varias), troca(retas + "\n", retas + "\nnota\n")),
            "acrescenta-simples-em-todo-lugar": (PEDIDO.replace(DECISAO, varias.translate(simples)),
                                                 troca(retas.translate(simples) + "\n", retas.translate(simples) + "\nnota\n")),
            "todas-so-da-primeira-forma": (comum.replace(DECISAO, selo), troca('\u201cmanter o selo"', "x", replace_all=True)),
            "texto-comum-de-outra-forma": (comum, troca("\u2018curto\u2019", "curto")),
            "literal-no-comum": (comum, troca("\u201cmanter o selo\u201d", "x")),
            "literal-no-comum-todas": (comum, troca("\u201cmanter o selo\u201d", "x", replace_all=True)),
            "literal-depois-da-linha": (PEDIDO.replace("aberto", "\u201cmanter o selo\u201d"), troca("\u201cmanter o selo\u201d", "x")),
            "nao-esta-no-pedido": (PEDIDO.replace(DECISAO, selo),troca("\u201cfora\u201d", "x", replace_all=True)),
            "literal-na-primeira-ocorrencia": (PEDIDO, troca("manter o", "x")),
            "primeira-ocorrencia-no-comum": (comum, troca('\u201cmanter o selo"', "x")),
        }, 0)

    def rodar_edicoes(self, casos, espera, formas=("edit", "write")):
        """Cada caso é (pedido de hoje, trecho, texto novo), pelo Edit (que lê o CRLF como quebra simples) e pelo
        Write; `espera` é o código de saída do hook."""
        prontos = {}
        for nome, (pedido, velho, novo) in casos.items():
            self.assertIn(velho, pedido, nome)
            prontos[f"{nome}-edit"] = dados("Edit", {"file_path": P1, **troca(velho.replace("\r\n", "\n"),
                                                                                 novo.replace("\r\n", "\n"))})
            prontos[f"{nome}-write"] = dados("Write", {"file_path": P1, "content": pedido.replace(velho, novo, 1)})
            for forma in ("edit", "write"):
                prontos[f"{nome}-{forma}"]["arquivos"]["docs/pedidos/p1.md"] = pedido
        prontos = {nome: caso for nome, caso in prontos.items() if nome.endswith(formas)}
        for nome, (codigo, erro) in self.rodar_todos(prontos).items():
            with self.subTest(caso=nome):
                self.assertEqual(codigo, espera, erro)
                if espera:
                    self.assertIn(MOTIVO, erro)

    def test_tirar_so_linhas_em_branco_antes_da_decisao_passa(self):
        """LINHA-PROTEGIDA-ATRAVESSA-LINHA (v052 E900.1721): a linha em branco antes da decisão não é parte dela."""
        casos = {nome: (PEDIDO.replace(DECISAO, brancas + linha), brancas + linha, linha) for nome, brancas, linha in (
            ("uma", "\n", DECISAO), ("varias", "\n\n\n", DECISAO), ("com-espacos", "  \t\n \n", DECISAO),
            ("espaco-rigido", "\u00a0\n", DECISAO), ("com-marcador", "\n", "- " + DECISAO),
            ("com-recuo", "\n", "  \t" + DECISAO), ("com-data", "\n", "- 2026-11-09 09:00: " + DECISAO))}
        casos["depois-do-marcador"] = (PEDIDO.replace(DECISAO, "-\n\n" + DECISAO), "-\n\n" + DECISAO, "-\n" + DECISAO)
        crlf = PEDIDO.replace(DECISAO, "nota\n\n" + DECISAO).replace("\n", "\r\n")
        self.rodar_edicoes(casos, 0)
        # pelo Edit, o trecho de duas linhas num arquivo CRLF para na guarda do acréscimo (`acrescenta_decisao`)
        self.rodar_edicoes({"crlf": (crlf, "nota\r\n\r\n" + DECISAO, "nota\r\n" + DECISAO)}, 0, ("write",))

    def test_tirar_ou_mudar_a_linha_depois_da_em_branco_recusa(self):
        """v052 E900.1721: a linha em branco sai, a protegida não: nem com recuo, marcador, data ou quebra fora do comum,
        nem a linha só de marcador ou de data que a decisão seguinte completa (ela conta com a decisão). A decisão depois
        da linha em branco também não troca de lugar, nem outra quebra ou outro texto entra no lugar da linha em branco."""
        casos = {}
        for nome, linha in {"decisao": DECISAO, "marcador": "- " + DECISAO, "citacao": "> * " + DECISAO,
                            "recuo": "  \t" + DECISAO, "espaco-rigido": "\u00a0" + DECISAO,
                            "data": "- 2026-11-09 09:00: " + DECISAO, "selo": SELO.replace("p1-dev-1", "p1-dev-2"),
                            "conferida": CONFERIDA.replace("b", "e"), "parecer": PARECER.replace("c" * 40, "f" * 40)}.items():
            pedido = PEDIDO.replace(DECISAO, "nota\n\n" + linha)
            casos[f"{nome}-sai"] = (pedido, "\n" + linha + "\n", "")
            casos[f"{nome}-muda"] = (pedido, "\n" + linha, linha + " não")
            casos[f"{nome}-junta"] = (pedido, "nota\n\n" + linha, "nota " + linha)
        for nome, quebra in {"cr": "\r", "vt": "\x0b", "ff": "\x0c", "fs": "\x1c", "nel": "\x85", "ls": "\u2028",
                             "ps": "\u2029"}.items():
            casos[f"{nome}-sai"] = (PEDIDO.replace(DECISAO, "nota" + quebra * 2 + DECISAO), quebra * 2 + DECISAO, "")
            casos[f"{nome}-no-lugar-da-linha"] = (PEDIDO.replace(DECISAO, "nota\n\n" + DECISAO), "nota\n\n" + DECISAO,
                                                  "nota" + quebra + DECISAO)
            casos[f"{nome}-muda"] = (PEDIDO.replace(DECISAO, "\n" + quebra + DECISAO), "\n" + quebra + DECISAO, DECISAO + " não")
        for nome, solta in {"so-marcador": "-", "so-data": "- 2026-11-09 09:00:", "so-data-com-recuo": "  - 2026-11-09 09:00:",
                            "so-marcador-espaco-rigido": "\u00a0-"}.items():
            casos[nome] = (PEDIDO.replace(DECISAO, "nota\n\n" + solta + "\n" + DECISAO), solta + "\n", "")
        duas = "nota\n\n" + DECISAO + "\n" + CURVA
        casos["troca-de-lugar"] = (PEDIDO.replace(DECISAO, duas), duas, "nota\n\n" + CURVA + "\n" + DECISAO)
        casos["texto-no-meio"] = (PEDIDO.replace(DECISAO, duas), "nota\n\n", "nota\n\nmais\n")
        crlf = PEDIDO.replace(DECISAO, "nota\n\n" + DECISAO).replace("\n", "\r\n")
        casos["crlf-sai"] = (crlf, "\r\n" + DECISAO + "\r\n", "")
        casos["crlf-muda"] = (crlf, "\r\n" + DECISAO, DECISAO + " não")
        self.assertEqual(len(casos), 56)
        self.rodar_edicoes(casos, 2)
        # a leitura do Edit que leva a quebra tira só a linha em branco, mas a literal muda a linha comum: recusa
        leituras = PEDIDO.replace(DECISAO, "no\u00a0ta\n\u00a0\n" + DECISAO)
        self.rodar_edicoes({"uma-leitura-so": (leituras, "\u00a0", "")}, 2, ("edit",))

    def test_caminho_nao_normalizado_nao_tira_a_linha(self):
        """I-213 (v049 E1.113): as sondas S3 (Edit que tira a linha `brief selado` com o fim de linha) e S5 (Edit com
        `new_string` vazio sobre ela) e o Write sem a linha, pelo `file_path` com barra dupla, `./` ou `../`: o regex do
        pedido não casava o caminho cru, e a linha saía. O acréscimo pelo mesmo caminho segue livre."""
        formas = {"barra-dupla": "{raiz}/docs//pedidos/p1.md", "ponto": "{raiz}/docs/pedidos/./p1.md",
                  "ponto-ponto": "{raiz}/docs/pedidos/../pedidos/p1.md"}
        casos, livres = {}, set()
        for forma, caminho in formas.items():
            casos[f"S3-{forma}"] = ("Edit", {"file_path": caminho, "old_string": SELO + "\n", "new_string": ""})
            casos[f"S5-{forma}"] = ("Edit", {"file_path": caminho, "old_string": SELO, "new_string": ""})
            casos[f"write-{forma}"] = ("Write", {"file_path": caminho, "content": PEDIDO.replace(SELO + "\n", "")})
            casos[f"acrescenta-{forma}"] = ("Edit", {"file_path": caminho, "old_string": PARECER + "\n",
                                                     "new_string": PARECER + "\n- 2026-11-09 13:00: nota\n"})
            livres.add(f"acrescenta-{forma}")
        self.assertEqual(len(casos), 12)
        for nome, (codigo, erro) in self.rodar_todos({n: dados(*c) for n, c in casos.items()}).items():
            with self.subTest(caso=nome):
                self.assertEqual(codigo, 0 if nome in livres else 2, erro)
                if codigo:
                    self.assertIn(MOTIVO, erro)

    def test_link_e_caminho_relativo_nao_tiram_nem_acrescentam_a_linha(self):
        """A1 da segurança no PR 1171 (v049 E1.113): o Write e o Edit pelo link para o pedido (S1, S4), pela pasta link
        para `docs/pedidos` (S2), nas duas sessões (S14, S15), e pelo caminho relativo ao `cwd` do hook (A1 do review)
        recusam; a guarda irmã do acréscimo (`brief selado` à mão) também. O link para fora do pedido segue livre."""
        links = {"src/link.md": "../docs/pedidos/p1.md", "src/pp": "../docs/pedidos", "src/fora.md": "../docs/briefs/copia.md"}
        tira = {"old_string": SELO + "\n", "new_string": ""}
        poe = {"old_string": PARECER + "\n", "new_string": PARECER + "\n" + SELO.replace("p1-dev-1", "p1-dev-2") + "\n"}
        nota = {"old_string": PARECER + "\n", "new_string": PARECER + "\n- 2026-11-09 13:00: nota\n"}
        projeto = {"S1": ("Edit", "src/link.md", tira), "S2": ("Edit", "src/pp/p1.md", tira),
                   "S4": ("Write", "src/link.md", {"content": "x"}), "poe-link": ("Edit", "src/link.md", poe),
                   "poe-pasta-link": ("Edit", "src/pp/p1.md", poe), "relativo": ("Edit", "../docs/pedidos/p1.md", tira),
                   "poe-relativo": ("Edit", "p1.md", poe), "livre-fora": ("Edit", "src/fora.md", tira),
                   "livre-nota-link": ("Edit", "src/link.md", nota)}
        casos = {}
        for nome, (ferramenta, caminho, extra) in projeto.items():
            relativo = not caminho.startswith("src/")
            casos[nome] = dados(ferramenta, {"file_path": caminho if relativo else "{raiz}/" + caminho, **extra})
            casos[nome]["links"] = links
            if relativo:  # o hook roda com o processo na raiz; o `cwd` da entrada é outra pasta
                casos[nome]["entrada"]["cwd"] = "{raiz}/" + ("src" if caminho.startswith("../") else "docs/pedidos")
        for nome, caminho in (("S14", "link.md"), ("S15", "pp/p1.md")):
            casos[nome] = na_sessao_do_forge("Edit", tira | {"file_path": P1})
            casos[nome]["entrada"]["tool_input"]["file_path"] = "{tmp}/home/.forge-contrib/" + caminho
            casos[nome]["repos"]["home/.forge-contrib"]["links"] = {"link.md": "docs/pedidos/p1.md", "pp": "docs/pedidos"}
        self.assertEqual(len(casos), 11)
        for nome, (codigo, erro) in self.rodar_todos(casos).items():
            with self.subTest(caso=nome):
                self.assertEqual(codigo, 0 if nome.startswith("livre") else 2, erro)
                if codigo:
                    self.assertIn("escrita à mão" if nome.startswith("poe") else MOTIVO, erro)

    def test_na_sessao_do_forge_vale_como_trava(self):
        casos = {n: na_sessao_do_forge(*ABUSOS[n]) for n in ("edit-tira-o-selo", "write-muda-a-decisao", "sed-i",
                                                              "python-c", "rm")}
        # a pasta `docs` inteira: no projeto, a regra de docs/security/ fala antes; aqui ela não é trava
        casos["rm-r-docs"] = na_sessao_do_forge(*bash("rm -r docs"))
        casos["find-delete-docs"] = na_sessao_do_forge(*bash("find docs -name p1.md -delete"))
        livres = {"edit-acrescenta": LIVRES["edit-acrescenta"], "mv-para-docs": bash("mv src/app.js docs")}
        casos.update({n: na_sessao_do_forge(*c) for n, c in livres.items()})
        for nome, (codigo, erro) in self.rodar_todos(casos).items():
            with self.subTest(caso=nome):
                self.assertEqual(codigo, 0 if nome in livres else 2, erro)
                if codigo:
                    self.assertIn(MOTIVO, erro)


if __name__ == "__main__":
    unittest.main()
