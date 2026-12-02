---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-abrir-pr-rotulo-depois
commit: 28881621d58c9df9694e3929e8c4e48e3d169684
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048-abrir-pr-rotulo-depois (E14.1410, PR 1139)

Gatilhos: controle do Forge (bin/forge-abrir-pr, conferência local antes do PR), isenção de escopo pelo patch do dono.

Veredito: o desenho não afrouxa nada; reprovado só porque o CI do head está vermelho (PQ-3: aprova só com o CI do head todo verde).

## Achados
- A1 (bloqueante) tests/mutantes/v048-abrir-pr-arquivos.json:6 · CI vermelho no head (suíte parte 6/10): ConferirTodas acusa specs com `de` fora da fonte: v048-abrir-pr-arquivos.json M1 (:6) e M8 (:76), v048-abrir-pr-arquivos-2.json N3 (:26); o PR mudou essas linhas de bin/forge-abrir-pr sem realinhar as specs.

## Sondas
- S1 · gh pr checks 1139 (job 143572641987, test_forge_mutante.ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes) · espera: pass · obtido: fail, 3 specs com `de` ausente da fonte (M1, M8, N3)

## Detalhe dos achados
**A1.** Evidência: `tests/mutantes/v048-abrir-pr-arquivos.json:6` (`de`: `if brief is not None else []`), `:76` (`de`: `or n in derivados)]`), `tests/mutantes/v048-abrir-pr-arquivos-2.json:26` (`de`: `    if sem_selo:`); as três linhas sumiram de `bin/forge-abrir-pr` no commit 28881621 (o ramo do selo, hoje `bin/forge-abrir-pr:201-205`, e o filtro, hoje `:109`). Impacto de segurança: esses mutantes cobriam a guarda do selo do brief e o filtro de escopo; desalinhados, a cobertura por mutação dessas guardas deixa de valer até o realinhamento. Severidade: baixa (não há caminho de ataque, é cobertura perdida e CI vermelho). Correção mínima: realinhar `de`/`para` de M1, M8 e N3 às linhas novas (ou declará-las pendentes com motivo, se a guarda já está coberta pela spec nova), no mesmo commit. Esforço: P. Dono: o autor da branch (python-developer).

**O que foi conferido e está correto (sem achado):**
- Só a falta do rótulo vira aviso: `so_falta_o_rotulo` (`bin/forge-abrir-pr:65`) exige que toda linha fora do prefixo `catraca:` seja exatamente `msg_protegido(<arquivo>)` (`arquivo_da_violacao`, `tests/catraca.py:1207`, compara a mensagem reconstruída inteira). Saída vazia, só linhas `catraca:`, erro de git (`msg_falha_git`), R-CUSTO, linhas `rotulados:` ou de lista da main, ou qualquer outra regra junto fazem `all()` falhar ou a lista ficar vazia: segue falta (fail-closed). Nome de arquivo com quebra de linha não forja a linha: o fragmento anterior e o posterior não casam com a mensagem completa. Provas: `tests/test_forge_abrir_pr.py:474`, `:482`, `:491` (rodado localmente: 34 testes OK).
- O modo `pr-texto` não emite "mudança em", então nenhuma violação dele é rebaixada.
- A catraca do CI não muda (`tests/catraca.py` e workflows fora do diff): `tests/catraca.py:2619-2625` segue deixando o check em espera (pendente, nunca verde) até o rótulo do dono depois do último push; o PR abre sempre em rascunho.
- Patch do dono: `aplicados_pelo_dono` (`bin/forge-abrir-pr:95`) reusa `isencao_do_dono` do forge-check sem cópia, a mesma da entrega: commit do dono de um pai, na branch, citado por `DECISÃO DO DONO` com sha40 e caminho, entrega sem mexer em `docs/pedidos/`, caminho fora de `NUNCA_PATCH_DO_DONO`, e blob e modo do head iguais aos do commit do dono (conteúdo mudado depois não isenta). Git que falha não isenta (`linha[1]` verdadeiro). Provas: `tests/test_forge_abrir_pr.py:390` e `:428`. A isenção só afeta a falta `brief:` local; não toca a catraca nem a regra de protegidos.
- O pedido lido é o do selo (`pedido_do_brief` e `ler_pedido_do_selo`, com teto), só depois de o selo passar.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática do diff contra a base 351dd093, testes do módulo rodados localmente, log do job vermelho lido pela API; varredores de segredo e de workflow não estão no PATH deste ambiente (lacuna registrada; o diff não toca workflow nem segredo).
