---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-apaga-atalho
commit: 228758fd95e4c2fadcb532f0e962dd7e4d4d0d3b
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-21
---
# Review: v049 (E1.3253, PR 1642, corte A3 do COPIA-APAGA-AO-ENVIAR)

Primeira rodada: diff inteiro de 7c1ae84bb..228758fd9 (`scripts/jarvis`, `scripts/jarvis-forge`, `bin/forge-testes`, README, fragmento, `tests/test_jarvis_soltar.py`, `tests/test_jarvis_limpa_wt.py` e nove specs de `tests/mutantes/`).

## Achados
- A1 (bloqueante) scripts/jarvis:180 · guarda nova `[ "$resto" -gt 0 ] || return 124` depois da passada final (e a gêmea em scripts/jarvis-forge:149) sem mutante declarado nem teste do ramo de falha; removida, a suíte do item fica verde (S1, S2) e o varrer --apagar roda com `timeout 0`, sem teto
- A2 (bloqueante) scripts/jarvis:216 · o `kill -0 $$` do laço (e o de scripts/jarvis-forge:175), que o PR dá como cobertura do laço órfão quando o atalho morre sem trap, não tem mutante nem teste; removido, a suíte do item fica verde (S3, S4) e o laço sobrevive ao atalho
- A3 (recomendado) scripts/jarvis:223 · `wait "$laco_soltar"` sem teto (e em scripts/jarvis-forge:182); a mitigação do A17, item (3), no modelo de ameaças pede o wait com teto: uma passada que não sai do SIGTERM segura o fechar; parecer de segurança decide

## Sondas
- S1 · scripts/jarvis sem a linha 180, `python3 -m unittest tests.test_jarvis_soltar tests.test_jarvis_limpa_wt tests.test_jarvis_forge_limpeza` · espera: falha · obtido: OK
- S2 · scripts/jarvis-forge sem a linha 149, os mesmos três módulos · espera: falha · obtido: OK
- S3 · scripts/jarvis:216 sem ` && kill -0 $$ 2>/dev/null`, os mesmos três módulos · espera: falha · obtido: OK
- S4 · scripts/jarvis-forge:175 sem ` && kill -0 $$ 2>/dev/null`, os mesmos três módulos · espera: falha · obtido: OK

## Parecer
Reprovado por A1 e A2: duas guardas novas em cada atalho sem mutante declarado e sem teste do ramo de falha (regra de guardas do diff do `R-REVIEW` e `qa-testing`, 'Mutantes declarados'). As sondas rodaram numa cópia do head em scratch, um mutante por vez; a catraca verde não pega as duas porque nenhuma spec as declara. Controle: a mesma troca no `pode_limpar || return 0` de `scripts/jarvis:228` cai em 11 testes, então o arranjo das sondas mata mutante quando há teste.

Sugestão ao autor, sem mudar código de produção:
- A1: caso nos dois atalhos com `FORGE_LIMPEZA_TETO=1`, fila com linha e o `STUB_SONO_1` da forge-copia falsa acima de 1 s na passada final; espera o aviso de teto e nenhuma chamada `varrer --apagar`; mutante por linha nas duas specs do item.
- A2: caso nos dois atalhos que mata o atalho com SIGKILL depois de o laço nascer (o `sleep` falso já dorme 0,05 s) e espera que o registro do sono pare de crescer e nenhum processo do laço sobre; mutante por linha.
- A3: recomendado, fica com o parecer de segurança.

O resto confere:
- **Escopo:** faz o que o corte A3 de `docs/arquitetura/copia-apaga-ao-enviar.md` pede (laço único, passada final antes do `varrer --apagar` dentro do mesmo teto, só a ferramenta do plugin ou da vigente com o modo, fila regular sem link e não vazia, saída só no registro, `FORGE_LIMPEZA=0` desliga). O `pode_limpar` tira as guardas do fechar para uma função e as reaproveita no laço sem mudar o comportamento do fechar.
- **Tamanho (H1):** 101 linhas de código somadas (`scripts/jarvis` +58, `scripts/jarvis-forge` +42, `bin/forge-testes` +1), dentro do teto; um comportamento.
- **Realinhamento da volta E1.3242:** conferi as sete specs de outros itens mais as duas do item, mutante a mutante, contra a fonte no head: cada `de` ocorre uma vez só e cai na guarda que o campo `guarda` descreve (o `FORGE_LIMPEZA` inválido pelo `(recebi '$limpeza')`, e não o do teto; o `[ "$limpeza" = 1 ]` do `jarvis-forge` preso ao `modo=--enviadas` do `limpar_ao_fechar`, e não ao do `iniciar_soltar`; a conta em base 10 presa ao comentário da segunda conta do `resto`; o `python3 -I` e o teto no `varrer --apagar ||`, sem pegar o `--enviadas`; o `fechar` com `parar_soltar`; o `sed -n '2,17p'` da ajuda). Nenhum `de` ficou só no texto deslocado. O teste novo da tela que recusa a escrita (`/dev/full`) mata a troca do `|| true` do `fechar`, que o `pode_limpar` tinha deixado sem morte.
- **Ferramentas:** `shellcheck scripts/jarvis scripts/jarvis-forge` sem saída no head. `docs/engineering/praticas.md` não traz regra "decidida por" que alcance o diff.
- **Testes:** `python3 -m unittest tests.test_jarvis_soltar` no head: 14 testes, OK (12 s). Mutação das nove specs do diff: jobs `mutação (specs do diff)` do run 50911508358, todos pass.
- **Commits:** cinco, Conventional Commits em português, `feat`, `docs` e `test`; os itens do Entregar da E1.3210 e da volta E1.3242 têm commit.

- ci: 228758fd95e4c2fadcb532f0e962dd7e4d4d0d3b verde
run 50911508358 no 228758fd9 em success; fora `bateria (pareceres)`, `bateria` e `catraca`, todos os jobs pass (suíte 10/10, instalação, verificações longas, mutação das specs do diff).
