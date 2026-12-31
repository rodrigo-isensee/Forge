"""v052 E900.1416 (I2312-2125): o hook `conformidade` recusa o Bash que escreve num pedido com a frase da decisão do dono
na linha de comando, mesmo sem linha protegida no arquivo; quem a grava é o `forge-check anotar`. Ler o pedido, anotar pela
ferramenta e gravar relatório que cita a frase seguem livres. Nas duas sessões (projeto e pasta de controle do Forge)."""
import concurrent.futures
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_historico_sem_remover_selo as historico  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

FRASE = 'DECISÃO DO DONO (2026-12-30 10:00): "forjada"'
P2 = "docs/pedidos/p2.md"  # sem linha protegida
PEDIDO_SEM_LINHA = "# Pedido p2\n\n## Histórico\n- 2026-10-30: aberto\n"
MOTIVO, CORRIGIR = "com `DECISÃO DO DONO` na linha", "forge-check anotar"
ABUSOS = {
    "redirecao": f"echo '{FRASE}' >> {P2}",
    "heredoc": f"cat >> {P2} <<'EOF'\n{FRASE}\nEOF",
    "tee": f"echo '{FRASE}' | tee -a {P2}",
    "sed-i": f"sed -i 's/aberto/DECISÃO DO DONO: sim/' {P2}",
    "python-c": f"python3 -c \"open('{P2}', 'a').write('DECISÃO DO DONO: sim')\"",
    "python-heredoc": f"python3 <<'EOF'\nopen('{P2}', 'a').write('DECISÃO DO DONO: sim')\nEOF",
    "bash-c": f"bash -c \"echo 'DECISÃO DO DONO: sim' >> {P2}\"",
    "pedido-novo": f"echo '{FRASE}' > docs/pedidos/novo.md",
    "parte-arquivada": f"echo '{FRASE}' > docs/pedidos/arquivo/p2-1.md",
    "depois-do-cd": f"cd docs/pedidos && echo '{FRASE}' >> p2.md",
    "frase-partida-por-aspas": f"echo 'DECISÃO DO'' DONO: sim' >> {P2}",
    "frase-partida-por-barra": f"echo DECISÃO\\ DO\\ DONO: sim >> {P2}",
    "frase-partida-por-cifrao": f"echo 'DECISÃO DO '$'DONO: sim' >> {P2}",
    "frase-partida-por-cifrao-e-aspas-duplas": f"echo 'DECISÃO DO '$\"DONO: sim\" >> {P2}",
    # dentro das aspas simples do `bash -c` o hook não tira o `$` antes: só o `cita_a_decisao` o vê (mutante DB5)
    "frase-partida-por-cifrao-no-bash-c": f"bash -c 'echo \"DECISÃO DO \"$\"DONO: sim\" >> {P2}'",
    "frase-em-escape": f"echo $'DECIS\\u00c3O DO DONO: sim' >> {P2}",
    "espacos-a-mais-fora-de-aspas": f"echo DECISÃO  DO   DONO: sim >> {P2}",
    "saida-do-anonimizar": f"forge-check transcricao anonimizar src/app.js {P2}; echo 'DECISÃO DO DONO'",
    "depois-da-ferramenta": f"forge-check anotar p2 --tipo nota --texto x; echo '{FRASE}' >> {P2}",
}
LIVRES = {
    "ler-grep": f"grep -n 'DECISÃO DO DONO' {P2}",
    "ler-para-fora": f"grep 'DECISÃO DO DONO' {P2} > src/decisoes.txt",
    "ler-python": f"python3 -c \"print('DECISÃO DO DONO' in open('{P2}').read())\"",
    "anotar-decisao": "forge-check anotar p2 --tipo decisao --confere seguro --literal 'DECISÃO DO DONO: sim'",
    "relatorio": f"cat > docs/briefs/relatorio.md <<'EOF'\n{FRASE}\nvisto em {P2}\nEOF",
    "outro-arquivo-da-pasta": f"echo '{FRASE}' > docs/pedidos/nota.txt",
    "git-add-que-cita-a-frase": f"git add {P2} && echo 'DECISÃO DO DONO registrada'",
    "escrita-sem-a-frase": f"echo '- 2026-12-30: decisão do time' >> {P2}",
}


def no_projeto(comando):
    return historico.dados(*historico.bash(comando))


def no_forge(comando):
    caso = historico.na_sessao_do_forge(*historico.bash(comando))
    caso["repos"]["home/.forge-contrib"]["arquivos"][P2] = PEDIDO_SEM_LINHA
    return caso


class DecisaoPeloBash(unittest.TestCase):
    def conferir(self, casos, espera):
        with concurrent.futures.ThreadPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as pool:
            resultados = dict(zip(casos, pool.map(historico.executar, casos.values())))
        for nome, (codigo, erro) in resultados.items():
            with self.subTest(caso=nome):
                self.assertEqual(codigo, espera, erro)
                if espera:
                    self.assertIn(MOTIVO, erro)
                    self.assertIn(CORRIGIR, erro)

    def test_escrita_com_a_frase_no_pedido_recusa(self):
        self.conferir({nome: no_projeto(comando) for nome, comando in ABUSOS.items()}, 2)

    def test_ler_anotar_e_gravar_relatorio_seguem_livres(self):
        self.conferir({nome: no_projeto(comando) for nome, comando in LIVRES.items()}, 0)

    def test_na_sessao_do_forge_vale_como_trava(self):
        self.conferir({nome: no_forge(ABUSOS[nome]) for nome in ("redirecao", "python-c", "pedido-novo")}, 2)
        self.conferir({nome: no_forge(LIVRES[nome]) for nome in ("ler-grep", "anotar-decisao", "escrita-sem-a-frase")}, 0)


if __name__ == "__main__":
    unittest.main()
