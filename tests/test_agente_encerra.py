"""AGENTE-ENCERRA-NA-ENTREGA (v048 E14.849, decisão do dono 1c de 30/11): o agente encerra quando a entrega é conferida, sem tarefa
ou vigia em segundo plano; a volta de revisão, testes ou conflito retoma o mesmo agente pelo histórico; agente novo só quando o
histórico se perdeu (registro sem o id ou sessão reiniciada).

Uma classe por regra do `hooks/agentes.py`: a conferida passa o agente a parado (sai dos ativos, entra em `autores` com o id, a
sessão e a conferida); o autor de outra sessão sai do aviso de retomada; o `SubagentStop` grava a sessão do autor."""
import contextlib
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_git_herdado  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

HOOKS = str(Path(__file__).resolve().parent.parent / "hooks")
if HOOKS not in sys.path:
    sys.path.insert(0, HOOKS)
import agentes  # noqa: E402

A, B = "a0123456789abcdef", "afedcba9876543210"
BRIEF = "docs/briefs/p1-tech-lead-1.md"


class Falso:
    """O mínimo do `Hook` que o encerramento usa: raiz, cwd, campos do evento, pasta do estado e o erros.log em lista."""

    def __init__(self, raiz, sessao=None):
        self.raiz, self.nome, self.erros, self.sessao = raiz, "agentes", [], sessao

    def cwd(self):
        return self.raiz

    def campo(self, nome):
        return self.sessao if nome == "session_id" else None

    def run(self):
        return self.raiz / "run"

    def registrar_erro(self, erro):
        self.erros.append(erro)


def git(raiz, *args):
    return subprocess.run(["git", "-C", str(raiz), *args], capture_output=True, text=True, check=True,
                          env=sem_git_herdado(GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t",
                                              GIT_COMMITTER_EMAIL="t@t")).stdout.strip()


