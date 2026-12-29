---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-simplifica-ci-modelos
commit: dfb5313b36b404669d1f9db24743f0092cdc1eff
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: PR 1925 (E900.596)

Aprovado, com um recomendado. Os modelos e o devops dizem a forma do CI no parecer, e os dois filtros do espera.yml são exercitados com o jq real.

afrouxamento real: não. O diff não toca workflow, `bin/`, hook nem configuração de portão; os testes só somam casos; os modelos somam uma forma que o `forge-check pr` já lia e uma restrição. No texto do devops, li o diff frase a frase: as frases encurtadas mantêm as regras, e a do comando local verde passa a dizer qual é ele, com a suíte inteira ainda exigida no CI.

- ci: dfb5313b36b404669d1f9db24743f0092cdc1eff verde

Lido em `gh pr checks 1925`: tudo concluído e verde, fora o agregador `bateria` (exibido como `bateria (suíte verde, falta parecer)`, pendente) e os jobs só de push, pulados.

## Achados
- A1 (recomendado) templates/projeto/docs/qa/_modelo.md:29 · "só acrescenta pareceres" é mais largo que o `forge-check`, que aceita o descendente só com diff em docs/reviews/, docs/qa/ e docs/security/ (docs/devops/ fica fora). Vale igual em reviews/_modelo.md:36.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Modelos trazem a forma do run cancelado e a nota do comentário | `test_forma_verde_via_e_comentario_que_nao_ressalva` | uma só forma por modelo, lida pela expressão do `forge-check` | passou; falha sem os modelos novos |
| Linha direta do CI segue única | `test_linha_do_ci_sozinha_e_comentario_na_linha_de_baixo` | exatamente uma | passou |
| Filtro dos jobs: só o job verde conta | `test_so_o_job_verde_conta` | falhou, cancelado, pulado, sem conclusão | passou; cai quando o filtro muda |
| Filtro do sinal: só o mais novo do próprio contexto | `test_so_o_sinal_mais_novo_do_proprio_contexto_conta` | lista vazia, outro contexto, ordem | passou; cai quando o filtro muda |
| Sem jq, nada passa em silêncio | `setUp` de `FiltrosComJqReal` | jq ausente | falha com mensagem |
| Linha do devops | `bin/forge-testes --listar .github/workflows/espera.yml` | n/a | a lista traz os testes do espera.yml e do workflow de CI |

O pronto das stacks, citado na etapa do autor, foi adiado para PR próprio pelo brief dele (I-157); não faz parte desta entrega.

## Cenários e resultado real
Os dois módulos pedidos, nesta máquina: `Ran 29 tests in 3.590s`, `OK`.

Prova dos filtros, repetida numa cópia descartável de `tests/` e `.github/`, com uma troca por vez no espera.yml. Controle: verde. Cada troca abaixo derrubou a classe `FiltrosComJqReal`:

- jobs: sem o select da conclusão; tudo menos `failure`; qualquer conclusão não nula; campo errado na saída.
- sinal: sem o filtro de contexto; o mais antigo no lugar do mais novo; corte antes de filtrar; campo errado na saída.
- ambiente: contexto sem `export` no ramo do CI e no da Catraca.

Sem jq (simulado, com a busca do binário devolvendo nada): `rc 1`, `FAILED (failures=2)`, `AssertionError: unexpectedly None : jq ausente: o ubuntu do CI traz; instale-o para rodar este teste`. O teste não pula: falha, aqui e no CI. Aqui há `/usr/bin/jq`. No CI, as dez partes da suíte saíram verdes; como o teste falha sem jq, o verde indica que o jq estava lá (log de job não lido). É a mesma regra de `test_pareceres_recalcula.py` e `test_pareceres_recalcula_jq.py`.

Vermelho antes do verde (`bin/forge-testes --vermelho e1f7809d9d24a7a6d1479ca8fee28b936e2d2735 --modulos test_modelos_parecer_avisos_2,test_espera_amarela`):

```
vermelho: base=e1f7809d9d24 head=dfb5313b36b4 módulos=test_modelos_parecer_avisos_2,test_espera_amarela (restrito por --modulos)
revertidos à base: agents/devops-engineer.md, changelog.d/v052-simplifica-ci-modelos.md, templates/projeto/docs/qa/_modelo.md, templates/projeto/docs/reviews/_modelo.md
tests.test_modelos_parecer_avisos_2.ModelosLinhaDoCI.test_forma_verde_via_e_comentario_que_nao_ressalva · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=28; prova (asserção)=1
```

Os testes dos filtros passam na base porque o espera.yml não mudou; a prova deles é a troca no filtro, acima.

Mutação declarada (`tests/mutantes/v052-simplifica-ci-modelos.json`): não rodada aqui, por ordem do brief; o check `mutação (specs do diff)` dessa spec saiu verde neste head. O diff não muda linha de guarda em produção.

Não coberto: o `gh` usa um jq próprio, e o teste usa o do sistema.
