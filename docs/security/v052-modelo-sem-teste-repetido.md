---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-modelo-sem-teste-repetido
commit: 783408570d5ae7f4e7539537e4c7cdb9e3436766
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, E900.1233 (PR 2021)

Aprovado. A correção pedida no A1 foi feita: a junção só pula a suíte com uma rodada única no head e um PR que nunca trocou de base. O que sobra exige escrita no repositório e ação de propósito, sem ganho de acesso.

Gatilhos: CI/CD (modelo de workflow dos projetos).

- ci: 783408570d5ae7f4e7539537e4c7cdb9e3436766 verde

## Achados
- A1 (recomendado) templates/projeto/.github/workflows/ci.yml:87 · não explorável: só quem já tem escrita, de propósito, faria a rodada única trazer um nome de passo forjado; fork e descuido não chegam lá, e o ganho é só pular a segunda execução, depois do merge. Sem correção pedida.

## Sondas

## Detalhe dos achados
**A1, correção feita; a sobra é informativa.**
- **O que fechou:** duas ou mais rodadas no head fazem a suíte rodar (`ci.yml:82`), e troca de base, pedida ou automática, também, mesmo que o PR volte à base original (`ci.yml:84-85`).
- **O que sobra:** o passo da prova confia no nome escrito pela rodada, sem saber qual workflow o escreveu (`ci.yml:87`). Para usar isso, a rodada legítima do PR não pode existir no head, e outra, preparada, precisa ocupar o lugar dela. Conclusão por leitura; não foi executado.
- **Por que não é explorável:** fork não controla o workflow da base nem o head de um PR do próprio repositório, e uma rodada a mais no mesmo head só faz a suíte rodar. Quem tem escrita já pode produzir um check verde no head do PR por outros meios, antes do merge. O modelo não cria esse poder.

## A leitura dos eventos falha para o lado seguro?
Sim. O pulo só acontece com a resposta exata `mesma`. O filtro do modelo, extraído do arquivo, foi rodado contra 12 respostas:
- **Roda a suíte:** lista vazia, resposta nula, objeto vazio, objeto de erro, texto inválido, resposta vazia, 100 eventos, base trocada, base trocada e devolvida, troca automática.
- **Pode pular:** a lista normal e a de 99 eventos, ambas sem troca de base.

Falha ou demora da consulta encerra a condição, e a suíte roda (`ci.yml:76`, teste `test_sem_resposta_da_api_roda`). Na API real, PR inexistente saiu com erro, e um PR mesclado trouxe `merged` e `closed`. A permissão usada continua sendo só leitura e não mudou no delta.

## Há afrouxamento real de controle?
afrouxamento real: sim. Na develop, o push da junção sempre roda a suíte quando há código; aqui, ele pode confiar na prova do PR, e uma falha que dependa de algo fora do conteúdo (serviço, data, versão sem trava) deixa de aparecer nesse push. O delta desta rodada só aperta: não afrouxa nada. O rótulo é decisão do dono.

## Provas
- Delta lido: `ec6c6e3f9..783408570`, com o workflow do modelo, o guia, o changelog, os testes e os mutantes.
- `tests/test_modelo_ci.py` e `tests/test_modelo_sem_teste_repetido.py`: 53 testes, `OK`.
- Suíte e mutação: verdes no CI do commit revisado. Só `bateria (pareceres)` e `bateria` estão vermelhas; pelo brief, esperam os pareceres.

## Riscos aceitos e ferramentas
Nenhum risco aceito por este parecer. Não verificado: o fluxo completo num repositório real e um evento real de troca de base (a consulta aos eventos deste repositório não trouxe nenhum). Lacuna: `actionlint`, `zizmor` e `gitleaks` não foram usados; o parecer anterior os registrou como ausentes na estação.
