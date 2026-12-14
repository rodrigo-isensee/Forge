---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-quedas-aceitas
commit: 7e315d11485d7275cae534b748bc87e4f7c66b17
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049-abrir-pr-quedas-aceitas (E1.2090, PR 1473)

- ci: 7e315d11485d7275cae534b748bc87e4f7c66b17 verde

`gh pr checks 1473` no head 7e315d11: suíte 1/10 a 10/10, catraca, catraca (conferência), instalação, teto de pulados, pareceres, passos e verificações longas passam; só `bateria (espera parecer)` pendente (espera este parecer).

Revalidação do delta a86e4e25..7e315d11 (`forge-check parecer delta`: só `tests/test_forge_abrir_pr.py`, sem mudança em `bin/`). Os A1 e A2 do parecer anterior estão resolvidos: os dois testes agora afirmam a lista inteira de avisos do rascunho (`assertEqual` sobre o aviso completo, com e sem as 3 quedas e os números).

## Critério → teste → resultado
O pedido não traz CA-n; as obrigações vêm do objetivo da etapa (aviso lista as quedas aceitas; sem queda fica igual).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Com teste apagado, o aviso do rascunho lista as quedas de contagem que o rótulo cobre | `TesteApagadoDepoisDoPr.test_a2_teste_apagado_com_as_quedas_da_contagem_abre_em_rascunho` | várias quedas na mesma saída (3 linhas, números e ordem) | passou; cai na base; mata os 7 mutantes |
| Sem queda aceita o aviso fica igual ao de antes | `TesteApagadoDepoisDoPr.test_a1_so_o_teste_renomeado_abre_em_rascunho_com_aviso` | renomeado sem queda de contagem (aviso inteiro) | passou; guarda de regressão, passa na base por desenho |
| Queda sem teste apagado ou maior que os apagados segue barrando | `test_a5_linha_parecida_ou_queda_sem_teste_apagado_nao_libera`, `test_a6_queda_maior_que_os_testes_apagados_barra` | queda isolada, queda maior que os apagados | passou (herdados, não mudados) |

## Cenários e resultado real
- Vermelho: `bin/forge-testes --vermelho ae04ec128fea0a1f1b76ddbfcfd8509bb49d03bc --modulos test_forge_abrir_pr`, rc 0: `contagem: não prova (passa na base)=54; prova (asserção)=1`; prova o `test_a2` (`B=falha`); `test_a1` passa na base, como esperado de um teste de "fica igual".
- `python3 -m unittest tests.test_forge_abrir_pr.TesteApagadoDepoisDoPr`: 7 testes, OK.
- `bin/forge-mutante tests/mutantes/v049-abrir-pr-quedas-aceitas.json` recusou por carga ("a máquina está acima do teto: load1/nproc 1.00 no teto 0.75"; nada executado). Sem contornar a recusa, apliquei as trocas à mão no `bin/forge-abrir-pr`, restaurado após cada uma (árvore limpa), rodando `TesteApagadoDepoisDoPr`: os 2 declarados em `tests/mutantes/v049-abrir-pr-quedas-aceitas.json` (`if False:` na lista do aviso; `QUEDA.fullmatch(x) or x`) e os 5 que haviam sobrevivido (condição da linha 112 sempre verdadeira, separador `", "`, 2.º número repetido, contagem tirada do rótulo, só a primeira linha lida) morreram todos (FAILED, 1 ou 2 falhas cada). Nenhum sobrevivente.
- Código de produção inalterado no delta; as bordas do parecer anterior seguem válidas. Sem janela de carga (sem velocidade nem E2E).
