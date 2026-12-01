---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-erros-p2
commit: 6832664e624870159f694ec48dae93de79d4346b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 erros pela ferramenta, P2 (PR 1102, E14.1076)

- ci: 6832664e624870159f694ec48dae93de79d4346b verde

Plano nascido de `docs/arquitetura/erros-pela-ferramenta.md` (seções 4, 5 e 7): `ao_anotar`, `armadilhas`, `conserto_sem_vermelho` em `bin/forge_erros.py`. Escopo: só o diff contra a develop (13 arquivos). Regra `R-QA`.

## Critério → teste → resultado
| Critério (desenho) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| 1 anotação não cria cartão | CartaoNoTopo.test_uma_anotacao_nao_cria_cartao | limiar 2 (logo abaixo) | passou |
| 2 anotações criam `ERRO-<C>-1` no topo de "Pronto para fazer", sem texto do pedido | test_duas_anotacoes_criam_o_cartao_na_primeira_linha_sem_texto_do_pedido | limiar; topo da tabela; injeção | passou |
| 3ª não duplica | test_terceira_nao_duplica | cartão aberto | passou |
| Depois do conserto, mais 2 abrem o nº seguinte | test_depois_do_conserto_mais_duas_abrem_o_proximo_numero | zera contagem | passou |
| `outra`, sem classe, fora do catálogo não contam | test_outra_sem_classe_e_fora_do_catalogo_nao_contam | catálogo | passou |
| Quadro ou histórico simbólico, sem seção, trava, troca falha: nada grava | 4 testes de CartaoNoTopo | erros de E/S, atomicidade | passou |
| Armadilhas: 7 abertos mostram 5, sem Pronto/fechado/consertado na develop; git falho devolve [] | Armadilhas (2 testes) | teto 5; git falho; quadro ausente | passou |
| Conserto: sem marca passa; marca sem linha do QA recusa, com linha passa; cartão inexistente recusa; marca tirada não conta; git falho recusa | ConsertoSemVermelho (5 testes) | cabeçalho falso, merge-base | passou |

Fora do diff deste PR (P5/P6): exibição no hook e chamada no `cmd_pr`, sem teste aqui.

## Cenários e resultado real
- Unitários locais: `python3 -m unittest tests.test_forge_erros tests.evals.test_erros_por_papel` → 61 testes, OK (3 expectedFailure do padrão da casa).
- Vermelho antes do verde: `bin/forge-testes --vermelho origin/develop --modulos test_forge_erros` → `vermelho: base=df18e74d4170 head=6832664e6248 módulos=test_forge_erros`; os 17 testes novos `H=ok · B=erro · prova (API ausente)`; contagem `não prova (passa na base)=26; prova (API ausente)=17`; saída 0, nenhum cai no HEAD.
- Cobertura dos mutantes: `bin/forge-mutante --cobertura --base origin/develop` → 34 condições mudadas, todas com mutante declarado, nenhuma sem mutante.
- Mutação: `bin/forge-mutante tests/mutantes/v048-erros-p2.json … v048-erros-p2-6.json --processos 3` (6 specs, M1 a M41) → todos `morreu`, rc=0, nenhum sobrevivente, nenhum sem veredito.
- CI: `gh pr checks 1102` no head `6832664e…` (run 46663563483): suíte 1 a 10/10, python 3.14, instalação, verificações longas, passos, pareceres, teto de pulados e catraca verdes; só `bateria (espera parecer)` pendente, que espera este parecer.

## Notas
- Sem bug aberto. Teste novo do QA: nenhum (o diff já cobre cada obrigação).
