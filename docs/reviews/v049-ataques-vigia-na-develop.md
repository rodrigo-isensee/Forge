---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-ataques-vigia-na-develop
commit: 8accac8651484fd63cccd5c0b92d40d7666a13ec
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-22
---
# Review: v049, ataques ao vigia na develop (E1.3374, PR 1662)

## O que foi conferido
- **Escopo:** o diff contra a base `11c379027921fa8bb91daaf76248e8dc2b26c26b` tem 2 arquivos novos e 87 linhas: `docs/security/vigia-ataques-0312.md` (85) e o fragmento em `changelog.d/` (2). Nenhum código, teste ou configuração muda.
- **Texto igual:** o sha256 do documento na branch e no repositório de controle é o mesmo, `8befd0f8bb5e5ba4c914ca5b00340e248cf799b8bb12cd655d16d8ab3e7b2feb`.
- **Referência resolvida:** `tests/test_forge_vigia.py:1` cita este caminho, que agora existe. Pelos nomes dos testes, cada um dos 20 ataques (A1 a A8, B1 a B6, C1 a C3, D1 a D3) tem ao menos um teste. O módulo rodou aqui: 35 testes, OK.
- **Item C1 desatualizado:** o aviso no corpo do PR basta. O documento é o registro datado de 03/12, e a etapa pede cópia igual. Quem confere a cobertura chega à exceção pelo próprio teste: `tests/test_forge_vigia.py:429` a comenta e `test_c1_excecao_ready_for_review_so_na_catraca_leve` a limita à catraca. O `ci.yml` segue sem o gatilho, como o C1 pede.

A conferência de segurança do conteúdo publicado cabe ao parecer de segurança (E1.3380).

## Parecer
Aprovado, sem achados.

- ci: 8accac8651484fd63cccd5c0b92d40d7666a13ec verde
