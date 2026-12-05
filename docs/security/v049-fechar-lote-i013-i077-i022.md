---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-lote-i013-i077-i022
commit: 4b8386690dae904c6931003e7adb31b7264bb7dc
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049, lote do forge-fechar I-013 e I-077 (E1.250), PR 1191, 2.ª rodada (volta por delta)

**Afrouxa: não.** Gatilhos: controle do Forge (`bin/forge-fechar`: guarda do 2b, parada do passo 4, avanço de ref local antes do passo 1).

Etapa E1.267. A 1.ª rodada (head 22ae29f9, reprovado pelo A1) está no git em 4cd001bb. Delta lido (`forge-check parecer delta`, `22ae29f9..4b838669`, no domínio): `bin/forge-fechar` (guarda nova em `:1360-1362`, comentário de `rotulo_no_pr_aberto`), `tests/test_fechar.py` (o falso `gh pr view <n>` lê `rotulos_<n>`) e `tests/test_fechar_rotulo_perdido.py` (o teste da S1); fora do domínio, a spec de mutantes. Relido no código o que a guarda toca: a montagem de `$lista` e as recusas do passo 3 (`:2245-2258`), com a mesma ordem de campos (número, estado, base, head, isCrossRepository). CI do head 4b838669 todo verde (run 47400219849), só `bateria (espera parecer)` pendente, que espera este parecer. Aqui: `tests.test_fechar_rotulo_perdido`, 8 testes, OK; sem suíte nem mutação (ordem do dono de hoje).

## Achados anteriores
- A1 (bloqueante) corrigido: antes de `rotulo_no_pr_aberto` e de `trazer_a_base`, o 2b para quando a lista tem mais de um PR OPEN ou um OPEN de fork ou com base diferente de `$alvo` (`bin/forge-fechar:1361-1362`; `$5!="false"` também para com o campo vazio, lado seguro); a leitura do rótulo (`:1373`) fica restrita ao único PR próprio para `$alvo`. Prova: `test_pr_de_fork_ou_de_outra_base_na_frente_para_o_2b_sem_enviar` (fork e outra base na frente do rotulado: rc 1 no 2b, head remoto igual, nada criado nem mesclado).
- S1 cai: é o próprio teste acima (mesmo ambiente e entradas da sonda); obtido agora rc 1 no 2b e head remoto sem mudança.

Fora de achado: o teste cobre o caso com dois OPEN, em que `n>1` basta; o ramo `o` (um OPEN só, de fork ou outra base) não tem teste próprio. Sem caminho de perda do rótulo nele (sem PR próprio para `$alvo` não há rótulo do dono a perder, e o passo 3 recusa o caso de todo modo), então não é achado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática do delta e do contexto do passo 3, o módulo de teste afetado (8, OK). Sem varredura de segredos nem de workflows: o delta não toca workflow, dependência nem configuração.
