---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-git-em-lote
commit: 67d392f7b8b1c2e6e296624886767a500b71fac5
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-24
---
# QA: v052, leitura dos conferidos em lote (E900.26, PR 1736)

- ci: 67d392f7b8b1c2e6e296624886767a500b71fac5 verde

## Achados

- A1 (recomendado) bin/forge-check:5841 · com datas de commit fora de ordem (reproduzido em repositório de brinquedo), a entrega já na base passa a contar como da branch; antes não contava. Nos registros reais copiados, nenhuma divergência. A mesma leitura já serve o Desde desde a v048.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Mesma saída antes e depois (E900.26) | ensaio em registro grande real; comparação sha a sha | ref e base reais | passou, salvo a borda do A1 e o sha de tag anotada, já registrado no review e na segurança |
| Processos da pergunta "está na ref e fora da base?" não crescem com as linhas | ensaio com 3, 30, 300 linhas e o registro inteiro; teste de 3 e 30 linhas | volume | passou |
| Leitura mais rápida | tempos do ensaio | registro grande | passou |
| Falha do git segue fechada | testes da ref ausente e do rev-list que falha | erro do git | passou |
| Guarda nova tem mutante | leitura do diff, `--cobertura` e mutação no CI | linhas de guarda | passou |

## Cenários e resultado real

### Ensaio em registro grande, só lido
Cópias de três registros em rascunho; as duas versões de `bin/forge-check` (Base-sha 5e9b1fa3 e head 67d392f7b) carregadas lado a lado, com a contagem das chamadas de git.

Saída das duas funções mudadas: idêntica em todos os casos (três registros inteiros e um deles cortado em 3, 30 e 300 linhas). Em dois registros a leitura dos pareceres para antes do trecho mudado, por linha que o git não lê neste clone; o erro é o mesmo.

Como o resultado agregado é fraco para as entregas, comparei também sha a sha nos três registros: a pergunta antiga e a nova concordam em todas as linhas. No maior: 1315 pareceres (1288 na ref, nenhum divergente) e 666 entregas (0, 4 e 294 da branch conforme a base, iguais nas duas).

Registro maior, inteiro (666 entregas, mais de 1300 linhas de parecer):

| Leitura | Antes | Depois |
|---|---|---|
| pareceres, 1.ª leitura | 54,90 s, 2222 processos | 20,07 s, 1333 |
| pareceres, leitura repetida no mesmo processo | 45,02 s, 910 | 0,92 s, 21 |
| entregas | 101,47 s, 1332 | 0,01 s, 4 |

Processos por tamanho do registro (mesmo registro cortado):

| Linhas | entregas, antes → depois | parecer "na ref?", antes → depois | 1.ª leitura dos pareceres, total antes → depois |
|---|---|---|---|
| 3 | 6 → 4 | 4 → 2 | 7 → 5 |
| 30 | 60 → 4 | 18 → 2 | 48 → 32 |
| 300 | 600 → 4 | 190 → 2 | 489 → 301 |

Resposta: a pergunta que o PR mudou usa um número fixo de processos. O total da 1.ª leitura dos pareceres ainda cresce com as linhas (um `git diff` por parecer conferido), fora deste corte. Registro com linha que o git não lê segue caro nas duas versões (8511 processos, cerca de 77 s num dos três). Registro sem linha nenhuma passa a gastar os poucos processos fixos.

Janela de carga (`cpu.stat` do cgroup, início → fim, inclui os testes): usage_usec 499876425426 → 506064876078; throttled_usec 475745387510 → 483171930996. Máquina com estrangulamento alto: os tempos absolutos variam; a contagem de processos não.

### Bordas em repositório de brinquedo
Datas em ordem: igual. Datas fora de ordem: diverge (A1). Sha de tag anotada: diverge, como o review e a segurança já registraram. Sha de commit: igual.

### Testes do diff
`tests.test_forge_check_git_em_lote`, `tests.test_conferida_por_branch` e as duas classes citadas pelas specs alteradas: 28 testes, OK.

Vermelho antes do verde (`--modulos test_forge_check_git_em_lote`):

```
vermelho: base=5e9b1fa352ee head=d6ea6d158c11 módulos=test_forge_check_git_em_lote (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v052-git-em-lote.md, docs/reviews/v052-git-em-lote.md, docs/security/v052-git-em-lote.md
GitEmLote.test_entrega_conferida_e_da_branch_so_na_ref_e_fora_da_base · H=ok · B=falha · prova (asserção)
GitEmLote.test_processos_do_git_iguais_com_3_e_com_30_linhas · H=ok · B=falha · prova (asserção)
GitEmLote.test_ref_ausente_ou_rev_list_que_falha_nao_da_o_parecer_por_dentro_da_ref · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=11; prova (asserção)=3
```

Os demais fixam comportamento que já existia (mesma saída).

### Mutantes
Toda linha de guarda mudada tem mutante: a leitura dos ancestrais (`bin/forge-check:3123`), o filtro do parecer (`:3125`), a conferida da branch (`:5841`) e o descarte da saída quando o rev-list falha. `bin/forge-mutante --cobertura --base 5e9b1fa3` lista as duas condições como cobertas. As quatro specs do diff passaram na mutação do CI do 67d392f7b; não rodei mutação aqui, por ordem.

Numa spec antiga, dois mutantes passaram a apontar para um teste direto de `ja_na_base`, que segue em uso em outras duas chamadas; a exclusão da `origin/<base>` na conferida ganhou mutante próprio.

### CI
Check-runs do 67d392f7b concluídos e verdes (suíte nas 10 partes, mutação, instalação). No head d6ea6d158 (só pareceres a mais), pendentes apenas os que esperam parecer e rótulo.

## Afrouxamento
afrouxamento real: não. Nenhuma guarda sai, os portões de merge não usam estas duas funções e, nos registros reais, as respostas são as mesmas. Ressalva: a borda do A1 aceita na volta o que antes recusava, só com datas de commit fora de ordem.
