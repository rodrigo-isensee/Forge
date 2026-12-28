---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-vd3-prova-na-maquina
commit: 3f6e503f1de9d5f3f95174c5e5f252ad3b5d9160
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: v049, prova de atraso gravada na máquina (E1.4297, PR 1907)

O doutor grava na máquina a prova da versão consultada, e o aviso ao usuário sai em todos os casos ensaiados. Nenhum defeito no que mudou.

- ci: 3f6e503f1de9d5f3f95174c5e5f252ad3b5d9160 verde
  (`gh pr checks 1907`: suíte 10/10, mutação das duas specs do diff, instalação, catraca e `bateria (pareceres)` verdes; pendente só `bateria (espera parecer)`; a cobertura e as checagens de push na develop aparecem como puladas.)

afrouxamento real: não. O diff só acrescenta uma gravação que ninguém lê ainda; o aviso, o registro do projeto e as regras de bloqueio ficam como antes. O custo novo é a espera limitada a 0,5 s pela trava da máquina.

## Critério → teste → resultado
| Critério (etapa) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Primeira gravação, com o aviso | `tests/test_vd3_prova_maquina.py` e ensaio | arquivo ausente, modo 0600 | passou |
| Atualização da mesma versão | teste e ensaio | entrada já existente | passou |
| Versão que fica em dia sai; a de outra versão fica | teste e ensaio | só a própria entrada | passou |
| Consulta que falhou, desligada, sem tag ou com endereço trocado não toca | teste | com e sem prova anterior | passou |
| Arquivo estragado não cala o aviso | ensaio | conteúdo inválido, grande demais ou tipo inesperado | passou |
| Trava presa não cala nem atrasa o aviso | teste e ensaio | prazo de 0,5 s | passou |
| Duas sessões juntas | teste | duas gravações simultâneas | passou |
| A pasta real da máquina não é tocada | vigia de acessos | `~/.forge/maquina` | passou |

## Resultado real
**Teste do diff** (`python3 -m unittest tests.test_vd3_prova_maquina`): `Ran 13 tests in 1.316s · OK`. A suíte e a mutação são as do CI.

**Vermelho antes do verde** (`bin/forge-testes --vermelho 6430cd18101d921b9ab09cd61565849a8c3fcd59 --modulos test_vd3_prova_maquina`), saída resumida, sem os nomes dos testes:

```
vermelho: base=6430cd18101d head=3f6e503f1de9 módulos=test_vd3_prova_maquina (restrito por --modulos)
revertidos à base: changelog.d/v049-vd3-prova-na-maquina.md, hooks/doutor.py
contagem: não prova (passa na base)=4; prova (API ausente)=1; prova (asserção)=8
```

Os 4 que passam na base são os casos em que nada deve ser gravado; na base não há gravação.

**Mutantes** (`bin/forge-mutante --cobertura --base 6430cd18101d921b9ab09cd61565849a8c3fcd59`): rc=0, as linhas de guarda mudadas em `hooks/doutor.py` (120, 125, 135, 136, 142, 143, 145) saem `coberta`. A morte deles vem dos dois checks `mutação (specs do diff)` verdes no CI.

**Ensaio em pasta descartável** (Stop real do doutor, com consulta trocada, `HOME`, projeto e pasta da máquina temporários):
- primeira gravação, atualização, segunda versão e saída da que ficou em dia: aviso e registro do projeto corretos, sem arquivo temporário sobrando;
- arquivo estragado com versão atrasada: aviso sai e a entrada é regravada; com a versão em dia, o arquivo fica como está;
- destino que não pode ser substituído: aviso sai e a falha vai ao `erros.log`;
- trava presa: aviso sai, nada é gravado, falha no `erros.log`; o Stop levou 0,73 a 0,80 s, contra 0,21 a 0,50 s nos casos sem trava. Solta a trava, a gravação volta;
- o `HOME` temporário terminou vazio.

**Pasta real:** o módulo rodou com um vigia de auditoria no processo do teste, com zero acessos a `~/.forge/maquina`; `versao-nova.json` não existe lá depois da rodada. Os processos filhos do teste recebem `HOME` e pasta da máquina temporários.

## Observação sem achado
A entrada de uma versão que deixou de ser usada na máquina permanece no arquivo: cada consulta só mexe na própria versão, como o desenho pede.
