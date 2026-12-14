---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-quedas-aceitas
commit: a86e4e2532583df627b941ca3a2d207b9dbbc8c5
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049-abrir-pr-quedas-aceitas (E1.2090, PR 1473)

- ci: a86e4e2532583df627b941ca3a2d207b9dbbc8c5 verde

`gh pr checks 1473` no head a86e4e25: suíte 1/10 a 10/10, catraca, catraca (conferência), instalação, teto de pulados, pareceres, passos e verificações longas passam; só `bateria (espera parecer)` pendente (espera este parecer).

## Achados
- A1 (bloqueante) tests/test_forge_abrir_pr.py:764 · Sem queda o aviso deve ficar igual, mas o teste só nega "caíram de". Provado: com `if ... or True` em bin/forge-abrir-pr:112 o aviso ganha um ": " solto e o teste passa. Assertar o aviso inteiro (igual ao de antes).
- A2 (bloqueante) tests/test_forge_abrir_pr.py:773 · Com queda o teste só afirma o trecho "caíram de". Sobrevivem: tirar a contagem do rótulo (linha 99), repetir M[2] no lugar de M[3], ficar só com a primeira linha e trocar o separador. Assertar as 3 quedas e os números.

## Critério → teste → resultado
O pedido não traz CA-n; as obrigações vêm do objetivo da etapa (aviso lista as quedas aceitas; sem queda fica igual).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Com teste apagado, o aviso do rascunho lista as quedas de contagem que o rótulo cobre | `TesteApagadoDepoisDoPr.test_a2_teste_apagado_com_as_quedas_da_contagem_abre_em_rascunho` | várias quedas na mesma saída (3 linhas) | passou; cai na base; só prova a presença do trecho (A2) |
| Sem queda aceita o aviso fica igual ao de antes | `TesteApagadoDepoisDoPr.test_a1_so_o_teste_renomeado_abre_em_rascunho_com_aviso` | renomeado sem queda de contagem | passou; passa na base (guarda de regressão); prova fraca (A1) |
| Queda sem teste apagado ou maior que os apagados segue barrando | `test_a5_linha_parecida_ou_queda_sem_teste_apagado_nao_libera`, `test_a6_queda_maior_que_os_testes_apagados_barra` | queda isolada, queda maior que os apagados | passou (herdados, não mudados) |

## Cenários e resultado real
- Vermelho: `bin/forge-testes --vermelho ae04ec128fea0a1f1b76ddbfcfd8509bb49d03bc --modulos test_forge_abrir_pr`, rc 0. Saída: `vermelho: base=ae04ec128fea head=a86e4e253258 módulos=test_forge_abrir_pr (restrito por --modulos)`; `contagem: não prova (passa na base)=54; prova (asserção)=1`. O que prova é o teste de a2 (`B=falha`); o de a1 passa na base, como esperado de um teste de "fica igual".
- Mutantes declarados: `bin/forge-mutante tests/mutantes/v049-abrir-pr-quedas-aceitas.json`: `Q1 · morreu · bin/forge-abrir-pr:112` e `Q2 · morreu · bin/forge-abrir-pr:99`. `--cobertura --base ae04ec128fea0a1f1b76ddbfcfd8509bb49d03bc`: as duas linhas (99 e 112) têm mutante declarado.
- Mutantes meus, à mão (Python, PYTHONDONTWRITEBYTECODE=1, restaurado de cópia do texto; árvore limpa depois), rodando `TesteApagadoDepoisDoPr` inteira: a condição da linha 112 sempre verdadeira, o separador da lista, a contagem tirada, o 2.º número repetido e só a primeira linha lida: os cinco sobreviveram (A1, A2).
- Bordas, sondagem direta do `abrir()`: várias quedas (teste apagado) listam as 3 linhas separadas por "; " ("testes `test_*` caíram de 2 para 1; asserções em tests/ caíram de 2 para 1; testes ... `discover` ... caíram de 2 para 1"), correto. Teste renomeado sem queda: aviso idêntico ao de antes. Queda sem teste apagado: barra, coberto por a5 e a6. O código está certo; o defeito é de prova.
- `python3 -m unittest tests.test_forge.AntiDuplicacao`: 2 testes, OK.
- Carga: sem janela de carga (diff sem velocidade nem E2E).
