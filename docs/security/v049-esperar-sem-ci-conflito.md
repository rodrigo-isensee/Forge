---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-esperar-sem-ci-conflito
commit: 7aca13679d5e5687f454c5540f263bded7bd8a90
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049 (PR 1909, espera sem CI e conflito, E1.4324)

1ª rodada. Li o diff inteiro contra a develop: `skills/esperar-estado/SKILL.md`, `tests/test_esperar_estado.py` e o fragmento de `changelog.d/`. Só texto de skill e teste; nenhum hook, regra, workflow nem configuração.

- ci: 7aca13679d5e5687f454c5540f263bded7bd8a90 verde

Teste do delta: `tests/test_esperar_estado.py`, 34 testes OK.

afrouxamento real: não. Nenhuma proibição, teto ou limite de espera saiu do texto, e o diff não toca controle executável.

## Gatilhos
Gatilhos: nenhum

## Achados

## Sondas

## Detalhe dos achados
**Trechos encurtados, um a um.**
- Descrição (linha 3): sai redundância; o teto de 170 s por chamada fica.
- Regra 4 (linha 14): o laço sobre o log deixa de ser descrito ali e passa a "(abaixo)"; ele está escrito por inteiro na seção "O envio longo", com 5 voltas de 30 s. Ficam a espera no mesmo turno, o veto ao `pgrep -f` e a proibição de encerrar o turno com processo pendente.
- Regra 6 (linha 16): sai só "a saída avisa", que era informação; a restrição ao subagente fica.
- Seção do laço do PR (linha 19): "na pasta do repositório" vira "no repositório", mesmo sentido.
- Regra 5 e o trecho protegido em `tests/config.json` (o veto ao `kill -0`): intactos. Os dois laços: iguais à develop.

**Linha `fim=sem-ci` (linha 32).** A leitura nova é só de leitura e vem antes da busca da rodada. "Traga a base e envie" não autoriza envio forçado: a `R-VERIFY` e os hooks seguem valendo, e a instrução já existia em `envio-longo.md`. Estado diferente de `DIRTY` cai na busca da rodada, como antes.

**Forma dos comandos.** Passei `gh pr view <n> --json mergeStateStatus` e `gh run list --branch <branch>`, com valores literais, pelos hooks `parecer` e `conformidade`, em dois ambientes e dois papéis: 16 casos, todos com saída 0. Os blocos da skill e a linha de lançamento já passam pelos mesmos hooks no teste do arquivo.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, o teste do arquivo e a passagem dos comandos pelos hooks. Varredura de segredos não rodada nesta revisão; o diff, lido por inteiro, não traz segredo.
