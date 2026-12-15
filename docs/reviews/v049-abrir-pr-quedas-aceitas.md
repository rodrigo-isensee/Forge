---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-quedas-aceitas
commit: 7e315d11485d7275cae534b748bc87e4f7c66b17
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049 (E1.2089), PR 1473, aviso do rascunho lista as quedas de contagem aceitas

## Rodada 1 (E1.2089, head a86e4e25)
Escopo: diff `ae04ec12..a86e4e25`, 1 commit (`a86e4e25`, item E1.2083), 4 arquivos: `bin/forge-abrir-pr` (+11/-2), `tests/test_forge_abrir_pr.py` (+2), a spec `tests/mutantes/v049-abrir-pr-quedas-aceitas.json` (2 mutantes, linhas 99 e 112) e o fragmento `changelog.d/v049-abrir-pr-quedas-aceitas.md`. Tamanho dentro do teto (H1): 11 linhas de código, 1 comportamento.

- CI do head a86e4e25: run 49240762149 verde fora `bateria (espera parecer)`.
- Leitura:
  - Faz o que o E1.2083 pede: `quedas_aceitas` lê só as linhas que o `QUEDA` casa inteiras, e o aviso só a consulta depois que `so_falta_o_rotulo` devolveu motivos; como uma queda não aceita deixa um motivo vazio e zera o retorno, toda queda listada é uma queda que o rótulo cobre. Sem queda, o texto do aviso fica igual ao da base.
  - `so_falta_o_rotulo` mantém a assinatura e o retorno (o test_a5 a chama direto); a ordem das quedas segue a saída da catraca.
  - Mutantes à mão (o `bin/forge-mutante` recusou pela carga): os 2 declarados mortos; um mutante extra (troca N e M em bin/forge-abrir-pr:99) ficou vivo: era o A1 (recomendado) da rodada 1, agora fechado.

## Rodada 2 (revalidação, head 7e315d11)
Delta lido: `forge-check parecer delta docs/reviews/v049-abrir-pr-quedas-aceitas.md` → `revalida: sim (desatualizado: tests/test_forge_abrir_pr.py mudou depois do parecer ...)`. Diff de código `a86e4e25..7e315d11`: só `tests/test_forge_abrir_pr.py` (+13/-2, commit `7e315d11`, volta do autor aos A1 e A2 do QA); `bin/` e a spec de mutantes sem mudança. Os outros arquivos do intervalo são os pareceres de QA, segurança e o meu.

- ci: 7e315d11485d7275cae534b748bc87e4f7c66b17 verde
  - Runs 49293031044, 49293031087 e 49293031118 (headSha 7e315d11, completed success); `gh pr checks 1473`: suíte 1 a 10, verificações longas, passos, pareceres, python 3.14, instalação, teto de pulados, catraca e catraca (conferência) `pass`; pendente só `bateria (espera parecer)`.
- Contagem por severidade: 0 bloqueante, 0 recomendado.
- Leitura do delta:
  - `aviso_do_rascunho` e `avisos` repetem o texto do aviso do binário e filtram só as linhas `forge-abrir-pr: aviso:`; o test_a1 afirma a lista inteira igual ao aviso de antes (sem queda) e o test_a2 afirma o aviso com as 3 quedas, nomes, números, ordem e separador. Afirmação por igualdade exata sobre a saída do binário, sem ler a fonte (vale como teste de comportamento).
  - O texto fixo do helper repete o f-string do binário; é o que o teste deve afirmar (o contrato é o texto visto pelo dono), não duplicação de lógica.
- Mutantes: o `bin/forge-mutante tests/mutantes/v049-abrir-pr-quedas-aceitas.json` recusou de novo pela carga (`load1/nproc 1.00 no teto 0.75`; nada executado). Aplicados à mão numa cópia do texto (restaurado da cópia; árvore limpa depois; `PYTHONDONTWRITEBYTECODE=1`, ambiente limpo), rodando `TesteApagadoDepoisDoPr` inteira, 8 mutantes, os 8 mortos:
  - Os 2 declarados: o aviso sem a lista (`if False:` em bin/forge-abrir-pr:112), morto pelo test_a2; qualquer linha na lista (`or x` em bin/forge-abrir-pr:99), morto pelo test_a1 e pelo test_a2.
  - O extra da rodada 1 (troca N e M em bin/forge-abrir-pr:99, o A1 de então): morto pelo test_a2.
  - Os 5 do QA: `or True` na linha 112 (morto pelo test_a1); separador `, `; contagem tirada; `M[2]` repetido; só a 1.ª linha lida (os 4 mortos pelo test_a2).
- Classe sem mutação: `TesteApagadoDepoisDoPr`, 7 testes, OK no head.
- Regras citadas pelo ID: R-REVIEW, R-FLUXO, R-CONFORMIDADE.

## Sondas

## Parecer
Aprovado no head 7e315d11: 0 bloqueante, 0 recomendado. O delta só fortalece os testes do item: os dois lados do aviso afirmados por igualdade exata fecham os bloqueantes A1 e A2 do QA e o recomendado A1 da rodada 1 (8 mutantes à mão, 8 mortos). CI do head verde fora `bateria (espera parecer)`.