class Encerra(unittest.TestCase):
    """A `entrega conferida` depois do selo, com o commit só da branch do brief, passa o agente a parado."""

    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.raiz = Path(os.path.realpath(self.pasta.name))
        git(self.raiz, "init", "-q", "-b", "develop")
        git(self.raiz, "commit", "-q", "--allow-empty", "-m", "base")
        self.da_base = git(self.raiz, "rev-parse", "HEAD")
        git(self.raiz, "switch", "-q", "-c", "melhoria/a")
        git(self.raiz, "commit", "-q", "--allow-empty", "-m", "entrega")
        self.entrega = git(self.raiz, "rev-parse", "HEAD")
        (self.raiz / "docs" / "briefs").mkdir(parents=True)
        (self.raiz / "docs" / "pedidos").mkdir()
        (self.raiz / "run").mkdir()
        dados = b"Agente destino: forge:tech-lead\nPedido: p1\nBranch: melhoria/a   Base: develop\n\n## Objetivo\nFazer.\n"
        (self.raiz / BRIEF).write_bytes(dados)
        self.sha = hashlib.sha256(dados).hexdigest()
        self.registro = {"id": A, "tipo": "forge:tech-lead", "desde": 1.0, "escrita": ["melhoria/a"], "sessao": "s1",
                         "briefs": [{"caminho": BRIEF, "sha256": self.sha}]}

    def tearDown(self):
        self.pasta.cleanup()

    def historico(self, *linhas):
        (self.raiz / "docs" / "pedidos" / "p1.md").write_text("# p1\n\n## Histórico\n" + "".join(f"{l}\n" for l in linhas),
                                                              encoding="utf-8")

    def encerrar(self, registro=None):
        hook = Falso(self.raiz, "s2")
        agentes_, autores = agentes.encerrar_conferidos(hook, [registro or self.registro], [], 5.0)
        self.assertEqual(hook.erros, [])
        return agentes_, autores

    def selo(self):
        return f"- 2026-11-30 20:40: brief selado {BRIEF} {self.sha}"

    def test_conferida_depois_do_selo_passa_a_parado_com_id_sessao_e_conferida(self):
        self.historico(self.selo(), f"- 2026-11-30 21:00: entrega conferida {self.entrega}")
        ativos, autores = self.encerrar()
        self.assertEqual(ativos, [])
        self.assertEqual(autores, [{"id": A, "desde": 5.0, "escrita": ["melhoria/a"], "conferida": self.entrega, "sessao": "s1"}])
        self.assertIn(f"id={A} status=parado motivo=entrega-conferida-{self.entrega[:12]}",
                      (self.raiz / "run" / "liberacoes.log").read_text(encoding="ascii"))

    def test_o_disparo_encerra_antes_do_teto_e_grava_o_autor(self):
        """Pelo `atualizar_estado`: o disparo (PreToolUse) encerra o conferido antes de contar o teto (a vaga volta à fila)."""
        self.historico(self.selo(), f"- 2026-11-30 21:00: entrega conferida {self.entrega}")
        (self.raiz / "run" / "agentes.json").write_text(json.dumps({"agentes": [{**self.registro, "desde": agentes.time.time()}]}),
                                                         encoding="utf-8")
        hook = Falso(self.raiz, "s1")
        hook.trava, hook.expira_s = contextlib.nullcontext, (lambda: 3600.0)
        vistos = []

        def lancar(_hook, ativos, agora, _lidos):  # o teto vê os ativos; a reserva entra como no real
            vistos.append(list(ativos))
            ativos.append({"id": None, "tipo": "Explore", "descricao": "", "desde": agora})

        sem_morto = mock.Mock(soltos=[], return_value=False)
        with mock.patch.object(agentes, "Liberacao", return_value=sem_morto), mock.patch.object(agentes, "Maquina"), \
                mock.patch.object(agentes, "lancar", side_effect=lancar):
            agentes.atualizar_estado(hook, "PreToolUse", "Agent", [])
        self.assertEqual(vistos, [[]])
        gravado = json.loads((self.raiz / "run" / "agentes.json").read_text(encoding="utf-8"))
        self.assertEqual([(a["id"], a["conferida"]) for a in gravado["autores"]], [(A, self.entrega)])

    def test_sem_conferida_o_agente_segue_ativo(self):
        self.historico(self.selo())
        self.assertEqual(self.encerrar(), ([self.registro], []))

    def test_conferida_antes_do_selo_nao_encerra(self):
        self.historico(f"- 2026-11-30 19:00: entrega conferida {self.entrega}", self.selo())
        self.assertEqual(self.encerrar(), ([self.registro], []))

    def test_conferida_de_commit_da_base_nao_encerra(self):
        """A conferida de outro item que a base trouxe (commit da `Base:`) não é desta branch."""
        self.historico(self.selo(), f"- 2026-11-30 21:00: entrega conferida {self.da_base}")
        self.assertEqual(self.encerrar(), ([self.registro], []))

    def test_brief_mudado_depois_da_reserva_nao_encerra(self):
        self.historico(self.selo(), f"- 2026-11-30 21:00: entrega conferida {self.entrega}")
        outro = {**self.registro, "briefs": [{"caminho": BRIEF, "sha256": "0" * 64}]}
        self.assertEqual(self.encerrar(outro), ([outro], []))
        (self.raiz / BRIEF).write_bytes((self.raiz / BRIEF).read_bytes() + b"Mudado depois da reserva.\n")
        self.assertEqual(self.encerrar(), ([self.registro], []))  # o selo e a reserva são do brief de antes

    def test_registro_sem_id_ou_sem_escrita_fica(self):
        self.historico(self.selo(), f"- 2026-11-30 21:00: entrega conferida {self.entrega}")
        for registro in ({**self.registro, "id": None}, {**self.registro, "escrita": []},
                         {**self.registro, "tipo": agentes.RETOMADA}):
            with self.subTest(registro=registro):
                self.assertEqual(self.encerrar(registro), ([registro], []))

    def test_sessao_do_evento_quando_o_registro_nao_tem(self):
        self.historico(self.selo(), f"- 2026-11-30 21:00: entrega conferida {self.entrega}")
        registro = {k: v for k, v in self.registro.items() if k != "sessao"}
        self.assertEqual(self.encerrar(registro)[1][0]["sessao"], "s2")

    def test_selo_de_outro_brief_no_meio_nao_apaga_o_selo(self):
        self.historico(self.selo(), f"- 2026-11-30 20:50: brief selado docs/briefs/outro.md {'1' * 64}",
                       f"- 2026-11-30 21:00: entrega conferida {self.entrega}")
        self.assertEqual(self.encerrar()[0], [])

    def test_segundo_brief_do_registro_com_a_conferida_encerra(self):
        """O primeiro brief sem conferida não esconde o segundo, que a tem."""
        dados = b"Agente destino: forge:tech-lead\nPedido: p2\nBranch: melhoria/a   Base: develop\n"
        (self.raiz / "docs" / "briefs" / "p2-tech-lead-1.md").write_bytes(dados)
        (self.raiz / "docs" / "pedidos" / "p2.md").write_text("## Histórico\n", encoding="utf-8")
        self.historico(self.selo(), f"- 2026-11-30 21:00: entrega conferida {self.entrega}")
        primeiro = {"caminho": "docs/briefs/p2-tech-lead-1.md", "sha256": hashlib.sha256(dados).hexdigest()}
        registro = {**self.registro, "briefs": [primeiro, *self.registro["briefs"]]}
        self.assertEqual(self.encerrar(registro)[0], [])

    def test_sem_brief_sem_campo_ou_sem_branch_fica_sem_erro(self):
        """Brief sumido, cabeçalho sem `Base:`, pedido inexistente e branch inexistente: o agente segue ativo e nada vai ao
        erros.log."""
        self.historico(self.selo(), f"- 2026-11-30 21:00: entrega conferida {self.entrega}")
        sem_base = b"Pedido: p1\nBranch: melhoria/a\n"
        sem_pedido = b"Pedido: p9\nBranch: melhoria/a   Base: develop\n"
        sem_branch = b"Pedido: p1\nBranch: melhoria/nao-existe   Base: develop\n"
        for nome, dados in (("sumido", None), ("sem base", sem_base), ("sem pedido", sem_pedido), ("sem branch", sem_branch)):
            with self.subTest(nome):
                (self.raiz / BRIEF).unlink(missing_ok=True)
                if dados is not None:
                    (self.raiz / BRIEF).write_bytes(dados)
                sha = hashlib.sha256(dados or b"").hexdigest()
                self.historico(f"- 2026-11-30 20:40: brief selado {BRIEF} {sha}", f"- 2026-11-30 21:00: entrega conferida {self.entrega}")
                registro = {**self.registro, "briefs": [{"caminho": BRIEF, "sha256": sha}]}
                self.assertEqual(self.encerrar(registro), ([registro], []))

    def test_pedido_fora_do_limite_ou_nao_regular_nao_le(self):
        pedido = self.raiz / "docs" / "pedidos" / "p1.md"
        self.historico(self.selo())
        with mock.patch.object(agentes, "LIMITE_DO_PEDIDO", 4):
            self.assertIsNone(agentes.ler_pedido(pedido))
        self.assertIn("## Histórico", agentes.ler_pedido(pedido))
        fila = self.raiz / "fila"
        os.mkfifo(fila)
        self.assertIsNone(agentes.ler_pedido(fila))

    def test_campo_fora_da_forma_nao_vale(self):
        self.assertIsNone(agentes.campo_do_brief("Branch: a/../x", "Branch"))
        self.assertIsNone(agentes.campo_do_brief("Branch: ../x", "Branch"))
        self.assertIsNone(agentes.campo_do_brief("Branch: -x", "Branch"))
        self.assertEqual(agentes.campo_do_brief("Branch: melhoria/a   Base: develop", "Base"), "develop")

    def test_formas_iguais_as_do_forge_check(self):
        fc = agentes.forge_check()
        self.assertEqual(agentes.SELO_NO_HISTORICO.pattern, fc.BRIEF_SELADO.pattern)
        self.assertEqual(agentes.CONFERIDA_NO_HISTORICO.pattern, fc.ENTREGA_CONFERIDA.pattern)
        self.assertEqual(agentes.LIMITE_DO_PEDIDO, fc.TETO_DO_PEDIDO_NO_SELO)


