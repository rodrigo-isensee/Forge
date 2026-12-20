---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.50.3
branch: melhoria/marca-0.50.3
commit: 6272b104dfdb51a0a9412362be5771dafe85a410
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: release-0.50.3 (volta 2 da marca, por delta)

A volta 1 (`commit: 1fb0dbb5`, aprovado) fica no git, em e51dda0a. Esta volta só registra o delta até o Revisar-sha 6272b104 (PR 1605). Nada foi revalidado.

Gatilhos: os mesmos da volta 1 (controles-do-forge, CI e workflow, mescla automática, credencial, atualização do plugin, apagamento de cópia, regras afrouxadas). O delta não toca nenhum deles.

- ci: 6272b104dfdb51a0a9412362be5771dafe85a410 verde

No run 50575784584, os 26 jobs de suíte, bateria, instalação, mutação e árvore passaram. Só `bateria (pareceres)` e o agregador `bateria` falham, e os dois esperam os pareceres deste head.

## Achados
- A1 (recomendado) bin/forge-copia:672 · não explorável: segue da volta 1 sem mudança (o limpar sem a conferência de sujeira depois do rename). O arquivo não mudou no delta. Fica aberto no cartão C-LIMPAR-SUJEIRA-POS-RENAME.

## Sondas

## O que li nesta volta
- `forge-check parecer delta` no intervalo `1fb0dbb5..b90bde03`, sem o que veio da base, deu "nenhum arquivo do domínio mudou; revalida: não". Fora do domínio, só `CHANGELOG.md`.
- 3b6f7ada traz a develop com o PR 1601 (`hooks/segundo_plano.py`, testes e mutantes). O parecer de segurança dele é `docs/security/v049-agente-preso-shell.md`, aprovado, `commit: 657f0f7d`. Esse commit é ancestral de 5c7addc9, e `git diff 657f0f7d 5c7addc9 -- hooks/ tests/test_hook_segundo_plano.py` sai vazio. `git diff 5c7addc9 6272b104` sobre `hooks/`, `bin/`, `scripts/`, `.github/` e `.githooks/` também sai vazio: o merge não tem resolução à mão no domínio.
- 6272b104 só muda `CHANGELOG.md` (+1) e apaga `changelog.d/v049-agente-preso-shell.md`. Não há caminho de execução.

## Detalhe dos achados
- A1: a severidade, a correção mínima e o dono são os da volta 1 (e51dda0a), sem mudança.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei git, gh (só leitura) e `forge-check parecer delta`. A ferramenta de segredos, a de dependências, o SAST e os linters de workflow não estão no PATH. É uma lacuna, que `bateria (passos)` cobre: ele passou no run 50575784584.
