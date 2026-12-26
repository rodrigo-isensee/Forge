---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-salvar-desfazer-git-protegido
commit: 7f6500b01200dd08f52510ed7db6584cc682dafd
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v049, salvar e desfazer com o git protegido (E1.4045, PR 1826)

Segunda rodada, só o delta de `1e90805a0` a `7f6500b01`. Reprovado: a prova pedida na E1.4045 não fechou.

- ci: 7f6500b01200dd08f52510ed7db6584cc682dafd verde

## Gatilhos
Gatilhos: nenhum da lista da `R-SEGURANCA`; parecer pedido pelo brief, porque o diff muda como os dois comandos chamam o git.

## Achados
- A1 (bloqueante) bin/forge-desfazer:20 · Requisito da E1.4045 não cumprido na leitura do estado, igual no `forge-salvar`. O detalhe e a correção mínima foram só no relatório, porque o repositório é público.
- A2 (recomendado) bin/forge-desfazer:80 · Robustez da mesma leitura; o detalhe foi só no relatório.

## Sondas

## O que foi conferido
- As iscas da rodada anterior, repetidas no código novo pelos testes do arquivo do delta: `tests/test_salvar_desfazer.py` no head revisado, 62 testes verdes aqui.
- 29 variações de configuração, nos dois comandos, com a pasta limpa e com mudança, em repositórios descartáveis. As que interessam aos achados foram repetidas no código anterior ao delta, para separar o que é novo.
- O aviso com o nome da pasta e a lista dos aninhados: sem achado.
- CI do head revisado: suíte, instalação e mutação das 4 specs do diff verdes; falta só a etapa que espera o parecer.

## Limites
- Medido com o git 2.53.0, num sistema só.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código, sondas locais e o CI.
