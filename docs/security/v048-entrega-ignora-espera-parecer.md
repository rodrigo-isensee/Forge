---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-ignora-espera-parecer
commit: b4e23a20b1a058d7c6a937a700c4515271032f3f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 (E14.878, PR 1076, 1ª rodada)

Escopo: só o diff contra a develop (`e83f6403...b4e23a20`): `bin/forge-check` (FORA_DA_ENTREGA e a chamada da `prova_do_ci`), o teste novo em `tests/test_forge_pronto.py`, dois arquivos de mutante e o fragmento de changelog.

ci: `gh pr checks 1076` no head b4e23a20: todos os jobs do CI em pass (passos, verificações longas, teto de pulados, suíte 3.12 partes 1 a 5, instalação 3.14, árvore já provada, pareceres, catraca conferência); pendentes só os status `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo.

## Gatilhos
Gatilhos: controle do Forge (conferência de entrega pelo CI, G3-ENTREGA-PELO-CI)

## Achados

## Sondas

## Detalhe dos achados
Pergunta do brief: algum caminho deixa juntar sem os checks? Não.

- **Merge intocado.** O FORA_DA_ENTREGA (`bin/forge-check:11214`) só chega à `prova_do_ci` (`bin/forge-check:11236`), cujo único chamador é a conferência da entrega (`bin/forge-check:11408`). Os portões de merge, `checks_do_head` (`bin/forge-check:1655`) e `ci_verde_no_head` (`bin/forge-check:1695`), chamam `checks_ruins` sem `fora`: o status pendente `bateria (espera parecer)` e o check exigido `bateria` seguem barrando, além da proteção de branch do GitHub, que o diff não toca.
- **O nome casa também o job do CI.** O filtro de `checks_ruins` (`bin/forge-check:1674`) é só pelo nome, então tira da entrega tanto o status de commit (espera.yml) quanto o job do agregador renomeado. Sem perda de sinal: esse nome só existe com todos os needs em success (`.github/workflows/ci.yml:721`), o agregador de nome `bateria` já estava fora, e os needs que ele junta seguem exigidos um a um pelo JOBS_DO_AGREGADOR (`bin/forge-check:11209`); `bateria (pareceres)` já ficava fora por desenho.
- **Renomear um job no PR para esconder vermelho na entrega.** Quem edita o workflow no PR já podia dar a um job os nomes `bateria`, `catraca` ou `bateria (pareceres)`; o nome novo não abre vetor diferente, o efeito fica na entrega (o merge segue exigindo todos os checks) e mexer em workflow é gatilho próprio de revisão. Não é achado.
- **Testes.** `test_status_de_espera_do_parecer_pendente_nao_barra_a_entrega` prova os dois lados (entrega cumpre; `checks_ruins` sem `fora` lista o pendente); os mutantes M1 e M2 guardam a lista e a chamada. Rodei `python3 -m unittest tests.test_forge_pronto.ProvaDoCi`: 10 testes, OK. A suíte inteira vale pelo CI acima.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática do diff e leitura dos portões de merge; nenhuma ferramenta de varredura (segredos, workflows, análise estática) está no PATH desta estação, lacuna registrada; o diff não traz segredo nem toca workflow.
