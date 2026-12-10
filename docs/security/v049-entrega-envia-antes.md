---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-envia-antes
commit: 2de76ecc2ae67ba1d6f8dd5d117cf7eac2a74c9f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (ENTREGA-POR-BRANCH-RESTO PR 0, PR 1226, E1.527)

Gatilhos: controle do Forge (testes travados da entrega conferida, `tests/test_selo_e_entrega.py`, `tests/test_conferida_por_branch.py`).

- ci: 2de76ecc2ae67ba1d6f8dd5d117cf7eac2a74c9f verde
- detalhe: run CI 47535323721, Catraca 47535323768 e Obsoletas 47535323881 no head revisado, todas success (suíte 10/10, bateria, instalação, teto de pulados, catraca); o head 8fcc8164 da branch só soma o parecer de QA.
- rodado aqui, no head revisado: os dois módulos afetados (217 testes, OK).

## Leitura
- Diff 5a46ed6f..2de76ecc: 16 inserções, 0 remoções, em 3 arquivos (os dois testes e o fragmento do changelog). Nenhum `assert` sai nem muda, nenhum `skip`, nenhuma variável de ambiente que decida o que testa.
- O ajudante novo `enviar()` (`tests/test_selo_e_entrega.py:129-131`) só faz `git push` da `melhoria/x` ao `origin` do fixture, que é um repositório nu local (`tests/test_selo_e_entrega.py:61` e `:70`): sem rede, sem efeito fora do diretório temporário.
- Chamado antes de cada `entrega` que grava (8 pontos em `tests/test_selo_e_entrega.py`, 2 em `tests/test_conferida_por_branch.py:75` e `:116`); a asserção de cada teste segue a mesma. Os testes que dependem da ref remota da base (`ls-remote` da develop, origin que não responde, `origin/<base>` forjada) não foram tocados, e o envio só cria `refs/heads/melhoria/x`, sem mexer na develop do `origin`.
- Hoje a gravação não exige o envio, então o passo novo é neutro: não torna verde um caso que antes falhava, nem esconde recusa. A guarda que vai exigir a ponta enviada é do PR seguinte; a prova da recusa (gravar sem envio) é dele.

Afrouxa: não. Nada afrouxa regra com ID e nada some calado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, os testes afetados, o CI do PR. Varredura de segredos, de dependências e de workflows não se aplica (diff só de teste e changelog).
