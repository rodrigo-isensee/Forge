---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-versao-leitor-estrito
commit: af759e41004333c076d9fa89bf44e470334ce2ee
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-22
---
# Review de segurança: v049 (PR 1661, prova estrita de sessão em curso), volta 2

Escopo: só o delta `2ca664dc9..af759e410` fora dos pareceres (`bin/forge-check`, o teste novo, a spec de mutantes 7 e o fragmento). O resto do parecer anterior (em `2ca664dc9`) segue valendo.

- ci: af759e41004333c076d9fa89bf44e470334ce2ee verde

## Gatilhos
Gatilhos: controles-do-forge (guarda de versão VD-3, `bin/forge-check`), segredos-e-configuracao (leitura do sandbox do projeto).

## Achados

## Sondas
- S1 · projeto legítimo do teste, `settings.json` com `sandbox.excludedCommands: ["*"]` · espera: False · obtido: False
- S2 · projeto legítimo do teste, `settings.local.json` com `{"sandbox": {"excludedCommands": ["*"]}}` · espera: False · obtido: False
- S3 · projeto legítimo do teste, `settings.json` com `sandbox.failIfUnavailable: false`, e depois com a chave ausente · espera: False · obtido: False
- S4 · projeto legítimo do teste, `settings.local.json` com `{"sandbox": {"failIfUnavailable": false}}` · espera: False · obtido: False

## Detalhe dos achados
**A1 (era bloqueante, V1.2a): fechado.** `bin/forge-check:13680` exige no `settings.json` `failIfUnavailable` igual a `true` e `excludedCommands` ausente ou lista vazia; `:13689` recusa no `settings.local.json` o que desfaz isso. Testes: `Forjado.test_settings_sem_a_barreira` e `Forjado.test_settings_local_que_afrouxa`, com um mutante por guarda.

**A2 (era recomendado, V1.2e): fechado.** `bin/forge-check:13704` recusa `disableAllHooks` presente e diferente de `false` nos dois arquivos. Testes: `EmCurso.test_todos_os_hooks_desligados_no_settings` e `EmCurso.test_todos_os_hooks_desligados_no_settings_local`, com mutantes.

**Formas vizinhas, nos dois arquivos, todas com o resultado esperado:**
- **Tipo errado e nulo:** `excludedCommands`, `failIfUnavailable`, `disableAllHooks` e o próprio `sandbox` com nulo, texto, número, booleano, lista e objeto fora da forma dão False (`1` não passa por `true`, nem `0` por `false`).
- **Arquivo:** link para um arquivo válido, link quebrado, pasta, fila, vazio, JSON inválido, com marca de ordem de bytes, fora de UTF-8 e aninhado demais dão False.
- **Sem permissão de leitura:** False, com o erro de abertura simulado; o usuário desta máquina lê até arquivo em modo 000.
- **Legítimos:** o projeto padrão, a lista de excluídos vazia e `disableAllHooks: false` seguem True.

**Sem chamador:** a busca em `bin/`, `hooks/` e `scripts/` acha só a definição (`bin/forge-check:13739`). O delta só acrescenta recusas; não afrouxa.

**Para o PR-1e2 (não são achados deste delta):**
- Seguem pendentes, como diz o corpo do PR, a condição 2 (mesmo X.Y) e a declaração de que a prova não lê a configuração do usuário.
- Avaliar mais duas chaves dos arquivos do projeto, que a prova ignora hoje (medido: True): `enabledPlugins` com o plugin em `false`, que também deixaria o doutor sem rodar, e `sandbox.enabledPlatforms` vazia. O efeito delas no cliente não foi verificado; na primeira, o cache do dia limita a herança, como no A2.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI lido no head revisado (run 51139443359, `success`): suíte, instalação de ponta a ponta, `bateria (pareceres)` e as sete specs de mutação verdes; pendentes só `bateria`, à espera do parecer, e `catraca`, à espera do rótulo do dono. Rodados aqui: `tests.test_forge_check_sessao_em_curso` (33, OK) e as sondas, em projeto sintético. Mutação não rodou localmente; a prova é o CI. Varredura de segredo não rodou aqui: a ferramenta não está no PATH.
