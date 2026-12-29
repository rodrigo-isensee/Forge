---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-testes-vermelho-k
commit: 0b0fc9933736bdd9684e04f4ab843a43a017a508
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, prova do vermelho com filtro (PR 1969)

Revalidação (E900.851) do delta de add95f89c a 0b0fc9933. A1 fechado. A2 fechado. Nenhum achado novo.

afrouxamento real: não. O delta só estreita o que o `-k` roda ao que o filtro pede, e a saída segue dizendo que a prova foi restrita. Filtro sem par passa de saída 0 a saída 2. Um teste que o `-k` não pede e que antes rodava pelo `load_tests` montado à mão deixa de rodar; é a restrição declarada, não um controle mais fraco.

- ci: 0b0fc9933736bdd9684e04f4ab843a43a017a508 verde

## A1 e A2

| Achado da 1ª rodada | Situação | Evidência no head |
|---|---|---|
| A1 (bloqueante): `load_tests` que monta a suíte à mão ignorava o `-k` | fechado | `-k nada` sai 2 (`H,B`); `-k test_passava` sai 1 e roda só ele; `-k test_prova` sai 0 e roda só ele; teste que só existe no HEAD sai 2 (`B`) |
| A2 (recomendado): filtro repetido sem par não era apontado | fechado | `-k test_prova -k test_regresao` sai 2 e diz `filtro sem par: -k 'test_regresao' ... em H,B`; par só no HEAD ao lado de outro sai 2 (`B`) |

Módulos reais com `load_tests`, só a carga, com um texto que não existe: os 4 citados na 1ª rodada (5, 7, 32 e 1 testes) e mais 2 (240 e 43) ficam com 0 testes, e o filtro sai como sem par.

## Critério e sondas
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Suíte montada à mão: casa, não casa, casa só numa ponta | sonda | zero e uma ponta | passou: 0 ou 1 quando casa, 2 quando não casa |
| Dois módulos, filtro casa num só | sonda | módulo sem par | passou: saída 2 |
| Não carrega nas duas cópias | sonda | falha de carga não some | passou: saída 1, com `-k nada` |
| Não carrega só na base, filtro casa | sonda | API ausente | passou: saída 0 |
| Não carrega só na base, filtro errado | sonda | sem par no HEAD | passou: saída 2, também ao lado de um que casa |
| Um módulo não carrega e o outro não casa | sonda | dois motivos juntos | passou: saída 2 |
| `load_tests` que levanta erro | sonda | falha de carga | passou: saída 1 |

Nenhuma sonda deixou sobra no `TMPDIR`; todas em pasta descartável.

## Execução
**Testes** (`tests.test_forge_testes_vermelho_k` e `tests.test_forge_testes_vermelho_teste`): 22 testes, OK. A suíte é a do CI.

**Vermelho antes do verde**, contra o head da 1ª rodada do delta:

```
vermelho: base=add95f89c03f head=0b0fc9933736 módulos=test_forge_testes_vermelho_k (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v052-testes-vermelho-k.md
test_filtro_que_so_casa_no_head_nao_vira_prova · H=ok · B=falha · prova (asserção)
test_filtro_sem_par_ao_lado_de_outro_que_casa_e_apontado · H=ok · B=falha · prova (asserção)
test_filtro_vale_na_suite_montada_a_mao · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=14; prova (asserção)=3
```

(Linhas dos testes sem o prefixo do módulo e sem as 14 que passam na base.) Os testes novos de falha de carga e de módulo sem registro guardam o código novo e passam na base; quem os prova são os mutantes declarados.

**Mutantes.** `forge-mutante --cobertura --base 7f7d223d31c1` lista como cobertas as linhas de guarda mudadas em `bin/forge-testes`. A rodada é a do CI: os três jobs de mutação (as três specs do diff) passaram no head.

**CI.** `gh pr checks 1969` no head: concluídos e verdes; pendente só o `bateria (espera parecer)`, e os pulados são os do push na develop e o informativo.

## Histórico: 1ª rodada (commit ebd3c79174c55be29758eba80c1c7d72afef1fbb, reprovado, escopo completo)
Parecer daquela rodada, com 1 bug médio e 1 baixo; o texto inteiro está no histórico do git deste arquivo.

- A1, bloqueante, `bin/forge-testes`: módulo com `load_tests` que monta a suíte à mão ignorava o `-k`; `-k nada` saía 0 com "prova" e a saída dizia "restrita ao filtro". Fechado nesta rodada.
- A2, recomendado, `bin/forge-testes`: com `-k` repetido, um filtro sem par saía 0 sem aviso. Fechado nesta rodada.
- Passaram então: filtro que casa nas duas cópias, casa só numa ponta, não casa; `--modulos` de uma classe; recusa sem `--modulos`; sem `-k` nada muda. Acessibilidade e permissões: n/a (linha de comando).
- Limite registrado, sem achado: teste que depende do preparo de outro pode virar "prova" sozinho com `-k`; `--modulos M.Classe.teste`, que já existia, faz o mesmo.
- Vermelho antes do verde daquela rodada: 9 provas por asserção e 2 de compatibilidade que passam na base.
