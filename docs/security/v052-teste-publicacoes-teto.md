---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-teste-publicacoes-teto
commit: 71405618f134bad60c5c2a3bfa758f023b0a3a16
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, teto do teste das publicações do PR (E900.169, PR 1761)

## Gatilhos
Gatilhos: CI/CD (o teste que prova um passo do `ci.yml`; o diff não toca `.github/`).

## Parecer
Aprovado, sem achado. Afrouxamento real: não, comparado com a develop em 26f5673e6b9ba7a8009387e9b75b5b758bf0036b.

1. **Partida com `-S -I`.** Muda só como o programa falso nasce. O passo sob teste continua extraído do `ci.yml` (`run_de`) e executado inteiro. Do falso muda apenas a primeira linha. Comparei o da base e o do head em 7 consultas (página cheia, vazia e além do fim, erro, caminho ausente, resposta que não é lista, consulta sem página): saída, código de retorno, última linha de erro e registro de chamadas iguais. Se o falso deixasse de partir, os casos que exigem sucesso cairiam, então as recusas não passam por engano sem aviso.
2. **Teto de 60 para 180 s.** Não afrouxa guarda da fábrica. O valor só existe no teste (`tests/test_ci_workflow.py:286` e `:338`). O job `pareceres`, dono do passo real, segue com `timeout-minutes: 5` (`.github/workflows/ci.yml:665`), e as partes da suíte, com 20 minutos (`:342`). O diff não toca workflow, hook, `tests/catraca.py` nem `tests/config.json`. Passo travado ainda reprova o teste, só que mais tarde.
3. **Casos de recusa e de permissão.** Nenhum saiu nem mudou de resultado esperado. São 77 testes no arquivo na base e no head, e o diff não toca nenhuma asserção: as leituras que falham, truncam ou saem da forma seguem exigindo recusa sem JSON; a publicação da dona segue valendo e a de outra conta, não.

## Provas
- Classe `PublicacoesDoPr` rodada aqui: 21 testes, verde em 105 s, com carga perto de 12. A suíte inteira e a mutação ficam com o CI.
- ci: 71405618f134bad60c5c2a3bfa758f023b0a3a16 verde

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura estática, comparação local do programa falso e os testes do diff; nenhuma ferramenta faltou para este escopo.
