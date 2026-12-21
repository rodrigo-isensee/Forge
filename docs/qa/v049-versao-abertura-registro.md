---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-versao-abertura-registro
commit: 68b51bd8d7e3c521269dfb37094b94ec6b7f7cc4
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-21
---
# QA: v049 registro de abertura no SessionStart (PR 1640, PR-1a, só aperta)

- ci: 68b51bd8d7e3c521269dfb37094b94ec6b7f7cc4 verde
`gh pr checks 1640` no head 68b51bd8: suíte 3.12 partes 1 a 10, bateria (pareceres, passos, python 3.14, verificações longas), instalação, teto de pulados, mutação das duas specs do diff, catraca e conferência: pass; só `bateria (espera parecer)` pendente, que espera este parecer.

afrouxamento real: não. O diff só acrescenta a gravação do registro `abertura` pelo doutor (SessionStart e Stop); nenhum leitor muda e nada deixa de bloquear.

## Critério → teste → resultado
Sem especificação de UX. Obrigações: cartão FORGE-VERSAO-NOVA-NAO-TRAVA-SESSAO, PR-1a, ataques V1.2 e V1.3 da lista v2 da segurança (`docs/security/ameacas/v049-versao-patch-v2.md`) e D3.

| Obrigação | Teste (`tests/test_doutor.py`) | Fronteira protegida | Resultado |
|---|---|---|---|
| Sessão nova grava os 4 campos; cache ausente grava `ultima_vista` null | `RegistroDeAbertura.test_sessao_nova_sem_cache_grava_abertura` | cache ausente, depois presente | passou |
| V1.2c: reescrito inteiro, sem herdar campo do antigo | `test_v1_2c_cache_ausente_regrava_inteiro_sem_herdar_o_antigo` | campo extra e `atras_desde` plantados | passou; vermelho na base (API ausente) |
| V1.3b: `atras_desde` uma vez só | `test_v1_3b_atras_desde_gravado_uma_vez_so` | três versões novas em três dias | passou |
| D3: relógio do sistema em UTC, `FORGE_HOJE` não conta | `test_d3_forge_hoje_nao_muda_em_nem_atras_desde` | 23:59:59 UTC, ambiente forjado | passou |
| Só marca com `ultima` acima da vista | `test_sem_versao_acima_da_vista_nao_marca` | igual, vista null, cache ausente | passou |
| V1.2d: Stop não grava sobre a abertura de outra sessão | `test_v1_2d_stop_nao_grava_sobre_a_abertura_de_outra_sessao` | `em` mudou entre leitura e gravação | passou |
| V1.2d: Stop não recria o registro apagado no meio | `test_v1_2d_stop_nao_recria_a_abertura_apagada_no_meio` | arquivo ausente na releitura | passou |
| V1.2d: leitura e gravação dentro da trava | `test_v1_2d_le_e_grava_dentro_da_trava` | SessionStart e Stop | passou |
| V1.2b: sem seguir link ao ler e ao gravar | `test_v1_2b_nao_segue_link_ao_ler_nem_ao_gravar` | link para arquivo comum | passou |
| Registro fora da forma (lista, null, vazio, maior que 4096 bytes) não é regravado pelo Stop | `test_registro_fora_da_forma_nao_e_regravado_pelo_stop` | 4096 mais 1, vazio, tipo errado | passou |
| V1.2e-b: falha ao gravar apaga o velho e vai ao `erros.log` | `test_v1_2e_b_falha_ao_regravar_apaga_o_registro_velho_e_vai_ao_log` | disco cheio | passou |
| V1.3e: todo `source` regrava, pelo hook real | `AberturaPeloHook.test_v1_3e_todo_source_regrava_sem_tolerancia` | startup, resume, compact, clear | passou; vermelho na base (exceção) |
| Controle vazio: `abertura` existe e é reescrita no SessionStart | `test_sandbox_controle.ControleVazio.test_inicio_de_sessao_cria_os_arquivos_de_controle_que_faltam_e_nao_regrava_os_que_existem` (ajustado) | existente e antigo | passou |

## Cenários e resultado real
- Afetados no PC: `python3 -m unittest tests.test_doutor.RegistroDeAbertura tests.test_doutor.AberturaPeloHook tests.test_sandbox_controle`: 28 testes, OK, skipped=2 (os de bubblewrap, que no PC não criam namespace; a prova deles é o CI, com teto de pulados verde).
- Vermelho antes do verde: `bin/forge-testes --vermelho 7c1ae84bbe291c7336ecc1bfc82e6422d63d309d --modulos test_doutor`: linha `vermelho: base=7c1ae84bbe29 head=68b51bd8d7e3 módulos=test_doutor`; `contagem: não prova (passa na base)=135; prova (API ausente)=11; prova (exceção)=1`. Os 12 provam, nenhum cai no head.
- Mutantes (`bin/forge-mutante` nas duas specs do diff, rev 68b51bd8d7e3): 16 de 16 morreram, rc=0, sem sobrevivente; os quatro com "(erro)" morreram por erro do teste declarado sob o mutante, que passa sem ele. A saída está no CI (`mutação (specs do diff)`, pass).
- Cobertura (`bin/forge-mutante --cobertura --base 7c1ae84bbe29`): toda condição mudada em `hooks/doutor.py` tem mutante declarado; nenhuma linha "sem mutante".
- Carga: o semáforo da máquina não grava no sandbox, e o `forge-mutante` registrou "load1/nproc 0.00 (teto 0.75)" com 13.3 GB livres e seguiu. Só afetados e mutantes rodaram; a suíte vem do CI.
- Acessibilidade e E2E de navegador: não se aplicam (hook sem tela).
- Observação sem achado: `ler_abertura` e `marcar_atras_desde` ainda não têm leitor fora do próprio Stop (o leitor é o PR-1e1), como o cartão manda.
