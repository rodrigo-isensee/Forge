---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-atualizar-mensagem-so-data
commit: f4bbf646a3dd8cfde94d63c0af649aed407d2e37
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, mensagem da recusa quando pode ser só a data (E900.308, PR 1779)

Aprovado, sem achado no diff. Afrouxamento real: não.

## Gatilhos
Gatilhos: nenhum da lista da `R-SEGURANCA`; parecer pedido pelo brief, porque o diff lê o estado do projeto e muda o que a recusa manda fazer.

## Achados

## Sondas

## Respostas ao brief
- **A leitura nova do git roda algum programa vindo da config do projeto?** Não. Toda leitura de `pode_ser_so_a_data` (`bin/forge_versoes.py:586`) passa por `_git_neutro` ou por `estado`, a mesma proteção de antes. Com filtro, monitor de arquivos, ganchos, conversor de texto e comparador externo armados no projeto e no submódulo, nenhum rodou em nenhuma recusa.
- **Mandar a pessoa rodar `git status` abre algo que a recusa evitava?** Nada além do que a mensagem anterior já abria. O `git status` da pessoa roda, sim, o filtro e o monitor da config do projeto. Medi que adicionar, pôr de lado e descartar pelo git, a base das três opções da mensagem anterior, também rodam programa dessa config. A recusa protege a leitura feita pelo Forge, e essa continua sem rodar nada.
- **Alguma recusa virou aceite?** Não. A função nova só escolhe o texto, depois de a recusa estar decidida (`bin/forge-atualizar:431`, `bin/forge-upgrade:196`); os códigos de saída são os mesmos. Em 21 situações comparadas com a develop, a decisão foi igual em todas.
- **Repetir depois do `git status` deixa passar mudança real?** Não na sonda: a troca do mesmo tamanho aparece no `git status` e segue recusada na repetição; só a data mudada sai limpa e passa. É o mesmo resultado da develop.
- **Nome de arquivo hostil altera a saída ou algum comando?** Nenhum comando: os nomes vão ao git pela entrada padrão, separados por byte nulo, e nada do nome foi executado. Nome com quebra de linha, com forma de opção, fora do UTF-8 ou imitando a saída do índice não mudou a decisão. A lista mostra os nomes do mesmo jeito que na develop. O diff não monta corpo de PR.
- **Afrouxamento real: não.** Nenhuma regra, teste ou controle protegido perdeu exigência, e o descarte deixou de ser sugerido no caso em dúvida.

## O que foi conferido
- A mensagem nova sai só com a data mudada ou com troca do mesmo tamanho em arquivo com filtro. Tamanho, permissão, apagado, novo, preparado no índice, link simbólico, submódulo e mistura com outra mudança seguem com a mensagem anterior.
- Config ou índice que não se lê: recusa, como na develop.
- Módulo `tests/test_atualizar_git_neutro.py` no head revisado: 38 testes verdes aqui.
- CI do head revisado (run 51855819964): as 10 partes da suíte, a instalação e a mutação da spec do diff verdes; falta só a etapa que espera o parecer.

## Limites
- O `forge-upgrade` rodou inteiro. Do `forge atualizar`, a sonda chamou a leitura e a mensagem; o resto do comando foi lido, e a recusa pelo comando é coberta pelos testes do diff.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código, sondas em repositórios descartáveis e o CI; nenhuma varredura adicional foi rodada.
