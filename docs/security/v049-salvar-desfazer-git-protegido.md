---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-salvar-desfazer-git-protegido
commit: 6cdd603667dd6bbd9349cfb9be676cf38e4aec74
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v049, salvar e desfazer com o git protegido (E1.4053, PR 1826)

Terceira rodada, só o delta de `7f6500b01` a `6cdd60366`. Aprovado: os dois achados da rodada anterior fecharam nos dois comandos.

- ci: 6cdd603667dd6bbd9349cfb9be676cf38e4aec74 verde

## Gatilhos
Gatilhos: nenhum da lista da `R-SEGURANCA`; parecer pedido pelo brief, porque o diff muda como os dois comandos chamam o git.

## Achados
- A3 (recomendado) bin/forge-desfazer:21 · não explorável: robustez da mesma leitura, igual no `forge-salvar`; já existia antes do delta e vira cartão. O detalhe e a correção mínima foram só no relatório.

## Sondas

## Achados anteriores
- A1: corrigido. As duas sondas que o provavam falham no código anterior ao delta e passam no head revisado, nos dois comandos. Teste: `test_leitura_do_estado_vale_em_toda_configuracao`, nas duas classes.
- A2: corrigido (`bin/forge-desfazer:82`). Com a leitura em falha, os dois comandos param, explicam e não mudam nada. Teste: `test_falha_ao_ler_o_estado_para_o_comando`, nas duas classes.

## O que foi conferido
- `tests/test_salvar_desfazer.py` no head revisado: 69 testes verdes aqui.
- As 30 variações de configuração e ambiente da sonda da rodada anterior, repetidas nos dois comandos, com a pasta limpa e com mudança: sem achado.
- 20 variações novas, nos mesmos termos. Delas saiu o A3; as que o provam dão o mesmo resultado no código anterior ao delta.
- CI do head revisado: suíte, instalação e mutação das 6 specs do diff verdes; faltava só a etapa que espera os pareceres.

## Limites
- Medido com o git 2.53.0, num sistema só.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código, sondas locais em repositórios descartáveis e o CI.
