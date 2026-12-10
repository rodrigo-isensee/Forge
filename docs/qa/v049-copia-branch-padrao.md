---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-branch-padrao
commit: 0b0694ab4eda0a640b7267c5c97c9757a886e6f2
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049 cópia na branch padrão (cartão F1, I-276)

- ci: 0b0694ab4eda0a640b7267c5c97c9757a886e6f2 verde

CI do head lido por `gh pr checks` do PR 1313: todos os checks concluídos e verdes (suíte 10 partes, pareceres, passos, instalação, teto de pulados, catraca); só `bateria (espera parecer)` pendente, o esperado antes do parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `clone --branch <b>`, com `<b>` já no clone e no commit do ponto: fica nela, sai 0 | `test_branch_padrao_do_clone_segue_nela_no_head_remoto` | branch igual à padrão da origem | passou; vermelho na base |
| a cópia que fica não guarda upstream; o `.git/config` da origem não muda | `test_branch_padrao_fica_sem_upstream` | upstream herdado do clone | passou; vermelho na base |
| `<b>` em outro commit: sai 1, diz que diverge, sem culpar o ponto, apaga a cópia | `test_branch_que_diverge_do_head_remoto_falha_sem_culpar_o_ponto` | branch que andou entre o clone e o switch | passou; vermelho na base |
| switch para a branch existente falha: sai 1 e apaga a cópia | `test_switch_para_a_branch_que_ja_existe_falha_com_1` | falha do git | passou; vermelho na base |
| tirar o upstream falha: sai 1, sem linha "criei" | `test_upstream_que_nao_sai_falha_com_1` | falha do git | passou; vermelho na base |
| branch nova segue o caminho de sempre | `test_branch_nova_segue_o_caminho_de_sempre` | regressão do caminho antigo | passou (verde também na base, por desenho) |
| as outras falhas seguem apagando a cópia | `Cria.test_switch_que_falha_apaga_a_copia` (agora `develop/x`), `test_clone_com_base_que_nao_existe_falha_com_1` | switch que falha, base inexistente | passou |

## Cenários e resultado real
- `bin/forge-testes tests/test_forge_copia_branch_padrao.py`: 6 testes, OK. `bin/forge-testes tests/test_forge_copia.py`: 144 testes, OK (FORGE_SUITE_PROCS=1).
- Vermelho antes do verde, `bin/forge-testes --vermelho 436483d2f3c8f34708bebe11d472350b9a1582df --modulos test_forge_copia_branch_padrao`, saída 0:
  `vermelho: base=436483d2f3c8 head=0b0694ab4eda módulos=test_forge_copia_branch_padrao (restrito por --modulos)`; `contagem: não prova (passa na base)=1; prova (asserção)=5`.
  O que passa na base é o teste de regressão da branch nova.
- Mutantes: `bin/forge-mutante tests/mutantes/v049-copia-branch-padrao.json`, saída 0, os 7 mutantes morreram (guardas `bin/forge-copia:794`, `:215`, `:217`, `:219` duas vezes, `:797`, `:798`). Reancorados, cada um numa chamada: o da spec `v048-forge-copia-origem-3.json` morreu em `bin/forge-copia:797`; o da spec `v0481-copia-base.json` morreu em `bin/forge-copia:797`.
- `bin/forge-mutante --cobertura --base 436483d2f3c8f34708bebe11d472350b9a1582df`: toda condição mudada de `bin/forge-copia` (linhas 215, 217, 219, 794, 797, 798) tem mutante declarado; `--conferir`: "o trecho de cada spec do diff está no lugar".
- Confere do brief: (a) a cópia que fica nunca segue branch de outro commit (comparação de `refs/heads/<b>` com o ponto antes do switch; teste de divergência) nem guarda upstream; (b) todo caminho de falha novo (diverge, switch, upstream) cai em `rmtree` e sai 1, sem cópia pela metade, cada um com teste; (c) os 4 ataques do lote F1 (branch padrão, upstream, divergência, branch nova) têm teste. `--d2` não passa pelo caminho novo (`a.branch` vazio).
- Mapa do `bin/forge-testes` inclui o módulo novo para `bin/forge-copia`. Arquivo de controle sem afrouxamento declarado.
- Acessibilidade e E2E: não se aplicam (CLI interna).
