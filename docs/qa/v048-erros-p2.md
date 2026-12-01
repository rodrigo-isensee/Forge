---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-erros-p2
commit: a9e9a98c21b8caa900430eb78698f69e8374f66f
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 erros pela ferramenta, P2 (PR 1102, E14.1104, volta 1)

- ci: a9e9a98c21b8caa900430eb78698f69e8374f66f verde

Revalidação do delta `6832664e..a9e9a98c` (domínio do QA: `bin/forge_erros.py`, `tests/test_forge_erros.py`, specs de mutantes). Plano e tabela critério → teste da 1ª rodada (head `6832664e`) seguem válidos: 8 critérios, todos com teste; o delta só acrescenta obrigações dos achados do review (A1, A3) e da segurança (A1). Regra `R-QA`.

## Critério → teste → resultado (só o delta)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Review A1: ID em minúsculas ou com ligadura conta como usado (numeração casa como o `linha_movida`) | CartaoNoTopo.test_id_em_minusculas_ou_com_ligadura_conta_como_usado | casefold/ligadura; StopIteration | passou |
| Review A3: troca do quadro falha, histórico intacto; histórico falha depois da troca, o aviso nomeia o cartão | test_troca_que_falha_apaga_o_temporario_e_deixa_o_quadro (reforçado) e test_historico_que_falha_depois_da_troca_avisa_o_cartao_no_quadro | ordem quadro/histórico; atomicidade | passou |
| Segurança A1: marca em arquivo com NUL conta nas armadilhas | Armadilhas.test_marca_em_arquivo_binario_na_develop_conta | binário (`--text`) | passou |
| Segurança A1: marca em arquivo `-diff` ou com NUL não some do diff do conserto | ConsertoSemVermelho.test_marca_em_arquivo_binario_pelo_atributo_ou_pelo_nul_recusa | atributo do próprio PR; NUL | passou |
| Segurança A1: textconv do repositório não esconde a marca | ConsertoSemVermelho.test_textconv_do_repositorio_nao_esconde_a_marca | filtro externo | passou |

## Cenários e resultado real
- Unitários locais (head `a9e9a98c`): `python3 -m unittest tests.test_forge_erros tests.evals.test_erros_por_papel` → 66 testes, OK (3 expectedFailure do padrão da casa).
- Vermelho antes do verde (log `/root/.forge-contrib/wt/vermelho-v048-erros-p2-qa2.log`): `bin/forge-testes --vermelho 6832664e624870159f694ec48dae93de79d4346b --modulos test_forge_erros` → `vermelho: base=6832664e6248 head=a9e9a98c21b8 módulos=test_forge_erros`; `contagem: não prova (passa na base)=42; prova (asserção)=5; prova (exceção)=1`; saída 0, nenhum cai no HEAD. Provam: os 5 testes novos acima e o `test_troca_que_falha...` reforçado (H=ok, B=falha ou erro).
- Cobertura (log `cobertura-v048-erros-p2-qa2.log`): `bin/forge-mutante --cobertura --base origin/develop` → rc=0, nenhuma condição sem mutante declarado.
- Mutação (log `mutantes-v048-erros-p2-qa2.log`): `bin/forge-mutante` nas 6 specs `tests/mutantes/v048-erros-p2*.json` com `--processos 3 --base 6832664e624870159f694ec48dae93de79d4346b` → `base=6832664e… mb=6832664e… rev=a9e9a98c…`; 46 `morreu` (M1 a M46), 0 sobrevivente, 0 sem veredito, rc=0. Ajustados M5, M18 e M20 (trecho `de` atualizado ao diff) e novos M42 a M46 mortos (M42 por erro do teste, com controle verde).
- CI: `gh pr checks 1102` no head `a9e9a98c…` (runs 46672968024 e 46673159321, ambos com headSha igual ao Revisar-sha): suíte 1 a 10/10, python 3.14, instalação, passos, pareceres, verificações longas, teto de pulados e catraca verdes; só `bateria (espera parecer)` pendente, que espera este parecer. O head da branch avançou depois só com parecer de segurança (`e2133b58`, docs/security).

## Notas
- Sem bug aberto. Teste novo do QA: nenhum (o delta já cobre cada obrigação).
- `forge-check proximo --etapa E14.1104` recusa a etapa de 4 dígitos (defeito conhecido), sem efeito no parecer.
