---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-forjado-publicar
commit: 178edb02058d6b15011ae90f8475ff7f909680a2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (E1.1743, PR 1365, revalidação no head 178edb02, volta 2)

- ci: 178edb02058d6b15011ae90f8475ff7f909680a2 verde

Delta lido (H3): `forge-check parecer delta`, intervalo `4877e92c..178edb02` sem o que veio da develop 8dfdee79. No domínio: `bin/forge-testes` (1 linha, o `test_publicar_sonda_s1` no `FORGE_CHECK`), `skills/briefs-e-conferencia/envio-de-parecer.md` (passo 2 e passo 6 novo) e `tests/test_publicar_sonda_s1.py`. Depois de 178edb02, `gh pr view 1365 --json headRefOid` dá o próprio 178edb02: nenhum commit novo.

## Achados
- A1 (recomendado) skills/briefs-e-conferencia/envio-de-parecer.md:8 · A frase "em cópia de `forge-copia clone`, o `publicar` recusa por autoria (M9.1)" ficou velha com o merge da develop: o PR 1417 (E1.1612, `tests/test_autoria_clone.py`) passou a registrar a autoria no clone da área. Tirar a frase.

## Parecer
Aprovado. O A1 da rodada anterior (portões paralelos) está resolvido:
- **O código veio da develop (PR-3a, E1.1593).** `aceito_no_publicar` (`bin/forge-check:4036`) aceita um head diferente do `commit:` só quando `fora_de_parecer` (4011) acha todo commit de `x..head` só de parecer, sem merge e só na raiz de uma pasta de parecer. Ele entra no `pr_aberto` (`bin/forge_pareceres.py:136`) pelo `aceito`. O passo 2 diz o mesmo ("ancestral dele com só commits de parecer depois ... sem merge nem aceite").
- **A S1 virou teste.** `tests/test_publicar_sonda_s1.py` cobre o head com parecer de outro portão (aceito, grava) e o ramo de falha, head com código depois (recusa e nada grava). Rodei aqui: `test_publicar_sonda_s1` com `test_publicar_ancestral`, 13 testes, OK. Não há guarda nova no diff da branch, então não há mutante a declarar.
- **O A1 do QA (autoria em clone) vem do PR 1417**, mesclado na develop e trazido por este merge. Ele é do domínio do QA. Do meu lado, só a frase velha do passo 2, que fica no A1 acima como recomendado: o agente roda o `publicar` de todo jeito, e a recusa, se vier, é relatada como manda o passo.
- O passo 6 (sem forma de chave no texto) só descreve o passo Segredo do CI, sem regra nova.
- CI do head 178edb02 (run 49071235928) todo verde, instalação inclusa, fora de `bateria (espera parecer)`, que espera este parecer (G3).
