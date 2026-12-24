---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-esperar-estado-espera
commit: f0a7d68d29079bb9954791390ccaef4d23c8f4ad
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-24
---
# QA: v052-esperar-estado-espera (PR 1733, E900.39)

Aprovado. Nos PRs reais sondados o laço passa nos hooks, para na hora certa e a saída leva à ação da tabela. Afrouxamento real: não. A mudança é texto de skill e teste, sem tocar hook, workflow, ruleset nem ferramenta de conferência; os checks exigidos continuam barrando a junção no servidor.

O defeito baixo contado é o de `bateria` e `bateria (pareceres)` pendentes lidos como espera, já registrado no parecer de review e guardado; reproduzi o do `bateria` pela entrada do `awk` (saiu 3). Não o repito em Achados.

- ci: f0a7d68d29079bb9954791390ccaef4d23c8f4ad verde

## Achados
- A1 (recomendado) tests/test_esperar_estado.py:183 · Nenhum teste usa o resultado `cancel`: retirando-o do padrão do `awk`, check cancelado com o resto verde sai 0, e a suíte não tem caso que o pegue. O código atual sai 1. Acrescentar um caso com `cancel` em cada laço.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Só restam checks de parecer ou rótulo: o laço termina | `test_so_parecer_ou_rotulo_pendente_encerra_o_laco`, CT-01 | falha ao lado da espera | passou |
| Check pendente de verdade: o laço não termina | `test_check_pendente_de_verdade_segura_o_laco_mesmo_com_falha`, CT-03 e CT-04 | nome parecido com o de espera | passou |
| Lista só com a espera ainda é pendente | `test_so_a_espera_na_lista_ainda_e_pendente` | nenhum check concluído | passou |
| Tudo terminado sai com o resultado | `test_tudo_terminado_encerra_com_o_resultado`, CT-02 | falha | passou; cancelado só por sonda (A1) |
| A skill diz o prazo e o que fazer | `test_a_skill_diz_o_prazo_e_o_que_fazer_com_falha_e_pendente` | n/a | passou |

## Cenários e resultado real
Laço da receita, copiado da skill com só o número trocado, pela ferramenta Bash desta sessão (hooks ativos), em 24/12, somente leitura. Nenhuma chamada foi recusada.

| CT | PR e estado dos checks | Saída | Ação da tabela |
|---|---|---|---|
| CT-01 | 1735: pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)` | `fim=checks:3` | relatar a espera |
| CT-02 | 1734: `catraca` e uma parte da suíte com falha, `bateria` e a espera de rótulo pendentes | `fim=checks:1` | ler `gh pr checks` |
| CT-03 | 1732: `catraca (conferência)` pendente, o resto verde; passou durante a espera | `fim=checks:0` | testes verdes |
| CT-04 | 1733: suíte e mutação rodando | `fim=teto` | repetir |
| CT-05 | 1733, depois de terminar: só `bateria (espera parecer)` pendente | `fim=checks:3` | relatar a espera |

- **Para na hora certa?** Sim nos cinco. No 1733 o mesmo laço deu teto com a rodada em curso e `checks:3` quando só faltava o parecer.
- **A saída diz o que fazer?** Sim, pela tabela. A linha impressa traz só o `fim=`; no `teto`, saber se já há falha e quais são os pendentes pede um `gh pr checks` à parte.

## Provas locais
- `python3 -m unittest tests.test_esperar_estado`: `Ran 25 tests`, `OK`.
- `bin/forge-testes --vermelho 61f53d3f5ad8d9269700e706f278f47c0d7059e2 --modulos test_esperar_estado` (head cb5d726e2, que soma ao f0a7d68d2 só os pareceres):

```
LacoDoPr.test_a_skill_diz_o_prazo_e_o_que_fazer_com_falha_e_pendente · H=ok · B=falha · prova (asserção)
LacoDoPr.test_check_pendente_de_verdade_segura_o_laco_mesmo_com_falha · H=ok · B=falha · prova (asserção)
LacoDoPr.test_so_parecer_ou_rotulo_pendente_encerra_o_laco · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=22; prova (asserção)=3
```

- Mutantes: conferi a lista de `tests/mutantes/v052-esperar-estado-espera.json` contra o diff; a linha de decisão dos dois laços está coberta. A rodada é a do CI (`mutação (specs do diff)`, verde em f0a7d68d2); a tentativa local parou no semáforo de CPU sem executar nada.
- CI: os check-runs de f0a7d68d2 estão verdes; os demais são pulados de push na develop.
- `forge-check pr --previo`: não rodado, por ordem.
