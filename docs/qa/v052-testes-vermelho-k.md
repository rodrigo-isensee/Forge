---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-testes-vermelho-k
commit: ebd3c79174c55be29758eba80c1c7d72afef1fbb
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 1
data: 2026-12-29
---
# QA: v052, prova do vermelho com filtro (PR 1969, E900.845)

afrouxamento real: não. Antes o `-k` com `--vermelho` era recusado; agora a rodada se declara restrita na saída e no registro, e a revisão de código não achou portão que leia o veredito. O defeito do A1 roda testes a mais, não a menos; o que ele quebra é a honestidade do texto da restrição.

- ci: ebd3c79174c55be29758eba80c1c7d72afef1fbb verde

## Achados
- A1 (bloqueante) bin/forge-testes:1250 · Módulo com `load_tests` que monta a suíte à mão ignora o `-k`: roda tudo, `-k nada` sai 0 com "prova" e a saída diz "restrita ao filtro". Quebra o "sem par sai 2". Há módulos assim em tests/.
- A2 (recomendado) bin/forge-testes:1452 · Com `-k` repetido, um filtro sem par não é apontado: sai 0 e a restrição cita os dois, mesmo que o filtro errado fosse o do teste que cai no HEAD. Mesmo achado do A1 da revisão de código.

## Sobre o A1

**Passos.** No repositório de brinquedo, `tests/test_a.py` tem `T.test_passava` (passa na base), `T.test_prova` (cai na base) e um `load_tests` que devolve `unittest.TestSuite(T(n) for n in T.__dict__ if n.startswith('test_'))`. Rodar `forge-testes --vermelho HEAD~1 --modulos test_a -k nada`.

**Esperado.** Saída 2, "o filtro não casa com teste nenhum".

**Obtido.**

```
... (restrito por --modulos e pelo filtro -k 'nada')
tests.test_a.T.test_prova · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=1; prova (asserção)=1
rodada restrita ao filtro -k 'nada': não vale como a prova inteira.
log: modo=vermelho-restrito modulos=test_a filtro='nada' saida=0
```

Com `-k test_passava` o resultado é o mesmo: saída 0, e a prova que sai é de um teste que o filtro não pediu.

**Alcance nos módulos reais.** Só a carga, sem rodar teste, com o carregador filtrado por um texto que não existe: `test_qa_doutor_034` carrega 5 testes, `test_qa_doutor_f8` 7, `test_qa_lote_l08` 32 e `test_qa_lote_l10` 1. O módulo de controle carrega 0.

**Limite do achado.** O `unittest -k` puro faz o mesmo com esses módulos. A diferença é que a ferramenta afirma a restrição e promete saída 2 sem par (ajuda do comando, fragmento de changelog e corpo do PR).

**Sugestão ao autor.** Filtrar a suíte já carregada pelo nome de cada teste, sem descartar as entradas de falha de carga, ou dar sem veredito quando rodar teste que não casa. Com teste que use `load_tests` montado à mão.

## Sobre o A2: engana quem lê?

Engana quem lê o código de saída e a última linha, que cita os dois filtros. Na sonda, `-k test_prova -k test_regresao` (digitado errado) saiu 0 com um teste no módulo que cai no HEAD. Em módulo fora do diff, os testes que não provam não são listados: só a `contagem` mostra quantos rodaram, e nada aponta o filtro que ficou sem par. Não devolve a entrega sozinho.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Filtro que casa nas duas cópias | sonda e `test_filtro_roda_so_o_que_casa...` | uma prova | passou: saída 0, modo `vermelho-restrito` |
| Casa só no HEAD ou só na base | sonda | uma ponta vazia | passou: saída 2, diz a ponta (B ou H) |
| Não casa em nenhuma | sonda | zero | passou: saída 2, `H,B` |
| `-k` repetido | sonda | um filtro sem par; um só numa ponta | sem par: saída 0 (A2); teste só no HEAD ao lado de outro: saída 2 |
| `--modulos` de uma classe | sonda | casa dentro; casa só fora | passou: 0 dentro, 2 fora |
| Sem `--modulos` | sonda | recusa | passou: saída 2, sem linha no registro, nenhuma cópia |
| Dois módulos, filtro casa num | sonda | módulo sem par | passou: saída 2 |
| Teste que já passava não vira prova pelo filtro | sonda | testes independentes | passou: saída 1. Ver os dois limites abaixo |
| "Restrita" é verdade para todo módulo | sonda com `load_tests` | suíte montada à mão | falhou (A1) |
| Sem `-k`, nada muda | `test_sem_filtro_...` (2) | compatibilidade | passou |
| Acessibilidade e permissões | n/a (linha de comando) | n/a | n/a |

**Limites da linha "já passava".** Primeiro, o do A1. Segundo, teste que depende do preparo de outro: passa na base com o módulo inteiro (saída 1) e vira "prova" sozinho com `-k` (saída 0). `--modulos M.Classe.teste`, que já existia, dá o mesmo resultado; não é achado.

## Cenários e resultado real

**Testes.** `python3 -B -m unittest tests.test_forge_testes_vermelho_k tests.test_forge_testes_vermelho_teste`: 16 testes, OK. A suíte e a mutação são as do CI: os check-runs do head, com as duas specs do diff, concluíram com sucesso.

**Vermelho antes do verde**, na cópia no head `8433222a0` (o revisado mais o parecer de review).

```
vermelho: base=7f7d223d31c1 head=8433222a0f70 módulos=test_forge_testes_vermelho_k (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v052-testes-vermelho-k.md, docs/reviews/v052-testes-vermelho-k.md
contagem: não prova (passa na base)=2; prova (asserção)=9
```

Os 2 que passam na base são os de compatibilidade sem `-k`, como se espera.

**Mutantes.** `forge-mutante --cobertura --base 7f7d223d31c1` lista como cobertas as linhas de guarda mudadas em `bin/forge-testes`, com um mutante por operando na condição com `and`. A rodada em si é a do CI.

**Sondas.** Em pasta descartável, com o registro de cada brinquedo dentro dele. Nenhuma deixou sobra no `TMPDIR`.

**Defeito.** Registrado só aqui: o brief limita a entrega a este arquivo.
