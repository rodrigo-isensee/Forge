---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-conformidade-destino-pasta
commit: fc2776d9fc0eaa197ea6446a70d4c63f1a32f424
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-01
---
# Review: v052, E900.1569, destino por pasta (PR 2067)

## Rodada anterior: aprovado no head `f2c41e58dce16ba536d52a39442d79286628fe12`
Aprovado, com duas recomendações. A leitura da linha virou uma regra só: cada leitura possível dá o destino e as origens juntos, e só a opção longa desconhecida abre duas. A conferência é pelo texto da linha, não cobre toda forma e não substitui as proteções do ambiente.

1. **A1, recomendado,** `hooks/conformidade.py:1490`: juntar num cartão as leituras de destino e origens que o hook ainda faz em outros pontos, com as opções de cada programa em catálogo.
2. **A2, recomendado,** `hooks/conformidade.py:586`: o corpo do PR diz que as opções sem valor do `--help` são conhecidas, mas faltam `--8-bit-output` e `--old-d`, do `rsync`; o efeito é só recusa a mais, rara.

### O que foi conferido naquela rodada
- **Delta lido:** de 885e7815870db357c6c1a076f6c4117cdcad6145 a f2c41e58dce16ba536d52a39442d79286628fe12, nos arquivos deste item. O resto do intervalo veio da `develop`, com parecer próprio, e a junção não teve conflito resolvido à mão.
- **Achado anterior da doc:** fechado. `docs/hooks.md` diz que vale para a origem que o hook lê.
- **Clareza:** um laço com um estado por leitura e um ponto de chamada. A junção de leituras guarda o par de destino e origem, sem criar par que nenhuma leitura dá.
- **Lista de opções:** comparada com o `--help` dos cinco programas desta máquina. Nenhuma opção de valor obrigatório está entre as sem valor; fora da lista ficaram as do A2 e as de ajuda, versão e modo servidor.
- **Crescimento das leituras:** com 1.600 opções desconhecidas seguidas de palavra, sobram 2 pares; no pior caso medido, um par por opção. O tempo cresce mais que a linha: 7 s na função com 1.601 palavras. O prazo de 3 s do hook corta antes e recusa. Com 300 opções desconhecidas, o hook inteiro levou 1,5 s.
- **Asserções e mutantes antigos:** os mutantes reescritos guardam os mesmos ramos, e os ramos novos têm os seus; eram 39 nas três specs. Saiu um caso de uso livre de ponta a ponta, o do nome com expansão; o teste da função ainda o cobre.
- **Não refeito:** a suíte completa, a mutação, o custo em passos e as medidas do QA e da segurança. O módulo do item passou com 20 testes, e o CI daquele head estava verde.

## Revalidação no head `fc2776d9fc0eaa197ea6446a70d4c63f1a32f424`
Delta lido: de f2c41e58dce16ba536d52a39442d79286628fe12 a fc2776d9fc0eaa197ea6446a70d4c63f1a32f424, um commit do autor (E900.1606), seis arquivos, sem merge no meio.

- **A1 e A2 seguem abertos.** São recomendações e não bloqueiam. O delta não mexeu nas outras leituras nem incluiu as duas opções do `rsync`, e o corpo do PR repete a frase. As linhas estão atualizadas abaixo.
- **Opção que muda com a versão:** `--context` e `--no-preserve` saíram das listas de certeza e contam das duas formas. Para `--context` a diferença aparece nesta máquina: pelo `--help`, o `install` aceita o valor na palavra seguinte, e o `cp`, só com `=`. Para `--no-preserve`, a outra versão não foi conferida aqui. As formas abreviadas também abrem a dúvida; `--no-progress`, `--no-perms` e `--no-target-directory` seguem sem dúvida.
- **Letras do `install`:** `-g`, `-m` e `-o` deixaram de levar valor em `cp`, `mv` e `ln`, e seguem levando no `install`. O `--help` dos quatro programas confirma.
- **Clareza:** a tabela por programa sai de uma troca de texto na expressão (`replace("gmo", "")`), que não teria efeito se alguém mudasse a ordem das letras. Os testes pegam isso, com os mutantes DP45 e DP46; o catálogo do A1 dispensa a troca.
- **Asserção que mudou:** uma só, a do `--no-preserve mode`, de uma leitura certa para as duas. O corpo do PR a declara.
- **Corpo, doc e changelog:** batem com o código, com a ressalva do A2. Conferidos os 22 testes, os 46 mutantes e as 77 linhas do hook.
- **Defeito novo:** nenhum achado no delta.

## Achados
- A1 (recomendado) hooks/conformidade.py:1491 · Segue aberto: o hook ainda lê destino e origens em outros pontos (linhas 2633 e 2800) e tem o `ler_opcoes` (1611). Num cartão, juntar as leituras numa só, com as opções de cada programa em catálogo.
- A2 (recomendado) hooks/conformidade.py:588 · Segue aberto: o corpo do PR diz que as opções sem valor do `--help` são conhecidas, mas faltam `--8-bit-output` e `--old-d`, do `rsync`. O efeito é só recusa a mais, rara. Incluir as duas ou dizer que a lista não é completa.

## Parecer
**Aprovado**, com as duas recomendações acima.

afrouxamento real: não. Contra a base, o diff do hook só acrescenta linhas (77 somadas, nenhuma removida): nenhuma recusa da `develop` saiu, nenhum papel ganhou permissão e nenhum teto mudou.

- ci: fc2776d9fc0eaa197ea6446a70d4c63f1a32f424 verde

No CI do head estão verdes as dez partes da suíte, a mutação das três specs, a instalação e `catraca (conferência)`; pendentes, só os que esperam parecer e rótulo.

## Provas
- `tests.test_conformidade_destino_pasta` na cópia, neste head: 22 testes, OK.
- Quinze linhas de opções passadas direto à função, com formas inteiras e abreviadas: leituras coerentes com as listas do código.
- Não rodados aqui: a suíte completa, a mutação, o custo em passos e as medidas do corpo do PR (linhas geradas e comparação com a base).
