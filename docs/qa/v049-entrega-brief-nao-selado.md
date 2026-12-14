---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-brief-nao-selado
commit: 74b9a6261e1fcc979f2c89199147459e6bd50761
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: v049 (brief sem selo no `entrega --brief`, PR 1434)

Etapa E1.1877, head 74b9a626, base de integração `develop` (merge-base a38a4377). Primeira rodada. Depois do head só entraram os commits de parecer (review 9b3ea14c e segurança 31bed092: dois arquivos em docs/); nenhum código novo.

- ci: 74b9a6261e1fcc979f2c89199147459e6bd50761 verde

Contagem por severidade: 0 críticos, 0 altos, 0 médios, 0 baixos.

## Achados
- A1 (recomendado) tests/mutantes/v049-entrega-brief-nao-selado.json:1 · `bin/forge-mutante` sem veredito neste ambiente (NS1 e NS2 declarados e cobertos pela `--cobertura`, mas não rodados); rode no CI ou fora do sandbox antes de fechar.

## Critério → teste → resultado
O pedido não traz `CA-n`; a obrigação é a regra X3 (E1.1775): brief fora dos selos do `## Histórico` reprova e sai da união.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| brief sem selo reprova | `test_x3_brief_forjado_sem_selo_reprova` | selo ausente | passou (vermelho na base) |
| forjado ao lado de selado não entra na união | `test_x3_forjado_ao_lado_do_selado_reprova_e_nao_entra_na_uniao` | união de 2 | passou (vermelho na base) |
| brief selado e depois editado reprova | `test_x3_brief_selado_e_depois_editado_reprova` | sha256 diferente do selo | passou (vermelho na base) |
| sonda do brief sem selo não é conferida | `test_x3_sonda_do_brief_nao_selado_fica_de_fora` | `sondas_no_corpus` | passou (vermelho na base) |
| controle: sonda de brief selado segue conferida | `test_sonda_do_brief_selado_segue_conferida` | n/a | passou |
| controle: brief selado de outra Branch segue reprovando | `test_nao_regressao_brief_de_outra_entrega_reprova` | outra entrega | passou |
| controle: brief selado passa; dois selados unem | `test_controle_brief_selado_passa`, `test_controle_dois_briefs_selados_unem` | n/a | passou |

## Cenários e resultado real
Vermelho antes do verde (`bin/forge-testes --vermelho a38a43775a918207beeb713460aa8dfbbbbfa5d4 --modulos test_entrega_brief_nao_selado`), saída 0:

```
vermelho: base=a38a43775a91 head=74b9a6261e1f módulos=test_entrega_brief_nao_selado (restrito por --modulos)
revertidos à base: bin/forge-check, bin/forge-testes, changelog.d/v049-entrega-brief-nao-selado.md
test_x3_brief_forjado_sem_selo_reprova · H=ok · B=falha · prova (asserção)
test_x3_brief_selado_e_depois_editado_reprova · H=ok · B=falha · prova (asserção)
test_x3_forjado_ao_lado_do_selado_reprova_e_nao_entra_na_uniao · H=ok · B=falha · prova (asserção)
test_x3_sonda_do_brief_nao_selado_fica_de_fora · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=4 (controles); prova (asserção)=4
```

Mutantes: `bin/forge-mutante tests/mutantes/v049-entrega-brief-nao-selado.json` recusou rodar ("o semáforo da máquina saiu 3 ... Nada foi executado"; a pasta do semáforo não grava no sandbox), em 5 tentativas: sem veredito, não vale como morto. `--cobertura --base a38a4377` lista as duas linhas de guarda mudadas (bin/forge-check:3404 e :5258) como cobertas por NS1 e NS2, "declarado, não provado". Lidos à mão: cada mutante troca a guarda por `if False and`, e há teste que exige o `não selado` (NS1) e a ausência da linha de sonda (NS2).

Conferência do diff (9 arquivos, +168 -9): uma guarda nova em `uniao_de_briefs` e outra em `sondas_no_corpus`, ambas com o mesmo par (caminho, sha256) contra os selos do Histórico; `forge-testes` só registra o módulo novo. Sem escopo fora do E1.1775.

CI do head 74b9a626 (check-runs): suíte 3.12 partes 1 a 10 success, bateria (passos, pareceres, python 3.14, verificações longas), catraca e catraca (conferência) success; `bateria (suíte verde, falta parecer)` success, que espera este parecer. Acessibilidade e E2E: n/a (CLI). Janela de carga: n/a (sem teste de velocidade).
