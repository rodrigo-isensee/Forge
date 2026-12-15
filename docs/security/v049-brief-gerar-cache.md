---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-brief-gerar-cache
commit: 716518d67510e733939b43c55d45d0b7a8cd7736
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (BRIEF-GERAR-LENTO PR-B, PR 1491, revalidação E1.2216)

Gatilhos: controle do Forge (`bin/forge-check`, `brief gerar`, guarda K-166; `tests/catraca.py`, lista de protegidos).

- ci: 716518d67510e733939b43c55d45d0b7a8cd7736 verde
- CI do head (`gh pr checks 1491`, head 716518d6): suíte 10/10, bateria (pareceres, passos, verificações longas, suíte verde), instalação, mutação das duas specs do diff, teto de pulados e "catraca (conferência verde, falta rótulo)" verdes; o `catraca` vermelho e os pendentes "bateria (espera parecer)" e "catraca (espera rótulo)" são só o parecer e o rótulo do dono (log: "só há mudança em arquivo protegido e falta o rótulo do dono").
- rodado aqui: `tests.test_catraca.PoliticaDeConformidade.test_modulo_do_forge_check_e_protegido` e `tests.test_trilha_forge_check.PedidoIlegivelNoGerar` (2 OK) no head.

## Delta lido
`forge-check parecer delta docs/security/v049-brief-gerar-cache.md` (f2d326ee..716518d6): no domínio, `tests/catraca.py` (+1/-1) e `tests/test_catraca.py` (+7); fora, o teste do pedido ilegível, a spec de mutantes e o fragmento do changelog. `bin/forge-check` e `bin/forge_check_brief_cache.py` não mudaram na volta.

1. **Prefixo `bin/forge_check_` em `PROTEGIDOS`** (`tests/catraca.py:50`): o casamento é por `startswith` (`regra_protegidos`, `tests/catraca.py:1235`), então cobre o módulo do cache e qualquer `bin/forge_check_*` novo; o diff da catraca é `--no-renames`, então apagar ou renomear o módulo também pede o rótulo, e trocar o import exige mudar `bin/forge-check`, já protegido. A lista é monotônica (`MONOTONICAS`, `tests/catraca.py:1239`: vale a da base), então o acréscimo só aperta; no `dia_a_dia_sem_afrouxar` (`:1420`) o protegido segue pedindo o rótulo por si. Sem afrouxamento.
2. **Teste da proteção:** escreve `bin/forge_check_brief_cache.py` e espera a violação; a spec de mutantes do PR retira o prefixo e o teste o mata (mutação das specs do diff verde no CI).
3. **Pedido ilegível no gerar:** o `except (OSError, UnicodeDecodeError, PedidoFora)` do instantâneo do frescor agora tem teste (rc 2, mensagem, nada gravado) e mutante; falha fechada, sem brief gravado.

## Achados
- A1 (recomendado) bin/forge-check:11988 · não explorável: só um ator local com escrita no brief selado ou nas refs da cópia, sem ganho. Estado: aberto, fora desta volta, levado às ideias pelo Jarvis; código inalterado no delta.

## Sondas

## Detalhe dos achados
**A1.** Sem mudança desde a rodada anterior (detalhe e sonda no commit `d0795dd0`). Fica como recomendação aberta por `não explorável:` (`R-SEGURANCA`), sem bloquear.

**Cartão (fora do delta, não bloqueia):** o `bin/forge-check` carrega por `modulo_do_bin` outros módulos de `bin/` que não estão em `PROTEGIDOS` nem casam com o prefixo novo: `forge_comparar`, `forge_corrigidos`, `forge_decisor`, `forge_dono`, `forge_dora`, `forge_erros`, `forge_estado`, `forge_fontes`, `forge_medidas`, `forge_onde`, `forge_pronto`, `forge_provas`, `forge_run`, `forge_transcricao`, `forge_voltas`. Os que decidem veredito do `forge-check` (por exemplo `forge_dono`, `forge_voltas`, `forge_decisor`) mudam sem o rótulo do dono, só com os pareceres. Severidade: baixa (a mudança ainda passa por review, segurança e QA). Correção mínima: levantar quais deles decidem bloqueio e incluí-los em `PROTEGIDOS`, com teste como o desta volta. Esforço P. Dono: o dev da catraca, por pedido próprio.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: `forge-check parecer delta`, leitura do diff e os testes novos, sem rede além do CI. Varredor de segredos, SAST e auditoria de dependências ausentes no PATH (não instalados); o delta não toca dependência, workflow nem segredo.
