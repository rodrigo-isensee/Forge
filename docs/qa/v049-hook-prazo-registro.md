---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-hook-prazo-registro
commit: 1074daa118bf3555dbd197e2d2c035c6b73046af
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 hook-prazo-registro (E1.519, PR 1220)

Os testes novos provam o que dizem: os 4 que exercitam o trecho do dono caem na base e passam no head. O que reprova é a conferência de mutantes: duas guardas mudadas em `hooks/_comum.py` não têm mutante declarado (R-QA), e a catraca falhou por isso.

## Achados
- A1 (bloqueante) hooks/_comum.py:2759 · R-QA: a guarda `or (raiz_de_estado(declarada) if declarada else None)` mudou sem mutante declarado (`forge-mutante --cobertura` e a catraca listam). Declare em tests/mutantes/v049-hook-prazo-registro.json.
- A2 (bloqueante) hooks/_comum.py:2772 · R-QA: a guarda `if self.medir` mudou sem mutante declarado. Sugestão: trocar por `if False` e por `if not self.medir` (devem cair test_a_linha_do_prazo_vencido... e test_controle_dentro_do_prazo_nao_registra_nada).

## Critério → teste → resultado
Sem especificação UX (controle do hook); os critérios são os do PR: carga, núcleos, CPU e passo na linha do erros.log, e o registro na cópia do Forge sem `.forge/`.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Linha traz carga, núcleos, CPU e passo | test_a_linha_do_prazo_vencido_traz_carga_nucleos_cpu_e_passo | campo ausente ou valor fixo | passou |
| Valores são os da hora do vencimento | test_os_campos_sao_os_da_hora_do_vencimento_e_nao_valores_fixos | carga 8 sobre 4 núcleos, prazo 6 s | passou |
| Passo distingue onde o hook parou | test_o_passo_diz_onde_o_hook_parou | carga lenta × decisão lenta | passou |
| Registro na cópia do Forge sem estado | test_copia_do_forge_sem_estado_a_linha_existe | raiz só pela declarada | passou |
| Decisão não muda | test_controle_o_registro_novo_nao_muda_a_decisao | com e sem estado | passou |
| Dentro do prazo não registra | test_controle_dentro_do_prazo_nao_registra_nada | prazo 3 s, git de 2 s | passou |

## Cenários e resultado real
- Teste afetado no head: `LC_ALL=C.UTF-8 python3 -m unittest tests.test_pr_hook_prazo` · 36 testes, OK.
- Vermelho antes do verde (`bin/forge-testes --vermelho origin/develop --modulos test_pr_hook_prazo`, saída 0):
  `vermelho: base=181afe19ccf3 head=1074daa118bf módulos=test_pr_hook_prazo (restrito por --modulos)`
  `revertidos à base: changelog.d/v049-hook-prazo-registro.md, hooks/_comum.py`
  `contagem: não prova (passa na base)=32; prova (asserção)=4` (os 4 de RegistroDoPrazoVencido; os 2 controles passam nos dois, como declarado).
- Cobertura de mutante: `bin/forge-mutante --cobertura --base origin/develop` lista `hooks/_comum.py:2759` e `:2772` sem mutante. Mutantes não rodados nesta máquina (ordem do brief); a rodada fica para quando a spec existir.
- CI do PR 1220 no head: `bateria (pareceres)`, suíte 1 a 10 de 10, `teto de pulados`, `árvore já provada` verdes; `catraca (conferência)` e `catraca` falham por R-QA (A1, A2) e por R-CONFORMIDADE (mudança em `hooks/_comum.py` pede o rótulo `afrouxa-regra` do dono, decisão dele, ADR 0008). `bateria` espera o parecer.
- Bordas lidas no diff: `medida_da_maquina` devolve `?` na leitura que falha (sem exceção); a medida só entra no prazo vencido (`medir`), sem custo no caminho normal.

CI: não verde no head 1074daa1 (a catraca e a conferência dela falham pelos achados acima); por isso não há a linha de CI verde.
