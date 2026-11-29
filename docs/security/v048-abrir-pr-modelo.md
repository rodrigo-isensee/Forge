---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-abrir-pr-modelo
commit: 6c04758e87038e120c249202c12fa4f2d47ab21b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (PR 998, E14.264, 1ª rodada)

Escopo: diff `62d6f42f..6c04758e` (`bin/forge-abrir-pr`, `tests/test_forge_abrir_pr.py`, duas specs de mutante, `docs/indice-forge.md`, fragmento do changelog).

## Gatilhos
Gatilhos: controle do Forge (comando que leva texto à catraca `pr-texto` e ao cliente do GitHub).

## Resumo
- Sem injeção de comando: a criação do PR recebe uma lista de argumentos sem shell e o corpo vai pelo stdin (`--body-file -`) (`bin/forge-abrir-pr:157-158`); o texto de `--secao`, `--secoes` e `--etapa` só vira conteúdo do corpo, nunca argumento do cliente nem do git.
- Sem escape da catraca: o corpo montado (`bin/forge-abrir-pr:146`) é o mesmo objeto passado à catraca nos modos `regras` e `pr-texto` (`:150-151`, via `PR_BODY` em `:53`) e ao envio (`:158`); nada o altera entre a conferência e o envio. Os comentários HTML saem do modelo (`:88`) e a catraca também os tira antes de julgar (`tests/catraca.py:1726`, `:1938`), então o texto que o revisor vê e o que a catraca julga coincidem.
- Sonda local (não prova bloqueante): uma `--secao` de `Como medir` com quebra de linha e um cabeçalho `## Sem teste` a mais, e uma `--secao` de `Projeto de origem` com substituição de comando entre crases, entram literais no corpo, com o cabeçalho injetado como seção a mais; isso dá ao autor só o que o `--corpo` livre já dava, e o resultado continua passando pela catraca `pr-texto`. Sem fronteira de confiança cruzada (o autor do texto é quem roda o comando), não é vulnerabilidade.
- Falha fechada: seção exigida ausente sai com 1 antes de qualquer conferência e sem chamar o cliente (`:124-127`); modelo ilegível sai com 2 (`:140-145`); corpo com byte nulo derruba a atribuição a `PR_BODY` antes do envio.
- Testes: `tests.test_forge_abrir_pr` rodado na cópia de revisão, 17 testes OK. CI do head `6c04758e` (PR 998): suíte 5/5, bateria (pareceres, passos, verificações longas e a da versão nova do interpretador), catraca e catraca (conferência), instalação e árvore já provada verdes; `teto de pulados` ainda pendente na leitura.

## Detalhe dos achados
Sem achado. Observação sem caminho de ataque: `--etapa` não é validado e entra literal em `O que muda` (`:86`); é texto do próprio autor, conferido pela catraca como o resto.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas de varredura de segredos, SAST e de workflows ausentes no PATH desta estação (lacuna registrada; revisão manual e sonda local).
