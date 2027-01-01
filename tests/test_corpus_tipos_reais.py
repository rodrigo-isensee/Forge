"""CORPUS-HOOKS-COM-TIPOS-REAIS (v049 E1.1115): os registros que o cliente grava sozinho no transcrito não mudam a volta do
hook que corta o transcrito em rodada e turno (`recibo`, que barra com R-CONFORMIDADE; o `conformidade` não lê o
transcrito). O corpus (`REGISTROS`) tem um registro anonimizado por tipo (e por subtipo de
`attachment` e de `system`) levantado de sessões reais do cliente; os casos de `user`, `assistant` e do aviso na fila
(`queued_command`) ficam em tests/test_hook_recibo.py. Cada tipo entra em toda fresta da rodada, e a volta é a mesma de sem
ele; no fim, todos juntos no hook real, em subprocesso com ambiente limpo e Python `-I`."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
HOOKS = RAIZ / "hooks"
sys.path.insert(0, str(HOOKS))
import recibo  # noqa: E402
from _comum import Hook  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_hook_recibo import LANCADOR, LINHA, SAIDA_DO_CONTADOR, CORPO, agente, contador, dono, resultado, texto  # noqa: E402

# Tipos do levantamento em sessões reais do cliente (2.1.x, 30 transcritos), mais `summary` e `progress` do cliente antigo.
TIPOS = {"last-prompt", "agent-setting", "mode", "permission-mode", "session-owner", "bridge-session", "atis-latch",
         "api-request-route", "api-request-shape", "api-request-blob", "api-request", "queue-operation", "tools-used",
         "pr-link", "file-history-snapshot", "file-history-delta", "custom-title", "ai-title", "agent-name",
         "history-suppression", "frame-link", "cost-state", "artifact-comment-monitor", "artifact-autoreact-ledger",
         "summary", "progress", "attachment", "system"}
ANEXOS = {"hook_success", "hook_system_message", "hook_blocking_error", "hook_non_blocking_error", "hook_cancelled",
          "deferred_tools_record", "deferred_tools_delta", "silent_turn_reminder", "environment", "task_status",
          "edited_text_file", "prompt_snapshot", "file", "remote_session_change", "compact_file_reference", "instructions",
          "date", "agent_listing_delta", "sandbox_instructions", "session_context", "mcp_instructions_delta",
          "credential_org", "model", "auto_mode", "goal_status", "thinking_drop", "nested_memory", "skill_listing",
          "critical_system_reminder", "command_permissions"}
SISTEMAS = {"stop_hook_summary", "turn_duration", "compact_boundary", "bridge_status", "local_command", "informational",
            "away_summary", "api_error", "agents_killed"}
# O corpus: um registro anonimizado por tipo, com os campos que o cliente grava (valores trocados por neutros).
COMUM = {"parentUuid": "00000000-0000-4000-8000-000000000001", "isSidechain": False,
         "uuid": "00000000-0000-4000-8000-000000000002", "timestamp": "2026-01-01T10:00:00.000Z",
         "sessionId": "00000000-0000-4000-8000-0000000000aa"}
SESSAO = {"sessionId": COMUM["sessionId"]}
LEMBRETE = [{"content": "<system-reminder>\nlembrete\n</system-reminder>"}]
SOLTOS = [
    {"type": "last-prompt", "leafUuid": COMUM["uuid"], **SESSAO},
    {"type": "agent-setting", "agentSetting": "forge:jarvis", **SESSAO},
    {"type": "mode", "mode": "normal", **SESSAO},
    {"type": "permission-mode", "permissionMode": "auto", **SESSAO},
    {"type": "session-owner", "accountUuid": "conta", "organizationUuid": "org", **SESSAO},
    {"type": "bridge-session", "bridgeSessionId": "ponte", "lastSequenceNum": 0, **SESSAO},
    {"type": "atis-latch", "atis": "", **SESSAO},
    {"type": "api-request-route", "provider": "provedor", "credential": "login", **SESSAO},
    {"type": "api-request-shape", "shapeHash": "h1", "version": "2.1.0", 
     "shape": {"system": [{"type": "text", "text": "sistema"}]}, **SESSAO},
    {"type": "api-request-blob", "hash": "h2", 
     "message": {"role": "user", "content": [{"type": "text", "text": "pergunta copiada"}]}, **SESSAO},
    {"type": "api-request", "id": "r1", "querySource": "repl_main_thread", "shapeHash": "h1",
     "params": {"model": "modelo"}, **SESSAO},
    {"type": "queue-operation", "operation": "enqueue", "content": "texto na fila", "timestamp": COMUM["timestamp"], **SESSAO},
    {"type": "queue-operation", "operation": "dequeue", "timestamp": COMUM["timestamp"], **SESSAO},
    {"type": "tools-used", "tools": ["Bash"], **SESSAO},
    {"type": "pr-link", "prNumber": 1, "prUrl": "https://example.invalid/pr/1", "prRepository": "dono/repo", **SESSAO},
    {"type": "file-history-snapshot", "messageId": "m1", "snapshot": {"messageId": "m1", "trackedFileBackups": {}},
     "isSnapshotUpdate": False},
    {"type": "file-history-delta", "messageId": "m2", "snapshotMessageId": "m1", "trackingPath": "docs",
     "backup": {"version": 1}},
    {"type": "custom-title", "customTitle": "titulo", **SESSAO},
    {"type": "ai-title", "aiTitle": "titulo gerado", **SESSAO},
    {"type": "agent-name", "agentName": "nome", **SESSAO},
    {"type": "history-suppression", "cause": "restored_owner_mismatch", **SESSAO},
    {"type": "frame-link", "path": "pagina", "frameUrl": "https://example.invalid/p", "title": "pagina",
     "artifactCount": 1, **SESSAO},
    {"type": "cost-state", "totalCostUSD": 0.0, "totalAPIDuration": 1, **SESSAO},
    {"type": "artifact-comment-monitor", "v": 1, "artifacts": {}, **SESSAO},
    {"type": "artifact-autoreact-ledger", "v": 1, "artifacts": {}, **SESSAO},
    # do cliente antigo (nomeados no cartão): resumo de sessão e progresso de ferramenta
    {"type": "summary", "summary": "resumo da sessão", "leafUuid": COMUM["uuid"]},
    {"type": "progress", "data": {"type": "hook_progress", "hookEvent": "PreToolUse"}, 
     "toolUseID": "t9", "parentToolUseID": "t9", **COMUM},
]
DE_ANEXO = {
    "hook_success": {"hookName": "SessionStart:startup", "hookEvent": "SessionStart", 
                     "content": "ok", "stdout": "ok", "stderr": "", "exitCode": 0},
    "hook_system_message": {"content": "R-BRIEF: aviso", "hookName": "PreToolUse:Agent", "hookEvent": "PreToolUse"},
    "hook_blocking_error": {"hookName": "Stop", "hookEvent": "Stop", 
                            "blockingError": {"blockingError": "volta", "command": "hook 2"}},
    "hook_non_blocking_error": {"hookName": "SessionStart:resume", "hookEvent": "SessionStart", 
                                "stderr": "falhou", "stdout": "", "exitCode": 1},
    "hook_cancelled": {"hookName": "PreToolUse:Bash", "hookEvent": "PreToolUse", "timedOut": True},
    "deferred_tools_record": {"entries": [], "toolInputCopies": []},
    "deferred_tools_delta": {"addedNames": [], "removedNames": []},
    "silent_turn_reminder": {"text": "lembrete de silêncio"},
    "environment": {"snapshot": {"workingDirectory": "/projeto", "platform": "linux"}},
    "task_status": {"taskId": "a1", "taskType": "local_agent", "description": "tarefa", "status": "running"},
    "edited_text_file": {"filename": "/projeto/a.md", "snippet": "1\tlinha"},
    "prompt_snapshot": {"systemPrompt": ["sistema"]},
    "file": {"filename": "/projeto/a.md", "content": {"type": "text", "file": {"filePath": "/projeto/a.md", "content": "x"}}},
    "remote_session_change": {"url": "https://example.invalid/s"},
    "compact_file_reference": {"filename": "/projeto/a.md", "pathOnly": True},
    "instructions": {"files": [{"path": "/projeto/CLAUDE.md", "type": "Project", "content": "instruções"}]},
    "date": {"date": "2026-01-01"},
    "agent_listing_delta": {"addedTypes": ["geral"], "removedTypes": []},
    "sandbox_instructions": {"content": "sandbox"},
    "session_context": {"context": {"gitStatus": "limpo"}},
    "mcp_instructions_delta": {"addedNames": ["servidor"], "removedNames": []},
    "credential_org": {"organizationUuid": "org"},
    "model": {"identity": {"modelId": "modelo"}, "text": "modelo"},
    "auto_mode": {"bashFirst": True},
    "goal_status": {"met": False, "condition": "meta"},
    "thinking_drop": {"thinkingBlocksSent": 1},
    "nested_memory": {"path": "/projeto/CLAUDE.md", "content": {"type": "Project", "content": "memória"}},
    "skill_listing": {"content": "- habilidade", "skillCount": 1},
    "critical_system_reminder": {"content": "lembrete crítico"},
    "command_permissions": {"allowedTools": []},
}
DE_SISTEMA = {
    "stop_hook_summary": {"hookCount": 1, "hookErrors": ["R-CONFORMIDADE: volta"]},
    "turn_duration": {"durationMs": 1000, "messageCount": 3},
    "compact_boundary": {"content": "Conversation compacted", "level": "info", "compactMetadata": {"trigger": "auto"}},
    "bridge_status": {"content": "/remote-control is active", "isMeta": False},
    "local_command": {"content": "<local-command-stdout>ok</local-command-stdout>", "level": "info"},
    "informational": {"content": "Compacted while idle", "isMeta": False},
    "away_summary": {"content": "Resumo da ausência", "isMeta": False},
    "api_error": {"level": "error", "error": {"status": 401}, "retryInMs": 500, "retryAttempt": 1},
    "agents_killed": {"isMeta": False},
}
REGISTROS = SOLTOS + [{**COMUM, "type": "attachment", "attachment": {"type": t, **v}, "rendered": LEMBRETE}
                     for t, v in DE_ANEXO.items()] \
    + [{**COMUM, "type": "system", "subtype": t, **v} for t, v in DE_SISTEMA.items()]
VOLTA_SEM_RECIBO = ["recibo (texto que abre com a linha do contador) antes de acionar o agente"]


def tipo(registro):
    sub = (registro.get("attachment") or {}).get("type") if registro["type"] == "attachment" else registro.get("subtype")
    return f"{registro['type']}/{sub}" if sub else registro["type"]


def corpus():
    return [json.loads(json.dumps(r)) for r in REGISTROS]  # cópia funda: um caso não suja o outro


def em_toda_fresta(registros, extra):
    """O registro `extra` depois de cada registro da rodada (a fala do dono fica no começo, sem nada antes)."""
    return [registros[0]] + [r for registro in registros[1:] for r in (extra, registro)] + [extra]


def cala():
    return [dono(), *contador(SAIDA_DO_CONTADOR), texto(f"{LINHA}\n\nvou acionar"), agente(),
            resultado("feito", id_="a1"), texto(f"{LINHA}\n\n{CORPO}")]


def volta():
    return [dono(), *contador(SAIDA_DO_CONTADOR), agente(), resultado("feito", id_="a1"), texto(f"{LINHA}\n\n{CORPO}")]


class CorpusDoCliente(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-tipos-reais-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.projeto = self.tmp / "proj"
        (self.projeto / ".git").mkdir(parents=True)
        (self.projeto / ".forge").mkdir()
        (self.projeto / ".forge" / "versao").write_text("0.0.0\n", encoding="utf-8")
        (self.tmp / "home").mkdir()

    def entrada(self, registros, final):
        transcrito = self.tmp / "t.jsonl"
        transcrito.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in registros), encoding="utf-8")
        entrada = {"hook_event_name": "Stop", "session_id": "s1", "cwd": str(self.projeto), "agent_type": "forge:jarvis",
                   "transcript_path": str(transcrito)}
        return {**entrada, "last_assistant_message": final} if final else entrada

    def falhas(self, registros, final=None):
        hook = Hook("recibo")
        hook.entrada = self.entrada(registros, final)
        return recibo.falhas(hook, self.projeto)[0]

    def test_corpus_tem_um_registro_por_tipo_do_transcrito_real(self):
        tipos = [tipo(r) for r in corpus()]
        esperados = (TIPOS - {"attachment", "system"}) | {f"attachment/{a}" for a in ANEXOS} \
            | {f"system/{s}" for s in SISTEMAS}
        self.assertGreaterEqual(len(esperados), 60)
        self.assertEqual(set(tipos), esperados)
        self.assertEqual({t.split("/")[0] for t in tipos}, TIPOS)
        self.assertNotIn("attachment/queued_command", tipos, "o aviso na fila é da conversa (test_hook_recibo)")

    def test_cada_tipo_em_toda_fresta_da_rodada_nao_muda_a_volta(self):
        self.assertEqual((self.falhas(cala()), self.falhas(volta(), CORPO)), ([], [f"abra com a linha do contador: {LINHA}",
                                                                              *VOLTA_SEM_RECIBO]))
        registros = corpus()
        self.assertGreaterEqual(len(registros), 60)
        for registro in registros:
            with self.subTest(tipo=tipo(registro)):
                self.assertEqual(self.falhas(em_toda_fresta(cala(), registro)), [], "sem a final no evento: lida do fim")
                self.assertEqual(self.falhas(em_toda_fresta(volta(), registro), f"{LINHA}\n\n{CORPO}"), VOLTA_SEM_RECIBO)

    def test_todos_os_tipos_juntos_no_hook_real(self):
        ambiente = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.tmp / "home"), "LANG": "C.UTF-8"}
        todos = corpus()
        for nome, base, codigo in (("cala", cala(), 0), ("volta", volta(), 2)):
            registros = [base[0]] + [r for registro in base[1:] for r in (*todos, registro)] + todos
            with self.subTest(caso=nome):
                r = subprocess.run([sys.executable, "-I", "-c", LANCADOR, str(HOOKS), str(HOOKS / "recibo.py")],
                                   input=json.dumps(self.entrada(registros, f"{LINHA}\n\n{CORPO}")), capture_output=True,
                                   text=True, env=ambiente, cwd=self.projeto, timeout=60)
                self.assertEqual((r.returncode, r.stdout), (codigo, ""), r.stderr)
                self.assertEqual(VOLTA_SEM_RECIBO[0] in r.stderr, codigo == 2, r.stderr)
                self.assertFalse((self.projeto / ".forge" / "run" / "erros.log").exists(), "sem erro interno")


if __name__ == "__main__":
    unittest.main()
