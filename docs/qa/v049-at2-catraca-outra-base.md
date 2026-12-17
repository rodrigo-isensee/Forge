---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-at2-catraca-outra-base
commit: b4631c85fde0f7dcd43fe0f5e806835257257492
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-17
---
# QA: v049-at2-catraca-outra-base (E1.2645, PR 1573)

CI do head `b4631c85` (lido em `gh pr checks 1573`): suíte 1/10 a 10/10, teto de pulados, instalação, `mutação (specs do diff)` da spec deste pedido, `catraca` e `catraca (conferência)` verdes; só `bateria (espera parecer)` pendente. O parecer reprova por um defeito de requisito: o CA2 do cartão (o 2.º PR de outra base no mesmo sha) segue aberto na plataforma real, e os testes passam porque o falso de `gh` não modela o campo que o filtro lê. Por isso não há linha `ci:` de aprovado.

## Achados
- A1 (bloqueante) bin/forge-fechar:1278 · `.pull_requests[]` da rodada traz os PRs ABERTOS do mesmo head, não o que a disparou: a rodada do 2.º PR (base z) lista também o PR A (base develop) e passa no `any(...)`. CA2 aberto; reproduzido na API, sem sonda de merge. Recusar se outro PR, em qualquer estado, tem este sha.
- A2 (bloqueante) tests/test_fechar.py:133 · o falso devolve `suites` sem modelar o `pull_requests[]` (abertos do head); o teste do CA2 (`test_fechar_checks_do_head.py:150`) assume que a rodada de B não lista A. Teste verde com o requisito aberto: acrescentar o caso (rodada de outra base que lista A) e mutante da leitura nova.
- A3 (recomendado) bin/forge-fechar:1946 · o passo P6 (promoção) chama `checks_do_head_verdes` sem `prova`: o exigido ainda conta por nome, de qualquer rodada do sha. Fora do escopo do cartão; vale cartão próprio.
- A4 (recomendado) bin/forge-fechar:1277 · o `die` de pr_n e base inválidos não tem teste; só se alcança com pr_n vazio e o passo 3 já para nesse caso. Defesa redundante, falha fechada.

## Bug
- `docs/qa/bugs/` não ganha arquivo: o defeito é o A1 (severidade alta: o controle do merge da `develop` deixa passar o check de outra rodada, o caso para o qual o cartão existe), já descrito com passos e evidência acima e no parecer de segurança do mesmo head (S1). Dono sugerido: o autor do PR.

## Critério → teste → resultado
Sem especificação UX nesta entrega: os critérios são os do cartão AT2-CATRACA-OUTRA-BASE (RB2), numerados pelo teste.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA1: `bateria` verde de dispatch (suíte de fora, id maior) não cobre a do PR pendente | `FecharCheckDeOutraRodada.test_bateria_de_dispatch_verde_nao_cobre_a_do_pr_pendente` | id maior de outra suíte | passou; cai na base |
| CA2: catraca verde do mesmo sha vinda do 2.º PR (outra base, PR A aberto ou fechado) não vale | `test_catraca_verde_de_outro_pr_ou_base_no_mesmo_sha_nao_vale` | suíte alheia | passou só contra o falso; **reprovado na realidade** (A1, A2) |
| Vermelho da rodada do PR para, mesmo com verde de outra suíte mais novo | `test_vermelho_da_rodada_do_pr_para_mesmo_com_verde_de_outra_suite_mais_novo` | failure com verde mais novo | passou |
| Nenhuma rodada de PR provada (vazio, só suíte alheia) recusa os três | `test_sem_nenhuma_rodada_de_pr_provada_recusa_os_tres` | lista vazia | passou; cai na base |
| Leitura das rodadas que falha (HTTP 502) para sem merge | `test_leitura_das_rodadas_que_falha_para` | erro de API | passou; cai na base |
| A leitura pede evento, head, repositório, PR, base e só ci/catraca | `test_a_leitura_das_rodadas_pede_o_pr_a_base_e_o_evento` | filtro do jq | passou; cai na base |
| Caminho feliz e os testes antigos do passo 6 | `test_fechar`, `test_fechar_checks_do_head`, `test_forge_fechar` (CI) | regressão | passou |

## Cenários e resultado real
- Vermelho rodado por mim: `bin/forge-testes --vermelho 3137b49d494682a899d0184ea926c121f5ce405e --modulos test_fechar_checks_do_head`. Saída: `vermelho: base=3137b49d4946 head=b4631c85fde0 módulos=test_fechar_checks_do_head (restrito por --modulos)`; `contagem: não prova (passa na base)=11; prova (asserção)=6; prova (exceção)=1`. Os 6 testes novos provam; os 11 que passam na base são os antigos.
- Prova do A1 na API real (só leitura): `gh api 'repos/{owner}/{repo}/actions/runs?event=pull_request&per_page=30'` com o `pull_requests` de cada rodada. As rodadas do head aberto (PR 1573) trazem `1573:develop`; as de heads cujo PR já foi mesclado (`21dfe2c0`, `4951efe0`) trazem a lista vazia. O campo é recalculado na leitura e reflete os PRs abertos do head, o que confirma a sonda S1 da segurança e fecha a premissa que o falso de `gh` assume ao contrário.
- Cobertura: `bin/forge-mutante --cobertura --base 3137b49d494682a899d0184ea926c121f5ce405e` (base=3137b49d494682a899d0184ea926c121f5ce405e). Cobertas: 1278 (M4 a M7), 1289 (M1, M3), 2755 (M2); "texto sem mutante" em 1272, 1274 e 1292, efeitos já produzidos pelos M1 e M3. A leitura nova que o A1 pede ainda não tem mutante.
- Mutação local: `bin/forge-mutante tests/mutantes/v049-at2-catraca-outra-base.json` não rodou (semáforo da máquina recusou: load1/nproc 1.00 acima do teto 0.75; nada executado, nem verde nem vermelho). O check do CI do mesmo head `mutação (specs do diff)` passou em 1m30s; a lista M1 a M7 é do autor e não cobre o A1.
- Janela de carga: `cpu.pressure` não existe nesta máquina e não há E2E nem medida de velocidade no pedido (teste de script com `gh` falso, sem dependência de tempo).
- PA-7: AR-1 (lista de mutantes incompleta) conferido: sem linha de guarda sem mutante no diff entregue. AR-2: a leitura que falha tem teste; o `die` do A4 é inalcançável.
- Head remoto andou para c6493e24 só com o parecer de segurança em docs/security/; o `commit:` fica no Revisar-sha b4631c85.
