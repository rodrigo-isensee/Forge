---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-comando-curto-path
commit: d20c1f83eb170b9bfd9198102608cada592426c8
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049 · comando curto do forge-atualizar só com o atalho no PATH

- ci: d20c1f83eb170b9bfd9198102608cada592426c8 verde

## Critério → teste → resultado
Obrigação: E1.863 (o comando curto `forge <sub>` só com `~/.local/bin/forge` executável E `~/.local/bin` no PATH; fora disso, caminho completo e instrução do atalho).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| atalho executável fora do PATH dá o caminho completo | `ComandoCurto.test_atalho_executavel_fora_do_path_da_o_caminho_completo` | PATH sem a pasta | passou; cai na base 399f3d81 |
| atalho executável e pasta no PATH dá `forge <sub>` | `ComandoCurto.test_atalho_executavel_no_path_da_o_comando_curto` | caminho feliz | passou |
| entrada vazia, `.` ou relativa não conta | `ComandoCurto.test_entrada_vazia_ponto_ou_relativa_nao_conta` | PATH vazio, `:`, `.`, relativa, com cwd na própria pasta | passou; cai na base |
| atalho sem execução ou link quebrado | `ComandoCurto.test_atalho_sem_execucao_ou_link_quebrado_da_o_caminho_completo` | modo 0644, symlink para nada | passou |
| HOME com espaço e aspas | `ComandoCurto.test_home_com_espaco_e_aspas` | quoting do caminho completo | passou; cai na base |
| barra no fim e link para a pasta contam | `ComandoCurto.test_barra_no_fim_ou_link_para_a_pasta_conta` | caminho real | passou |
| guarda antiga realinhada | `ForaDoPath.test_com_o_atalho_a_recusa_da_o_comando_curto` | atalho sem a pasta no PATH | passou |

## Cenários e resultado real
- Diff lido contra a lista de obrigações: `bin/forge-atualizar` (nova `pasta_no_path` e a guarda de `comando_forge`), os dois JSON de mutantes e `tests/test_atualizar_tropecos.py`. Uma única linha de guarda mudada na função `comando_forge`, mais a condição de `pasta_no_path`; todas têm mutante declarado.
- `python3 -m unittest tests.test_atualizar_tropecos` na cópia do head: 17 testes, OK.
- Vermelho antes do verde: `bin/forge-testes --vermelho 399f3d81 --modulos test_atualizar_tropecos` abriu com `vermelho: base=399f3d816b58 head=d20c1f83eb17 módulos=test_atualizar_tropecos`; 3 testes provam (H=ok, B=falha): fora do PATH, entrada vazia/ponto/relativa e HOME com espaço e aspas. Os outros da classe passam na base por serem guardas de borda que a base já cumpria (sem regressão); a falha que a mudança conserta está nos três acima, que incluem o ataque 1 pedido no brief.
- Mutação: `bin/forge-mutante` recusou rodar (carga da máquina load1/nproc 1.00 acima do teto 0.75 e semáforo do sandbox indisponível; nada executado, sem veredito). Refiz à mão, numa cópia descartável, cada troca declarada (`de` para `para`) e rodei só os testes que o JSON aponta: os quatro mutantes de `v049-atualizar-comando-curto-path.json` (guarda sem o PATH; guarda sem o executável; `isabs` removido; comparação pelo texto em vez do caminho real) e o da guarda do `v048-atualizar-tropecos.json` morreram, nenhum sobreviveu. Evidência manual, não a saída da ferramenta; a rodada oficial fica para o CI ou para quando a carga baixar.
- Cobertura dos mutantes contra o diff: uma troca por condição mudada; sem achado de lista.
- Acessibilidade e permissões: n/a (script de terminal).
- `gh pr checks 1299` no head d20c1f83: todos os checks da bateria e da suíte (10 partes, python 3.12 e 3.14), catraca, instalação e teto de pulados verdes; só `bateria (espera parecer)` pendente, que espera este parecer.
