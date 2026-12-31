---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-escape-registrado
commit: fb4453db9fe2d0723110baba12857d0bf1ad8d46
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-31
---
# QA: v052, a rodada de mutação diz quando a medida foi trocada (E900.1520, PR 2059)

Aprovado. Com `FORGE_PROC`, `FORGE_CGROUP` ou `FORGE_NPROC` não vazia, a rodada diz o nome na saída e no log de prova; sem elas, ou com elas vazias, nenhuma linha nova; nenhuma rodada passou a ser recusada.

afrouxamento real: não. No `bin/forge-mutante` o diff só acrescenta a função que lista os nomes, um `print` e texto de ajuda; nenhuma condição de recusa, código de saída ou teto mudou. No teste existente, a lista de módulos que cobrem a ferramenta só ganha o módulo novo.

- ci: fb4453db9fe2d0723110baba12857d0bf1ad8d46 verde
<!-- gh pr checks no head: concluídos e verdes fora os que esperam o parecer ou o rótulo -->

## Critério → teste → resultado
Critérios tirados da etapa do item (E900.1505): a saída e o log trazem uma linha com o nome da variável; sem elas nada muda; nenhuma passa a ser recusada; teste que falha antes.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: cada variável sozinha e as três juntas saem pelo nome | `test_cada_variavel_sai_pelo_nome_na_saida_e_no_log_e_a_rodada_segue`, `test_as_tres_juntas_saem_numa_linha_so_sem_os_valores`, sondas 1 e 2 | uma e três; valor fora da saída e do log | passou |
| CA-2: ausente ou vazia não muda nada | `test_sem_variavel_ou_com_ela_vazia_nada_muda`, sondas 1 e 3 | vazio | passou |
| CA-3: nenhuma passa a ser recusada; a recusada pela carga também diz | `test_a_rodada_recusada_pelo_teto_tambem_diz`, sonda 4 | teto de carga | passou |
| CA-4: log com a linha continua valendo para a entrega, sem o valor | sondas 2, 3 e 5 | quebra de linha no valor; `--ids` | passou |

Permissão e acessibilidade: não se aplicam (ferramenta de linha de comando, sem tela nem perfil).

## Vermelho antes do verde
`bin/forge-testes --vermelho c88adacf8cd3d972a990409d9a16cc3e162d7b34 --modulos test_mutante_escape_registrado`, rc=0:

```
vermelho: base=c88adacf8cd3 head=fb4453db9fe2 módulos=test_mutante_escape_registrado (restrito por --modulos)
revertidos à base: bin/forge-mutante, changelog.d/v052-mutante-escape-registrado.md
mantidos no HEAD: tests/mutantes/v052-mutante-escape-registrado.json, tests/test_mutante_escape_registrado.py, tests/test_testes_tocados.py
tests.test_mutante_escape_registrado.EscapeRegistrado.test_a_rodada_recusada_pelo_teto_tambem_diz · H=ok · B=falha · prova (asserção)
tests.test_mutante_escape_registrado.EscapeRegistrado.test_as_tres_juntas_saem_numa_linha_so_sem_os_valores · H=ok · B=falha · prova (asserção)
tests.test_mutante_escape_registrado.EscapeRegistrado.test_cada_variavel_sai_pelo_nome_na_saida_e_no_log_e_a_rodada_segue · H=ok · B=falha · prova (asserção)
tests.test_mutante_escape_registrado.EscapeRegistrado.test_sem_variavel_ou_com_ela_vazia_nada_muda · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=1; prova (asserção)=3
```

O teste que passa na base guarda um caso que já era certo; a prova dele é a mutação (abaixo): a guarda que ignora a variável vazia e a que só imprime quando há nome.

## Mutação
- Check `mutação (specs do diff)` do CI, job 164224666341, sobre o merge de fb4453db9 na base c88adacf8: os 5 mutantes de `tests/mutantes/v052-mutante-escape-registrado.json` morreram. Não rodei de novo.
- `bin/forge-mutante --cobertura --base c88adacf8cd3d972a990409d9a16cc3e162d7b34`, rc=0: as duas linhas de guarda mudadas (o filtro da variável vazia e o `if` do aviso) estão cobertas; não há `and` nem `or` novo.

## Outros testes
`python3 -m unittest -q tests.test_testes_tocados.MapaCobreOQueOsTestesLeem`: `Ran 6 tests`, `OK`.

## Como sondei
Script meu no scratchpad, reaproveitando o preparo do módulo do item: repositório descartável, medida simulada e registro de máquina privado. `Ran 9 tests`, `OK` (os 4 do módulo e 5 sondas). As variáveis só entraram nesses testes.

## Sondas
- S1 · cada variável sozinha e ausente, sem `--log` · espera: uma linha com o nome; ausente sem linha; nenhum log · obtido: conforme, rc=0 nas quatro
- S2 · as três juntas com `--log`, log lido pelo conferidor da entrega · espera: uma linha, sem valores, log aceito · obtido: conforme, `motivo_da_prova` devolveu None
- S3 · uma vazia com outra posta; valor com quebra de linha e texto de rodada falsa · espera: só o nome da posta; nada injetado no log · obtido: conforme
- S4 · rodada recusada pela carga simulada, com `--log` · espera: aviso na saída, rc=2 · obtido: conforme; nenhum log foi criado
- S5 · `--ids` com variável e `--log` · espera: linha no log depois do `só os ids:` e `rc=0` no fim · obtido: conforme

## Limites
- Sem `--log`, a linha fica só na saída do terminal. A etapa pede "a saída e o log", e é o que há.
- Na rodada recusada pela carga não se grava log de prova: a recusa acontece antes de ele ser aberto, como já era.

## Fora do escopo deste item
- Pela leitura de `bin/forge_semaforo.py`, `FORGE_ENTRADA=push` dispensa a vez sem linha nenhuma, e `FORGE_MAQUINA` aponta a fila para outro registro. Nenhuma troca a medida, e a etapa nomeia só as três.
