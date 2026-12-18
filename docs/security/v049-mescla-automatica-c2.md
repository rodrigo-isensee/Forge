---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c2
commit: b855d9deab0fa9326f1d06d80171e2e6c3b40283
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-18
---
# Review de segurança: v049-mescla-automatica-c2 (E1.2722, PR 1585, rodada 1)

Escopo: o diff `ce8233b2..b855d9de` (`bin/forge-fechar` +27, testes, mutantes, fragmento), contra o RB3 e os casos CA5 e CA6 da lista de ataques da E1.2575 (`docs/security/ataques-mescla-automatica-develop.md`, branch `melhoria/v049-mescla-automatica-develop`).

Afrouxamento real: não. O diff só acrescenta paradas ao `--disparo` (`reler_no_merge` e o retrato dos pareceres no 3c); nenhuma linha de `bin/forge-fechar` sai, e sem a opção nada muda (`test_sem_o_disparo_nada_e_relido`).

## Gatilhos
Gatilhos: controle da fábrica (portão de merge em `bin/forge-fechar`), mescla automática na develop.

## Achados
- A1 (bloqueante) bin/forge-fechar:2851 · RB3 pede "não é rascunho" no instante do merge; no --disparo, o PR que volta a rascunho depois do 3c é posto em pronto pelo próprio script (gh pr ready) e mesclado; o isDraft que reler_no_merge lê é descartado e já sai false. Prova: S1.
- A2 (recomendado) bin/forge-fechar:2617 · a releitura só para em check-run queued ou in_progress; waiting, pending e requested passam, e o RB3 fala da rodada de ci.yml ou catraca.yml. Parar em todo status diferente de completed fecha a família.

## Sondas
- S1 · teste no harness do PR (Automatico): pre_apos_checks com "develop true" (o PR vira rascunho durante a leitura dos checks, depois do 3c), rodar --disparo · espera: rc 1 no passo 6, sem gh pr ready nem merge · obtido: rc 0, gh pr ready melhoria/x e gh pr merge --match-head-commit no head

## Detalhe dos achados
**A1.** Evidência: `bin/forge-fechar:2848-2856` (no passo 6, `ler_pr_antes_do_merge` devolve `pre_rascunho=true` e o bloco chama `gh pr ready` em qualquer modo); `bin/forge-fechar:2865` (`reler_no_merge` vem depois do ready); `bin/forge-fechar:2619-2621` (o `isDraft` é lido e jogado fora no `read -r _ _ _ _ cita _`). Caminho: o dono ou um revisor converte o PR em rascunho durante as esperas do passo 4 a 6 para segurar a mescla (o gesto natural no GitHub); o disparo, que no 3c recusa rascunho (RB8), desfaz o gesto e mescla sem mão humana. Severidade: média (o veto humano é anulado; os checks e os pareceres seguem exigidos). Correção mínima: no passo 6, com `automatico=1` e `pre_rascunho=true`, parar antes do `gh pr ready` ("o PR voltou a rascunho depois da elegibilidade; nada foi mesclado"), com teste que falha na base (o S1 serve) e o mutante da guarda. Esforço P. Dono: devops-engineer.

**A2.** Evidência: `bin/forge-fechar:2615-2618`. Caminho: uma rodada da catraca enfileirada pela concorrência (`catraca.yml:21-23`, `cancel-in-progress: false`) ou um job à espera fica fora de `queued` e `in_progress`, e a releitura não a vê. Hoje o efeito é estreito: título, rótulos e corpo são relidos direto, e o PR elegível não muda arquivo protegido. Severidade: baixa. Correção mínima: `$3 != "completed"` no filtro, com o teste de um status `waiting`. Esforço P. Dono: devops-engineer.

Conferido sem achado: CA5 (o status mais novo de cada `parecer-*` comparado ao retrato do 3c; `group_by` do jq do `gh` mantém a ordem de entrada, sondado com 300 itens, logo `first` é o mais novo); CA6 (rodada `queued` para; o item marcado do corpo que pede o rótulo para mesmo sem o rótulo); falha fechada nas quatro leituras; o `read` do título com login vazio desloca os campos e para (o teste é `= false`). O autor do status (`da dona` no RB3) não é conferido: com uma conta só para autor e revisor (risco do dono, ADR 0019), a conferência não distingue nada.

## Riscos aceitos e ferramentas
Nenhum risco aceito neste parecer. CI do head `b855d9de`: 23 checks pass, 5 skipping, só `bateria (espera parecer)` pendente (espera este parecer). Rodado localmente: `tests/test_fechar_automatico.py` (31 verdes) e a sonda S1. Ferramentas de varredura de segredos e de workflow ausentes do PATH (lacuna; o diff não toca workflow nem segredo).
