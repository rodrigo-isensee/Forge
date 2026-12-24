---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-adotar-status-sem-filtro
commit: 8fd150bbff66d50c2d2cc02463ddfddf8a4f4a57
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049, diagnóstico do forge adotar (E1.3837, PR 1727)

Aprovado, sem achado no diff. afrouxamento real: não.

## Gatilhos
Gatilhos: nenhum da lista da `R-SEGURANCA`; parecer pedido pelo brief, porque o diff muda a leitura de repositório de terceiro.

## Achados

## Sondas

## Respostas ao brief
- **A leitura ficou inteira no caminho protegido?** Sim, em `bin/forge-adotar`: toda chamada do git passa por `git()` (`bin/forge-adotar:55`), que lê a config antes de cada comando (`bin/forge-adotar:66`) e não roda o comando se essa leitura falha (`bin/forge-adotar:67`). Isso inclui a primeira leitura (`bin/forge-adotar:406`), o status (`bin/forge-adotar:129`), a conferência depois do "s" (`bin/forge-adotar:349`) e os dois comandos que escrevem (`bin/forge-adotar:293` e `bin/forge-adotar:352`).
- **Alguma chamada ficou de fora?** Neste arquivo, nenhuma. Os outros programas do Forge que ele chama não mudam neste diff e não são cobertos por esta aprovação; o que vi neles foi no relatório ao Jarvis.
- **Afrouxamento real: não.** Nenhum teste, regra ou controle do Forge perdeu exigência: os testes só cresceram, e os mutantes A106 e A305 seguem as linhas novas com a mesma troca. Muda um comportamento, declarado no PR: conteúdo não salvo dentro de submódulo vira aviso em vez de impedimento, e o diagnóstico diz que não o conferiu (`bin/forge-adotar:189`).

## O que foi conferido
- Falha do git fecha: vira "não conferido" e impedimento (`bin/forge-adotar:202`), e depois do "s" nada é alterado (`bin/forge-adotar:349`).
- Sondas próprias em repositórios descartáveis, com o git 2.53.0: nomes incomuns de filtro, outras chaves de config que guardam programa, submódulo, inclusão condicionada à branch, worktree secundária e config com excesso de chaves. Nenhum programa do repositório lido rodou. Em dois casos (um dos nomes de filtro e a troca de branch com submódulo) o git comum também não rodou a isca, então eles não provam nada.
- Classe `ConfigDoRepositorioLido` de `tests/test_adotar.py`: 18 testes verdes aqui.
- CI do head revisado: run 51587504646, concluído com sucesso, com a suíte e a mutação das 4 specs do diff.

## Limites
- O gancho definido na config só é exercitado de verdade do git 2.54 em diante; aqui, com o 2.53.0, conferi só a opção passada ao git.
- A versão mínima declarada (2.31) não foi testada.
- A configuração do próprio usuário continua valendo, por desenho; os programas dela não fazem parte desta aprovação.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código, sondas locais e o CI; nenhuma varredura adicional foi rodada.
