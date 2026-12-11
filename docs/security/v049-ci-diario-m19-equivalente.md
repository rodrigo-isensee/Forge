---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-ci-diario-m19-equivalente
commit: fb8ceb015e982a7f6dd029f207b571cb0329f61f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-10
---
# Review de segurança: v049 (PR 1396, M19 equivalente, E1.1515)

1ª rodada, head fb8ceb01, um commit sobre a base 34899e71 (merge-base igual à base do brief). Diff inteiro lido: 3 linhas em 2 arquivos, o campo `equivalente` no M19 de `tests/mutantes/v0481-pedido-arquiva-3.json:31` e o fragmento `changelog.d/v049-ci-diario-m19-equivalente.md`. Nenhum código de produção, workflow, hook ou teste muda; o `de`, o `para` e o teste declarado do M19 ficam como estavam. CI do head (run 48669849605, headSha fb8ceb01, success): suíte 1 a 10, instalação, bateria, catraca e teto de pulados verdes; só `bateria (espera parecer)` pendente, que espera este parecer.

- ci: fb8ceb015e982a7f6dd029f207b571cb0329f61f verde

## Gatilhos
Gatilhos: declaração de mutante equivalente na spec de um controle do Forge (o arquivamento sozinho do pedido, `etapas_fechadas`)

## Achados

## Sondas

## Detalhe dos achados
**A equivalência é real (leitura do código no head).** A troca do M19 passa `historico` no lugar de `[]` em `bin/forge-check:9441`. Em `etapas_do_proximo`, o `historico` só tem dois efeitos: a etapa em `entregues` (`:9377`, o mesmo `etapa_entregue_na_linha` sobre as mesmas linhas) sai `entregue` (`:9383`), e a citada com verbo de início sai `em curso` em vez de `não verificável` (`:9384`). Primeiro efeito: essa etapa já está em `pela_linha` (`:9443`, mesma função, mesmas linhas, mesma chave de texto), e `:9444` a devolve por `e in pela_linha`; o fato de deixar de virar `FEITA` em `:9411` não importa, porque `entregue` também está em `FECHADAS`. Segundo efeito: `em curso` e `não verificável` estão ambos fora de `FECHADAS` e `:9411` trata os dois igual (`estado != "entregue"`). As funções são puras (sem E/S nem estado), então o conjunto devolvido é o mesmo para todo Histórico; o custo extra é só tempo. Não é teste fraco: nenhuma entrada distingue os dois programas.

**A prova continua.** O M19 mantém `testes` (`tests.test_brief_tamanho.ArquivaSozinho.test_linha_que_cita_outra_etapa_so_fecha_a_atribuida`, `tests/test_brief_tamanho.py:232`), então o `bin/forge-mutante` segue rodando o mutante e o declara inválido se o teste o matar (rc 2, `bin/forge-mutante:24-27`); a justificativa tem mais de 20 caracteres (`:428`). Os demais mutantes da spec (M17, M18, M20 a M24) não mudam, e o `de` segue único no arquivo (uma ocorrência). O controle que a spec protege (id só citado não fecha etapa, A1 do #874) não perde mutante com teste.

**Observado, sem achado.** O número de linha do log do diário (9440) é da develop de 09/12; no head a troca está em 9441, e o mutante casa pelo texto, não pela linha.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, do código no head e do `bin/forge-mutante`, conferência do JSON e do CI do head; sem suíte nem mutação (brief). Faltam no PATH gitleaks, zizmor, semgrep e osv-scanner (lacuna); o delta não traz segredo, dependência nem workflow.
