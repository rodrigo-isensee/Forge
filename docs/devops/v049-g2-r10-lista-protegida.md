---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-g2-r10-lista-protegida
commit: 885aa155be599418bf36590e2607ea8fbcb14e7e
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-11
---
# Review de devops: v049 (PR 1403, E1.1554)

Aprovado. O código está no head e5ad3177 (commits acima só de parecer: segurança e review, aprovados); este parecer vale para o head 885aa155.

- ci: 885aa155be599418bf36590e2607ea8fbcb14e7e verde

## Achados

## Detalhes
Escopo lido: o efeito da mudança no CI e na catraca, não a suíte (G3).

- Workflow e rótulo: `git diff origin/develop...HEAD -- .github` vazio. Nenhum workflow, ruleset, check exigido ou rótulo muda; o `afrouxa-regra` segue valendo como antes.
- Catraca (`tests/catraca.py:51`): a lista fechada entra em PROTEGIDOS por prefixo, uma entrada, sem tocar `SENSIVEIS` nem `PASTAS_CUSTO`. Isso só aperta: mexer em `.github/pareceres-lista-fechada.json` (inclusive pasta ou link no caminho) passa a exigir o rótulo do dono. O custo é um prefixo que também cobre nomes que comecem igual; aceitável, pois o arquivo é o único com esse nome.
- `bin/forge-fechar` passo 3b (linhas 2468-2481): o caminho vem de `LISTA_FECHADA` em `bin/forge_pareceres.py:23` pela árvore sintática (`python3 -I`, sem executar o módulo); módulo ausente ou sem a constante dá `die` antes de qualquer merge (falha fechada). Reproduzi a leitura na cópia: devolve `.github/pareceres-lista-fechada.json`. `${eu%/*}` aponta ao diretório do próprio forge-fechar, onde o leitor mora; alvo diferente de `develop` não lê nada.
- Segredos, permissões, ações de terceiros: nada novo; sem chamada de rede nova.
- CI do head 885aa155 lido por `gh pr checks 1403`: `bateria (pareceres)`, `bateria (passos)`, `bateria (python 3.14)`, `bateria (verificações longas)`, `bateria (suíte verde, falta parecer)`, `catraca`, `catraca (conferência)`, `instalação (python 3.14)` e as 10 partes da suíte em success. Os jobs `skipping` são os de push na `develop`, esperados em PR.
- Ferramentas: `actionlint` e `zizmor` não se aplicam (nenhum workflow mudou); o fragmento de shell do 3b foi lido, não executado inteiro.

## Custo e rollback
Sem minutos novos além do CI normal do PR (maior parte da suíte 7m42s) e sem recurso pago (`R-CUSTO`). Rollback: reverter o merge na `develop` restaura o caminho copiado no 3b e tira o prefixo da catraca; nada de estado a desfazer.
