---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mandado-autores-da-volta
commit: 8814cfae8ceb08392c22dfaf15b619f63cebf913
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-09
---
# QA: v049-mandado-autores-da-volta (E1.1109, PR 1350)

- ci: 8814cfae8ceb08392c22dfaf15b619f63cebf913 verde

Veredito no head 8814cfae: aprovado. Cartão PARECER-MANDADO-SEM-AUTORES-DA-VOLTA (E1.1105); o autor diz que só aperta, e o diff confirma.

## Achados
- A1 (recomendado) tests/test_entrega_mandado_autores.py:79 · o caso "nenhum autor lido" só é provado chamando `parecer_mandado_pelo_portao` direto; nenhum teste o exerce por `forge-check pr`/conferir sem brief de código. A chamada real é só `autores()`, e o mutante da guarda morre, mas o caminho ponta a ponta fica sem prova.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Papel do tipo é autor da volta, sem blob conferido: mandado não vale | test_a1 | autor = revisor | passou; cai na base (asserção) |
| Papel do tipo fora dos autores: segue anexo (caminho legítimo) | test_a2 | não-autor | passou; também na base (guarda de regressão, esperado) |
| Autor com o parecer trazido (blob conferido): segue anexo | test_a3 | blob = último conferido | passou; também na base (regressão, esperado) |
| Sem autor lido: falha fechada; com blob conferido, vale | test_a4 | conjunto vazio | passou; erro de assinatura na base (prova fraca, só exceção) |
| Blob alterado depois do conferido: fora | test_a5 | blob diferente | passou; cai na base (asserção) |

## Cenários e resultado real
- Vermelho antes do verde (`bin/forge-testes --vermelho 3409eb6f8a44 --modulos test_entrega_mandado_autores`, FORGE_SUITE_PROCS=1): `vermelho: base=3409eb6f8a44 head=8814cfae8ceb`; prova (asserção) 2 (a1, a5), prova (exceção) 1 (a4), não prova (passa na base) 2 (a2, a3, guardas de regressão do caminho legítimo).
- Módulo novo no head: `python3 -m unittest tests.test_entrega_mandado_autores`: 5 testes, OK.
- `python3 -m unittest tests.test_conferencia_dois_pedidos`: 109 testes, OK (inclui a classe ParecerMandadoPeloPortao, que o módulo novo reaproveita).
- Mutantes (`bin/forge-mutante tests/mutantes/v049-mandado-autores-da-volta.json`), 6 de 6 mortos: as três variantes da condição (guarda `bin/forge-check:3849`: sem a guarda, sem a falha fechada, sem o papel) e a que tira o blob conferido; as duas da chamada (`bin/forge-check:4267`: autores fixos, conferidos vazios). A 1ª tentativa recusou por carga (load1/nproc acima do teto, nada executado); a 2ª rodou com folga, sem contorno.
- `bin/forge-mutante --cobertura --base 3409eb6f8a44`: as duas linhas de guarda mudadas (3849 e 4266) cobertas por declaração; sem condição Python mudada sem mutante.
- Afrouxa? Não: o diff só acrescenta uma pré-condição antes do frontmatter e passa dois argumentos; nenhuma saída que era False passa a True. Caminho legítimo recusado a mais: só o mandado de papel autor da volta, ou de repositório sem nenhum brief de código (falha fechada, igual à do E1.568 e do E50.6), sem o parecer conferido no Histórico. O parecer de portão de quem não é autor (a2) segue anexo.
- Ataque 4 chama a função direto: cobre o caso real, porque o ponto de chamada só repassa `autores()` e `ultimos`; o repasse tem mutante próprio (A1 acima fica como cartão).
- Mapa: `test_entrega_mandado_autores` entrou em FORGE_CHECK (bin/forge-testes), conferido no diff.
- CI do head: `gh pr checks 1350` verde em 8814cfae8ceb08392c22dfaf15b619f63cebf913 fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam este parecer e o rótulo do dono (a catraca pede o rótulo por tocar bin/forge-check).
