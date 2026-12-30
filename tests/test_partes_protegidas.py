"""v052 E900.920: o hook `conformidade` guarda a parte arquivada (`docs/pedidos/arquivo/<id>-historico-<n>.md`) e a linha
`Provas arquivadas: ...` do pedido como guarda o pedido: não saem, não mudam e não se escrevem à mão.

Um caso por caminho de escrita, sobre a parte e sobre a referência, no projeto e na sessão do Forge; e os usos livres."""
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_historico_sem_remover_selo as base  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

SHA = "d" * 64
ARQ = "docs/pedidos/arquivo/p1-historico-1.md"
REF = f"Provas arquivadas: {ARQ} {SHA} (3 linhas)"
REF_2 = REF.replace("historico-1", "historico-2").replace(SHA, "e" * 64)
PARTE = f"# Histórico arquivado do pedido p1\n\nProvas.\n\n## Histórico\n{base.SELO}\n{base.CONFERIDA}\n{base.PARECER}\n"
SO_REF = f"# Pedido p1\n\n## Histórico\n- 2026-10-30: aberto\n{REF}\n"  # todas as provas saíram do pedido
SEM_LINHA = "# Pedido p1\n\n## Histórico\n- 2026-10-30: aberto\n"
P, A = "{raiz}/docs/pedidos/p1.md", "{raiz}/" + ARQ
OUTRO = base.SELO.replace("p1-dev-1", "p1-dev-9")
NOTA = "- 2027-01-08 10:00: nota\n"


def edit(caminho, velho, novo):
    return "Edit", {"file_path": caminho, "old_string": velho, "new_string": novo}


def multi(caminho, *trocas):
    return "MultiEdit", {"file_path": caminho, "edits": [{"old_string": v, "new_string": n} for v, n in trocas]}


def write(caminho, texto):
    return "Write", {"file_path": caminho, "content": texto}


bash = base.bash
PARTES = {  # a parte: o que tira, muda ou forja a prova dentro dela
    "edit-tira": edit(A, base.SELO + "\n", ""),
    "edit-forja": edit(A, base.PARECER, base.PARECER + "\n" + OUTRO),
    "edit-forja-decisao": edit(A, "Provas.\n", "Provas.\n" + base.DECISAO + "\n"),
    "multiedit-tira": multi(A, ("Provas.", "Provas"), (base.CONFERIDA + "\n", "")),
    "write-tira": write(A, PARTE.replace(base.PARECER + "\n", "")),
    "write-parte-nova": write("{raiz}/docs/pedidos/arquivo/p1-historico-2.md", PARTE),
    "sed-i": bash(f"sed -i 1d {ARQ}"),
    "redirecao-acrescenta": bash(f"echo x >> {ARQ}"),
    "cp-por-cima": bash(f"cp src/a {ARQ}"),
    "python-c": bash(f"python3 -c \"open('{ARQ}', 'w').write('')\""),
    "rm": bash(f"rm {ARQ}"),
    "mv-arquivo": bash(f"mv {ARQ} src/x.md"),
    "rm-r-pasta": bash("rm -r docs/pedidos/arquivo"),
    "mv-pasta-origem": bash("mv docs/pedidos/arquivo docs/velho"),
    "mv-pasta-destino": bash("mv src docs/pedidos/arquivo"),
    "find-delete": bash("find docs/pedidos/arquivo -name '*.md' -delete"),
    "ln-duro": bash(f"ln {ARQ} src/outro.md"),
    "ln-da-pasta": bash("ln -sfn ../../src docs/pedidos/arquivo"),
    "git-checkout": bash(f"git checkout HEAD -- {ARQ}"),
}
REFERENCIAS = {  # a referência, num pedido que só tem ela de linha protegida
    "edit-tira": edit(P, REF + "\n", ""),
    "edit-troca-o-sha": edit(P, SHA, "e" * 64),
    "edit-troca-a-contagem": edit(P, "(3 linhas)", "(2 linhas)"),
    "edit-escreve": edit(P, REF, REF + "\n" + REF_2),
    "edit-escreve-com-espaco": edit(P, REF, REF + "\n  " + REF_2),
    "multiedit-tira": multi(P, ("aberto", "aberto hoje"), (REF + "\n", "")),
    "multiedit-escreve-em-trechos": multi(P, ("aberto\n", "aberto\nProvas arquivadas\n"), ("arquivadas\n", REF_2[len("Provas "):] + "\n")),
    "write-tira": write(P, SEM_LINHA),
    "write-escreve": write(P, SO_REF + REF_2 + "\n"),
    "sed-i": bash("sed -i '/Provas/d' docs/pedidos/p1.md"),
    "redirecao-acrescenta": bash("echo x >> docs/pedidos/p1.md"),
    "python-c": bash("python3 -c \"open('docs/pedidos/p1.md', 'w').write('')\""),
    "rm": bash("rm docs/pedidos/p1.md"),
    "mv": bash("mv docs/pedidos/p1.md src/p1.md"),
    "rm-r-pedidos": bash("rm -r docs/pedidos"),
}
LIVRES = {
    "anotar-no-pedido": edit(P, REF + "\n", REF + "\n" + NOTA),
    "write-no-pedido-mantem-a-referencia": write(P, SO_REF + NOTA),
    "mover-a-referencia-inteira": edit(P, f"- 2026-10-30: aberto\n{REF}", f"{REF}\n- 2026-10-30: aberto"),
    "citar-no-meio-da-linha": edit(P, "aberto", "aberto; ver 'Provas arquivadas: docs/pedidos/arquivo/'"),
    "relatorio-cita-a-referencia": write("{raiz}/docs/kanban/relatorio.md", f"Provas:\n{REF}\n{base.SELO}\n"),
    "ler-a-parte": bash(f"sed -n '1,5p' {ARQ}"),
    "contar-na-parte": bash(f"grep -c 'brief selado' {ARQ}"),
    "conferir-o-sha": bash(f"sha256sum {ARQ}"),
    "copiar-a-parte-para-fora": bash(f"cp {ARQ} src/copia.md"),
    "copiar-a-pasta-para-fora": bash("cp -r docs/pedidos/arquivo src/copia"),
    "cp-para-parte-nova": bash("cp src/a docs/pedidos/arquivo/p1-historico-2.md"),
    "sed-i-parte-sem-prova": bash("sed -i 1d docs/pedidos/arquivo/livre.md"),
    "edit-parte-sem-prova": edit("{raiz}/docs/pedidos/arquivo/livre.md", "aberto", "fechado"),
    "rm-r-arquivo-de-outra-pasta": bash("rm -r docs/briefs/arquivo"),
}


