---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-catraca-promocao-api-falha
commit: 2adb607a1c204d99e9eace0b90316731cddd9f1a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 E14.767 (E14.752, falha da API na promoção dá vermelho), 1ª rodada do #1060 no 2adb607a

Li o diff `c7616aea..2adb607a` (`tests/catraca.py`, `tests/test_catraca.py`, o arquivo de mutantes e o fragmento do changelog) e, fora dele, o fluxo de decisão do modo regras (`tests/catraca.py:2343-2386`), `FonteGithub` e `FonteJson` (`:1608-1657`) e `candidatos_mesclados` (`:1695`). A pergunta era se a mudança abre caminho para o verde sem o rótulo do dono. Não abre: ela só troca espera (rc 3) por vermelho (rc 1) quando a consulta de um candidato volta sem resposta (`falha_da_api`, `:1838`, chamada em `:1852`, `:1859` e `:1865`). O `liberado` continua dependendo só de um candidato com o rótulo do dono e o mesmo blob e modo (`:1907-1924`), e a lista `falhas` só pesa no ramo da espera (`:2374`). O `n` da mensagem vem de `#(\d+)` no assunto do commit (só dígitos), então não há injeção no stdout.

Gatilhos: controle do Forge (a catraca, `tests/catraca.py`, arquivo protegido; o rótulo `afrouxa-regra` é do time depois das três revisões)

## Achados
- A1 (recomendado) tests/catraca.py:1852 · Número citado no assunto que não é PR (issue ou inexistente: 404 em /pulls/n, OSError em ERROS_DA_API) vira "o PR candidato #n não respondeu: vermelho". É falha fechada sem desvio, mas o diagnóstico é falso: separe 404 (sem, como antes) de falha de transporte.
- A2 (recomendado) tests/test_catraca.py:3722 · Nenhum teste prende que outro candidato que cobre tudo segue liberando com um candidato sem resposta da API. O mutante `if not sm and falhas: return None` em :1907 passa nas 27 da classe RotuloDePrMesclado. Acrescente o caso (sonda S1 abaixo).

## Sondas
- S1 · RotuloDePrMesclado com dois commits "(#99)" sobre tests/catraca.py que voltam ao blob do #10 e #99 fora de `pulls`, título `[afrouxa-regra`; no head e com o mutante do A2 · espera: rc 0 nos dois · obtido: head rc 0 (liberado pelo #10); mutante rc 1 e a classe OK
- S2 · o mesmo de S1 com os eventos do #10 vazios (nenhum rótulo) · espera: espera do rótulo ou vermelho com motivo verdadeiro · obtido: rc 1, "o PR candidato #99 não respondeu: vermelho, não espera"

## Detalhe dos achados
**A1.** Evidência: `FonteGithub.pull` (`tests/catraca.py:1623`) devolve None em qualquer erro de `ERROS_DA_API` (`:1525`), e o 404 é `HTTPError`, que é um `OSError`. Por isso, um número de issue ou um número que não existe, citado no assunto de um commit que toca arquivo protegido, cai em `falha_da_api` (`:1852`). Caminho de ataque: nenhum que leve ao verde. Quem escreve o assunto pode deixar a promoção vermelha em vez de amarela, mas o rótulo do dono no PR atual continua liberando pelo primeiro ramo (`rotulo_liberado`, `:2353`). Severidade: baixa (diagnóstico enganoso; o dono pode achar que a API caiu). Correção mínima: em `FonteGithub._ou_none`, tratar `HTTPError` com código 404 como resposta "não existe" e voltar ao `sem(motivos, ...)` (espera), deixando `falha_da_api` só para transporte, prazo, resposta cortada e 5xx. Esforço: P. Dono: o autor do PR (tech-lead).

**A2.** Evidência: o requisito do brief ("outro candidato que libera tudo segue liberando") hoje vale pelo `continue` em `:1910-1912`, mas nenhum teste o exercita com um candidato sem resposta. A sonda S1 mostra o comportamento certo no head, e o mutante que corta a liberação quando há falha sobrevive. Caminho de ataque: nenhum; a regressão só deixaria vermelha uma promoção legítima. Severidade: baixa. Correção mínima: um teste em `RotuloDePrMesclado` com o roteiro de S1 (rc 0 e "PR mesclado #10" no stdout) e o mutante correspondente no arquivo de mutantes. Esforço: P. Dono: o autor do PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodei `python3 -m unittest tests.test_catraca.RotuloDePrMesclado` (27 testes, OK), as sondas S1 e S2 numa subclasse da fixture, e o mutante do A2 à mão numa cópia própria, restaurada depois. Conferi também `gh pr checks 1060`. O linter e o auditor de workflows não estão no PATH (lacuna); não instalei nada. Não rodei o detector de segredos, porque o diff não traz credencial.
- ci: 2adb607a1c204d99e9eace0b90316731cddd9f1a verde (suíte 1-5, bateria, catraca e instalação; só `bateria (espera parecer)` pendente, à espera dos pareceres)
