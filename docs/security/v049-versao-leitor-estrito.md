---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-versao-leitor-estrito
commit: 2ca664dc94ad2d93b7424e765e2907428310df70
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-22
---
# Review de segurança: v049 (PR 1661, prova estrita de sessão em curso)

Escopo: `prova_de_sessao_em_curso` e auxiliares em `bin/forge-check`, os testes, as specs de mutantes, o mapa de testes e o fragmento, de `11c37902` a `2ca664dc`. Base: `docs/security/ameacas/v049-versao-patch-v2.md` e o desenho `desenho-versao-patch-2112.md` (§1 item 4, §3, §4 e §6).

## Gatilhos
Gatilhos: controles-do-forge (guarda de versão VD-3, `bin/forge-check`), segredos-e-configuracao (leitura do sandbox do projeto).

## Achados
- A1 (bloqueante) bin/forge-check:13678 · a condição 6 aceita sandbox sem barreira: `excludedCommands` com qualquer comando, ou `failIfUnavailable` ausente ou falso, no `settings.json` ou no `settings.local.json`, ainda dá True, e o Bash pode gravar os dois registros fora do sandbox (V1.2a)
- A2 (recomendado) bin/forge-check:13698 · o doutor também se desliga por `disableAllHooks: true` no `settings.json` ou no `settings.local.json`, e a prova segue True: a sessão nova herda a `abertura` da antiga (V1.2e)

## Sondas
- S1 · projeto legítimo do teste, `settings.json` com `sandbox.excludedCommands: ["*"]` · espera: False · obtido: True
- S2 · projeto legítimo do teste, `settings.local.json` com `{"sandbox": {"excludedCommands": ["*"]}}` · espera: False · obtido: True
- S3 · projeto legítimo do teste, `settings.json` com `sandbox.failIfUnavailable: false` (e a chave ausente, que é o legítimo do teste) · espera: False · obtido: True
- S4 · projeto legítimo do teste, `settings.local.json` com `{"sandbox": {"failIfUnavailable": false}}` · espera: False · obtido: True

## Detalhe dos achados
**A1, média (sem efeito hoje, porque não há chamador; vira o furo do PR-1e2).** A condição 6 existe para provar que o agente não consegue gravar `abertura` e `versao-nova`. Ela confere três chaves, as do §1 item 4 do desenho, e há outras duas que, em qualquer dos dois arquivos do projeto, tiram a barreira:
- **`excludedCommands`:** o comando da lista roda fora do sandbox mesmo com `allowUnsandboxedCommands: false`. Conferido por execução nesta sessão, cujo `settings.json` tem as duas coisas: `tmux ls`, que está na lista, alcançou o soquete; o mesmo comando encadeado, que fica no sandbox, deu "Operation not permitted".
- **`failIfUnavailable` ausente ou falso:** pela documentação do cliente, sandbox que não inicia deixa o Bash rodar sem ele. Não executei este caso.

Caminho de ataque: Q1, num projeto que excluiu do sandbox um interpretador ou uma ferramenta de contêiner (uso previsto na ADR 0009), ou cujo `settings.json` mudou por PR (Q2). O agente roda o comando excluído, que grava os dois registros com o caminho montado em execução; a regra textual do hook não o pega (sonda S4 do modelo de ameaças). A prova dá True e, com o PR-1e2, a versão defasada deixa de bloquear. O agente não precisa editar `.claude/`, que segue protegido.

Por que bloqueia: a métrica da E1.3370 é "formas forjadas ou vencidas aceitas = 0". A lacuna vem também do desenho e do meu modelo de ameaças, que listaram só as três chaves; o código cumpre a letra deles.

Correção mínima, em `sandbox_guarda_os_registros`:
- no `settings.json`: exigir `failIfUnavailable` igual a `true` e `excludedCommands` ausente ou lista vazia;
- no `settings.local.json`: `failIfUnavailable`, se existir, igual a `true`; `excludedCommands`, se existir, lista vazia;
- testes: uma linha por forma nas tabelas de `Forjado`, com o legítimo passando a trazer `failIfUnavailable: true`, e um mutante por guarda.

O modelo de projeto já traz `failIfUnavailable: true` e nenhum `excludedCommands`, então o projeto padrão não perde a tolerância. Projeto com comando excluído fica na regra de hoje. Esforço P. Dono: `forge:tech-lead`. O §1 item 4 do desenho ganha as duas chaves (`forge:software-architect`).

**A2, baixa.** O cache precisa ser do dia, então a herança dura no máximo o resto do dia em que os hooks foram desligados, e desligá-los derruba também as outras guardas. Correção mínima: `disableAllHooks` presente e diferente de `false`, em qualquer dos dois arquivos, dá False. Esforço P. Dono: `forge:tech-lead`.

## O que foi atacado e resistiu
- **Relógio e prazo (V1.3a, V1.3c, V1.3d):** não vêm do ambiente. `agora_utc` (`bin/forge-check:13660`) lê o sistema em UTC e o prazo é constante (`:13654`). Com `FORGE_HOJE` e com fusos de até 23h59min59s para os dois lados, inclusive por arquivo de fuso fabricado, `atras_desde` de 2 a 9 dias foi aceito 0 vezes.
- **Resíduo do `TZ` (V1.4a): aceitável.** Medido: o fuso trocado aceita só o cache da véspera ou do dia seguinte, nunca mais longe; fuso de 24 h ou mais dá False. Só a condição "cache do dia" se estica, e o prazo não ganha nada. É o resíduo previsto no §3 item 4 do desenho.
- **Registros (V1.2b, D4):** link, pasta que é link, fila, versionado, só na worktree, maior que 4 KiB e aninhado dão False, pelo teste novo. As variáveis do git no ambiente (índice, pasta e teto de busca) não escondem o registro versionado: False nas três.
- **Cache (V1.1f):** marca, `consulta`, `falhou_em`, versão e dígitos fora da forma dão False, pelo teste novo.
- **Chave repetida no JSON:** vale a última. Com `sandbox` repetido e o último desligado, False.
- **`filesystem.disabled`:** a prova o ignora no arquivo do projeto, e o cliente também: a chave só vale na configuração do usuário ou gerenciada. Não é achado.
- **Sem chamador:** `prova_de_sessao_em_curso` só aparece na própria definição em `bin/`, `hooks/` e `scripts/`. O PR não afrouxa nada.

**Para o PR-1e2 declarar:** a prova não lê a configuração do usuário (`~/.claude/settings.json`), que também pode excluir comandos ou desligar o isolamento de arquivos. O agente não a grava; é escolha da pessoa.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do PR 1661 lido no head revisado: suíte, instalação e as seis specs de mutação verdes; vermelhos ou pendentes só `bateria`, `bateria (pareceres)` e a catraca. Rodados aqui: `tests.test_forge_check_sessao_em_curso` (30, OK) e as sondas, em projeto sintético. A semântica das chaves do sandbox vem da documentação pública do cliente, salvo a de `excludedCommands`, conferida também por execução. Varredura de segredo não foi rodada.
