"""AV3 etapa 1 (v0457 E2.1): a forma dos comandos críticos que o vigia mede por papel em `.forge/run/comandos.jsonl`.
Só mede: nada aqui passa a ser recusado. Os fixtures `tests/hooks/vigia/medida-*.json` cobrem o hook de ponta a ponta."""
import contextlib
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "hooks"))
import vigia  # noqa: E402

POLITICA = json.loads((RAIZ / "hooks" / "conformidade.json").read_text(encoding="utf-8"))
PACOTES = POLITICA["pacotes"]


class FormaDoComando(unittest.TestCase):
    def medir(self, funcao, *args):
        """Exceção na medida é falha do teste, não erro: a medida não pode derrubar o vigia."""
        try:
            return funcao(*args)
        except Exception as erro:  # noqa: BLE001
            self.fail(f"a medida levantou {erro!r}")

    def test_formas_criticas(self):
        casos = {
            "git -C /x push --force origin a": ["git push --force"],
            "FOO=1 env git commit -m x && gh pr merge 12 --admin": ["git commit", "gh pr merge --admin"],
            "gh api repos/o/r -X PATCH": ["gh api"],
            "gh -R o/r release create v1": ["gh release create"],
            "npm ci; ls | grep a": ["npm ci"],
            "echo $(git push --all)": ["git push --all"],
            "/usr/bin/git push --no-verify=true": ["git push --no-verify"],
            "sudo apt-get install x": ["apt-get install"],
            "git push 'sem fim": ["git push"],
            "git --no-pager push": ["git push"],
            "git -C -c push": ["git push"],
        }
        for comando, esperado in casos.items():
            with self.subTest(comando=comando):
                self.assertEqual(self.medir(vigia.formas_criticas, comando, PACOTES), esperado)

    def test_comando_de_leitura_nao_conta(self):
        for comando in ("git status", "git log --oneline", "git -C commit status", "gh", "ls docs", "FOO=1", "npm test",
                        "pip3 list", "cat git"):
            with self.subTest(comando=comando):
                self.assertEqual(self.medir(vigia.formas_criticas, comando, PACOTES), [])

    def test_pacote_sem_verbos_na_politica_nao_conta(self):
        self.assertEqual(self.medir(vigia.formas_criticas, "npm install", {"npm": "malformado"}), [])

    def test_barrado_vem_do_resultado_da_mesma_chamada(self):
        linhas = [json.dumps({"message": {"content": [{"type": "tool_use", "id": i, "name": "Bash", "input": {"command": c}}]}})
                  for i, c in (("a", "git push"), ("b", "git merge x"))]
        linhas += [json.dumps({"message": {"content": [{"type": "tool_result", "tool_use_id": "a", "is_error": True,
                                                        "content": "R-MAIN: no"}]}}), "não é json"]
        linhas += [json.dumps(r) for r in ([], {"message": "x"}, {"message": {"content": 3}}, {"message": {"content": [3]}},
                                           {"message": {"content": [{"type": "tool_use", "name": "Bash", "input": "x"}]}})]
        linhas.append(json.dumps({"message": {"content": [{"type": "tool_use", "id": "c", "name": "Write",
                                                           "input": {"command": "git push"}}]}}))
        self.assertEqual(self.medir(vigia.comandos_criticos, linhas, PACOTES), [("git push", "R-MAIN"), ("git merge", None)])

    def test_papel_do_agente(self):
        self.assertEqual(vigia.papel_do_agente(POLITICA, "forge:qa-engineer"), "qa")
        self.assertEqual(vigia.papel_do_agente(POLITICA, ""), POLITICA["sem_agent_type"])
        self.assertEqual(vigia.papel_do_agente(POLITICA, "outro:tipo"), POLITICA["papel_padrao"])


