---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-readme-sandbox-sed
commit: 37d8e7d485a718419ec023cb59344e92d095dd74
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049 (SED-AVISO-SANDBOX, PR 1314, E1.938)

Gatilhos: controle do Forge (lista de guarda `CITACOES_CONHECIDAS` em `tests/test_reval_delta.py`, mapa do plano dirigido em `bin/forge-testes`), texto do sandbox do Bash (ADR 0009).

- ci: 37d8e7d485a718419ec023cb59344e92d095dd74 verde
- run 47954266011 no head: suíte 10/10, instalação, teto de pulados, árvore provada e catraca (conferência) verdes; `bateria (espera parecer)` espera este parecer.
- rodado aqui, um por vez, `FORGE_SUITE_PROCS=1`: `tests.test_readme_sandbox_sed` (10, OK), `tests.test_reval_delta` (10, OK), `tests.test_conferir_reversao` (13, OK), `tests.test_forge_testes` (OK), `tests.test_testes_tocados` (OK, 1 pulado).

## Conferências
- Texto do sandbox (`README.md:71`): não ensina contornar o sandbox. Diz que o aviso do `sed -i` não é falha e manda usar a ferramenta Edit ou Write, que segue sob o sistema de permissões; não cita exclusão do sandbox, desligamento nem escrita fora das pastas liberadas.
- Citação nova (`tests/test_reval_delta.py:157`): `(1, "teste-le")` bate com a única ocorrência do caminho, a leitura em `tests/test_readme_sandbox_sed.py:48`; o motivo `teste-le` só vale sob `tests/` (`conferir_citacoes`, ramo (c)) e a contagem é exata (ramos (a) e (b)), então não abre folga para outra leitura nem para código fora de `tests/`. A linha nova de `tests/test_conferir_reversao.py:62` não cita o caminho, e a contagem dele (14) segue.
- Mapa (`bin/forge-testes:286`): só acrescenta `test_readme_sandbox_sed` à regra do `README.md`; os três módulos anteriores continuam, nenhuma outra regra muda; o repositório falso da reversão acompanha (acoplamento intencional, verde).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e os testes acima. Varredura de segredos e de workflows não se aplicam (sem workflow, dependência nem credencial no diff).
