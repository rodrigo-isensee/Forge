---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-git-sem-lazy-fetch
commit: 726b8f53721812d42bfbb25110d4a3ba5cd76734
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 git sem lazy fetch (E14.310)

- ci: 726b8f53721812d42bfbb25110d4a3ba5cd76734 verde

## Critério → teste → resultado
Obrigações do brief (o pedido não traz `CA-n` para esta etapa).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Git que ignora a variável: rc 1 com o que atualizar, antes dos passos seguintes | test_git_que_ignora_a_variavel_e_recusado_com_o_que_atualizar | para antes de "GitHub CLI" | passou |
| Git que respeita segue | test_git_que_respeita_a_variavel_segue | n/a | passou |
| Decide pelo comportamento, não pela versão (2.39.2 que respeita passa; 2.50.0 que ignora recusa) | test_a_conferencia_e_pelo_comportamento_nao_pela_versao | versão declarada x comportamento | passou |
| Erro ao montar a prova recusa (falha fechada) | test_clone_parcial_que_nao_sai_nao_conta_como_respeito | git quebrado | passou |
| Modos --container, --ferramentas, --verificar intactos | diff: a função só é chamada no preparo completo, após os `exit` dos modos | n/a | lido no diff |

## Cenários e resultado real
- Vermelho antes do verde (`bin/forge-testes --vermelho origin/develop --modulos test_preparar_estacao`): `vermelho: base=1bc336800b4f head=726b8f537218`; os 4 testes H=ok, B=falha, prova (asserção); `contagem: prova (asserção)=4`.
- Mutantes (`bin/forge-mutante tests/mutantes/v048-git-sem-lazy-fetch.json`, spec 15a6e238e46a): M1 morreu (514), M2 morreu (505), M3 morreu (558), M4 morreu (511); nenhum sobrevivente. Linhas de guarda do diff (resultado, ok inicial, chamada, variável ligada) têm um mutante cada. `--cobertura` diz `não coberto: scripts/preparar-estacao.sh` por ser shell (a spec manual cobre).
- Função rodada à mão com o git real da máquina (2.43.0): rc 0, respeita a variável.
- CI do head: todos verdes fora `bateria (pareceres)` e `bateria`, que esperam parecer (suítes 1 a 5 de 5, instalação, catraca, árvore já provada, teto de pulados).
