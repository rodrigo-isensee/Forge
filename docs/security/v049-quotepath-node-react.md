---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-quotepath-node-react
commit: 53755760a1ee83b5ec4b3783a91e7dcc1ac4da0a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 E1.142 (PR 1172, cartão I-151)

Escopo: diff `0f9229e8..53755760` (pronto rápido da stack node-react no pre-push.local, a spec de mutantes nova, o ajuste da M3/M7/M8 da v048, o teste novo e o stub do `git` em `tests/test_prepush_k152.py`).

## Gatilhos
Gatilhos: hook de envio (pre-push.local gerado pelo `forge-init`), controle que barra o envio (falha fechada)

## Achados

## Sondas

## Detalhe dos achados
Sem achado no delta. O que foi conferido, com evidência:

- **Nome de arquivo não vira opção:** as duas listas dadas ao linter e ao formatador seguem com `--line-prefix=./` (`stacks/node-react/pronto.md:7`). Sonda local: arquivo `src/-rf.ts` sai `./src/-rf.ts` com `-c core.quotePath=false`; nunca começa com `-`.
- **Não pula a conferência:** `core.quotePath=false` só tira as aspas de bytes acima de 0x7F; nome com aspa, barra invertida, tabulação ou quebra de linha o git ainda põe entre aspas (sonda: `./"src/a\"b.ts"` e `./"src/t\tb.ts"`), e a ferramenta recebe um caminho inexistente e barra. Os testes de lista vazia (`[ -n ... ]`/`[ -z ... ]`) usam a mesma lista, então nome acentuado não troca o ramo "só mudados" pelo "nada a conferir". Bytes não UTF-8 chegam crus, iguais ao nome no disco.
- **Falha fechada do primeiro diff segue:** `set -e; git -c core.quotePath=false diff --name-only ... >/dev/null;` (`stacks/node-react/pronto.md:7`); a M3 da spec `tests/mutantes/v048-pronto-falha-fechado.json:29` foi atualizada para o texto novo. O stub do `git` (`tests/test_prepush_k152.py:97`) passou a sair 128 com `diff` em qualquer posição: o stub antigo (`$1 = diff`) não pegaria `git -c ... diff` e o teste daria falso verde, então o ajuste é necessário e não afrouxa (nenhum outro subcomando do comando leva o argumento `diff`).
- **Testes e mutantes:** `tests.test_node_react_quotepath` e `tests.test_prepush_k152.ProntoFalhaFechado` rodados no `53755760`: 3 testes, OK. `forge-mutante tests/mutantes/v049-quotepath-node-react.json` com carga baixa: M1 e M2 morreram.
- **CI do `53755760`:** todos os checks `success` (suíte 1 a 10, bateria, catraca, instalação python 3.14); os `skipped` são só os de push na develop.

Cartão proposto (fora do delta, pré-existente, G1.2; não bloqueia este PR): a lista vai ao shell sem aspas e passa pela expansão de padrão; um arquivo chamado `src/[ab].ts`, com `src/a.ts` presente, vira `./src/a.ts` (sonda local) e o arquivo real não é conferido no pre-push. Não explorável: quem envia é o próprio autor, o pre-push é conveniência local e o CI roda o pronto completo sobre o projeto inteiro. Correção mínima, se o dono quiser: `set -f` no início do comando (ou documentar ao lado da limitação de espaço). Dono: o autor da stack node-react.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: git, unittest, forge-mutante, gh (checks do CI). Não rodei a suíte inteira (ordem do dono; vale o CI do head).