class HistoricoPerdido(unittest.TestCase):
    """O autor de outra sessão (sessão reiniciada) sai do aviso de retomada: o agente novo com a mesma tarefa é o caminho."""

    def test_outra_sessao_sai_do_aviso_e_a_mesma_fica(self):
        autores = [{"id": A, "desde": 1.0, "escrita": ["melhoria/a"], "sessao": "s1"}]
        self.assertEqual(agentes.autores_retomaveis(autores, [], [], {"melhoria/a"}, "s1"), [f"melhoria/a: {A}"])
        self.assertEqual(agentes.autores_retomaveis(autores, [], [], {"melhoria/a"}, "s2"), [])

    def test_sem_sessao_de_um_lado_vale_o_historico(self):
        self.assertEqual(agentes.autores_retomaveis([{"id": A, "desde": 1.0, "escrita": ["melhoria/a"]}], [], [],
                                                    {"melhoria/a"}, "s2"), [f"melhoria/a: {A}"])
        self.assertEqual(agentes.autores_retomaveis([{"id": A, "desde": 1.0, "escrita": ["melhoria/a"], "sessao": "s1"}], [], [],
                                                    {"melhoria/a"}, None), [f"melhoria/a: {A}"])

    def test_aviso_aponta_a_retomada_pelo_historico(self):
        aviso = agentes.aviso_de_autor([f"melhoria/a: {A}"])
        self.assertIn("na volta (revisão, testes, conflito)", aviso)
        self.assertIn("só se o histórico se perdeu", aviso)


class SessaoDoAutor(unittest.TestCase):
    """O `SubagentStop` grava a sessão do evento no autor, para saber depois se o histórico se perdeu."""

    def test_guarda_a_sessao_do_evento(self):
        extra = agentes.sessao_do_evento(Falso(Path("/x"), "s1"))
        self.assertEqual(agentes.guardar_autores([], [{"id": B, "escrita": ["melhoria/b"]}], 2.0, extra),
                         [{"id": B, "desde": 2.0, "escrita": ["melhoria/b"], "sessao": "s1"}])

    def test_sem_session_id_nada_grava(self):
        self.assertEqual(agentes.sessao_do_evento(Falso(Path("/x"), "")), {})
        self.assertEqual(agentes.sessao_do_evento(Falso(Path("/x"), ["s1"])), {})


if __name__ == "__main__":
    unittest.main()
