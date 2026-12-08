---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-cobertura-texto-2
commit: 7055ead725208088c6e54921d1cf18fc2d3527e8
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049 (PR 1311, volta dos achados do PR 1307, E1.920)

Volta 1 num PR novo: o PR 1307 entrou na `develop` em 643e5a76 com o parecer `docs/security/v049-mutante-cobertura-texto.md` (head e2d57623). Delta lido: `643e5a76..7055ead7` (os dois commits do autor): `bin/forge-mutante` (`sem_controle`, `analisar_texto`, rc da `cobertura`), as duas specs de `tests/mutantes/v049-mutante-cobertura-shell*.json`, 3 testes novos e esperados renomeados em `tests/test_forge_mutante.py`, `skills/qa-testing/referencia.md` e os fragmentos de changelog.

Gatilhos: analisador de entrada (controle do Forge: `bin/forge-mutante --cobertura`, checagem do autor).

## Achados anteriores
- A1 (tempo por hunk × mutante): fechado. A faixa de cada mutante sai uma vez por arquivo (`bin/forge-mutante:802-805`), o laço dos hunks só compara inteiros (`:811-814`); teste `test_texto_com_muitos_hunks_e_mutantes_sai_em_tempo` (teto 3 s). Sonda própria: 20 mil hunks e 16 mutantes presentes e únicos, cada um em linha nova: 0,06 s (antes, 57 s).
- A2 (U+2028/U+2029 no caminho): fechado. `bin/forge-mutante:786` troca também os dois por `?`; teste `test_separador_de_linha_e_de_paragrafo_saem_como_controle`. Sonda: caminho com U+2028, U+0085 e U+001C sai numa linha só pelo `splitlines`.
- A3 (`de` repetido cobre): fechado. Cobrir pede `texto.count(de) == 1` (`:803`), o mesmo critério do `mutar` (`:650`); teste `test_texto_com_de_repetido_nao_cobre`. A ocorrência sobreposta conta 1 nos dois lados, então não há divergência nova.

## O que conferi no delta
- rc: a classe `Informativa` saiu e o texto ganhou o prefixo próprio `texto sem mutante`, que não casa com o `startswith` do rc (`:1041`); o rc volta à forma da base e a linha da condição sem mutante segue contando (guarda nova em `tests/mutantes/v049-mutante-cobertura-shell-2.json` contra o rc, teste `test_condicao_nova_sem_mutante_sai_1_e_com_mutante_declarado_sai_0`). O único consumidor de máquina (`bin/forge-check:5713`) lê só o rc; nenhum outro lê a saída por texto.
- `movidas` não toma `coberta` de texto como destino (o texto entra com `textos` vazio), então uma linha de shell não converte uma `apagada` em `movida`.
- Isenção da spec -2 (`m["arquivo"] == arquivo`, linha 810 da base): se sustenta. A condição saiu do ternário dentro do laço e entrou, com o mesmo sentido, no cálculo da faixa (`:803`), coberta pela guarda "mutante de outro arquivo não cobre" de `tests/mutantes/v049-mutante-cobertura-shell.json` (troca por `True`, morta pelo teste de mutante de outro arquivo). `bin/forge-mutante --cobertura --base 643e5a76`: rc 0, todas as linhas mudadas `coberta` e a isenta casando; `--conferir --base 643e5a76`: rc 0.
- Testes do delta, um por vez, `FORGE_SUITE_PROCS=1`: os 3 novos e os 6 com esperado mudado ou vizinhos, todos OK. A rodada dos mutantes das duas specs não rodou aqui (semáforo da máquina acima do teto); a prova deles é do autor e do QA.
- CI do head 7055ead7: tudo `pass` (suíte 10/10, instalação, verificações longas, catraca, pareceres); pendente só `bateria (espera parecer)`, que espera este parecer.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Varredores de segredo, de workflow e de dependências ausentes do PATH: lacuna registrada; o delta não toca workflow, dependência nem segredo. Revisão estática, testes do delta e sondas locais.

## Parecer
Aprovado no head 7055ead7: os três achados do PR 1307 fecharam com teste, a isenção se sustenta e o delta não abre caminho novo (o rc só conta a condição do analisador estrutural, como na base).
