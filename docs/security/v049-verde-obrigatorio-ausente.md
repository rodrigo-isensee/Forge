---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-verde-obrigatorio-ausente
commit: 04eac5595617809528461c0899e5221d7344a2b4
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 E1.248 (PR 1189, revalidação da volta 04eac559)

## Gatilhos
Gatilhos: controle do Forge (bin/forge-check, portão de merge e da prova do CI)

## Resumo
Delta lido (`forge-check parecer delta`, 3fe10811..04eac559): no domínio, `bin/forge-check` e `tests/test_forge_check_pr.py`; fora, o fragmento do changelog e a spec de mutantes (lida só a M6). A rodada anterior fica no git (389402e8).

`checks_exigidos` agora só trata como lida a `message` `Branch not protected` ou uma das três de `PROTECAO_SEM_PERMISSAO` (bin/forge-check:1621, 1670); qualquer outra, inclusive `message` que não é texto ou ausente, cai no `else` e reprova como proteção não lida (1674-1676). O `in` sobre a tupla compara por igualdade, sem hash, então corpo estranho não levanta exceção. A lista é exatamente a da correção mínima pedida.

Achados anteriores:
- A1 (recomendado, bin/forge-check:1668 na rodada anterior): fechado. Prova: `test_protecao_com_outra_mensagem_reprova` (limite de taxa, `Server Error` e `Bad credentials` reprovam, sem aviso) e `test_protecao_sem_permissao_avisa_e_nao_reprova` (as três de permissão só avisam).

## Riscos aceitos e ferramentas
Sem risco aceito. Rodei `tests.test_forge_check_pr` com `-k protecao -k regras -k destino` (12 OK) e a classe `ChecksDoHead` inteira (OK). Mutante M6 aplicado à mão (a troca da spec, sem o forge-mutante, pela carga 41 da máquina): `test_protecao_com_outra_mensagem_reprova` falhou nos 3 subtestes, mutante morto; arquivo restaurado. CI do head 04eac559: as 10 partes da suíte, as baterias, a instalação, o teto de pulados e `catraca (conferência)` em pass; `bateria (espera parecer)` aguarda este parecer e `catraca (espera rótulo)` o rótulo do dono (ADR 0008); a `catraca` em fail é a rodada 47336279523, superada no mesmo head ("há 1 rodada(s) mais nova(s) da catraca neste head; esta não decide"), e a mais nova (47336366870) passou.
