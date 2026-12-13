---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-brief-repo-fora
commit: a010f9b0a66081f246bb78d19180d302188cf7a3
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049 (PR 1427, brief com código em outro repositório, E1.1733)

1ª rodada, head a010f9b0, um commit sobre a base 9b6240be (`gh pr view 1427` confirmou: nenhum commit depois do head). Diff inteiro lido: o item novo em `skills/checagem-do-brief/por-tema.md:6`, `tests/test_brief_repo_fora.py` e o fragmento `changelog.d/v049-brief-repo-fora.md`. Nenhum hook, workflow, script nem binário muda. CI do head (run 49063196580): suíte 1 a 10, instalação, passos, pareceres, verificações longas, teto de pulados, catraca e catraca (conferência) verdes; só `bateria (espera parecer)` pendente, que espera este parecer.

- ci: a010f9b0a66081f246bb78d19180d302188cf7a3 verde

## Gatilhos
Gatilhos: controle do Forge (skill de checagem do brief, que diz como o brief manda criar a cópia e enviar)

## Achados
- A1 (recomendado) skills/checagem-do-brief/por-tema.md:6 · não explorável: a forma local `git worktree add --no-track -b <b> <destino>` não traz ponto de partida e cria a branch no HEAD em uso no repositório do dono; commits alheios ao pedido podem ir junto no envio dele. Correção: `... <destino> <base>`, como o item da `:5`.
- A2 (recomendado) skills/checagem-do-brief/por-tema.md:6 · não explorável: "outro repositório que não o Forge" lido num projeto cobre o próprio projeto e briga com a `:5` (num projeto, `forge-copia clone`, e o clone de revisão no head remoto). Correção: dizer que vale quando o código fica fora do repositório de controle do pedido.

## Sondas

## Detalhe dos achados
Pergunta do brief, se a forma local abre caminho para envio fora do fluxo: não abre. O item tira o envio do brief e põe a entrega no commit local, que o dono do repositório envia; nenhum agente ganha envio a branch protegida nem passa por cima dos hooks (`R-VERIFY`, `R-MAIN`), e o envio do dono passa pelos hooks dele. A condição exclui o Forge pelo nome, então ninguém usa o item para pular o clone de revisão no próprio Forge.

- **A1:** evidência `por-tema.md:6` contra `:5` (que traz `origin/<base>`); sem ponto de partida, o git usa o HEAD do checkout principal. Caminho: sem adversário; é risco de integridade do que o dono envia (conteúdo fora do escopo revisado), visível a ele antes do envio. Severidade baixa. Esforço P. Dono: tech-lead.
- **A2:** evidência `:6` contra `:5`. Caminho: sem adversário; um brief de projeto poderia trocar o clone de revisão no head remoto pela cópia local, e o review deixa de ser preso ao que o remoto tem. O `commit:` do parecer segue fixando o sha revisado. Severidade baixa. Esforço P. Dono: tech-lead. A 2ª parte (gerador, cartão BRIEF-REPO-FORA-GERADOR) precisa da mesma condição sem ambiguidade.

R-NEUTRO: o item, o teste e o fragmento não citam projeto, linguagem nem stack (busca no diff sem ocorrência; Neutralidade verde no CI do head).

Prova do teste: `tests.test_brief_repo_fora` 3 testes OK no head; mutante sem a linha `:6` (texto em memória, sem tocar a árvore): 2 falhas e 1 erro, os três testes caem.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, teste do módulo e o mutante acima; suíte inteira pelo CI do head. Faltam no PATH gitleaks, zizmor, semgrep e osv-scanner (lacuna); o delta não traz segredo, dependência nem workflow.
