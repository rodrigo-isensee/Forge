---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-gerador-unico-regerar
commit: 5ba407788f239e3da11bf1a53dad190c6a77f9d4
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048-gerador-unico-regerar (PR 1103, E14.1124)

- ci: 5ba407788f239e3da11bf1a53dad190c6a77f9d4 verde

Escopo: diff contra a develop (`bin/forge-testes`, `scripts/gerar-derivados.py` só docstring, `tests/test_testes_tocados.py`, 4 specs de mutantes, fragmento de changelog). O `--regerar` passa a chamar o gerador único `scripts/gerar-derivados.py` quando o diff toca a fonte de um derivado (`bin/`, `hooks/`, `scripts/`, `tests/hooks/`), com a lista fechada vinda da cópia da ferramenta (GERADOR-UNICO-JUNTAR-REGERAR).

CI: `gh pr checks 1103` lido no head; os runs 46678897274 e 46679023232 têm `headSha` igual ao `Revisar-sha`; todos `pass` (suíte 10/10, instalação, python 3.14, teto de pulados, catraca, conferência), fora `bateria (pareceres)`, `bateria` e `catraca`, que esperam parecer. `git ls-remote origin refs/heads/melhoria/v048-gerador-unico-regerar` = `5ba407788f23…` (o `Revisar-sha`).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `tests/hooks/` tocado regera os dois índices | `Regerar.test_tests_hooks_tocado_regera_os_dois_indices` | diff só em `tests/hooks/` (sem `scripts/`) | passou |
| Lista fechada vem da cópia da ferramenta, não do cwd | `test_lista_fechada_vem_da_copia_da_ferramenta_nao_do_cwd` | gerador do cwd que se declara dono de `tests/config.json`: sai 2 | passou |
| Sem fonte tocada, link no derivado não recusa | `test_link_sem_fonte_tocada_nao_recusa` | link simbólico em `docs/indice-forge.md` | passou |
| Gerador único ausente na cópia: `OSError` | `test_sem_o_gerador_unico_da_copia_a_lista_levanta_oserror` | arquivo ausente | passou |
| Saída e vermelho com o nome do gerador único | `test_bin_tocado_regera_so_o_indice`, `test_gerador_vermelho_sai_1`, `test_escrita_em_caminho_ignorado_sai_2_e_o_bytecode_nao` | rc 0, 1 e bytecode | passou |
| Lista = derivados do gerador único, sem controle nem pesos | `test_lista_fechada_sem_arquivo_de_controle_e_geradores_que_existem` | `tests/config.json`, `docs/regras/`, `hooks/`, `.githooks/`, `.github/` | passou |
| Escrita fora da lista sai 2; nada tocado: "nada a regerar"; pasta funda de `bin/` | `test_escrita_fora_da_lista_fechada_sai_2`, `test_nada_tocado_nada_a_regerar`, `test_pasta_funda_de_bin_nao_e_fonte_do_indice` | pesos fora da lista; sem fonte | passou |

## Vermelho antes do verde
`TMPDIR=$(mktemp -d) bin/forge-testes --vermelho df18e74d4170c63fc18f889b75165b59415416b6 --modulos tests.test_testes_tocados.Regerar` (log `/root/.forge-contrib/wt/v048-gerador-unico-regerar-qa-engineer-vermelho.log`), rc=0:
`vermelho: base=df18e74d4170 head=5ba407788f23 módulos=test_testes_tocados.Regerar`; revertidos à base: `bin/forge-testes`, `scripts/gerar-derivados.py`, fragmento. Dos 4 casos novos:
- `test_tests_hooks_tocado_regera_os_dois_indices` · H=ok · B=falha · prova (asserção)
- `test_lista_fechada_vem_da_copia_da_ferramenta_nao_do_cwd` · H=ok · B=falha · prova (asserção)
- `test_sem_o_gerador_unico_da_copia_a_lista_levanta_oserror` · H=ok · B=erro · prova (API ausente)
- `test_link_sem_fonte_tocada_nao_recusa` · H=ok · B=ok · não prova (guarda de regressão: o comportamento já valia na base; quem o prova é o mutante G2, morto abaixo)
Alinhados à fonte nova e que também provam: `test_bin_tocado_regera_so_o_indice`, `test_gerador_vermelho_sai_1`, `test_escrita_em_caminho_ignorado_sai_2_e_o_bytecode_nao` (B=falha) e `test_lista_fechada_sem_arquivo_de_controle_e_geradores_que_existem` (B=erro). Contagem: prova (asserção)=5, prova (API ausente)=2, não prova=10; nenhum cai no HEAD.

## Mutantes
Lista conferida contra o diff: `bin/forge-mutante --cobertura --base df18e74d4170c63fc18f889b75165b59415416b6` rc=0; as condições mudadas (`bin/forge-testes:1226, 1230, 1238, 1247`) têm mutante, as três isenções do spec novo (linhas da base 1216, 1217, 1239) têm motivo e cobertura por G1, G2, G3 e G6.
- `bin/forge-mutante tests/mutantes/v048-gerador-unico-regerar.json`: `rev=5ba407788f23`, `spec=4802f4dfd40e…`; G1 a G6 · morreu (6/6), rc=0.
- Specs antigas alinhadas, `bin/forge-mutante tests/mutantes/v0479-pv-b2-regerar.json tests/mutantes/v0479-pv-b2-regerar-2.json`: G1 a G16 · morreu (16/16), rc=0 (os `de` novos de G3, G6, G9 e G14 casam com o código).
- `bin/forge-mutante tests/mutantes/v0481-pesos-gerados.json`: PG1 a PG4 · morreu (4/4), rc=0 (PG3 agora sobre `derivados()`).

Logs: `/root/.forge-contrib/wt/v048-gerador-unico-regerar-qa-engineer-mutantes.log` e `…-mutantes-antigos.log`.

## Observação
`forge-check proximo --etapa E14.1124` recusa a etapa de 4 dígitos (`fora da forma E<n>.<m>`), defeito conhecido citado no brief; sem efeito neste parecer.
