---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-historico-brief-removido
commit: 5613cd8197e1f4f7650e3dc93ee2c9a160ca884c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049 (PR 1171, I-213, volta 1, etapa E1.147)

Revalidação do review de código no head `5613cd81`, base `55810d1c`, só o delta da volta 1 (H3, `R-REVIEW`), na cópia própria `~/.forge-contrib/wt/v049-historico-brief-removido-tech-lead-3`.

- ci: 5613cd8197e1f4f7650e3dc93ee2c9a160ca884c verde

## Achados
- A1 (recomendado) hooks/conformidade.py:1754 · o regex do pedido passa a casar só o caminho real; projeto com `docs/pedidos` como link para pasta de outro nome deixa as duas guardas abertas (antes o léxico casava). Casar o léxico ou o real fecha. Cartão depois do merge.

## Delta lido
`forge-check parecer delta docs/reviews/v049-historico-brief-removido.md`, intervalo `a0806ed2..5613cd81`, no domínio: `changelog.d/v049-historico-brief-removido.md`, `hooks/conformidade.py`, `tests/mutantes/v049-historico-brief-removido.json`, `tests/test_historico_sem_remover_selo.py`. Nada fora dele relido.

## O que foi conferido
- **Duas guardas pelo mesmo caminho** (`hooks/conformidade.py:1700` e `:1754`): `acrescenta_linha_de_portao` e `remove_linha_protegida` trocam o `os.path.normpath` pelo `realpath_pela_pasta` (`hooks/conformidade.py:1258`), o mesmo do `checar_escrita`. Barra dupla, `./` e `../` seguem resolvidos (o `realpath` normaliza); link de arquivo e de pasta passam a cair no pedido real. Fecha o A1 da segurança; 2 linhas de código, dentro do teto H1.
- **A1 do review anterior (relativo):** coberto pelos casos `relativo` e `poe-relativo`, com o `cwd` da entrada diferente do processo; os mutantes HN-M4 e HN-M6 (sem o `join` da pasta) morrem.
- **Teste novo** (`tests/test_historico_sem_remover_selo.py:157-186`): 11 casos pelo hook real, mínimo afirmado (item 11), recusas com rc 2 e a mensagem da trava, contraprovas livres (link para fora do pedido e nota pelo link) com rc 0; sessão do Forge (S14, S15) inclusa.
- **Mutantes:** HN-M1 com o `de` atualizado; HN-M3 a HN-M6, um por linha mudada e por propriedade (real × léxico, pasta × processo).
- **Changelog:** fragmento reescrito descreve o novo alcance; sem `CHANGELOG.md` nem versão.
- **Segurança e QA:** pareceres próprios; não refeitos.

## Provas rodadas
- `python3 -m unittest tests.test_historico_sem_remover_selo` no head: `Ran 5 tests` · `OK` (carga 5.80 antes).
- `bin/forge-mutante --processos 1 tests/mutantes/v049-historico-brief-removido.json`: HN-M1 a HN-M6 `morreu` (`hooks/conformidade.py:1754`, `:2525`, `:1700`), rc=0 (carga 6.20 antes).
- `gh pr checks 1171`: run CI 47273774592 em `5613cd81`, `success`; todos verdes fora `catraca` (run 47273774652, conferência anterior; o run 47273836338 seguinte da Catraca no mesmo head passou), que espera o rótulo.

## Parecer
Aprovado. O delta leva as duas guardas ao caminho real, como a guarda irmã do `checar_escrita`, com teste de comportamento e mutantes declarados que morrem. O A1 é recomendado e vira cartão nas ideias depois do merge.