def montar(caso, forge, pedido=SO_REF, parte=PARTE):
    """O caso no projeto ou na sessão do Forge (pedido e parte na pasta de controle), com o pedido e a parte dados."""
    ferramenta, entrada = copy.deepcopy(caso)
    arquivos = {"docs/pedidos/p1.md": pedido, ARQ: parte, "docs/pedidos/arquivo/livre.md": SEM_LINHA,
                "docs/briefs/arquivo/x.md": PARTE, "src/a": "x\n"}
    if not forge:
        return dict(base.dados(ferramenta, entrada), arquivos=arquivos)
    pronto = base.na_sessao_do_forge(ferramenta, dict(entrada))
    pronto["repos"]["home/.forge-contrib"]["arquivos"] = arquivos
    if "file_path" in entrada:
        pronto["entrada"]["tool_input"]["file_path"] = entrada["file_path"].replace("{raiz}", "{tmp}/home/.forge-contrib")
    return pronto


class PartesProtegidas(unittest.TestCase):
    def conferir(self, casos, espera, **conteudo):
        """Cada caso nas duas sessões; `espera` é o código de saída do hook."""
        prontos = {(nome, forge): montar(caso, forge, **conteudo) for nome, caso in casos.items() for forge in (False, True)}
        for (nome, forge), (codigo, erro) in base.HistoricoSemRemoverSelo.rodar_todos(self, prontos).items():
            with self.subTest(caso=nome, sessao="forge" if forge else "projeto"):
                self.assertEqual(codigo, espera, erro)
                if espera:
                    self.assertIn("R-CONFORMIDADE", erro)

    def test_parte_nao_sai_nao_muda_e_nao_se_forja(self):
        self.assertGreaterEqual(len(PARTES), 19)
        self.conferir(PARTES, 2, pedido=SEM_LINHA)  # o pedido não tem linha protegida: quem recusa é a parte

    def test_pasta_dos_pedidos_leva_as_partes(self):
        self.conferir({"rm-r-pedidos": bash("rm -r docs/pedidos"), "mv-pedidos": bash("mv docs/pedidos docs/velho"),
                       "cp-r-para-pedidos": bash("cp -r src/arquivo docs/pedidos/")}, 2, pedido=SEM_LINHA)

    def test_referencia_nao_sai_nao_muda_e_nao_se_escreve(self):
        self.assertGreaterEqual(len(REFERENCIAS), 15)
        self.conferir(REFERENCIAS, 2, parte=SEM_LINHA)  # a parte não tem linha protegida: quem recusa é a referência

    def test_linha_montada_em_trechos_recusa(self):
        """A referência e o selo que só ficam completos depois da edição: as strings, sozinhas, não os mostram."""
        for linha in (REF_2, OUTRO):
            pedido = SO_REF + "x" + linha + "\n"
            self.conferir({"tira-o-x": edit(P, "x" + linha[:9], linha[:9])}, 2, pedido=pedido)

    def test_strings_da_edicao_valem_sem_o_arquivo(self):
        """O `old_string` que o arquivo não tem: o resultado não mostra a linha, e as strings recusam (falha fechada)."""
        self.conferir({"velho-ausente": edit(P, "não está no pedido", REF_2)}, 2)

    def test_cr_solto_separa_linha_no_pedido_e_na_parte(self):
        """Quem lê o arquivo quebra a linha também no CR solto: a linha de portão depois dele recusa, nos dois arquivos."""
        for caminho, texto in ((P, SO_REF), (A, PARTE)):
            citado = {"pedido" if caminho == P else "parte": texto + "nota " + OUTRO + "\n"}
            for linha in (OUTRO, REF_2):
                self.conferir({"write": write(caminho, f"{texto}nota\r{linha}\n"), "edit": edit(caminho, "# ", f"nota\r{linha}\n# "),
                               "multiedit": multi(caminho, ("# ", "#  "), ("#  ", f"nota\r{linha}\n# "))}, 2)
            self.conferir({"so-no-resultado": edit(caminho, "nota ", "nota\r")}, 2, **citado)
            self.conferir({"cr-sem-linha": edit(caminho, "## Hist", "nota\rnota\n## Hist"),
                           "write-cr-sem-linha": write(caminho, texto + "nota\rnota\n")}, 0)

    def test_toda_quebra_dos_leitores_separa_linha(self):
        """Um caso por separador do `splitlines()`, no pedido e na parte: a linha depois dele não se escreve nem sai. Só no
        projeto: a conta é a mesma na sessão do Forge, que o teste do CR confere."""
        separadores = [chr(n) for n in range(0x3000) if len(f"a{chr(n)}b".splitlines()) == 2 and chr(n) != "\n"]
        self.assertGreaterEqual(len(separadores), 9)
        conferida = base.CONFERIDA.replace("b" * 40, "9" * 40)
        novo, tirado, prontos = "escrita à mão", "não saem nem mudam", {}
        for sep in separadores:
            for nome, caminho, texto in (("pedido", P, SO_REF), ("parte", A, PARTE)):
                com_linha = f"{texto}nota{sep}{OUTRO}\n"
                for caso, motivo, antes, chamada in (
                        ("edit-escreve", novo, texto, edit(caminho, "## Hist", f"nota{sep}{OUTRO}\n## Hist")),
                        ("write-escreve", novo, texto, write(caminho, f"{texto}nota{sep}{conferida}\n")),
                        ("edit-tira", tirado, com_linha, edit(caminho, sep + OUTRO, "")),
                        ("write-tira", tirado, com_linha, write(caminho, texto + "nota\n"))):
                    prontos[ascii(sep), nome, caso, motivo] = montar(chamada, False, **{nome: antes})
        for chave, (codigo, erro) in base.HistoricoSemRemoverSelo.rodar_todos(self, prontos).items():
            with self.subTest(caso=chave[:3]):
                self.assertEqual(codigo, 2, erro)
                self.assertIn(chave[3], erro)

    def test_quebra_crlf_anota_e_nao_forja(self):
        """No arquivo de quebra CRLF com a referência, a escrita idêntica e a que só anota passam; a linha nova recusa."""
        for nome, caminho, texto in (("pedido", P, SO_REF), ("parte", A, PARTE + REF + "\n")):
            crlf = {nome: texto.replace("\n", "\r\n")}
            nota, forjada = NOTA.replace("\n", "\r\n"), REF_2 + "\r\n"
            self.conferir({"write-identico": write(caminho, crlf[nome]), "write-anota": write(caminho, crlf[nome] + nota),
                           "edit-identico": edit(caminho, REF, REF), "edit-anota": edit(caminho, REF, REF + "\n" + NOTA[:-1])}, 0, **crlf)
            self.conferir({"write-forja": write(caminho, crlf[nome] + forjada),
                           "edit-forja": edit(caminho, REF, REF + "\n" + REF_2)}, 2, **crlf)

    def test_edicao_sem_texto_novo_nao_vira_erro(self):
        """O texto que não é str não tem linha de portão: no pedido sem linha protegida, segue livre e sem erro do hook."""
        self.conferir({"sem-new-string": ("Edit", {"file_path": P, "old_string": "aberto"})}, 0, pedido=SEM_LINHA)

    def test_referencia_pelo_bash_no_pedido_sem_linha_protegida(self):
        """Só no projeto: a linha do Bash que cita a referência inteira e escreve recusa, como a do selo."""
        codigo, erro = base.executar(montar(bash(f"echo '{REF}' >> docs/pedidos/arquivo/livre.md"), False))
        self.assertEqual(codigo, 2, erro)
        self.assertIn("`Provas arquivadas` escrita pelo Bash", erro)

    def test_decisao_na_pasta_do_arquivo_por_link(self):
        """A pasta `arquivo` que é link: o arquivo de fora que ela alcança vale como parte."""
        for destino, espera in (("fora", 2), ("solto", 0)):
            caso = montar(write("{raiz}/" + destino + "/n.md", base.DECISAO + "\n"), False)
            caso["arquivos"] = {"docs/pedidos/p1.md": SO_REF, "fora/n.md": "x\n", "solto/n.md": "x\n"}
            caso["links"] = {"docs/pedidos/arquivo": "../../fora"}
            with self.subTest(destino=destino):
                codigo, erro = base.executar(caso)
                self.assertEqual(codigo, espera, erro)

    def test_usos_livres_seguem_livres(self):
        self.conferir(LIVRES, 0)


if __name__ == "__main__":
    unittest.main()
