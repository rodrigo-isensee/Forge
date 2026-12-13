---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-pq-sem-variavel-skills
commit: f2f9474b5a327441d154ba6b7f3b51561930a774
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (E1.1850), PR 1445, linhas de comando da esperar-estado passam pelo hook conformidade

## Rodada 1 (E1.1850, head f2f9474b)
Escopo: diff `506a8c88..f2f9474b`, 3 commits (`8a1c44cf`, `f4f5831d`, `f2f9474b`), 4 arquivos: `bin/forge-testes` (+3/-2, só mapeamento), `tests/test_pq_sem_variavel_skills.py` (+109, 3 testes), a spec `tests/mutantes/v049-pq-sem-variavel-skills.json` (3 mutantes) e o fragmento `changelog.d/v049-pq-sem-variavel-skills.md`. Tamanho dentro do teto (H1): 3 linhas de código fora testes.

- ci: f2f9474b5a327441d154ba6b7f3b51561930a774 verde
  - Run 49150048971 (head f2f9474b): suíte 1 a 10, verificações longas, passos, instalação, python 3.14, teto de pulados, árvore provada e `bateria (suíte verde, falta parecer)` `pass`; catraca e catraca (conferência) `pass`. Pendente só `bateria (espera parecer)`.
- Contagem por severidade: 0 bloqueante, 1 recomendado.
- Leitura:
  - Faz o que o E1.1821 pede (parte de texto do BRIEF-PQ-SEM-VARIAVEL-NEM-RC): a sonda mediu 0 linhas recusadas, então o texto da skill não muda e o item vira guarda. A parte do gerador fica no cartão, fora do diff.
  - O teste decide pelo próprio hook (`test_hooks.Fixture` e `rodar`), sem cópia da lista de recusas, nos dois ambientes (clone do Forge e projeto); lê a pasta por `glob` e afirma o mínimo de 6 linhas de comando (checklist 11).
  - O ramo de falha tem teste de comportamento (`test_b`: arquivo novo com `$TMPDIR` ao lado do envio reprova, e só ele); o controle da forma boa (`test_c`) lê a forma da SKILL.md e a passa pelo hook.
  - `bin/forge-testes`: o módulo novo entra no `FORGE_CHECK`, no `RODAM_OS_HOOKS` e no mapa de `skills/esperar-estado/`; o E1.1833 o pôs antes de `test_hook_conformidade_furos` para a spec `tests/mutantes/hooks-corpus-rapido.json` voltar a achar a linha da tupla, e a catraca do head confere.
  - Itens do Entregar (E1.1821 e a volta E1.1833) batem com os commits.

## Achados
- A1 (recomendado) tests/test_pq_sem_variavel_skills.py:108 · falta uma linha em branco antes do `if __name__` (PEP 8, duas linhas depois da classe); ajuste de formato, sem efeito no comportamento.

## Sondas

## Parecer
Aprovado no head f2f9474b: 0 bloqueante, 1 recomendado (A1, vira cartão depois do merge). CI do head verde fora `bateria (espera parecer)`.
