---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-teste-rotulo-sem-relogio
commit: 44ec6c5d45cc12366951997a53eb6bd56410bfaf
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-24
---
# QA: PR 1703, a parada pelo rótulo se prova por contagem de leituras (v049 E1.3693)

1ª rodada, instância diferente do autor. Diff `66bf0d27..44ec6c5d`: um teste, uma spec de mutantes e um fragmento. O `bin/forge-fechar` não muda.

- ci: 44ec6c5d45cc12366951997a53eb6bd56410bfaf verde

Os check-runs do próprio `commit:` terminaram em `success` ou `skipped`, suíte 1/10 a 10/10 e mutação incluídas.

## Achados
- A1 (recomendado) changelog.d/v049-teste-rotulo-sem-relogio.md:2 · a frase "segue acusando a parada que só vem depois da espera" vale só se a espera reler os checks; um sono sem releitura passa. Mesmo ponto do review: um cartão só.

## Critério → teste → resultado
Sem especificação nem `CA-n`; as obrigações vêm do cartão e do corpo do PR.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Nenhuma asserção por relógio no arquivo | leitura do diff | n/a | passou |
| Passo 4: parada ausente é acusada | caso da catraca parada no rótulo (`EsperarRotulo`) | código 6 | passou |
| Passo 4: parada só depois do prazo é acusada | o mesmo | uma leitura dos checks | passou |
| P6: parada ausente é acusada | caso da catraca parada no rótulo (`PromoverEsperaRotulo`) | código 6 | passou |
| P6: parada só depois do prazo é acusada | o mesmo | uma leitura dos check-runs da marca | passou |
| Rótulo presente, conferência rodando ou catraca ausente não saem com 6 | os outros 4 casos | sem merge | passou |

## Cenários e resultado real

### Os quatro mutantes morrem no CI deste head? Sim
Job de mutação do run do próprio `44ec6c5d` (merge `3d64b7e2` sobre a base `66bf0d27`), saída sem os IDs:

```
base=66bf0d2740f241466198596926313ef2b2534621 rev=3d64b7e2ca47094c1f9bcd049399514686894ff9
morreu · bin/forge-fechar:2947   (sem a parada, passo 4)
morreu · bin/forge-fechar:2947   (parada só depois do prazo, passo 4)
morreu · bin/forge-fechar:1389   (sem a parada, P6)
morreu · bin/forge-fechar:1389   (parada só depois do prazo, P6)
```

O `bin/forge-mutante` recusou as duas tentativas locais (CPU estrangulada no cgroup; nada executado). Apliquei os quatro numa cópia de rascunho: os quatro morrem. Sem a parada, pelo código (1 no lugar de 6); com a parada atrasada, pela contagem (6 e 7 leituras no lugar de 1).

### A perda declarada é aceita? Sim
- Reproduzida: com um sono de 6 s antes da saída, sem reler, os casos do passo 4 e do P6 seguem verdes. O limite de 5 s a pegaria.
- A perda é um pouco mais larga que a frase do corpo do PR: vale para qualquer demora sem releitura, também antes da primeira leitura (por leitura do código, não reproduzi).
- O que se perde é a detecção de demora. O código 6, a linha `esperando rótulo <head>` e a ausência de merge seguem conferidos.
- Em troca, o teste fica mais estrito em outro ponto: a parada que só vem na segunda leitura é acusada (reproduzido nos dois passos, 2 leituras no lugar de 1). O limite antigo só a acusava se o total passasse de 5 s.
- No passo 4 e no P6, a saída pelo rótulo é avaliada antes do fim do prazo na mesma volta, e a contagem não depende da velocidade da máquina quando não há mutante.

### Há afrouxamento real? Não
Sai uma detecção de demora de um teste. Nenhuma regra, trava, invariante ou condição de merge muda, o `tests/config.json` não é tocado e a catraca passou sem rótulo.

### Execução local
- `python3 -m unittest tests.test_fechar_espera_rotulo_para`: `Ran 6 tests in 37.906s`, `OK`.
- Vermelho na base não se aplica: o código de produção não muda, então os 6 casos passam na base. A prova de que o teste acusa são os mutantes.

```
vermelho: base=66bf0d2740f2 head=4db72152a4ca módulos=test_fechar_espera_rotulo_para (restrito por --modulos)
contagem: não prova (passa na base)=6
nenhum teste prova a mudança.
```

### Risco residual
Os dois mutantes de parada atrasada dependem de a primeira leitura vir antes do prazo de 6 s. Em máquina muito lenta, um deles pode sobreviver e reprovar a mutação sem defeito no teste. Não ocorreu no CI nem na cópia local, sob carga.
