---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-promover-1c-changelog
commit: ed10f034614f5a98efb716ffcdf6aa51b0e5e12b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049, CHANGELOG numa parada só em conferir_versao (E1.425), 1ª rodada

Gatilhos: CI/CD (portão de promoção develop → homolog e o 1c do fechamento; falha fechada)

Escopo lido: `086cb87f..ed10f034` inteiro (5 arquivos): `scripts/promover-homolog.py`, `tests/test_promover_homolog.py`, a spec `tests/mutantes/v049-fechar-1c-lista-unica.json`, o passo 3 de `docs/promocao-integrador.md` e o fragmento do changelog. Afrouxa: não.

## Conferência
- Nenhum caminho com problema de CHANGELOG sai com rc 0: `scripts/promover-homolog.py:153-165`. As três faltas (entrada, `[Não publicado]` com conteúdo, fragmento pendente) só acrescentam à lista, e `:164` chama `parar` (rc 1) com a lista não vazia. O `print` de sucesso só é alcançado com a lista vazia, que é o mesmo critério de antes, quando havia três `parar` em sequência. No `--conferir-ref`, o `SystemExit` conta 1 falha (`:220-227`) e o retorno é 1. Na promoção, o `parar` encerra o script. Testes: `ConferirVersaoListaUnica` (`tests/test_promover_homolog.py:702`), `test_b1_*` nos dois modos.
- CHANGELOG ausente não vira aceite: `:154` troca `None` por `""`, a busca da entrada em `:155` falha e a falta entra na lista. Sem `Traceback` (`test_sem_changelog_md_lista_a_entrada_e_o_fragmento`). No mutante B-M4 (sem o `or ""`), o `TypeError` também sai com 1: no `--conferir-ref`, `:436-439`; na promoção, pela exceção. Só o diagnóstico muda, então a falha continua fechada.
- A ordem se mantém: a versão igual não confere o CHANGELOG (`:147`, sem mudança, a regra do CI). A versão menor (`:150`) e a versão fora de X.Y.Z (`tupla`, `:102-106`) param antes de montar a lista (`test_versao_menor_continua_parando_antes_do_changelog`).
- O fechamento segue preso ao blob conferido: `bin/forge-fechar` não muda no diff. O 1c roda o promover pelo blob da develop conferida (`bin/forge-fechar:469-472`, `:493`, `:1456`, `RODAR_CONFERIDO`). A cópia da branch não entra.
- Vazamento: a mensagem nova cita só a ref, a versão e os nomes de fragmento, os mesmos dados de antes. O destino também é o mesmo (stderr do integrador ou do log do CI). Nenhum segredo é lido.
- Mutantes B-M1..B-M4: a spec cobre o recorte da lista, a guarda do `parar`, a guarda da entrada e o `or ""`. Pela ordem do brief, não rodei os mutantes nesta máquina: eles rodam no CI diário. Os 68 testes de `tests.test_promover_homolog` passam neste head, e os 4 de `ConferirVersaoListaUnica` também.
- ci: ed10f034614f5a98efb716ffcdf6aa51b0e5e12b verde
- Detalhe: `gh pr checks 1215` com suíte 1..10/10, bateria (pareceres, passos, verificações longas), instalação e catraca em `pass`. Só `bateria (espera parecer)` fica pendente, à espera dos pareceres.

## Detalhe dos achados
Sem achado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática do diff e dos chamadores (`conferir_ref`, a saída do `--conferir-ref` e o 1c do `bin/forge-fechar`), e os testes do arquivo afetado. O varredor de segredos e o SAST não estão no PATH. Isso não muda o parecer: o PR não traz dependência, workflow nem segredo.
