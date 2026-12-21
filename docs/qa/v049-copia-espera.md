---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-espera
commit: 5807fe2cfedfd059a218743635b31c1dea821e15
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-21
---
# QA: v049, PR 1639 (P1 das cópias leves, C6b)

Etapa E1.3202. Testado o diff `7f313813..5807fe2c` (`bin/forge-copia`, `tests/test_forge_copia_deps.py`, 6 specs de mutantes, fragmento do changelog) contra a seção 3 (linha P1) e a seção 4 (P1.x, P4.1, C7-cond-1) de `docs/kanban/desenho-copia-leve-2112.md` e os ataques P1.x de `docs/kanban/ataques-copia-leve-l6a-2112.md`. O head de trabalho (`533af762`) só soma pareceres sobre o `commit:`; `forge-check parecer delta` do review: nenhum arquivo do domínio mudou.

CI lido em `gh pr checks 1639` (head `533af762`, só pareceres sobre o `commit:`) e em `gh run list`: o run `CI` do `commit:` e o do head fecharam `success`; todo check concluído está verde, fora `bateria (pareceres)`, `bateria`, `catraca` e `bateria (espera parecer)` (pendente por falta de parecer); os `skipping` são de push na develop.

- ci: 5807fe2cfedfd059a218743635b31c1dea821e15 verde

## Provas à mão (só afetados)
- `python3 -m unittest tests.test_forge_copia_deps tests.test_forge_copia` no head: `Ran 208 tests ... OK`.
- Vermelho: `bin/forge-testes --vermelho 7f313813f --modulos test_forge_copia_deps` deu **sem veredito** (`sem registro em B`; `vermelho: base=7f313813fea9 head=533af7629946`), que não vale como vermelho. Refiz à mão numa cópia da base em `$TMPDIR` com o teste do head: `Ran 38 tests ... FAILED (failures=4, errors=6)`. Caem na base: `test_sem_modelo_a_propria_vai_a_espera_completa_antes_de_voltar`, `test_segunda_copia_da_chave_nao_cria_outra_espera`, `test_pasta_e_nome_do_lockfile_entram_na_chave`, `test_falha_da_espera_so_avisa_e_nao_deixa_metade` (falha); `test_registro_fora_do_esquema_nao_cria_espera`, `test_espera_sem_registro_nao_conta_e_o_nome_nao_vem_do_pid`, `test_disco_acima_do_limiar_ou_chave_com_modelo_nao_cria_espera`, `test_locais_no_texto_nao_toca_o_disco` (erro: função inexistente) e dois testes antigos ajustados (erro). `test_deps_espera_como_link_nao_e_seguida` passa na base (a base nunca cria a pasta): ele guarda a regressão contra seguir o atalho, e o mutante que tira o `SEM_LINK` do `os.open` da pasta das esperas o mata.
- Mutantes: `bin/forge-mutante` nas 6 specs (`v049-copia-espera`, `-2`, `-3`, `-4`, `v049-copia-deps-modelo-4`, `-5`), `--processos 3`: 39 mutantes (28 das specs de espera, 11 das de modelo), todos `morreu`, nenhum sobrevivente; cinco com `(erro)` sob o mutante e controle verde (guardas de `bin/forge-copia` nas linhas 534, 535, 598, 512 e 632), que mata. `bin/forge-mutante --cobertura --base 7f313813f`: toda linha de guarda do diff `coberta` (505, 534, 535, 553, 564 a 600, 631, 632, 644); as duas specs realinhadas listadas como `spec editada`.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| P1.1, P4.1: espera completa e nome `<chave>-<16 hex>` | `test_sem_modelo_a_propria_vai_a_espera_completa_antes_de_voltar` | registro por último, sem `.novo` | passou (vermelho na base) |
| P1.2, P1.3: morte antes do registro; pid igual | `test_espera_sem_registro_nao_conta_e_o_nome_nao_vem_do_pid` | espera sem registro não conta | passou (vermelho na base) |
| P1.4: `deps-espera` que é atalho | `test_deps_espera_como_link_nao_e_seguida` | alvo do atalho fica vazio | passou |
| P1.5: segunda cópia da chave | `test_segunda_copia_da_chave_nao_cria_outra_espera` | uma espera por chave; outra chave cria outra | passou (vermelho na base) |
| P1.5, P1.7: disco no limiar; chave com modelo | `test_disco_acima_do_limiar_ou_chave_com_modelo_nao_cria_espera` | limiar de disco, modelo existente | passou (vermelho na base) |
| P1.6, C7-cond-2: esquema do registro | `test_registro_fora_do_esquema_nao_cria_espera` | um caso por campo, versão com 5 dígitos, pasta `..` | passou (vermelho na base) |
| P1.7: falha da espera só avisa | `test_falha_da_espera_so_avisa_e_nao_deixa_metade` | sem reflink, clone morto, pasta ou espera trocada; stack sem `modelo` | passou (vermelho na base) |
| C7-cond-1: pasta e nome do lockfile na chave | `test_pasta_e_nome_do_lockfile_entram_na_chave` | subpasta; outro nome em `detecta` | passou (vermelho na base) |
| C7-cond-3: contagem só pelo texto | `test_locais_no_texto_nao_toca_o_disco` | caminho relativo sem `realpath` | passou (vermelho na base) |
| Specs realinhadas sem perder mutante vivo | specs `v049-copia-deps-modelo-4` e `-5` (guardas das linhas 504, 631, 632) | `de` apontando o código novo | passou (morreram) |
| Erro da espera: registro ou manifesto faltando | mutantes das linhas 568, 574 e 594 e `test_falha_da_espera_so_avisa_e_nao_deixa_metade` | espera sem `registro.json` nunca conta | passou |

## Parecer
Aprovado no domínio do QA: o comportamento novo é provado, as specs realinhadas matam e nenhum bug foi achado. CI do `commit:` verde (linha `- ci:` acima).

O A1 do review (duas cópias paralelas criam duas esperas) está aceito pelo P4.1 e fica fora do meu escopo.