class FalaDoDono(unittest.TestCase):
    """FALA-DO-DONO-RESUMO-COMPACTADO: só o registro com a forma do que o dono digita conta. As formas abaixo são as dos
    registros das transcrições do cliente (só os campos; o texto é inventado)."""
    TEXTO = "Anota:\n- a\n- b\n- c\n"
    DIGITADO = {"parentUuid": "p0", "isSidechain": False, "userType": "external", "entrypoint": "cli", "type": "user",
                "uuid": "m1", "message": {"role": "user", "content": TEXTO}, "origin": {"kind": "human"},
                "promptSource": "typed", "turnOrigin": "human"}

    def com(self, **campos):
        return {**self.DIGITADO, **campos}

    def test_digitado_conta_com_origem_humana_sem_origem_e_em_blocos_de_texto(self):
        sem_origem = {k: v for k, v in self.DIGITADO.items() if k not in ("origin", "promptSource", "turnOrigin")}
        em_blocos = self.com(message={"role": "user", "content": [{"type": "text", "text": self.TEXTO}]})
        for registro in (self.DIGITADO, sem_origem, em_blocos):
            with self.subTest(registro=registro):
                self.assertEqual(vigia.texto_do_dono(registro), self.TEXTO)

    def test_resumo_de_compactacao_nao_conta(self):
        resumo = {k: v for k, v in self.DIGITADO.items() if k not in ("origin", "promptSource", "turnOrigin")}
        resumo.update(isCompactSummary=True, isVisibleInTranscriptOnly=True)
        self.assertIsNone(vigia.texto_do_dono(resumo))
        self.assertIsNone(vigia.texto_do_dono(self.com(isVisibleInTranscriptOnly=True)))
        self.assertIsNone(vigia.texto_do_dono(self.com(isMeta=True)))
        self.assertIsNone(vigia.texto_do_dono(self.com(isSidechain=True)))

    def test_campo_que_comeca_com_is_sem_maiuscula_nao_e_marca(self):
        self.assertEqual(vigia.texto_do_dono(self.com(issueRef="x", isolado=True)), self.TEXTO)

    def test_forma_da_ide_sem_origem_com_prompt_id_conta(self):
        ide = {k: v for k, v in self.DIGITADO.items() if k not in ("origin", "promptSource", "turnOrigin")}
        ide.update(entrypoint="claude-vscode", promptId="p1")
        self.assertEqual(vigia.texto_do_dono(ide), self.TEXTO)

    def test_resultado_de_ferramenta_nao_conta(self):
        for campo in ("toolUseResult", "sourceToolUseID", "sourceToolAssistantUUID"):
            with self.subTest(campo=campo):
                self.assertIsNone(vigia.texto_do_dono(self.com(**{campo: "x"})))

    def test_origem_que_nao_e_humana_nao_conta(self):
        for origem in ({"kind": "task-notification"}, {"body": "x", "from": "outro"}, None, "human"):
            with self.subTest(origem=origem):
                self.assertIsNone(vigia.texto_do_dono(self.com(origin=origem)))

    def test_outro_tipo_nao_conta(self):
        self.assertIsNone(vigia.texto_do_dono(self.com(type="assistant")))
        self.assertIsNone(vigia.texto_do_dono([self.DIGITADO]))


class HookDaSessao:
    """O mínimo do `Hook` que `iniciar` e `sessao_do_jarvis` usam; `run` é a pasta temporária (ou a exceção dada)."""
    def __init__(self, run, **entrada):
        self.entrada, self._run = entrada, run

    def campo(self, chave):
        return self.entrada.get(chave)

    def run(self):
        if isinstance(self._run, Exception):
            raise self._run
        return self._run

    def expira_s(self):
        return 12 * 3600

    @contextlib.contextmanager
    def trava(self):
        yield


