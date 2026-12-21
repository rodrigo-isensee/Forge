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


class Cenario(unittest.TestCase):
    """Repositório com a `develop` e a `melhoria/a`, o brief selável, o pedido e o registro do autor."""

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
        dados = self.cabecalho()
        (self.raiz / BRIEF).write_bytes(dados)
        self.sha = hashlib.sha256(dados).hexdigest()
        self.registro = {"id": A, "tipo": "forge:tech-lead", "desde": 1.0, "escrita": ["melhoria/a"], "sessao": "s1",
                         "briefs": [{"caminho": BRIEF, "sha256": self.sha}]}

    def tearDown(self):
        self.pasta.cleanup()

    def cabecalho(self, pedido="p1", branch="melhoria/a", base="develop", base_sha=None, etapa="codigo", ler=""):
        """Os bytes de um brief com o cabeçalho do `brief gerar` (Base-sha padrão: o commit da base) e o `## Ler` dado."""
        return (f"Agente destino: forge:tech-lead\nPedido: {pedido}\nBranch: {branch}   Base: {base}   "
                f"Base-sha: {base_sha or self.da_base}\nEtapa: {etapa}   Cobre: E1.1\n\n## Ler\n{ler}\n## Objetivo\nFazer.\n").encode()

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


class Encerra(Cenario):
    """A `entrega conferida` depois do selo, com o commit só da branch do brief, passa o agente a parado."""

    def test_conferida_depois_do_selo_passa_a_parado_com_id_sessao_e_conferida(self):
        self.historico(self.selo(), f"- 2026-11-30 21:00: entrega conferida {self.entrega}")
        ativos, autores = self.encerrar()
        self.assertEqual(ativos, [])
        self.assertEqual(autores, [{"id": A, "desde": 5.0, "escrita": ["melhoria/a"], "briefs": self.registro["briefs"],
                                    "conferida": self.entrega, "sessao": "s1"}])  # briefs: o M14 (2) do v049 lê a cópia na retomada
        self.assertIn(f"id={A} status=parado motivo=entrega-conferida-{self.entrega[:12]}",
                      (self.raiz / "run" / "liberacoes.log").read_text(encoding="ascii"))

    def test_o_disparo_encerra_antes_do_teto_e_grava_o_autor(self):
        """Pelo `atualizar_estado`: o disparo (PreToolUse) encerra o conferido antes de contar o teto (a vaga volta à fila)."""
        self.historico(self.selo(), f"- 2099-01-01 00:00: entrega conferida {self.entrega}")  # depois do início (agora)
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
        dados = self.cabecalho("p2")
        (self.raiz / "docs" / "briefs" / "p2-tech-lead-1.md").write_bytes(dados)
        (self.raiz / "docs" / "pedidos" / "p2.md").write_text("## Histórico\n", encoding="utf-8")
        self.historico(self.selo(), f"- 2026-11-30 21:00: entrega conferida {self.entrega}")
        primeiro = {"caminho": "docs/briefs/p2-tech-lead-1.md", "sha256": hashlib.sha256(dados).hexdigest()}
        registro = {**self.registro, "briefs": [primeiro, *self.registro["briefs"]]}
        self.assertEqual(self.encerrar(registro)[0], [])

    def test_sem_brief_sem_campo_ou_sem_branch_fica_sem_erro(self):
        """Brief sumido, cabeçalho sem `Base:` ou sem `Base-sha:`, pedido inexistente e branch inexistente: o agente segue ativo e
        nada vai ao erros.log."""
        self.historico(self.selo(), f"- 2026-11-30 21:00: entrega conferida {self.entrega}")
        sem_base = f"Pedido: p1\nBranch: melhoria/a   Base-sha: {self.da_base}\n".encode()
        sem_base_sha = b"Pedido: p1\nBranch: melhoria/a   Base: develop\n"
        sem_pedido = self.cabecalho("p9")
        sem_branch = self.cabecalho(branch="melhoria/nao-existe")
        for nome, dados in (("sumido", None), ("sem base", sem_base), ("sem base-sha", sem_base_sha), ("sem pedido", sem_pedido),
                            ("sem branch", sem_branch)):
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
        self.assertEqual(agentes.ETAPAS_DE_PARECER, fc.ETAPAS_DE_PARECER)


