---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-reabrir-gh-token
commit: 8d5642e7dc2cbe3474ee0bd6232414be3365743a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 (E1.325, rodada 2, volta do E1.286)

Delta lido: `forge-check parecer delta docs/security/v049-reabrir-gh-token.md` (37e2a75d..5cc0f0b3; código até 8d5642e7): no domínio scripts/preparar-estacao.sh:857, skills/falar-com-o-dono/nao-trava.md:16, templates/projeto/CLAUDE.md:11; fora do domínio README.md:37 e :47 (lidos só por serem evidência do A1). Depois de 8d5642e7 só pareceres de QA e review.

## Gatilhos
Gatilhos: credencial (GH_TOKEN) na orientação ao dono, scripts/preparar-estacao.sh (sensível da catraca)

## Sondas

## Detalhe dos achados
- A1 (rodada 1, recomendado): **resolvido** em 8d5642e7. Os cinco pontos citados ganharam a frase "o `gh` logado na conta do bot, papel Write e sem Admin, ADR 0009".
- A orientação nova só restringe: diz de qual conta vem o token e com que teto (Write, sem Admin). Ela não ensina a pegar token de mais poder, não troca a conta, não toca no `denyRead` de `~/.config/gh` nem na catraca, e não dá caminho para gravar status aprovado. O token do bot com Write já tinha esse alcance antes desta mudança. Afrouxa: não.
- scripts/preparar-estacao.sh:857: a linha fica dentro do heredoc `<<'FIM'` (delimitador entre aspas), então nem a crase nem `$(...)` se expandem. `bash -n` e `shellcheck` rc=0.
- Fora do delta (G1.2, vira cartão e não bloqueia): os avisos do scripts/jarvis-forge:135, :147 e :154 repetem o export sem a frase da conta do bot. Cartão sugerido ao devops-engineer: incluir a mesma frase nos três avisos.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum.
- ci: 8d5642e7dc2cbe3474ee0bd6232414be3365743a verde via 5cc0f0b3905b42c7616d8a805cf3891c05bc45ae

CI do head 5cc0f0b3 (run 47469687267): 21 pass, 5 skipping de push na develop e 1 pendente, `bateria (espera parecer)`, que espera este parecer. Ferramentas usadas: `shellcheck`, `bash -n` e `forge-check parecer delta`. Varredura de segredos fora do escopo: o diff é só texto, sem valor de credencial.
