---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-versao-nova-deny-write
commit: cf3f1f00553b7751d8551fe76b25a023bdfbe604
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-21
---
# QA: v049 versão nova forjada derruba a guarda VD-3 (PR 1631, PR-0a, só aperta)

- ci: cf3f1f00553b7751d8551fe76b25a023bdfbe604 verde
`gh pr checks 1631` no head cf3f1f00 (confere com `gh pr view`): suíte 3.12 partes 1 a 10, mutação das specs do diff (`tests/mutantes/v049-versao-nova-deny-write.json`), instalação, teto de pulados, catraca e conferência: pass; só `bateria (espera parecer)` pendente, que espera este parecer.

afrouxamento real: não. O diff só acrescenta dois caminhos ao `denyWrite` (por patch versionado, que o dono aplica) e cria dois arquivos de controle a mais no `forge-init` e no `doutor`, sem regravar o que existe.

## Critério → teste → resultado
Sem especificação de UX (correção de controle). Obrigações do cartão VERSAO-NOVA-FORJADA-DERRUBA-VD3 (sondas S2 e S4 da lista v049-versao-patch-v2).

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O modelo, com o patch, nega `versao-nova` e `abertura` e mantém os 4 caminhos anteriores | `Estrutura.test_modelo_com_o_patch_nega_a_prova_da_guarda_de_versao` | patch que não aplica ou que perde caminho | passou; vermelho na base (asserção) |
| S2 (grava `defasado: false`) e S4 (`echo >`, caminho montado em tempo de execução, `rm` e recria, `mv` por cima) recusados no bubblewrap, com o arquivo intacto; o doutor (fora do sandbox) troca o arquivo e o comando seguinte lê o novo | `SandboxNegaEscrita.test_modelo_de_projeto_recusa_find_tar_e_chmod_e_o_hook_grava` (subTests de S2 e S4) | rc 0 do atacante; hook que não grava | CI: passou (o teto de pulados está verde). Local: pulado (bwrap sem namespace), não vale como aprovado aqui |
| O doutor cria `versao-nova` (`{}`) e `abertura` (`null`) que faltam e não regrava o que existe | `ControleVazio.test_inicio_de_sessao_cria_os_arquivos_de_controle_que_faltam_e_nao_regrava_os_que_existem` | ausente (runtime cria 0444 vazio); existente | passou; vermelho na base (exceção) |
| O `forge-init` cria os dois que faltam | `ControleVazio.test_forge_init_cria_os_arquivos_de_controle_antes_da_primeira_sessao` | ausente | passou; vermelho na base (exceção) |
| O `forge-init` não regrava a prova existente | `ControleVazio.test_forge_init_nao_regrava_a_prova_da_guarda_de_versao_que_existe` | existente (subTest por arquivo) | passou; pega M3 e M4 |
| O MAPA roda `test_sandbox_controle` ao mudar o patch novo | linha do MAPA em `bin/forge-testes` | patch sem teste que o aplique | passou (lida no diff) |

## Cenários e resultado real
- Testes afetados no PC: `python3 -m unittest tests.test_sandbox_controle`: 16 testes, OK, skipped=2 (os dois de bubblewrap: `bwrap: Creating new namespace failed: Operation not permitted`). A prova dos dois pulados é o CI (suíte 3.12 verde, teto de pulados verde).
- Vermelho antes do verde (`bin/forge-testes --vermelho e21105d013b71202c366fe670874cb46f20ab7e2 --modulos test_sandbox_controle`): saída 0; `contagem: não prova (passa na base)=11; prova (asserção)=1; prova (exceção)=2; pulado=2`. Os 3 testes novos de regra provam (`test_modelo_com_o_patch_nega...`, `test_forge_init_cria...`, `test_inicio_de_sessao_cria...`); o de não regravar passa na base, mas é o que mata M3 e M4.
- Mutantes: `bin/forge-mutante` recusou por carga (`load1/nproc 1.00 no teto 0.75`, "Nada foi executado"). Mortos à mão, cada um numa troca aplicada e desfeita no arquivo, com o teste declarado: M1 rc 1 (errors=1), M2 rc 1 (errors=1), M3 rc 1 (failures=1), M4 rc 1 (failures=1), M5 rc 1 (errors=1). Árvore limpa depois. O CI rodou a spec do diff e passou.
- Cobertura dos mutantes (`bin/forge-mutante --cobertura --base e21105d0`): `coberta` em `bin/forge-init:245` (M3, M5) e `:246` (M4); a linha do `doutor` tem M1 e M2; o único "texto sem mutante" é o próprio `.patch`, que não é código.
- Janela de carga: `/sys/fs/cgroup/cpu.pressure` não existe (PSI desligado); `cpu.stat` com `usage_usec 47312511884`, sem leitura de throttled útil. Só os testes afetados rodaram, nenhuma rodada longa; a suíte foi lida do CI.
- Acessibilidade e E2E de navegador: não se aplicam (sem tela).

## Observação
O `.claude/settings.json` do modelo ainda não tem os dois caminhos: o teste aplica o patch em cópia temporária até o dono aplicá-lo, e passa a usar o arquivo em vigor quando ele os tiver (`deny_write_remendado`). Caminho previsto, sem achado.