class RaizSemBranch(Cenario):
    """Review A1 (S1): a raiz da sessão não tem a branch nem o commit conferido (as cópias são clones, sem fetch na raiz); o git roda
    na cópia que o brief nomeia (`cópia só sua`), direto numa pasta de cópias."""

    def setUp(self):
        super().setUp()
        self.copia = self.raiz / ".forge" / "wt" / "a-tech-lead"
        git(self.raiz, "clone", "-q", "--branch", "melhoria/a", str(self.raiz), str(self.copia))
        git(self.copia, "commit", "-q", "--allow-empty", "-m", "volta")
        self.entrega = git(self.copia, "rev-parse", "HEAD")  # só na cópia
        git(self.raiz, "switch", "-q", "develop")
        git(self.raiz, "branch", "-q", "-D", "melhoria/a")
        self.brief(f"- cópia só sua (novo) (CLONE-NOME-UNICO): `{self.copia}`, criada com `forge-copia clone`\n")

    def brief(self, ler):
        dados = self.cabecalho(ler=ler)
        (self.raiz / BRIEF).write_bytes(dados)
        self.sha = hashlib.sha256(dados).hexdigest()
        self.registro = {**self.registro, "briefs": [{"caminho": BRIEF, "sha256": self.sha}]}

    def test_sonda_s1_a_raiz_sem_a_branch_encerra_pela_copia(self):
        self.assertIsNone(agentes.forge_check().sha_do_commit(self.raiz, "refs/heads/melhoria/a"))
        self.historico(self.selo(), f"- 2026-11-30 21:00: entrega conferida {self.entrega}")
        self.assertEqual(self.encerrar()[0], [])

    def test_copia_fora_da_pasta_de_copias_vale_a_raiz_e_nada_encerra(self):
        fora = self.raiz / "outra" / "a-tech-lead"
        fora.parent.mkdir()
        self.copia.rename(fora)
        self.brief(f"- cópia só sua (novo): `{fora}`\n")
        self.historico(self.selo(), f"- 2026-11-30 21:00: entrega conferida {self.entrega}")
        self.assertEqual(self.encerrar(), ([self.registro], []))

    def test_copia_que_nao_existe_vale_a_raiz_e_nada_encerra(self):
        self.brief(f"- cópia só sua (novo): `{self.copia.parent / 'nao-existe'}`\n")
        self.historico(self.selo(), f"- 2026-11-30 21:00: entrega conferida {self.entrega}")
        self.assertEqual(self.encerrar(), ([self.registro], []))


class ConferidaDoRegistro(Cenario):
    """Segurança A1: a conferida só encerra o registro que já rodava quando ela foi gravada e que é de entrega (brief fora das
    ETAPAS_DE_PARECER); a instância nova com o mesmo brief e o revisor paralelo na mesma branch seguem ativos."""

    def test_sonda_s1_reabertura_com_o_mesmo_brief_depois_da_conferida_segue_ativa(self):
        linha = f"- 2026-11-30 21:00: entrega conferida {self.entrega}"
        self.historico(self.selo(), linha)
        nova = {**self.registro, "id": B, "desde": agentes.hora_da_linha(linha) + 120}
        self.assertEqual(self.encerrar(nova), ([nova], []))

    def test_conferida_do_mesmo_minuto_do_inicio_nao_conta(self):
        linha = f"- 2026-11-30 21:00: entrega conferida {self.entrega}"
        self.historico(self.selo(), linha)
        registro = {**self.registro, "desde": agentes.hora_da_linha(linha) + 30}
        self.assertEqual(self.encerrar(registro), ([registro], []))
        registro = {**self.registro, "desde": agentes.hora_da_linha(linha)}
        self.assertEqual(self.encerrar(registro)[0], [])  # gravada a partir do início: encerra

    def test_desde_fora_da_forma_nao_encerra(self):
        self.historico(self.selo(), f"- 2026-11-30 21:00: entrega conferida {self.entrega}")
        registro = {**self.registro, "desde": "1"}
        self.assertEqual(self.encerrar(registro), ([registro], []))

    def test_sonda_s3_dois_registros_na_mesma_branch_so_o_da_entrega_sai(self):
        qa = "docs/briefs/p1-qa-1.md"
        dados = self.cabecalho(etapa="qa")
        (self.raiz / qa).write_bytes(dados)
        sha_qa = hashlib.sha256(dados).hexdigest()
        self.historico(self.selo(), f"- 2026-11-30 20:45: brief selado {qa} {sha_qa}",
                       f"- 2026-11-30 21:00: entrega conferida {self.entrega}")
        revisor = {**self.registro, "id": B, "tipo": "forge:qa-engineer", "briefs": [{"caminho": qa, "sha256": sha_qa}]}
        hook = Falso(self.raiz, "s2")
        ativos, autores = agentes.encerrar_conferidos(hook, [self.registro, revisor], [], 5.0)
        self.assertEqual((ativos, [a["id"] for a in autores], hook.erros), ([revisor], [A], []))


class BaseQueNaoResolve(Cenario):
    """Segurança A2 (S2): sem a ref da `Base:` o `Base-sha:` do brief exclui a base; sem o `Base-sha:` na cópia, nada encerra."""

    def test_sonda_s2_base_apagada_e_conferida_de_commit_da_develop_segue_ativo(self):
        dados = self.cabecalho(base="base-apagada")
        (self.raiz / BRIEF).write_bytes(dados)
        self.sha = hashlib.sha256(dados).hexdigest()
        registro = {**self.registro, "briefs": [{"caminho": BRIEF, "sha256": self.sha}]}
        self.historico(self.selo(), f"- 2026-11-30 21:00: entrega conferida {self.da_base}")
        self.assertEqual(self.encerrar(registro), ([registro], []))
        self.historico(self.selo(), f"- 2026-11-30 21:00: entrega conferida {self.entrega}")
        self.assertEqual(self.encerrar(registro)[0], [])  # a da branch encerra, pelo Base-sha

    def test_base_sha_que_nao_resolve_nada_encerra(self):
        dados = self.cabecalho(base_sha="0" * 40)
        (self.raiz / BRIEF).write_bytes(dados)
        self.sha = hashlib.sha256(dados).hexdigest()
        registro = {**self.registro, "briefs": [{"caminho": BRIEF, "sha256": self.sha}]}
        self.historico(self.selo(), f"- 2026-11-30 21:00: entrega conferida {self.entrega}")
        self.assertEqual(self.encerrar(registro), ([registro], []))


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
