---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-bp9-identidade-agentes
commit: 0d935a5bbe4c3711048511c2b8628d94fefb8297
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 (E14.761, PR 1059, guia de identidade dos agentes), volta 1

Delta lido: `forge-check parecer delta` em `d673dd8a..0d935a5b` (nenhum arquivo do domínio; só `docs/identidade-agentes.md`, lido inteiro). A 1ª rodada fica no git (`86327d62`).

Gatilhos: credenciais (token dos agentes), proteção de branch e rulesets (só texto).

## Resultado
Nenhum passo do delta deixa o dono sem credencial ou com proteção menor: o valor antigo vai ao gerenciador de senhas antes da troca e só é revogado depois da conferência (passos 4 e 6); a opção C sai do caminho até existir o gerador (valem A ou B), sem passo que dependa dele; a conferência do ruleset passa a incluir o App fora da Bypass list.

Achados anteriores: A1 parcial (guia corrigido em `docs/identidade-agentes.md:22`; `templates/projeto/docs/engineering/identidade-agentes.md:5` não mudou). A2 resolvido (`docs/identidade-agentes.md:31`). A3 resolvido (`:14`). A4 resolvido (`:34`).

## Achados
- A1 (recomendado) templates/projeto/docs/engineering/identidade-agentes.md:5 · ainda diz que o token fica "fora do alcance do agente"; o guia já corrigiu (docs/identidade-agentes.md:22). Alinhar o resumo: a chave do App fica fora do alcance; o token se contém por escopo, validade curta e leitura negada.

## Detalhe dos achados
- A1 · a volta tocou só o guia; o detalhe da 1ª rodada pedia os dois arquivos. Caminho: nenhum ataque; o dono do projeto lê só o resumo e superestima a barreira. Severidade baixa. Correção: uma frase na linha 5. Esforço P. Dono: autor do PR.
- Cartão (fora do delta, G1.2): a mesma linha 5 diz "token curto e só deste repositório", o que não vale para a opção A (token classic `repo` alcança todo repositório a que o robô tem acesso, `docs/identidade-agentes.md:14`). Sugestão: "com o menor escopo que a opção permite". Severidade baixa, sem caminho de ataque.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura estática do delta; varredor de segredos ausente no PATH (lacuna); o delta não traz valor de credencial, conferido à mão. CI do head citado no relatório da etapa.
