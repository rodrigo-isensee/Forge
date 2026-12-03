---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-mutante-trocas-lista
commit: 3809089f73d147b33321584ad098a1a1ab40c702
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-03
---
# Review: v048 (E14.1515, PR 1154, item E14.1506)

- ci: 3809089f73d147b33321584ad098a1a1ab40c702 verde

## Escopo lido
Diff `8adc3059..3809089f`: `bin/forge-mutante` (+23/-10, dentro do teto H1), teste em `tests/test_forge_mutante.py` (3 casos novos na classe `Cobertura`), spec nova `tests/mutantes/v048-mutante-trocas-lista.json` (8 mutantes) e o `de` atualizado nas specs antigas que apontavam para o texto que o diff mudou (`guarda-sem-mutante-4/5`, `v047-mutante-diagnostico*`), mais o fragmento `changelog.d/`.

## Parecer
Aprovado. O defeito do E14.1506 (o `m["de"].encode` em `por_que_nao_cobre` dava AttributeError no mutante de várias trocas e derrubava a catraca modo regras) está corrigido do jeito certo: a conferência foi para `por_que_a_troca_nao_cobre(de, para, ...)`, uma troca por vez, e `por_que_nao_cobre` e `casa` passam por `trocas(m)`, a mesma fonte que o resto do script já usa para a forma em lista (sem segunda leitura da spec). Regra de cobertura: cobre quando alguma troca cobre; o motivo é o da primeira troca que toca o nó, ou "" quando nenhuma toca. Isso preserva o comportamento da forma texto, que tem teste próprio (`test_forma_texto_segue_com_o_mesmo_motivo`).

Guardas do diff, um mutante por linha (classe C): a checagem do arquivo (M1, M6), "alguma e não todas" (M2), o `de` que não toca o nó (M4), o piso de 8 caracteres (M5), só a troca sem motivo cobre (M7), fachada pelo `ast` (M8) e o `return bool(cobrem)` (M9). Cada um aponta teste de comportamento do ramo de falha; nenhum teste lê o texto da fonte. O caminho da catraca (`analisar_com_textos` com a spec em lista, sem desdobrar) tem teste próprio (`test_analise_com_mutante_em_lista_sem_desdobrar_cobre_a_guarda`), que é o gatilho real do defeito. As specs antigas reapontadas mantêm a mesma guarda (MD8, MD10, MD19, M28, M29, M33), sem afrouxar.

Sonda de leitura (sem achado): com duas trocas que cobrem o nó, uma de fachada (`\nif x > 1000:` -> `\nif (x > 1000):`) e outra real, `casa` levanta ValueError. Recusar a troca de fachada é o comportamento da forma texto e não afrouxa nada. O caso só aparece com trocas sobrepostas, inventadas para a sonda.

Verificação: CI do head 3809089f verde em todos os checks concluídos (as 10 partes da suíte, `catraca (conferência)`, `bateria (passos)`, `bateria (verificações longas)`, instalação); só `bateria (espera parecer)` fica pendente, esperando os pareceres. Pela ordem do dono (trabalho leve), o mutante da spec e a classe `Cobertura` rodam só com carga < 4: li `/proc/loadavg` a cada 60 s por 20 min e a carga não baixou disso (40,0 no início, 11,4 no fim). **Não rodei** o mutante nem o teste local; vale o CI do head, que roda a suíte e a catraca de conferência.

Checklist: faz o que o E14.1506 pede, nem mais nem menos (1); segue a forma MUTANTE-VARIAS-TROCAS e `R-VERIFY` (2); funções pequenas, com docstring que diz o contrato (3); spec fora das duas formas cai em `trocas(m) == []` e não cobre (4); sem superfície de segurança (5); commits em Conventional Commits em português, código e fragmento separados (9).
