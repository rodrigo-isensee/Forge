---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-validar-yaml-workflow
commit: 8bf54d3793253f733dcac2c1cfe236db9a95c01d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048, validador de YAML dos workflows (E13.6), 3ª rodada (delta)

Gatilhos: CI/CD (validador dos workflows de `.github/`, que vai entrar no envio)

Delta lido (`forge-check parecer delta`): `418faf58..8bf54d37`. No domínio, só `scripts/validar-yaml-workflow.py`: o laço dos itens por índice e a recusa da pasta como link. Fora do domínio, lidos para conferir as sondas e os mutantes: os 2 testes novos, o `_rodar` com `-I` e ambiente mínimo, a carga em `setUpModule` e as duas specs de mutantes (M3 e M4 novos na spec -b). A 2ª rodada fica no git (`25a0de22`).

## Estado dos achados anteriores
- A1, A2 e A3 continuam resolvidos. O delta não toca nas linhas deles.
- A4 resolvido: `scripts/validar-yaml-workflow.py:38-44` anda por índice e corta o resto da linha uma vez só. S4 refeita no head: 0,012 s, 0,036 s e 0,059 s para n = 64000, 128000 e 256000, e 0,10 s para a linha de 1 MiB (1048575 bytes). Antes eram 11,5 s em 256000 e cerca de 46 s em 1 MiB. Teste: `test_itens_repetidos_em_linha_longa_sao_lineares`. O mutante M4 da spec -b (copiar o resto a cada volta) o derruba.
- A5 resolvido: `:66-70` recusa com rc 2 quando `.github` ou `.github/workflows` é link, antes do glob. S5 refeita no head, numa árvore temporária, com as duas variantes (`.github/workflows` como link e `.github` como link para uma pasta de fora com `x.yml`): rc 2, só a mensagem "é link; recusado" no stderr, nada do conteúdo de fora no stdout. Teste: `test_pasta_de_workflows_ou_github_como_link_sai_2`, com as duas variantes e a asserção de que o conteúdo não aparece. O mutante M3 (`if False:`) o derruba.

Corpus legítimo: os workflows do repositório, os do modelo de projeto e o `dependabot.yml` saem rc 0. Os 21 testes do arquivo passam neste head.

## Detalhe dos achados
Sem achado novo.

Nota fora de achado: o laço novo pula só espaço e tabulação depois de `- `, e o antigo pulava qualquer espaço em branco (`lstrip`). Comparei o head com `418faf58` em 200 mil entradas aleatórias. Só com caracteres ASCII não houve divergência. Com espaço inseparável, `\f`, `\v`, `\r` e espaço em largura, houve 166. Isso muda só a coluna calculada e, com ela, a detecção de chave repetida nesses casos raros. O YAML só conta espaço e tabulação como separador, então o comportamento novo fica mais perto da especificação. Não há caminho de ataque: o pior caso é o validador deixar passar ou acusar um defeito de formato num workflow que já passa pelo review.

Os subprocessos do teste agora rodam com `-I` e `env={"PATH": "/usr/bin:/bin"}`. Isso tira do teste a influência das variáveis de ambiente do interpretador e do diretório atual, e reduz o risco de o teste carregar código plantado na árvore.

Suíte: o run do CI para `8bf54d37` foi cancelado como obsoleto pelo push de `9d2c3e52`, que só muda o parecer de review. No run 46173348950, sobre `9d2c3e52`, com o código idêntico ao deste head, as 5 partes da suíte, a bateria, as verificações longas e a instalação passaram. Ficaram vermelhas só a `bateria (pareceres)` e a catraca, que esperam pareceres. Rodei só os 21 testes do arquivo, as sondas S4 e S5, o corpus e a comparação aleatória com a rodada anterior.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, sondas locais em árvore temporária, cronometragem de `validar()` e comparação aleatória do head com `418faf58`. Faltaram no PATH, como nas rodadas anteriores: o varredor de segredos, o SAST, os linters de workflow e o auditor de dependências. Nenhum deles mudaria o parecer: não há dependência nova nem workflow alterado.
