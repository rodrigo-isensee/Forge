"""v052 E900.1420: o título do PR mudado depois do rótulo `afrouxa-regra` pede o rótulo de novo.

A catraca inteira roda sobre um repositório descartável, com respostas falsas da API no lugar da rede."""
import contextlib
import io
import os
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_catraca_mensagens  # noqa: E402
from ambiente_git import sem_manutencao  # noqa: E402

COBRE = ("tests/catraca.py",)
catraca = test_catraca_mensagens.catraca
COM_MARCA = "feat(x): y [afrouxa-regra: R-CONFORMIDADE]"
ANTES, ROTULO_AS, DEPOIS = "2026-01-02T09:30:00Z", "2026-01-02T10:00:00Z", "2026-01-02T10:30:00Z"
PEDE = "o título do PR mudou depois do rótulo"


def rotulo(quando=ROTULO_AS, evento="labeled", conta="dona"):
    return {"event": evento, "label": {"name": catraca.ROTULO}, "actor": {"login": conta}, "created_at": quando}


def troca(quando, de="a", para="b", conta="autor"):
    return {"event": "renamed", "rename": {"from": de, "to": para}, "actor": {"login": conta}, "created_at": quando}


class TituloPedeRotulo(test_catraca_mensagens.Caso):
    def roda_com_api(self, eventos, titulo=COM_MARCA, arquivo=".githooks/pre-push", pr_responde=True):
        """(código de saída, saída) da catraca com `eventos` na API; `eventos` que é exceção é levantada na consulta deles."""
        self.escreve(arquivo, "mudou\n")
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", "c")  # a segunda rodada do mesmo teste não muda arquivo
        head = subprocess.run(["git", "-C", str(self.repo), "rev-parse", "HEAD"], env=sem_manutencao(self.env),
                              capture_output=True, text=True, check=True, timeout=60).stdout.strip()
        execucoes = [{"event": "pull_request", "head_sha": head, "created_at": q, "pull_requests": [{"number": 7}]}
                     for q in ("2026-01-02T09:00:00Z", "2026-01-02T10:00:05Z", "2026-01-02T10:30:05Z")]
        self.paginas = []

        def requisicao(caminho, token):
            if "/issues/7/events" in caminho:
                if isinstance(eventos, Exception):
                    raise eventos
                pagina = int(caminho.rsplit("page=", 1)[1])
                self.paginas.append(pagina)
                return eventos[(pagina - 1) * 100:pagina * 100]
            if "/actions/runs" in caminho:
                return {"workflow_runs": execucoes}
            if not pr_responde:
                raise OSError("fora")
            return {"number": 7, "head": {"ref": "pr", "repo": {"full_name": "o/r"}}, "base": {"ref": "develop", "repo": {"full_name": "o/r"}}}

        env = {**self.env, "GITHUB_TOKEN": "t", "GITHUB_REPOSITORY": "o/r", "PR_NUMBER": "7", "HEAD_SHA": head, "PR_TITULO": titulo}
        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(catraca, "requisicao", requisicao), \
                contextlib.redirect_stdout(io.StringIO()) as saida:
            rc = catraca.main(["--raiz", str(self.repo), "--base", "base", "--pr", "7"])
        return rc, saida.getvalue()

    def pede_de_novo(self, eventos, **kw):
        rc, saida = self.roda_com_api(eventos, **kw)
        self.assertEqual(rc, catraca.ESPERA, saida)
        self.assertIn(PEDE, saida)
        self.assertIn("acerte o título antes e peça ao dono que tire o rótulo e o ponha de novo", saida)
        self.assertNotIn("liberada", saida)

    def vale(self, eventos, **kw):
        rc, saida = self.roda_com_api(eventos, **kw)
        self.assertEqual(rc, 0, saida)
        self.assertNotIn(PEDE, saida)

    def test_titulo_igual_segue_valendo(self):
        self.vale([rotulo()])

    def test_titulo_mudado_antes_do_rotulo_segue_valendo(self):
        self.vale([troca(ANTES), rotulo()])

    def test_titulo_mudado_depois_pede_de_novo(self):
        self.pede_de_novo([rotulo(), troca(DEPOIS)])

    def test_rotulo_posto_de_novo_volta_a_valer(self):
        self.vale([rotulo(), troca(DEPOIS), rotulo("2026-01-02T10:40:00Z", "unlabeled"), rotulo("2026-01-02T10:41:00Z")])

    def test_pede_de_novo_tambem_quando_valeria_pelo_conteudo(self):
        """Head com execução depois do rótulo: sem a troca, o conteúdo igual o manteria; com ela, não."""
        eventos = [rotulo("2026-01-02T10:00:03Z")]
        with mock.patch.object(catraca, "rotulo_liberado", lambda *a: False):
            self.vale(eventos)
            self.pede_de_novo(eventos + [troca(DEPOIS)])

    def test_trocado_e_devolvido_pede_de_novo(self):
        self.pede_de_novo([rotulo(), troca(DEPOIS, COM_MARCA, "outro"), troca("2026-01-02T10:31:00Z", "outro", COM_MARCA)])

    def test_varios_eventos_em_qualquer_ordem(self):
        """Uma troca antes e outra depois: a de antes, lida por último, não esconde a de depois."""
        self.pede_de_novo([troca(DEPOIS), rotulo(), troca(ANTES)])

    def test_hora_igual_pede_de_novo(self):
        self.pede_de_novo([troca(ROTULO_AS), rotulo()])

    def test_troca_por_qualquer_conta_pede_de_novo(self):
        for conta in ("dona", "autor", "robo[bot]"):
            with self.subTest(conta):
                self.pede_de_novo([rotulo(), troca(DEPOIS, conta=conta)])

    def test_rotulo_de_outra_conta_nao_repoe_o_da_dona(self):
        rc, saida = self.roda_com_api([rotulo(), troca(DEPOIS), rotulo("2026-01-02T10:40:00Z", conta="autor")])
        self.assertEqual(rc, catraca.ESPERA, saida)
        self.assertIn("falta o rótulo do dono", saida)

    def test_troca_na_segunda_pagina_e_vista(self):
        self.pede_de_novo([rotulo()] + [{"event": "mentioned", "created_at": ANTES}] * 99 + [troca(DEPOIS)])
        self.assertEqual(self.paginas, [1, 2])

    def test_lista_longa_demais_recusa_e_diz_por_que(self):
        rc, saida = self.roda_com_api([rotulo()] + [{"event": "mentioned", "created_at": ANTES}] * 300)
        self.assertEqual(rc, 1, saida)
        self.assertIn("incompleta ou passa de", saida)

    def test_eventos_que_nao_vieram_recusam_e_dizem_por_que(self):
        rc, saida = self.roda_com_api(OSError("fora"))
        self.assertEqual(rc, 1, saida)
        self.assertIn("a API do GitHub não respondeu por inteiro", saida)

    def test_pr_que_nao_veio_fica_vermelho_e_nao_espera(self):
        rc, saida = self.roda_com_api([rotulo(), troca(DEPOIS)], pr_responde=False)
        self.assertEqual(rc, 1, saida)
        self.assertIn("o PR não respondeu", saida)
        self.assertIn(PEDE, saida)

    def test_sem_a_espera_a_recusa_diz_a_causa(self):
        """O título novo perdeu a marca e a violação não é só de arquivo protegido: vermelho, com a causa na saída."""
        (self.repo / "docs/regras/R-X.md").unlink()
        rc, saida = self.roda_com_api([rotulo(), troca(DEPOIS)], titulo="feat(x): y")
        self.assertEqual(rc, 1, saida)
        self.assertRegex(next(l for l in saida.splitlines() if PEDE in l), test_catraca_mensagens.FORMATO)

    def test_pr_que_nao_precisa_do_rotulo_nao_muda(self):
        rc, saida = self.roda_com_api([rotulo(), troca(DEPOIS)], titulo="docs: y", arquivo="docs/nota.md")
        self.assertEqual((rc, self.paginas), (0, []), saida)
        self.assertNotIn(PEDE, saida)

    def test_sem_rotulo_a_troca_nao_muda_a_mensagem(self):
        rc, saida = self.roda_com_api([troca(DEPOIS)])
        self.assertEqual(rc, catraca.ESPERA, saida)
        self.assertIn("falta o rótulo do dono", saida)
        self.assertNotIn(PEDE, saida)


if __name__ == "__main__":
    unittest.main()
