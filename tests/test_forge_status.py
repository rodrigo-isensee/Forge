"""S3 (0.44.1): `bin/forge-status`, uma linha por pedido em curso para a statusLine, lida só do disco."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_git_herdado  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
STATUS = RAIZ / "bin" / "forge-status"
KANBAN = ("# Quadro\n\n## Aguardando o dono\n| ID | Cartão | Pedido | Responsável |\n|---|---|---|---|\n"
          "| K-1 | x | [p1](docs/pedidos/p1.md) | jarvis |\n\n## Em andamento (WIP 1 por agente)\n"
          "| ID | Cartão | Pedido | Responsável |\n|---|---|---|---|\n| K-2 | y | p2 | dev |\n\n## Pronto\n"
          "| ID | Cartão | Pedido | Responsável |\n|---|---|---|---|\n| K-3 | z | p3 | dev |\n")


class Status(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-status-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        (self.tmp / "docs" / "pedidos").mkdir(parents=True)
        (self.tmp / "KANBAN.md").write_text(KANBAN, encoding="utf-8")
        self.pedido("p1", "- 2026-11-09 10:00: aberto\n- 2026-11-09 11:00: pergunta ao dono sobre a fila\n")
        self.pedido("p2", "- 2026-11-09 09:00: aberto, PR #12\n- 2026-11-09 12:30: PR #15 aberto\x1b[31m vermelho\n")
        self.pedido("p3", "- 2026-11-09 13:00: mesclado\n")

    def pedido(self, nome, historico):
        (self.tmp / "docs" / "pedidos" / f"{nome}.md").write_text(f"# {nome}\n\n## Histórico\n{historico}", encoding="utf-8")

    def rodar(self, *args, entrada=""):
        r = subprocess.run([sys.executable, str(STATUS), *args], input=entrada, capture_output=True, text=True,
                           env=dict(os.environ, HOME=str(self.tmp)), timeout=30)
        return r.returncode, r.stdout.splitlines()

    def test_uma_linha_por_pedido_em_curso_do_mais_recente(self):
        cod, linhas = self.rodar(entrada=json.dumps({"workspace": {"current_dir": str(self.tmp)}}))
        self.assertEqual(cod, 0)
        self.assertEqual(linhas, ["p2 · Em andamento · PR #15 · 12:30 PR #15 aberto [31m vermelho",
                                  "p1 · Aguardando o dono · 11:00 pergunta ao dono sobre a fila"])

    def test_controle_c1_vira_espaco(self):
        """Review da 0.44.1: o C1 (\\x80-\\x9f; o \\x9b é o CSI de 8 bits, o \\x85 quebra linha) sai como espaço, como o C0."""
        self.pedido("p2", "- 2026-11-09 12:30: PR #15\x9b31m vermelho\x85falso\n")
        cod, linhas = self.rodar("--raiz", str(self.tmp), "--max", "1")
        self.assertEqual(cod, 0)
        self.assertEqual(linhas, ["p2 · Em andamento · PR #15 · 12:30 PR #15 31m vermelho falso", "+1"])

    def test_marca_bidirecional_vira_espaco(self):
        """R1081-RTL-NO-STATUS: U+200B a U+200F, U+202A a U+202E e U+2066 a U+2069 saem como espaço; medida: 0 impressas."""
        marcas = [chr(c) for faixa in ((0x200B, 0x200F), (0x202A, 0x202E), (0x2066, 0x2069)) for c in range(faixa[0], faixa[1] + 1)]
        self.pedido("p2", "- 2026-11-09 12:30: PR #15" + "".join(marcas) + "fim\n")
        cod, linhas = self.rodar("--raiz", str(self.tmp), "--max", "1")
        self.assertEqual(cod, 0)
        self.assertEqual(sum(m in linha for linha in linhas for m in marcas), 0, "marcas bidirecionais impressas")
        self.assertEqual(linhas, ["p2 · Em andamento · PR #15 · 12:30 PR #15" + " " * len(marcas) + "fim", "+1"])

    def test_nome_do_arquivo_sai_sem_controle(self):
        """E1.3497: ESC com OSC (troca o título do terminal) e U+202E no nome do arquivo do pedido saem como espaço."""
        self.pedido("p9\x1b]0;falso\x07\u202efim", "- 2026-11-09 14:00: aberto\n")
        cod, linhas = self.rodar("--raiz", str(self.tmp), "--max", "1")
        self.assertEqual(cod, 0)
        self.assertEqual(linhas, ["p9 ]0;falso  fim · fora do quadro · 14:00 aberto", "+2"])

    def test_titulo_da_secao_sai_sem_controle(self):
        """E1.3497: o mesmo ataque no título da seção do KANBAN.md."""
        (self.tmp / "KANBAN.md").write_text(
            KANBAN.replace("## Em andamento", "## Em\x1b]0;falso\x07\u202eandamento"), encoding="utf-8")
        cod, linhas = self.rodar("--raiz", str(self.tmp), "--max", "1")
        self.assertEqual(cod, 0)
        self.assertEqual(linhas, ["p2 · Em ]0;falso  andamento · PR #15 · 12:30 PR #15 aberto [31m vermelho", "+1"])

    def test_quebra_de_linha_no_nome_nao_vira_segunda_linha(self):
        """E1.3497: toda quebra que o `splitlines` reconhece, U+2028 e U+2029 inclusive, sai como espaço."""
        quebras = "\n\r\x0b\x0c\x1c\x1d\x1e\x85\u2028\u2029"
        self.pedido(f"p9{quebras}falsa", "- 2026-11-09 14:00: aberto\n")
        cod, linhas = self.rodar("--raiz", str(self.tmp), "--max", "1")
        self.assertEqual(cod, 0)
        self.assertEqual(linhas, [f"p9{' ' * len(quebras)}falsa · fora do quadro · 14:00 aberto", "+2"])

    def test_corte_de_60_so_na_frase_do_historico(self):
        """E1.3497: o nome comprido sai inteiro; só a frase do histórico é cortada em 60."""
        nome = "p9-" + "n" * 80
        self.pedido(nome, f"- 2026-11-09 14:00: {'f' * 61}\n")
        self.assertEqual(self.rodar("--raiz", str(self.tmp), "--max", "1")[1],
                         [f"{nome} · fora do quadro · 14:00 {'f' * 60}", "+2"])

    def test_raiz_pela_opcao_ou_pelo_cwd_do_json_e_o_maximo(self):
        self.pedido("p4", "sem histórico datado\n")
        cod, linhas = self.rodar("--raiz", str(self.tmp), "--max", "1")
        self.assertEqual(linhas, ["p2 · Em andamento · PR #15 · 12:30 PR #15 aberto [31m vermelho", "+2"])
        self.assertIn("p4 · fora do quadro · --:-- sem histórico", self.rodar(entrada=json.dumps({"cwd": str(self.tmp)}))[1])
        self.assertEqual(len(self.rodar("--raiz", str(self.tmp), "--max", "3")[1]), 3)

    def test_sem_pedido_em_curso_ou_entrada_invalida_nunca_falha(self):
        vazio = self.tmp / "vazio"
        vazio.mkdir()
        self.assertEqual(self.rodar("--raiz", str(vazio)), (0, ["forge: nenhum pedido em curso"]))
        self.assertEqual(self.rodar("--raiz", str(vazio), entrada="não é json")[1], ["forge: nenhum pedido em curso"])
        (self.tmp / "KANBAN.md").unlink()
        self.assertEqual(len(self.rodar("--raiz", str(self.tmp))[1]), 3, "sem quadro, todos ficam fora do quadro e aparecem")


VIVO = "a" + "1" * 16
AUTOR = "a" + "2" * 16
MORTO = "a" + "3" * 16
VELHO = "a" + "4" * 16


class StatusAgentes(unittest.TestCase):
    """AGENTE-ENCERRA-NA-ENTREGA (a) (v048 E14.832): `--agentes` mostra os agentes vivos e os parados do registro
    de agentes do hook `agentes`. Subprocesso com o ambiente limpo e o Python com `-I`."""
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-status-agentes-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.projeto = self.tmp / "projeto"
        (self.projeto / ".forge" / "run").mkdir(parents=True)
        (self.projeto / ".forge" / "versao").write_text("0.48.4\n", encoding="utf-8")
        subprocess.run(["git", "init", "-q", str(self.projeto)], check=True, env=sem_git_herdado(HOME=str(self.tmp)))
        self.agora = time.time()

    def gravar(self, estado):
        (self.projeto / ".forge" / "run" / "agentes.json").write_text(json.dumps(estado), encoding="utf-8")

    def rodar(self, pasta=None):
        r = subprocess.run([sys.executable, "-I", str(STATUS), "--agentes", "--raiz", str(pasta or self.projeto)],
                           capture_output=True, text=True, env=sem_git_herdado(HOME=str(self.tmp)), timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.splitlines()

    def test_vivos_e_parados_do_registro(self):
        """O vivo, o autor parado (retomável) e a lápide (liberado); o autor que voltou a rodar só conta como vivo."""
        self.gravar({"agentes": [{"id": VIVO, "tipo": "forge:qa", "descricao": "QA do item", "desde": self.agora - 120,
                                  "branches": ["melhoria/x"]}],
                     "autores": [{"id": AUTOR, "desde": self.agora - 300, "escrita": ["melhoria/y"]},
                                 {"id": VIVO, "desde": self.agora - 600, "escrita": ["melhoria/x"]}],
                     "lapides": [{"id": MORTO, "desde": self.agora - 60, "descricao": "d", "branches": ["melhoria/z"]}]})
        self.assertEqual(self.rodar(), [
            "agentes: 1 vivos, 2 parados",
            f"agente vivo: {VIVO} · forge:qa · melhoria/x · há 2 min · QA do item",
            f"agente parado: {AUTOR} · retomável · melhoria/y · há 5 min",
            f"agente parado: {MORTO} · liberado · melhoria/z · há 1 min"])

    def test_vencidos_pelo_prazo_do_projeto_ficam_fora(self):
        """O `expiracao_horas` do projeto vale para vivos e parados, como no hook."""
        (self.projeto / ".forge" / "config.json").write_text(json.dumps({"expiracao_horas": 1}), encoding="utf-8")
        self.gravar({"agentes": [{"id": VELHO, "tipo": "forge:qa", "desde": self.agora - 7200}],
                     "autores": [{"id": AUTOR, "desde": self.agora - 7200, "escrita": ["melhoria/y"]}]})
        self.assertEqual(self.rodar(), ["agentes: 0 vivos, 0 parados"])

    def test_reserva_sem_id_tipo_branch_nem_descricao(self):
        """A reserva ainda sem SubagentStart: os campos ausentes têm o texto de sobra, nunca `None`."""
        self.gravar({"agentes": [{"id": None, "desde": self.agora - 30}]})
        self.assertEqual(self.rodar(), ["agentes: 1 vivos, 0 parados", "agente vivo: reserva · ? · sem branch · há 0 min"])

    def test_lapide_sem_id_fica_fora(self):
        self.gravar({"agentes": [], "lapides": [{"id": None, "desde": self.agora - 60, "branches": ["melhoria/z"]}]})
        self.assertEqual(self.rodar(), ["agentes: 0 vivos, 0 parados"])

    def test_registro_ilegivel_vira_linha_e_sai_com_zero(self):
        (self.projeto / ".forge" / "run" / "agentes.json").write_text("{quebrado", encoding="utf-8")
        linhas = self.rodar()
        self.assertEqual(len(linhas), 1)
        self.assertTrue(linhas[0].startswith("agentes: registro ilegível ("), linhas)

    def test_vivo_com_desde_nao_finito_ou_id_lista_vira_linha_e_sai_com_zero(self):
        """Review A1 e sondas S1 e S2: `desde` Infinity ou inteiro de 400 dígitos num vivo, e `id` lista, são registro
        ilegível (uma linha, saída 0), como o `desde` não finito de `autores` e `lapides` no hook."""
        arquivo = self.projeto / ".forge" / "run" / "agentes.json"
        for corpo, motivo in (('{"agentes":[{"id":"%s","tipo":"forge:qa","desde":Infinity}]}' % VIVO, "não é número finito"),
                              ('{"agentes":[{"id":"%s","tipo":"forge:qa","desde":1%s}]}' % (VIVO, "0" * 400),
                               "não é número finito"),
                              ('{"agentes":[{"id":["l"],"tipo":"forge:qa","desde":%d}]}' % self.agora, "unhashable")):
            with self.subTest(motivo=motivo, corpo=corpo[:60]):
                arquivo.write_text(corpo, encoding="utf-8")
                linhas = self.rodar()
                self.assertEqual(len(linhas), 1, linhas)
                self.assertTrue(linhas[0].startswith("agentes: registro ilegível ("), linhas)
                self.assertIn(motivo, linhas[0])

    def test_fora_de_projeto(self):
        fora = self.tmp / "fora"
        fora.mkdir()
        self.assertEqual(self.rodar(fora), ["agentes: fora de um projeto do Forge"])


if __name__ == "__main__":
    unittest.main()