class PapelAposReinicio(unittest.TestCase):
    """M2-PAPEL-APOS-REINICIO (v048 E14.271): o `agent_type` do `SessionStart` fica gravado por `session_id`, e o evento da
    mesma sessão sem `agent_type` (resume, compact) o lê; sessão sem `--agent` segue calada (L28a)."""
    def setUp(self):
        self.pasta = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.pasta, True)
        self.arquivo = self.pasta / "papeis.json"

    def iniciar(self, **entrada):
        vigia.iniciar(HookDaSessao(self.pasta, hook_event_name="SessionStart", **entrada), self.pasta)

    def jarvis(self, run=None, **entrada):
        return vigia.sessao_do_jarvis(HookDaSessao(self.pasta if run is None else run, hook_event_name="Stop", **entrada))

    def test_startup_do_jarvis_e_compact_sem_agent_type_seguem_jarvis(self):
        self.iniciar(source="startup", agent_type="forge:jarvis", session_id="s1")
        self.iniciar(source="compact", session_id="s1")
        self.assertTrue(self.jarvis(session_id="s1"))
        self.assertFalse(self.jarvis(session_id="s2"))

    def test_agent_type_do_evento_prevalece(self):
        self.iniciar(source="startup", agent_type="forge:jarvis", session_id="s1")
        self.assertFalse(self.jarvis(session_id="s1", agent_type="forge:dev"))

    def test_startup_sem_agent_type_nao_grava_e_cala(self):
        self.iniciar(source="startup", session_id="s1")
        self.assertFalse(self.arquivo.exists())
        self.assertFalse(self.jarvis(session_id="s1"))

    def test_session_id_que_nao_e_texto_cala(self):
        self.assertFalse(self.jarvis(session_id=["s1"]))

    def test_arquivo_ilegivel_cala_e_o_startup_o_refaz(self):
        self.arquivo.write_text("{", encoding="utf-8")
        self.assertFalse(self.jarvis(session_id="s1"))
        self.iniciar(source="startup", agent_type="forge:jarvis", session_id="s1")
        self.assertTrue(self.jarvis(session_id="s1"))

    def test_arquivo_que_nao_e_objeto_cala_e_o_startup_o_refaz(self):
        self.arquivo.write_text('["forge:jarvis"]', encoding="utf-8")
        self.assertFalse(self.jarvis(session_id="s1"))
        self.iniciar(source="startup", agent_type="forge:jarvis", session_id="s1")
        self.assertTrue(self.jarvis(session_id="s1"))

    def test_pasta_de_estado_ilegivel_cala(self):
        self.assertFalse(self.jarvis(run=NotADirectoryError("x"), session_id="s1"))

    def test_guarda_so_as_ultimas_sessoes_e_so_o_papel(self):
        for n in range(vigia.LIMITE_PAPEIS + 5):
            self.iniciar(source="startup", agent_type="forge:jarvis", session_id=f"s{n}")
        lembrados = json.loads(self.arquivo.read_text(encoding="utf-8"))
        self.assertEqual(len(lembrados), vigia.LIMITE_PAPEIS)
        self.assertNotIn("s0", lembrados)
        self.assertEqual(set(lembrados.values()), {"forge:jarvis"})


class DependeDoDonoPalavra(unittest.TestCase):
    """VIGIA-DEPENDE-DONO-PALAVRA (v048 E14.592): a marca da Obs. é palavra inteira e não vale negada, como em
    `_varredura` (o defeito A2 da segurança no PR 1024); o cartão sem marca válida conta como livre."""

    def depende(self, obs):
        return vigia.depende_do_dono(["X-1", "cartão", obs], None)

    def test_pedaco_de_palavra_nao_e_marca(self):
        for obs in ("resultado esperado no CI", "independe de Y", "desbloqueado ontem", "depois dos testes"):
            with self.subTest(obs=obs):
                self.assertFalse(self.depende(obs))

    def test_marca_negada_nao_conta(self):
        for obs in ("não depende de ninguém", "nao espera", "nunca bloqueado", "não-bloqueado", "não mais espera"):
            with self.subTest(obs=obs):
                self.assertFalse(self.depende(obs))

    def test_marca_inteira_conta_mesmo_depois_de_uma_negada(self):
        for obs in ("Espera a release", "BLOQUEADO por X", "depende de Y", "não espera; bloqueado por X"):
            with self.subTest(obs=obs):
                self.assertTrue(self.depende(obs))


if __name__ == "__main__":
    unittest.main()
