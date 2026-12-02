---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-abrir-pr-rotulo-depois
commit: 28881621d58c9df9694e3929e8c4e48e3d169684
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: v048 abrir PR sem exigir antes o rótulo (E14.1396, PR 1139)

CI do head: não verde. `gh pr checks` no head 28881621: `bateria` fail e `suíte (python 3.12, parte 6/10)` fail; o resto pass. A anotação do check-run da parte 6/10 traz a causa: `test_forge_mutante.ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes` com lista diferente de vazia. O log completo não foi lido (o blob de logs fica fora da rede permitida); a anotação basta e a falha foi reproduzida no local.

## Achados
- A1 (bloqueante) tests/mutantes/v048-abrir-pr-arquivos.json:6 · A mudança em bin/forge-abrir-pr deixou três mutantes de specs anteriores com o `de` fora da fonte: arquivos M1 e M8 (linha 76) e arquivos-2 N3 (linha 26). Reproduzido no local com a conferência de todas as specs; é o que derruba a parte 6/10 do CI. Alinhar no mesmo commit.

## Critério → teste → resultado
| Critério (brief) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Só a falta do rótulo abre em rascunho, com aviso | RotuloDepoisDoPr.test_so_o_rotulo_ausente_abre_em_rascunho_com_aviso | rótulo é a única violação | passou |
| Outra falta da catraca segue barrando | RotuloDepoisDoPr.test_outra_violacao_junto_do_protegido_barra_sem_gh; test_linha_de_aviso_da_catraca_nao_conta_como_violacao | violação mista; falha do git; saída sem violação listada | passou |
| Patch do dono isenta o arquivo só se ele não mudou depois | ArquivosDoBrief.test_arquivo_aplicado_pelo_dono_nao_acusa_e_mudado_depois_acusa | arquivo mudado após o commit do dono | passou |
| Git que falha na isenção não isenta | ForaDoBriefDireto.test_git_que_falha_na_isencao_do_dono_nao_isenta | falha fechada | passou |
| A catraca do CI segue exigindo o rótulo | sem mudança em `tests/catraca.py` nem no CI no diff (lido no diff) | n/a | passou |
| Suíte do repositório verde com a mudança | check `suíte (python 3.12, parte 6/10)` | specs de mutantes alinhadas à fonte | falhou (A1) |

## Cenários e resultado real
Nada afrouxa no que o diff altera: `so_falta_o_rotulo` exige que toda linha fora do prefixo `catraca:` seja "mudança em <arquivo>" (`arquivo_da_violacao`); uma só linha de outra regra, ou lista vazia, devolve `[]` e a falta segue. A isenção do patch do dono reusa o `isencao_do_dono` do `forge-check` e só vale com a linha de segunda posição falsa (arquivo igual no head).

Vermelho antes do verde (rodado por mim): `bin/forge-testes --vermelho 351dd093942f374b1f846b4b34a04a3931abe142 --modulos test_forge_abrir_pr`, saída com `prova (asserção)=2`, `prova (API ausente)=2`, `não prova (passa na base)=30` (herdados). Provas: `RotuloDepoisDoPr.test_so_o_rotulo_ausente_abre_em_rascunho_com_aviso` (H=ok, B=falha), `test_linha_de_aviso_da_catraca_nao_conta_como_violacao` e `ForaDoBriefDireto.test_git_que_falha_na_isencao_do_dono_nao_isenta` (H=ok, B=erro, API ausente).

Mutantes: `bin/forge-mutante tests/mutantes/v048-abrir-pr-rotulo-depois.json`: M1 a M7 todos `morreu` (bin/forge-abrir-pr:67, 68, 78, 99, 109, 201, 202). Sobrevivente: nenhum.

Conferência das specs: `bin/forge-mutante --conferir --todas` aponta `v048-abrir-pr-arquivos-2.json: N3` e `v048-abrir-pr-arquivos.json: M1` e `M8` (trecho aparece 0 vezes em bin/forge-abrir-pr).

Quem corrige: o autor (specs de mutantes). Reteste na volta: `forge-check parecer delta` e o módulo `test_forge_mutante`.
