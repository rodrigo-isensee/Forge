---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-ci-reaproveita-entrada-invalida
commit: a43ad85e4c3a9576966b9caa9d919067a706e673
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049 (PR 1545, CI-REAPROVEITA-EXCEPT-SEM-TESTE, E1.2444)

- ci: a43ad85e4c3a9576966b9caa9d919067a706e673 verde (fora `bateria (espera parecer)`, que espera este parecer)

## Gatilhos
Gatilhos: controle do Forge (teste da falha fechada de scripts/ci-reaproveita.py, lido pelo passo `arvore` do ci.yml para decidir o reaproveitamento da suíte).

## Escopo lido
Diff `ffbf9339..a43ad85e`: `tests/test_suite_partes.py` (classe `ReaproveitaEntradaInvalida`, 2 testes), `tests/mutantes/v049-ci-reaproveita-entrada-invalida.json` (3 mutantes), fragmento do changelog. Relido o script sob teste inteiro (scripts/ci-reaproveita.py:1-38), que o PR não altera.

## Conclusão
O PR só acrescenta teste e mutantes; nenhum código de controle, workflow, hook, invariante nem lista de proteção muda, logo nada se afrouxa.
- Isolamento: o teste roda o script em processo filho com o interpretador em modo isolado (sem o diretório do script nem variáveis do usuário no caminho de importação), ambiente reduzido a `PATH`, stdin dado e `timeout=60` (tests/test_suite_partes.py:1030-1032); não lê rede, não escreve em disco nem herda credencial do ambiente.
- Falha fechada provada: as 3 entradas inválidas nos 3 filtros e os 4 argv inválidos exigem exatamente `rc 0`, stdout `"\n"` e stderr vazio (tests/test_suite_partes.py:1034-1044); um valor qualquer no lugar do vazio, que reaproveitaria a suíte sem prova, reprova o teste. O controle positivo (tests/test_suite_partes.py:1046-1048) impede que o vazio venha de filtro que nunca imprime.
- Mutantes: os 3 de `tests/mutantes/v049-ci-reaproveita-entrada-invalida.json` cobrem o `except` estreitado (scripts/ci-reaproveita.py:33), o vazio trocado por valor (scripts/ci-reaproveita.py:34) e o rc (scripts/ci-reaproveita.py:35); cada trecho `de` ocorre uma só vez no script. O job de mutação do diff está verde no head.
- Os 2 testes novos rodados aqui: OK.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática do diff e execução local dos 2 testes novos; varredura de segredos e de dependências não se aplicam (o diff não traz credencial nem dependência).
