---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-promover-so-parecer-2
commit: 5b07a138b2752630f77bbc349a29bac4edbaa06a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048, PR 1055 (E14.725), 1ª rodada (E14.736)

## Gatilhos
Gatilhos: porta de promoção (passo 1c de `scripts/promover-homolog.py`, conferência dos pareceres na ref promovida).

## Resumo
Escopo lido: `git diff cb885d9a...5b07a138` (`scripts/promover-homolog.py`, `tests/test_promover_homolog.py`, `tests/mutantes/v048-promover-so-parecer-2.json`, fragmento do changelog), mais `bin/forge-check` (`documentos`, linhas 392 a 412, e o uso por ref na linha 2966).

Estado dos achados do PR 1052 (segurança e review, mesmos A1 e A2):
- A1 (bloqueante) fechado. `scripts/promover-homolog.py:127` só tira da conta o `.md` de `docs/devops` ou `docs/security` que não começa com `---`; em `docs/reviews` e `docs/qa` o `.md` sem frontmatter e, nas quatro pastas, o `---` sem fechamento seguem em `sem frontmatter` com rc 1. Reproduzi as sondas S1 a S4 dos dois pareceres do 1052: todas rc 1 no teste `Pareceres.test_sem_frontmatter_fora_da_regra_livre_segue_parando` (`tests/test_promover_homolog.py:209`, 7 subtestes).
- A2 (recomendado) fechado. Os casos de rc 1 voltaram ao teste (linha 209), e os mutantes M1 (solta a pasta) e M2 (solta o `---`) cobrem cada metade da condição nova; M3 a M5 cobrem as demais guardas.

`python3 -m unittest tests.test_promover_homolog` no head: 49 testes, OK. Resta uma divergência estreita com o `forge-check` por ref (A1 abaixo), recomendação.

## Achados
- A1 (recomendado) scripts/promover-homolog.py:127 · parecer reprovado em docs/security ou docs/devops com linha em branco no topo vira documento livre (rc 0), mas o forge-check por ref (pr, linha 2966) o lê como parecer, pois `textos_da_arvore` faz strip; use `texto.strip().startswith("---")` e ponha o caso no teste da linha 209

## Sondas

## Detalhe dos achados
A1. Evidência: `scripts/promover-homolog.py:127` testa `texto.startswith("---")` sobre a saída crua de `git show`; `bin/forge-check:388` (`textos_da_arvore`) entrega o texto com `.strip()`, e `bin/forge-check:410` testa o `startswith` depois disso. Sonda própria (harness `Pareceres` do teste, `--dry-run`): `docs/security/branco.md` = `"\n"` + parecer `revisao-seguranca` reprovado dá rc 0 ("dry-run concluído"); `docs/devops/branco.md` igual, rc 0; na base cb885d9a os dois davam rc 1. Pelo `forge-check`, `documentos(raiz, "revisao-seguranca", "HEAD")` lista `docs/security/branco.md` como parecer, e a leitura do disco não. O BOM no topo é tratado como livre pelos dois (o `strip` não remove o BOM), sem divergência. Caminho de ataque: um parecer reprovado malformado (linha em branco no topo, por descuido de quem o escreve) que chegue à develop sai da conta na promoção, embora o `forge-check pr` o conte como reprovado. A porta do PR para a develop já o barra, por isso não é bloqueante (defesa em profundidade). Severidade: baixa. Correção mínima: na linha 127, `not texto.strip().startswith("---")`, e o caso `docs/security/branco.md` com rc 1 em `test_sem_frontmatter_fora_da_regra_livre_segue_parando`. Esforço: P. Dono: autor do PR (devops-engineer).

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura estática, a suíte do arquivo de teste e sondas no harness do próprio teste. O verificador de segredos não está no PATH desta estação (lacuna registrada; o diff não toca credencial). A suíte inteira vale pelo CI do PR 1055 no head 5b07a138.
