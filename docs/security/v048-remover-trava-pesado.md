---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-remover-trava-pesado
commit: 0e8bf0b4f99b421cb1aef48968f6e75ac30363a5
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (REMOVER-TRAVA-PESADO, opção 1b, E14.655)

1ª rodada, delta 89c8f592..0e8bf0b4 (7 commits; produção em `hooks/pesado.py`, `docs/regras/R-TETO.md`, `docs/hooks.md`). Não havia parecer anterior meu neste arquivo, então não há achado a revalidar.

- ci: 0e8bf0b4f99b421cb1aef48968f6e75ac30363a5 verde

## Gatilhos
Gatilhos: hook de controle (`hooks/pesado.py`), regra com ID afrouxada (`R-TETO`, parte pesado; decisão do dono 29/11 20:12, opção 1b, rótulo no título do PR).

## Pergunta do brief: o afrouxamento abre outro caminho além do decidido?
Não. O dono decidiu tirar a recusa e manter a espera por carga e memória ("1b"). Comparado a 1a, que removeria o hook inteiro, 1b tira todas as recusas e deixa a espera. O delta faz isso e nada além:

- **Saem só as três recusas e o vigia que recusava:** o cartão em "Aguardando o dono", a sessão que acabou (agora `return` sem pegar a vez) e o teto vencido, que vira aviso (`hooks/pesado.py:468`). O vigia de prazo sai de `executar` (`hooks/pesado.py:478`). Se o hook passar dos 300 s, o timeout do `hooks.json` libera, e isso é coerente com "nunca recusa".
- **A espera continua:** fila flock, trava de outra sessão, `tem_folga` (carga e memória) e `frente_parada`, sem mudança. O teto da espera continua limitado por `ESPERA_S` (`hooks/pesado.py:68`, `min(ESPERA_S, ...)`).
- **Quem passa sem a vez não toma a trava nem a solta.** Ele segue sem gravar `pesado.json`. O Post dele só solta a trava se o `tool_use_id` for o mesmo (`hooks/pesado.py:211`), então a vez fica com quem a tinha. Provas: `PesadoEsperaESegue.test_espera_o_teto_e_segue_sem_a_vez` (asserções `toolu_1` presente e `toolu_9` ausente), `test_agentes_clone` (`"u1"` fica) e `test_sandbox_controle` (`"u1"` fica).
- **A saída não dá permissão.** O stdout no teto vencido é um JSON com uma chave só, `systemMessage`, e a saída é 0. Não tem `permissionDecision`, `continue` nem `decision`, então o comando passa pelo fluxo normal de permissão e pelos outros hooks (`conformidade`, `parecer`), sem aprovação automática. Sonda local: `{"systemMessage": "R-TETO: aviso: segue sem a vez após 1 s, ..."}` e chaves `['systemMessage']`. O texto de `motivo` cita até 40 caracteres do comando de outra sessão da mesma máquina, com escape do `json.dumps`, como já fazia a recusa.
- **Ninguém dependia do que saiu.** `aguardando_o_dono`, `registrar_a_recusa` e `PRAZO_DO_HOOK_S` do pesado não têm outro chamador (o `PRAZO_DO_HOOK_S` restante é do `agentes`). O hook `agentes` continua lendo a trava do pesado (`hooks/agentes.py:532`) e usando o vigia dele (`hooks/agentes.py:1536`). O `recusas.log` só deixa de receber o motivo `pesado`, e o `forge_governanca` só o conta.
- **A pasta da fila continua protegida.** O guarda de link em `pasta_da_fila` (A4) não mudou. Erro interno libera e vai ao `erros.log` (ADR 0003), como antes.
- **Mutantes:** saíram os que guardavam código removido (`v0442-pesado`, M5 de `v0480-vigia-agentes-pesado`). Os mutantes do `agentes` ficam. Os novos estão em `tests/mutantes/v048-remover-trava-pesado.json`.

## Achados

## Sondas

## Detalhe dos achados
Não há achado de segurança. Duas observações de fidelidade de texto, sem caminho de ataque, foram passadas ao `tech-lead` no relatório e não bloqueiam:
1. `docs/regras/R-TETO.md` diz "uma de cada vez, em fila". Depois de 240 s, duas tarefas pesadas podem rodar juntas. O detalhe está em `docs/hooks.md`.
2. O teste `test_suite_de_outro_agente_no_clone_e_na_worktree_bloqueia` mantém "bloqueia" no nome, mas hoje confere que a tarefa segue. A classe `PesadoEsperaESegue` fica depois do `if __name__ == "__main__"` em `tests/test_hooks.py`. Pela descoberta do CI ela roda, mas rodando o arquivo direto não.

## Riscos aceitos e ferramentas
Risco aceito pelo dono (29/11 20:12, opção 1b): depois do teto da fila, tarefas pesadas podem rodar em paralelo. Isso é efeito de recurso, não de segurança. Rodei localmente `tests.test_hooks.PesadoEsperaESegue`, `tests.test_pesado_fila` e `tests.test_pesado_v046` (25 testes, OK, 1 pulado) e a sonda do stdout. A suíte inteira ficou com o CI do head. Não estavam no PATH, e por isso não rodaram: gitleaks, semgrep, zizmor, actionlint e osv-scanner. O delta não toca workflow nem dependência.
