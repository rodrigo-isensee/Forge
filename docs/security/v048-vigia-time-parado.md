---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-vigia-time-parado
commit: ce20bff602a67168408c3ed28a0db8b0ae63c684
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (PR #1024, HOOK-TIME-PARADO-DESATUALIZADO, 1ª rodada)

E14.471. Revisado o diff `1e2ac3450..ce20bff60` (hooks/vigia.py, tests/test_hook_vigia.py, tests/mutantes/v048-vigia-time-parado.json, changelog.d). Revisor, não autor.

- ci: ce20bff602a67168408c3ed28a0db8b0ae63c684 verde

## Gatilhos
Gatilhos: hook protegido (hooks/vigia.py), controle que analisa entrada livre (texto do quadro decide calar parte do aviso).

## Resumo
O que está certo: o hook continua sem rede e sem processo (só `ler_quadro`, que abre com `O_NOFOLLOW|O_NONBLOCK`, recusa o não regular e corta em 4 MiB); o quadro só filtra a lista em disco (nenhum texto do quadro vai ao `reason`, só os `#n` inteiros que já estavam em `prs-abertos.json`); sem quadro, nada sai (M4); `_NUMERO_DO_PR` e o `split` são lineares (4 MiB hostis em 0,13 s). M1 a M4 matam o que dizem.

O que reprova: o requisito do brief ("um texto no quadro não cala o aviso de um PR além do que as marcas dizem") não vale. A marca é casada por substring no trecho inteiro e dispensa todo `#n` do trecho, não o PR a que a marca se refere. Assim calam o PR do qual o outro depende e o PR que o quadro diz explicitamente não mesclado. Provado por sonda; os casos de teste do PR não cobrem trecho com dois PRs nem negação.

## Achados
- A1 (bloqueante) hooks/vigia.py:713 · a marca do trecho dispensa todos os #n dele: "#988 espera o conserto do #1011" e "revisar #1011 depois do #988" calam também o PR esperado (#1011), que é justamente o que precisa de agente; a marca vale só para o PR a que se refere
- A2 (bloqueante) hooks/vigia.py:712 · marca casada por substring, sem fronteira de palavra nem negação: "#1011 ainda não mesclado", "resultado esperado" e "(inesperado)" dispensam o PR; o quadro afirma o contrário da marca e o aviso cala

## Sondas
- S1 · prs_dispensados("| X | #988 espera o conserto do #1011 |") · espera: {988} · obtido: [988, 1011]
- S2 · prs_dispensados("| X | revisar #1011 depois do #988 |") · espera: {1011} · obtido: [988, 1011]
- S3 · prs_dispensados("| X | #1011 ainda não mesclado |") · espera: vazio · obtido: [1011]
- S4 · prs_dispensados("| X | #1011 resultado esperado: verde |") · espera: vazio · obtido: [1011]

## Detalhe dos achados
**A1.** Evidência: hooks/vigia.py:712-713 (`dispensados.update(... _NUMERO_DO_PR.findall(trecho))`). Caminho: quem escreve o quadro (Jarvis, qualquer agente que move cartão) anota a dependência na forma natural "#A espera o #B"; o vigia passa a calar #B, o PR que destrava o outro, e o time fica parado sem aviso (supressão do alarme, falha aberta do controle). Não exige má-fé: é a escrita comum do quadro. Severidade: média (controle de disponibilidade do time; sem dado nem segredo). Correção mínima: amarrar o número à marca. Marcas que olham para trás (`depende de`, `espera`, `aguardando o dono`, `depois do`, `decisão do dono`, `bloqueado`, `pergunta ao dono`, `não sela`, `mesclado`, `mesclou`) dispensam só o `#n` mais próximo antes delas, sem outro `#` no meio; marcas que olham para frente (`entregue pelo`, `resolvido pelo`) dispensam só o `#n` logo depois. Os casos do teste atual (#988, #1002, #1003, #1011) continuam passando com essa regra; somar ao teste S1 e S2 como casos de abuso, cada um com o seu mutante. Esforço: P. Dono: forge:tech-lead (E14.445).

**A2.** Evidência: hooks/vigia.py:702 e 712 (`marca in _normal(trecho)`). Caminho: o mesmo escritor do quadro anota "#n ainda não mesclado" ou "resultado esperado" e o vigia cala #n. Severidade: média. Correção mínima: casar as marcas com fronteira de palavra (`\b` em volta da marca, como expressão compilada) e não dispensar quando `mesclado`/`mesclou` vierem precedidos de `não` (ou de `ainda não`); somar S3 e S4 ao teste com mutante. A mesma substring já existe em `depende_do_dono` (hooks/vigia.py:636), fora deste diff: não entra neste parecer como bloqueante; vira cartão. Esforço: P. Dono: forge:tech-lead (E14.445).

Dimensões da família (analisador) conferidas nesta rodada: posição do número em relação à marca (antes, depois, dois números), negação, palavra que contém a marca, separadores (`|`, `;`, `·`, quebra), coluna do quadro (todas contam, inclusive `Pronto`; aceito, pois "entregue pelo" fica lá), quadro ausente, link, não regular, tamanho (4 MiB). As duas primeiras são as reprovadas.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, sondas locais na função com a biblioteca padrão, `tests.test_hook_vigia` local (4 testes, OK); CI do head conferido por `gh pr checks` e pelo `headSha` da run 46286488929. Não rodei varredura de segredos: o diff não toca configuração nem credencial.
