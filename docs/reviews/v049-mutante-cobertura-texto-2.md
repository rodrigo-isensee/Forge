---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-cobertura-texto-2
commit: 7055ead725208088c6e54921d1cf18fc2d3527e8
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 (PR 1311, volta 1 do cartão A2 do forge-mutante --cobertura no texto, E1.918)

Volta do PR 1307 num PR novo (o 1307 entrou na `develop` no 643e5a76 antes da volta). Diff contra a base real 643e5a76 no head 7055ead7: código só em `bin/forge-mutante` (+24/-23: `sem_controle`, `analisar_texto` com a faixa por arquivo, o rc da `cobertura` e a ajuda), dentro do teto H1, um comportamento só; o resto é teste, as duas specs de `tests/mutantes/v049-mutante-cobertura-shell*.json`, `skills/qa-testing/referencia.md` e os fragmentos do changelog.

- ci: 7055ead725208088c6e54921d1cf18fc2d3527e8 verde
- `gh pr checks melhoria/v049-mutante-cobertura-texto-2` no head: suíte 10/10, instalação, verificações longas, passos, teto de pulados, catraca e conferência `pass`; pendente só `bateria (espera parecer)`.

## O que conferi (achados do PR 1307)
- Faixa por arquivo (segurança, desempenho): a faixa de linhas de cada mutante sai uma vez, antes do laço dos hunks (`bin/forge-mutante:802-805`); o laço só compara inteiros. O teste novo de 10 mil hunks e 16 mutantes passa abaixo de 3 s. Fechado.
- `de` repetido (segurança): `texto.count(m["de"]) == 1` na mesma linha do filtro do arquivo, como o `mutar` pede; teste `test_texto_com_de_repetido_nao_cobre`. Fechado.
- U+2028/U+2029 (segurança): `sem_controle` troca os dois por `?` (`bin/forge-mutante:786`); a linha do conteúdo já os perde no `split()`. Teste com caminho hostil. Fechado.
- Rótulo (review): a linha de texto sai `texto sem mutante`, que nenhum prefixo do rc (`bin/forge-mutante:1041`) casa; a classe `Informativa` saiu e o rc volta à forma da base anterior ao 1307. A catraca (`tests/catraca.py:1070`) usa `analisar_com_textos` só nos hooks Python e não chama `analisar_texto`; `movidas` só reescreve `apagada`. Fechado.

## Isenção e delta
- A isenção da spec -2 (`m["arquivo"] == arquivo`) cruza só a condição velha da base (`bin/forge-mutante:810(base)`, o ternário `onde = ... if m["arquivo"] == arquivo else -1`); a mesma condição, no mesmo sentido, entra na linha 803, coberta pelo mutante "mutante de outro arquivo nao cobre" da spec da 1.ª entrega. Sustenta-se.
- `forge-mutante --cobertura --base 643e5a76...` no head: rc 0, toda condição mudada `coberta`, a isenção `isenta`, nada `sem mutante` nem `isenta velha`.
- `forge-mutante` das duas specs `--base 643e5a76... --processos 1`: os 15 mutantes morrem, rc 0.
- Testes do delta, um por vez (`FORGE_SUITE_PROCS=1`): os três novos e os três que as specs citam, OK.
- Furo novo: não achei. `de` vazio conta mais de uma vez e não cobre; a faixa usa a mesma ocorrência única que o `mutar` troca. O teste de tempo mede relógio (3 s contra uns 20 s antes), com folga larga para o CI.

## Parecer
Aprovado no head 7055ead7: os quatro achados do PR 1307 fecharam, cada guarda mudada tem mutante que morre, a isenção tem motivo e cruza só a condição movida, e o CI do head está verde.
