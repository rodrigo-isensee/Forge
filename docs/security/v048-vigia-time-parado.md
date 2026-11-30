---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-vigia-time-parado
commit: c4eba279a0a2a36ff0431e6f9d25e24ccd07421e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (PR #1024, HOOK-TIME-PARADO-DESATUALIZADO, volta 2)

E14.575. Revisor, não autor. Delta lido por `forge-check parecer delta` (`70eb121b0..c4eba279a`): no domínio só `hooks/vigia.py` (`_varredura` no lugar de `_marcas` e de `_NUMERO_DO_PR`, laço de `prs_dispensados`); fora dele, `tests/test_hook_vigia.py`, os dois JSON de mutantes (M5, M6, M14, M15) e o changelog, lidos para conferir A3 e A4.

- ci: c4eba279a0a2a36ff0431e6f9d25e24ccd07421e verde

Gatilhos: hook protegido (hooks/vigia.py), controle que analisa entrada livre (o texto do quadro cala parte do aviso).

## Resumo
A3 corrigido: a varredura é uma passada só por trecho (hooks/vigia.py:709-713 e 734-739); uma expressão casa, na ordem do texto, a marca negada (engolida), o `#n` ou a marca, e o laço guarda o último número. S5 (400 KB) cai de 70,48 s para 0,18 s e S6 (100 KB) de 4,33 s para 0,01 s; no teto do quadro (LIMITE_QUADRO, 4 MiB) as entradas adversas medem de 0,6 s a 2,3 s, todas lineares e abaixo do timeout de 10 s do Stop. Teste: `VarreduraLinear` (tests/test_hook_vigia.py:146), com negações repetidas.

A4 corrigido: `não`, `nao` ou `nunca` até duas palavras antes da marca, com espaço ou hífen, cala a marca (hooks/vigia.py:713); as três formas do A4 (`#1011 não foi mesclado`, `#1011 nunca mesclado`, `#1011 não-mesclado`) não dispensam mais. Testes em tests/test_hook_vigia.py:122 e 129 (negação perto, e negação longe, que não passa do trecho nem atravessa um `#n`). Mutantes M6 e M15 cobrem a negação e o número guardado.

O que o brief pede, conferido: nenhum texto do quadro cala um PR além do que a marca diz (a negação não engole `#n`, porque `\w` não casa `#`; marca sem `#n` antes no trecho não dispensa, M14, tests/test_hook_vigia.py:133); palavra parecida (`nãoo`, `canão`, `sinao`, `esperado`), negação e marca em outro trecho não dispensam; o hook segue sem rede e sem processo (o delta não importa nada nem abre arquivo novo). Sem achado no delta.

## Detalhe dos achados
**A3, A4 (volta 1):** corrigidos, evidência no resumo.

**Fora do delta (cartão, não achado; G1.2):** `_ENTREGUE_PELO` (hooks/vigia.py:718, linha que o delta não toca) segue com o lookbehind fixo `(?<!\bnão )`: `não foi entregue pelo #1011` e `nunca entregue pelo #1011` ainda dispensam o #1011, enquanto o comentário e o changelog do delta descrevem a regra geral de até duas palavras. Caminho: o quadro anota a negação nessa forma e o aviso de PR sem agente cala o #1011. Severidade baixa (supressão parcial de alarme, sem dado nem segredo). Correção mínima: dar a `_ENTREGUE_PELO` a mesma negação de `_varredura` e somar os dois casos ao teste. Esforço: P. Dono: forge:tech-lead (cartão).

Resíduos aceitos por proporcionalidade (fora das dimensões que o brief fixou): negação com vírgula ou travessão entre ela e a marca (`não, mesclado`, `não–mesclado`) e com til combinante ainda dispensa; o efeito é só calar o aviso de um PR que o próprio quadro cita.

Dimensões conferidas nesta volta: tempo (linha única de 100 KB, 400 KB e 4 MiB; `#n` distintos; `não` repetido; `não` com palavra de 4 MiB; `não-a` repetido; dígitos longos; hífens; muitas linhas; `entregue pelo` repetido), negação (0, 1, 2 e 3 palavras; espaço, hífen, espaço duro, sublinhado, travessão, vírgula; maiúsculas; sem acento; `nunca`; `jamais`), número (antes, dois antes, nenhum, depois de negação), separadores de trecho.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: `forge-check parecer delta`, leitura do diff, sondas locais na função (biblioteca padrão, `python3 -I`), `tests.test_hook_vigia` local (16 testes, OK); CI do Revisar-sha conferido por `gh run list --commit` e `gh pr checks` (CI, Catraca e Obsoletas com sucesso). Sem varredura de segredos: o delta não toca configuração nem credencial.
