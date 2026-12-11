---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-modelo-release-pre-requisitos
commit: 54ec6606cc91438625b6459342c790025ceee310
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-09
---
# QA: v049 (PR 1375, E1.1251, MODELO da release com os pré-requisitos do 1c)

Classe C, sensível da catraca (`scripts/abrir-pedido-release.py`). Head `54ec6606`, base `ac420853`, 1ª rodada. O head remoto `49f3311f` só soma o parecer do review (docs/reviews/).

- ci: 54ec6606cc91438625b6459342c790025ceee310 verde

CI do `54ec6606` (run 48442206010, jobs): as 10 partes da suíte, `bateria (passos)`, `(python 3.14)`, `(verificações longas)`, `(pareceres)`, `teto de pulados`, `instalação`, `árvore já provada na develop`, `catraca` e `Obsoletas` em success; os skipped são de push na develop. `gh pr checks 1375` no head `49f3311f` (descendente só com docs/reviews/): tudo verde, fora `bateria (espera parecer)`, que espera este parecer.

## Escopo conferido
Diff `origin/develop...54ec6606`: 4 arquivos (`scripts/abrir-pedido-release.py` +8 de texto/docstring, teste novo, spec de mutantes, fragmento). Nenhuma linha de guarda mudada (sem `if`/`raise`/`exit` novos): só o texto da E3.1 do MODELO. Gravação `O_EXCL`, validação da versão e `Depende de:` intocadas.

## Critério → teste → resultado
Obrigação (E1.1242): a E3.1 do pedido gerado lista os três pré-requisitos que o 1c confere.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Retro dos erros da versão, da E2.5, com todo erro da janela classificado | `test_e3_1_lista_os_pre_requisitos_que_o_1c_do_forge_fechar_confere` (subteste retro) | linha E3.1 única e com `{v}` substituído | passou; cai sem o trecho (M1) |
| Fragmentos juntados: `## [v]` presente, `## [Não publicado]` vazio, sem fragmento em changelog.d/ | mesmo teste (subtestes fragmentos) | colchetes do `.format` não viram chave | passou; cai sem o trecho (M2) |
| Versão no plugin.json do commit promovido, maior que a da homolog | mesmo teste (subteste versão) | "maior", não "igual" | passou; cai sem o trecho (M3) |
| Resto da ferramenta intacto (existente, ataques A1 a A4) | `tests.test_abrir_pedido_release` (13) | sobrescrita, versão inválida | 13 OK |

## Provas rodadas nesta cópia (`/root/.forge-contrib/wt/v049-modelo-release-pre-requisitos-qa-engineer`)
- `python3 -m unittest tests.test_abrir_pedido_release`: `Ran 13 tests ... OK`.
- Vermelho: o teste novo contra `scripts/abrir-pedido-release.py` da base `ac420853` (cópia em $TMPDIR, resto no head): `FAILED (failures=7)`; contra o head: `OK`. (`forge-testes --vermelho` não usado: teste novo de uma só ferramenta, rodado à mão; o review achou as mesmas 7 falhas.)
- Mutantes (`forge-mutante` recusa no sandbox pelo semáforo; feito à mão sobre a spec `tests/mutantes/v049-modelo-release-pre-requisitos.json`, cada `de` com 1 ocorrência no arquivo; controle verde `OK`): M1 morto (`failures=1`), M2 morto (`failures=4`), M3 morto (`failures=1`). 3 de 3, nenhum sobrevivente. Lista conferida contra o diff: um mutante por pré-requisito novo, sem guarda sem mutante.
- Janela de carga: sem `cpu.pressure` no cgroup (PSI desligado); `cpu.stat` no início `usage_usec 88500094229`, fim `88509442268`; `nr_throttled`/`throttled_usec` acumulados do container (106658 / 15701977380); rodada de poucos segundos, sem teste de velocidade nem E2E no escopo.
- Não rodado por mim: suíte inteira (do CI) e E2E/acessibilidade (sem UI no diff).
