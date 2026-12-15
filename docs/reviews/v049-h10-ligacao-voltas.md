---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-h10-ligacao-voltas
commit: 133d6b3ba7d71cbf0e100539b2db8d7bedb2904d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049 (E1.2295, PR 1497, ligação do H10 às voltas)

## Escopo lido
Diff do head 133d6b3b contra a develop (base 80ee33d4): o commit 261021b8 (E1.2242) e a junção da develop em 133d6b3b, sem conflito (`git show --cc` sem trecho resolvido). Arquivos: `bin/forge-check` (+2/-1, `ctx_das_voltas`), `bin/forge_voltas.py` (+32: `_forma`, `_escapada`, a guarda da forma estranha em `horas_da_entrega`, `linha_da_entrega` e a chamada em `cmd_voltas`), `bin/forge-testes` (o mapa FORGE_CHECK), os dois testes, as duas specs de mutação e o fragmento `changelog.d/v049-h10-ligacao-voltas.md`. Instância diferente da autora (cópia `tech-lead-2`).

## Checklist
1. Cartão: faz o que o PR declara (ataques de 1 a 6), nem mais: a linha `entrega:` só com `--tempo`, depois da linha `tempo:`; sem parte, nenhuma linha; `nao-medido:<motivo>` sai como veio.
2. Arquitetura: sem import cruzado entre `forge_voltas` e `forge_medidas`; o `tempo_ativo` chega pelo `ctx`, como o resto. `R-NEUTRO`: só IDs sintéticos (`ENT`, `BETA`). `R-CUSTO`: nada pago.
3. Legível: funções pequenas, docstrings com o porquê; `_forma` e `_escapada` com um propósito cada.
4. Entradas: a forma normalizada cobre NFKC, casefold, hífen Pd e U+2212, espaço e Cf; o ID estranho sai em ASCII visível, e o teste com quebra de linha no ID prova uma linha só por mãe.
5. Segurança: parecer aprovado em `docs/security/v049-h10-ligacao-voltas.md` (cito, sem refazer).
6. Performance: ver o achado recomendado abaixo (custo quadrático só sem `--pedido`).
7. Testes: comportamento pelo `ctx` real em subprocesso com `-I` e ambiente limpo; casos de borda negativos (`-EXTRA`, outra mãe, `-PX`, homóglifo cirílico) e o limite declarado no PR e no changelog.
9. Commits: um `feat(voltas)` coerente e a junção da develop; mensagem em português no padrão.
11. O teste de ausência (`test_4_pedido_sem_parte_nao_ganha_linha`) compara a saída inteira com e sem `--tempo`, não procura texto solto.
- Guardas do diff: cada linha de guarda nova tem mutante declarado nas duas specs de `tests/mutantes/` (8 + 5), cada uma com teste de comportamento do ramo; o CI as matou (jobs "mutação (specs do diff)" verdes nas duas).
- Tamanho (H1): cerca de 30 linhas de código, um comportamento; dentro do teto.

## Achados
- A1 (recomendado) bin/forge_voltas.py:225 · Sem `--pedido`, `linha_da_entrega` normaliza todos os cartões a cada mãe (e `horas_da_entrega` de novo, :195): custo quadrático, uns 4,5 µs por par medido; 2000 cartões dão uns 18 s. Normalizar as chaves uma vez em `cmd_voltas` e passar o mapa resolve.

## Parecer
Aprovado. A ligação usa o `ctx` real, a forma não ASCII com cara de parte derruba a medida em vez de sumir da soma, e a saída fica em ASCII. O único ponto é de desempenho no relatório sem `--pedido` (A1, recomendado: vira cartão depois do merge).

Provas lidas: CI do run 49464169917 no head 133d6b3b, 21 jobs com sucesso e 5 pulados (suíte 10/10, instalação, mutação das duas specs, bateria de passos e de verificações longas); pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`. Rodado à mão na cópia de revisão: `python3 -m unittest tests.test_voltas_entrega tests.test_voltas_entrega_ligacao`, 23 testes, OK. Sonda de custo da A1: 200 mães por 2000 cartões em 0,9 s chamando `_forma`.

- ci: 133d6b3ba7d71cbf0e100539b2db8d7bedb2904d verde
