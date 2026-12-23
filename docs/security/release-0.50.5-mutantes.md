---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.50.5
branch: melhoria/release-0.50.5-mutantes
commit: 86350dfc397c3246f356402abe9436b1eb6c2a86
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: release-0.50.5, mutantes das três guardas (E2.19, PR 1672)

**Há afrouxamento real: não.** O diff `317ddbba..86350dfc` só acrescenta 48 linhas, em `tests/mutantes/release-0.50.5-mutantes.json` e `tests/test_forge_copia_deps.py`. Nenhuma guarda, regra, configuração, workflow ou teste existente muda. A spec não tem isenção nem mutante declarado equivalente.

Gatilhos: nenhum item da lista da `R-SEGURANCA` no diff; o parecer foi pedido porque os mutantes provam guardas de controles do Forge.

- ci: 86350dfc397c3246f356402abe9436b1eb6c2a86 verde

## Achados

## Sondas

## O que cada mutante prova
| Guarda | O que se perde sem ela | Por que a prova é real |
|---|---|---|
| `bin/forge-check:2925`, operando da prova do doutor | o agente no clone tira o marcador do projeto e o atraso de versão deixa de bloquear | o mutante tira só esse operando; `test_p10_clone_sem_o_marcador_do_projeto` faz esse ataque e exige o bloqueio |
| `bin/forge-copia:689`, operando da chave | cópia sem chave iria à espera de dependências | o mutante tira só esse operando; o teste novo exige 1 ida com chave e 0 sem chave |
| `bin/forge-copia:939`, ramo do modo seco | o modo seco criaria pastas, inclusive na área das âncoras | o mutante força o ramo que cria; `test_espera_integra_promoveria_sem_escrever_nada` exige a promoção prevista sem nada escrito |

**Limite da segunda guarda.** A criação automática de espera está desligada no código (`bin/forge-copia:661`), então hoje esse operando não muda o comportamento em uso. O teste a religa por substituição, com `para_espera` trocada por um dublê: prova a decisão de chamar, não a gravação da espera. Não é fachada, porque a guarda só passa a valer quando o recurso for religado, e o desligamento tem mutantes próprios em `tests/mutantes/v049-copia-espera-desligada.json`.

**Terceira guarda.** `tests/mutantes/v049-copia-selar-promove-3.json` já tinha um mutante de mesmo efeito, escrito numa forma que a catraca não creditou à condição. O novo dá a prova na forma que ela lê; não acrescenta cobertura de comportamento.

## Evidência
- Mutação no CI (run 51322548151, job 158549295873): `morreu` nas três guardas, `bin/forge-check:2925`, `bin/forge-copia:689` e `bin/forge-copia:939`. A mutação não foi repetida na estação.
- Suíte, instalação e mutação do mesmo run em `success`, e a catraca também (run 51322548173), os dois no head revisado.
- Cobertura estática contra a `homolog` (`4b1e91fd`), rodada por mim: as três guardas saem `coberta`, e nenhuma linha sai `sem mutante`, `só equivalente` ou `apagada`, que são as que a catraca barra na `R-QA`.
- Essa cobertura termina com `rc=1` por duas linhas `isenta velha` de `tests/mutantes/v049-vd3-sem-marca-3.json`, fora deste diff. A regra de guardas da catraca não barra essa classe.
- O resultado da catraca na promoção para a `homolog` só se conhece no PR dela; este parecer não o afirma.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usados: leitura do diff e do código das guardas, `forge-mutante --cobertura` e os logs do CI. Sem varredura de dependências ou de segredos por mim: o diff não traz dependência nem credencial.
