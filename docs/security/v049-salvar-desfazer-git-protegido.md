---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-salvar-desfazer-git-protegido
commit: 1e90805a043fb556f6d90c4eb2f6de61742a96b3
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v049, salvar e desfazer com o git protegido (E1.4034, PR 1826)

Aprovado, sem achado no diff.

- ci: 1e90805a043fb556f6d90c4eb2f6de61742a96b3 verde

## Gatilhos
Gatilhos: nenhum da lista da `R-SEGURANCA`; parecer pedido pelo brief, porque o diff muda como os dois comandos chamam o git.

## Achados

## Sondas

## Respostas ao brief
- **Alguma chamada do git escapa das opções protegidas?** Não encontrei. Nos dois comandos, toda chamada passa pela função `git` (`bin/forge-salvar:11`, `bin/forge-desfazer:10`), definida antes do primeiro uso; só ela chama o programa direto.
- **O repositório aninhado é aberto em algum passo?** Em nenhum dos caminhos sondados: leitura, preparo, registro, envio, guarda de lado, recuperação e reversão. O git só lê em que commit ele está, para salvar a troca de commit.
- **O limite declarado é aceitável?** Sim. O filtro, os ganchos, a assinatura e a credencial são de uso normal de quem salva e envia, dependem da config da própria cópia, que não chega por clone, e já valiam na develop. O PR não amplia nada disso.

## O que foi conferido
- 14 sondas em repositórios descartáveis, todas com o aninhado sujo e isca no filtro dele; em 11, também isca no monitor e no comparador do projeto e config que manda descer. As iscas do filtro, do monitor e do comparador disparam no git comum; nos dois comandos nenhuma delas disparou, e o registro do git não mostrou processo aberto no aninhado.
- Casos: mudança comum, preparada e desfeita, troca de commit do aninhado, aninhado ainda não registrado, branch protegida, guardar e recuperar, recuperar com conflito, desfazer registro comum e o que trocou o commit do aninhado, e nome de pasta com espaço e parêntese.
- Arquivo de segredo novo continua recusado antes do preparo (`bin/forge-salvar:80`), com nada salvo.
- Repositório aninhado ainda não registrado: comparados a develop e o head no `forge desfazer`, o conteúdo dele ficou intacto nos dois.
- `tests/test_salvar_desfazer.py` no head revisado: 55 testes verdes aqui.
- CI do head revisado (run 52007211197): as 10 partes da suíte, a instalação e a mutação das 3 specs do diff verdes; falta só a etapa que espera o parecer.

## Limites
- Medido com o git 2.53.0, num sistema só.
- As iscas provam o que rodou nos casos sondados; o restante vem da leitura do código.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código, sondas locais e o CI. O `gitleaks` não está no PATH desta máquina; nenhuma varredura adicional foi rodada.
